
import pymupdf


def extract_pdf_text(file_bytes):
    pages = []

    with pymupdf.open(
        stream=file_bytes,
        filetype="pdf"
    ) as document:

        for page_number, page in enumerate(document, start=1):
            pages.append({
                "page": page_number,
                "text": page.get_text().strip()
            })

    return pages
