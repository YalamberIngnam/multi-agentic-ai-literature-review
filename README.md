# 🧬 AI Co-Scientist Multi-Domain Discovery Platform

An autonomous, steerable multi-agent scientific discovery platform inspired by Google's paper *"Towards an AI co-scientist"* (Gottweis et al., 2025), powered by **NVIDIA NIM (Nemotron 3 Ultra / Llama 3.1)**, **DeepSeek (V4 Pro / R1)**, and **Google Gemini 2.5 Pro**.

---

## 🌟 Key Platform Features

### 1. 👥 Autonomous 9-Agent Research Arena
* **Discovery Director (`Supervisor`):** Strategic pipeline orchestrator & real-time SSE stream coordinator.
* **Systematic Reviewer (`LiteratureReviewAgent`):** Evaluates 50+ publications, scoping reviews, and recent (2023–2026) vs foundational papers.
* **Sci-Hub DOI Resolver (`SciHubResolverAgent`):** Automatically detects commercial publisher paywalls and resolves full-text PDF streams via Sci-Hub Box & Unpaywall.
* **Sub-Domain Ontologist (`SubDomainOntologist`):** Deconstructs complex research domains into hierarchical taxonomy trees and identifies critical bottlenecks.
* **DeepSeek Full-Text Analyst (`DeepSeekReaderAgent`):** Performs exhaustive line-by-line reading to extract mathematical loss functions, baseline datasets, and author-stated limitations.
* **Hypothesis Generator (`GenerationAgent`):** Formulates mechanistic hypotheses with explicit novelty claims, inductive biases, and predicted outcomes.
* **Senior Peer Reviewer (`ReflectionAgent`):** Evaluates hypotheses across 3 distinct reviewer personas (*The Skeptic*, *The Domain Specialist*, *The Feasibility Auditor*).
* **Tournament Arbiter (`TournamentAgent`):** Runs pairwise dialectical debate tournaments with dynamic Elo rating calibration.
* **Protocol & Code Synthesizer (`ProtocolDesignerAgent`):** Synthesizes the championship hypothesis into publication-grade proposals and runnable PyTorch/Scikit-Learn code.

---

### 2. 🔬 Domain Explorer & Sector Matrix
* **Sub-Domain Taxonomy Trees:** Automatically branches broad domains into structured research clusters, active research frontiers, lead labs, and open gaps.
* **Sector & Dataset Matrix:** Extracts working sectors, exact benchmark datasets used, methodology patterns, and recent frontier papers.

---

### 3. ⚡ Multi-Model Architecture & Auto-Failover
* **Primary Discovery Engine:** NVIDIA NIM (`nvidia/llama-3.1-nemotron-70b-instruct` / `nvidia/nemotron-3-ultra-550b-a55b`).
* **Deep Line-by-Line Reading Engine:** DeepSeek (`deepseek-ai/deepseek-v4-pro-0813` / `deepseek-reasoner`).
* **Secondary Provider & Fallback:** Google Gemini (`gemini-2.5-pro` / `gemini-2.5-flash`).
* **Automatic Resilience:** Catches HTTP 503 / 429 errors and automatically retries with alternative model checkpoints and offline domain heuristic generators.

---

### 4. 🔍 Complete White-Box Transparency & Prompt Telemetry
* **Live Event Stream:** Color-coded agent badges, exact model tags (`[⚡ Model: ...]`), and 1-click **Inspect Trace** links.
* **Telemetry Drawer:** Inspect full system instructions, prompt payloads, model execution latency, and raw JSON outputs in real time.

---

### 5. 💾 Persistent On-Disk Storage & Saved Reports Archive
* Automatically saves all session deliverables to the local `reports/` folder:
  - `executive_brief_<session_id>.md`: Publication-grade Executive Scientist Brief.
  - `research_proposal_<session_id>.md`: Full proposal with Specific Aims, Background, and Protocol.
  - `validation_protocol_<session_id>.py`: Standalone executable Python validation blueprint.
  - `session_snapshot_<session_id>.json`: Complete raw JSON session state with all 50+ papers and Elo match histories.
* **Saved Reports Modal:** 1-click archive preview and download directly from the web interface.

---

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Keys
Copy `.env.example` to `.env` and add your API keys:
```bash
cp .env.example .env
```
*(You can also configure API keys directly inside the Web Dashboard settings modal).*

### 3. Launch Web Dashboard
```bash
python run.py
```
Open your browser at **`http://127.0.0.1:8000`**.

---

## 🧪 Running Automated Tests
```bash
pytest tests/
```
