
"""
BidWise AI - AI Engine Unit Tests

Tests:
1. RFP analysis
2. Empty RFP validation
3. Proposal generation
4. Empty company profile validation
5. Requirement coverage analysis
6. Invalid coverage percentage
7. Invalid JSON response handling

These tests use a fake AI client.
No Groq API key or internet connection is required.
"""

import json
import unittest

from app.ai_engine.proposal_service import ProposalService


# =====================================================
# MOCK AI CLIENT
# =====================================================

class FakeAIClient:
    """
    Simulates Groq AI responses without making API calls.
    """

    def __init__(self, responses=None):
        self.responses = list(responses or [])
        self.calls = []

    def generate(
        self,
        system_prompt,
        user_prompt,
        temperature=0.2,
        max_tokens=4000
    ):
        self.calls.append({
            "system_prompt": system_prompt,
            "user_prompt": user_prompt,
            "temperature": temperature,
            "max_tokens": max_tokens
        })

        if not self.responses:
            raise RuntimeError("No mock AI response available.")

        return self.responses.pop(0)


# =====================================================
# TEST CASES
# =====================================================

class TestProposalService(unittest.TestCase):

    # -------------------------------------------------
    # TEST 1: RFP ANALYSIS
    # -------------------------------------------------

    def test_analyze_rfp(self):

        fake_client = FakeAIClient([
            json.dumps({
                "rfp_title": "Website Development",
                "client_name": "Example Client",
                "project_overview": "Develop a responsive website.",
                "objectives": [
                    "Build a responsive website"
                ],
                "mandatory_requirements": [
                    "Responsive design"
                ],
                "technical_requirements": [
                    "HTML",
                    "CSS",
                    "JavaScript"
                ],
                "deliverables": [
                    "Completed website"
                ],
                "deadlines": [],
                "budget": "Not specified"
            })
        ])

        service = ProposalService(ai_client=fake_client)

        result = service.analyze_rfp(
            "The client requires a responsive website."
        )

        self.assertEqual(
            result["rfp_title"],
            "Website Development"
        )

        self.assertIn(
            "mandatory_requirements",
            result
        )

        self.assertEqual(len(fake_client.calls), 1)

    # -------------------------------------------------
    # TEST 2: EMPTY RFP VALIDATION
    # -------------------------------------------------

    def test_empty_rfp(self):

        fake_client = FakeAIClient([])
        service = ProposalService(ai_client=fake_client)

        with self.assertRaises(ValueError):
            service.analyze_rfp("")

        self.assertEqual(len(fake_client.calls), 0)

    # -------------------------------------------------
    # TEST 3: PROPOSAL GENERATION
    # -------------------------------------------------

    def test_generate_proposal(self):

        fake_client = FakeAIClient([
            json.dumps({
                "proposal_title": "Website Proposal",
                "executive_summary": (
                    "A professional responsive website solution."
                ),
                "understanding_of_requirements": (
                    "The client requires a responsive website."
                ),
                "proposed_solution": (
                    "Develop a responsive website."
                ),
                "technical_approach": "Modern web technologies",
                "implementation_plan": [
                    "Requirement analysis",
                    "Development",
                    "Testing"
                ],
                "deliverables": [
                    "Responsive website"
                ],
                "team_structure": [],
                "quality_assurance": "Testing and validation",
                "risk_management": [],
                "compliance_statement": "Subject to verification",
                "assumptions": [],
                "information_required_from_client": [],
                "conclusion": "Ready for review"
            })
        ])

        service = ProposalService(ai_client=fake_client)

        result = service.generate_proposal(
            rfp_analysis={
                "mandatory_requirements": [
                    "Responsive website"
                ]
            },
            company_profile={
                "company_name": "Demo Company"
            }
        )

        self.assertEqual(
            result["proposal_title"],
            "Website Proposal"
        )

        self.assertTrue(
            result["human_review_required"]
        )

        self.assertEqual(len(fake_client.calls), 1)

    # -------------------------------------------------
    # TEST 4: EMPTY COMPANY PROFILE VALIDATION
    # -------------------------------------------------

    def test_empty_company_profile(self):

        fake_client = FakeAIClient([])
        service = ProposalService(ai_client=fake_client)

        with self.assertRaises(ValueError):
            service.generate_proposal(
                rfp_analysis={
                    "mandatory_requirements": [
                        "Responsive website"
                    ]
                },
                company_profile={}
            )

        self.assertEqual(len(fake_client.calls), 0)

    # -------------------------------------------------
    # TEST 5: COVERAGE ANALYSIS
    # -------------------------------------------------

    def test_coverage_analysis(self):

        fake_client = FakeAIClient([
            json.dumps({
                "overall_coverage_percentage": 100,
                "covered_requirements": [
                    "Responsive website"
                ],
                "partially_covered_requirements": [],
                "missing_requirements": [],
                "unsupported_claims": [],
                "recommendations": []
            })
        ])

        service = ProposalService(ai_client=fake_client)

        result = service.analyze_coverage(
            requirements=[
                "Responsive website"
            ],
            proposal={
                "proposed_solution": (
                    "Responsive website development"
                )
            }
        )

        self.assertEqual(
            result["overall_coverage_percentage"],
            100
        )

        self.assertEqual(
            len(result["covered_requirements"]),
            1
        )

    # -------------------------------------------------
    # TEST 6: INVALID COVERAGE PERCENTAGE
    # -------------------------------------------------

    def test_invalid_coverage_score(self):

        fake_client = FakeAIClient([
            json.dumps({
                "overall_coverage_percentage": 150,
                "covered_requirements": [],
                "missing_requirements": []
            })
        ])

        service = ProposalService(ai_client=fake_client)

        with self.assertRaises(ValueError):
            service.analyze_coverage(
                requirements=["Requirement"],
                proposal={"proposal": "Example"}
            )

    # -------------------------------------------------
    # TEST 7: INVALID AI JSON RESPONSE
    # -------------------------------------------------

    def test_invalid_json_response(self):

        fake_client = FakeAIClient([
            "This is not valid JSON"
        ])

        service = ProposalService(ai_client=fake_client)

        with self.assertRaises(ValueError):
            service.analyze_rfp(
                "The client requires a website."
            )


# =====================================================
# RUN TESTS
# =====================================================

if __name__ == "__main__":

    print("\n========================================")
    print("   BIDWISE AI - UNIT TEST SUITE")
    print("========================================\n")

    unittest.main(verbosity=2)
