
from document_processing.extractor import extract_text
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

file_path = BASE_DIR / "sample_rfps" / "sample.pdf"

try:
    text = extract_text(file_path)

    print("\nExtracted Text:")
    print(text)

except Exception as e:
    print("Error:", e)
