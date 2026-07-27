import os
import json
from google import genai
from google.genai import types

def analyze_resume_with_ai(resume_text):
    """
    Sends the extracted resume text to Gemini API and returns
    structured feedback, strengths, missing keywords, and an ATS score.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return {"error": "GEMINI_API_KEY is not set in environment variables."}

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an expert career coach and ATS (Applicant Tracking System) reviewer.
    Analyze the following resume text and provide structured feedback.

    Resume Text:
    ---
    {resume_text}
    ---

    Respond ONLY with a valid JSON object matching this schema:
    {{
        "ats_score": 85,
        "key_strengths": ["Strength 1", "Strength 2"],
        "areas_for_improvement": ["Area 1", "Area 2"],
        "missing_keywords": ["Keyword 1", "Keyword 2"],
        "summary_feedback": "A concise overview of the candidate."
    }}
    """

    try:

        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            ),
        )

        analysis = json.loads(response.text)

        return analysis

    except Exception as e:

        error = str(e)

        if "RESOURCE_EXHAUSTED" in error:
            return {
                "error": "⚠️ Gemini API rate limit reached. Please wait 30–60 seconds and try again."
            }

        return {
            "error": f"Failed to perform AI analysis: {error}"
        }