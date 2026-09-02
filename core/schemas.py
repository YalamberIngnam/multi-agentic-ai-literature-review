from enum import Enum
from typing import List, Dict, Optional, Any, Literal
from pydantic import BaseModel, Field
import uuid
import datetime

class ResearchDomain(str, Enum):
    DATA_SCIENCE_AI = "data_science_ai"
    BIOMEDICAL = "biomedical"
    CHEMISTRY_MATERIALS = "chemistry_materials"
    PHYSICS_CLIMATE = "physics_climate"
    GENERAL_SCIENCE = "general_science"


class PipelineStage(str, Enum):
    IDLE = "idle"
    LITERATURE_REVIEW = "literature_review"
    HYPOTHESIS_GENERATION = "hypothesis_generation"
    HYPOTHESIS_REFLECTION = "hypothesis_reflection"
    TOURNAMENT_DEBATE = "tournament_debate"
    HYPOTHESIS_EVOLUTION = "hypothesis_evolution"
    PROTOCOL_DESIGN = "protocol_design"
    REPORT_SYNTHESIS = "report_synthesis"
    COMPLETED = "completed"
    PAUSED = "paused"
    ERROR = "error"


class TargetDeliverable(str, Enum):
    FULL_REPORT = "full_report"
    EXPERIMENTAL_PROTOCOL = "experimental_protocol"
    CODE_BLUEPRINT = "code_blueprint"


class PaperEvidence(BaseModel):
    title: str
    authors: str = ""
    year: str = "2024"
    publication_epoch: Literal["recent_frontier", "foundational_cornerstone"] = "recent_frontier"
    is_recent: bool = True  # True if published in 2023, 2024, 2025, or 2026
    journal_or_venue: str = ""  # e.g. Nature, Science, Cell, NeurIPS, IEEE TPAMI, ICML, Lancet
    url: str = ""
    doi: Optional[str] = None
    citation_count: Optional[int] = None
    is_verified: bool = True
    verification_source: str = "OpenAlex / CrossRef / PubMed"
    open_access: bool = False
    is_paywalled: bool = False
    resolved_via_scihub: bool = False
    methodology_summary: str = ""
    key_findings: str = ""
    relevance_to_hypothesis: str = ""  # How this paper directly supports or motivates the hypothesis


class PaperSearchRequest(BaseModel):
    query: str
    keywords: Optional[str] = ""
    domain: ResearchDomain = ResearchDomain.DATA_SCIENCE_AI
    venue_filter: Optional[str] = None
    max_results: int = 50


class SubDomainBranch(BaseModel):
    name: str  # e.g. "Medical Imaging & Radiomics", "Clinical NLP & EHR"
    description: str
    representative_scoping_papers: List[str] = Field(default_factory=list)
    recent_frontier_papers_count: int = 0
    sub_domain_gaps: List[str] = Field(default_factory=list)
    standard_benchmarks: List[str] = Field(default_factory=list)


class SubDomainTreeNode(BaseModel):
    id: str
    name: str
    category: str
    description: str
    active_subtopics: List[str] = Field(default_factory=list)
    recent_key_papers: List[str] = Field(default_factory=list)
    critical_gaps: List[str] = Field(default_factory=list)
    benchmarks: List[str] = Field(default_factory=list)
    children: List["SubDomainTreeNode"] = Field(default_factory=list)


class SubDomainTree(BaseModel):
    root_domain: str
    summary: str
    branches: List[SubDomainTreeNode] = Field(default_factory=list)
    mermaid_diagram: str = ""


class SectorWorkProfile(BaseModel):
    sector_id: str
    sector_name: str
    sub_domain: str
    what_is_being_done: str
    how_it_is_being_done_methods: List[str] = Field(default_factory=list)
    datasets_and_benchmarks_used: List[str] = Field(default_factory=list)
    systematic_and_scoping_reviews: List[PaperEvidence] = Field(default_factory=list)
    research_gap_papers: List[PaperEvidence] = Field(default_factory=list)
    latest_frontier_papers_2024_2026: List[PaperEvidence] = Field(default_factory=list)
    empirical_bottlenecks: List[str] = Field(default_factory=list)
    lead_research_labs: List[str] = Field(default_factory=list)


class DomainSectorExtractionReport(BaseModel):
    domain: str
    executive_methodology_landscape: str
    sectors: List[SectorWorkProfile] = Field(default_factory=list)
    global_dataset_registry: List[Dict[str, str]] = Field(default_factory=list)
    total_systematic_reviews: int = 0
    total_scoping_papers: int = 0
    total_gap_papers: int = 0
    total_latest_papers: int = 0


class DomainExplorerRequest(BaseModel):
    query: str
    domain: ResearchDomain = ResearchDomain.DATA_SCIENCE_AI
    keywords: Optional[str] = ""


class DomainExplorerResponse(BaseModel):
    domain: str
    overview: str
    subdomain_tree: SubDomainTree
    sector_matrix: Optional[DomainSectorExtractionReport] = None
    trending_topics_2024_2026: List[str] = Field(default_factory=list)
    active_research_labs: List[str] = Field(default_factory=list)
    open_unsolved_challenges: List[str] = Field(default_factory=list)
    recommended_recent_papers: List[PaperEvidence] = Field(default_factory=list)


class FullTextPaperAnalysis(BaseModel):
    doi: str
    title: str
    authors: str = ""
    journal: str = ""
    source_resolver: str = "Sci-Hub Mirror / Unpaywall / EuropePMC"
    is_paywalled: bool = True
    full_text_retrieved: bool = True
    executive_line_by_line_findings: str
    methodology_deep_dive: str
    mathematical_formulations_and_losses: List[str] = Field(default_factory=list)
    quantitative_benchmark_results: Dict[str, Any] = Field(default_factory=dict)
    limitations_and_unsolved_questions: List[str] = Field(default_factory=list)


class LiteratureReviewReport(BaseModel):
    topic: str
    executive_synthesis: str
    state_of_the_art_landscape: str
    critical_knowledge_gaps: List[str] = Field(default_factory=list)
    consensus_vs_controversies: str = ""
    thematic_clusters: Dict[str, List[str]] = Field(default_factory=dict)
    scoping_reviews_found: List[PaperEvidence] = Field(default_factory=list)
    sub_domain_branches: List[SubDomainBranch] = Field(default_factory=list)
    subdomain_tree: Optional[SubDomainTree] = None
    sector_matrix: Optional[DomainSectorExtractionReport] = None
    full_text_analyses: List[FullTextPaperAnalysis] = Field(default_factory=list)
    reviewed_papers: List[PaperEvidence] = Field(default_factory=list)
    search_keywords_used: List[str] = Field(default_factory=list)
    recent_papers_count: int = 0
    foundational_papers_count: int = 0


class ResearchGoal(BaseModel):
    title: str
    domain: ResearchDomain = ResearchDomain.DATA_SCIENCE_AI
    problem_statement: str
    background_context: Optional[str] = ""
    keywords: Optional[str] = ""
    specific_constraints: Optional[str] = ""
    available_resources: Optional[str] = ""
    target_deliverable: TargetDeliverable = TargetDeliverable.FULL_REPORT
    num_initial_hypotheses: int = 5
    tournament_rounds: int = 4
    evolution_rounds: int = 1
    num_papers_to_review: int = 50
    enable_subdomain_drilldown: bool = True
    deep_read_full_text: bool = True
    steerable_mode: bool = False
    custom_papers: List[PaperEvidence] = Field(default_factory=list)


class Hypothesis(BaseModel):
    id: str = Field(default_factory=lambda: f"hyp-{uuid.uuid4().hex[:8]}")
    title: str
    summary: str
    mechanistic_rationale: str
    novelty_claim: str
    predicted_outcome: str
    domain_specific_details: Dict[str, Any] = Field(default_factory=dict)
    supporting_evidence: List[PaperEvidence] = Field(default_factory=list)
    counter_evidence_or_risks: List[str] = Field(default_factory=list)
    elo_rating: float = 1200.0
    wins: int = 0
    losses: int = 0
    generation_round: int = 1
    parent_hypothesis_ids: List[str] = Field(default_factory=list)
    code_blueprint: Optional[str] = None
    is_champion: bool = False


class CritiquePerspective(BaseModel):
    reviewer_role: str  # e.g. "The Skeptic & Methodologist", "The AI & Domain Specialist", "The Feasibility & Resource Auditor"
    strengths: List[str]
    weaknesses: List[str]
    scientific_soundness: float = Field(default=8.0, ge=1.0, le=10.0)
    novelty: float = Field(default=8.0, ge=1.0, le=10.0)
    testability: float = Field(default=8.0, ge=1.0, le=10.0)
    feasibility: float = Field(default=8.0, ge=1.0, le=10.0)
    impact: float = Field(default=8.0, ge=1.0, le=10.0)
    improvement_recommendations: List[str] = Field(default_factory=list)


class HypothesisCritique(BaseModel):
    hypothesis_id: str
    perspectives: List[CritiquePerspective] = Field(default_factory=list)
    overall_score: float = Field(default=8.0, ge=1.0, le=10.0)
    consensus_verdict: str = ""
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    novelty_score: float = Field(default=8.0, ge=1.0, le=10.0)
    scientific_feasibility_score: float = Field(default=8.0, ge=1.0, le=10.0)
    clarity_score: float = Field(default=8.0, ge=1.0, le=10.0)
    hallucination_risk: str = "Low"
    suggested_improvements: List[str] = Field(default_factory=list)


class TournamentMatch(BaseModel):
    id: str = Field(default_factory=lambda: f"match-{uuid.uuid4().hex[:8]}")
    round_number: int = 1
    round_num: int = 1
    hypothesis_a_id: str = ""
    hyp1_id: str = ""
    hypothesis_b_id: str = ""
    hyp2_id: str = ""
    hypothesis_a_title: str = ""
    hyp1_title: str = ""
    hypothesis_b_title: str = ""
    hyp2_title: str = ""
    winner_id: str = ""
    winner_title: str = ""
    judge_rationale: str = ""
    arbiter_reasoning: str = ""
    debate_transcript: str = ""
    elo_delta: float = 16.0
    new_elo_a: float = 1200.0
    new_elo_b: float = 1200.0
    margin_of_victory: float = 1.0
    timestamp: str = Field(default_factory=lambda: datetime.datetime.now().strftime("%H:%M:%S"))


class EvolutionStrategy(str, Enum):
    CROSSOVER = "crossover"
    MUTATION = "mutation"
    OUT_OF_THE_BOX = "out_of_the_box"
    CRITIQUE_REPAIR = "critique_repair"
    HUMAN_STEERED = "human_steered"


class EvolutionRecord(BaseModel):
    new_hypothesis_id: str
    parent_ids: List[str] = Field(default_factory=list)
    strategy: EvolutionStrategy = EvolutionStrategy.MUTATION
    evolution_rationale: str = ""
    modifications_made: List[str] = Field(default_factory=list)
    generation: int = 1
    operation: str = "mutation"
    rationale: str = ""


class ExperimentalProtocol(BaseModel):
    id: str = Field(default_factory=lambda: f"proto-{uuid.uuid4().hex[:8]}")
    hypothesis_id: str = ""
    protocol_title: str = ""
    overview: str = ""
    objective: str = ""
    prerequisites_or_datasets: List[str] = Field(default_factory=list)
    prerequisites_and_hardware: str = ""
    benchmark_datasets: List[str] = Field(default_factory=list)
    baselines_and_controls: List[str] = Field(default_factory=list)
    baseline_methods_to_compare: List[str] = Field(default_factory=list)
    step_by_step_procedure: List[str] = Field(default_factory=list)
    detailed_step_by_step: List[str] = Field(default_factory=list)
    evaluation_metrics_and_statistical_tests: List[str] = Field(default_factory=list)
    potential_pitfalls_and_mitigations: List[str] = Field(default_factory=list)
    expected_failure_modes_and_mitigations: List[str] = Field(default_factory=list)
    executable_python_code: Optional[str] = None
    code_snippet: Optional[str] = None


class ResearchProposal(BaseModel):
    id: str = Field(default_factory=lambda: f"prop-{uuid.uuid4().hex[:8]}")
    title: str
    abstract: str
    domain: ResearchDomain
    specific_aims: List[str]
    background_and_significance: str
    winning_hypothesis_id: str
    winning_hypothesis_title: str
    protocol: ExperimentalProtocol
    expected_impact: str
    estimated_resource_budget: str
    created_at: str = ""


class ExecutiveResearchSummary(BaseModel):
    session_id: str
    title: str
    domain: ResearchDomain
    problem_statement: str
    key_constraints: str
    keywords_used: List[str] = Field(default_factory=list)
    papers_reviewed_count: int = 0
    recent_papers_reviewed_count: int = 0
    top_journals_consulted: List[str] = Field(default_factory=list)
    literature_insights: List[str] = Field(default_factory=list)
    hypotheses_explored_count: int = 0
    top_hypotheses: List[Dict[str, Any]] = Field(default_factory=list)
    peer_review_consensus: str = ""
    tournament_summary: str = ""
    human_interventions: List[str] = Field(default_factory=list)
    champion_breakthrough: Optional[str] = None
    actionable_protocol_summary: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


class APITraceRecord(BaseModel):
    id: str = Field(default_factory=lambda: f"trace-{uuid.uuid4().hex[:8]}")
    timestamp: str = Field(default_factory=lambda: datetime.datetime.now().strftime("%H:%M:%S"))
    agent_name: str
    agent_role: str = ""
    action_type: str = "LLM_CALL"
    provider: str = "nvidia"
    model_name: str = "moonshotai/kimi-k3"
    endpoint_or_url: str = ""
    system_instruction: Optional[str] = None
    prompt: str = ""
    schema_name: Optional[str] = None
    schema_def_json: Optional[str] = None
    temperature: float = 0.7
    request_payload: Optional[Dict[str, Any]] = None
    raw_response: str = ""
    parsed_output_preview: Optional[str] = None
    duration_ms: int = 0
    status: str = "SUCCESS"
    error_message: Optional[str] = None


class AgentPersona(BaseModel):
    id: str
    name: str
    role: str
    avatar_icon: str = "bot"
    avatar_color: str = "cyan"
    current_task: str = "Standing by for research objectives"
    status: Literal["IDLE", "ACTIVE", "SEARCHING", "READING_FULL_TEXT", "DEBATING", "SYNTHESIZING"] = "IDLE"
    system_prompt_preview: str = ""
    total_actions_performed: int = 0


class GraphNodeType(str, Enum):
    GOAL = "goal"
    CLUSTER = "cluster"
    PAPER = "paper"
    GAP = "gap"
    HYPOTHESIS = "hypothesis"
    CHAMPION = "champion"


class GraphNode(BaseModel):
    id: str
    label: str
    type: GraphNodeType
    group: str = ""
    citations: Optional[int] = None
    venue: Optional[str] = None
    score: Optional[float] = None
    details: str = ""
    url: Optional[str] = None
    doi: Optional[str] = None


class GraphLink(BaseModel):
    source: str
    target: str
    label: str = ""
    weight: float = 1.0


class KnowledgeGraphResponse(BaseModel):
    nodes: List[GraphNode] = Field(default_factory=list)
    links: List[GraphLink] = Field(default_factory=list)
    total_nodes: int = 0
    total_links: int = 0


class ResearchSessionState(BaseModel):
    session_id: str = Field(default_factory=lambda: f"sess-{uuid.uuid4().hex[:8]}")
    goal: Optional[ResearchGoal] = None
    stage: PipelineStage = PipelineStage.IDLE
    current_round: int = 0
    literature_review: Optional[LiteratureReviewReport] = None
    hypotheses: List[Hypothesis] = Field(default_factory=list)
    critiques: Dict[str, HypothesisCritique] = Field(default_factory=dict)
    tournament_matches: List[TournamentMatch] = Field(default_factory=list)
    evolution_records: List[EvolutionRecord] = Field(default_factory=list)
    proposal: Optional[ResearchProposal] = None
    summary: Optional[ExecutiveResearchSummary] = None
    traces: List[APITraceRecord] = Field(default_factory=list)
    logs: List[Dict[str, Any]] = Field(default_factory=list)
    agent_roster: List[AgentPersona] = Field(default_factory=list)
    error: Optional[str] = None


class SSEEvent(BaseModel):
    event: str
    data: Dict[str, Any]
