
import re


def extract_requirements(text: str):

    if not text or not text.strip():
        return {
            "success": False,
            "message": "No text provided"
        }

    # 1. Normalize PDF text
    text = text.replace("\r", "\n")

    # Remove PDF headers and page labels even when joined
    # with the actual content.
    text = re.sub(
        r"Bitwise AI\s*[—-]\s*Sample RFP\s*for\s*API\s*Testing\s*Page\s*\d+",
        " ",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"End of Sample RFP",
        " ",
        text,
        flags=re.IGNORECASE
    )

    lines = text.split("\n")

    headings = {
        "project overview",
        "scope of work",
        "technical requirements",
        "mandatory requirements",
        "vendor eligibility criteria",
        "eligibility criteria",
        "evaluation criteria",
        "proposal submission details",
        "important dates",
        "general conditions",
        "request for proposal (rfp)"
    }

    cleaned_lines = []

    for line in lines:

        line = re.sub(r"\s+", " ", line).strip()

        if not line:
            continue

        # Remove standalone page numbers
        if re.fullmatch(r"\d+", line):
            continue

        # Remove standalone section numbering
        if re.fullmatch(r"\d+\.", line):
            continue

        if line.lower().strip(" .:-") in headings:
            continue

        cleaned_lines.append(line)

    # 2. Reconstruct sentences
    sentences = []
    current = ""

    metadata_pattern = (
        r"^(Issued by:|RFP Reference:|Issue date:|"
        r"Proposal submission deadline:)"
    )

    for line in cleaned_lines:

        if re.match(metadata_pattern, line, re.IGNORECASE):

            if current:
                sentences.append(current.strip())
                current = ""

            sentences.append(line)
            continue

        if current and re.search(r'[.!?]["\']?$', current):
            sentences.append(current.strip())
            current = line

        elif current:
            current += " " + line

        else:
            current = line

    if current:
        sentences.append(current.strip())

    # 3. Split sentences and remove section labels
    final_sentences = []

    for sentence in sentences:

        parts = re.split(r'(?<=[.!?])\s+', sentence)

        for part in parts:

            part = part.strip()

            part = re.sub(
                r"^(?:Project Overview|Scope of Work|"
                r"Technical Requirements|Mandatory Requirements|"
                r"Vendor Eligibility Criteria|Eligibility Criteria|"
                r"Evaluation Criteria|Proposal Submission Details|"
                r"Important Dates|General Conditions)\s*[:.-]?\s*",
                "",
                part,
                flags=re.IGNORECASE
            ).strip()

            if len(part) >= 20:
                final_sentences.append(part)

    # 4. Remove duplicates
    unique_sentences = []
    seen = set()

    for sentence in final_sentences:

        normalized = re.sub(
            r"\W+", " ", sentence.lower()
        ).strip()

        if normalized and normalized not in seen:
            seen.add(normalized)
            unique_sentences.append(sentence)

    final_sentences = unique_sentences

    # 5. Define requirement categories
    categories = {

        "technical_requirements": [
             r"\bsystem shall\b",
             r"\bsystem must\b",
             r"\bbackend application logic\b",
             r"\bsecure database\b",
             r"\bapi integration\b",
             r"\bdata security controls\b",
             r"\bresponsive web interface\b",
             r"\brole-based access\b",
             r"\bsoftware architecture\b",
             r"\bperformance requirements\b",
             r"\btechnology stack\b",
             r"\bprogramming language\b"
],


        "mandatory_requirements": [
            r"\bmust provide\b",
            r"\bmust submit\b",
            r"\bmust comply\b",
            r"\bshall ensure\b",
            r"\bmust complete\b",
            r"\brequired to\b",
            r"\bcompulsory\b"
        ],

        "eligibility_criteria": [
            r"\beligibility\b",
            r"\beligible bidder\b",
            r"\bminimum experience\b",
            r"\bcompany registration\b",
            r"\bclient references\b",
            r"\bcompleted projects\b",
            r"\bfinancial capacity\b",
            r"\bqualification\b",
            r"\bcertification\b"
        ],

        "evaluation_criteria": [
            r"\bevaluation\b",
            r"\bscoring\b",
            r"\bselection criteria\b",
            r"\bassessment\b",
            r"\bweightage\b",
            r"\bmarks\b"
        ],

        "submission_details": [
            r"\bproposal submission\b",
            r"\bsubmission deadline\b",
            r"\bsubmit the proposal\b",
            r"\bproposal must be submitted\b",
            r"\bsubmission date\b",
            r"\bpdf format\b",
            r"\bby email\b",
            r"\bonline portal\b"
        ]
    }

    # 6. Classify sentences
    extracted = {
        category: [] for category in categories
    }

    for sentence in final_sentences:

        for category, patterns in categories.items():

            if any(
                re.search(pattern, sentence, re.IGNORECASE)
                for pattern in patterns
            ):
                extracted[category].append(sentence)

    # 7. Extract dates
    date_pattern = (
        r"\b(?:"
        r"\d{1,2}[-/]\d{1,2}[-/]\d{2,4}"
        r"|"
        r"\d{1,2}\s+"
        r"(?:January|February|March|April|May|June|July|"
        r"August|September|October|November|December)"
        r"\s+\d{4}"
        r"|"
        r"(?:January|February|March|April|May|June|July|"
        r"August|September|October|November|December)"
        r"\s+\d{1,2},?\s+\d{4}"
        r")\b"
    )

    dates = re.findall(
        date_pattern,
        text,
        re.IGNORECASE
    )

    extracted["dates_found"] = list(dict.fromkeys(dates))

    extracted["success"] = True
    extracted["message"] = (
        "Requirements extracted successfully"
    )

    return extracted
