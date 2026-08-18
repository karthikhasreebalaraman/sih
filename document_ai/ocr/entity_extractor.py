import re


def deduplicate(values):
    unique_values = []
    seen = set()
    for value in values:
        cleaned = value.strip()
        if cleaned and cleaned.lower() not in seen:
            unique_values.append(cleaned)
            seen.add(cleaned.lower())
    return unique_values


def extract_dates(text):
    return deduplicate(re.findall(r"\b\d{1,2}\s+[A-Za-z]+\s+\d{4}\b", text))


def extract_emails(text):
    return deduplicate(re.findall(r"\b[\w.-]+@[\w.-]+\.\w+\b", text))


def extract_phone_numbers(text):
    return deduplicate(re.findall(r"\b\d{10}\b", text))


def clean_entity_values(values):
    cleaned = []
    stop_phrases = [
        "document type",
        "government document",
        "this document",
        "date",
        "location",
        "city",
        "district",
        "state",
    ]

    for value in values:
        item = re.sub(r"\s+", " ", value).strip()
        lower_item = item.lower()

        if not item:
            continue
        if any(stop in lower_item for stop in stop_phrases):
            continue
        if item.endswith(":"):
            continue

        cleaned.append(item)

    return deduplicate(cleaned)


def extract_organizations(text):
    patterns = [
        r"(?i)(?:department|organization|ministry|office|authority|board)\s*[:\-]\s*([A-Za-z][A-Za-z0-9&/ .-]*?)(?=\s*(?:document type|date|location|city|district|state|this document|$))",
        r"(?i)\b([A-Z][A-Za-z0-9&/ .-]*\s+(?:Department|Ministry|Office|Board|Authority))\b"
    ]
    organizations = []
    for pattern in patterns:
        organizations.extend(re.findall(pattern, text))
    return clean_entity_values(organizations)


def extract_locations(text):
    patterns = [
        r"(?i)location\s*[:\-]\s*([A-Za-z][A-Za-z .-]*?)(?=\s*(?:date|document type|this document|$))",
        r"(?i)city\s*[:\-]\s*([A-Za-z][A-Za-z .-]*?)(?=\s*(?:date|document type|this document|$))",
        r"(?i)district\s*[:\-]\s*([A-Za-z][A-Za-z .-]*?)(?=\s*(?:date|document type|this document|$))",
        r"(?i)state\s*[:\-]\s*([A-Za-z][A-Za-z .-]*?)(?=\s*(?:date|document type|this document|$))"
    ]
    locations = []
    for pattern in patterns:
        locations.extend(re.findall(pattern, text))
    return clean_entity_values(locations)


def extract_entities(text):
    return {
        "organization": extract_organizations(text),
        "location": extract_locations(text),
        "date": extract_dates(text),
        "email": extract_emails(text),
        "phone": extract_phone_numbers(text),
    }


if __name__ == "__main__":
    from pathlib import Path

    text_file = Path(__file__).resolve().parent / "extracted_text.txt"
    text = text_file.read_text(encoding="utf-8")
    entities = extract_entities(text)
    print(entities)