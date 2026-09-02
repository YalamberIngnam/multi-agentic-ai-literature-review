import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from core.schemas import ResearchSessionState

logger = logging.getLogger("co_scientist.report_storage")

REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")

def ensure_reports_dir():
    os.makedirs(REPORTS_DIR, exist_ok=True)

class ReportStorageManager:
    def __init__(self, base_dir: str = REPORTS_DIR):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)

    def save_session_reports(self, session: ResearchSessionState) -> Dict[str, str]:
        """
        Saves all generated artifacts for a session to disk:
        1. Executive Brief (.md)
        2. Full Research Proposal (.md)
        3. Executable Validation Protocol (.py)
        4. Complete Session Snapshot (.json)
        """
        self.ensure_dir()
        sid = session.session_id
        saved_files = {}

        # 1. Executive Summary Markdown
        if session.summary:
            s = session.summary
            top_hyps_md = "\n".join([
                f"- **{h.get('title', '')}** (Elo {h.get('elo_rating', 1200)} | {h.get('wins', 0)}W-{h.get('losses', 0)}L)\n  - *Novelty:* {h.get('novelty', '')}"
                for h in s.top_hypotheses
            ]) or "None yet"

            actions_md = "\n".join([f"- {a}" for a in s.human_interventions]) or "None recorded"
            gaps_md = "\n".join([f"- {g}" for g in s.literature_insights]) or "None identified"

            summary_md = f"""# 📋 Executive Research Summary & Scientist Brief

**Research Project:** {s.title}  
**Domain:** {s.domain.value.replace('_', ' ').title() if hasattr(s.domain, 'value') else str(s.domain)}  
**Generated On:** {s.created_at}  
**Session ID:** `{s.session_id}`

---

## 1. Problem Definition & Scope
- **Problem Statement:** {s.problem_statement}
- **Constraints & Available Resources:** {s.key_constraints}
- **Keywords Targeted:** {', '.join(s.keywords_used) if s.keywords_used else 'General domain exploration'}

---

## 2. Systematic Literature Review & Evidence Base
- **Total Publications Evaluated:** {s.papers_reviewed_count} ({s.recent_papers_reviewed_count} recent 2023-2026)
- **Key Journals / Venues Consulted:** {', '.join(s.top_journals_consulted) if s.top_journals_consulted else 'Peer-reviewed conference/journal indexes'}
- **Critical Knowledge Gaps Identified:**
{gaps_md}

---

## 3. Explored Candidate Hypotheses & Mechanics
- **Total Hypotheses Formulated & Refined:** {s.hypotheses_explored_count}
- **Top Performing Candidates:**
{top_hyps_md}

---

## 4. Peer Review & Tournament Debates
- **Review Panel Consensus:** {s.peer_review_consensus or 'Peer review completed.'}
- **Tournament Calibration:** {s.tournament_summary or 'Tournament debates completed.'}

---

## 5. Human Scientist Steering Directives
{actions_md}

---

## 6. Breakthrough Discovery & Actionable Protocol
- **Winning Mechanism:** {s.champion_breakthrough or 'Completed.'}
- **Experimental Protocol:** {s.actionable_protocol_summary or 'Completed.'}
"""
            sum_path = os.path.join(self.base_dir, f"executive_brief_{sid}.md")
            with open(sum_path, "w", encoding="utf-8") as f:
                f.write(summary_md)
            saved_files["executive_brief"] = sum_path

        # 2. Full Research Proposal Markdown
        if session.proposal:
            p = session.proposal
            lit = session.literature_review
            papers_md = ""
            if lit and lit.reviewed_papers:
                papers_md = "\n### Supporting Literature & Journal Review\n" + "\n".join([
                    f"- **{paper.title}** ({paper.year}) — *{paper.journal_or_venue}*\n"
                    f"  - **Authors:** {paper.authors}\n"
                    f"  - **Key Findings:** {paper.key_findings}\n"
                    f"  - **Relevance:** {paper.relevance_to_hypothesis}\n"
                    f"  - **DOI/URL:** {paper.doi or paper.url}\n"
                    for paper in lit.reviewed_papers
                ])

            proto = p.protocol
            p_title = getattr(proto, "protocol_title", None) or getattr(proto, "overview", "Computational Protocol")
            p_obj = getattr(proto, "objective", None) or getattr(proto, "overview", "Empirical validation")
            p_prereq = getattr(proto, "prerequisites_or_datasets", None) or getattr(proto, "benchmark_datasets", None) or [getattr(proto, "prerequisites_and_hardware", "GPU Acceleration")]
            p_steps = getattr(proto, "step_by_step_procedure", None) or getattr(proto, "detailed_step_by_step", [])
            p_baselines = getattr(proto, "baselines_and_controls", None) or getattr(proto, "baseline_methods_to_compare", [])
            p_metrics = getattr(proto, "evaluation_metrics_and_statistical_tests", [])
            p_pitfalls = getattr(proto, "potential_pitfalls_and_mitigations", None) or getattr(proto, "expected_failure_modes_and_mitigations", [])
            p_code = getattr(proto, "executable_python_code", None) or getattr(proto, "code_snippet", None) or ""

            prop_md = f"""# {p.title}

**Domain:** {p.domain.value.replace('_', ' ').title() if hasattr(p.domain, 'value') else str(p.domain)}  
**Generated:** {p.created_at}  
**Winning Hypothesis:** {p.winning_hypothesis_title} (`{p.winning_hypothesis_id}`)
**Session ID:** `{sid}`

---

## 1. Abstract
{p.abstract}

---

## 2. Specific Aims
""" + "\n".join([f"- **{aim}**" for aim in p.specific_aims]) + f"""

---

## 3. Systematic Literature Review & Theoretical Foundation
{p.background_and_significance}

{papers_md}

---

## 4. Experimental & Computational Protocol: {p_title}

### Objective
{p_obj}

### Prerequisites & Datasets
""" + "\n".join([f"- {item}" for item in p_prereq]) + f"""

### Step-by-Step Procedure
""" + "\n".join([f"{i+1}. {step}" for i, step in enumerate(p_steps)]) + f"""

### Baselines & Controls
""" + "\n".join([f"- {b}" for b in p_baselines]) + f"""

### Evaluation Metrics & Statistical Verification
""" + "\n".join([f"- {m}" for m in p_metrics]) + f"""

### Potential Pitfalls & Mitigation Strategies
""" + "\n".join([f"- {pitfall}" for pitfall in p_pitfalls]) + f"""

---

## 5. Expected Scientific Impact & Budget
- **Expected Impact:** {p.expected_impact}
- **Resource Allocation / Compute Budget:** {p.estimated_resource_budget}

---

## 6. Executable Python Implementation Blueprint
```python
{p_code or "# No executable code generated"}
```
"""
            prop_path = os.path.join(self.base_dir, f"research_proposal_{sid}.md")
            with open(prop_path, "w", encoding="utf-8") as f:
                f.write(prop_md)
            saved_files["research_proposal"] = prop_path

            # 3. Executable Python Code File
            if p_code:
                py_path = os.path.join(self.base_dir, f"validation_protocol_{sid}.py")
                with open(py_path, "w", encoding="utf-8") as f:
                    f.write(p_code)
                saved_files["validation_code"] = py_path

        # 4. Full Session JSON Snapshot
        try:
            snap_path = os.path.join(self.base_dir, f"session_snapshot_{sid}.json")
            with open(snap_path, "w", encoding="utf-8") as f:
                json.dump(session.model_dump(), f, indent=2, default=str)
            saved_files["session_snapshot"] = snap_path
        except Exception as e:
            logger.error(f"Error serializing session snapshot to JSON: {e}")

        logger.info(f"Successfully saved {len(saved_files)} report artifacts to {self.base_dir} for session {sid}")
        return saved_files

    def list_saved_reports(self) -> List[Dict[str, Any]]:
        """Returns a list of all saved report files on disk."""
        self.ensure_dir()
        files = []
        for fname in os.listdir(self.base_dir):
            fpath = os.path.join(self.base_dir, fname)
            if os.path.isfile(fpath) and not fname.startswith("."):
                stat = os.stat(fpath)
                ftype = "markdown" if fname.endswith(".md") else ("python" if fname.endswith(".py") else "json")
                category = "Executive Brief" if "executive_brief" in fname else (
                    "Research Proposal" if "research_proposal" in fname else (
                        "PyTorch Protocol Code" if "validation_protocol" in fname else "Session Snapshot"
                    )
                )
                files.append({
                    "filename": fname,
                    "category": category,
                    "file_type": ftype,
                    "size_bytes": stat.st_size,
                    "size_formatted": f"{round(stat.st_size / 1024, 1)} KB" if stat.st_size > 1024 else f"{stat.st_size} B",
                    "modified_at": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                    "download_url": f"/api/reports/download/{fname}"
                })
        files.sort(key=lambda x: x["modified_at"], reverse=True)
        return files

    def get_report_path(self, filename: str) -> Optional[str]:
        """Safely resolves filename to prevent path traversal."""
        safe_name = os.path.basename(filename)
        path = os.path.join(self.base_dir, safe_name)
        if os.path.exists(path) and os.path.isfile(path):
            return path
        return None

    def ensure_dir(self):
        os.makedirs(self.base_dir, exist_ok=True)

report_storage = ReportStorageManager()
