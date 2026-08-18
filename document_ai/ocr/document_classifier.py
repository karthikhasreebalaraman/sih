import json
import re
from pathlib import Path

from entity_extractor import extract_entities
from pdf_processor import extract_text_from_pdf


DOCUMENT_KEYWORDS = {
    "Government Order": ["government order", "order", "government document", "department", "document type: government order"],
    "Invoice": ["invoice", "bill", "tax invoice", "amount due"],
    "Contract": ["contract", "agreement", "terms and conditions", "party"],
    "Policy": ["policy", "guideline", "regulation", "circular"],
    "Application": ["application", "form", "registration", "request"],
    "Report": ["report", "summary", "findings", "submitted by"],
    "Circular": ["circular", "notification", "notice"],
}


def classify_document(text):
    normalized = re.sub(r"\s+", " ", text).lower()
    scores = {document_type: 0 for document_type in DOCUMENT_KEYWORDS}

    for document_type, keywords in DOCUMENT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in normalized:
                scores[document_type] += 1

    if not any(scores.values()):
        return "Unknown Document"

    return max(scores, key=scores.get)


def process_document(pdf_path):
    text = extract_text_from_pdf(pdf_path)
    document_type = classify_document(text)
    entities = extract_entities(text)

    return {
        "document_type": document_type,
        "text": text,
        "entities": entities,
    }


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    sample_pdf = base_dir / "sample.pdf"

    result = process_document(str(sample_pdf))
    print(json.dumps(result, ensure_ascii=False, indent=2))