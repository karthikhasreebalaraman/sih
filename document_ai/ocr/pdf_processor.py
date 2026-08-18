import io
import re
from pathlib import Path

import fitz
import pytesseract
from PIL import Image


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def resolve_file_path(path):
    candidate = Path(path)
    if candidate.exists():
        return candidate

    fallback = Path(__file__).resolve().parent / path
    if fallback.exists():
        return fallback

    return candidate


def extract_text_from_pdf(pdf_path):
    pdf_file = resolve_file_path(pdf_path)

    if not pdf_file.exists():
        raise FileNotFoundError(f"File not found: {pdf_file}")

    if pdf_file.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp", ".tiff"}:
        image = Image.open(pdf_file)
        return normalize_text(pytesseract.image_to_string(image))

    document = fitz.open(str(pdf_file))
    extracted_pages = []

    for page_number in range(document.page_count):
        page = document[page_number]
        text = page.get_text("text")

        if not text.strip():
            pix = page.get_pixmap()
            image_bytes = pix.tobytes("png")
            image = Image.open(io.BytesIO(image_bytes))
            text = pytesseract.image_to_string(image)

        cleaned_text = normalize_text(text)
        if cleaned_text:
            extracted_pages.append(f"Page {page_number + 1}: {cleaned_text}")

    document.close()
    return "\n\n".join(extracted_pages)


def save_extracted_text(pdf_path, output_path=None):
    source_path = resolve_file_path(pdf_path)
    if output_path is None:
        output_path = source_path.with_suffix(".txt")
    else:
        output_path = Path(output_path)

    text = extract_text_from_pdf(source_path)
    output_path.write_text(text, encoding="utf-8")
    return str(output_path)


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    sample_pdf = base_dir / "sample.pdf"
    output_file = base_dir / "extracted_text.txt"

    text = extract_text_from_pdf(sample_pdf)
    output_file.write_text(text, encoding="utf-8")

    print("Text extraction completed!")
    print(f"Saved to: {output_file}")
    print(text)