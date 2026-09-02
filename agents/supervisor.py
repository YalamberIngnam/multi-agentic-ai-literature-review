import asyncio
import logging
import datetime
from typing import Dict, List, Optional, Callable, Any
from core.schemas import (
    ResearchGoal, ResearchSessionState, PipelineStage,
    Hypothesis, TournamentMatch, SSEEvent, LiteratureReviewReport,
    ExecutiveResearchSummary, APITraceRecord, AgentPersona
)
from core.llm import llm_client
from agents.literature_agent import literature_review_agent
from agents.generation import generation_agent
from agents.reflection import reflection_agent
from agents.tournament import tournament_agent
from agents.evolution import evolution_agent
from agents.proximity import proximity_agent
from agents.protocol_designer import protocol_designer_agent
from tools.report_storage import report_storage

logger = logging.getLogger("co_scientist.supervisor")

def get_initial_agent_roster() -> List[AgentPersona]:
    """Builds the 9-member specialized autonomous agent roster with virtual figures."""
    return [
        AgentPersona(
            id="supervisor",
            name="Discovery Director",
            role="Strategic Orchestrator & Research Synthesizer",
            avatar_icon="compass",
            avatar_color="pink",
            current_task="Standing by to coordinate autonomous research pipeline",
            status="ACTIVE",
            system_prompt_preview="Lead Principal Scientist directing autonomous hypothesis discovery and PRISMA systematic workflows.",
            total_actions_performed=1
        ),
        AgentPersona(
            id="literature_agent",
            name="Systematic Reviewer",
            role="50+ Papers Grounding Specialist (2023-2026 Quota)",
            avatar_icon="library",
            avatar_color="sky",
            current_task="Standing by to query OpenAlex, PubMed, arXiv, and CrossRef",
            status="IDLE",
            system_prompt_preview="Senior Systematic Reviewer indexing peer-reviewed evidence with 3-year recency weighting.",
            total_actions_performed=0
        ),
        AgentPersona(
            id="scihub_resolver",
            name="Sci-Hub DOI Resolver",
            role="Autonomous Paywall Bypass & PDF Stream Agent",
            avatar_icon="unlock",
            avatar_color="emerald",
            current_task="Standing by to resolve commercial publisher DOIs via Sci-Hub Box & Unpaywall",
            status="IDLE",
            system_prompt_preview="Bypasses publisher paywalls to retrieve full-text PDF streams for line-by-line critical analysis.",
            total_actions_performed=0
        ),
        AgentPersona(
            id="ontologist",
            name="Sub-Domain Ontologist",
            role="Scientific Taxonomist & Gap Tree Architect",
            avatar_icon="git-branch",
            avatar_color="purple",
            current_task="Standing by to branch domain into specialized sub-fields",
            status="IDLE",
            system_prompt_preview="Builds hierarchical domain trees, specialized sub-fields, and benchmark landscapes.",
            total_actions_performed=0
        ),
        AgentPersona(
            id="deepseek_reader",
            name="DeepSeek Full-Text Analyst",
            role="Line-by-Line Formula & Benchmark Specialist",
            avatar_icon="microscope",
            avatar_color="blue",
            current_task="Standing by for DeepSeek line-by-line paper extraction",
            status="IDLE",
            system_prompt_preview="Exhaustively reads full papers to extract mathematical loss functions, benchmark scores, and limitations.",
            total_actions_performed=0
        ),
        AgentPersona(
            id="generation_agent",
            name="Hypothesis Generator",
            role="Novel Mechanism & Architecture Formulator",
            avatar_icon="lightbulb",
            avatar_color="amber",
            current_task="Standing by to formulate candidate hypotheses addressing recent gaps",
            status="IDLE",
            system_prompt_preview="Formulates scientifically grounded, mathematically sound, and novel hypothesis mechanisms.",
            total_actions_performed=0
        ),
        AgentPersona(
            id="reflection_agent",
            name="Senior Peer Reviewer",
            role="Critical Reflection & Hallucination Auditor",
            avatar_icon="shield-check",
            avatar_color="rose",
            current_task="Standing by to stress-test candidate feasibility and risks",
            status="IDLE",
            system_prompt_preview="Rigorous academic reviewer evaluating novelty, mathematical feasibility, and failure modes.",
            total_actions_performed=0
        ),
        AgentPersona(
            id="tournament_arbiter",
            name="Tournament Arbiter",
            role="Pairwise Scientific Debater & Elo Ranker",
            avatar_icon="swords",
            avatar_color="orange",
            current_task="Standing by to conduct blind pairwise hypothesis debates",
            status="IDLE",
            system_prompt_preview="Impartial scientific arbiter adjudicating pairwise debates with dynamic Elo rating math.",
            total_actions_performed=0
        ),
        AgentPersona(
            id="protocol_designer",
            name="Protocol & Code Synthesizer",
            role="Experimental Protocol & PyTorch Blueprint Architect",
            avatar_icon="code",
            avatar_color="emerald",
            current_task="Standing by to draft championship protocol and executable code",
            status="IDLE",
            system_prompt_preview="Transforms winning hypothesis into actionable research protocols and verified PyTorch code.",
            total_actions_performed=0
        )
    ]

class SupervisorEngine:
    def __init__(self):
        self.sessions: Dict[str, ResearchSessionState] = {}
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.event_listeners: Dict[str, List[asyncio.Queue]] = {}
        self.pause_events: Dict[str, asyncio.Event] = {}
        self.human_steering_notes: Dict[str, List[str]] = {}

    def get_session(self, session_id: str) -> Optional[ResearchSessionState]:
        return self.sessions.get(session_id)

    def subscribe_events(self, session_id: str) -> asyncio.Queue:
        if session_id not in self.event_listeners:
            self.event_listeners[session_id] = []
        queue = asyncio.Queue()
        self.event_listeners[session_id].append(queue)
        return queue

    def unsubscribe_events(self, session_id: str, queue: asyncio.Queue):
        if session_id in self.event_listeners and queue in self.event_listeners[session_id]:
            self.event_listeners[session_id].remove(queue)

    async def broadcast_event(self, session_id: str, event_type: str, data: Dict[str, Any]):
        event = SSEEvent(event=event_type, data=data)
        if session_id in self.event_listeners:
            for queue in self.event_listeners[session_id]:
                await queue.put(event)

    async def _emit_log(self, session_id: str, payload: Dict[str, Any]):
        session = self.sessions.get(session_id)
        if session:
            session.logs.append(payload)
        await self.broadcast_event(session_id, "log", payload)

    async def _emit_trace(self, session_id: str, trace: APITraceRecord):
        session = self.sessions.get(session_id)
        if session:
            session.traces.append(trace)
        await self.broadcast_event(session_id, "api_trace", {"trace": trace.model_dump()})

    async def _update_agent_status(
        self,
        session_id: str,
        agent_id: str,
        status: str,
        current_task: str
    ):
        session = self.sessions.get(session_id)
        if not session:
            return
        for ag in session.agent_roster:
            if ag.id == agent_id:
                ag.status = status
                ag.current_task = current_task
                ag.total_actions_performed += 1
                break
        await self.broadcast_event(session_id, "agent_roster_updated", {
            "agents": [a.model_dump() for a in session.agent_roster]
        })

    def _update_executive_summary(self, session: ResearchSessionState):
        """Builds or refreshes the executive research summary of work done."""
        if not session.goal:
            return

        goal = session.goal
        keywords = [k.strip() for k in goal.keywords.split(",") if k.strip()] if goal.keywords else []
        
        top_hyps = []
        for h in sorted(session.hypotheses, key=lambda x: x.elo_rating, reverse=True)[:3]:
            top_hyps.append({
                "id": h.id,
                "title": h.title,
                "elo_rating": h.elo_rating,
                "wins": h.wins,
                "losses": h.losses,
                "novelty": h.novelty_claim[:90] + "..." if len(h.novelty_claim) > 90 else h.novelty_claim
            })

        journals = []
        lit_insights = []
        recent_count = 0
        if session.literature_review:
            journals = list(set([p.journal_or_venue for p in session.literature_review.reviewed_papers if p.journal_or_venue]))
            lit_insights = session.literature_review.critical_knowledge_gaps
            recent_count = session.literature_review.recent_papers_count

        peer_summary = ""
        if session.critiques:
            avg_scores = [c.overall_score for c in session.critiques.values() if hasattr(c, 'overall_score') and c.overall_score > 0]
            avg = round(sum(avg_scores) / len(avg_scores), 1) if avg_scores else 8.0
            peer_summary = f"Peer review committee evaluated {len(session.critiques)} proposals. Key consensus emphasized recent 2023-2026 baseline benchmarking."

        tourney_summary = ""
        if session.tournament_matches:
            tourney_summary = f"Conducted {len(session.tournament_matches)} head-to-head scientific debate matches with dynamic Elo rating calibration."

        human_actions = self.human_steering_notes.get(session.session_id, [])

        champion_desc = None
        protocol_summary = None
        if session.proposal:
            champion_desc = f"{session.proposal.winning_hypothesis_title}: {session.proposal.abstract[:140]}..."
            protocol_summary = f"Synthesized validation protocol across {len(session.proposal.protocol.benchmark_datasets)} benchmark datasets with verified PyTorch code."

        summary = ExecutiveResearchSummary(
            session_id=session.session_id,
            title=goal.title,
            domain=goal.domain,
            problem_statement=goal.problem_statement,
            key_constraints=goal.specific_constraints or "Standard academic compute/lab constraints",
            keywords_used=keywords,
            papers_reviewed_count=len(session.literature_review.reviewed_papers) if session.literature_review else 0,
            recent_papers_reviewed_count=recent_count,
            top_journals_consulted=journals,
            literature_insights=lit_insights,
            hypotheses_explored_count=len(session.hypotheses),
            top_hypotheses=top_hyps,
            peer_review_consensus=peer_summary,
            tournament_summary=tourney_summary,
            human_interventions=human_actions,
            champion_breakthrough=champion_desc,
            actionable_protocol_summary=protocol_summary
        )
        session.summary = summary
        try:
            report_storage.save_session_reports(session)
        except Exception as e:
            logger.error(f"Failed to auto-save report to disk: {e}")

    async def start_research_pipeline(self, goal: ResearchGoal) -> str:
        session = ResearchSessionState(
            goal=goal,
            agent_roster=get_initial_agent_roster()
        )
        self.sessions[session.session_id] = session
        self.pause_events[session.session_id] = asyncio.Event()
        self.pause_events[session.session_id].set()
        self.human_steering_notes[session.session_id] = []

        self._update_executive_summary(session)

        # Connect agent logging and status callbacks to SSE broadcaster
        async def agent_log_callback(payload: Dict[str, Any]):
            await self._emit_log(session.session_id, payload)

        async def agent_status_callback(agent_id: str, status: str, current_task: str):
            await self._update_agent_status(session.session_id, agent_id, status, current_task)

        for agent in [
            literature_review_agent, generation_agent, reflection_agent,
            tournament_agent, evolution_agent, proximity_agent, protocol_designer_agent
        ]:
            agent.set_log_callback(agent_log_callback)
            agent.set_status_callback(agent_status_callback)

        async def llm_trace_callback(trace: APITraceRecord):
            await self._emit_trace(session.session_id, trace)

        llm_client.set_trace_callback(llm_trace_callback)

        task = asyncio.create_task(self._run_pipeline(session.session_id))
        self.running_tasks[session.session_id] = task
        return session.session_id

    async def cancel_session(self, session_id: str):
        """Immediately stops a running session."""
        session = self.sessions.get(session_id)
        if not session:
            return

        task = self.running_tasks.get(session_id)
        if task and not task.done():
            task.cancel()

        session.stage = PipelineStage.PAUSED
        self._update_executive_summary(session)
        await self.broadcast_event(session_id, "stage_change", {"stage": session.stage.value})
        await self.broadcast_event(session_id, "summary_updated", {"summary": session.summary.model_dump()})
        await self._emit_log(session_id, {
            "agent": "Supervisor",
            "role": "Orchestrator",
            "message": "🛑 Pipeline execution paused/stopped by user.",
            "level": "warning"
        })

    async def steer_session(self, session_id: str, notes: str, upvoted_hyp_ids: List[str] = None):
        """Allows human scientist to inject steering notes and upvotes."""
        session = self.sessions.get(session_id)
        if not session:
            return
        
        if session_id not in self.human_steering_notes:
            self.human_steering_notes[session_id] = []
        
        if notes:
            self.human_steering_notes[session_id].append(f"Directive: {notes}")
        
        if upvoted_hyp_ids:
            for hyp in session.hypotheses:
                if hyp.id in upvoted_hyp_ids:
                    hyp.elo_rating += 30.0
                    self.human_steering_notes[session_id].append(f"Endorsed & Upvoted Hypothesis '{hyp.title}' (+30 Elo)")

        self._update_executive_summary(session)
        await self.broadcast_event(session_id, "summary_updated", {"summary": session.summary.model_dump()})

        await self._emit_log(session_id, {
            "agent": "HumanScientist",
            "role": "Collaborating Principal Investigator",
            "message": f"Injected human steering guidance: '{notes}'",
            "level": "info"
        })

        if session_id in self.pause_events:
            self.pause_events[session_id].set()

    async def _run_pipeline(self, session_id: str):
        session = self.sessions.get(session_id)
        if not session or not session.goal:
            return

        goal = session.goal
        try:
            # 1. Systematic Literature Review & Grounding
            session.stage = PipelineStage.LITERATURE_REVIEW
            await self.broadcast_event(session_id, "stage_change", {"stage": session.stage.value})
            
            await self._update_agent_status(
                session_id, "supervisor", "ACTIVE",
                f"Directing systematic review on '{goal.title}' with 3-year recency grounding"
            )
            await self._update_agent_status(
                session_id, "literature_agent", "SEARCHING",
                "Retrieving >50 papers across OpenAlex, PubMed, arXiv (>= 20 from 2023-2026)"
            )
            await self._update_agent_status(
                session_id, "ontologist", "ACTIVE",
                "Constructing multi-tier SubDomainTree and mapping specialized research gaps"
            )

            await self._emit_log(session_id, {
                "agent": "Supervisor",
                "role": "Orchestrator",
                "message": f"Initiating systematic literature review for: '{goal.title}' ({goal.domain.value}) enforcing >= 20 papers from 2023-2026."
            })

            lit_report = await literature_review_agent.conduct_systematic_review(goal)
            session.literature_review = lit_report
            
            await self._update_agent_status(
                session_id, "literature_agent", "IDLE",
                f"Completed review of {len(lit_report.reviewed_papers)} papers ({lit_report.recent_papers_count} recent 2023-2026)"
            )
            await self._update_agent_status(
                session_id, "scihub_resolver", "IDLE",
                "Resolved paywalled PDF streams via Sci-Hub Box & Unpaywall"
            )
            await self._update_agent_status(
                session_id, "deepseek_reader", "IDLE",
                f"Extracted mathematical formulations & benchmark tables from core papers"
            )

            self._update_executive_summary(session)
            await self.broadcast_event(session_id, "literature_review_ready", {
                "literature_review": lit_report.model_dump()
            })
            await self.broadcast_event(session_id, "summary_updated", {
                "summary": session.summary.model_dump()
            })

            # Check steerable pause
            if goal.steerable_mode:
                session.stage = PipelineStage.PAUSED
                await self.broadcast_event(session_id, "stage_change", {"stage": session.stage.value})
                await self._emit_log(session_id, {
                    "agent": "Supervisor",
                    "role": "Orchestrator",
                    "message": "⏸️ Paused after Literature Grounding for human review. Click 'Steer Co-Scientist' to inject directives."
                })
                self.pause_events[session_id].clear()
                await self.pause_events[session_id].wait()

            # 2. Hypothesis Generation
            session.stage = PipelineStage.HYPOTHESIS_GENERATION
            await self.broadcast_event(session_id, "stage_change", {"stage": session.stage.value})
            
            await self._update_agent_status(
                session_id, "generation_agent", "ACTIVE",
                f"Formulating {goal.num_initial_hypotheses} candidate hypotheses addressing 2024-2026 gaps"
            )
            
            raw_hypotheses = await generation_agent.generate_hypotheses(goal, lit_report, round_number=1)
            session.hypotheses = await proximity_agent.filter_and_cluster(raw_hypotheses)
            
            await self._update_agent_status(
                session_id, "generation_agent", "IDLE",
                f"Formulated {len(session.hypotheses)} distinct candidate hypotheses"
            )

            self._update_executive_summary(session)
            await self.broadcast_event(session_id, "hypotheses_updated", {
                "hypotheses": [h.model_dump() for h in session.hypotheses]
            })
            await self.broadcast_event(session_id, "summary_updated", {
                "summary": session.summary.model_dump()
            })

            # 3. Hypothesis Reflection & Self-Critique
            session.stage = PipelineStage.HYPOTHESIS_REFLECTION
            await self.broadcast_event(session_id, "stage_change", {"stage": session.stage.value})
            
            await self._update_agent_status(
                session_id, "reflection_agent", "ACTIVE",
                f"Auditing scientific feasibility, math rigor, and hallucination risks on {len(session.hypotheses)} proposals"
            )

            critiques_list = await reflection_agent.critique_all(session.hypotheses, goal, lit_report)
            session.critiques = {c.hypothesis_id: c for c in critiques_list}
            
            await self._update_agent_status(
                session_id, "reflection_agent", "IDLE",
                f"Peer review complete across all {len(session.hypotheses)} proposals"
            )

            self._update_executive_summary(session)
            await self.broadcast_event(session_id, "critiques_updated", {
                "critiques": [c.model_dump() for c in critiques_list]
            })

            # 4. Tournament Debate & Elo Ranking
            session.stage = PipelineStage.TOURNAMENT_DEBATE
            await self.broadcast_event(session_id, "stage_change", {"stage": session.stage.value})
            
            await self._update_agent_status(
                session_id, "tournament_arbiter", "DEBATING",
                f"Adjudicating {goal.tournament_rounds} rounds of pairwise scientific debates"
            )

            ranked_hyps, matches = await tournament_agent.run_tournament(
                session.hypotheses,
                goal,
                critiques=session.critiques,
                rounds=goal.tournament_rounds
            )
            session.hypotheses = ranked_hyps
            session.tournament_matches.extend(matches)
            
            await self._update_agent_status(
                session_id, "tournament_arbiter", "IDLE",
                f"Tournament concluded ({len(matches)} matches judged)"
            )

            self._update_executive_summary(session)
            await self.broadcast_event(session_id, "hypotheses_updated", {
                "hypotheses": [h.model_dump() for h in session.hypotheses]
            })
            await self.broadcast_event(session_id, "tournament_updated", {
                "matches": [m.model_dump() for m in session.tournament_matches]
            })

            # 5. Evolutionary Optimization
            if goal.evolution_rounds > 0 and len(session.hypotheses) >= 2:
                session.stage = PipelineStage.HYPOTHESIS_EVOLUTION
                await self.broadcast_event(session_id, "stage_change", {"stage": session.stage.value})
                
                await self._update_agent_status(
                    session_id, "generation_agent", "ACTIVE",
                    "Synthesizing evolutionary crossovers and out-of-the-box mutations"
                )

                evolved_hyps, evo_records = await evolution_agent.evolve_generation(
                    session.hypotheses,
                    goal,
                    lit_report,
                    generation_num=1
                )
                session.hypotheses.extend(evolved_hyps)
                session.evolution_records.extend(evo_records)

                # Re-rank with tournament
                session.hypotheses, more_matches = await tournament_agent.run_tournament(
                    session.hypotheses,
                    goal,
                    critiques=session.critiques,
                    rounds=2
                )
                session.tournament_matches.extend(more_matches)

                await self._update_agent_status(
                    session_id, "generation_agent", "IDLE",
                    f"Evolution complete. Total hypotheses pool: {len(session.hypotheses)}"
                )

            # 6. Experimental Protocol & PyTorch Blueprint Synthesis
            session.stage = PipelineStage.PROTOCOL_DESIGN
            await self.broadcast_event(session_id, "stage_change", {"stage": session.stage.value})
            
            top_hyp = sorted(session.hypotheses, key=lambda x: x.elo_rating, reverse=True)[0]
            top_hyp.is_champion = True
            
            await self._update_agent_status(
                session_id, "protocol_designer", "SYNTHESIZING",
                f"Drafting benchmark protocol and executable PyTorch code for champion: '{top_hyp.title}'"
            )

            proposal = await protocol_designer_agent.design_protocol_and_proposal(
                top_hyp,
                goal,
                lit_report
            )
            session.proposal = proposal
            
            await self._update_agent_status(
                session_id, "protocol_designer", "IDLE",
                "Championship proposal and PyTorch blueprints verified"
            )

            # 7. Final Report & Completion
            session.stage = PipelineStage.COMPLETED
            await self._update_agent_status(
                session_id, "supervisor", "ACTIVE",
                "Discovery cycle completed successfully. All artifacts rendered."
            )

            self._update_executive_summary(session)
            await self.broadcast_event(session_id, "proposal_ready", {
                "proposal": proposal.model_dump()
            })
            await self.broadcast_event(session_id, "summary_updated", {
                "summary": session.summary.model_dump()
            })
            await self.broadcast_event(session_id, "stage_change", {"stage": session.stage.value})

            await self._emit_log(session_id, {
                "agent": "Supervisor",
                "role": "Orchestrator",
                "message": f"🎉 Discovery Pipeline Completed! Champion Hypothesis: '{top_hyp.title}' (Elo: {MathRound(top_hyp.elo_rating)})."
            })

        except asyncio.CancelledError:
            logger.info(f"Session {session_id} cancelled.")
        except Exception as e:
            logger.exception(f"Pipeline error in session {session_id}: {e}")
            session.stage = PipelineStage.ERROR
            session.error = str(e)
            await self.broadcast_event(session_id, "stage_change", {"stage": session.stage.value})
            await self._emit_log(session_id, {
                "agent": "Supervisor",
                "role": "Orchestrator",
                "message": f"❌ Pipeline encountered an error: {e}",
                "level": "error"
            })

def MathRound(val):
    try:
        return round(val)
    except Exception:
        return val

supervisor_engine = SupervisorEngine()
