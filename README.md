# 🎯 CareerLens — AI Resume ATS Analyzer, Job Finder & Interview Prep

An end-to-end job-search assistant: upload any resume (PDF/DOCX), get an
explainable ATS score, exact fixes, live job listings for any role in any
city, and AI interview questions generated from your own resume.

## Why I built it
Most "ATS checkers" online give a mystery score with no reasoning. I wanted
a scoring engine where **every single point is rule-based and explainable**
— the same things real ATS software checks: can it parse your file, and do
your keywords match the job description.

## Features
- **ATS Score (0–100):** Parseability (25) + Standard Sections (20) +
  Contact Detection (10) + JD Keyword Match (30) + Format Quality (15).
  Every deduction shows its reason and how to fix it.
- **Resume parsing:** pdfplumber / python-docx, with detection of
  scanned/image-only resumes that ATS systems cannot read.
- **JD-aware keyword analysis:** paste a real job description and the score
  adapts to that exact posting.
- **Live job search:** JSearch REST API integration (role + city) with
  Apply links, plus graceful fallback to Naukri/LinkedIn/Indeed/Foundit
  search URLs when no API key is set. No fabricated job data.
- **AI features (Gemini):** line-level resume rewrite suggestions and
  interview questions grounded in the candidate's actual resume text.

## Engineering highlights (the interesting problems)
- **API version migration:** JSearch moved from `/search` to `/search-v2`
  mid-project (404s in production). Fixed with an endpoint fallback chain
  and a response normalizer that handles both payload shapes.
- **Model deprecation resilience:** Google retired `gemini-2.0-flash`;
  because the model name is environment-configurable (12-factor style),
  the fix was one env var — zero code changes.
- **Honest scoring by design:** the LLM never assigns the score — rules do.
  The LLM only suggests rewrites, so identical resumes always score
  identically (deterministic + explainable).
- **Theme-safe UI:** learned the hard way that raw CSS overrides break in
  dark mode; migrated styling to Streamlit's theme config.

## Tech stack
Python · Streamlit · pdfplumber · python-docx · Plotly · Gemini API
(OpenAI-compatible client) · JSearch REST API

## Run locally
    pip install -r requirements.txt
    set LLM_API_KEY=your-gemini-key        (optional — AI features)
    set RAPIDAPI_KEY=your-jsearch-key      (optional — live jobs)
    set LLM_MODEL=gemini-3.6-flash
    streamlit run app.py

## Limitations & roadmap
- Real ATS systems vary; this estimates the two most common checks.
- Roadmap: DOCX resume rewriting in-place, application tracker,
  multi-resume comparison, deployment on Streamlit Cloud.