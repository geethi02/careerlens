"""Rule-based ATS scoring — every point is checkable and explainable.
Total 100 = Parseability 25 + Sections 20 + Contact 10 + Keywords vs JD 30 + Format 15
If no JD given, keyword block is scored against a built-in role keyword map.
"""
import re

SECTION_PATTERNS = {
    "experience": r"\b(work experience|professional experience|experience|internship)\b",
    "education": r"\b(education|academic)\b",
    "skills": r"\b(skills|technical skills|technologies)\b",
    "projects": r"\b(projects?)\b",
    "summary": r"\b(summary|objective|profile)\b",
}

ROLE_KEYWORDS = {
    "data analyst": ["sql", "excel", "power bi", "tableau", "python", "pandas",
                     "dashboards", "data cleaning", "statistics", "visualization",
                     "reporting", "kpi", "a/b testing", "etl"],
    "data scientist": ["python", "machine learning", "statistics", "sql",
                       "scikit-learn", "pandas", "regression", "classification",
                       "nlp", "deep learning", "feature engineering", "model evaluation"],
    "ai engineer": ["llm", "rag", "langchain", "langgraph", "prompt", "openai",
                    "gemini", "embeddings", "vector", "fastapi", "docker",
                    "fine-tuning", "agents", "hugging face"],
    "business analyst": ["requirements", "stakeholder", "sql", "excel", "power bi",
                         "process", "documentation", "agile", "jira", "kpi", "gap analysis"],
}

ACTION_VERBS = ["built", "developed", "created", "designed", "implemented", "led",
                "improved", "reduced", "increased", "automated", "analyzed", "achieved"]




GENERIC_KEYWORDS = ["communication", "teamwork", "problem solving", "project",
                    "internship", "excel", "python", "sql"]


def keywords_for_role(role: str) -> list[str]:
    """Free-text role -> best keyword set. Falls back to generic if unknown."""
    r = role.lower().strip()
    if r in ROLE_KEYWORDS:
        return ROLE_KEYWORDS[r]
    for known, kws in ROLE_KEYWORDS.items():
        if known in r or r in known:
            return kws
    return GENERIC_KEYWORDS


def _extract_jd_keywords(jd: str) -> list[str]:
    """Pull candidate keywords from JD: known tech terms + frequent capitalized/tool-like words."""
    jd_low = jd.lower()
    vocab = set(k for kws in ROLE_KEYWORDS.values() for k in kws)
    found = [k for k in vocab if k in jd_low]
    # also grab explicit multiword tools mentioned
    extra = re.findall(r"\b(power bi|machine learning|deep learning|google analytics|data warehouse|big query|bigquery|looker|snowflake|spark|hadoop|aws|azure|gcp|git)\b", jd_low)
    return sorted(set(found + extra))


def score(text: str, extraction_report: dict, contacts: dict,
          role: str = "data analyst", jd: str = "") -> dict:
    low = text.lower()
    details = []
    total = 0

    # 1. Parseability (25)
    p = 25
    for w in extraction_report.get("warnings", []):
        p -= 10
        details.append(("Parseability", -10, w))
    p = max(p, 0); total += p
    details.append(("Parseability", p, f"Base parseability score: {p}/25"))

    # 2. Sections (20) — 4 each
    sec_pts = 0
    for sec, pat in SECTION_PATTERNS.items():
        if re.search(pat, low):
            sec_pts += 4
        else:
            details.append(("Sections", 0, f"Missing a clear '{sec.title()}' section heading (-4)"))
    total += sec_pts
    details.append(("Sections", sec_pts, f"Standard sections found: {sec_pts}/20"))

    # 3. Contact info (10)
    c_pts = 0
    for key, val, pts in [("email", contacts["email"], 4), ("phone", contacts["phone"], 3),
                          ("linkedin", contacts["linkedin"], 3)]:
        if val:
            c_pts += pts
        else:
            details.append(("Contact", 0, f"No {key} detected (-{pts})"))
    total += c_pts
    details.append(("Contact", c_pts, f"Contact info: {c_pts}/10"))

    # 4. Keywords (30)
    keywords = _extract_jd_keywords(jd) if jd.strip() else keywords_for_role(role)
    matched = [k for k in keywords if k in low]
    missing = [k for k in keywords if k not in low]
    k_pts = round(30 * len(matched) / len(keywords)) if keywords else 15
    total += k_pts
    src = "job description" if jd.strip() else f"typical {role} keywords"
    details.append(("Keywords", k_pts, f"Matched {len(matched)}/{len(keywords)} keywords from {src}: {k_pts}/30"))

    # 5. Format quality (15)
    f_pts = 15
    words = len(text.split())
    if words < 250:
        f_pts -= 5; details.append(("Format", -5, f"Resume is short ({words} words). Aim for 350-700."))
    if words > 1100:
        f_pts -= 5; details.append(("Format", -5, f"Resume is long ({words} words). Freshers: keep to 1 page."))
    verbs = sum(1 for v in ACTION_VERBS if v in low)
    if verbs < 4:
        f_pts -= 5; details.append(("Format", -5, "Few action verbs (built, developed, improved...). Start bullets with them."))
    if not re.search(r"\d+%|\d+ (hours|users|records|clients)|\breduced\b.*\d|\bincreased\b.*\d", low):
        f_pts -= 3; details.append(("Format", -3, "No quantified achievements found. Add numbers: 'improved X by 20%'."))
    f_pts = max(f_pts, 0); total += f_pts
    details.append(("Format", f_pts, f"Format quality: {f_pts}/15"))

    return {"score": min(total, 100), "matched_keywords": matched,
            "missing_keywords": missing, "details": details,
            "word_count": words}
