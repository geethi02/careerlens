"""Gemini/OpenAI-compatible LLM helper (optional — app works without it)."""
import os
from openai import OpenAI


def available() -> bool:
    return bool(os.getenv("LLM_API_KEY"))


def chat(system: str, user: str) -> str:
    client = OpenAI(
        base_url=os.getenv("LLM_BASE_URL",
                           "https://generativelanguage.googleapis.com/v1beta/openai/"),
        api_key=os.getenv("LLM_API_KEY", ""))
    r = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "gemini-2.0-flash"),
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": user}],
        temperature=0.3)
    return r.choices[0].message.content or ""


def improvement_suggestions(resume_text: str, role: str, missing: list[str],
                            rule_findings: list[str]) -> str:
    return chat(
        "You are an expert resume coach for the Indian job market. Give specific, "
        "line-level rewrite suggestions. Never invent experience the person doesn't have — "
        "only suggest rephrasing real content and honestly adding missing skills to a "
        "'learning' section if they don't have them. Format as short bullet points.",
        f"Target role: {role}\nRule-based findings: {rule_findings}\n"
        f"Missing keywords: {missing}\n\nResume:\n{resume_text[:6000]}")


def interview_questions(resume_text: str, role: str) -> str:
    return chat(
        "You are a senior interviewer. Generate interview questions grounded ONLY in "
        "what this resume actually contains, plus standard questions for the role. "
        "Structure: 5 questions about their specific projects/experience (quote the "
        "resume line each comes from), 5 technical questions for the role, 3 HR questions. "
        "For each, add a 1-2 line hint on what a good answer covers.",
        f"Role: {role}\n\nResume:\n{resume_text[:6000]}")
