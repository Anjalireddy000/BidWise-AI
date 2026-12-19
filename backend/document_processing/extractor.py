
import pymupdf
from docx import Document
from pathlib import Path


def extract_text(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = file_path.suffix.lower()

    # Extract text from PDF
    if extension == ".pdf":
        text = ""

        with pymupdf.open(file_path) as pdf:
            for page in pdf:
                text += page.get_text("text") + "\n"

        return text.strip()

    # Extract text from DOCX
    elif extension == ".docx":
        document = Document(file_path)

        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        )

        return text.strip()

    else:
        raise ValueError("Only PDF and DOCX files are supported.")


# Example usage
if __name__ == "__main__":
    file_path = "sample.pdf"

    try:
        extracted_text = extract_text(file_path)

        print("Extracted Text:")
        print(extracted_text)

    except Exception as error:
        print("Error:", error)
