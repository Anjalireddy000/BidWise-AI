
def prepare_rfp_data(text):
    return {
        "document_text": text,
        "status": "ready_for_ai_analysis",
        "sections": {
            "requirements": [],
            "deliverables": [],
            "timeline": None,
            "budget": None,
            "eligibility": []
        }
    }
