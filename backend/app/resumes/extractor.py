import fitz
from docx import Document

from app.resumes.screening import MAX_PDF_PAGES, MAX_STORED_RESUME_CHARS, clip_resume_text


def clean_text(value):
    if not isinstance(value, str):
        return value
    return value.replace("\x00", "").strip()


def extract_pdf_text(
    file_path: str
):

    text = ""

    document = fitz.open(file_path)
    try:
        if document.needs_pass:
            raise ValueError("Resume is password protected")
        for index, page in enumerate(document):
            if index >= MAX_PDF_PAGES or len(text) >= MAX_STORED_RESUME_CHARS:
                break
            text += page.get_text()
    finally:
        document.close()

    return clip_resume_text(clean_text(text))


def extract_docx_text(
    file_path: str
):

    document = Document(file_path)

    parts = []
    total = 0
    for paragraph in document.paragraphs:
        parts.append(paragraph.text)
        total += len(paragraph.text)
        if total >= MAX_STORED_RESUME_CHARS:
            break

    return clip_resume_text(clean_text("\n".join(parts)))


def extract_resume_text(
    file_path: str
):

    from app.shared.file_storage import ensure_resume_inside_storage

    file_path = str(ensure_resume_inside_storage(file_path))

    if file_path.lower().endswith(".pdf"):

        return extract_pdf_text(
            file_path
        )


    if file_path.lower().endswith(".docx"):

        return extract_docx_text(
            file_path
        )


    raise ValueError(
        "Unsupported resume format."
    )