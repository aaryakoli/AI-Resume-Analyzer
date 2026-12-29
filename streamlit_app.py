import io, json, re
from datetime import datetime
from typing import Any

import streamlit as st
from pypdf import PdfReader
from groq import Groq

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")

st.markdown("""
<style>
.block-container{padding-top:2rem;max-width:1180px}
.hero{padding:1.5rem 1.7rem;border-radius:18px;background:linear-gradient(120deg,#14213d,#284b75);color:white;margin-bottom:1.2rem}
.hero h1{color:white;margin:0}.hero p{color:#e5edf8;margin:.4rem 0 0}
.metric-card{padding:1rem;border:1px solid rgba(128,128,128,.25);border-radius:14px}
.small-muted{color:gray;font-size:.9rem}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>📄 AI Resume Analyzer</h1><p>Understand your resume, discover skill gaps, and prepare for your next opportunity.</p></div>', unsafe_allow_html=True)

with st.sidebar:
    st.title("⚙️ Settings")
    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        secret_key = ""
    api_key = st.text_input("Groq API key", value=secret_key, type="password", help="Stored only for this session when entered here. For deployment, add it to Streamlit Secrets.")
    model = st.text_input("Groq model", value="llama-3.3-70b-versatile")
    st.divider()
    st.caption("Privacy: your PDF text is sent to Groq only when you click an analysis button. This app does not save resumes to a database.")


def extract_pdf(upload) -> str:
    reader = PdfReader(io.BytesIO(upload.getvalue()))
    if reader.is_encrypted:
        raise ValueError("This PDF is password-protected. Please upload an unlocked PDF.")
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    text = "\n".join(pages).strip()
    if len(text) < 80:
        raise ValueError("Not enough selectable text was found. This may be a scanned PDF; please upload a text-based PDF.")
    return text[:45000]


def groq_json(prompt: str) -> dict[str, Any]:
    if not api_key:
        raise ValueError("Add your Groq API key in the left sidebar first.")
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are an experienced resume reviewer and career coach. Be evidence-based, constructive, and never invent facts. Return valid JSON only, without markdown fences."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    raw = response.choices[0].message.content or "{}"
    return json.loads(raw)


def as_list(value):
    return value if isinstance(value, list) else []


def show_list(items, empty="No information returned."):
    if not items:
        st.caption(empty)
    for item in items:
        if isinstance(item, dict):
            title = item.get("title") or item.get("name") or item.get("skill") or "Item"
            detail = item.get("details") or item.get("description") or item.get("evidence") or ""
            st.markdown(f"**{title}**" + (f" — {detail}" if detail else ""))
        else:
            st.markdown(f"- {item}")

uploaded = st.file_uploader("Upload your resume (PDF, max 10 MB)", type=["pdf"], help="Use a text-based PDF. Scanned image-only PDFs are not supported by this version.")
job_description = st.text_area("Paste a job description (optional)", height=180, placeholder="Paste the job description here to compare it with your resume...")

if uploaded:
    if uploaded.size > 10 * 1024 * 1024:
        st.error("The file is larger than 10 MB. Please upload a smaller PDF.")
    else:
        st.success(f"Ready: {uploaded.name} · {uploaded.size / 1024:.0f} KB")

col1, col2 = st.columns(2)
with col1:
    analyze_clicked = st.button("✨ Analyze resume", type="primary", use_container_width=True, disabled=uploaded is None)
with col2:
    compare_clicked = st.button("🎯 Analyze job match", use_container_width=True, disabled=uploaded is None or not job_description.strip())

if analyze_clicked or compare_clicked:
    try:
        resume_text = extract_pdf(uploaded)
        st.session_state["resume_text"] = resume_text
        st.session_state["resume_filename"] = uploaded.name
        if analyze_clicked:
            prompt = f'''Analyze this resume. Use only information present in the resume. Return JSON with this exact structure:
{{"candidate_name":"string or Not specified","professional_summary":"2-4 sentence assessment","overall_score":0,"score_explanation":"short explanation that this is an indicative AI assessment, not an ATS score","skills":{{"technical":["..."],"soft":["..."]}},"education":[{{"qualification":"...","institution":"...","year":"..."}}],"experience":[{{"role":"...","organization":"...","duration":"...","highlights":["..."]}}],"projects":[{{"name":"...","description":"...","technologies":["..."]}}],"certifications":["..."],"strengths":["..."],"improvements":[{{"area":"...","recommendation":"..."}}],"missing_information":["..."]}}
Score must be an integer from 0 to 100 and must reflect clarity, relevance, evidence, structure and completeness. Do not penalize a fresher for not having employment experience. Use empty arrays for absent sections. Resume text:\n{resume_text}'''
            with st.spinner("Reading your resume and generating feedback..."):
                st.session_state["analysis"] = groq_json(prompt)
            st.session_state.pop("job_match", None)
        if compare_clicked:
            prompt = f'''Compare this resume against the job description. Do not invent experience or skills. Return JSON:
{{"match_score":0,"summary":"...","matching_skills":["..."],"missing_or_unclear_skills":["..."],"relevant_evidence":["..."],"recommended_actions":["..."],"keywords_to_consider":["..."]}}
Score must be integer 0-100 and indicative only, not an employer ATS result.
RESUME:\n{resume_text}\n\nJOB DESCRIPTION:\n{job_description[:18000]}'''
            with st.spinner("Comparing resume with the job description..."):
                st.session_state["job_match"] = groq_json(prompt)
    except Exception as exc:
        st.error(f"Analysis could not be completed: {exc}")
        st.info("Check your Groq API key, model access and internet connection. If the PDF is scanned, upload a text-based PDF.")

analysis = st.session_state.get("analysis")
match = st.session_state.get("job_match")
if analysis:
    st.divider()
    st.subheader("📊 Resume analysis")
    score = max(0, min(100, int(analysis.get("overall_score", 0) or 0)))
    m1, m2, m3 = st.columns(3)
    m1.metric("Indicative resume score", f"{score}/100")
    m2.metric("Technical skills", len(as_list((analysis.get("skills") or {}).get("technical"))))
    m3.metric("Projects", len(as_list(analysis.get("projects"))))
    st.progress(score / 100)
    st.caption(analysis.get("score_explanation", "AI-generated guidance only; not an actual ATS score."))
    st.markdown(f"### {analysis.get('candidate_name', 'Candidate')}")
    st.write(analysis.get("professional_summary", ""))
    tabs = st.tabs(["Skills", "Education & Experience", "Projects", "Feedback"])
    with tabs[0]:
        skills = analysis.get("skills") or {}
        a,b = st.columns(2)
        with a: st.markdown("**Technical skills**"); show_list(as_list(skills.get("technical")))
        with b: st.markdown("**Soft skills**"); show_list(as_list(skills.get("soft")))
        st.markdown("**Certifications**"); show_list(as_list(analysis.get("certifications")))
    with tabs[1]:
        st.markdown("**Education**"); show_list(as_list(analysis.get("education")))
        st.markdown("**Experience**"); show_list(as_list(analysis.get("experience")))
    with tabs[2]:
        show_list(as_list(analysis.get("projects")))
    with tabs[3]:
        st.markdown("**Strengths**"); show_list(as_list(analysis.get("strengths")))
        st.markdown("**Improvements**"); show_list(as_list(analysis.get("improvements")))
        st.markdown("**Information not found**"); show_list(as_list(analysis.get("missing_information")))

    report = {"generated_at": datetime.now().isoformat(timespec="seconds"), "filename": st.session_state.get("resume_filename"), "analysis": analysis}
    st.download_button("⬇️ Download resume analysis (JSON)", json.dumps(report, indent=2, ensure_ascii=False), file_name="resume_analysis.json", mime="application/json")

if match:
    st.divider()
    st.subheader("🎯 Job description match")
    score = max(0, min(100, int(match.get("match_score", 0) or 0)))
    st.metric("Indicative match score", f"{score}/100")
    st.progress(score / 100)
    st.write(match.get("summary", ""))
    c1,c2 = st.columns(2)
    with c1: st.markdown("**Matching skills**"); show_list(as_list(match.get("matching_skills")))
    with c2: st.markdown("**Missing or unclear skills**"); show_list(as_list(match.get("missing_or_unclear_skills")))
    st.markdown("**Evidence in your resume**"); show_list(as_list(match.get("relevant_evidence")))
    st.markdown("**Recommended actions**"); show_list(as_list(match.get("recommended_actions")))
    st.markdown("**Keywords to consider (only if accurate)**"); show_list(as_list(match.get("keywords_to_consider")))
    st.download_button("⬇️ Download job match (JSON)", json.dumps(match, indent=2, ensure_ascii=False), file_name="job_match_analysis.json", mime="application/json")

st.divider()
st.caption("AI-generated career guidance can be inaccurate. Verify extracted details and never add skills or experience you do not have. Your resume is processed by Groq when you request analysis; avoid uploading highly sensitive personal information.")
