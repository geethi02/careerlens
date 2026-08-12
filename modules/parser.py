"""Resume PDF/DOCX text extraction + basic parse-ability checks."""
import re


def extract_text(file_bytes: bytes, filename: str) -> tuple[str, dict]:
    """Returns (text, extraction_report). Report flags issues an ATS would hit."""
    report = {"extractable": True, "method": None, "warnings": []}
    name = filename.lower()
    text = ""
    if name.endswith(".pdf"):
        import pdfplumber, io
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            pages = [p.extract_text() or "" for p in pdf.pages]
            text = "\n".join(pages)
            report["method"] = "pdfplumber"
            report["pages"] = len(pdf.pages)
            # image-only pages = scanned resume = ATS killer
            empty = sum(1 for p in pages if len(p.strip()) < 30)
            if empty:
                report["warnings"].append(
                    f"{empty} page(s) have almost no extractable text — "
                    "may be a scanned image. ATS software cannot read images.")
    elif name.endswith(".docx"):
        import docx, io
        d = docx.Document(io.BytesIO(file_bytes))
        text = "\n".join(p.text for p in d.paragraphs)
        # tables often break simple ATS parsers
        if d.tables:
            report["warnings"].append(
                f"Resume contains {len(d.tables)} table(s). Some ATS parsers "
                "read tables out of order — prefer plain text layout.")
            for t in d.tables:
                for row in t.rows:
                    text += "\n" + " | ".join(c.text for c in row.cells)
        report["method"] = "python-docx"
    else:
        report["extractable"] = False
        report["warnings"].append("Unsupported file type. Use PDF or DOCX.")
    if len(text.strip()) < 100:
        report["extractable"] = False
        report["warnings"].append("Very little text extracted — ATS will likely reject this file.")
    return text, report


def extract_contacts(text: str) -> dict:
    email = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)
    phone = re.search(r"(\+?\d[\d\s-]{8,13}\d)", text)
    linkedin = re.search(r"linkedin\.com/in/[\w-]+", text, re.I)
    github = re.search(r"github\.com/[\w-]+", text, re.I)
    return {"email": email.group() if email else None,
            "phone": phone.group() if phone else None,
            "linkedin": linkedin.group() if linkedin else None,
            "github": github.group() if github else None}
