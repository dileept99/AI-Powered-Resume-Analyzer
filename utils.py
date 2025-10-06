import pdfplumber
import docx
import os
import re
import json
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("⚠️ GEMINI_API_KEY not found in .env file.")

genai.configure(api_key=API_KEY)

def parse_resume(file):
    """
    Extract text from PDF or DOCX file.
    """
    text = ""
    if file.name.endswith(".pdf"):
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    elif file.name.endswith(".docx"):
        doc = docx.Document(file)
        for para in doc.paragraphs:
            text += para.text + "\n"
    else:
        raise ValueError("Unsupported file format. Please upload PDF or DOCX.")
    return text.strip()

def analyze_resume(resume_text, jd_text):
    """
    Send resume + JD to Gemini 2.5 and return structured JSON as dict.
    If parsing fails, return {'raw_output': <string>}.
    """
    prompt = f"""
You are an AI resume screening assistant.

Job Description:
{jd_text}

Candidate Resume:
{resume_text}

Task:
- Compare resume with JD.
- Return ONLY valid JSON with fields:
{{
  "score": "0-100",
  "matched_skills": [list of skills],
  "missing_skills": [list of skills],
  "summary": "short paragraph summary of fit"
}}
"""

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    text = response.text.strip()

    # Extract JSON even if AI adds extra text/markdown
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        text = match.group(0)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Fallback: return raw text if JSON parsing fails
        return {"raw_output": text}