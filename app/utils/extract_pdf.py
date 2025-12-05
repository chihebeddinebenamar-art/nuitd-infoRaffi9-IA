from PyPDF2 import PdfReader
import io

def extract_pdf_content(file_bytes):
    all_text = ""
    pdf_stream = io.BytesIO(file_bytes)
    reader = PdfReader(pdf_stream)

    for page_idx, page in enumerate(reader.pages):
        text = page.extract_text()
        if text:
            all_text += text + "\n"
    return all_text


def extract_pdf_content_from_path(path: str) -> str:
    with open(path, "rb") as f:
        file_bytes = f.read()
    return extract_pdf_content(file_bytes)