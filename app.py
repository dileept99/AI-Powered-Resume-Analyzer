import streamlit as st
from utils import parse_resume, analyze_resume

st.set_page_config(page_title="AI Resume Screener", layout="wide")

st.title("📄 AI-Powered Resume Screening Tool")

jd_text = st.text_area("Paste Job Description here:", height=200)
uploaded_file = st.file_uploader("Upload Resume (PDF/DOCX)", type=["pdf", "docx"])

if uploaded_file and jd_text:
    if st.button("Analyze Resume"):
        with st.spinner("Analyzing resume with Gemini... ⏳"):
            try:
                resume_text = parse_resume(uploaded_file)

                result = analyze_resume(resume_text, jd_text)

                if isinstance(result, dict) and "raw_output" in result:
                    st.warning("⚠️ Could not parse AI response as JSON. Showing raw output:")
                    st.code(result["raw_output"])
                elif isinstance(result, dict):
                    st.subheader("📊 Screening Results")
                    score = int(result.get("score", 0))
                    st.progress(score)
                    st.metric("Match Score", f"{score} / 100")

                    st.subheader("✅ Matched Skills")
                    matched_skills = result.get("matched_skills", [])
                    st.write(", ".join(matched_skills) if matched_skills else "None")

                    st.subheader("❌ Missing Skills")
                    missing_skills = result.get("missing_skills", [])
                    st.write(", ".join(missing_skills) if missing_skills else "None")

                    st.subheader("📋 Summary")
                    st.write(result.get("summary", "No summary returned."))
                else:
                    st.error("Unexpected AI response format.")

            except Exception as e:
                st.error(f"Error: {e}")