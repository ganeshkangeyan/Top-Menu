"""Read the PDF that Share downloads."""
from pypdf import PdfReader


def pdf_text(path) -> str:
    """All text, with VEXcode's no-break spaces as normal spaces."""
    reader = PdfReader(path)
    return "\n".join(p.extract_text() for p in reader.pages).replace("\u00a0", " ")


def pdf_page_count(path) -> int:
    return len(PdfReader(path).pages)


def pdf_image_count(path) -> int:
    return sum(len(p.images) for p in PdfReader(path).pages)
