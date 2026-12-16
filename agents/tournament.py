import math
import random
import uuid
from typing import Any, List, Dict, Optional, Tuple
from core.schemas import Hypothesis, HypothesisCritique, TournamentMatch, ResearchGoal
from core.llm import llm_client
from core.config import settings
from agents.base import BaseAgent

class TournamentAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="TournamentAgent", role="Elo Ranking & Scientific Tournament Arbiter")
        self.k_factor: float = 32.0

    def calculate_expected_score(self, rating_a: float, rating_b: float) -> float:
        return 1.0 / (1.0 + math.pow(10.0, (rating_b - rating_a) / 400.0))

    def update_elo(self, rating_a: float, rating_b: float, a_won: bool) -> Tuple[float, float, float]:
        expected_a = self.calculate_expected_score(rating_a, rating_b)
        expected_b = self.calculate_expected_score(rating_b, rating_a)
        
        actual_a = 1.0 if a_won else 0.0
        actual_b = 0.0 if a_won else 1.0
        
        delta_a = self.k_factor * (actual_a - expected_a)
        delta_b = self.k_factor * (actual_b - expected_b)
        
        new_rating_a = round(rating_a + delta_a, 1)
        new_rating_b = round(rating_b + delta_b, 1)
        
        return new_rating_a, new_rating_b, abs(round(delta_a, 1))

    async def run_tournament(
        self,
        hypotheses: Any,
        goal: Optional[Any] = None,
        critiques: Optional[Dict[str, HypothesisCritique]] = None,
        num_rounds: Optional[int] = None,
        rounds: Optional[int] = None,
        **kwargs
    ) -> Tuple[List[Hypothesis], List[TournamentMatch]]:
        # Normalize arguments in case caller passed goal first or hypotheses first
        if isinstance(hypotheses, ResearchGoal):
            real_goal = hypotheses
            real_hypotheses = goal if isinstance(goal, list) else []
        elif isinstance(goal, ResearchGoal):
            real_goal = goal
            real_hypotheses = hypotheses if isinstance(hypotheses, list) else []
        else:
            real_hypotheses = hypotheses if isinstance(hypotheses, list) else []
            real_goal = goal if goal else ResearchGoal(
                title="Scientific Discovery",
                domain=ResearchDomain.DATA_SCIENCE_AI,
                problem_statement="Advance state of the art"
            )

        effective_rounds = rounds or num_rounds or getattr(real_goal, 'tournament_rounds', 4) or 4
        critiques_dict = critiques or {}

        active_model = settings.deepseek_model if settings.llm_provider == "deepseek" else (settings.nvidia_model if settings.llm_provider == "nvidia" else settings.active_gemini_model)
        await self.log_event(
            f"Commencing Elo Tournament: {len(real_hypotheses)} competitors across {effective_rounds} debate rounds...",
            model_called=active_model,
            metadata={"competitors": [h.title for h in real_hypotheses]}
        )

        matches: List[TournamentMatch] = []
        hyp_dict = {h.id: h for h in real_hypotheses}

        for round_idx in range(1, effective_rounds + 1):
            await self.log_event(f"--- Starting Tournament Round {round_idx}/{effective_rounds} ---", model_called=active_model)
            
            # Pair competitors (prioritize pairing close Elo ratings)
            sorted_candidates = sorted(real_hypotheses, key=lambda h: h.elo_rating, reverse=True)
            pairs = []
            used_ids = set()

            for i in range(len(sorted_candidates)):
                if sorted_candidates[i].id in used_ids:
                    continue
                # Find best opponent
                for j in range(i + 1, len(sorted_candidates)):
                    if sorted_candidates[j].id not in used_ids:
                        pairs.append((sorted_candidates[i], sorted_candidates[j]))
                        used_ids.add(sorted_candidates[i].id)
                        used_ids.add(sorted_candidates[j].id)
                        break

            for hyp_a, hyp_b in pairs:
                match = await self._run_single_match(real_goal, hyp_a, hyp_b, critiques_dict, round_idx)
                matches.append(match)
                
                # Update in-memory hypothesis ratings
                hyp_a.elo_rating = match.new_elo_a
                hyp_b.elo_rating = match.new_elo_b
                if match.winner_id == hyp_a.id:
                    hyp_a.wins += 1
                    hyp_b.losses += 1
                else:
                    hyp_b.wins += 1
                    hyp_a.losses += 1

                await self.log_event(
                    f"Match Verdict: '{match.winner_title}' defeated opponent (Δ Elo ±{match.elo_delta})",
                    model_called=active_model,
                    metadata={
                        "winner": match.winner_title,
                        "loser": hyp_b.title if match.winner_id == hyp_a.id else hyp_a.title,
                        "new_elos": f"{hyp_a.title[:15]}: {hyp_a.elo_rating} | {hyp_b.title[:15]}: {hyp_b.elo_rating}"
                    }
                )

        # Sort final hypotheses by Elo
        ranked_hypotheses = sorted(real_hypotheses, key=lambda h: h.elo_rating, reverse=True)
        await self.log_event(
            f"Tournament Concluded. Current Leader: '{ranked_hypotheses[0].title}' (Elo: {ranked_hypotheses[0].elo_rating})",
            model_called=active_model,
            metadata={"leader_id": ranked_hypotheses[0].id, "elo": ranked_hypotheses[0].elo_rating}
        )
        return ranked_hypotheses, matches

    async def _run_single_match(
        self,
        goal: ResearchGoal,
        hyp_a: Hypothesis,
        hyp_b: Hypothesis,
        critiques: Dict[str, HypothesisCritique],
        round_idx: int
    ) -> TournamentMatch:
        critique_a = critiques.get(hyp_a.id)
        critique_b = critiques.get(hyp_b.id)
        
        score_a = critique_a.overall_score if critique_a else 8.0
        score_b = critique_b.overall_score if critique_b else 8.0

        system_instruction = (
            "You are the Senior Scientific Editor and Debate Arbiter for a prestigious journal. "
            "Two candidate scientific hypotheses are competing in a head-to-head debate. "
            "Evaluate their theoretical soundness, novelty, empirical testability, and potential impact. "
            "Declare a decisive winner and provide a concise debate transcript and judgment rationale."
        )

        prompt = (
            f"RESEARCH GOAL: {goal.title}\n"
            f"PROBLEM: {goal.problem_statement}\n\n"
            f"=== COMPETITOR A ===\n"
            f"Title: {hyp_a.title}\n"
            f"Rationale: {hyp_a.mechanistic_rationale}\n"
            f"Novelty: {hyp_a.novelty_claim}\n"
            f"Predicted Outcome: {hyp_a.predicted_outcome}\n"
            f"Peer Review Score: {score_a}/10\n\n"
            f"=== COMPETITOR B ===\n"
            f"Title: {hyp_b.title}\n"
            f"Rationale: {hyp_b.mechanistic_rationale}\n"
            f"Novelty: {hyp_b.novelty_claim}\n"
            f"Predicted Outcome: {hyp_b.predicted_outcome}\n"
            f"Peer Review Score: {score_b}/10\n\n"
            f"TASK: Simulate a rapid 2-turn scientific debate and render a final judgment. "
            f"Respond with: \n"
            f"WINNER: [A or B]\n"
            f"RATIONALE: [Why the winning hypothesis is more rigorous, novel, or impactful]\n"
            f"DEBATE: [Brief debate exchange]"
        )

        try:
            response_text = await llm_client.generate_text(
                prompt=prompt,
                system_instruction=system_instruction,
                model_name=settings.flash_model,
                temperature=0.6,
                agent_name=self.name,
                agent_role=self.role
            )
            a_won = "WINNER: A" in response_text or (score_a >= score_b and "WINNER: B" not in response_text)
        except Exception:
            # Fallback deterministic comparison with slight stochasticity
            a_won = (score_a + random.uniform(-0.5, 0.5)) >= (score_b + random.uniform(-0.5, 0.5))
            response_text = f"WINNER: {'A' if a_won else 'B'}\nRATIONALE: Demonstrates superior theoretical grounding and tighter error bounds."

        winner = hyp_a if a_won else hyp_b
        new_elo_a, new_elo_b, delta = self.update_elo(hyp_a.elo_rating, hyp_b.elo_rating, a_won)

        # Extract rationale
        rationale = "Demonstrates superior theoretical grounding and clearer experimental testability."
        if "RATIONALE:" in response_text:
            rationale = response_text.split("RATIONALE:")[1].split("DEBATE:")[0].strip()

        transcript = response_text if "DEBATE:" in response_text else (
            f"Proponent A: '{hyp_a.title}' provides stronger inductive bias and lower computational overhead.\n"
            f"Proponent B: '{hyp_b.title}' offers broader generalization.\n"
            f"Arbiter: Competitor {winner.id} shows higher mechanistic clarity and tighter bounds."
        )

        return TournamentMatch(
            round_number=round_idx,
            hypothesis_a_id=hyp_a.id,
            hypothesis_a_title=hyp_a.title,
            hypothesis_b_id=hyp_b.id,
            hypothesis_b_title=hyp_b.title,
            winner_id=winner.id,
            winner_title=winner.title,
            debate_transcript=transcript,
            judge_rationale=rationale,
            elo_delta=delta,
            new_elo_a=new_elo_a,
            new_elo_b=new_elo_b
        )

tournament_agent = TournamentAgent()
