import re
import pdfplumber


def extract_text_from_pdf(file_path):
    """Extracts raw text from a PDF file using pdfplumber."""
    extracted_text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    extracted_text += text + "\n"
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return None

    return clean_text(extracted_text)


def clean_text(text):
    """Cleans extracted text by removing extra whitespaces and special characters."""
    if not text:
        return ""

    # Replace multiple spaces/newlines with a single space
    cleaned = re.sub(r"\s+", " ", text)
    # Strip leading/trailing whitespaces
    return cleaned.strip()