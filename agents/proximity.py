from typing import List, Set
from core.schemas import Hypothesis
from agents.base import BaseAgent

class ProximityAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="ProximityAgent", role="Diversity & Conceptual Clustering Specialist")

    def _tokenize(self, text: str) -> Set[str]:
        words = text.lower().replace("-", " ").replace("_", " ").split()
        stopwords = {"the", "a", "an", "and", "or", "in", "on", "for", "with", "by", "of", "to", "is", "as", "at"}
        return {w.strip(".,;:()[]{}'\"") for w in words if len(w) > 3 and w not in stopwords}

    def compute_similarity(self, hyp_a: Hypothesis, hyp_b: Hypothesis) -> float:
        """Computes semantic/token Jaccard similarity between two hypotheses."""
        text_a = f"{hyp_a.title} {hyp_a.summary} {hyp_a.mechanistic_rationale}"
        text_b = f"{hyp_b.title} {hyp_b.summary} {hyp_b.mechanistic_rationale}"
        
        set_a = self._tokenize(text_a)
        set_b = self._tokenize(text_b)
        
        if not set_a or not set_b:
            return 0.0
            
        intersection = len(set_a.intersection(set_b))
        union = len(set_a.union(set_b))
        return intersection / union if union > 0 else 0.0

    async def filter_and_cluster(self, hypotheses: List[Hypothesis], max_similarity: float = 0.70) -> List[Hypothesis]:
        """Filters out redundant hypotheses to preserve population diversity."""
        unique_hypotheses: List[Hypothesis] = []
        
        for hyp in hypotheses:
            is_redundant = False
            for existing in unique_hypotheses:
                sim = self.compute_similarity(hyp, existing)
                if sim > max_similarity:
                    await self.log_event(
                        f"Detected conceptual overlap ({sim*100:.1f}%) between '{hyp.title}' and '{existing.title}'. Deduplicating...",
                        metadata={"similarity": sim, "dropped": hyp.title, "kept": existing.title}
                    )
                    is_redundant = True
                    break
            if not is_redundant:
                unique_hypotheses.append(hyp)
                
        return unique_hypotheses

proximity_agent = ProximityAgent()
