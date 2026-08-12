# 🎯 CareerLens — AI Resume ATS Analyzer, Job Finder & Interview Prep

Upload any resume (PDF/DOCX) and get:
1. **Rule-based ATS score /100** — parseability, sections, contact info, keyword
   match vs a real Job Description, format quality. Every point is explainable.
2. **Exact fixes** — which lines/sections to change and which keywords are missing.
3. **Jobs in your city** — live listings with apply links (JSearch API) or direct
   Naukri/LinkedIn/Indeed search links. No fake job data, ever.
4. **Interview questions** generated from *your* resume content (Gemini).

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Optional keys (both free)
| Feature | Key | Where |
|---|---|---|
| AI suggestions + interview Qs | `LLM_API_KEY` | aistudio.google.com → Get API key |
| Live job listings w/ apply links | `RAPIDAPI_KEY` | rapidapi.com → JSearch API (free tier) |

Windows: `set LLM_API_KEY=your-key` before running. Mac/Linux: `export LLM_API_KEY=...`

## How the ATS score works (interview answer!)
100 = Parseability 25 + Sections 20 + Contact 10 + Keyword-match-vs-JD 30 + Format 15.
Rule-based, not "LLM vibes" — so the same resume always gets the same score and
every deduction has a reason. LLM is used only for rewrite suggestions and
interview question generation, both grounded in the resume text.
