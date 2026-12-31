import pymupdf
from core.reliability import ValidationError

def extract_pdf_text(file_bytes):
    if not file_bytes or len(file_bytes)>20*1024*1024:
        raise ValidationError("Choose a PDF smaller than 20 MB.")
    try:
        with pymupdf.open(stream=file_bytes,filetype="pdf") as doc:
            if doc.needs_pass:
                raise ValidationError("Password-protected PDF is not supported.")
            if len(doc)>100:
                raise ValidationError("Choose a PDF with at most 100 pages.")
            pages=[{"page":i,"text":page.get_text().strip()} for i,page in enumerate(doc,1)]
    except ValidationError:
        raise
    except Exception as exc:
        raise ValidationError("This PDF could not be opened. Try a valid text-based PDF.") from exc
    if not any(p["text"] for p in pages):
        raise ValidationError("No readable text found. Scanned PDFs require OCR.")
    return pages
