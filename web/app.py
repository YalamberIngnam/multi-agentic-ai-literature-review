import json
import asyncio
from pathlib import Path
from typing import Optional, List
from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import StreamingResponse, Response, PlainTextResponse, FileResponse
from pydantic import BaseModel
import os

from core.config import settings
from core.schemas import (
    ResearchGoal, ResearchSessionState, SSEEvent, PaperSearchRequest,
    GraphNode, GraphLink, GraphNodeType, KnowledgeGraphResponse
)
from core.llm import llm_client
from tools.literature import literature_tool
from tools.report_storage import report_storage
from agents.supervisor import supervisor_engine

app = FastAPI(
    title="AI Co-Scientist Platform",
    description="Multi-Agent Scientific Discovery Platform powered by NVIDIA NIM & Google Gemini",
    version=settings.version
)

# Directories
BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

STATIC_DIR.mkdir(parents=True, exist_ok=True)
TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


class SteerRequest(BaseModel):
    notes: str = ""
    upvoted_hyp_ids: List[str] = []


class UpdateSettingsRequest(BaseModel):
    llm_provider: Optional[str] = None
    nvidia_api_key: Optional[str] = None
    nvidia_model: Optional[str] = None
    deepseek_api_key: Optional[str] = None
    deepseek_model: Optional[str] = None
    gemini_api_key: Optional[str] = None


class ReadFullTextRequest(BaseModel):
    doi: str
    title: str = ""
    authors: str = ""
    journal: str = ""


@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "app_name": settings.app_name,
            "llm_provider": settings.llm_provider,
            "has_active_key": settings.has_active_key(),
            "active_model": settings.get_active_model_name(),
            "nvidia_model": settings.nvidia_model,
            "deepseek_model": settings.deepseek_model,
            "pro_model": settings.pro_model,
            "flash_model": settings.flash_model
        }
    )


@app.get("/api/config")
async def get_config():
    return {
        "llm_provider": settings.llm_provider,
        "has_active_key": settings.has_active_key(),
        "has_nvidia_key": settings.has_nvidia_key(),
        "has_deepseek_key": settings.has_deepseek_key(),
        "has_gemini_key": settings.has_gemini_key(),
        "active_model": settings.get_active_model_name(),
        "nvidia_model": settings.nvidia_model,
        "deepseek_model": settings.deepseek_model,
        "pro_model": settings.pro_model,
        "flash_model": settings.flash_model,
        "app_name": settings.app_name,
        "version": settings.version
    }


@app.post("/api/config/settings")
async def update_settings(req: UpdateSettingsRequest):
    settings.update_config(
        provider=req.llm_provider,
        nvidia_key=req.nvidia_api_key,
        nvidia_model=req.nvidia_model,
        deepseek_key=req.deepseek_api_key,
        deepseek_model=req.deepseek_model,
        gemini_key=req.gemini_api_key
    )
    llm_client.refresh_client()
    return {
        "status": "success",
        "message": f"Settings updated! Active provider: {settings.llm_provider.upper()} ({settings.get_active_model_name()})",
        "config": await get_config()
    }


@app.post("/api/config/key")
async def update_api_key(req: UpdateSettingsRequest):
    return await update_settings(req)


@app.post("/api/literature/read-full-text")
async def read_full_text(req: ReadFullTextRequest):
    """Fetches paywalled PDF/HTML full text via Sci-Hub/Unpaywall and executes line-by-line reading with DeepSeek."""
    fetched = await literature_tool.fetch_paywalled_full_text(req.doi, title=req.title)
    analysis = await llm_client.read_paper_full_text(
        paper_text=fetched["full_text"],
        title=req.title or "Scientific Paper",
        doi=req.doi,
        authors=req.authors,
        journal=req.journal
    )
    analysis.is_paywalled = fetched.get("is_paywalled", True)
    analysis.source_resolver = fetched.get("source_used", "Sci-Hub Box Mirror / Unpaywall")
    return analysis.model_dump()


@app.post("/api/literature/search")
async def search_literature(req: PaperSearchRequest):
    """Interactive paper search by keywords and domain."""
    papers = await literature_tool.search(
        query=req.query,
        domain=req.domain,
        keywords=req.keywords,
        venue_filter=req.venue_filter,
        max_results=req.max_results
    )
    return {"papers": [p.model_dump() for p in papers], "count": len(papers)}


@app.get("/api/literature/verify")
async def verify_paper(doi: str):
    """Verifies authenticity and registration of a DOI or paper URL against CrossRef/OpenAlex registries."""
    result = await literature_tool.verify_paper_legitimacy(doi)
    return result


@app.post("/api/session/start")
async def start_session(goal: ResearchGoal):
    session_id = await supervisor_engine.start_research_pipeline(goal)
    return {"session_id": session_id, "status": "started"}


def build_knowledge_graph(session: ResearchSessionState) -> KnowledgeGraphResponse:
    nodes: List[GraphNode] = []
    links: List[GraphLink] = []

    # 1. Central Goal Node
    goal_title = session.goal.title if session.goal else "Scientific Research Objective"
    goal_prob = session.goal.problem_statement if session.goal else "Formulating optimal hypothesis"
    nodes.append(GraphNode(
        id="node-goal",
        label=goal_title[:50] + ("..." if len(goal_title) > 50 else ""),
        type=GraphNodeType.GOAL,
        group="Objective",
        details=f"Core Problem Statement:\n{goal_prob}"
    ))

    # 2. Thematic Clusters
    clusters = [
        ("cluster-arch", "🏗️ Architectural Foundations", "Foundations"),
        ("cluster-base", "📊 Empirical Baselines", "Baselines"),
        ("cluster-mech", "⚡ Causal & Mechanics", "Mechanics"),
        ("cluster-limit", "⚠️ Known Failure Modes", "Limitations")
    ]
    for cid, clabel, cgroup in clusters:
        nodes.append(GraphNode(
            id=cid,
            label=clabel,
            type=GraphNodeType.CLUSTER,
            group=cgroup,
            details=f"Thematic literature aggregation for {clabel}."
        ))
        links.append(GraphLink(
            source="node-goal",
            target=cid,
            label="thematic scoping",
            weight=2.0
        ))

    # 3. Papers (50+ papers)
    if session.literature_review and session.literature_review.reviewed_papers:
        for idx, p in enumerate(session.literature_review.reviewed_papers):
            pid = f"paper-{idx}"
            cluster_id = clusters[idx % 4][0]
            cluster_group = clusters[idx % 4][2]
            
            nodes.append(GraphNode(
                id=pid,
                label=p.title[:45] + ("..." if len(p.title) > 45 else ""),
                type=GraphNodeType.PAPER,
                group=cluster_group,
                citations=p.citation_count,
                venue=p.journal_or_venue,
                doi=p.doi,
                url=p.url,
                details=f"Title: {p.title}\nAuthors: {p.authors} ({p.year})\nVenue: {p.journal_or_venue}\nCitations: {p.citation_count or 'N/A'}\n\nKey Finding:\n{p.key_findings}\n\nMethodology:\n{p.methodology_summary}"
            ))
            links.append(GraphLink(
                source=cluster_id,
                target=pid,
                label="indexes",
                weight=1.0
            ))

    # 4. Critical Knowledge Gaps
    if session.literature_review and session.literature_review.critical_knowledge_gaps:
        for g_idx, gap in enumerate(session.literature_review.critical_knowledge_gaps):
            gid = f"gap-{g_idx}"
            cluster_id = clusters[g_idx % 4][0]
            nodes.append(GraphNode(
                id=gid,
                label=f"Gap #{g_idx+1}: {gap[:35]}...",
                type=GraphNodeType.GAP,
                group="Knowledge Gaps",
                details=f"Critical Unsolved Scientific Bottleneck #{g_idx+1}:\n{gap}"
            ))
            links.append(GraphLink(
                source=cluster_id,
                target=gid,
                label="unsolved bottleneck",
                weight=2.0
            ))

    # 5. Hypotheses
    if session.hypotheses:
        gaps_count = len(session.literature_review.critical_knowledge_gaps) if session.literature_review and session.literature_review.critical_knowledge_gaps else 1
        for h_idx, hyp in enumerate(session.hypotheses):
            hid = f"hyp-{hyp.id}"
            nodes.append(GraphNode(
                id=hid,
                label=hyp.title[:40] + ("..." if len(hyp.title) > 40 else ""),
                type=GraphNodeType.HYPOTHESIS,
                group="Hypotheses",
                score=hyp.elo_rating,
                details=f"Hypothesis: {hyp.title}\nElo Rating: {round(hyp.elo_rating)} ({hyp.wins}W-{hyp.losses}L)\n\nMechanistic Rationale:\n{hyp.mechanistic_rationale}\n\nNovelty Claim:\n{hyp.novelty_claim}\n\nPredicted Outcome:\n{hyp.predicted_outcome}"
            ))
            # Link to gap
            gap_target = f"gap-{h_idx % gaps_count}"
            links.append(GraphLink(
                source=gap_target,
                target=hid,
                label="addresses gap",
                weight=2.5
            ))
            # Link supporting papers
            if hyp.supporting_evidence:
                for sev in hyp.supporting_evidence:
                    for n in nodes:
                        if n.type == GraphNodeType.PAPER and n.label[:25].lower() == sev.title[:25].lower():
                            links.append(GraphLink(
                                source=n.id,
                                target=hid,
                                label="evidence basis",
                                weight=1.5
                            ))

    # 6. Champion Protocol
    if session.proposal:
        champion_id = "node-champion"
        nodes.append(GraphNode(
            id=champion_id,
            label=f"🏆 {session.proposal.title[:40]}...",
            type=GraphNodeType.CHAMPION,
            group="Champion Protocol",
            details=f"Championship Research Proposal:\n{session.proposal.title}\n\nExecutive Abstract:\n{session.proposal.abstract}\n\nProtocol:\n{session.proposal.protocol.protocol_title}"
        ))
        if session.hypotheses:
            winning_hyp = max(session.hypotheses, key=lambda h: h.elo_rating)
            links.append(GraphLink(
                source=f"hyp-{winning_hyp.id}",
                target=champion_id,
                label="champion synthesis",
                weight=3.0
            ))

    return KnowledgeGraphResponse(
        nodes=nodes,
        links=links,
        total_nodes=len(nodes),
        total_links=len(links)
    )


@app.get("/api/session/{session_id}/graph", response_model=KnowledgeGraphResponse)
async def get_session_graph(session_id: str):
    session = supervisor_engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return build_knowledge_graph(session)


@app.get("/api/session/{session_id}/agents")
async def get_session_agents(session_id: str):
    session = supervisor_engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"agents": [a.model_dump() for a in session.agent_roster]}


@app.get("/api/session/{session_id}/subdomain-tree")
async def get_subdomain_tree(session_id: str):
    session = supervisor_engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.literature_review and session.literature_review.subdomain_tree:
        return session.literature_review.subdomain_tree.model_dump()
    if session.goal:
        tree = literature_tool.build_subdomain_tree(session.goal.title, session.goal.domain)
        return tree.model_dump()
    raise HTTPException(status_code=404, detail="SubDomain tree not generated yet")


class DomainExploreRequest(BaseModel):
    query: str
    domain: str = "data_science_ai"
    keywords: Optional[str] = ""


@app.post("/api/domain/explore")
async def explore_domain(req: DomainExploreRequest):
    """Explores broad sub-domains, trending 2024-2026 frontiers, active labs, and recent papers for any topic."""
    from core.schemas import ResearchDomain
    dom_enum = ResearchDomain.DATA_SCIENCE_AI
    try:
        dom_enum = ResearchDomain(req.domain)
    except Exception:
        dom_enum = ResearchDomain.DATA_SCIENCE_AI

    tree = literature_tool.build_subdomain_tree(req.query, dom_enum)
    recent_papers = await literature_tool.search(req.query, domain=dom_enum, keywords=req.keywords, max_results=8)
    sector_matrix = await literature_tool.extract_domain_sector_matrix(req.query, dom_enum, req.keywords)

    is_health = "health" in req.query.lower() or "medic" in req.query.lower() or dom_enum == ResearchDomain.BIOMEDICAL
    if is_health:
        trending = [
            "Multimodal Foundation Models for 3D Radiology Diagnostics",
            "Continuous-Time Clinical EHR Representations & Longitudinal Survival",
            "SE(3) Equivariant Diffusion for Allosteric Drug Pocket Design",
            "Conformal Uncertainty Guarantees for Real-Time ICU Alarm Suppression"
        ]
        labs = [
            "Harvard Medical School (DBMI) & MIT Jameel Clinic",
            "Stanford Center for Artificial Intelligence in Medicine & Imaging (AIMI)",
            "Broad Institute of MIT and Harvard (Cellular & Molecular AI)",
            "Oxford Big Data Institute & Imperial College London"
        ]
        challenges = [
            "Out-of-distribution scanner drift inducing high false-positive rates",
            "Non-random missingness and irregular patient visit intervals in longitudinal EHR",
            "Acquired drug resistance arising from allosteric secondary pocket mutations"
        ]
    else:
        trending = [
            "Linear-Time Selective State Spaces & Hardware-Aware Scans",
            "Invariant Gradient Regularization Under Non-Stationary Covariate Drift",
            "Continuous Wavelet Neural Operators for Infinite-Dimensional PDE Solving",
            "Prior-Data Fitted In-Context Tabular Transformers (TabPFN)"
        ]
        labs = [
            "Stanford AI Lab (SAIL) & Together AI",
            "MIT CSAIL & Institute for Foundations of Data Science",
            "Berkeley Artificial Intelligence Research (BAIR)",
            "Carnegie Mellon University (CMU LTI & MLD)"
        ]
        challenges = [
            "Asymptotic memory degradation over extreme long-range context horizons",
            "Spurious feature correlation leakage in high-dimensional representations",
            "High-frequency spectral aliasing during chaotic multiscale physical transitions"
        ]

    return {
        "domain": req.query,
        "overview": f"Comprehensive multi-agent domain exploration mapping '{req.query}' into {len(tree.branches)} specialized sub-domains with recent 2023-2026 research frontiers.",
        "subdomain_tree": tree.model_dump(),
        "sector_matrix": sector_matrix.model_dump(),
        "trending_topics_2024_2026": trending,
        "active_research_labs": labs,
        "open_unsolved_challenges": challenges,
        "recommended_recent_papers": [p.model_dump() for p in recent_papers[:6]]
    }


@app.post("/api/domain/extract-matrix")
async def extract_sector_matrix_api(req: DomainExploreRequest):
    """Explicitly extracts domain, sub-domain sectors, methodology/how it is done, datasets used, and 4-tier literature review."""
    from core.schemas import ResearchDomain
    dom_enum = ResearchDomain.DATA_SCIENCE_AI
    try:
        dom_enum = ResearchDomain(req.domain)
    except Exception:
        dom_enum = ResearchDomain.DATA_SCIENCE_AI

    matrix = await literature_tool.extract_domain_sector_matrix(req.query, dom_enum, req.keywords)
    return matrix.model_dump()


@app.get("/api/session/{session_id}/sector-matrix")
async def get_session_sector_matrix(session_id: str):
    session = supervisor_engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.literature_review and session.literature_review.sector_matrix:
        return session.literature_review.sector_matrix.model_dump()
    if session.goal:
        matrix = await literature_tool.extract_domain_sector_matrix(session.goal.title, session.goal.domain, session.goal.keywords)
        return matrix.model_dump()
    raise HTTPException(status_code=404, detail="Sector matrix not generated yet")


@app.get("/api/traces/recent")
async def get_recent_traces():
    """Returns recent LLM and Tool API traces for complete white-box transparency."""
    return [t.model_dump() for t in llm_client.recent_traces[-50:]]


@app.get("/api/session/{session_id}")
async def get_session(session_id: str):
    session = supervisor_engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@app.get("/api/session/{session_id}/summary")
async def get_session_summary(session_id: str):
    session = supervisor_engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    supervisor_engine._update_executive_summary(session)
    return session.summary


@app.post("/api/session/{session_id}/stop")
async def stop_session(session_id: str):
    session = supervisor_engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    await supervisor_engine.cancel_session(session_id)
    return {"status": "stopped", "session_id": session_id}


@app.post("/api/session/{session_id}/steer")
async def steer_session(session_id: str, req: SteerRequest):
    session = supervisor_engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    await supervisor_engine.steer_session(session_id, notes=req.notes, upvoted_hyp_ids=req.upvoted_hyp_ids)
    return {"status": "steered", "session_id": session_id}


@app.get("/api/stream/{session_id}")
async def stream_session_events(session_id: str):
    session = supervisor_engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    queue = supervisor_engine.subscribe_events(session_id)

    async def event_generator():
        try:
            # Send initial snapshot event
            initial_event = {
                "stage": session.stage.value,
                "literature_review": session.literature_review.model_dump() if session.literature_review else None,
                "hypotheses": [h.model_dump() for h in session.hypotheses],
                "critiques": {k: v.model_dump() for k, v in session.critiques.items()},
                "matches": [m.model_dump() for m in session.tournament_matches],
                "proposal": session.proposal.model_dump() if session.proposal else None,
                "summary": session.summary.model_dump() if session.summary else None,
                "traces": [t.model_dump() for t in session.traces],
                "logs": session.logs
            }
            yield f"event: initial_state\ndata: {json.dumps(initial_event)}\n\n"

            while True:
                event: SSEEvent = await queue.get()
                payload = json.dumps(event.data)
                yield f"event: {event.event}\ndata: {payload}\n\n"
        except asyncio.CancelledError:
            supervisor_engine.unsubscribe_events(session_id, queue)
        finally:
            supervisor_engine.unsubscribe_events(session_id, queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get("/api/session/{session_id}/export/{format_type}")
async def export_proposal(session_id: str, format_type: str):
    session = supervisor_engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    supervisor_engine._update_executive_summary(session)
    summary = session.summary
    proposal = session.proposal
    lit = session.literature_review

    if format_type == "summary":
        if not summary:
            raise HTTPException(status_code=400, detail="Summary not available yet")
        
        top_hyps_md = "\n".join([
            f"- **{h['title']}** (Elo {h['elo_rating']} | {h['wins']}W-{h['losses']}L)\n  - *Novelty:* {h['novelty']}"
            for h in summary.top_hypotheses
        ]) or "None yet"

        actions_md = "\n".join([f"- {a}" for a in summary.human_interventions]) or "None recorded"
        gaps_md = "\n".join([f"- {g}" for g in summary.literature_insights]) or "None identified"

        md = f"""# 📋 Executive Research Summary & Scientist Brief

**Research Project:** {summary.title}  
**Domain:** {summary.domain.value.replace('_', ' ').title()}  
**Generated On:** {summary.created_at}  
**Session ID:** `{summary.session_id}`

---

## 1. Problem Definition & Scope
- **Problem Statement:** {summary.problem_statement}
- **Constraints & Available Resources:** {summary.key_constraints}
- **Keywords Targeted:** {', '.join(summary.keywords_used) if summary.keywords_used else 'General domain exploration'}

---

## 2. Systematic Literature Review & Evidence Base
- **Total Publications Evaluated:** {summary.papers_reviewed_count}
- **Key Journals / Venues Consulted:** {', '.join(summary.top_journals_consulted) if summary.top_journals_consulted else 'Peer-reviewed conference/journal indexes'}
- **Critical Knowledge Gaps Identified:**
{gaps_md}

---

## 3. Explored Candidate Hypotheses & Mechanics
- **Total Hypotheses Formulated & Refined:** {summary.hypotheses_explored_count}
- **Top Performing Candidates:**
{top_hyps_md}

---

## 4. Peer Review & Tournament Debates
- **Review Panel Consensus:** {summary.peer_review_consensus or 'Peer review underway.'}
- **Tournament Calibration:** {summary.tournament_summary or 'Debate tournament underway.'}

---

## 5. Human Scientist Interventions & Directives
{actions_md}

---

## 6. Breakthrough Discovery & Actionable Protocol
- **Winning Mechanism:** {summary.champion_breakthrough or 'In final synthesis phase.'}
- **Experimental Protocol:** {summary.actionable_protocol_summary or 'In final synthesis phase.'}
"""
        return PlainTextResponse(
            content=md,
            media_type="text/markdown",
            headers={"Content-Disposition": f"attachment; filename=executive_summary_{session_id}.md"}
        )

    elif format_type == "markdown":
        if not proposal:
            raise HTTPException(status_code=404, detail="Proposal not ready yet")
        papers_md = ""
        if lit and lit.reviewed_papers:
            papers_md = "\n### Supporting Literature & Journal Review\n" + "\n".join([
                f"- **{p.title}** ({p.year}) — *{p.journal_or_venue}*\n"
                f"  - **Authors:** {p.authors}\n"
                f"  - **Key Findings:** {p.key_findings}\n"
                f"  - **Relevance:** {p.relevance_to_hypothesis}\n"
                f"  - **URL:** {p.url}\n"
                for p in lit.reviewed_papers
            ])

        md = f"""# {proposal.title}

**Domain:** {proposal.domain.value.replace('_', ' ').title()}  
**Generated:** {proposal.created_at}  
**Winning Hypothesis:** {proposal.winning_hypothesis_title} (`{proposal.winning_hypothesis_id}`)

---

## 1. Abstract
{proposal.abstract}

---

## 2. Specific Aims
""" + "\n".join([f"- **{aim}**" for aim in proposal.specific_aims]) + f"""

---

## 3. Systematic Literature Review & Theoretical Foundation
{proposal.background_and_significance}

{papers_md}

---

## 4. Experimental & Computational Protocol: {proposal.protocol.protocol_title}

### Objective
{proposal.protocol.objective}

### Prerequisites & Datasets
""" + "\n".join([f"- {item}" for item in proposal.protocol.prerequisites_or_datasets]) + f"""

### Step-by-Step Procedure
""" + "\n".join([f"{i+1}. {step}" for i, step in enumerate(proposal.protocol.step_by_step_procedure)]) + f"""

### Baselines & Controls
""" + "\n".join([f"- {b}" for b in proposal.protocol.baselines_and_controls]) + f"""

### Evaluation Metrics & Statistical Verification
""" + "\n".join([f"- {m}" for m in proposal.protocol.evaluation_metrics_and_statistical_tests]) + f"""

### Potential Pitfalls & Mitigation Strategies
""" + "\n".join([f"- {p}" for p in proposal.protocol.potential_pitfalls_and_mitigations]) + f"""

---

## 5. Expected Scientific Impact & Budget
- **Expected Impact:** {proposal.expected_impact}
- **Resource Allocation / Compute Budget:** {proposal.estimated_resource_budget}

---

## 6. Executable Python Implementation Blueprint
```python
{proposal.protocol.executable_python_code or "# No code generated"}
```
"""
        return PlainTextResponse(
            content=md,
            media_type="text/markdown",
            headers={"Content-Disposition": f"attachment; filename=co_scientist_proposal_{session_id}.md"}
        )

    elif format_type == "python":
        if not proposal:
            raise HTTPException(status_code=404, detail="Proposal not ready yet")
        code = proposal.protocol.executable_python_code or "# No Python code generated"
        return PlainTextResponse(
            content=code,
            media_type="text/x-python",
            headers={"Content-Disposition": f"attachment; filename=protocol_script_{session_id}.py"}
        )

    elif format_type == "json":
        return Response(
            content=session.model_dump_json(indent=2),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=session_{session_id}.json"}
        )

    else:
        raise HTTPException(status_code=400, detail="Invalid format type (allowed: summary, markdown, python, json)")


@app.get("/api/reports")
async def list_reports():
    """Returns metadata for all persisted reports saved on disk in reports/ directory."""
    return {"reports": report_storage.list_saved_reports()}


@app.get("/api/reports/download/{filename}")
async def download_report_file(filename: str):
    """Downloads or serves a saved report from disk."""
    fpath = report_storage.get_report_path(filename)
    if not fpath or not os.path.exists(fpath):
        raise HTTPException(status_code=404, detail="Report file not found on disk")
    media_type = "text/markdown" if filename.endswith(".md") else (
        "text/x-python" if filename.endswith(".py") else "application/json"
    )
    return FileResponse(path=fpath, filename=filename, media_type=media_type)
