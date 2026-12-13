"""PDF bytes to text, one string per page."""
import io

from pypdf import PdfReader

MAX_BYTES = 4 * 1024 * 1024  # stays under Lambda's request limit after base64
MAX_PAGES = 30


class PdfError(ValueError):
    pass


def extract_pages(data: bytes) -> list[str]:
    if len(data) > MAX_BYTES:
        raise PdfError("That PDF is larger than 4 MB.")
    if not data.startswith(b"%PDF"):
        raise PdfError("That file is not a PDF.")
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise PdfError("That PDF is password protected.")
        if len(reader.pages) > MAX_PAGES:
            raise PdfError(f"That PDF has more than {MAX_PAGES} pages.")
        pages = [page.extract_text() or "" for page in reader.pages]
    except PdfError:
        raise
    except Exception as exc:
        raise PdfError("That PDF could not be read. It may be damaged.") from exc
    if not "".join(pages).strip():
        raise PdfError("No text found. Scanned or photographed notices are not supported yet.")
    return pages
