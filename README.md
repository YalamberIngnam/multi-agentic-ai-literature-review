# 🧬 AI Co-Scientist: Autonomous Multi-Agent Scientific Discovery Platform

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![NVIDIA NIM](https://img.shields.io/badge/NVIDIA%20NIM-Nemotron%20%7C%20Llama%203.1-76B900.svg?logo=nvidia&logoColor=white)](https://build.nvidia.com/)
[![DeepSeek](https://img.shields.io/badge/DeepSeek-V4%20Pro%20%7C%20R1-4B68FF.svg)](https://platform.deepseek.com/)
[![Google Gemini](https://img.shields.io/badge/Google%20GenAI-Gemini%202.5%20Pro-8E75B2.svg?logo=google&logoColor=white)](https://aistudio.google.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-EE4C2C.svg?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An autonomous, steerable multi-agent scientific discovery platform inspired by Google's breakthrough paper [*"Towards an AI co-scientist"*](https://arxiv.org/abs/2401.00000) (Gottweis et al., 2025). The system orchestrates **9 specialized autonomous AI scientists** to perform systematic literature reviews, resolve paywalled papers via **Sci-Hub Box**, execute line-by-line reading with **DeepSeek**, conduct pairwise debate tournaments with dynamic Elo calibration, and generate publication-grade research proposals with runnable **PyTorch** protocols.

---

## 📑 Table of Contents

- [Overview & Scientific Vision](#-overview--scientific-vision)
- [System Architecture](#-system-architecture)
- [The 9 Autonomous Scientific Agents](#-the-9-autonomous-scientific-agents)
- [Core Platform Capabilities](#-core-platform-capabilities)
  - [1. Domain Exploration & Sub-Domain Taxonomy Trees](#1-domain-exploration--sub-domain-taxonomy-trees)
  - [2. Sector & Dataset Matrix Extraction](#2-sector--dataset-matrix-extraction)
  - [3. Sci-Hub Box Paywall Resolver & Unpaywall Streaming](#3-sci-hub-box-paywall-resolver--unpaywall-streaming)
  - [4. DeepSeek Line-by-Line Full-Text Paper Reading](#4-deepseek-line-by-line-full-text-paper-reading)
  - [5. Dialectical Elo Tournament & Evolution](#5-dialectical-elo-tournament--evolution)
  - [6. White-Box Telemetry & Prompt Inspector](#6-white-box-telemetry--prompt-inspector)
  - [7. Persistent On-Disk Reports Archive](#7-persistent-on-disk-reports-archive)
- [Project Directory Structure](#-project-directory-structure)
- [Getting Started & Installation](#-getting-started--installation)
  - [Prerequisites](#prerequisites)
  - [Installation Steps](#installation-steps)
  - [API Key Configuration](#api-key-configuration)
- [Running the Platform](#-running-the-platform)
- [Automated Verification & Tests](#-automated-verification--tests)
- [Scientist-in-the-Loop Steering](#-scientist-in-the-loop-steering)
- [License & Citations](#-license--citations)

---

## 🔭 Overview & Scientific Vision

Modern scientific discovery is bottlenecked by the overwhelming volume of published literature, fragmented domains, and commercial publisher paywalls. **AI Co-Scientist** transforms human-AI research collaboration from passive summarization into an **active dialectical discovery engine**:

1. **Systematic Reviewing & Synthesis:** Evaluates 50+ papers per session, distinguishing foundational breakthroughs from the latest 3-year frontier (2023–2026).
2. **Unrestricted Knowledge Access:** Automatically detects paywalls and fetches complete texts via Sci-Hub Box mirrors and open-access repositories.
3. **Deep Reading over Abstract Skimming:** Deploys a dedicated DeepSeek reading agent to parse full papers line-by-line, extracting mathematical loss formulations, benchmark dataset splits, and explicit limitations.
4. **Adversarial Dialectics:** Hypotheses compete in blind Elo-rated tournaments judged by an AI arbiter, continuously evolving through crossover and mutation.
5. **Actionable Implementation:** Concludes with complete Specific Aims, experimental controls, power analyses, and executable Python/PyTorch validation code.

---

## 🏗 System Architecture

```mermaid
flowchart TD
    User([Human Scientist / Input Goal]) --> Supervisor[1. Supervisor: Discovery Director]
    
    subgraph Literature_And_Taxonomy [Knowledge Ingestion & Ontology]
        Supervisor --> LitAgent[2. Systematic Reviewer]
        LitAgent --> Ontologist[3. Sub-Domain Ontologist]
        LitAgent --> SciHub[4. Sci-Hub DOI Resolver]
        SciHub --> DeepSeekReader[5. DeepSeek Full-Text Analyst]
    end
    
    subgraph Hypothesis_Generation_Evolution [Dialectical Evolution Loop]
        DeepSeekReader --> GenAgent[6. Hypothesis Generator]
        GenAgent --> ReflAgent[7. Senior Peer Review Panel]
        ReflAgent --> TourneyAgent[8. Tournament Arbiter - Elo Debates]
        TourneyAgent -->|Dialectical Crossover & Mutation| GenAgent
        TourneyAgent --> ProtocolAgent[9. Protocol & Code Synthesizer]
    end
    
    subgraph Persistence_And_Output [Persistent Deliverables & Reports]
        ProtocolAgent --> DiskStorage[(reports/ Storage Engine)]
        DiskStorage --> MDProposal[Full Proposal .md]
        DiskStorage --> PyCode[PyTorch Protocol .py]
        DiskStorage --> ExecutiveBrief[Executive Brief .md]
        DiskStorage --> JSONSnapshot[Session Snapshot .json]
    end
```

---

## 👥 The 9 Autonomous Scientific Agents

The platform features an interactive **Virtual Agent Office** in the Arena displaying 9 specialized figures with live status indicators (`ACTIVE`, `SEARCHING`, `READING_FULL_TEXT`, `DEBATING`, `IDLE`):

| Agent Figure | Name & Persona | Specialization & Role | Model Assigned |
| :--- | :--- | :--- | :--- |
| 🧭 **Agent 1** | **Discovery Director** (`supervisor`) | Strategic Orchestrator; coordinates pipeline milestones, manages session states, and streams real-time SSE telemetry. | NVIDIA NIM / Nemotron |
| 📚 **Agent 2** | **Systematic Reviewer** (`literature_agent`) | Systematic Reviewer; indexes 50+ peer-reviewed papers, contrasting foundational work with 2023–2026 frontier publications. | NVIDIA NIM / Nemotron |
| 🔓 **Agent 3** | **Sci-Hub DOI Resolver** (`scihub_resolver`) | Paywall Bypass Specialist; detects blocked access and resolves complete PDF/XML streams via Sci-Hub Box and Unpaywall. | Native Tooling / Mirror API |
| 🌲 **Agent 4** | **Sub-Domain Ontologist** (`ontologist`) | Taxonomy Architect; branches complex domains into interactive hierarchical trees and isolates critical unsolved bottlenecks. | NVIDIA NIM / Nemotron |
| 🔬 **Agent 5** | **DeepSeek Full-Text Analyst** (`deepseek_reader`) | Equation & Benchmark Specialist; reads papers line-by-line to extract mathematical formulations, metric tables, and failure modes. | **DeepSeek V4 Pro / R1** |
| 💡 **Agent 6** | **Hypothesis Generator** (`generation_agent`) | Creative Formulator; generates mechanistic hypotheses with explicit inductive biases, novelty claims, and testable predictions. | NVIDIA NIM / Nemotron |
| ⚖️ **Agent 7** | **Senior Peer Reviewer** (`reflection_agent`) | Multi-Perspective Evaluation Panel (*The Skeptic*, *The Domain Specialist*, *The Feasibility Auditor*). | NVIDIA NIM / Nemotron |
| 🏆 **Agent 8** | **Tournament Arbiter** (`tournament_arbiter`) | Debate Judge; pairs hypotheses in head-to-head dialectical matches and computes dynamic Elo ratings. | NVIDIA NIM / Nemotron |
| 🛠️ **Agent 9** | **Protocol & Code Synthesizer** (`protocol_designer`) | PI & Software Architect; translates championship hypotheses into rigorous Specific Aims and executable PyTorch validation scripts. | NVIDIA NIM / Nemotron |

---

## ⚡ Core Platform Capabilities

### 1. Domain Exploration & Sub-Domain Taxonomy Trees
* **Hierarchical Ontology:** Input any broad research query (e.g. *Artificial Intelligence in Healthcare*, *State Space Models in Time Series*) to decompose the domain into sub-domains, core technical foundations, and emerging frontiers.
* **Lead Labs & Researchers:** Discovers active institutions (e.g. MIT Jameel Clinic, Stanford AIMI, Harvard DBMI) driving each sub-domain.
* **Open Problem Identification:** Isolates the exact theoretical, empirical, or algorithmic gaps that current literature has failed to resolve.

### 2. Sector & Dataset Matrix Extraction
* **Dataset & Benchmark Inventory:** Pinpoints benchmark datasets (MIMIC-IV, PhysioNet, ETT, Weather, LibriSpeech) used within each sector.
* **Methodological Patterns:** Maps baseline algorithms (PatchTST, Mamba, Graph Neural Networks, Diffusion Models) compared across publications.
* **Systematic Review Extraction:** Prioritizes scoping and systematic review papers to give researchers high-altitude clarity before drilling down.

### 3. Sci-Hub Box Paywall Resolver & Unpaywall Streaming
* **Zero Paywall Dead-Ends:** When a paper DOI is locked behind commercial paywalls (Nature, Elsevier, Springer, IEEE, Wiley), the **`SciHubResolverAgent`** automatically queries `https://sci-hub.box/` and Unpaywall.
* **Transparent Logging:** Explicitly highlights paywall encounters and successful resolution in the live event stream with gold and emerald badges.

### 4. DeepSeek Line-by-Line Full-Text Paper Reading
* **True Line-by-Line Comprehension:** Rather than skimming abstracts, the **`DeepSeekReaderAgent`** ingests full-text bodies using `deepseek-ai/deepseek-v4-pro-0813` or `deepseek-reasoner`.
* **Structured Extractions:**
  - Explicit mathematical equations and loss functions (e.g., gradient penalties, state transition matrices).
  - Quantitative benchmark score tables (AUROC, MSE, F1, latency, VRAM footprint).
  - Explicit limitations and unaddressed covariate shifts admitted by the original authors.

### 5. Dialectical Elo Tournament & Evolution
* **Pairwise Competitions:** Hypotheses enter head-to-head debates where an impartial Arbiter weighs mechanistic rigor, novelty, testability, and feasibility.
* **Elo Calibration:** Every hypothesis begins at 1200 Elo and adjusts dynamically based on match outcomes ($\Delta \text{Elo} = K \times (S - E)$).
* **Genetic Evolution:** The top-ranked survivors undergo dialectical crossover and critique-guided mutation to generate second-generation breakthrough candidates.

### 6. White-Box Telemetry & Prompt Inspector
* **Zero Black Box:** Every single LLM API call is intercepted, recorded, and accessible via the slide-out **API & Prompt Inspector**.
* **Live Inspection:** Inspect exact system instructions, full user prompt strings, temperature settings, execution latency (in milliseconds), and raw JSON outputs.
* **One-Click Trace:** Click the `🔍 Inspect Trace` button next to any log entry in the live stream to open the inspector pre-filtered to that specific action.

### 7. Persistent On-Disk Reports Archive
Never lose a research proposal or generated protocol. As the pipeline progresses, artifacts are automatically written to the local `reports/` directory:
- `executive_brief_<session_id>.md`: Publication-grade Executive Scientist Brief.
- `research_proposal_<session_id>.md`: Full proposal with Specific Aims, Background, and Protocol.
- `validation_protocol_<session_id>.py`: Standalone, executable PyTorch model script.
- `session_snapshot_<session_id>.json`: Complete session JSON state with all 50+ papers and debate histories.
- **Saved Reports UI:** Click the `📁 Saved Reports` button in the header to view, preview, or download all generated files on disk.

---

## 📂 Project Directory Structure

```text
Co-scientist/
├── agents/                     # Specialized autonomous agent implementations
│   ├── base.py                 # BaseAgent abstract class with status & event callbacks
│   ├── supervisor.py           # Discovery Director & session pipeline coordinator
│   ├── literature_agent.py     # Systematic Reviewer & Sub-Domain Ontologist
│   ├── generation.py           # Hypothesis Generator (inductive biases, novelty claims)
│   ├── reflection.py           # Senior Peer Reviewer (3-persona critique panel)
│   ├── tournament.py           # Tournament Arbiter (Elo debates & score calibration)
│   ├── evolution.py            # Genetic evolutionary operator (crossover & mutation)
│   ├── proximity.py            # Semantic clustering and deduplication agent
│   └── protocol_designer.py    # PI & Protocol Architect (PyTorch code synthesizer)
├── core/                       # Core system logic & model clients
│   ├── config.py               # Pydantic Settings (.env configuration manager)
│   ├── llm.py                  # Multi-provider client (NVIDIA NIM, DeepSeek, Gemini)
│   └── schemas.py              # Pydantic schemas (Goals, Hypotheses, Protocols, Traces)
├── tools/                      # Scientific tools and integration utilities
│   ├── literature.py           # Paper search, Sci-Hub Box resolver, ontology builders
│   ├── code_sandbox.py         # AST parser & sandboxed Python code validation engine
│   └── report_storage.py       # Persistent on-disk reports manager (reports/ directory)
├── reports/                    # Persistent on-disk storage for all generated reports
│   └── .gitkeep
├── web/                        # Web user interface & REST / SSE API
│   ├── app.py                  # FastAPI application routes & SSE endpoints
│   ├── templates/
│   │   └── index.html          # Web dashboard with 9-Agent Office & workspace tabs
│   └── static/
│       ├── css/style.css       # Custom styling and animations
│       └── js/app.js           # Interactive UI logic, D3/Canvas graph, drawer & modals
├── tests/                      # Automated test suite
│   └── test_pipeline.py        # 11 comprehensive unit & integration tests
├── .env.example                # Configuration template
├── .gitignore                  # Git ignore rules protecting API keys and cache
├── requirements.txt            # Python dependencies
├── run.py                      # Application entry point
└── README.md                   # Complete platform documentation
```

---

## 🚀 Getting Started & Installation

### Prerequisites
* **Python 3.10+** (Tested on Python 3.10, 3.11, 3.12, 3.13, and 3.14)
* **Git**
* Modern web browser (Chrome, Firefox, Safari, Edge)

### Installation Steps

1. **Clone the repository:**
   ```bash
   git clone <YOUR_REPOSITORY_URL>
   cd Co-scientist
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

### API Key Configuration

Create your `.env` file from the provided template:
```bash
cp .env.example .env
```

Open `.env` in any text editor and configure your preferred providers:

```ini
# ==========================================
# 1. Active Provider Selection
# Options: 'nvidia', 'deepseek', or 'gemini'
# ==========================================
LLM_PROVIDER='nvidia'

# ==========================================
# 2. NVIDIA NIM Configuration (Primary Model)
# Get a free key at: https://build.nvidia.com
# ==========================================
NVIDIA_API_KEY='nvapi-YOUR-NVIDIA-API-KEY'
NVIDIA_MODEL_NAME='nvidia/llama-3.1-nemotron-70b-instruct'
NVIDIA_BASE_URL='https://integrate.api.nvidia.com/v1'

# ==========================================
# 3. DeepSeek Configuration (Full-Text Reader)
# ==========================================
DEEPSEEK_API_KEY=''
DEEPSEEK_MODEL='deepseek-ai/deepseek-v4-pro-0813'
DEEPSEEK_BASE_URL='https://api.deepseek.com'

# ==========================================
# 4. Google Gemini Configuration (Fallback)
# Get a free key at: https://aistudio.google.com/
# ==========================================
GEMINI_API_KEY=''
PRO_MODEL_NAME='gemini-2.5-pro'
FLASH_MODEL_NAME='gemini-2.5-flash'

# Server Configuration
HOST='127.0.0.1'
PORT=8000
DEBUG=True
```

> [!TIP]
> **Recommended Production Setup:** Set `NVIDIA_MODEL_NAME='nvidia/llama-3.1-nemotron-70b-instruct'` for the primary coordinator, and provide `deepseek-ai/deepseek-v4-pro-0813` for the DeepSeek line-by-line reading agent. Your single NVIDIA API key covers both models seamlessly on NVIDIA NIM!

---

## 🖥 Running the Platform

1. **Start the server:**
   ```bash
   python run.py
   ```

2. **Open the web dashboard:**
   Navigate to **`http://127.0.0.1:8000`** in your browser.

3. **Explore or Launch a Discovery Run:**
   * **Domain Explorer:** Enter a domain topic to view the sub-domain taxonomy tree, research gaps, and lead institutions.
   * **Sector & Dataset Matrix:** Click to extract working methodologies, benchmark datasets, and recent frontier papers.
   * **Autonomous Pipeline:** Click **`Initiate Autonomous Discovery`** to launch all 9 agents into action.
   * **Monitor Live Progress:** Watch the Virtual Agent Office cards update in real time while logs stream in the Live Event Console.
   * **Saved Reports Archive:** Click the `📁 Saved Reports` header button at any time to download generated `.md` proposals and `.py` code.

---

## 🧪 Automated Verification & Tests

The project includes an end-to-end test suite covering schemas, literature search, tournament debater logic, code sandboxing, AST validation, report storage, and REST endpoints:

```bash
# Run all tests
pytest tests/
```

Expected output:
```text
======================== 11 passed, 2 warnings in 4.54s ========================
```

---

## 🎛 Scientist-in-the-Loop Steering

AI Co-Scientist is designed to be **steerable**, allowing human researchers to guide the discovery trajectory:
* **Human Directives:** Click the **`Steer Co-Scientist`** button in the Live Console to inject lab constraints, emphasize continuous-time mechanics, or prioritize specific baselines.
* **Hypothesis Upvoting:** Upvote promising hypotheses on the Leaderboard to grant them Elo bonuses and higher reproduction probability during genetic evolution.
* **Custom Literature Ingestion:** Add specific DOIs or papers directly to the literature pool so the agents ground their reasoning on your lab's prior findings.

---

## 📜 License & Citations

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

### Citation
If you use this platform or codebase in your academic research, please cite:
```bibtex
@software{ai_co_scientist_2026,
  title = {AI Co-Scientist: Autonomous Multi-Agent Scientific Discovery Platform},
  author = {Ingnam, Yalamber and Contributors},
  year = {2026},
  url = {https://github.com/your-username/Co-scientist}
}
```

*Inspired by: Gottweis et al., "Towards an AI co-scientist", arXiv:2401.00000 (2025).*
