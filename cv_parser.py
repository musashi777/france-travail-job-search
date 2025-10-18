import os
import re
from typing import Dict, Any, Optional, List

from logger import get_logger

log = get_logger(__name__)

try:
    from pdfminer.high_level import extract_text as pdf_extract_text
except Exception:  # pragma: no cover
    pdf_extract_text = None

try:
    import docx2txt  # type: ignore
except Exception:  # pragma: no cover
    docx2txt = None


def _read_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def _read_pdf(path: str) -> str:
    if pdf_extract_text is None:
        raise RuntimeError("pdfminer.six n'est pas installé. Impossible de lire un PDF.")
    return pdf_extract_text(path) or ""


def _read_docx(path: str) -> str:
    if docx2txt is None:
        raise RuntimeError("docx2txt n'est pas installé. Impossible de lire un DOCX.")
    return docx2txt.process(path) or ""


def read_any(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext in (".txt", ".md"):
        return _read_txt(path)
    if ext in (".pdf",):
        return _read_pdf(path)
    if ext in (".docx",):
        return _read_docx(path)
    # Fallback: tenter lecture texte
    try:
        return _read_txt(path)
    except Exception:
        raise RuntimeError(f"Format de fichier non supporté: {ext}")


_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"\b(?:\+\d{1,3}[\s.-]?)?(?:\d[\s.-]?){9,}\b")
_HEADING_RE = re.compile(r"^\s*(compétences|competences|skills)\b", re.I)


def extract_cv_profile_from_text(text: str) -> Dict[str, Any]:
    text_norm = text.strip()
    emails = _EMAIL_RE.findall(text_norm)
    phones = _PHONE_RE.findall(text_norm)

    # Heuristique simple pour compétences: collecter lignes après un en-tête "Compétences" pendant quelques lignes
    skills: List[str] = []
    lines = [ln.strip() for ln in text_norm.splitlines()]
    capture = False
    for ln in lines:
        if _HEADING_RE.search(ln):
            capture = True
            continue
        if capture:
            if ln == "" or len(skills) > 50:
                capture = False
                continue
            # split par séparateurs communs
            parts = re.split(r"[,;/•\-]\s+|\t|\s{2,}", ln)
            for p in parts:
                p = p.strip(" -•\t")
                if 1 <= len(p) <= 50:
                    skills.append(p)

    # Dédupliquer et normaliser
    skills = sorted({s for s in (s.strip() for s in skills) if s})

    summary = text_norm[:800]

    return {
        "name": None,
        "email": emails[0] if emails else None,
        "phone": phones[0] if phones else None,
        "location": None,
        "summary": summary,
        "skills": skills,
        "experiences": [],
        "educations": [],
        "certifications": [],
        "_length": len(text_norm),
    }


def extract_cv_profile(file_path: Optional[str] = None, content: Optional[str] = None) -> Dict[str, Any]:
    if not file_path and not content:
        raise ValueError("Fournir 'file_path' ou 'content'.")
    try:
        if file_path:
            text = read_any(file_path)
        else:
            text = content or ""
        profile = extract_cv_profile_from_text(text)
        return profile
    except Exception as e:
        log.error(f"Erreur extraction CV: {e}")
        raise
