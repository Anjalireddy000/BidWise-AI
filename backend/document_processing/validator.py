
def validate_document(text):
    if not text or not text.strip():
        return {
            "valid": False,
            "message": "Document is empty or unreadable"
        }

    if len(text.strip()) < 50:
        return {
            "valid": False,
            "message": "Document contains insufficient text"
        }

    return {
        "valid": True,
        "message": "Document processed successfully"
    }
