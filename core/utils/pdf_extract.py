import re
import pdfplumber


def extract_invoice_numbers(pdf_path: str) -> list[str]:
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for p in pdf.pages:
            pages.append(p.extract_text() or "")

    # Join pages with a space so "C25642" + "3" becomes "C25642 3"
    raw = " ".join(pages).upper()
    if not raw.strip():
        return []

    # Normalize all whitespace (newlines, tabs, formfeed) into single spaces
    t = re.sub(r"[\s\x0c]+", " ", raw)
    t = re.sub(r"\s{2,}", " ", t).strip()

    found = []

    # 1) INV.NO (even if broken like INV.N O . C2 60160)
    inv_pattern = re.compile(
        r"""
        I\s*N\s*V
        \s*\.?\s*
        N\s*\.?\s*O
        \s*\.?\s*
        (?:[:\.\-]\s*)?
        (
            [A-Z]\s*\d(?:\s*\d){4,}
        )
        """,
        re.VERBOSE,
    )
    found += inv_pattern.findall(t)

    # 2) ".NO.C256423" OR "NO.C256423" (your screenshot case)
    no_pattern = re.compile(
        r"""
        \b(?:\.?\s*NO\s*\.?)      # ".NO." or "NO."
        \s*[:\.\-]?\s*
        (
            [A-Z]\s*\d(?:\s*\d){4,}
        )
        """,
        re.VERBOSE,
    )
    found += no_pattern.findall(t)

    # 3) Fallback: catch any C-number (even if split like C25642 3)
    # (tables / reports often omit INV label)
    c_pattern = re.compile(r"\bC\s*\d(?:\s*\d){4,}\b")
    found += c_pattern.findall(t)

    # Clean: remove spaces inside => C256423
    cleaned = []
    for x in found:
        v = re.sub(r"\s+", "", x)
        v = re.sub(r"[^A-Z0-9]", "", v)
        if re.match(r"^[A-Z]\d{5,}$", v):
            cleaned.append(v)

    # Unique keep order
    seen = set()
    out = []
    for v in cleaned:
        if v not in seen:
            seen.add(v)
            out.append(v)

    return out
