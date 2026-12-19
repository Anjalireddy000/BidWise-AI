
import json
import re

from .groq_client import get_groq_client
from .prompts import (
    SYSTEM_PROMPT,
    RFP_ANALYSIS_PROMPT,
    PROPOSAL_GENERATION_PROMPT,
    COVERAGE_ANALYSIS_PROMPT,
)


class ProposalService:
    def __init__(self, ai_client=None):
        self.ai_client = ai_client

    def _client(self):
        return self.ai_client or get_groq_client()

    @staticmethod
    def _parse_json(response):
        """Parse JSON, including responses wrapped in Markdown fences."""
        cleaned = response.strip()
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "AI returned invalid JSON. Please retry the operation."
            ) from exc

    @staticmethod
    def _insert(prompt, placeholder, value):
        """Replace a prompt placeholder without formatting JSON braces."""
        return prompt.replace(placeholder, str(value))

    def analyze_rfp(self, rfp_text):
        if not rfp_text or not rfp_text.strip():
            raise ValueError("RFP text cannot be empty.")

        prompt = self._insert(
            RFP_ANALYSIS_PROMPT, "{rfp_text}", rfp_text
        )

        response = self._client().generate(
            SYSTEM_PROMPT,
            prompt,
            temperature=0.1,
            max_tokens=5000,
        )

        return self._parse_json(response)

    def generate_proposal(
        self,
        rfp_analysis,
        company_profile,
        memory_context="No previous lessons supplied.",
    ):
        if not rfp_analysis:
            raise ValueError("RFP analysis is required.")

        if not company_profile:
            raise ValueError(
                "Company profile is required. Provide verified company information."
            )

        prompt = PROPOSAL_GENERATION_PROMPT
        prompt = self._insert(
            prompt, "{rfp_analysis}",
            json.dumps(rfp_analysis, ensure_ascii=False)
        )
        prompt = self._insert(
            prompt, "{company_profile}",
            json.dumps(company_profile, ensure_ascii=False)
        )
        prompt = self._insert(
            prompt, "{memory_context}", memory_context
        )

        response = self._client().generate(
            SYSTEM_PROMPT,
            prompt,
            temperature=0.3,
            max_tokens=6000,
        )

        proposal = self._parse_json(response)
        proposal["human_review_required"] = True
        return proposal

    def analyze_coverage(self, requirements, proposal):
        if not requirements:
            raise ValueError("RFP requirements cannot be empty.")

        if not proposal:
            raise ValueError("Proposal cannot be empty.")

        prompt = COVERAGE_ANALYSIS_PROMPT
        prompt = self._insert(
            prompt, "{requirements}",
            json.dumps(requirements, ensure_ascii=False)
        )
        prompt = self._insert(
            prompt, "{proposal}",
            json.dumps(proposal, ensure_ascii=False)
        )

        response = self._client().generate(
            SYSTEM_PROMPT,
            prompt,
            temperature=0.1,
            max_tokens=4000,
        )

        result = self._parse_json(response)

        # Validate the coverage score.
        score = result.get("overall_coverage_percentage", 0)

        if not isinstance(score, (int, float)) or not 0 <= score <= 100:
            raise ValueError("AI returned an invalid coverage percentage.")

        return result


proposal_service = ProposalService()
