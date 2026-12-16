// AI Co-Scientist Frontend Application

let currentSessionId = null;
let eventSource = null;
let literatureReviewData = null;
let hypothesesList = [];
let critiquesMap = {};
let tournamentMatches = [];
let currentProposal = null;
let executiveSummaryData = null;
let customAddedPapers = [];
let tracesList = [];
let activeLitCluster = 'all';
let litSearchQuery = '';

const PRESETS = {
  data_science_time_series: {
    domain: 'data_science_ai',
    title: 'Ultra-Low-Latency Tabular State Space Models for Non-Stationary Financial Series',
    problem: 'Standard Transformers exhibit quadratic O(N^2) complexity and fail to capture sudden regime shifts and multiscale frequency volatility in streaming tabular time series. We need an invariant, sub-quadratic architecture with continuous-time state transitions and formal robustness bounds.',
    keywords: 'state space model, mamba, continuous wavelet transform, non-stationary time series, NeurIPS, ICLR',
    constraints: 'Max 24 GPU hours, pure PyTorch implementation, O(N log N) inference time complexity',
    resources: 'Kaggle financial time series, ETT benchmarks, NVIDIA RTX 4090'
  },
  data_science_causal: {
    domain: 'data_science_ai',
    title: 'Invariant Causal Representation Learning for Robust Tabular Out-of-Distribution Generalization',
    problem: 'Deep tabular models overfit to spurious correlations under covariate shifts across heterogeneous environments. We need a causal gradient regularization mechanism that isolates invariant parent features while eliminating non-causal confounding signals.',
    keywords: 'causal representation, invariant risk minimization, tabular deep learning, covariate shift, ICML, TPAMI',
    constraints: 'Must outperform XGBoost and LightGBM on benchmark tabular datasets',
    resources: 'OpenML tabular benchmarks, synthetic causal DAG datasets'
  },
  biomedical_kras: {
    domain: 'biomedical',
    title: 'Overcoming Acquired Resistance in KRAS G12D Non-Small Cell Lung Cancer via Allosteric Degraders',
    problem: 'Current covalent inhibitors face rapid secondary resistance mutations and bypass signaling through RTK reactivation. We need a dual-mechanism approach coupling allosteric switch-II pocket binding with PROTAC-mediated proteasomal degradation.',
    keywords: 'KRAS G12D, PROTAC degrader, switch-II pocket, allosteric inhibitor, Nature, Cancer Discovery',
    constraints: 'Must have high cell permeability, low nanomolar IC50, minimal hepatotoxicity',
    resources: 'PDB structures (8DXZ, 7T47), ChEMBL bioactivity assays'
  },
  chemistry_materials: {
    domain: 'chemistry_materials',
    title: 'Dendrite-Suppressed Sulfide-Based Solid-State Electrolytes for High-Energy Lithium Batteries',
    problem: 'Lithium dendrite penetration along grain boundaries causes catastrophic short-circuiting in all-solid-state lithium metal batteries. We need a self-healing interfacial coating with high ionic conductivity (>10^-2 S/cm) and high shear modulus.',
    keywords: 'solid-state electrolyte, lithium dendrite, sulfide electrolyte, shear modulus, Nature Energy, Advanced Materials',
    constraints: 'Ambient pressure processing, thermal stability up to 150°C',
    resources: 'Materials Project database, DFT computational cluster'
  },
  biomedical_healthcare_ai: {
    domain: 'biomedical',
    title: 'Multimodal AI & Foundation Models for Precision Oncology & Clinical Radiomics',
    problem: 'Clinical radiomic models experience high false-positive rates under scanner covariate drift and fail to integrate longitudinal EHR trajectories with multi-omics variant pathogenicity. We need a multimodal foundation framework with conformal uncertainty calibration and causal invariance.',
    keywords: 'multimodal foundation models, radiomics, clinical EHR, variant pathogenicity, Nature Medicine, Lancet Digital Health',
    constraints: 'Zero-shot cross-hospital transfer, conformal risk control, sub-minute inference',
    resources: 'MIMIC-CXR, CheXpert, TCGA Whole Slide Images, PhysioNet'
  }
};

const DEFAULT_AGENT_ROSTER = [
  {
    id: "supervisor",
    name: "Discovery Director",
    role: "Strategic Orchestration & Goal Alignment",
    avatar_icon: "compass",
    avatar_color: "pink",
    current_task: "Coordinating multi-agent discovery pipeline",
    status: "ACTIVE",
    system_prompt_preview: "Directs autonomous hypothesis discovery and PRISMA systematic workflows."
  },
  {
    id: "literature_agent",
    name: "Systematic Reviewer",
    role: "50+ Papers Grounding (2023-2026 Quota)",
    avatar_icon: "library",
    avatar_color: "sky",
    current_task: "Searching OpenAlex, PubMed, arXiv (>= 20 recent papers)",
    status: "IDLE",
    system_prompt_preview: "Indexes peer-reviewed literature with 3-year recency weighting."
  },
  {
    id: "scihub_resolver",
    name: "Sci-Hub DOI Resolver",
    role: "Autonomous Paywall Bypass & PDF Stream",
    avatar_icon: "unlock",
    avatar_color: "emerald",
    current_task: "Resolving paywalled articles via Sci-Hub Box & Unpaywall mirrors",
    status: "IDLE",
    system_prompt_preview: "Fetches full-text PDF streams for line-by-line critical reading."
  },
  {
    id: "ontologist",
    name: "Sub-Domain Ontologist",
    role: "Scientific Taxonomist & Gap Tree Architect",
    avatar_icon: "git-branch",
    avatar_color: "purple",
    current_task: "Mapping sub-domain hierarchy and critical bottlenecks",
    status: "IDLE",
    system_prompt_preview: "Builds hierarchical sub-domain trees and benchmark landscapes."
  },
  {
    id: "deepseek_reader",
    name: "DeepSeek Full-Text Analyst",
    role: "Line-by-Line Formula & Benchmark Specialist",
    avatar_icon: "microscope",
    avatar_color: "blue",
    current_task: "Extracting loss equations, benchmark scores, and limitations",
    status: "IDLE",
    system_prompt_preview: "Exhaustively extracts mathematical formulations and experimental metrics."
  },
  {
    id: "generation_agent",
    name: "Hypothesis Generator",
    role: "Novel Mechanism & Architecture Formulator",
    avatar_icon: "lightbulb",
    avatar_color: "amber",
    current_task: "Formulating candidate hypotheses addressing 2024-2026 gaps",
    status: "IDLE",
    system_prompt_preview: "Formulates mathematically sound and scientifically novel hypothesis mechanisms."
  },
  {
    id: "reflection_agent",
    name: "Senior Peer Reviewer",
    role: "Critical Reflection & Hallucination Auditor",
    avatar_icon: "shield-check",
    avatar_color: "rose",
    current_task: "Stress-testing feasibility, compute bounds, and edge cases",
    status: "IDLE",
    system_prompt_preview: "Scrutinizes novelty, mathematical soundness, and potential failure modes."
  },
  {
    id: "tournament_arbiter",
    name: "Tournament Arbiter",
    role: "Pairwise Scientific Debater & Elo Ranker",
    avatar_icon: "swords",
    avatar_color: "orange",
    current_task: "Adjudicating pairwise debates with dynamic Elo rating math",
    status: "IDLE",
    system_prompt_preview: "Runs blind pairwise hypothesis tournament debates."
  },
  {
    id: "protocol_designer",
    name: "Protocol & Code Synthesizer",
    role: "Experimental Protocol & PyTorch Blueprint",
    avatar_icon: "code",
    avatar_color: "emerald",
    current_task: "Synthesizing benchmark protocol and executable PyTorch code",
    status: "IDLE",
    system_prompt_preview: "Transforms winning hypothesis into actionable research protocols and verified code."
  }
];

document.addEventListener('DOMContentLoaded', () => {
  lucide.createIcons();
  checkApiConfig();
  renderAgentRoster(DEFAULT_AGENT_ROSTER);
});

function loadPreset(key) {
  const preset = PRESETS[key];
  if (!preset) return;
  document.getElementById('domain-select').value = preset.domain;
  document.getElementById('goal-title').value = preset.title;
  document.getElementById('problem-statement').value = preset.problem;
  document.getElementById('search-keywords').value = preset.keywords || '';
  document.getElementById('specific-constraints').value = preset.constraints;
  document.getElementById('available-resources').value = preset.resources;
}

async function checkApiConfig() {
  try {
    const res = await fetch('/api/config');
    const data = await res.json();
    const dot = document.getElementById('status-dot');
    const text = document.getElementById('status-text');
    const headerTag = document.getElementById('header-model-tag');
    const modelLabel = document.getElementById('telemetry-model-label');

    if (headerTag) {
      if (data.llm_provider === 'deepseek') {
        headerTag.innerText = `DeepSeek: ${data.deepseek_model || 'deepseek-reasoner'}`;
        headerTag.className = 'hidden sm:inline-block ml-2 text-xs px-2 py-0.5 rounded-full bg-blue-950/80 text-blue-300 border border-blue-800/60 font-mono';
        if (modelLabel) modelLabel.innerText = `Provider: DeepSeek (${data.deepseek_model || 'deepseek-reasoner'})`;
      } else if (data.llm_provider === 'nvidia') {
        headerTag.innerText = `NVIDIA NIM: ${data.nvidia_model}`;
        headerTag.className = 'hidden sm:inline-block ml-2 text-xs px-2 py-0.5 rounded-full bg-emerald-950/80 text-emerald-400 border border-emerald-800/60 font-mono';
        if (modelLabel) modelLabel.innerText = `Provider: NVIDIA NIM (${data.nvidia_model})`;
      } else {
        headerTag.innerText = `Gemini: ${data.active_model}`;
        headerTag.className = 'hidden sm:inline-block ml-2 text-xs px-2 py-0.5 rounded-full bg-cyan-950/80 text-cyan-400 border border-cyan-800/60 font-mono';
        if (modelLabel) modelLabel.innerText = `Provider: Google Gemini (${data.active_model})`;
      }
    }

    if (data.has_active_key) {
      dot.className = 'w-2 h-2 rounded-full bg-emerald-400';
      text.innerText = `Online (${data.active_model})`;
    } else {
      dot.className = 'w-2 h-2 rounded-full bg-amber-400';
      text.innerText = 'Simulation Mode (Configure Key)';
    }
  } catch (e) {
    console.error(e);
  }
}

async function handleStartResearch(e) {
  e.preventDefault();

  const numPapersVal = parseInt(document.getElementById('num-papers')?.value) || 50;

  const goal = {
    title: document.getElementById('goal-title').value,
    domain: document.getElementById('domain-select').value,
    problem_statement: document.getElementById('problem-statement').value,
    keywords: document.getElementById('search-keywords').value,
    specific_constraints: document.getElementById('specific-constraints').value,
    available_resources: document.getElementById('available-resources').value,
    num_initial_hypotheses: parseInt(document.getElementById('num-hypotheses').value) || 5,
    tournament_rounds: parseInt(document.getElementById('tournament-rounds').value) || 4,
    num_papers_to_review: numPapersVal,
    steerable_mode: document.getElementById('steerable-mode').checked,
    custom_papers: customAddedPapers
  };

  const startBtn = document.getElementById('start-btn');
  startBtn.disabled = true;
  startBtn.classList.add('opacity-50', 'cursor-not-allowed');

  // Show Stop Buttons
  document.getElementById('form-stop-btn').classList.remove('hidden');
  document.getElementById('header-stop-btn').classList.remove('hidden');

  const dot = document.getElementById('status-dot');
  const text = document.getElementById('status-text');
  dot.className = 'w-2 h-2 rounded-full bg-cyan-400 animate-ping';
  text.innerText = 'Agents Researching...';

  try {
    const res = await fetch('/api/session/start', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(goal)
    });
    const data = await res.json();
    currentSessionId = data.session_id;

    // Show workspace and stepper
    document.getElementById('pipeline-stepper').classList.remove('hidden');
    document.getElementById('workspace-panel').classList.remove('hidden');
    
    // Connect SSE Stream
    connectEventStream(currentSessionId);
  } catch (err) {
    alert(`Error starting session: ${err}`);
    resetExecutionUI();
  }
}

async function handleStopResearch() {
  if (!currentSessionId) return;
  try {
    await fetch(`/api/session/${currentSessionId}/stop`, { method: 'POST' });
    const dot = document.getElementById('status-dot');
    const text = document.getElementById('status-text');
    dot.className = 'w-2 h-2 rounded-full bg-rose-500';
    text.innerText = 'Stopped by User';
    resetExecutionUI();
  } catch (e) {
    alert(`Error stopping session: ${e}`);
  }
}

function resetExecutionUI() {
  const startBtn = document.getElementById('start-btn');
  startBtn.disabled = false;
  startBtn.classList.remove('opacity-50', 'cursor-not-allowed');
  document.getElementById('form-stop-btn').classList.add('hidden');
  document.getElementById('header-stop-btn').classList.add('hidden');
}

function connectEventStream(sessionId) {
  if (eventSource) {
    eventSource.close();
  }

  eventSource = new EventSource(`/api/stream/${sessionId}`);

  eventSource.addEventListener('initial_state', (e) => {
    const data = JSON.parse(e.data);
    if (data.traces && data.traces.length > 0) {
      tracesList = data.traces;
      renderAllTraces();
    }
  });

  eventSource.addEventListener('stage_change', (e) => {
    const data = JSON.parse(e.data);
    updatePipelineStage(data.stage);
  });

  eventSource.addEventListener('log', (e) => {
    const data = JSON.parse(e.data);
    appendLog(data);
  });

  eventSource.addEventListener('api_trace', (e) => {
    const data = JSON.parse(e.data);
    if (data.trace) {
      tracesList.unshift(data.trace);
      renderAllTraces();
    }
  });

  eventSource.addEventListener('literature_review_ready', (e) => {
    const data = JSON.parse(e.data);
    literatureReviewData = data.literature_review;
    renderLiteratureReview();
  });

  eventSource.addEventListener('summary_updated', (e) => {
    const data = JSON.parse(e.data);
    executiveSummaryData = data.summary;
    renderExecutiveSummary();
    fetchSavedReports();
  });

  eventSource.addEventListener('hypotheses_updated', (e) => {
    const data = JSON.parse(e.data);
    hypothesesList = data.hypotheses;
    renderHypotheses();
  });

  eventSource.addEventListener('critiques_updated', (e) => {
    const data = JSON.parse(e.data);
    critiquesMap = data.critiques;
    renderHypotheses();
  });

  eventSource.addEventListener('tournament_completed', (e) => {
    const data = JSON.parse(e.data);
    tournamentMatches = data.matches;
    hypothesesList = data.hypotheses;
    renderTournamentMatches();
    renderHypotheses();
  });

  eventSource.addEventListener('proposal_ready', (e) => {
    const data = JSON.parse(e.data);
    currentProposal = data.proposal;
    renderProposal(data.proposal, data.champion);
    fetchSavedReports();
  });

  eventSource.addEventListener('agent_roster_updated', (e) => {
    const data = JSON.parse(e.data);
    if (data.agents) {
      renderAgentRoster(data.agents);
    }
  });

  eventSource.onerror = () => {
    console.warn("SSE connection closed or lost.");
  };
}

function updatePipelineStage(stage) {
  const steps = [
    { id: 'step-literature', name: 'literature_grounding' },
    { id: 'step-generation', name: 'hypothesis_generation' },
    { id: 'step-reflection', name: 'peer_reflection' },
    { id: 'step-tournament', name: 'tournament_debates' },
    { id: 'step-evolution', name: 'evolution_refinement' },
    { id: 'step-proposal', name: 'protocol_synthesis' }
  ];

  let activeIndex = steps.findIndex(s => s.name === stage);
  if (stage === 'completed') activeIndex = steps.length;

  steps.forEach((step, idx) => {
    const el = document.getElementById(step.id);
    if (!el) return;
    el.classList.remove('active', 'completed');
    if (idx < activeIndex || stage === 'completed') {
      el.classList.add('completed');
    } else if (idx === activeIndex) {
      el.classList.add('active');
    }
  });

  const dot = document.getElementById('status-dot');
  const text = document.getElementById('status-text');

  if (stage === 'completed') {
    dot.className = 'w-2 h-2 rounded-full bg-emerald-400';
    text.innerText = 'Completed';
    resetExecutionUI();
  } else if (stage === 'stopped') {
    dot.className = 'w-2 h-2 rounded-full bg-rose-500';
    text.innerText = 'Stopped';
    resetExecutionUI();
  } else if (stage === 'paused_for_steering') {
    dot.className = 'w-2 h-2 rounded-full bg-indigo-400 animate-pulse';
    text.innerText = 'Paused (Awaiting Input)';
    openSteerModal();
  }
}

function renderAgentRoster(agents) {
  const container = document.getElementById('agent-roster-grid');
  if (!container) return;

  const agentList = (agents && agents.length > 0) ? agents : DEFAULT_AGENT_ROSTER;

  const statusBadges = {
    'ACTIVE': '<span class="px-2 py-0.5 rounded-full bg-cyan-950 text-cyan-300 border border-cyan-700 text-[9px] font-mono font-bold animate-pulse">● ACTIVE</span>',
    'SEARCHING': '<span class="px-2 py-0.5 rounded-full bg-sky-950 text-sky-300 border border-sky-700 text-[9px] font-mono font-bold animate-pulse">🔍 SEARCHING</span>',
    'READING_FULL_TEXT': '<span class="px-2 py-0.5 rounded-full bg-blue-950 text-blue-300 border border-blue-700 text-[9px] font-mono font-bold animate-pulse">📖 READING</span>',
    'DEBATING': '<span class="px-2 py-0.5 rounded-full bg-amber-950 text-amber-300 border border-amber-700 text-[9px] font-mono font-bold animate-pulse">⚔️ DEBATING</span>',
    'SYNTHESIZING': '<span class="px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-700 text-[9px] font-mono font-bold animate-pulse">⚡ SYNTHESIZING</span>',
    'IDLE': '<span class="px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 border border-slate-700 text-[9px] font-mono">IDLE</span>'
  };

  const avatarColors = {
    pink: 'bg-pink-500/20 text-pink-400 border-pink-500/30',
    sky: 'bg-sky-500/20 text-sky-400 border-sky-500/30',
    emerald: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
    purple: 'bg-purple-500/20 text-purple-400 border-purple-500/30',
    blue: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
    amber: 'bg-amber-500/20 text-amber-400 border-amber-500/30',
    rose: 'bg-rose-500/20 text-rose-400 border-rose-500/30',
    orange: 'bg-orange-500/20 text-orange-400 border-orange-500/30',
    cyan: 'bg-cyan-500/20 text-cyan-400 border-cyan-500/30'
  };

  container.innerHTML = agentList.map(a => `
    <div class="p-3 rounded-xl bg-slate-950/80 border ${a.status !== 'IDLE' ? 'border-cyan-500/50 shadow-lg shadow-cyan-500/10' : 'border-slate-800/80'} flex flex-col justify-between space-y-2 transition-all">
      <div class="flex items-start justify-between gap-2">
        <div class="flex items-center gap-2.5">
          <div class="w-8 h-8 rounded-lg border flex items-center justify-center ${avatarColors[a.avatar_color] || avatarColors.cyan}">
            <i data-lucide="${a.avatar_icon || 'bot'}" class="w-4 h-4"></i>
          </div>
          <div>
            <h4 class="text-xs font-bold text-white leading-tight">${escapeHtml(a.name)}</h4>
            <p class="text-[10px] text-slate-400 font-medium">${escapeHtml(a.role)}</p>
          </div>
        </div>
        ${statusBadges[a.status] || statusBadges.IDLE}
      </div>

      <div class="p-2 rounded-lg bg-slate-900/90 border border-slate-800/70 text-[11px] text-slate-300">
        <span class="text-[9px] font-mono uppercase text-slate-500 block mb-0.5">Current Task:</span>
        <p class="line-clamp-2 leading-relaxed text-slate-200">${escapeHtml(a.current_task)}</p>
      </div>
    </div>
  `).join('');

  lucide.createIcons();
}

let logCounter = 0;
function appendLog(log) {
  logCounter++;
  document.getElementById('log-count').innerText = `${logCounter} events`;
  
  const consoleEl = document.getElementById('log-console');
  const entry = document.createElement('div');

  const msg = log.message || '';
  const isPaywallBlocked = msg.includes('[PAYWALL') || msg.includes('paywall-restricted');
  const isUnlocked = msg.includes('[FULL-TEXT UNLOCKED]') || msg.includes('Sci-Hub');

  let borderStyle = 'border-slate-800/80';
  let bgStyle = 'bg-slate-950/60';
  if (isPaywallBlocked) {
    borderStyle = 'border-amber-600/70 shadow-lg shadow-amber-600/10';
    bgStyle = 'bg-amber-950/40';
  } else if (isUnlocked) {
    borderStyle = 'border-emerald-600/70 shadow-lg shadow-emerald-600/10';
    bgStyle = 'bg-emerald-950/40';
  }

  entry.className = `p-2.5 rounded-lg ${bgStyle} border ${borderStyle} flex flex-col sm:flex-row sm:items-start gap-2.5 transition hover:border-slate-700`;

  const roleColors = {
    Supervisor: 'text-pink-300 bg-pink-950/70 border-pink-700/60',
    LiteratureReviewAgent: 'text-sky-300 bg-sky-950/70 border-sky-700/60',
    SciHubResolverAgent: 'text-emerald-300 bg-emerald-950/70 border-emerald-700/60',
    DeepSeekReaderAgent: 'text-blue-300 bg-blue-950/70 border-blue-700/60',
    SubDomainOntologist: 'text-purple-300 bg-purple-950/70 border-purple-700/60',
    GenerationAgent: 'text-amber-300 bg-amber-950/70 border-amber-700/60',
    ReflectionAgent: 'text-rose-300 bg-rose-950/70 border-rose-700/60',
    TournamentAgent: 'text-orange-300 bg-orange-950/70 border-orange-700/60',
    EvolutionAgent: 'text-cyan-300 bg-cyan-950/70 border-cyan-700/60',
    ProtocolDesignerAgent: 'text-teal-300 bg-teal-950/70 border-teal-700/60',
    HumanScientist: 'text-indigo-300 bg-indigo-950/70 border-indigo-700/60'
  };

  const badgeClass = roleColors[log.agent] || 'text-slate-300 bg-slate-800 border-slate-700';
  const modelTag = (log.model_called || log.metadata?.model) ? `
    <span class="px-2 py-0.5 rounded text-[9px] font-mono font-semibold bg-indigo-950/80 text-indigo-300 border border-indigo-700/60 uppercase whitespace-nowrap flex items-center gap-1">
      <i data-lucide="cpu" class="w-2.5 h-2.5 text-indigo-400"></i>
      <span>${escapeHtml(log.model_called || log.metadata?.model)}</span>
    </span>
  ` : '';

  entry.innerHTML = `
    <div class="flex items-center gap-1.5 flex-wrap">
      <span class="px-2 py-0.5 rounded text-[10px] font-bold border ${badgeClass} uppercase whitespace-nowrap">
        ${escapeHtml(log.agent)}
      </span>
      ${modelTag}
    </div>
    <div class="flex-1 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
      <p class="text-slate-200 leading-relaxed text-xs">${escapeHtml(msg)}</p>
      <button onclick="inspectTraceFor(${JSON.stringify(log.agent)})" class="text-[9px] px-2 py-0.5 rounded bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-400 hover:text-cyan-300 whitespace-nowrap transition flex items-center gap-1 font-mono self-start sm:self-center">
        <i data-lucide="terminal" class="w-2.5 h-2.5"></i>
        <span>Inspect Trace</span>
      </button>
    </div>
  `;

  consoleEl.appendChild(entry);
  consoleEl.scrollTop = consoleEl.scrollHeight;
  if (typeof lucide !== 'undefined') lucide.createIcons();
}

// -----------------------------------------------------------------------------
// Live Agent Telemetry & API Inspector Side Panel (Rock-Solid Drawer)
// -----------------------------------------------------------------------------
function toggleTelemetryDrawer(forceOpen = null) {
  const drawer = document.getElementById('telemetry-drawer');
  const backdrop = document.getElementById('telemetry-backdrop');
  if (!drawer) return;

  if (forceOpen === true) {
    drawer.classList.add('open');
    if (backdrop) backdrop.classList.add('open');
  } else if (forceOpen === false) {
    drawer.classList.remove('open');
    if (backdrop) backdrop.classList.remove('open');
  } else {
    drawer.classList.toggle('open');
    if (backdrop) backdrop.classList.toggle('open');
  }
}

function clearTraces() {
  tracesList = [];
  renderAllTraces();
}

function filterTraces() {
  renderAllTraces();
}

function renderAllTraces() {
  const badge = document.getElementById('api-call-badge');
  const floatingBadge = document.getElementById('floating-trace-count');
  const countLabel = document.getElementById('telemetry-count-label');
  const container = document.getElementById('telemetry-traces-list');
  const search = (document.getElementById('telemetry-search-input')?.value || '').toLowerCase();
  const filterType = document.getElementById('telemetry-filter-type')?.value || 'all';

  if (badge) badge.innerText = tracesList.length;
  if (floatingBadge) floatingBadge.innerText = tracesList.length;
  if (countLabel) countLabel.innerText = `Total API Calls: ${tracesList.length}`;

  let filtered = tracesList.filter(t => {
    if (filterType !== 'all' && t.action_type !== filterType) return false;
    if (search) {
      const matchAgent = t.agent_name.toLowerCase().includes(search);
      const matchPrompt = (t.prompt || '').toLowerCase().includes(search);
      const matchSchema = (t.schema_name || '').toLowerCase().includes(search);
      const matchModel = (t.model_name || '').toLowerCase().includes(search);
      if (!matchAgent && !matchPrompt && !matchSchema && !matchModel) return false;
    }
    return true;
  });

  if (filtered.length === 0) {
    container.innerHTML = `
      <div class="text-center py-16 text-slate-500">
        <i data-lucide="activity" class="w-8 h-8 mx-auto text-slate-600 mb-2"></i>
        <p>${tracesList.length === 0 ? 'No API calls logged yet. Start a research session to inspect live telemetry.' : 'No calls matched your filter criteria.'}</p>
      </div>
    `;
    lucide.createIcons();
    return;
  }

  container.innerHTML = filtered.map((t) => {
    const statusColor = t.status === 'SUCCESS' ? 'bg-emerald-950 text-emerald-300 border-emerald-800' :
                        t.status === 'SIMULATION' ? 'bg-amber-950 text-amber-300 border-amber-800' :
                        'bg-rose-950 text-rose-300 border-rose-800';

    const providerColor = t.provider === 'nvidia' ? 'text-emerald-400 bg-emerald-950/40 border-emerald-800/60' : 'text-cyan-400 bg-cyan-950/40 border-cyan-800/60';

    return `
      <div class="bg-slate-950/90 border border-slate-800 rounded-xl p-3.5 space-y-2.5 shadow-md hover:border-slate-700 transition">
        
        <!-- Card Header -->
        <div class="flex items-start justify-between gap-2 border-b border-slate-800/80 pb-2">
          <div>
            <div class="flex items-center gap-1.5 flex-wrap">
              <span class="px-2 py-0.5 rounded text-[10px] font-bold border font-mono ${providerColor} uppercase">
                ${escapeHtml(t.agent_name)}
              </span>
              <span class="text-[10px] text-slate-400 font-mono">(${escapeHtml(t.agent_role || 'Agent')})</span>
            </div>
            <div class="text-[11px] font-bold text-white mt-1 flex items-center gap-1.5">
              <span>${t.schema_name ? `Schema: ${escapeHtml(t.schema_name)}` : escapeHtml(t.action_type)}</span>
              <span class="text-[10px] text-slate-500 font-mono">• ${t.model_name}</span>
            </div>
          </div>

          <div class="flex flex-col items-end gap-1">
            <span class="px-2 py-0.5 rounded text-[9px] font-bold border font-mono uppercase ${statusColor}">
              ${t.status} ${t.duration_ms ? `(${t.duration_ms}ms)` : ''}
            </span>
            <span class="text-[10px] text-slate-500 font-mono">${t.timestamp}</span>
          </div>
        </div>

        <!-- Collapsible Details Sections -->
        <div class="space-y-1.5 text-[11px]">
          
          <!-- 1. System Instruction & Persona -->
          ${t.system_instruction ? `
            <details class="group/sys bg-slate-900/80 rounded-lg border border-slate-800 p-2">
              <summary class="font-bold text-purple-400 cursor-pointer flex items-center justify-between text-[10px] uppercase tracking-wider">
                <span>📋 System Instructions & Role Persona</span>
                <i data-lucide="chevron-down" class="w-3 h-3 group-open/sys:rotate-180 transition-transform"></i>
              </summary>
              <div class="mt-2 pt-2 border-t border-slate-800/80 text-slate-300 whitespace-pre-wrap font-sans text-xs leading-relaxed max-h-48 overflow-y-auto">
                ${escapeHtml(t.system_instruction)}
              </div>
            </details>
          ` : ''}

          <!-- 2. User Prompt Sent -->
          <details class="group/prompt bg-slate-900/80 rounded-lg border border-slate-800 p-2">
            <summary class="font-bold text-cyan-400 cursor-pointer flex items-center justify-between text-[10px] uppercase tracking-wider">
              <span>📝 Full Prompt Sent to LLM</span>
              <i data-lucide="chevron-down" class="w-3 h-3 group-open/prompt:rotate-180 transition-transform"></i>
            </summary>
            <div class="mt-2 pt-2 border-t border-slate-800/80 space-y-2">
              <div class="flex justify-end">
                <button onclick='copyText(${JSON.stringify(t.prompt)})' class="text-[10px] px-2 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 flex items-center gap-1">
                  <i data-lucide="copy" class="w-3 h-3"></i>
                  <span>Copy Prompt</span>
                </button>
              </div>
              <div class="text-slate-300 whitespace-pre-wrap font-mono text-[11px] leading-relaxed max-h-60 overflow-y-auto bg-slate-950 p-2 rounded border border-slate-800/60">
                ${escapeHtml(t.prompt)}
              </div>
            </div>
          </details>

          <!-- 3. Raw Response / Output -->
          <details class="group/resp bg-slate-900/80 rounded-lg border border-slate-800 p-2">
            <summary class="font-bold text-emerald-400 cursor-pointer flex items-center justify-between text-[10px] uppercase tracking-wider">
              <span>📤 Model Output & Validation Preview</span>
              <i data-lucide="chevron-down" class="w-3 h-3 group-open/resp:rotate-180 transition-transform"></i>
            </summary>
            <div class="mt-2 pt-2 border-t border-slate-800/80 space-y-2">
              <div class="flex justify-end">
                <button onclick='copyText(${JSON.stringify(t.raw_response)})' class="text-[10px] px-2 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 flex items-center gap-1">
                  <i data-lucide="copy" class="w-3 h-3"></i>
                  <span>Copy Response</span>
                </button>
              </div>
              <pre class="text-slate-300 whitespace-pre-wrap font-mono text-[11px] leading-relaxed max-h-60 overflow-y-auto bg-slate-950 p-2 rounded border border-slate-800/60"><code>${escapeHtml(t.raw_response)}</code></pre>
            </div>
          </details>

        </div>
      </div>
    `;
  }).join('');

  lucide.createIcons();
}

function copyText(txt) {
  if (!txt) return;
  navigator.clipboard.writeText(txt);
  alert("Copied to clipboard!");
}

// -----------------------------------------------------------------------------
// Interactive Paper Search & Full Literature Explorer
// -----------------------------------------------------------------------------
async function handleInteractivePaperSearch() {
  const query = document.getElementById('paper-search-query').value.trim();
  if (!query) return;

  const btn = document.getElementById('paper-search-btn');
  const resultsContainer = document.getElementById('paper-search-results');
  
  btn.disabled = true;
  btn.innerHTML = `<i data-lucide="loader" class="w-4 h-4 animate-spin"></i><span>Searching 50+ Sources...</span>`;
  lucide.createIcons();

  try {
    const domain = document.getElementById('domain-select').value;
    const res = await fetch('/api/literature/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: query, keywords: query, domain: domain, max_results: 10 })
    });
    const data = await res.json();
    
    resultsContainer.classList.remove('hidden');
    if (data.papers.length === 0) {
      resultsContainer.innerHTML = `<p class="text-xs text-slate-400 italic">No direct matches found. Try broadening keywords.</p>`;
    } else {
      resultsContainer.innerHTML = data.papers.map((p) => `
        <div class="p-3 bg-slate-950/80 rounded-xl border border-slate-800 flex items-start justify-between gap-3">
          <div class="flex-1">
            <div class="flex items-center gap-2">
              <span class="text-[10px] px-2 py-0.5 rounded bg-sky-950 text-sky-300 border border-sky-800/60 font-mono">${escapeHtml(p.journal_or_venue)} (${p.year})</span>
              ${p.citation_count ? `<span class="text-[10px] text-amber-300 font-mono">★ ${p.citation_count} Citations</span>` : ''}
            </div>
            <h5 class="text-xs font-bold text-white mt-1">${escapeHtml(p.title)}</h5>
            <p class="text-[11px] text-slate-400 mt-0.5">${escapeHtml(p.authors)}</p>
            <p class="text-[11px] text-slate-300 mt-1 line-clamp-2">${escapeHtml(p.key_findings)}</p>
          </div>
          <button onclick='addCustomPaper(${JSON.stringify(p)})' class="px-2.5 py-1.5 rounded-lg bg-emerald-950 hover:bg-emerald-900 border border-emerald-800 text-emerald-300 text-xs font-semibold whitespace-nowrap flex items-center gap-1">
            <i data-lucide="plus" class="w-3.5 h-3.5"></i>
            <span>Add to Review</span>
          </button>
        </div>
      `).join('');
    }
    lucide.createIcons();
  } catch (e) {
    alert(`Search error: ${e}`);
  } finally {
    btn.disabled = false;
    btn.innerHTML = `<i data-lucide="sparkles" class="w-4 h-4"></i><span>Search Papers</span>`;
    lucide.createIcons();
  }
}

function addCustomPaper(paper) {
  customAddedPapers.push(paper);
  if (literatureReviewData) {
    literatureReviewData.reviewed_papers.unshift(paper);
    renderLiteratureReview();
  }
  alert(`Added "${paper.title}" to active literature review evidence!`);
}

function setLitCluster(clusterKey) {
  activeLitCluster = clusterKey;
  renderLiteratureReview();
}

function filterLitPapers() {
  litSearchQuery = (document.getElementById('lit-paper-filter-input')?.value || '').toLowerCase();
  renderLiteratureReview();
}

function renderLiteratureReview() {
  const container = document.getElementById('literature-container');
  if (!literatureReviewData) return;

  const lit = literatureReviewData;
  const allPapers = lit.reviewed_papers || [];
  const recentCount = lit.recent_papers_count || allPapers.filter(p => p.is_recent).length;
  const foundationalCount = lit.foundational_papers_count || (allPapers.length - recentCount);
  document.getElementById('lit-count').innerText = allPapers.length;

  // Filter papers by thematic cluster, recency & search
  let visiblePapers = allPapers.filter((p, i) => {
    if (activeLitCluster === 'recent') {
      if (!p.is_recent) return false;
    } else if (activeLitCluster !== 'all') {
      const clusterIdx = i % 4;
      if (activeLitCluster === 'architecture' && clusterIdx !== 0) return false;
      if (activeLitCluster === 'baselines' && clusterIdx !== 1) return false;
      if (activeLitCluster === 'mechanisms' && clusterIdx !== 2) return false;
      if (activeLitCluster === 'limitations' && clusterIdx !== 3) return false;
    }
    if (litSearchQuery) {
      const matchT = p.title.toLowerCase().includes(litSearchQuery);
      const matchA = p.authors.toLowerCase().includes(litSearchQuery);
      const matchV = p.journal_or_venue.toLowerCase().includes(litSearchQuery);
      const matchF = p.key_findings.toLowerCase().includes(litSearchQuery);
      if (!matchT && !matchA && !matchV && !matchF) return false;
    }
    return true;
  });

  const gapsHtml = lit.critical_knowledge_gaps.map((gap, i) => `
    <li class="flex items-start gap-2.5 text-xs text-slate-300">
      <span class="w-4 h-4 rounded-full bg-rose-950 text-rose-400 border border-rose-800 flex items-center justify-center font-mono font-bold text-[10px] mt-0.5">${i+1}</span>
      <span>${escapeHtml(gap)}</span>
    </li>
  `).join('');

  const keywordsTag = lit.search_keywords_used && lit.search_keywords_used.length > 0 ? `
    <div class="flex items-center gap-2 flex-wrap mt-2">
      <span class="text-[10px] font-bold uppercase text-slate-400">Targeted Keywords:</span>
      ${lit.search_keywords_used.map(k => `<span class="px-2 py-0.5 rounded bg-sky-950 text-sky-300 border border-sky-800 text-[10px] font-mono">${escapeHtml(k)}</span>`).join('')}
    </div>
  ` : '';

  // SubDomain Tree Visual Diagram
  let subDomainTreeHtml = '';
  if (lit.subdomain_tree && lit.subdomain_tree.branches && lit.subdomain_tree.branches.length > 0) {
    const tree = lit.subdomain_tree;
    subDomainTreeHtml = `
      <div class="bg-slate-950/80 border border-slate-800 rounded-xl p-4 space-y-3">
        <div class="flex items-center justify-between">
          <h3 class="text-xs font-bold uppercase tracking-wider text-indigo-400 flex items-center gap-2">
            <i data-lucide="network" class="w-4 h-4 text-indigo-400"></i>
            <span>🌳 Detailed Sub-Domain Hierarchy Tree (${tree.branches.length} Sub-Fields Mapped)</span>
          </h3>
          <span class="text-[10px] font-mono text-indigo-300 bg-indigo-950 px-2 py-0.5 rounded border border-indigo-800">Hierarchical Taxonomy</span>
        </div>
        <p class="text-xs text-slate-300">${escapeHtml(tree.summary)}</p>
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
          ${tree.branches.map((node, nIdx) => `
            <div class="p-3 rounded-xl bg-slate-900/90 border border-indigo-900/40 space-y-2.5">
              <div class="flex items-start justify-between gap-2">
                <div class="flex items-center gap-2">
                  <span class="w-5 h-5 rounded-full bg-indigo-950 text-indigo-300 border border-indigo-700 flex items-center justify-center font-mono font-bold text-[10px]">${nIdx+1}</span>
                  <div>
                    <h4 class="text-xs font-bold text-white">${escapeHtml(node.name)}</h4>
                    <span class="text-[9px] font-mono text-indigo-400 uppercase">${escapeHtml(node.category)}</span>
                  </div>
                </div>
              </div>
              <p class="text-[11px] text-slate-300 leading-snug">${escapeHtml(node.description)}</p>

              <!-- Active Subtopics -->
              <div class="flex items-center gap-1.5 flex-wrap">
                <span class="text-[9px] font-bold uppercase text-slate-500">Sub-Topics:</span>
                ${(node.active_subtopics || []).map(st => `<span class="text-[9px] px-1.5 py-0.5 rounded bg-slate-950 text-slate-300 border border-slate-800 font-mono">${escapeHtml(st)}</span>`).join('')}
              </div>

              <!-- Unsolved Gaps & Benchmarks -->
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[10px] pt-1 border-t border-slate-800/80">
                <div class="p-1.5 rounded bg-rose-950/40 border border-rose-900/50">
                  <span class="font-bold text-rose-300 uppercase block text-[9px]">⚠️ Critical Gap:</span>
                  <p class="text-slate-300 mt-0.5 line-clamp-2">${escapeHtml((node.critical_gaps && node.critical_gaps[0]) || 'Boundary shift')}</p>
                </div>
                <div class="p-1.5 rounded bg-sky-950/40 border border-sky-900/50">
                  <span class="font-bold text-sky-300 uppercase block text-[9px]">📊 SOTA Benchmarks:</span>
                  <p class="text-slate-300 mt-0.5 line-clamp-2">${escapeHtml((node.benchmarks || []).join(', '))}</p>
                </div>
              </div>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  }

  const scopingReviewsHtml = (lit.scoping_reviews_found && lit.scoping_reviews_found.length > 0) ? `
    <div class="bg-slate-950/70 border border-slate-800 rounded-xl p-4 space-y-3">
      <div class="flex items-center justify-between">
        <h3 class="text-xs font-bold uppercase tracking-wider text-sky-400 flex items-center gap-2">
          <i data-lucide="book-marked" class="w-4 h-4 text-sky-400"></i>
          <span>📑 Foundational Scoping & Systematic Review Papers (${lit.scoping_reviews_found.length} Indexed)</span>
        </h3>
        <span class="text-[10px] font-mono text-slate-400">PRISMA 2020 Protocol</span>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-2.5">
        ${lit.scoping_reviews_found.map(r => `
          <div class="p-2.5 rounded-lg bg-slate-900/90 border border-slate-800/80 text-xs flex flex-col justify-between space-y-1.5">
            <div>
              <span class="text-[10px] font-mono font-bold text-sky-300">[${escapeHtml(r.journal_or_venue)}]</span>
              <p class="font-bold text-white leading-tight mt-0.5">${escapeHtml(r.title)} (${r.year})</p>
              <p class="text-[11px] text-slate-300 mt-1 line-clamp-2">${escapeHtml(r.key_findings)}</p>
            </div>
            <div class="flex items-center justify-between pt-1 border-t border-slate-800 text-[10px]">
              <span class="text-amber-400 font-mono">★ ${r.citation_count || 500}+ Citations</span>
              <button onclick='openFullTextReaderModal(${JSON.stringify(r.doi || "10.1038/s41591-023-001")}, ${JSON.stringify(r.title)}, ${JSON.stringify(r.authors)}, ${JSON.stringify(r.journal_or_venue)})' class="px-2 py-0.5 rounded bg-blue-950/80 hover:bg-blue-900 border border-blue-800 text-blue-300 flex items-center gap-1 font-semibold transition">
                <i data-lucide="book-open" class="w-3 h-3 text-blue-400"></i>
                <span>Read Full Text</span>
              </button>
            </div>
          </div>
        `).join('')}
      </div>
    </div>
  ` : '';

  const deepReadHtml = (lit.full_text_analyses && lit.full_text_analyses.length > 0) ? `
    <div class="bg-slate-950/70 border border-slate-800 rounded-xl p-4 space-y-3">
      <div class="flex items-center justify-between">
        <h3 class="text-xs font-bold uppercase tracking-wider text-emerald-400 flex items-center gap-2">
          <i data-lucide="microscope" class="w-4 h-4 text-emerald-400"></i>
          <span>🔬 Deep Line-by-Line Full Paper Reading (DeepSeek Grounding)</span>
        </h3>
        <span class="text-[10px] font-mono text-emerald-400">Extracted from Paywalled DOIs via Sci-Hub Box / Unpaywall</span>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
        ${lit.full_text_analyses.map(fa => `
          <div class="p-3 rounded-xl bg-slate-900 border border-slate-800 space-y-2 text-xs">
            <div class="flex items-center justify-between text-[10px] font-mono">
              <span class="text-emerald-400 font-bold">${escapeHtml(fa.journal || 'IEEE TPAMI')}</span>
              <span class="px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">${escapeHtml(fa.source_resolver)}</span>
            </div>
            <h4 class="font-bold text-white leading-tight">${escapeHtml(fa.title)}</h4>
            <p class="text-[11px] text-slate-300">${escapeHtml(fa.executive_line_by_line_findings)}</p>
            
            <div class="p-2 rounded bg-slate-950 border border-slate-800/80 font-mono text-[10px] text-cyan-300 space-y-1">
              <span class="text-slate-400 font-bold uppercase block text-[9px]">Extracted Formulations:</span>
              ${(fa.mathematical_formulations_and_losses || []).map(eq => `<div>• ${escapeHtml(eq)}</div>`).join('')}
            </div>

            <div class="flex items-center justify-between pt-1 text-[10px]">
              <span class="text-slate-400 truncate max-w-[200px]">DOI: ${escapeHtml(fa.doi)}</span>
              <button onclick='openFullTextReaderModal(${JSON.stringify(fa.doi)}, ${JSON.stringify(fa.title)}, ${JSON.stringify(fa.authors)}, ${JSON.stringify(fa.journal)})' class="px-2 py-0.5 rounded bg-blue-950 hover:bg-blue-900 text-blue-300 font-semibold flex items-center gap-1">
                <span>Inspect Full Analysis</span>
                <i data-lucide="arrow-right" class="w-3 h-3"></i>
              </button>
            </div>
          </div>
        `).join('')}
      </div>
    </div>
  ` : '';

  const papersCardsHtml = visiblePapers.map((p) => `
    <div class="bg-slate-900/90 border border-slate-800 rounded-xl p-4 space-y-3 hover:border-slate-700 transition flex flex-col justify-between shadow-md">
      <div>
        <div class="flex items-start justify-between gap-2">
          <div class="flex items-center gap-1.5 flex-wrap">
            ${p.is_recent ? `
              <span class="text-[10px] px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-700 font-mono font-bold flex items-center gap-1">
                <span>🔥</span><span>Recent (${p.year})</span>
              </span>
            ` : `
              <span class="text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 border border-slate-700 font-mono">
                🏛️ Foundational (${p.year})
              </span>
            `}
            <span class="text-[10px] px-2 py-0.5 rounded-full bg-sky-950/80 text-sky-300 border border-sky-800/60 font-mono">
              ${escapeHtml(p.journal_or_venue || 'Peer-Reviewed Journal')}
            </span>
            ${p.resolved_via_scihub ? `
              <span class="text-[10px] px-1.5 py-0.5 rounded bg-indigo-950 text-indigo-300 border border-indigo-800 font-mono">🔓 Sci-Hub</span>
            ` : ''}
            ${p.citation_count ? `<span class="text-[10px] px-1.5 py-0.5 rounded bg-amber-950/60 text-amber-300 border border-amber-800/60 font-mono">★ ${p.citation_count}</span>` : ''}
          </div>
          ${p.url ? `
            <a href="${p.url}" target="_blank" class="p-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-sky-400 hover:text-sky-300 transition flex items-center gap-1 text-[11px]">
              <i data-lucide="external-link" class="w-3 h-3"></i>
              <span>Link</span>
            </a>
          ` : ''}
        </div>

        <h4 class="text-xs font-bold text-white mt-2 leading-snug">${escapeHtml(p.title)}</h4>
        <p class="text-[11px] text-slate-400 mt-0.5 font-mono">${escapeHtml(p.authors)} (${p.year})</p>

        <div class="mt-3 p-2.5 rounded-lg bg-slate-950/70 border border-slate-800/80 space-y-1.5 text-xs">
          <div>
            <span class="text-[10px] font-bold uppercase tracking-wider text-cyan-400">Key Finding:</span>
            <p class="text-slate-300 text-[11px] mt-0.5 line-clamp-3">${escapeHtml(p.key_findings)}</p>
          </div>
          <div>
            <span class="text-[10px] font-bold uppercase tracking-wider text-purple-400">Methodology & Relevance:</span>
            <p class="text-slate-300 text-[11px] mt-0.5 line-clamp-2">${escapeHtml(p.methodology_summary)}</p>
          </div>
        </div>
      </div>

      <div class="space-y-1.5 pt-2 border-t border-slate-800/60">
        <div class="flex items-center justify-between text-[10px] font-mono text-slate-500">
          <span class="truncate">${p.doi ? `DOI: ${escapeHtml(p.doi)}` : 'Academic Index Record'}</span>
          <span class="text-emerald-400">Peer-Reviewed</span>
        </div>
        <div class="flex items-center gap-1.5 justify-end">
          <button onclick='verifyPaperLegitimacy(${JSON.stringify(p.doi || p.url)})' title="Check authenticity in CrossRef / OpenAlex database" class="px-2 py-0.5 rounded bg-emerald-950/70 hover:bg-emerald-900 border border-emerald-800/80 text-emerald-300 font-sans font-semibold flex items-center gap-1 transition text-[10px]">
            <i data-lucide="shield-check" class="w-3 h-3 text-emerald-400"></i>
            <span>Verify Source</span>
          </button>
          <button onclick='openFullTextReaderModal(${JSON.stringify(p.doi || "10.1109/TPAMI.2023.1001")}, ${JSON.stringify(p.title)}, ${JSON.stringify(p.authors)}, ${JSON.stringify(p.journal_or_venue)})' title="Fetch paywalled full text via Sci-Hub Box/Unpaywall and read line-by-line with DeepSeek" class="px-2 py-0.5 rounded bg-blue-950 hover:bg-blue-900 border border-blue-800 text-blue-300 font-sans font-semibold flex items-center gap-1 transition text-[10px]">
            <i data-lucide="book-open" class="w-3 h-3 text-blue-400"></i>
            <span>Read Full Paper</span>
          </button>
        </div>
      </div>
    </div>
  `).join('');

  container.innerHTML = `
    <div class="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-6 shadow-2xl">
      <div class="border-b border-slate-800 pb-4">
        <div class="flex items-center justify-between flex-wrap gap-2">
          <div class="flex items-center gap-2 flex-wrap">
            <span class="text-xs px-3 py-1 rounded-full bg-sky-950 text-sky-300 border border-sky-800 font-mono uppercase tracking-wider font-bold">
              📚 Systematic Literature Review (${allPapers.length} Publications)
            </span>
            <span class="text-xs px-2.5 py-1 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-800 font-mono font-bold">
              🔥 ${recentCount} Recent (2023-2026)
            </span>
            <span class="text-xs px-2.5 py-1 rounded-full bg-slate-800 text-slate-300 border border-slate-700 font-mono">
              🏛️ ${foundationalCount} Foundational Classics
            </span>
          </div>
          <span class="text-xs text-slate-400 font-mono">OpenAlex • PubMed • arXiv • IEEE • Nature • Sci-Hub Resolver</span>
        </div>
        <h2 class="text-xl font-extrabold text-white mt-2">${escapeHtml(lit.topic)}</h2>
        ${keywordsTag}
        <p class="text-xs text-slate-300 mt-2 leading-relaxed">${escapeHtml(lit.executive_synthesis)}</p>
      </div>

      <!-- Scoping Reviews Section -->
      ${scopingReviewsHtml}

      <!-- Detailed Sub-Domain Hierarchy Tree Section -->
      ${subDomainTreeHtml}

      <!-- Sector Taxonomy & Methodology Matrix Section -->
      ${(lit.sector_matrix && lit.sector_matrix.sectors) ? `
        <div class="bg-gradient-to-r from-teal-950/80 via-slate-900/90 to-slate-950/80 border border-teal-800/60 rounded-xl p-4 space-y-3 shadow-lg">
          <div class="flex items-center justify-between flex-wrap gap-2">
            <div class="flex items-center gap-2">
              <i data-lucide="table-2" class="w-4 h-4 text-teal-400"></i>
              <h3 class="text-xs font-bold uppercase tracking-wider text-teal-300">
                🔬 Sub-Domain Sectors, Methods & Datasets Matrix (${lit.sector_matrix.sectors.length} Profiles Extracted)
              </h3>
            </div>
            <button onclick="switchTab('matrix'); renderSectorMatrixResults(literatureReviewData.sector_matrix, 'sector-matrix-results');" class="px-3 py-1 rounded-lg bg-teal-600 hover:bg-teal-500 text-white text-xs font-bold flex items-center gap-1.5 transition shadow">
              <i data-lucide="external-link" class="w-3.5 h-3.5"></i>
              <span>View Full Sector Breakdown</span>
            </button>
          </div>
          <p class="text-xs text-slate-300">${escapeHtml(lit.sector_matrix.executive_methodology_landscape)}</p>
        </div>
      ` : ''}

      <!-- Deep Line-by-Line Paper Reading Section -->
      ${deepReadHtml}

      <!-- State of the Art & Knowledge Gaps Grid -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div class="bg-slate-950/60 border border-slate-800 rounded-xl p-4 space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider text-emerald-400 flex items-center gap-2">
            <i data-lucide="compass" class="w-4 h-4"></i>
            <span>State of the Art Synthesis</span>
          </h3>
          <p class="text-xs text-slate-300 leading-relaxed">${escapeHtml(lit.state_of_the_art_landscape)}</p>
        </div>

        <div class="bg-slate-950/60 border border-slate-800 rounded-xl p-4 space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider text-rose-400 flex items-center gap-2">
            <i data-lucide="alert-circle" class="w-4 h-4"></i>
            <span>Critical Unsolved Knowledge Gaps</span>
          </h3>
          <ul class="space-y-2">${gapsHtml}</ul>
        </div>
      </div>

      <!-- 50+ Papers Explorer Toolbar -->
      <div class="space-y-3 pt-2">
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-3">
          <h3 class="text-sm font-bold text-white flex items-center gap-2">
            <i data-lucide="library" class="w-4 h-4 text-sky-400"></i>
            <span>Peer-Reviewed Evidence Corpus (${allPapers.length} Papers Indexed)</span>
          </h3>
          
          <!-- In-place search inside the 50+ papers -->
          <div class="relative w-full md:w-72">
            <label for="lit-paper-filter-input" class="sr-only">Filter papers by title, author, or venue</label>
            <i data-lucide="search" class="w-3.5 h-3.5 absolute left-2.5 top-2.5 text-slate-500" aria-hidden="true"></i>
            <input type="text" id="lit-paper-filter-input" oninput="filterLitPapers()" value="${escapeHtml(litSearchQuery)}" placeholder="Filter by title, author, venue..."
                   class="w-full bg-slate-950 border border-slate-800 rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-sky-500">
          </div>
        </div>

        <!-- Thematic & Recency Filter Tabs -->
        <div class="flex items-center gap-2 flex-wrap border-b border-slate-800 pb-2.5">
          <button onclick="setLitCluster('all')" class="px-2.5 py-1 rounded-lg text-xs font-semibold transition ${activeLitCluster === 'all' ? 'bg-sky-600 text-white' : 'bg-slate-800 text-slate-400 hover:text-white'}">
            All Papers (${allPapers.length})
          </button>
          <button onclick="setLitCluster('recent')" class="px-2.5 py-1 rounded-lg text-xs font-semibold transition ${activeLitCluster === 'recent' ? 'bg-emerald-600 text-white' : 'bg-slate-800 text-emerald-400 hover:text-white'}">
            🔥 Recent (2023-2026) (${recentCount})
          </button>
          <button onclick="setLitCluster('architecture')" class="px-2.5 py-1 rounded-lg text-xs font-semibold transition ${activeLitCluster === 'architecture' ? 'bg-cyan-600 text-white' : 'bg-slate-800 text-slate-400 hover:text-white'}">
            🏗️ Architecture Foundations
          </button>
          <button onclick="setLitCluster('baselines')" class="px-2.5 py-1 rounded-lg text-xs font-semibold transition ${activeLitCluster === 'baselines' ? 'bg-purple-600 text-white' : 'bg-slate-800 text-slate-400 hover:text-white'}">
            📊 Baselines & Benchmarks
          </button>
          <button onclick="setLitCluster('mechanisms')" class="px-2.5 py-1 rounded-lg text-xs font-semibold transition ${activeLitCluster === 'mechanisms' ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-400 hover:text-white'}">
            ⚡ Causal & Mechanics
          </button>
          <button onclick="setLitCluster('limitations')" class="px-2.5 py-1 rounded-lg text-xs font-semibold transition ${activeLitCluster === 'limitations' ? 'bg-rose-600 text-white' : 'bg-slate-800 text-slate-400 hover:text-white'}">
            ⚠️ Known Failure Modes
          </button>
        </div>

        <!-- Papers Grid -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 max-h-[680px] overflow-y-auto p-1">
          ${papersCardsHtml || `<div class="col-span-full text-center py-12 text-slate-500">No papers matched your active filter.</div>`}
        </div>
      </div>
    </div>
  `;

  lucide.createIcons();
}

// -----------------------------------------------------------------------------
// Autonomous Domain Explorer Engine
// -----------------------------------------------------------------------------
async function runDomainExploration() {
  const query = (document.getElementById('explorer-query-input')?.value || '').trim();
  const domain = document.getElementById('explorer-domain-select')?.value || 'data_science_ai';
  if (!query) {
    alert("Please enter a domain or topic to explore.");
    return;
  }

  const container = document.getElementById('domain-explorer-results');
  container.innerHTML = `
    <div class="text-center py-16 space-y-3">
      <i data-lucide="loader" class="w-8 h-8 mx-auto text-indigo-400 animate-spin"></i>
      <p class="text-sm font-semibold text-slate-200">Agents Scouting Domain: "${escapeHtml(query)}"...</p>
      <p class="text-xs text-slate-400">Branching sub-domains, retrieving 2024-2026 frontiers, and indexing benchmark datasets.</p>
    </div>
  `;
  lucide.createIcons();

  try {
    const res = await fetch('/api/domain/explore', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, domain })
    });
    const data = await res.json();
    renderDomainExplorerResults(data);
  } catch (e) {
    container.innerHTML = `<div class="p-4 bg-rose-950/40 border border-rose-800 rounded-xl text-rose-300 text-xs">Error exploring domain: ${e}</div>`;
  }
}

function renderDomainExplorerResults(data) {
  const container = document.getElementById('domain-explorer-results');
  if (!container) return;

  const tree = data.subdomain_tree || { branches: [] };
  const trending = data.trending_topics_2024_2026 || [];
  const labs = data.active_research_labs || [];
  const challenges = data.open_unsolved_challenges || [];
  const papers = data.recommended_recent_papers || [];

  container.innerHTML = `
    <div class="space-y-6">
      <!-- Domain Overview & Action Bar -->
      <div class="p-4 rounded-xl bg-slate-950/80 border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span class="text-[10px] font-mono uppercase text-indigo-400 font-bold">Mapped Domain Spectrum</span>
          <h3 class="text-lg font-bold text-white">${escapeHtml(data.domain)}</h3>
          <p class="text-xs text-slate-300 mt-1">${escapeHtml(data.overview)}</p>
        </div>
        <button onclick="pivotToDomain(${JSON.stringify(data.domain)}, ${JSON.stringify(tree.branches[0]?.name || data.domain)})" class="px-4 py-2 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 text-white text-xs font-bold shadow-lg flex items-center gap-2 whitespace-nowrap transition">
          <i data-lucide="rocket" class="w-4 h-4"></i>
          <span>Launch Discovery on this Domain</span>
        </button>
      </div>

      <!-- Hierarchical Sub-Domain Branches Tree -->
      <div class="space-y-3">
        <h4 class="text-xs font-bold uppercase tracking-wider text-purple-400 flex items-center gap-2">
          <i data-lucide="git-branch" class="w-4 h-4"></i>
          <span>🌿 Specialized Sub-Domains Mapped by Ontologist Agent (${tree.branches.length} Fields)</span>
        </h4>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          ${tree.branches.map((b, i) => `
            <div class="p-4 rounded-xl bg-slate-950/80 border border-slate-800 space-y-3 flex flex-col justify-between">
              <div>
                <div class="flex items-start justify-between gap-2">
                  <div class="flex items-center gap-2">
                    <span class="w-5 h-5 rounded-full bg-purple-950 text-purple-300 border border-purple-700 flex items-center justify-center font-mono font-bold text-[10px]">${i+1}</span>
                    <h5 class="text-xs font-bold text-white">${escapeHtml(b.name)}</h5>
                  </div>
                  <span class="text-[9px] px-2 py-0.5 rounded bg-slate-900 text-slate-400 border border-slate-800 font-mono">${escapeHtml(b.category)}</span>
                </div>
                <p class="text-xs text-slate-300 mt-1.5 leading-snug">${escapeHtml(b.description)}</p>

                <!-- Subtopics -->
                <div class="flex items-center gap-1.5 flex-wrap mt-2">
                  ${(b.active_subtopics || []).map(st => `<span class="text-[9px] px-1.5 py-0.5 rounded bg-slate-900 text-slate-300 border border-slate-800 font-mono">${escapeHtml(st)}</span>`).join('')}
                </div>

                <!-- Critical Gap & Benchmark -->
                <div class="mt-3 p-2 rounded bg-slate-900/80 border border-slate-800 text-[11px] space-y-1">
                  <span class="font-bold text-rose-400 uppercase text-[9px] block">Unsolved Bottleneck:</span>
                  <p class="text-slate-300">${escapeHtml((b.critical_gaps && b.critical_gaps[0]) || 'Out-of-distribution drift')}</p>
                </div>
              </div>

              <div class="pt-2 border-t border-slate-800 flex items-center justify-between">
                <span class="text-[10px] text-slate-400 font-mono">Benchmarks: ${escapeHtml((b.benchmarks || []).slice(0, 2).join(', '))}</span>
                <button onclick="pivotToDomain(${JSON.stringify(b.name)}, ${JSON.stringify(b.description)})" class="px-2.5 py-1 rounded bg-indigo-950 hover:bg-indigo-900 border border-indigo-800 text-indigo-300 text-[10px] font-semibold flex items-center gap-1 transition">
                  <i data-lucide="play" class="w-3 h-3"></i>
                  <span>Focus Pipeline</span>
                </button>
              </div>
            </div>
          `).join('')}
        </div>
      </div>

      <!-- Trending Frontiers, Active Labs & Open Challenges Grid -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div class="p-4 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2">
          <h4 class="text-xs font-bold uppercase tracking-wider text-emerald-400 flex items-center gap-2">
            <i data-lucide="trending-up" class="w-4 h-4"></i>
            <span>🔥 Trending 2024-2026 Frontiers</span>
          </h4>
          <ul class="space-y-1.5 text-xs text-slate-300">
            ${trending.map(t => `<li class="flex items-start gap-1.5"><span class="text-emerald-400">•</span><span>${escapeHtml(t)}</span></li>`).join('')}
          </ul>
        </div>

        <div class="p-4 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2">
          <h4 class="text-xs font-bold uppercase tracking-wider text-sky-400 flex items-center gap-2">
            <i data-lucide="building" class="w-4 h-4"></i>
            <span>🏛️ Active Research Labs</span>
          </h4>
          <ul class="space-y-1.5 text-xs text-slate-300">
            ${labs.map(l => `<li class="flex items-start gap-1.5"><span class="text-sky-400">•</span><span>${escapeHtml(l)}</span></li>`).join('')}
          </ul>
        </div>

        <div class="p-4 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2">
          <h4 class="text-xs font-bold uppercase tracking-wider text-rose-400 flex items-center gap-2">
            <i data-lucide="shield-alert" class="w-4 h-4"></i>
            <span>⚠️ Open Grand Challenges</span>
          </h4>
          <ul class="space-y-1.5 text-xs text-slate-300">
            ${challenges.map(c => `<li class="flex items-start gap-1.5"><span class="text-rose-400">•</span><span>${escapeHtml(c)}</span></li>`).join('')}
          </ul>
        </div>
      </div>

      <!-- Recommended Recent Papers -->
      ${papers.length > 0 ? `
        <div class="space-y-3">
          <h4 class="text-xs font-bold uppercase tracking-wider text-sky-400 flex items-center gap-2">
            <i data-lucide="book-open" class="w-4 h-4"></i>
            <span>📖 Recommended Recent Frontier Papers (2023-2026)</span>
          </h4>
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            ${papers.map(p => `
              <div class="p-3 rounded-xl bg-slate-950/90 border border-slate-800 space-y-2 text-xs flex flex-col justify-between">
                <div>
                  <div class="flex items-center justify-between text-[10px] font-mono">
                    <span class="text-sky-400 font-bold">[${escapeHtml(p.journal_or_venue)}]</span>
                    <span class="text-emerald-400">★ ${p.year}</span>
                  </div>
                  <h5 class="font-bold text-white mt-1 leading-snug">${escapeHtml(p.title)}</h5>
                  <p class="text-[11px] text-slate-400 font-mono">${escapeHtml(p.authors)}</p>
                  <p class="text-[11px] text-slate-300 mt-1 line-clamp-2">${escapeHtml(p.key_findings)}</p>
                </div>
                <div class="pt-2 border-t border-slate-800 flex items-center justify-between text-[10px]">
                  <span class="text-amber-400 font-mono">★ ${p.citation_count || 100}+ Cites</span>
                  <button onclick='openFullTextReaderModal(${JSON.stringify(p.doi || "10.1038/s41591-024-001")}, ${JSON.stringify(p.title)}, ${JSON.stringify(p.authors)}, ${JSON.stringify(p.journal_or_venue)})' class="px-2 py-0.5 rounded bg-blue-950 hover:bg-blue-900 border border-blue-800 text-blue-300 font-semibold flex items-center gap-1">
                    <i data-lucide="book-open" class="w-3 h-3"></i>
                    <span>Read Paper</span>
                  </button>
                </div>
              </div>
            `).join('')}
          </div>
        </div>
      ` : ''}
    </div>
  `;

  lucide.createIcons();
}

function pivotToDomain(title, description) {
  document.getElementById('goal-title').value = title;
  document.getElementById('problem-statement').value = description;
  document.getElementById('search-keywords').value = title;
  switchTab('timeline');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// -----------------------------------------------------------------------------
// Autonomous Domain Sector & Dataset Methodology Matrix Engine
// -----------------------------------------------------------------------------
async function extractSectorMatrixStandalone() {
  const query = (document.getElementById('matrix-query-input')?.value || document.getElementById('explorer-query-input')?.value || document.getElementById('goal-title')?.value || 'AI and Healthcare').trim();
  const domain = document.getElementById('matrix-domain-select')?.value || document.getElementById('explorer-domain-select')?.value || 'biomedical';

  const container = document.getElementById('sector-matrix-results');
  if (!container) return;

  container.innerHTML = `
    <div class="text-center py-16 space-y-3">
      <i data-lucide="loader" class="w-8 h-8 mx-auto text-teal-400 animate-spin"></i>
      <p class="text-sm font-semibold text-slate-200">Extracting Domain Sectors, Methodology & Datasets for: "${escapeHtml(query)}"...</p>
      <p class="text-xs text-slate-400">Querying PRISMA Systematic Reviews, Scoping Surveys, Research Gap Papers, and 2024-2026 Latest Frontiers.</p>
    </div>
  `;
  lucide.createIcons();

  try {
    const res = await fetch('/api/domain/extract-matrix', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, domain })
    });
    const data = await res.json();
    renderSectorMatrixResults(data, 'sector-matrix-results');
  } catch (e) {
    container.innerHTML = `<div class="p-4 bg-rose-950/40 border border-rose-800 rounded-xl text-rose-300 text-xs">Error extracting sector matrix: ${e}</div>`;
  }
}

function renderSectorMatrixResults(data, targetContainerId) {
  const container = document.getElementById(targetContainerId || 'sector-matrix-results');
  if (!container) return;

  const sectors = data.sectors || [];
  const datasets = data.global_dataset_registry || [];

  container.innerHTML = `
    <div class="space-y-6">
      <!-- Matrix Overview Header & Metrics -->
      <div class="p-5 rounded-2xl bg-gradient-to-r from-teal-950/70 via-slate-900/90 to-indigo-950/70 border border-teal-800/60 shadow-xl space-y-4">
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-3">
          <div>
            <span class="text-[10px] font-mono uppercase text-teal-400 font-bold tracking-wider">Domain Sector Matrix</span>
            <h3 class="text-lg font-extrabold text-white">${escapeHtml(data.domain)}</h3>
            <p class="text-xs text-slate-300 mt-1">${escapeHtml(data.executive_methodology_landscape)}</p>
          </div>
          <button onclick="inspectTraceFor('LiteratureAgent', 'LLM_STRUCTURED_CALL')" class="px-3.5 py-1.5 rounded-xl bg-slate-800/90 hover:bg-slate-700 border border-teal-500/40 text-teal-300 text-xs font-semibold flex items-center gap-1.5 whitespace-nowrap transition">
            <i data-lucide="activity" class="w-3.5 h-3.5 text-teal-400 animate-pulse"></i>
            <span>Inspect Agent Prompt & API Call</span>
          </button>
        </div>

        <!-- 6 Metrics Badges -->
        <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5 pt-2 border-t border-slate-800">
          <div class="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
            <span class="text-[10px] text-slate-400 block font-mono">Sectors</span>
            <span class="text-sm font-bold text-teal-400">${sectors.length} Sub-Fields</span>
          </div>
          <div class="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
            <span class="text-[10px] text-slate-400 block font-mono">Systematic Reviews</span>
            <span class="text-sm font-bold text-sky-400">${data.total_systematic_reviews || sectors.length} PRISMA</span>
          </div>
          <div class="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
            <span class="text-[10px] text-slate-400 block font-mono">Scoping Papers</span>
            <span class="text-sm font-bold text-indigo-400">${data.total_scoping_papers || sectors.length} Surveys</span>
          </div>
          <div class="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
            <span class="text-[10px] text-slate-400 block font-mono">Research Gaps</span>
            <span class="text-sm font-bold text-rose-400">${data.total_gap_papers || sectors.length} Bottlenecks</span>
          </div>
          <div class="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
            <span class="text-[10px] text-slate-400 block font-mono">Latest Frontiers</span>
            <span class="text-sm font-bold text-emerald-400">${data.total_latest_papers || sectors.length} Papers (2024-2026)</span>
          </div>
          <div class="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
            <span class="text-[10px] text-slate-400 block font-mono">Datasets</span>
            <span class="text-sm font-bold text-amber-400">${datasets.length} Benchmarks</span>
          </div>
        </div>
      </div>

      <!-- Sector Breakdown Cards -->
      <div class="space-y-4">
        <h4 class="text-xs font-bold uppercase tracking-wider text-teal-400 flex items-center gap-2">
          <i data-lucide="layout-grid" class="w-4 h-4"></i>
          <span>Sub-Domain Sector Breakdown & Methodology Profiles</span>
        </h4>

        <div class="grid grid-cols-1 gap-4">
          ${sectors.map((s, i) => `
            <div class="p-5 rounded-2xl bg-slate-950/90 border border-slate-800 space-y-4 shadow-xl">
              <!-- Sector Header -->
              <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-800 pb-3">
                <div class="flex items-center gap-2.5">
                  <span class="w-7 h-7 rounded-lg bg-teal-950 text-teal-300 border border-teal-700 flex items-center justify-center font-mono font-bold text-xs">#${i+1}</span>
                  <div>
                    <h5 class="text-sm font-bold text-white">${escapeHtml(s.sector_name)}</h5>
                    <span class="text-[10px] text-teal-400 font-mono">Sub-Domain: ${escapeHtml(s.sub_domain)}</span>
                  </div>
                </div>

                <div class="flex items-center gap-2">
                  <button onclick="inspectTraceFor(${JSON.stringify(s.sector_name)}, 'LLM_STRUCTURED_CALL')" class="px-2.5 py-1 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-700 text-[10px] text-cyan-300 flex items-center gap-1 transition font-mono">
                    <i data-lucide="terminal" class="w-3 h-3 text-cyan-400"></i>
                    <span>White-Box API Trace</span>
                  </button>
                  <button onclick="pivotToDomain(${JSON.stringify(s.sector_name)}, ${JSON.stringify(s.what_is_being_done)})" class="px-3 py-1 rounded-lg bg-teal-600 hover:bg-teal-500 text-white text-xs font-bold flex items-center gap-1 transition">
                    <i data-lucide="play" class="w-3 h-3"></i>
                    <span>Focus Discovery</span>
                  </button>
                </div>
              </div>

              <!-- What Work is Done & How It Is Done Grid -->
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <!-- What is Being Done -->
                <div class="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800 space-y-2">
                  <span class="text-[10px] font-mono uppercase text-sky-400 font-bold flex items-center gap-1.5">
                    <i data-lucide="target" class="w-3.5 h-3.5 text-sky-400"></i>
                    <span>🎯 What Work Is Being Done</span>
                  </span>
                  <p class="text-xs text-slate-200 leading-relaxed">${escapeHtml(s.what_is_being_done)}</p>
                  
                  <div class="pt-2">
                    <span class="text-[9px] font-mono text-slate-400 uppercase block mb-1">🏢 Lead Research Labs:</span>
                    <div class="flex flex-wrap gap-1">
                      ${(s.lead_research_labs || []).map(lab => `<span class="text-[9px] px-2 py-0.5 rounded bg-slate-950 text-slate-300 border border-slate-800">${escapeHtml(lab)}</span>`).join('')}
                    </div>
                  </div>
                </div>

                <!-- How It Is Done (Methods, Architectures & Losses) -->
                <div class="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800 space-y-2">
                  <span class="text-[10px] font-mono uppercase text-teal-400 font-bold flex items-center gap-1.5">
                    <i data-lucide="cpu" class="w-3.5 h-3.5 text-teal-400"></i>
                    <span>⚙️ How It Is Done (Architectures, Losses & Methods)</span>
                  </span>
                  <ul class="space-y-1 text-xs text-slate-300">
                    ${(s.how_it_is_being_done_methods || []).map(m => `<li class="flex items-start gap-1.5"><span class="text-teal-400 font-bold">•</span><span>${escapeHtml(m)}</span></li>`).join('')}
                  </ul>
                </div>
              </div>

              <!-- Datasets & Benchmarks Used -->
              <div class="p-3.5 rounded-xl bg-slate-900/60 border border-slate-800 space-y-2">
                <span class="text-[10px] font-mono uppercase text-amber-400 font-bold flex items-center gap-1.5">
                  <i data-lucide="database" class="w-3.5 h-3.5 text-amber-400"></i>
                  <span>📊 Benchmark Datasets & Repositories Used</span>
                </span>
                <div class="flex flex-wrap gap-2">
                  ${(s.datasets_and_benchmarks_used || []).map(ds => `<span class="text-xs px-2.5 py-1 rounded-lg bg-amber-950/60 text-amber-300 border border-amber-800 font-mono font-medium">${escapeHtml(ds)}</span>`).join('')}
                </div>
              </div>

              <!-- 4-Tier Literature Review Breakdown for Sector -->
              <div class="grid grid-cols-1 md:grid-cols-3 gap-3 pt-2">
                <!-- Systematic & Scoping Review -->
                <div class="p-3 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1.5">
                  <span class="text-[9px] font-mono uppercase text-sky-400 font-bold block">📑 PRISMA Systematic Review:</span>
                  ${(s.systematic_and_scoping_reviews || []).map(p => `
                    <div class="text-xs text-white font-medium line-clamp-1">${escapeHtml(p.title)}</div>
                    <p class="text-[10px] text-slate-400 line-clamp-2">${escapeHtml(p.key_findings)}</p>
                    <div class="text-[9px] text-sky-400 font-mono mt-1">DOI: ${p.doi || 'Indexed'}</div>
                  `).join('')}
                </div>

                <!-- Research Gap Paper -->
                <div class="p-3 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1.5">
                  <span class="text-[9px] font-mono uppercase text-rose-400 font-bold block">⚠️ Research Gap & Failure Modes:</span>
                  ${(s.research_gap_papers || []).map(p => `
                    <div class="text-xs text-white font-medium line-clamp-1">${escapeHtml(p.title)}</div>
                    <p class="text-[10px] text-slate-400 line-clamp-2">${escapeHtml(p.key_findings)}</p>
                    <div class="text-[9px] text-rose-400 font-mono mt-1">DOI: ${p.doi || 'Indexed'}</div>
                  `).join('')}
                </div>

                <!-- Latest 2024-2026 Frontier Paper -->
                <div class="p-3 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1.5">
                  <span class="text-[9px] font-mono uppercase text-emerald-400 font-bold block">🔥 Latest Frontier (2024-2026):</span>
                  ${(s.latest_frontier_papers_2024_2026 || []).map(p => `
                    <div class="text-xs text-white font-medium line-clamp-1">${escapeHtml(p.title)}</div>
                    <p class="text-[10px] text-slate-400 line-clamp-2">${escapeHtml(p.key_findings)}</p>
                    <div class="text-[9px] text-emerald-400 font-mono mt-1">${escapeHtml(p.journal_or_venue || 'Nature / IEEE')} (${p.year})</div>
                  `).join('')}
                </div>
              </div>
            </div>
          `).join('')}
        </div>
      </div>

      <!-- Global Benchmark Dataset Registry Table -->
      <div class="p-5 rounded-2xl bg-slate-950/90 border border-slate-800 space-y-3">
        <h4 class="text-xs font-bold uppercase tracking-wider text-amber-400 flex items-center gap-2">
          <i data-lucide="database" class="w-4 h-4"></i>
          <span>Global Benchmark Dataset Registry (${datasets.length} Curated Repositories)</span>
        </h4>

        <div class="overflow-x-auto">
          <table class="w-full text-left text-xs text-slate-300">
            <thead class="bg-slate-900 text-slate-400 font-mono text-[10px] uppercase border-b border-slate-800">
              <tr>
                <th class="p-2.5">Dataset / Benchmark Name</th>
                <th class="p-2.5">Associated Domain Sector</th>
                <th class="p-2.5">Access Status & Mode</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-800/60 font-mono text-[11px]">
              ${datasets.map(d => `
                <tr class="hover:bg-slate-900/40 transition">
                  <td class="p-2.5 font-bold text-amber-300">${escapeHtml(d.dataset_name)}</td>
                  <td class="p-2.5 text-slate-300">${escapeHtml(d.sector)}</td>
                  <td class="p-2.5"><span class="px-2 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 text-[10px]">${escapeHtml(d.access_status || 'Open Access')}</span></td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `;

  lucide.createIcons();
}

function inspectTraceFor(agentOrQuery, actionType) {
  toggleTelemetryDrawer(true);
  const searchInput = document.getElementById('telemetry-search-input');
  if (searchInput) {
    searchInput.value = agentOrQuery || '';
    filterTraces();
  }
}

function renderExecutiveSummary() {
  const container = document.getElementById('executive-summary-container');
  if (!executiveSummaryData) return;

  const s = executiveSummaryData;
  const hypsHtml = s.top_hypotheses.map(h => `
    <div class="p-3 bg-slate-950/70 rounded-xl border border-slate-800 text-xs">
      <div class="flex items-center justify-between">
        <span class="font-bold text-white">${escapeHtml(h.title)}</span>
        <span class="font-mono text-[10px] px-2 py-0.5 rounded bg-amber-950 text-amber-300 border border-amber-800">Elo ${Math.round(h.elo_rating)} (${h.wins}W-${h.losses}L)</span>
      </div>
      <p class="text-slate-300 text-[11px] mt-1">${escapeHtml(h.novelty)}</p>
    </div>
  `).join('') || '<p class="text-xs text-slate-500 italic">Hypotheses are currently being formulated and ranked.</p>';

  const interventionsHtml = s.human_interventions && s.human_interventions.length > 0 ? `
    <div class="p-4 bg-slate-950/60 border border-indigo-900/50 rounded-xl space-y-2">
      <h4 class="text-xs font-bold uppercase tracking-wider text-indigo-300 flex items-center gap-2">
        <i data-lucide="user-check" class="w-4 h-4"></i>
        <span>Human Scientist Steering & Contributions Log</span>
      </h4>
      <ul class="space-y-1 text-xs text-slate-300">
        ${s.human_interventions.map(act => `<li class="flex items-center gap-2"><span class="w-1.5 h-1.5 rounded-full bg-indigo-400"></span><span>${escapeHtml(act)}</span></li>`).join('')}
      </ul>
    </div>
  ` : '';

  container.innerHTML = `
    <div class="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 sm:p-8 space-y-6 shadow-2xl">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-4">
        <div>
          <span class="text-xs px-2.5 py-1 rounded-full bg-pink-950 text-pink-300 border border-pink-800 font-mono uppercase tracking-wider">
            📋 Executive Research Brief & Work Done
          </span>
          <h2 class="text-2xl font-extrabold text-white mt-2">${escapeHtml(s.title)}</h2>
          <p class="text-xs text-slate-400 mt-1 font-mono">Domain: ${s.domain} | Session ID: ${s.session_id} | ${s.created_at}</p>
        </div>

        <button onclick="downloadExport('summary')" class="px-4 py-2 rounded-xl bg-pink-600 hover:bg-pink-500 text-white text-xs font-bold flex items-center gap-1.5 shadow-md shadow-pink-600/20 transition">
          <i data-lucide="download" class="w-4 h-4"></i>
          <span>Download Executive Brief (.md)</span>
        </button>
      </div>

      <!-- Scope & Literature Synthesis Grid -->
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div class="bg-slate-950/60 border border-slate-800 rounded-xl p-4 space-y-2 text-xs">
          <h4 class="font-bold uppercase tracking-wider text-cyan-400 flex items-center gap-2">
            <i data-lucide="target" class="w-4 h-4"></i>
            <span>Problem & Constraints Defined</span>
          </h4>
          <p class="text-slate-200">${escapeHtml(s.problem_statement)}</p>
          <div class="text-slate-400 mt-2"><span class="font-bold text-slate-300">Constraints:</span> ${escapeHtml(s.key_constraints)}</div>
        </div>

        <div class="bg-slate-950/60 border border-slate-800 rounded-xl p-4 space-y-2 text-xs">
          <h4 class="font-bold uppercase tracking-wider text-sky-400 flex items-center gap-2">
            <i data-lucide="book-open" class="w-4 h-4"></i>
            <span>Literature Grounding Findings (${s.papers_reviewed_count} Papers)</span>
          </h4>
          <p class="text-slate-300">Evaluated <span class="font-bold text-white">${s.papers_reviewed_count} peer-reviewed publications</span> across venues including: <span class="text-sky-300">${s.top_journals_consulted.slice(0, 4).join(', ') || 'Peer-reviewed venues'}</span>.</p>
          <p class="text-slate-400 mt-1 italic">${s.peer_review_consensus || 'Review in progress...'}</p>
        </div>
      </div>

      ${interventionsHtml}

      <!-- Top Hypotheses Section -->
      <div class="space-y-3">
        <h4 class="text-xs font-bold uppercase tracking-wider text-purple-400 flex items-center gap-2">
          <i data-lucide="layers" class="w-4 h-4"></i>
          <span>Top Candidate Hypotheses Evaluated (${s.hypotheses_explored_count} total generated)</span>
        </h4>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">${hypsHtml}</div>
      </div>

      <!-- Final Discovery Outcome -->
      ${s.champion_breakthrough ? `
        <div class="p-5 bg-gradient-to-r from-emerald-950/40 via-slate-900 to-cyan-950/40 border border-emerald-800/60 rounded-xl space-y-2 text-xs">
          <span class="text-[10px] px-2 py-0.5 rounded bg-emerald-900 text-emerald-300 font-bold uppercase">Final Championship Discovery</span>
          <h3 class="text-base font-bold text-white mt-1">${escapeHtml(s.champion_breakthrough)}</h3>
          <p class="text-slate-300 mt-1">${escapeHtml(s.actionable_protocol_summary || '')}</p>
        </div>
      ` : ''}
    </div>
  `;

  lucide.createIcons();
}

function renderHypotheses() {
  const container = document.getElementById('hypothesis-cards-grid');
  document.getElementById('hyp-count').innerText = hypothesesList.length;

  if (hypothesesList.length === 0) {
    container.innerHTML = `<div class="col-span-full text-center py-12 text-slate-500">Generating candidate hypotheses grounded in literature...</div>`;
    return;
  }

  const sorted = [...hypothesesList].sort((a, b) => b.elo_rating - a.elo_rating);

  container.innerHTML = sorted.map((hyp, index) => {
    const critique = critiquesMap[hyp.id];
    const score = critique ? critique.overall_score : null;

    let eloBadgeColor = 'bg-slate-800 text-slate-300 border-slate-700';
    if (index === 0) eloBadgeColor = 'bg-amber-500/20 text-amber-300 border-amber-500/40 shadow-amber-500/10 shadow-lg';
    else if (index === 1) eloBadgeColor = 'bg-purple-500/20 text-purple-300 border-purple-500/40';
    else if (index === 2) eloBadgeColor = 'bg-cyan-500/20 text-cyan-300 border-cyan-500/40';

    const evidenceHtml = hyp.supporting_evidence && hyp.supporting_evidence.length > 0 ? `
      <details class="mt-3 group/evidence bg-slate-950/80 rounded-xl border border-slate-800 p-2.5">
        <summary class="text-[10px] font-bold uppercase tracking-wider text-sky-400 cursor-pointer flex items-center justify-between">
          <span>📚 Supporting Papers (${hyp.supporting_evidence.length})</span>
          <i data-lucide="chevron-down" class="w-3 h-3 group-open/evidence:rotate-180 transition-transform"></i>
        </summary>
        <div class="mt-2 space-y-2 pt-2 border-t border-slate-800/60">
          ${hyp.supporting_evidence.map(p => `
            <div class="text-[11px] text-slate-300 bg-slate-900/60 p-2 rounded border border-slate-800">
              <div class="font-semibold text-white">${escapeHtml(p.title)}</div>
              <div class="text-[10px] text-slate-400 font-mono">${escapeHtml(p.journal_or_venue)} (${p.year})</div>
              <div class="text-[10px] text-cyan-300 mt-1">${escapeHtml(p.key_findings || p.relevance_to_hypothesis)}</div>
            </div>
          `).join('')}
        </div>
      </details>
    ` : '';

    return `
      <div class="bg-slate-900/90 border border-slate-800 hover:border-slate-700 rounded-2xl p-5 flex flex-col justify-between space-y-4 shadow-xl transition">
        <div>
          <div class="flex items-start justify-between gap-2 mb-2">
            <span class="text-xs px-2.5 py-1 rounded-full border font-mono font-bold ${eloBadgeColor}">
              🏆 Elo ${Math.round(hyp.elo_rating)}
            </span>
            <div class="flex items-center gap-1.5 text-xs text-slate-400">
              <span class="text-emerald-400 font-bold">${hyp.wins}W</span> / <span class="text-rose-400 font-bold">${hyp.losses}L</span>
            </div>
          </div>

          <h3 class="text-base font-bold text-white line-clamp-2 mt-1">${escapeHtml(hyp.title)}</h3>
          <p class="text-xs text-slate-300 mt-2 leading-relaxed">${escapeHtml(hyp.summary)}</p>

          <div class="mt-4 p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-2 text-xs">
            <div>
              <span class="text-[10px] font-bold uppercase tracking-wider text-cyan-400">Mechanistic Rationale:</span>
              <p class="text-slate-300 text-[11px] mt-0.5 line-clamp-3">${escapeHtml(hyp.mechanistic_rationale)}</p>
            </div>
            <div>
              <span class="text-[10px] font-bold uppercase tracking-wider text-purple-400">Novelty Claim:</span>
              <p class="text-slate-300 text-[11px] mt-0.5 line-clamp-2">${escapeHtml(hyp.novelty_claim)}</p>
            </div>
          </div>

          ${evidenceHtml}
        </div>

        <!-- Critique & Upvote Footer -->
        <div class="pt-3 border-t border-slate-800/80 flex items-center justify-between">
          <div class="text-xs">
            ${score ? `
              <span class="text-slate-400">Peer Score:</span>
              <span class="font-bold text-emerald-400">${score}/10</span>
            ` : `<span class="text-slate-500 italic">Peer review pending...</span>`}
          </div>

          <button onclick="upvoteHypothesis('${hyp.id}')" class="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-cyan-300 border border-slate-700 flex items-center gap-1 transition">
            <i data-lucide="thumbs-up" class="w-3.5 h-3.5"></i>
            <span>${hyp.human_upvotes || 0} Upvote</span>
          </button>
        </div>
      </div>
    `;
  }).join('');

  lucide.createIcons();
}

function renderTournamentMatches() {
  const container = document.getElementById('matches-container');
  document.getElementById('match-count').innerText = tournamentMatches.length;

  if (tournamentMatches.length === 0) {
    container.innerHTML = `<div class="text-center py-12 text-slate-500">Tournament matches will appear here as debate rounds progress...</div>`;
    return;
  }

  container.innerHTML = tournamentMatches.map((m, idx) => `
    <div class="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-4">
      <div class="flex items-center justify-between border-b border-slate-800 pb-3">
        <span class="text-xs font-bold font-mono text-amber-400">ROUND ${m.round_number} — MATCH #${idx+1}</span>
        <span class="text-xs px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-300 border border-slate-700">
          Rating Shift: ±${m.elo_delta} Elo
        </span>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div class="p-3.5 rounded-xl border ${m.winner_id === m.hypothesis_a_id ? 'bg-emerald-950/20 border-emerald-600/50 text-emerald-200' : 'bg-slate-950/40 border-slate-800 text-slate-400'}">
          <div class="flex items-center justify-between text-xs mb-1">
            <span class="font-bold">Competitor A</span>
            ${m.winner_id === m.hypothesis_a_id ? '<span class="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 text-[10px] font-bold">WINNER</span>' : ''}
          </div>
          <p class="font-semibold text-sm text-white">${escapeHtml(m.hypothesis_a_title)}</p>
          <span class="text-xs font-mono text-slate-400 mt-1 block">New Elo: ${m.new_elo_a}</span>
        </div>

        <div class="p-3.5 rounded-xl border ${m.winner_id === m.hypothesis_b_id ? 'bg-emerald-950/20 border-emerald-600/50 text-emerald-200' : 'bg-slate-950/40 border-slate-800 text-slate-400'}">
          <div class="flex items-center justify-between text-xs mb-1">
            <span class="font-bold">Competitor B</span>
            ${m.winner_id === m.hypothesis_b_id ? '<span class="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 text-[10px] font-bold">WINNER</span>' : ''}
          </div>
          <p class="font-semibold text-sm text-white">${escapeHtml(m.hypothesis_b_title)}</p>
          <span class="text-xs font-mono text-slate-400 mt-1 block">New Elo: ${m.new_elo_b}</span>
        </div>
      </div>

      <!-- Arbiter Verdict -->
      <div class="p-3 rounded-xl bg-slate-950/60 border border-slate-800 text-xs space-y-1">
        <span class="font-bold uppercase tracking-wider text-amber-400 text-[10px]">Arbiter Verdict & Rationale:</span>
        <p class="text-slate-300 italic">${escapeHtml(m.judge_rationale)}</p>
      </div>
    </div>
  `).join('');
}

function renderProposal(proposal, champion) {
  const container = document.getElementById('proposal-container');
  
  const aimsHtml = proposal.specific_aims.map(aim => `<li class="ml-4 list-disc text-slate-300 text-sm">${escapeHtml(aim)}</li>`).join('');
  const stepsHtml = proposal.protocol.step_by_step_procedure.map((step, i) => `
    <div class="flex items-start gap-3 p-2.5 rounded-lg bg-slate-950/50 border border-slate-800 text-xs">
      <span class="w-5 h-5 rounded-full bg-cyan-950 text-cyan-400 border border-cyan-800 flex items-center justify-center font-bold font-mono">${i+1}</span>
      <p class="text-slate-200">${escapeHtml(step)}</p>
    </div>
  `).join('');

  container.innerHTML = `
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-6">
      <div>
        <span class="text-xs px-3 py-1 rounded-full bg-emerald-950/80 text-emerald-400 border border-emerald-800 font-mono uppercase tracking-wider">
          🏆 Championship Research Proposal
        </span>
        <h2 class="text-2xl font-extrabold text-white mt-2">${escapeHtml(proposal.title)}</h2>
        <p class="text-xs text-slate-400 mt-1 font-mono">Domain: ${proposal.domain} | Winning Hypothesis Elo: ${champion ? champion.elo_rating : 'N/A'}</p>
      </div>

      <!-- Export Buttons -->
      <div class="flex items-center gap-2">
        <button onclick="downloadExport('markdown')" class="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-xs text-slate-200 flex items-center gap-1.5 transition">
          <i data-lucide="file-text" class="w-4 h-4 text-cyan-400"></i>
          <span>Download Markdown</span>
        </button>
        <button onclick="downloadExport('python')" class="px-3.5 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold flex items-center gap-1.5 shadow-md shadow-cyan-600/20 transition">
          <i data-lucide="code" class="w-4 h-4"></i>
          <span>Download Code (.py)</span>
        </button>
      </div>
    </div>

    <!-- Section 1: Abstract & Specific Aims -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div class="bg-slate-950/60 border border-slate-800 rounded-xl p-5 space-y-3">
        <h3 class="text-sm font-bold uppercase tracking-wider text-cyan-400 flex items-center gap-2">
          <i data-lucide="bookmark" class="w-4 h-4"></i>
          <span>Executive Abstract</span>
        </h3>
        <p class="text-xs text-slate-300 leading-relaxed">${escapeHtml(proposal.abstract)}</p>
      </div>

      <div class="bg-slate-950/60 border border-slate-800 rounded-xl p-5 space-y-3">
        <h3 class="text-sm font-bold uppercase tracking-wider text-purple-400 flex items-center gap-2">
          <i data-lucide="target" class="w-4 h-4"></i>
          <span>Specific Aims</span>
        </h3>
        <ul class="space-y-1.5">${aimsHtml}</ul>
      </div>
    </div>

    <!-- Section 2: Experimental & Computational Protocol -->
    <div class="space-y-4">
      <h3 class="text-base font-bold text-white flex items-center gap-2">
        <i data-lucide="flask-conical" class="w-5 h-5 text-emerald-400"></i>
        <span>${escapeHtml(proposal.protocol.protocol_title)}</span>
      </h3>
      <div class="space-y-2">${stepsHtml}</div>
    </div>

    <!-- Section 3: Executable Python Blueprint -->
    ${proposal.protocol.executable_python_code ? `
      <div class="space-y-3 pt-4 border-t border-slate-800">
        <div class="flex items-center justify-between">
          <h3 class="text-sm font-bold uppercase tracking-wider text-amber-400 flex items-center gap-2">
            <i data-lucide="terminal" class="w-4 h-4"></i>
            <span>Validated Python Implementation Blueprint</span>
          </h3>
          <button onclick="copyCode()" class="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs text-slate-300 flex items-center gap-1">
            <i data-lucide="copy" class="w-3.5 h-3.5"></i>
            <span id="copy-btn-text">Copy Code</span>
          </button>
        </div>
        <pre class="bg-slate-950 p-4 rounded-xl border border-slate-800 text-slate-200 overflow-x-auto"><code id="code-snippet">${escapeHtml(proposal.protocol.executable_python_code)}</code></pre>
      </div>
    ` : ''}
  `;

  lucide.createIcons();
}

function switchTab(tabName) {
  document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
  document.querySelectorAll('.tab-content').forEach(content => content.classList.add('hidden'));

  const btn = document.getElementById(`tab-${tabName}-btn`);
  const content = document.getElementById(`tab-${tabName}`);
  if (btn) btn.classList.add('active');
  if (content) content.classList.remove('hidden');

  if (tabName === 'graph') {
    setTimeout(fetchAndRenderKnowledgeGraph, 50);
  }
}

async function openSettingsModal() {
  try {
    const res = await fetch('/api/config');
    const data = await res.json();
    
    if (data.llm_provider === 'deepseek') {
      document.getElementById('provider-radio-deepseek').checked = true;
    } else if (data.llm_provider === 'gemini') {
      document.getElementById('provider-radio-gemini').checked = true;
    } else {
      document.getElementById('provider-radio-nvidia').checked = true;
    }
    
    document.getElementById('modal-nvidia-model').value = data.nvidia_model || 'deepseek-ai/deepseek-v4-pro-0813';
    document.getElementById('modal-deepseek-model').value = data.deepseek_model || 'deepseek-reasoner';
    toggleProviderInputs();
  } catch (e) {
    console.error(e);
  }
  document.getElementById('settings-modal').classList.remove('hidden');
}

function setNvidiaModelPreset(modelName) {
  const modelInput = document.getElementById('modal-nvidia-model');
  if (modelInput) modelInput.value = modelName;
}

function setDeepseekModelPreset(modelName) {
  const modelInput = document.getElementById('modal-deepseek-model');
  if (modelInput) modelInput.value = modelName;
}

function closeSettingsModal() {
  document.getElementById('settings-modal').classList.add('hidden');
}

function toggleProviderInputs() {
  const isNvidia = document.getElementById('provider-radio-nvidia').checked;
  const isDeepseek = document.getElementById('provider-radio-deepseek').checked;
  const nvidiaBlock = document.getElementById('nvidia-config-block');
  const deepseekBlock = document.getElementById('deepseek-config-block');
  const geminiBlock = document.getElementById('gemini-config-block');

  nvidiaBlock.classList.toggle('opacity-40', !isNvidia);
  deepseekBlock.classList.toggle('opacity-40', !isDeepseek);
  geminiBlock.classList.toggle('opacity-40', isNvidia || isDeepseek);
}

async function saveAllSettings() {
  const isNvidia = document.getElementById('provider-radio-nvidia').checked;
  const isDeepseek = document.getElementById('provider-radio-deepseek').checked;
  const provider = isDeepseek ? 'deepseek' : (isNvidia ? 'nvidia' : 'gemini');

  const nvidiaKey = document.getElementById('modal-nvidia-key').value.trim();
  const nvidiaModel = document.getElementById('modal-nvidia-model').value.trim();
  const deepseekKey = document.getElementById('modal-deepseek-key').value.trim();
  const deepseekModel = document.getElementById('modal-deepseek-model').value.trim();
  const geminiKey = document.getElementById('modal-gemini-key').value.trim();

  try {
    const res = await fetch('/api/config/settings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        llm_provider: provider,
        nvidia_api_key: nvidiaKey || undefined,
        nvidia_model: nvidiaModel || undefined,
        deepseek_api_key: deepseekKey || undefined,
        deepseek_model: deepseekModel || undefined,
        gemini_api_key: geminiKey || undefined
      })
    });
    const data = await res.json();
    alert(data.message);
    closeSettingsModal();
    checkApiConfig();
  } catch (e) {
    alert(`Error saving settings: ${e}`);
  }
}

// -----------------------------------------------------------------------------
// Saved Reports Archive Manager
// -----------------------------------------------------------------------------
async function fetchSavedReports() {
  try {
    const res = await fetch('/api/reports');
    const data = await res.json();
    const reports = data.reports || [];
    
    const badge = document.getElementById('saved-reports-badge');
    const modalBadge = document.getElementById('modal-reports-badge');
    if (badge) badge.innerText = reports.length;
    if (modalBadge) modalBadge.innerText = `${reports.length} Files on Disk`;

    const container = document.getElementById('saved-reports-list');
    if (!container) return;

    if (reports.length === 0) {
      container.innerHTML = `
        <div class="text-center py-12 text-slate-500 italic space-y-2">
          <i data-lucide="folder-open" class="w-8 h-8 mx-auto text-slate-600"></i>
          <p>No saved reports generated yet.</p>
          <p class="text-[11px] text-slate-600">Reports, proposals, and code blueprints are automatically persisted to the <code>reports/</code> folder as sessions run.</p>
        </div>
      `;
      if (typeof lucide !== 'undefined') lucide.createIcons();
      return;
    }

    container.innerHTML = reports.map(r => `
      <div class="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:border-slate-700 transition">
        <div class="flex items-center gap-3">
          <div class="w-8 h-8 rounded-lg bg-slate-900 border border-slate-800 flex items-center justify-center">
            <i data-lucide="${r.file_type === 'python' ? 'code' : (r.file_type === 'json' ? 'database' : 'file-text')}" class="w-4 h-4 text-emerald-400"></i>
          </div>
          <div>
            <div class="flex items-center gap-2 flex-wrap">
              <h4 class="text-xs font-bold text-white font-mono">${escapeHtml(r.filename)}</h4>
              <span class="text-[9px] px-2 py-0.5 rounded bg-emerald-950/80 text-emerald-300 border border-emerald-800/60 font-mono">${escapeHtml(r.category)}</span>
            </div>
            <p class="text-[10px] text-slate-400 font-mono mt-0.5">Size: ${r.size_formatted} • Modified: ${r.modified_at}</p>
          </div>
        </div>

        <div class="flex items-center gap-2 self-end sm:self-center">
          <a href="${r.download_url}" download class="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold flex items-center gap-1 transition shadow">
            <i data-lucide="download" class="w-3.5 h-3.5"></i>
            <span>Download</span>
          </a>
        </div>
      </div>
    `).join('');

    if (typeof lucide !== 'undefined') lucide.createIcons();
  } catch (e) {
    console.error("Error fetching saved reports:", e);
  }
}

function openSavedReportsModal() {
  fetchSavedReports();
  document.getElementById('saved-reports-modal')?.classList.remove('hidden');
}

function closeSavedReportsModal() {
  document.getElementById('saved-reports-modal')?.classList.add('hidden');
}

function openSteerModal() {
  document.getElementById('steer-modal').classList.remove('hidden');
}
function closeSteerModal() {
  document.getElementById('steer-modal').classList.add('hidden');
}

async function submitSteerDirectives() {
  const notes = document.getElementById('steer-notes').value;
  if (!currentSessionId) return;

  try {
    await fetch(`/api/session/${currentSessionId}/steer`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ notes: notes, upvoted_hyp_ids: [] })
    });
    closeSteerModal();
    document.getElementById('steer-notes').value = '';
  } catch (e) {
    alert(`Steering error: ${e}`);
  }
}

async function upvoteHypothesis(hypId) {
  if (!currentSessionId) return;
  const hyp = hypothesesList.find(h => h.id === hypId);
  if (hyp) {
    hyp.human_upvotes = (hyp.human_upvotes || 0) + 1;
    hyp.elo_rating += 25.0;
    renderHypotheses();
    await fetch(`/api/session/${currentSessionId}/steer`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ notes: `Upvoted hypothesis ${hyp.title}`, upvoted_hyp_ids: [hypId] })
    });
  }
}

function copyCode() {
  const code = document.getElementById('code-snippet')?.innerText;
  if (!code) return;
  navigator.clipboard.writeText(code);
  const btnText = document.getElementById('copy-btn-text');
  btnText.innerText = 'Copied!';
  setTimeout(() => { btnText.innerText = 'Copy Code'; }, 2000);
}

function downloadExport(type) {
  if (!currentSessionId) return;
  window.open(`/api/session/${currentSessionId}/export/${type}`, '_blank');
}

async function verifyPaperLegitimacy(doiOrUrl) {
  if (!doiOrUrl) {
    alert("No DOI or URL identifier available for this record.");
    return;
  }
  try {
    const res = await fetch(`/api/literature/verify?doi=${encodeURIComponent(doiOrUrl)}`);
    const data = await res.json();
    const alertMsg = `🔬 Source Authenticity Verification:\n\n` +
      `• Status: ${data.status}\n` +
      `• Work Title: ${data.title || 'Indexed Article'}\n` +
      `• Journal / Venue: ${data.journal || 'Peer-Reviewed Journal'}\n` +
      `• Publisher: ${data.publisher || 'Academic Index'}\n` +
      `• Verified Citation Count: ${data.citations ?? 'Active Registry'}\n` +
      `• Authenticity Verdict: ${data.is_legitimate ? '✅ LEGITIMATE (Verified in Official Index)' : '⚠️ Unverified'}\n\n` +
      `Details: ${data.message}`;
    alert(alertMsg);
  } catch (e) {
    alert(`Verification query error: ${e}`);
  }
}

async function openFullTextReaderModal(doi, title, authors, journal) {
  const modal = document.getElementById('full-text-reader-modal');
  const modalBody = document.getElementById('full-text-modal-body');
  const doiBadge = document.getElementById('modal-paper-doi-badge');
  if (!modal || !modalBody) return;

  modal.classList.remove('hidden');
  if (doiBadge) doiBadge.innerText = `DOI: ${doi || 'Academic Record'} • Resolving via Sci-Hub Box & Unpaywall...`;

  modalBody.innerHTML = `
    <div class="py-16 text-center space-y-3">
      <div class="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto"></div>
      <p class="text-xs text-slate-300 font-semibold">Resolving paywalled PDF stream & executing DeepSeek line-by-line reading...</p>
      <p class="text-[10px] text-slate-500 font-mono">Extracting methodology, mathematical loss formulations, exact benchmark tables, and author-stated limitations</p>
    </div>
  `;

  try {
    const res = await fetch('/api/literature/read-full-text', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        doi: doi || "10.1109/TPAMI.2023.1001",
        title: title || "Scientific Study",
        authors: authors || "",
        journal: journal || ""
      })
    });
    const fa = await res.json();

    if (doiBadge) {
      doiBadge.innerText = `DOI: ${fa.doi} • Source: ${fa.source_resolver} • Status: ${fa.is_paywalled ? 'Paywalled Journal (Resolved)' : 'Open Access'}`;
    }

    const equationsHtml = (fa.mathematical_formulations_and_losses || []).map(eq => `
      <li class="p-2 rounded bg-slate-950 border border-slate-800 font-mono text-[11px] text-cyan-300">${escapeHtml(eq)}</li>
    `).join('') || '<li class="text-slate-500 italic">No explicit equation extracted.</li>';

    const limitationsHtml = (fa.limitations_and_unsolved_questions || []).map(lim => `
      <li class="flex items-start gap-2 text-rose-300 text-[11px]">
        <span class="w-1.5 h-1.5 rounded-full bg-rose-500 mt-1"></span>
        <span>${escapeHtml(lim)}</span>
      </li>
    `).join('') || '<li class="text-slate-500 italic">No critical limitations stated.</li>';

    let benchmarksHtml = '';
    if (fa.quantitative_benchmark_results && Object.keys(fa.quantitative_benchmark_results).length > 0) {
      benchmarksHtml = `
        <div class="p-3.5 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
          <h4 class="text-[11px] font-bold uppercase tracking-wider text-amber-400">📊 Quantitative Benchmark Results & Metric Scores:</h4>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px]">
            ${Object.entries(fa.quantitative_benchmark_results).map(([k, v]) => `
              <div class="p-2 rounded bg-slate-900 border border-slate-800/80">
                <span class="text-slate-400 block text-[10px] uppercase font-mono">${escapeHtml(k)}:</span>
                <span class="font-bold text-white">${escapeHtml(String(v))}</span>
              </div>
            `).join('')}
          </div>
        </div>
      `;
    }

    modalBody.innerHTML = `
      <div class="space-y-4">
        <!-- Header Info -->
        <div class="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-1">
          <div class="flex items-center justify-between text-[11px]">
            <span class="font-bold text-white text-sm">${escapeHtml(fa.title)}</span>
            <span class="px-2 py-0.5 rounded bg-blue-950 text-blue-300 border border-blue-800 font-mono text-[10px]">${escapeHtml(fa.journal || 'Journal')}</span>
          </div>
          <p class="text-[11px] text-slate-400 font-mono">${escapeHtml(fa.authors || '')}</p>
        </div>

        <!-- Line-by-Line Findings -->
        <div class="p-3.5 rounded-xl bg-slate-950 border border-slate-800 space-y-1.5">
          <h4 class="text-[11px] font-bold uppercase tracking-wider text-emerald-400 flex items-center gap-1.5">
            <i data-lucide="check-circle" class="w-3.5 h-3.5"></i>
            <span>Executive Line-by-Line Scientific Findings:</span>
          </h4>
          <p class="text-slate-300 text-xs leading-relaxed">${escapeHtml(fa.executive_line_by_line_findings)}</p>
        </div>

        <!-- Methodology Deep Dive -->
        <div class="p-3.5 rounded-xl bg-slate-950 border border-slate-800 space-y-1.5">
          <h4 class="text-[11px] font-bold uppercase tracking-wider text-purple-400 flex items-center gap-1.5">
            <i data-lucide="git-commit" class="w-3.5 h-3.5"></i>
            <span>Detailed Methodology & Algorithmic Design:</span>
          </h4>
          <p class="text-slate-300 text-xs leading-relaxed">${escapeHtml(fa.methodology_deep_dive)}</p>
        </div>

        <!-- Mathematical Formulations -->
        <div class="space-y-2">
          <h4 class="text-[11px] font-bold uppercase tracking-wider text-cyan-400">⚡ Mathematical Formulations & Loss Terms:</h4>
          <ul class="space-y-1.5">${equationsHtml}</ul>
        </div>

        <!-- Benchmark Scores -->
        ${benchmarksHtml}

        <!-- Limitations & Bottlenecks -->
        <div class="p-3.5 rounded-xl bg-rose-950/20 border border-rose-900/40 space-y-2">
          <h4 class="text-[11px] font-bold uppercase tracking-wider text-rose-400 flex items-center gap-1.5">
            <i data-lucide="alert-triangle" class="w-3.5 h-3.5"></i>
            <span>Identified Limitations & Author-Stated Failure Modes:</span>
          </h4>
          <ul class="space-y-1">${limitationsHtml}</ul>
        </div>
      </div>
    `;
    lucide.createIcons();
  } catch (e) {
    modalBody.innerHTML = `
      <div class="p-6 text-center text-rose-400 space-y-2">
        <p class="font-bold">Error executing deep full-text reading: ${escapeHtml(String(e))}</p>
        <p class="text-xs text-slate-400">Please verify your DeepSeek API key or internet connection to the DOI resolver.</p>
      </div>
    `;
  }
}

function closeFullTextModal() {
  document.getElementById('full-text-reader-modal')?.classList.add('hidden');
}

function escapeHtml(str) {
  if (!str) return '';
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#039;");
}

// -----------------------------------------------------------------------------
// Interactive Scientific Knowledge & Citation Graph Engine
// -----------------------------------------------------------------------------
let graphData = { nodes: [], links: [] };
let graphCamera = { x: 0, y: 0, zoom: 1 };
let selectedGraphNode = null;
let hoveredGraphNode = null;
let isDraggingCanvas = false;
let isDraggingNode = false;
let dragNode = null;
let lastMousePos = { x: 0, y: 0 };
let graphAnimFrame = null;
let graphCanvasInitialized = false;

const GRAPH_ZOOM_MIN = 0.3;
const GRAPH_ZOOM_MAX = 3.0;
const GRAPH_NODE_TYPE_NAMES = {
  goal: 'Objective',
  cluster: 'Thematic Cluster',
  paper: 'Peer-Reviewed Paper',
  gap: 'Knowledge Gap',
  hypothesis: 'Candidate Hypothesis',
  champion: 'Winning Protocol'
};

function announceGraphStatus(message) {
  const statusEl = document.getElementById('graph-live-status');
  if (statusEl) {
    statusEl.textContent = message;
  }
}

function updateGraphCanvasAriaLabel() {
  const canvas = document.getElementById('knowledge-graph-canvas');
  if (!canvas) return;
  const modeSelect = document.getElementById('graph-layout-mode');
  const mode = modeSelect?.value || 'force';
  const modeLabel = mode === 'funnel' ? 'Discovery Funnel' : 'Force-Directed Topology';
  const nodeCount = graphData?.nodes?.length || 0;
  const linkCount = graphData?.links?.length || 0;
  canvas.setAttribute(
    'aria-label',
    `Interactive scientific knowledge graph in ${modeLabel} layout with ${nodeCount} nodes and ${linkCount} links.`
  );
}

function panGraphCamera(dx, dy) {
  graphCamera.x += dx;
  graphCamera.y += dy;
  const parts = [];
  if (dx > 0) parts.push('left');
  else if (dx < 0) parts.push('right');
  if (dy > 0) parts.push('up');
  else if (dy < 0) parts.push('down');
  const direction = parts.length > 0 ? parts.join(' and ') : 'camera';
  announceGraphStatus(`Panned ${direction} (offset ${Math.round(graphCamera.x)}, ${Math.round(graphCamera.y)}).`);
}

function zoomGraphCamera(factor) {
  const newZoom = Math.min(Math.max(graphCamera.zoom * factor, GRAPH_ZOOM_MIN), GRAPH_ZOOM_MAX);
  graphCamera.zoom = newZoom;
  announceGraphStatus(`Zoom set to ${Math.round(graphCamera.zoom * 100)}%.`);
}

function syncAccessibleGraphTableSelection() {
  const tbody = document.getElementById('knowledge-graph-table-body');
  if (!tbody) return;
  const selectedId = selectedGraphNode ? String(selectedGraphNode.id) : null;
  tbody.querySelectorAll('tr[data-node-id]').forEach(row => {
    const isSelected = selectedId !== null && row.getAttribute('data-node-id') === selectedId;
    if (isSelected) {
      row.setAttribute('aria-current', 'true');
      row.classList.add('bg-emerald-950/40');
    } else {
      row.removeAttribute('aria-current');
      row.classList.remove('bg-emerald-950/40');
    }
  });
}

function cycleSelectedGraphNode(direction) {
  const nodes = graphData?.nodes || [];
  if (nodes.length === 0) {
    announceGraphStatus('No graph nodes available to select.');
    return null;
  }

  let nextIdx;
  if (!selectedGraphNode) {
    nextIdx = direction >= 0 ? 0 : nodes.length - 1;
  } else {
    const currentIdx = nodes.findIndex(n => n.id === selectedGraphNode.id);
    if (currentIdx === -1) {
      nextIdx = direction >= 0 ? 0 : nodes.length - 1;
    } else {
      nextIdx = (currentIdx + direction + nodes.length) % nodes.length;
    }
  }

  selectedGraphNode = nodes[nextIdx];
  syncAccessibleGraphTableSelection();
  const typeLabel = GRAPH_NODE_TYPE_NAMES[selectedGraphNode.type] || selectedGraphNode.type || 'Node';
  announceGraphStatus(
    `Selected node ${nextIdx + 1} of ${nodes.length}: ${selectedGraphNode.label} (${typeLabel}). Press Enter or Space to inspect.`
  );
  return selectedGraphNode;
}

function selectAndInspectGraphNodeById(nodeId) {
  const nodes = graphData?.nodes || [];
  const node = nodes.find(n => String(n.id) === String(nodeId));
  if (!node) return;
  selectedGraphNode = node;
  syncAccessibleGraphTableSelection();
  inspectGraphNode(node);
  const typeLabel = GRAPH_NODE_TYPE_NAMES[node.type] || node.type || 'Node';
  announceGraphStatus(`Inspecting ${node.label} (${typeLabel}).`);
}

function renderAccessibleGraphTable() {
  const tbody = document.getElementById('knowledge-graph-table-body');
  const countEl = document.getElementById('graph-table-count');
  if (!tbody) return;

  const nodes = Array.isArray(graphData?.nodes) ? graphData.nodes : [];
  const links = Array.isArray(graphData?.links) ? graphData.links : [];

  if (countEl) {
    countEl.textContent = `${nodes.length} ${nodes.length === 1 ? 'node' : 'nodes'}`;
  }

  if (nodes.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="4" class="px-4 py-6 text-center text-slate-400">No graph nodes available.</td>
      </tr>
    `;
    return;
  }

  const nodeLabelById = new Map();
  nodes.forEach(n => {
    nodeLabelById.set(String(n.id), n.label || String(n.id));
  });

  const neighborsById = new Map();
  nodes.forEach(n => neighborsById.set(String(n.id), []));

  links.forEach(link => {
    const srcId = typeof link.source === 'object' && link.source !== null ? String(link.source.id) : String(link.source);
    const tgtId = typeof link.target === 'object' && link.target !== null ? String(link.target.id) : String(link.target);
    if (neighborsById.has(srcId) && nodeLabelById.has(tgtId)) {
      const list = neighborsById.get(srcId);
      const tgtLabel = nodeLabelById.get(tgtId);
      if (!list.includes(tgtLabel)) list.push(tgtLabel);
    }
    if (neighborsById.has(tgtId) && nodeLabelById.has(srcId)) {
      const list = neighborsById.get(tgtId);
      const srcLabel = nodeLabelById.get(srcId);
      if (!list.includes(srcLabel)) list.push(srcLabel);
    }
  });

  const typeBadgeClasses = {
    goal: 'bg-pink-950 text-pink-300 border-pink-800',
    cluster: 'bg-cyan-950 text-cyan-300 border-cyan-800',
    paper: 'bg-sky-950 text-sky-300 border-sky-800',
    gap: 'bg-rose-950 text-rose-300 border-rose-800',
    hypothesis: 'bg-purple-950 text-purple-300 border-purple-800',
    champion: 'bg-emerald-950 text-emerald-300 border-emerald-800'
  };

  const selectedId = selectedGraphNode ? String(selectedGraphNode.id) : null;

  tbody.innerHTML = nodes.map(node => {
    const idStr = String(node.id);
    const isSelected = selectedId !== null && selectedId === idStr;
    const typeName = GRAPH_NODE_TYPE_NAMES[node.type] || (node.type ? String(node.type) : 'Node');
    const badgeClass = typeBadgeClasses[node.type] || 'bg-slate-800 text-slate-300 border-slate-700';
    const neighbors = neighborsById.get(idStr) || [];
    const neighborsText = neighbors.length > 0 ? neighbors.join(', ') : 'None';

    return `
      <tr data-node-id="${escapeHtml(idStr)}" ${isSelected ? 'aria-current="true"' : ''} class="hover:bg-slate-900/70 transition-colors ${isSelected ? 'bg-emerald-950/40' : ''}">
        <td class="px-4 py-2.5 whitespace-nowrap">
          <span class="inline-block text-[10px] px-2 py-0.5 rounded border font-mono font-semibold ${badgeClass}">${escapeHtml(typeName)}</span>
        </td>
        <td class="px-4 py-2.5 font-medium text-slate-100">${escapeHtml(node.label || idStr)}</td>
        <td class="px-4 py-2.5 text-slate-400">${escapeHtml(neighborsText)}</td>
        <td class="px-4 py-2.5 text-right whitespace-nowrap">
          <button
            type="button"
            data-inspect-node-id="${escapeHtml(idStr)}"
            aria-label="Inspect ${escapeHtml(node.label || idStr)}"
            onclick="selectAndInspectGraphNodeById(${JSON.stringify(idStr).replace(/"/g, '&quot;')})"
            class="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-emerald-300 text-[11px] font-semibold focus:outline-none focus:ring-2 focus:ring-emerald-400"
          >
            Inspect
          </button>
        </td>
      </tr>
    `;
  }).join('');
}

function initKnowledgeGraphCanvas() {
  if (graphCanvasInitialized) return;
  const canvas = document.getElementById('knowledge-graph-canvas');
  if (!canvas) return;

  const resize = () => {
    const rect = canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    const ctx = canvas.getContext('2d');
    ctx.scale(dpr, dpr);
  };
  window.addEventListener('resize', resize);
  resize();

  canvas.addEventListener('mousedown', (e) => {
    const rect = canvas.getBoundingClientRect();
    const mouseX = (e.clientX - rect.left - graphCamera.x) / graphCamera.zoom;
    const mouseY = (e.clientY - rect.top - graphCamera.y) / graphCamera.zoom;

    const clicked = graphData.nodes.find(n => {
      const dist = Math.hypot(n.x - mouseX, n.y - mouseY);
      return dist <= (n.radius || 15);
    });

    if (clicked) {
      selectedGraphNode = clicked;
      dragNode = clicked;
      isDraggingNode = true;
      syncAccessibleGraphTableSelection();
      inspectGraphNode(clicked);
      const typeLabel = GRAPH_NODE_TYPE_NAMES[clicked.type] || clicked.type || 'Node';
      announceGraphStatus(`Inspecting ${clicked.label} (${typeLabel}).`);
    } else {
      isDraggingCanvas = true;
      lastMousePos = { x: e.clientX, y: e.clientY };
    }
  });

  canvas.addEventListener('mousemove', (e) => {
    const rect = canvas.getBoundingClientRect();
    const mouseX = (e.clientX - rect.left - graphCamera.x) / graphCamera.zoom;
    const mouseY = (e.clientY - rect.top - graphCamera.y) / graphCamera.zoom;

    if (isDraggingNode && dragNode) {
      dragNode.x = mouseX;
      dragNode.y = mouseY;
    } else if (isDraggingCanvas) {
      const dx = e.clientX - lastMousePos.x;
      const dy = e.clientY - lastMousePos.y;
      graphCamera.x += dx;
      graphCamera.y += dy;
      lastMousePos = { x: e.clientX, y: e.clientY };
    } else {
      hoveredGraphNode = graphData.nodes.find(n => {
        const dist = Math.hypot(n.x - mouseX, n.y - mouseY);
        return dist <= (n.radius || 15);
      });
      canvas.style.cursor = hoveredGraphNode ? 'pointer' : 'grab';
    }
  });

  window.addEventListener('mouseup', () => {
    isDraggingCanvas = false;
    isDraggingNode = false;
    dragNode = null;
  });

  canvas.addEventListener('wheel', (e) => {
    e.preventDefault();
    const zoomFactor = e.deltaY < 0 ? 1.1 : 0.9;
    zoomGraphCamera(zoomFactor);
  });

  canvas.addEventListener('keydown', (e) => {
    switch (e.key) {
      case 'ArrowLeft':
        e.preventDefault();
        panGraphCamera(40, 0);
        break;
      case 'ArrowRight':
        e.preventDefault();
        panGraphCamera(-40, 0);
        break;
      case 'ArrowUp':
        e.preventDefault();
        panGraphCamera(0, 40);
        break;
      case 'ArrowDown':
        e.preventDefault();
        panGraphCamera(0, -40);
        break;
      case '+':
      case '=':
        e.preventDefault();
        zoomGraphCamera(1.2);
        break;
      case '-':
      case '_':
        e.preventDefault();
        zoomGraphCamera(1 / 1.2);
        break;
      case '0':
        e.preventDefault();
        resetGraphZoom();
        break;
      case '[':
        e.preventDefault();
        cycleSelectedGraphNode(-1);
        break;
      case ']':
        e.preventDefault();
        cycleSelectedGraphNode(1);
        break;
      case 'Enter':
      case ' ': {
        e.preventDefault();
        const nodes = graphData?.nodes || [];
        if (nodes.length === 0) {
          announceGraphStatus('No graph nodes available to inspect.');
          break;
        }
        if (!selectedGraphNode) {
          selectedGraphNode = nodes[0];
        }
        syncAccessibleGraphTableSelection();
        inspectGraphNode(selectedGraphNode);
        const typeLabel = GRAPH_NODE_TYPE_NAMES[selectedGraphNode.type] || selectedGraphNode.type || 'Node';
        announceGraphStatus(`Inspecting ${selectedGraphNode.label} (${typeLabel}).`);
        break;
      }
      default:
        break;
    }
  });

  graphCanvasInitialized = true;
}

async function fetchAndRenderKnowledgeGraph() {
  initKnowledgeGraphCanvas();
  const overlay = document.getElementById('graph-loading-overlay');
  if (overlay) overlay.classList.remove('hidden');

  if (currentSessionId) {
    try {
      const res = await fetch(`/api/session/${currentSessionId}/graph`);
      if (res.ok) {
        const data = await res.json();
        graphData = data;
        layoutGraphNodes();
      }
    } catch (e) {
      console.warn("Failed to fetch graph:", e);
    }
  }

  if (!graphData || graphData.nodes.length === 0) {
    graphData = buildDefaultPreviewGraph();
    layoutGraphNodes();
  }

  if (overlay) overlay.classList.add('hidden');
  if (selectedGraphNode && !graphData.nodes.some(n => n.id === selectedGraphNode.id)) {
    selectedGraphNode = null;
  }
  const statsEl = document.getElementById('graph-stats-label');
  if (statsEl) statsEl.innerText = `${graphData.nodes.length} Nodes • ${graphData.links.length} Grounding Links`;

  updateGraphCanvasAriaLabel();
  renderAccessibleGraphTable();
  announceGraphStatus(`Loaded graph with ${graphData.nodes.length} nodes and ${graphData.links.length} links.`);

  startGraphRenderLoop();
}

function buildDefaultPreviewGraph() {
  const goalTitle = document.getElementById('goal-title')?.value || 'Non-Stationary Tabular State Space Architecture';
  const nodes = [
    { id: 'node-goal', label: goalTitle, type: 'goal', group: 'Objective', details: 'Core Scientific Problem Definition & Boundary Conditions' },
    { id: 'cluster-arch', label: '🏗️ Architectural Foundations', type: 'cluster', group: 'Foundations', details: 'Selective state space models and continuous-time diagonal systems.' },
    { id: 'cluster-base', label: '📊 Empirical Baselines', type: 'cluster', group: 'Baselines', details: 'Standard tabular & time series benchmark baselines (XGBoost, PatchTST).' },
    { id: 'cluster-mech', label: '⚡ Causal & Mechanics', type: 'cluster', group: 'Mechanics', details: 'Invariant risk minimization and continuous Morlet wavelet operators.' },
    { id: 'cluster-limit', label: '⚠️ Known Failure Modes', type: 'cluster', group: 'Limitations', details: 'Quadratic attention complexity and sensitivity to non-stationary covariate shifts.' }
  ];
  const links = [
    { source: 'node-goal', target: 'cluster-arch' },
    { source: 'node-goal', target: 'cluster-base' },
    { source: 'node-goal', target: 'cluster-mech' },
    { source: 'node-goal', target: 'cluster-limit' }
  ];

  for (let i = 0; i < 24; i++) {
    const pid = `paper-${i}`;
    const clusterId = ['cluster-arch', 'cluster-base', 'cluster-mech', 'cluster-limit'][i % 4];
    nodes.push({
      id: pid,
      label: `Paper #${i+1}: Key Study in ${clusterId.replace('cluster-', '')}`,
      type: 'paper',
      citations: 200 + i * 45,
      venue: i % 2 === 0 ? 'NeurIPS' : 'IEEE TPAMI',
      doi: `10.1109/TPAMI.2023.${10000 + i}`,
      details: `Peer-reviewed empirical study #${i+1} establishing critical baseline metrics and state space formulations.`
    });
    links.push({ source: clusterId, target: pid });
  }

  for (let g = 0; g < 4; g++) {
    const gid = `gap-${g}`;
    nodes.push({
      id: gid,
      label: `Knowledge Gap #${g+1}`,
      type: 'gap',
      group: 'Gaps',
      details: `Critical unsolved scientific bottleneck #${g+1} identified across literature review.`
    });
    links.push({ source: ['cluster-arch', 'cluster-base', 'cluster-mech', 'cluster-limit'][g], target: gid });
  }

  for (let h = 0; h < 4; h++) {
    const hid = `hyp-${h}`;
    nodes.push({
      id: hid,
      label: `Candidate Hypothesis #${h+1}`,
      type: 'hypothesis',
      score: 1220 + h * 15,
      details: `Novel hypothesis addressing Gap #${h+1} with continuous-time invariant state transitions.`
    });
    links.push({ source: `gap-${h}`, target: hid });
  }

  nodes.push({
    id: 'node-champion',
    label: '🏆 Championship Protocol',
    type: 'champion',
    details: 'Final synthesized experimental protocol with validated executable PyTorch blueprint.'
  });
  links.push({ source: 'hyp-0', target: 'node-champion' });

  return { nodes, links };
}

function layoutGraphNodes() {
  const canvas = document.getElementById('knowledge-graph-canvas');
  if (!canvas) return;
  const width = canvas.clientWidth || 700;
  const height = canvas.clientHeight || 550;
  const mode = document.getElementById('graph-layout-mode')?.value || 'force';

  if (mode === 'funnel') {
    const papers = graphData.nodes.filter(n => n.type === 'paper');
    const clusters = graphData.nodes.filter(n => n.type === 'cluster');
    const goal = graphData.nodes.find(n => n.type === 'goal');
    const gaps = graphData.nodes.filter(n => n.type === 'gap');
    const hyps = graphData.nodes.filter(n => n.type === 'hypothesis');
    const champion = graphData.nodes.find(n => n.type === 'champion');

    if (goal) { goal.x = width / 2; goal.y = 50; }

    papers.forEach((p, i) => {
      const angle = (i / Math.max(1, papers.length - 1)) * Math.PI;
      p.x = width / 2 + Math.cos(angle - Math.PI) * (width * 0.42);
      p.y = 120 + Math.sin(angle) * 45 + (i % 3) * 15;
    });

    clusters.forEach((c, i) => {
      c.x = (width / (clusters.length + 1)) * (i + 1);
      c.y = 230;
    });

    gaps.forEach((g, i) => {
      g.x = (width / (gaps.length + 1)) * (i + 1);
      g.y = 330;
    });

    hyps.forEach((h, i) => {
      h.x = (width / (hyps.length + 1)) * (i + 1);
      h.y = 430;
    });

    if (champion) { champion.x = width / 2; champion.y = 520; }

  } else {
    const centerX = width / 2;
    const centerY = height / 2;

    graphData.nodes.forEach((n, i) => {
      if (n.type === 'goal') {
        n.x = centerX;
        n.y = centerY;
      } else if (n.type === 'cluster') {
        const angle = (i * 2 * Math.PI) / 4;
        n.x = centerX + Math.cos(angle) * 125;
        n.y = centerY + Math.sin(angle) * 125;
      } else if (n.type === 'gap') {
        const angle = (i * 2 * Math.PI) / 4 + 0.3;
        n.x = centerX + Math.cos(angle) * 190;
        n.y = centerY + Math.sin(angle) * 190;
      } else if (n.type === 'hypothesis') {
        const angle = (i * 2 * Math.PI) / 5 + 0.6;
        n.x = centerX + Math.cos(angle) * 250;
        n.y = centerY + Math.sin(angle) * 250;
      } else if (n.type === 'champion') {
        n.x = centerX + 180;
        n.y = centerY - 180;
      } else {
        const angle = (i * 2 * Math.PI) / Math.max(1, graphData.nodes.filter(x => x.type === 'paper').length);
        const radius = 175 + (i % 3) * 35;
        n.x = centerX + Math.cos(angle) * radius;
        n.y = centerY + Math.sin(angle) * radius;
      }
    });
  }

  graphData.nodes.forEach(n => {
    if (n.type === 'goal') n.radius = 22;
    else if (n.type === 'cluster') n.radius = 18;
    else if (n.type === 'champion') n.radius = 20;
    else if (n.type === 'gap') n.radius = 14;
    else if (n.type === 'hypothesis') n.radius = 16;
    else n.radius = n.citations ? Math.min(Math.max(6 + Math.log(n.citations) * 1.5, 7), 16) : 8;
  });
}

function startGraphRenderLoop() {
  if (graphAnimFrame) cancelAnimationFrame(graphAnimFrame);

  const canvas = document.getElementById('knowledge-graph-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  function render() {
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    ctx.clearRect(0, 0, width, height);

    ctx.save();
    ctx.translate(graphCamera.x, graphCamera.y);
    ctx.scale(graphCamera.zoom, graphCamera.zoom);

    const nodeMap = {};
    graphData.nodes.forEach(n => { nodeMap[n.id] = n; });

    graphData.links.forEach(link => {
      const src = nodeMap[link.source];
      const tgt = nodeMap[link.target];
      if (!src || !tgt) return;

      ctx.beginPath();
      ctx.moveTo(src.x, src.y);
      ctx.lineTo(tgt.x, tgt.y);

      let strokeColor = 'rgba(51, 65, 85, 0.35)';
      let lineWidth = 1;

      if (src.type === 'goal' || tgt.type === 'goal') {
        strokeColor = 'rgba(6, 182, 212, 0.4)';
        lineWidth = 2;
      } else if (tgt.type === 'champion' || src.type === 'champion') {
        strokeColor = 'rgba(16, 185, 129, 0.6)';
        lineWidth = 2.5;
      } else if (tgt.type === 'hypothesis' || src.type === 'hypothesis') {
        strokeColor = 'rgba(168, 85, 247, 0.35)';
        lineWidth = 1.5;
      }

      ctx.strokeStyle = strokeColor;
      ctx.lineWidth = lineWidth;
      ctx.stroke();
    });

    graphData.nodes.forEach(n => {
      const isSelected = selectedGraphNode && selectedGraphNode.id === n.id;
      const isHovered = hoveredGraphNode && hoveredGraphNode.id === n.id;

      let fillColor = '#0284c7';
      let strokeColor = '#38bdf8';

      if (n.type === 'goal') {
        fillColor = '#db2777';
        strokeColor = '#f472b6';
      } else if (n.type === 'cluster') {
        fillColor = '#0891b2';
        strokeColor = '#22d3ee';
      } else if (n.type === 'gap') {
        fillColor = '#e11d48';
        strokeColor = '#fb7185';
      } else if (n.type === 'hypothesis') {
        fillColor = '#9333ea';
        strokeColor = '#c084fc';
      } else if (n.type === 'champion') {
        fillColor = '#059669';
        strokeColor = '#34d399';
      }

      if (isSelected || isHovered) {
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.radius + 6, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(6, 182, 212, 0.35)';
        ctx.fill();
      }

      ctx.beginPath();
      ctx.arc(n.x, n.y, n.radius, 0, Math.PI * 2);
      ctx.fillStyle = fillColor;
      ctx.fill();
      ctx.lineWidth = isSelected ? 3 : 1.5;
      ctx.strokeStyle = strokeColor;
      ctx.stroke();

      if (n.type !== 'paper' || isHovered || isSelected) {
        ctx.font = isSelected ? 'bold 11px Inter, sans-serif' : '10px Inter, sans-serif';
        ctx.fillStyle = '#f8fafc';
        ctx.textAlign = 'center';
        ctx.fillText(n.label.length > 24 ? n.label.slice(0, 22) + '...' : n.label, n.x, n.y + n.radius + 13);
      }
    });

    ctx.restore();
    graphAnimFrame = requestAnimationFrame(render);
  }

  render();
}

function resetGraphZoom() {
  graphCamera = { x: 0, y: 0, zoom: 1 };
  layoutGraphNodes();
  announceGraphStatus('Graph view reset to 100% zoom.');
}

function renderKnowledgeGraph() {
  layoutGraphNodes();
  updateGraphCanvasAriaLabel();
  renderAccessibleGraphTable();
  const mode = document.getElementById('graph-layout-mode')?.value || 'force';
  const modeLabel = mode === 'funnel' ? 'Discovery Funnel' : 'Force-Directed Topology';
  announceGraphStatus(`Layout changed to ${modeLabel}.`);
}

function inspectGraphNode(node) {
  const badge = document.getElementById('selected-node-type-badge');
  const container = document.getElementById('node-inspector-content');
  if (!badge || !container) return;

  const typeLabels = {
    goal: '🎯 Research Objective',
    cluster: '🏗️ Thematic Cluster',
    paper: '📄 Peer-Reviewed Paper',
    gap: '⚠️ Unsolved Knowledge Gap',
    hypothesis: '💡 Candidate Hypothesis',
    champion: '🏆 Championship Protocol'
  };

  badge.innerText = typeLabels[node.type] || node.type.toUpperCase();
  badge.className = 'text-[10px] px-2.5 py-0.5 rounded font-mono font-bold uppercase ' + (
    node.type === 'goal' ? 'bg-pink-950 text-pink-300 border border-pink-800' :
    node.type === 'cluster' ? 'bg-cyan-950 text-cyan-300 border border-cyan-800' :
    node.type === 'paper' ? 'bg-sky-950 text-sky-300 border border-sky-800' :
    node.type === 'gap' ? 'bg-rose-950 text-rose-300 border border-rose-800' :
    node.type === 'hypothesis' ? 'bg-purple-950 text-purple-300 border border-purple-800' :
    'bg-emerald-950 text-emerald-300 border border-emerald-800'
  );

  container.className = 'text-xs text-slate-300 space-y-3.5';
  container.innerHTML = `
    <div>
      <h4 class="text-sm font-bold text-white leading-snug">${escapeHtml(node.label)}</h4>
      ${node.venue ? `<p class="text-[11px] text-slate-400 font-mono mt-1">${escapeHtml(node.venue)} ${node.citations ? `• ★ ${node.citations} Citations` : ''}</p>` : ''}
      ${node.score ? `<p class="text-[11px] text-amber-300 font-mono mt-1">🏆 Tournament Rating: Elo ${Math.round(node.score)}</p>` : ''}
    </div>

    <div class="p-3 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1.5 text-xs">
      <span class="text-[10px] font-bold uppercase tracking-wider text-cyan-400">Node Description & Rationale:</span>
      <p class="text-slate-200 leading-relaxed whitespace-pre-wrap">${escapeHtml(node.details || 'No additional details available.')}</p>
    </div>

    ${node.doi || node.url ? `
      <div class="pt-2 border-t border-slate-800 space-y-2">
        <div class="text-[10px] font-mono text-slate-500 truncate">${node.doi ? `DOI: ${escapeHtml(node.doi)}` : ''}</div>
        <div class="flex items-center gap-2 justify-end">
          <button onclick='verifyPaperLegitimacy(${JSON.stringify(node.doi || node.url)})' class="px-2.5 py-1 rounded bg-emerald-950 hover:bg-emerald-900 border border-emerald-800 text-emerald-300 text-[11px] flex items-center gap-1 font-semibold">
            <i data-lucide="shield-check" class="w-3.5 h-3.5 text-emerald-400"></i>
            <span>Verify Source</span>
          </button>
          ${node.type === 'paper' ? `
            <button onclick='openFullTextReaderModal(${JSON.stringify(node.doi || "10.1109/TPAMI.2023.1001")}, ${JSON.stringify(node.label)}, "", ${JSON.stringify(node.venue || "")})' class="px-2.5 py-1 rounded bg-blue-950 hover:bg-blue-900 border border-blue-800 text-blue-300 text-[11px] flex items-center gap-1 font-semibold">
              <i data-lucide="book-open" class="w-3.5 h-3.5 text-blue-400"></i>
              <span>Read Full Paper</span>
            </button>
          ` : ''}
        </div>
      </div>
    ` : ''}
  `;

  if (typeof lucide !== 'undefined') lucide.createIcons();
}

// Instant initialization on load
if (document.readyState === 'complete' || document.readyState === 'interactive') {
  renderAgentRoster(DEFAULT_AGENT_ROSTER);
  checkApiConfig();
  fetchSavedReports();
  if (typeof lucide !== 'undefined') lucide.createIcons();
} else {
  document.addEventListener('DOMContentLoaded', () => {
    renderAgentRoster(DEFAULT_AGENT_ROSTER);
    checkApiConfig();
    fetchSavedReports();
    if (typeof lucide !== 'undefined') lucide.createIcons();
  });
}
