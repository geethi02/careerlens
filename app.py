"""CareerLens — AI Resume Analyzer, Job Finder & Interview Prep.
Run: streamlit run app.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import streamlit as st
import plotly.graph_objects as go
from modules import parser, ats, jobs, llm

st.set_page_config(page_title="CareerLens", page_icon="🎯", layout="wide")
st.markdown("""
<style>
/* Theme-safe: only style the hero card, never override page/text colors */
.hero {background: linear-gradient(90deg,#4f46e5,#7c3aed); color:#ffffff;
       padding:26px 30px; border-radius:16px; margin-bottom:12px;}
.hero h1 {color:#ffffff; margin:0; font-size:2rem;}
.hero p {color:#ffffff; margin:6px 0 0 0; opacity:.92;}
</style>
<div class="hero"><h1>🎯 CareerLens</h1>
<p>Resume ATS Analyzer · Job Finder · Interview Prep — for any role, any city</p></div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("1. Your details")
    role = st.text_input("Target role (any job)", "Data Analyst",
                         help="e.g. Software Engineer, HR Executive, Digital Marketing, Nurse...")
    city = st.text_input("City you'll apply in", "Bangalore, Karnataka")
    jd = st.text_area("Paste a Job Description (optional but recommended)",
                      height=150,
                      help="Score becomes JD-specific when you paste one.")
    up = st.file_uploader("2. Upload resume", type=["pdf", "docx"])
    st.caption("Optional: set LLM_API_KEY env var for AI suggestions & interview questions; "
               "RAPIDAPI_KEY for live job listings.")

if not up:
    st.info("⬅️ Upload a resume (PDF/DOCX) in the sidebar to begin.")
    st.stop()

text, report = parser.extract_text(up.read(), up.name)
if not report["extractable"]:
    st.error("Could not extract text from this file. " + " ".join(report["warnings"]))
    st.stop()

contacts = parser.extract_contacts(text)
result = ats.score(text, report, contacts, role=role, jd=jd)

tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 ATS Score", "🛠 What to Fix", f"💼 Jobs in {city.split(',')[0]}", "🎤 Interview Prep"])

with tab1:
    c1, c2 = st.columns([1, 2])
    with c1:
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=result["score"],
            gauge={"axis": {"range": [0, 100]},
                   "bar": {"color": "#2ecc71" if result["score"] >= 75
                           else "#f39c12" if result["score"] >= 50 else "#e74c3c"},
                   "steps": [{"range": [0, 50], "color": "#fdecea"},
                             {"range": [50, 75], "color": "#fef5e7"},
                             {"range": [75, 100], "color": "#eafaf1"}]}))
        fig.update_layout(height=280, margin=dict(t=30, b=10))
        st.plotly_chart(fig, use_container_width=True)
        st.metric("Word count", result["word_count"])
    with c2:
        st.subheader("Score breakdown (every point is rule-based & explainable)")
        for cat, pts, msg in result["details"]:
            if pts > 0:
                st.success(f"**{cat}** · {msg}")
        st.subheader("Contact info detected")
        st.json(contacts)
    st.caption("Note: every real ATS scores differently — this is a rule-based estimate "
               "of parseability + keyword match, the two things most ATS filters check.")

with tab2:
    st.subheader("Deductions — fix these to raise your score")
    any_issue = False
    for cat, pts, msg in result["details"]:
        if pts <= 0:
            any_issue = True
            st.warning(f"**{cat}**: {msg}")
    if not any_issue:
        st.success("No rule-based issues found. Strong resume!")
    st.subheader(f"Missing keywords for {role}" + (" (from your JD)" if jd.strip() else ""))
    if result["missing_keywords"]:
        st.write(", ".join(f"`{k}`" for k in result["missing_keywords"]))
        st.caption("⚠️ Only add keywords for skills you genuinely have or are learning. "
                   "Interviewers WILL ask about every keyword on your resume.")
    else:
        st.success("All expected keywords present!")
    st.subheader("✅ Matched keywords")
    st.write(", ".join(f"`{k}`" for k in result["matched_keywords"]) or "None")
    if llm.available():
        if st.button("🤖 Get AI rewrite suggestions"):
            with st.spinner("Analyzing..."):
                findings = [m for _, p, m in result["details"] if p <= 0]
                st.markdown(llm.improvement_suggestions(
                    text, role, result["missing_keywords"], findings))
    else:
        st.info("Set LLM_API_KEY (free Gemini key from aistudio.google.com) to unlock "
                "AI line-by-line rewrite suggestions.")

with tab3:
    st.subheader(f"{role} jobs — {city}")
    listings, err = jobs.live_jobs(role, city)
    if listings:
        st.success(f"{len(listings)} live postings (last 30 days) via JSearch API:")
        for j in listings:
            with st.container(border=True):
                st.markdown(f"**{j['title']}** — {j['company']}")
                st.caption(f"{j['location']} · {j['type'] or ''} · posted {j['posted']}")
                if j["apply_link"]:
                    st.link_button("Apply →", j["apply_link"])
    else:
        if err:
            st.info(err)
        st.markdown("**Direct search links (always live, always real):**")
        for l in jobs.search_links(role, city):
            st.link_button(f"Search on {l['site']}", l["url"])
        st.caption("Tip: get a free RAPIDAPI_KEY (JSearch API on rapidapi.com) to see "
                   "listings with apply buttons directly inside this app.")

with tab4:
    st.subheader("Likely interview questions — generated from YOUR resume")
    if llm.available():
        if st.button("🎤 Generate my interview questions"):
            with st.spinner("Reading your resume like an interviewer..."):
                st.markdown(llm.interview_questions(text, role))
    else:
        st.info("Set LLM_API_KEY to generate questions grounded in your actual resume. "
                "Meanwhile, here are standard questions for your role:")
        std = {
            "Data Analyst": ["Explain a dashboard you built and one insight it revealed.",
                             "SQL: difference between WHERE and HAVING? Write a query with GROUP BY.",
                             "How do you handle missing data?",
                             "Explain joins with an example.",
                             "How would you measure if a marketing campaign worked?"],
            "Data Scientist": ["Bias-variance tradeoff?", "Precision vs recall — when does each matter?",
                               "Walk through a project end-to-end.", "How do you prevent overfitting?",
                               "Explain p-value to a non-technical manager."],
            "AI Engineer": ["What is RAG and why use it over fine-tuning?",
                            "How do you reduce hallucinations?", "What is an agent vs a chain?",
                            "Explain embeddings simply.", "What is temperature in LLMs?"],
            "Business Analyst": ["How do you gather requirements?", "Explain a gap analysis you did.",
                                 "SQL basics + Excel lookups.", "How do you handle conflicting stakeholders?",
                                 "What KPIs would you track for an online store?"],
        }
        generic = ["Tell me about yourself and why this role.",
                   "Walk me through your best project in detail.",
                   "What are your strengths and one real weakness?",
                   "Why should we hire you as a fresher?",
                   "Where do you see yourself in 3 years?"]
        for q in std.get(role, generic):
            st.markdown(f"- {q}")
