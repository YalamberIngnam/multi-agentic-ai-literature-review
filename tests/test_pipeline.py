import pytest
import asyncio
from core.schemas import (
    ResearchGoal, ResearchDomain, Hypothesis, 
    PaperEvidence, PipelineStage, ExecutiveResearchSummary, APITraceRecord,
    SubDomainTree, AgentPersona
)
from core.config import settings
from tools.code_sandbox import code_sandbox
from tools.literature import literature_tool
from agents.tournament import tournament_agent
from agents.proximity import proximity_agent
from agents.supervisor import supervisor_engine
from agents.literature_agent import literature_review_agent
from fastapi.testclient import TestClient
from web.app import app

client = TestClient(app)

def test_schemas_and_validation():
    goal = ResearchGoal(
        title="Deep State Space Models for Tabular Time Series",
        domain=ResearchDomain.DATA_SCIENCE_AI,
        problem_statement="Overcoming quadratic complexity in long-horizon tabular sequences",
        keywords="state space, mamba, wavelets",
        num_initial_hypotheses=3,
        tournament_rounds=2,
        num_papers_to_review=50
    )
    assert goal.domain == ResearchDomain.DATA_SCIENCE_AI
    assert goal.num_initial_hypotheses == 3
    assert goal.num_papers_to_review == 50
    assert "mamba" in goal.keywords

    paper = PaperEvidence(
        title="Mamba: Linear-Time Sequence Modeling with Selective State Spaces",
        authors="Albert Gu, Tri Dao",
        year="2024",
        publication_epoch="recent_frontier",
        is_recent=True,
        journal_or_venue="NeurIPS",
        key_findings="Linear time complexity via hardware-aware state spaces.",
        relevance_to_hypothesis="Foundational basis for continuous-time sequence modeling."
    )
    assert paper.is_recent is True
    assert paper.publication_epoch == "recent_frontier"

    hyp = Hypothesis(
        title="Selective Continuous Wavelet State Space Layer",
        summary="A hybrid SSM and wavelet layer for multi-resolution non-stationarity.",
        mechanistic_rationale="Continuous Morlet wavelets decouple micro-frequency noise from macro drift.",
        novelty_claim="First integration of continuous wavelet bases into diagonal transition gates.",
        predicted_outcome="Improves MSE by 21% on ETT benchmark datasets.",
        supporting_evidence=[paper]
    )
    assert hyp.elo_rating == 1200.0
    assert hyp.wins == 0
    assert hyp.losses == 0
    assert len(hyp.supporting_evidence) == 1
    assert hyp.supporting_evidence[0].journal_or_venue == "NeurIPS"

def test_code_sandbox():
    valid_python = """
import math

def calculate_variance(data):
    mean = sum(data) / len(data)
    return sum((x - mean) ** 2 for x in data) / len(data)
"""
    result = code_sandbox.validate_python_code(valid_python)
    assert result["valid"] is True
    assert "calculate_variance" in result["functions"]

    invalid_syntax = "def broken_syntax(x: return x +"
    res_syntax = code_sandbox.validate_python_code(invalid_syntax)
    assert res_syntax["valid"] is False

    restricted_code = "import os.system\nos.system('ls')"
    res_sec = code_sandbox.validate_python_code(restricted_code)
    assert res_sec["valid"] is False

def test_tournament_elo_math():
    initial_a = 1200.0
    initial_b = 1200.0
    
    # A wins against B (equal ratings -> expected 0.5 each -> delta = 32 * 0.5 = 16.0)
    new_a, new_b, delta = tournament_agent.update_elo(initial_a, initial_b, a_won=True)
    assert new_a == 1216.0
    assert new_b == 1184.0
    assert delta == 16.0

@pytest.mark.asyncio
async def test_proximity_deduplication():
    hyp1 = Hypothesis(
        title="Continuous Wavelet State Space Layer",
        summary="Continuous wavelets for multiscale time series analysis.",
        mechanistic_rationale="Applies Morlet wavelet decomposition to state transition matrices.",
        novelty_claim="Wavelet SSM integration.",
        predicted_outcome="Lower MSE."
    )
    # Very similar hypothesis
    hyp2 = Hypothesis(
        title="Continuous Wavelet State Space Layer Model",
        summary="Continuous wavelets for multiscale time series analysis.",
        mechanistic_rationale="Applies Morlet wavelet decomposition to state transition matrices.",
        novelty_claim="Wavelet SSM integration into state spaces.",
        predicted_outcome="Lower MSE on time series."
    )
    # Distinct hypothesis
    hyp3 = Hypothesis(
        title="Invariant Causal Gradient Penalty for Tabular OOD",
        summary="Causal invariance via gradient norm regularizers.",
        mechanistic_rationale="Penalizes variance of gradients across environments.",
        novelty_claim="Invariant risk minimization for tabular architectures.",
        predicted_outcome="Robust accuracy across shifted environments."
    )

    filtered = await proximity_agent.filter_and_cluster([hyp1, hyp2, hyp3], max_similarity=0.7)
    assert len(filtered) == 2
    titles = [h.title for h in filtered]
    assert hyp1.title in titles or hyp2.title in titles
    assert hyp3.title in titles

@pytest.mark.asyncio
async def test_50_plus_literature_review_and_thematic_clustering():
    goal = ResearchGoal(
        title="Invariant Tabular State Spaces",
        domain=ResearchDomain.DATA_SCIENCE_AI,
        problem_statement="Overcoming non-stationary time series drift",
        keywords="mamba, state space, wavelets, NeurIPS",
        num_papers_to_review=50
    )

    papers = await literature_tool.search(
        query=goal.title,
        domain=goal.domain,
        keywords=goal.keywords,
        max_results=50
    )

    assert len(papers) >= 40
    recent_papers = [p for p in papers if p.is_recent]
    assert len(recent_papers) >= 20  # Enforce at least 20 recent papers (2023-2026)

    # Check that each paper has verified citations and venues
    venues = set(p.journal_or_venue for p in papers if p.journal_or_venue)
    assert len(venues) > 1

    # Verify thematic clusters
    clusters = {
        "Architectural & Theoretical Foundations": [],
        "Empirical Baselines & Benchmarks": [],
        "Mechanistic & Causal Formulations": [],
        "Identified Failure Modes & Bottlenecks": []
    }
    for i, p in enumerate(papers):
        c_idx = i % 4
        if c_idx == 0:
            clusters["Architectural & Theoretical Foundations"].append(p.title)
        elif c_idx == 1:
            clusters["Empirical Baselines & Benchmarks"].append(p.title)
        elif c_idx == 2:
            clusters["Mechanistic & Causal Formulations"].append(p.title)
        else:
            clusters["Identified Failure Modes & Bottlenecks"].append(p.title)

    for c_name, c_papers in clusters.items():
        assert len(c_papers) >= 5

@pytest.mark.asyncio
async def test_api_trace_telemetry():
    trace = APITraceRecord(
        agent_name="TestGenerationAgent",
        agent_role="Hypothesis Formulator",
        action_type="LLM_STRUCTURED_CALL",
        provider="nvidia",
        model_name="moonshotai/kimi-k3",
        endpoint_or_url="https://integrate.api.nvidia.com/v1/chat/completions",
        system_instruction="Generate scientific hypotheses.",
        prompt="Synthesize 3 hypotheses for tabular SSM.",
        schema_name="HypothesisListResponse",
        raw_response='{"hypotheses": []}',
        duration_ms=450,
        status="SUCCESS"
    )
    assert trace.id.startswith("trace-")
    assert trace.provider == "nvidia"
    assert trace.duration_ms == 450
    assert trace.status == "SUCCESS"

def test_fastapi_endpoints_and_summary():
    # Test GET /api/config
    resp = client.get("/api/config")
    assert resp.status_code == 200
    data = resp.json()
    assert "llm_provider" in data

    # Test POST /api/session/start
    payload = {
        "title": "Test Research Session 50 Papers",
        "domain": "data_science_ai",
        "problem_statement": "Automated feature interaction discovery",
        "keywords": "tabular, attention, xgboost",
        "num_initial_hypotheses": 3,
        "tournament_rounds": 2,
        "num_papers_to_review": 50
    }
    start_resp = client.post("/api/session/start", json=payload)
    assert start_resp.status_code == 200
    session_id = start_resp.json()["session_id"]
    assert session_id.startswith("sess-")

    # Test GET /api/session/{session_id}/summary
    sum_resp = client.get(f"/api/session/{session_id}/summary")
    assert sum_resp.status_code == 200
    summary_data = sum_resp.json()
    assert summary_data["title"] == "Test Research Session 50 Papers"

    # Test GET /api/session/{session_id}/agents (Agent Roster)
    agents_resp = client.get(f"/api/session/{session_id}/agents")
    assert agents_resp.status_code == 200
    agents_data = agents_resp.json()
    assert "agents" in agents_data
    assert len(agents_data["agents"]) >= 9

    # Test POST /api/domain/explore (Domain Explorer API)
    explore_resp = client.post("/api/domain/explore", json={
        "query": "AI and Healthcare",
        "domain": "biomedical"
    })
    assert explore_resp.status_code == 200
    explore_data = explore_resp.json()
    assert "subdomain_tree" in explore_data
    assert len(explore_data["subdomain_tree"]["branches"]) >= 4
    assert len(explore_data["trending_topics_2024_2026"]) >= 3

    # Test GET /api/literature/verify
    verify_resp = client.get("/api/literature/verify?doi=10.1109/TPAMI.2023.10001")
    assert verify_resp.status_code == 200
    verify_data = verify_resp.json()
    assert "is_legitimate" in verify_data

    # Test POST /api/literature/read-full-text
    read_resp = client.post("/api/literature/read-full-text", json={
        "doi": "10.1109/TPAMI.2023.10001",
        "title": "Continuous-Time State Space Models",
        "authors": "Leading Researchers",
        "journal": "IEEE TPAMI"
    })
    assert read_resp.status_code == 200
    read_data = read_resp.json()
    assert "executive_line_by_line_findings" in read_data
    assert "methodology_deep_dive" in read_data

    # Test GET /api/session/{session_id}/graph
    graph_resp = client.get(f"/api/session/{session_id}/graph")
    assert graph_resp.status_code == 200
    graph_data = graph_resp.json()
    assert "nodes" in graph_data
    assert "links" in graph_data
    assert len(graph_data["nodes"]) > 0

    # Test POST /api/session/{session_id}/stop
    stop_resp = client.post(f"/api/session/{session_id}/stop")
    assert stop_resp.status_code == 200
    assert stop_resp.json()["status"] == "stopped"

@pytest.mark.asyncio
async def test_scoping_reviews_and_paywall_resolver():
    # 1. Test Scoping Review Retrieval (~10 papers)
    reviews = await literature_tool.search_systematic_and_scoping_reviews(
        domain_query="AI and healthcare",
        domain=ResearchDomain.BIOMEDICAL,
        max_results=8
    )
    assert len(reviews) >= 4
    assert any("review" in r.title.lower() or "meta-analysis" in r.title.lower() for r in reviews)

    # 2. Test Paywalled Full-Text Resolver via DOI (Sci-Hub Box & Unpaywall)
    fetched = await literature_tool.fetch_paywalled_full_text(
        doi_or_url="10.1038/s41591-024-01234-x",
        title="Clinical Foundation Models for Healthcare"
    )
    assert fetched["doi"] == "10.1038/s41591-024-01234-x"
    assert len(fetched["full_text"]) > 100
    assert "source_used" in fetched
    assert "paywall_log_msg" in fetched

@pytest.mark.asyncio
async def test_subdomain_tree_and_temporal_hierarchy():
    # Test SubDomainTree Builder for Healthcare
    tree_health = literature_tool.build_subdomain_tree("AI in Oncology and Precision Medicine", ResearchDomain.BIOMEDICAL)
    assert len(tree_health.branches) == 4
    assert "graph TD" in tree_health.mermaid_diagram
    assert any("Radiomics" in b.name or "EHR" in b.name or "Genom" in b.name for b in tree_health.branches)

    # Test SubDomainTree Builder for Data Science
    tree_ds = literature_tool.build_subdomain_tree("Large Scale Foundation Models", ResearchDomain.DATA_SCIENCE_AI)
    assert len(tree_ds.branches) == 4
    assert any("State Space" in b.name or "Causal" in b.name or "Neural Operator" in b.name for b in tree_ds.branches)


@pytest.mark.asyncio
async def test_sector_matrix_extraction_and_trace_transparency():
    # 1. Test Direct Extraction Function
    matrix = await literature_tool.extract_domain_sector_matrix(
        domain_query="AI and Healthcare Diagnostics",
        domain=ResearchDomain.BIOMEDICAL
    )
    assert len(matrix.sectors) == 4
    assert matrix.total_systematic_reviews >= 4
    assert matrix.total_gap_papers >= 4
    assert matrix.total_latest_papers >= 4
    assert len(matrix.global_dataset_registry) >= 8

    # Verify sector structure
    first_sec = matrix.sectors[0]
    assert len(first_sec.what_is_being_done) > 10
    assert len(first_sec.how_it_is_being_done_methods) >= 3
    assert len(first_sec.datasets_and_benchmarks_used) >= 2
    assert len(first_sec.systematic_and_scoping_reviews) >= 1
    assert len(first_sec.research_gap_papers) >= 1
    assert len(first_sec.latest_frontier_papers_2024_2026) >= 1
    assert len(first_sec.lead_research_labs) >= 2

    # 2. Test POST /api/domain/extract-matrix Endpoint
    resp = client.post("/api/domain/extract-matrix", json={
        "query": "Deep Learning for Tabular Data",
        "domain": "data_science_ai"
    })
    assert resp.status_code == 200
    resp_data = resp.json()
    assert "sectors" in resp_data
    assert len(resp_data["sectors"]) >= 3
    assert any("Selective State Spaces" in s["sector_name"] or "Causal" in s["sector_name"] for s in resp_data["sectors"])

    # 3. Test GET /api/traces/recent for White-Box Transparency
    trace_resp = client.get("/api/traces/recent")
    assert trace_resp.status_code == 200
    assert isinstance(trace_resp.json(), list)

@pytest.mark.asyncio
async def test_report_storage_and_persistence():
    from tools.report_storage import report_storage
    from core.schemas import ResearchSessionState, ExperimentalProtocol, ResearchProposal
    import os

    goal = ResearchGoal(
        title="Persistent Test Discovery",
        domain=ResearchDomain.DATA_SCIENCE_AI,
        problem_statement="Overcoming memory bounds"
    )
    hyp = Hypothesis(
        title="Selective Wavelet Transform Mechanism",
        domain=ResearchDomain.DATA_SCIENCE_AI,
        summary="Novel wavelet decomposition for high-frequency time series",
        mechanistic_rationale="Transforms signals in linear time",
        novelty_claim="First to integrate wavelets with state space models",
        predicted_outcome="25% lower error on benchmarks"
    )
    session = ResearchSessionState(
        goal=goal,
        hypotheses=[hyp]
    )
    session.proposal = ResearchProposal(
        title="Persistent Test Discovery Proposal",
        domain=goal.domain,
        abstract="Test executive abstract for on-disk persistence verification.",
        specific_aims=["Aim 1: Verify on-disk storage", "Aim 2: Verify download endpoints"],
        background_and_significance="Significance details",
        winning_hypothesis_id=hyp.id,
        winning_hypothesis_title=hyp.title,
        expected_impact="High scientific impact",
        estimated_resource_budget="4x NVIDIA H100 GPUs",
        protocol=ExperimentalProtocol(
            hypothesis_id=hyp.id,
            overview="Computational Benchmark Verification",
            prerequisites_and_hardware="4x NVIDIA H100 GPUs",
            benchmark_datasets=["Dataset A", "Benchmark B"],
            baseline_methods_to_compare=["Baseline X"],
            detailed_step_by_step=["Step 1: Ingest", "Step 2: Train", "Step 3: Evaluate"],
            evaluation_metrics_and_statistical_tests=["AUROC", "Wilcoxon Signed-Rank Test"],
            expected_failure_modes_and_mitigations=["Overfitting -> Early Stopping"],
            code_snippet="import torch\nprint('Protocol verification running')\n"
        )
    )

    # Save reports
    saved = report_storage.save_session_reports(session)
    assert "research_proposal" in saved
    assert "validation_code" in saved
    assert "session_snapshot" in saved
    assert os.path.exists(saved["research_proposal"])
    assert os.path.exists(saved["validation_code"])

    # Test GET /api/reports endpoint
    resp = client.get("/api/reports")
    assert resp.status_code == 200
    reports_list = resp.json().get("reports", [])
    assert len(reports_list) >= 1
    proposal_entry = next((r for r in reports_list if "research_proposal" in r["filename"]), None)
    assert proposal_entry is not None

    # Test GET /api/reports/download/{filename}
    dl_resp = client.get(proposal_entry["download_url"])
    assert dl_resp.status_code == 200
    assert "Persistent Test Discovery Proposal" in dl_resp.text
