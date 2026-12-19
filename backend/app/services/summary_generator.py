
import re


def generate_rfp_summary(text: str, analysis: dict):

    if not text or not text.strip():
        return {
            "success": False,
            "message": "No RFP text provided"
        }

    cleaned_text = re.sub(r"\s+", " ", text).strip()

    lines = text.replace("\r", "\n").split("\n")
    cleaned_lines = []

    for line in lines:
        line = re.sub(r"\s+", " ", line).strip()

        if not line:
            continue

        if re.search(
            r"Bitwise AI\s*[—-]\s*Sample RFP.*Page\s+\d+",
            line,
            re.IGNORECASE
        ):
            continue

        cleaned_lines.append(line)

    # Step 1: Extract project name
    project_name = "Not identified"

    title_patterns = [
        r"Project Title\s*:\s*([^.\n]+)",
        r"Project Name\s*:\s*([^.\n]+)",
        r"Name of Project\s*:\s*([^.\n]+)"
    ]

    for pattern in title_patterns:
        match = re.search(pattern, cleaned_text, re.IGNORECASE)

        if match:
            project_name = match.group(1).strip()
            break

    # Look for title after RFP heading
    if project_name == "Not identified":

        match = re.search(
            r"REQUEST FOR PROPOSAL\s*\(RFP\)\s+"
            r"(.+?)(?=\s+(?:Issued by|RFP Reference|Issue date|"
            r"Proposal submission deadline))",
            cleaned_text,
            re.IGNORECASE
        )

        if match:
            project_name = match.group(1).strip()

    # Fallback: project name at the beginning
    if project_name == "Not identified":

        match = re.match(
            r"^([A-Z][A-Za-z0-9 &(),-]{2,90}?)(?=\.\s|$)",
            cleaned_text
        )

        if match:
            project_name = match.group(1).strip()

    # Step 2: Extract Project Overview section
    overview = "Not identified"

    for i, line in enumerate(cleaned_lines):

        if re.match(
            r"^\d+[\.\)]?\s*Project Overview\s*$",
            line,
            re.IGNORECASE
        ):

            overview_sentences = []

            for next_line in cleaned_lines[i + 1:]:

                if re.match(r"^\d+[\.\)]\s+", next_line):
                    break

                overview_sentences.append(next_line)

            if overview_sentences:
                overview = " ".join(overview_sentences)

            break

    # Fallback: Extract description sentence
    if overview == "Not identified":

        match = re.search(
            r"(?:The proposed portal|The proposed system|"
            r"The project|The proposed platform)\s+[^.]*\.",
            cleaned_text,
            re.IGNORECASE
        )

        if match:
            overview = match.group(0).strip()

    # Step 3: Prepare structured summary
    summary = {
        "project_name": project_name,
        "project_overview": overview,
        "technical_requirements": analysis.get(
            "technical_requirements", []
        ),
        "mandatory_requirements": analysis.get(
            "mandatory_requirements", []
        ),
        "vendor_eligibility": analysis.get(
            "eligibility_criteria", []
        ),
        "evaluation_criteria": analysis.get(
            "evaluation_criteria", []
        ),
        "submission_details": analysis.get(
            "submission_details", []
        ),
        "important_dates": analysis.get(
            "dates_found", []
        )
    }

    return {
        "success": True,
        "message": "RFP summary generated successfully",
        "summary": summary
    }
