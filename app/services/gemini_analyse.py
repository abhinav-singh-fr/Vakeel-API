import json
import time
from app.config import GEMINI_API_KEY
from app.services.prompt import CONTRACT_ANALYSIS_PROMPT
from app.models import AnalysisResult, ClauseAnalysis, RiskFlag

from google import genai

client = genai.Client()

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"


async def contract_analysis(contract_id: str, text_content: str):
    """
    Analyze a contract using Gemini. This is a placeholder for the actual analysis logic.
    """
    prompt = CONTRACT_ANALYSIS_PROMPT.format(contract_text=text_content[:15000])

    interaction = client.interactions.create(
        model="gemini-3.6-flash",
        input=prompt,
    )

    raw_text = interaction.output_text

    raw_text = raw_text.strip()
    if raw_text.startswith("```json"):
        raw_text = raw_text[7:]
    if raw_text.startswith("```"):
        raw_text = raw_text[3:]
    if raw_text.endswith("```"):
        raw_text = raw_text[:-3]
    raw_text = raw_text.strip()

    # Ensure we have a response
    if not raw_text:
        raise ValueError("Gemini returned an empty response")

    # Parse JSON safely
    try:
        analysis_data = json.loads(raw_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse Gemini response as JSON: {e}")

    key_clauses = [
        ClauseAnalysis(**clause)
        for clause in analysis_data.get("key_clauses", [])
    ]

    risk_flags = [
        RiskFlag(**risk)
        for risk in analysis_data.get("risk_flags", [])
    ]

    result = AnalysisResult(
        contract_id=contract_id,
        summary=analysis_data.get("summary", ""),
        contract_type=analysis_data.get("contract_type", "Unknown"),
        key_clauses=key_clauses,
        risk_flags=risk_flags,
        overall_risk_level=analysis_data.get("overall_risk_level", "low"),
        recommendations=analysis_data.get("recommendations", [])
    )

    return result

