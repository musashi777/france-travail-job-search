from typing import Dict, Any, List, Tuple, Optional
import re
from rapidfuzz import fuzz


def _tokenize(text: str) -> List[str]:
    text = (text or "").lower()
    text = re.sub(r"[^a-z0-9àâäéèêëîïôöùûüç\s]", " ", text)
    return [t for t in re.split(r"\s+", text) if t]


def _keywords_score(cv_text: str, job_text: str) -> Tuple[float, List[str]]:
    cv_tokens = set(_tokenize(cv_text))
    job_tokens = set(_tokenize(job_text))
    if not cv_tokens:
        return 0.0, []
    inter = cv_tokens & job_tokens
    score = len(inter) / max(1, len(cv_tokens))
    return min(1.0, score), sorted(list(inter))[:20]


def _skills_score(cv_skills: List[str], job_text: str) -> Tuple[float, Dict[str, Any]]:
    job_tokens = set(_tokenize(job_text))
    if not cv_skills:
        return 0.0, {"matched_skills": []}

    exact: List[str] = []
    fuzzy: List[Tuple[str, str, int]] = []  # (cv_skill, matched_token, ratio)

    for s in cv_skills:
        s_norm = s.strip().lower()
        if not s_norm:
            continue
        if s_norm in job_tokens:
            exact.append(s)
            continue
        # fuzzy match against tokens; keep highest ratio
        best_ratio = 0
        best_tok = None
        for tok in job_tokens:
            r = fuzz.partial_ratio(s_norm, tok)
            if r > best_ratio:
                best_ratio = r
                best_tok = tok
        if best_ratio >= 85 and best_tok:
            fuzzy.append((s, best_tok, best_ratio))

    exact_score = len(exact) / max(1, len(cv_skills))
    fuzzy_score = min(1.0, len(fuzzy) * 0.02)  # small bonus per fuzzy match
    score = max(0.0, min(1.0, exact_score + fuzzy_score))
    return score, {"matched_skills": exact, "fuzzy_matches": fuzzy[:20]}


def _location_score(cv_location: Optional[str], job_location: Optional[str]) -> Tuple[float, str]:
    if not cv_location or not job_location:
        return 0.0, ""
    cv = cv_location.lower()
    jl = job_location.lower()
    if cv in jl or jl in cv:
        return 1.0, "même zone"
    # dept code heuristic
    m_cv = re.search(r"\b(\d{2})\b", cv)
    m_jl = re.search(r"\b(\d{2})\b", jl)
    if m_cv and m_jl and m_cv.group(1) == m_jl.group(1):
        return 0.5, "même département"
    return 0.0, ""


def score_offer(cv_profile: Dict[str, Any], job: Dict[str, Any], weights: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    w = {
        "skills": 0.45,
        "keywords": 0.35,
        "location": 0.10,
        "contract": 0.10,
    }
    if weights:
        w.update(weights)

    cv_text = " ".join(filter(None, [cv_profile.get("summary", ""), " ".join(cv_profile.get("skills", []))]))
    job_title = job.get("intitule", "") or job.get("title", "")
    job_desc = job.get("description", "")
    job_text = f"{job_title}\n{job_desc}"

    kw_score, kw_matches = _keywords_score(cv_text, job_text)
    skills_score, skills_info = _skills_score(cv_profile.get("skills", []), job_text)

    job_loc = None
    lt = job.get("lieuTravail") or {}
    if isinstance(lt, dict):
        job_loc = lt.get("libelle") or lt.get("commune") or ""
    loc_score, loc_reason = _location_score(cv_profile.get("location"), job_loc)

    # contract preference (optional)
    pref = (cv_profile.get("contractPreference") or "").lower()
    job_contract = (job.get("typeContrat") or "").lower()
    contract_score = 1.0 if pref and pref in job_contract else 0.0

    total = (
        w["skills"] * skills_score
        + w["keywords"] * kw_score
        + w["location"] * loc_score
        + w["contract"] * contract_score
    )

    return {
        "score": round(float(total), 4),
        "components": {
            "skills": skills_score,
            "keywords": kw_score,
            "location": loc_score,
            "contract": contract_score,
        },
        "explanations": {
            "keywords": kw_matches,
            "skills_matched": skills_info.get("matched_skills", []),
            "skills_fuzzy": skills_info.get("fuzzy_matches", []),
            "location": loc_reason,
            "contract": job_contract,
        },
    }


def rank_offers(cv_profile: Dict[str, Any], offers: List[Dict[str, Any]], top_k: int = 10, weights: Optional[Dict[str, float]] = None) -> List[Dict[str, Any]]:
    scored = []
    for off in offers:
        s = score_offer(cv_profile, off, weights=weights)
        scored.append({
            "id": off.get("id"),
            "intitule": off.get("intitule"),
            "score": s["score"],
            "components": s["components"],
            "explanations": s["explanations"],
            "offre": off,
        })
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:max(1, top_k)]
