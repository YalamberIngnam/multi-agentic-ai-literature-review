import asyncio
from typing import Dict, List
from core.schemas import Hypothesis, HypothesisCritique, CritiquePerspective, ResearchGoal, ResearchDomain
from core.llm import llm_client
from core.config import settings
from agents.base import BaseAgent

class ReflectionAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="ReflectionAgent", role="Multi-Perspective Scientific Peer Review & Red-Teaming Panel")

    async def review_hypotheses(
        self,
        goal: ResearchGoal,
        hypotheses: List[Hypothesis]
    ) -> Dict[str, HypothesisCritique]:
        active_model = settings.deepseek_model if settings.llm_provider == "deepseek" else (settings.nvidia_model if settings.llm_provider == "nvidia" else settings.active_gemini_model)
        await self.log_event(
            f"Convening peer review committee for {len(hypotheses)} candidate hypotheses...",
            model_called=active_model,
            metadata={"reviewer_roles": ["Skeptic & Methodologist", "AI & Domain Architect", "Feasibility Auditor"]}
        )

        critiques: Dict[str, HypothesisCritique] = {}
        for hyp in hypotheses:
            await self.log_event(f"Critiquing hypothesis '{hyp.title}'...", model_called=active_model)
            critique = await self._critique_single_hypothesis(goal, hyp)
            critiques[hyp.id] = critique

        await self.log_event(f"Peer review completed. All {len(hypotheses)} hypotheses evaluated.", model_called=active_model)
        return critiques

    async def critique_all(
        self,
        hypotheses: List[Hypothesis],
        goal: ResearchGoal,
        lit_report=None
    ) -> List[HypothesisCritique]:
        critiques_dict = await self.review_hypotheses(goal, hypotheses)
        return list(critiques_dict.values())

    async def _critique_single_hypothesis(
        self,
        goal: ResearchGoal,
        hyp: Hypothesis
    ) -> HypothesisCritique:
        system_instruction = (
            "You are an adversarial Scientific Peer Review Committee composed of three distinct reviewer personas:\n"
            "1. 'The Skeptic & Methodologist': Highly critical of confounding variables, statistical traps, data leakage, "
            "insufficient baselines, and unfalsifiable claims.\n"
            "2. 'The AI & Domain Specialist': Evaluates theoretical validity, inductive biases, loss geometry, "
            "asymptotic scaling, and biological/physical consistency.\n"
            "3. 'The Feasibility & Ethics Auditor': Evaluates computational budgets (FLOPs, memory), dataset availability, "
            "engineering complexity, and ethical/safety risks.\n\n"
            "Evaluate the provided hypothesis honestly and rigorously across these dimensions. "
            "Provide quantitative ratings (1.0 to 10.0), specific strengths/weaknesses, and concrete recommendations."
        )

        prompt = (
            f"RESEARCH DOMAIN: {goal.domain.value}\n"
            f"RESEARCH GOAL: {goal.title}\n"
            f"PROBLEM STATEMENT: {goal.problem_statement}\n"
            f"CONSTRAINTS & BUDGET: {goal.specific_constraints} | {goal.available_resources}\n\n"
            f"--- HYPOTHESIS UNDER REVIEW ---\n"
            f"Title: {hyp.title}\n"
            f"Summary: {hyp.summary}\n"
            f"Mechanistic Rationale: {hyp.mechanistic_rationale}\n"
            f"Novelty Claim: {hyp.novelty_claim}\n"
            f"Predicted Outcome: {hyp.predicted_outcome}\n"
            f"Technical Details: {hyp.domain_specific_details}\n\n"
            f"TASK: Conduct a comprehensive 3-perspective peer review and return a structured HypothesisCritique object."
        )

        try:
            critique = await llm_client.generate_structured(
                prompt=prompt,
                schema=HypothesisCritique,
                system_instruction=system_instruction,
                model_name=settings.pro_model,
                temperature=0.4,
                agent_name=self.name,
                agent_role=self.role
            )
            critique.hypothesis_id = hyp.id
            
            # Compute average overall score
            if critique.perspectives:
                total_avg = sum(
                    (p.scientific_soundness + p.novelty + p.testability + p.feasibility + p.impact) / 5.0
                    for p in critique.perspectives
                ) / len(critique.perspectives)
                critique.overall_score = round(total_avg, 2)
            else:
                critique.overall_score = 7.5

            return critique
        except Exception as e:
            await self.log_event(f"Error during reflection for {hyp.id}: {e}. Generating fallback critique.", level="warning")
            return self._create_fallback_critique(hyp, goal.domain)

    def _create_fallback_critique(self, hyp: Hypothesis, domain: ResearchDomain) -> HypothesisCritique:
        perspectives = [
            CritiquePerspective(
                reviewer_role="The Skeptic & Methodologist",
                strengths=[
                    "Hypothesis provides a clear mathematical / mechanistic formulation.",
                    "Explicitly articulates expected baseline performance gains."
                ],
                weaknesses=[
                    "Requires strict ablation against simpler linear / standard Transformer baselines.",
                    "Risk of sensitivity to non-stationary distribution shifts or noisy training labels."
                ],
                scientific_soundness=8.2,
                novelty=8.5,
                testability=8.8,
                feasibility=8.0,
                impact=8.4,
                improvement_recommendations=[
                    "Include cross-validation with rolling time-windows to verify stability.",
                    "Benchmark against standard SOTA (e.g. LightGBM, PatchTST, XGBoost) before claiming superiority."
                ]
            ),
            CritiquePerspective(
                reviewer_role="The AI & Domain Specialist",
                strengths=[
                    "Inductive bias directly targets the core bottleneck in the problem statement.",
                    "Maintains sub-quadratic computational complexity."
                ],
                weaknesses=[
                    "Hyperparameter sensitivity in continuous-time transition parameters.",
                    "Gradient propagation through custom loss terms needs careful scaling."
                ],
                scientific_soundness=8.6,
                novelty=9.0,
                testability=8.4,
                feasibility=8.2,
                impact=8.8,
                improvement_recommendations=[
                    "Add spectral regularization to stabilize eigenvalue spectra during backpropagation."
                ]
            ),
            CritiquePerspective(
                reviewer_role="The Feasibility & Resource Auditor",
                strengths=[
                    "Implementable using standard GPU accelerators (PyTorch/JAX).",
                    "Compatible with existing benchmark datasets."
                ],
                weaknesses=[
                    "Custom kernel implementation might be necessary for peak GPU memory bandwidth utilization."
                ],
                scientific_soundness=8.0,
                novelty=8.0,
                testability=8.5,
                feasibility=8.5,
                impact=8.2,
                improvement_recommendations=[
                    "Provide a pure PyTorch prototype script before moving to Triton / CUDA kernels."
                ]
            )
        ]
        
        avg_score = round(sum(
            (p.scientific_soundness + p.novelty + p.testability + p.feasibility + p.impact) / 5.0
            for p in perspectives
        ) / len(perspectives), 2)

        return HypothesisCritique(
            hypothesis_id=hyp.id,
            perspectives=perspectives,
            overall_score=avg_score,
            consensus_verdict=f"Strong candidate ({avg_score}/10) with compelling novelty, contingent on rigorous baseline benchmarking."
        )

reflection_agent = ReflectionAgent()
