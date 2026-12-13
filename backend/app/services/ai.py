
import json

from google import genai
from google.genai import types

from app.core.config import settings


class AIUnavailable(RuntimeError):
    pass


# Keep one Gemini client alive for the application.
_gemini_client = None


def client():
    global _gemini_client

    if not settings.gemini_api_key:
        raise AIUnavailable(
            "Gemini is not configured. Add GEMINI_API_KEY to backend/.env."
        )

    if _gemini_client is None:
        _gemini_client = genai.Client(
            api_key=settings.gemini_api_key
        )

    return _gemini_client


def generate_json(prompt: str):
    response = client().models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1,
        ),
    )

    if not response.text:
        raise AIUnavailable("Gemini returned an empty response.")

    return json.loads(response.text)


def extract_claims(answer: str) -> list[str]:
    data = generate_json(
        'Extract independently verifiable factual claims from the answer. '
        'Return JSON {"claims":["..."]}. '
        'Ignore opinions and instructions. Keep each claim concise. '
        "Answer:\n" + answer
    )

    claims = data.get("claims", [])

    return [
        str(x)[:1200]
        for x in claims[:40]
        if isinstance(x, str) and len(x.strip()) > 8
    ]


def embed(text: str) -> list[float]:
    result = client().models.embed_content(
        model=settings.gemini_embedding_model,
        contents=text,
        config=types.EmbedContentConfig(
            output_dimensionality=settings.embedding_dimensions
        ),
    )

    if not result.embeddings:
        raise AIUnavailable("Gemini returned no embeddings.")

    return result.embeddings[0].values


def assess(claim: str, evidence: list[dict]) -> dict:
    context = "\n\n".join(
        f"[{i + 1}] {e['content']} (source: {e['title']})"
        for i, e in enumerate(evidence)
    ) or "No retrieved evidence."

    prompt = f"""Assess this factual claim ONLY against the supplied evidence.
Do not use prior knowledge.

Return JSON with keys:
verdict (supported|partially_supported|unsupported|contradicted),
confidence (number 0..1),
explanation (short string),
evidence_indices (array of 1-based indices).

A contradiction requires evidence that directly conflicts.
No relevant evidence means unsupported with low confidence.

CLAIM: {claim}

EVIDENCE:
{context}
"""

    data = generate_json(prompt)

    allowed = {
        "supported",
        "partially_supported",
        "unsupported",
        "contradicted",
    }

    verdict = data.get("verdict", "unsupported")

    if verdict not in allowed:
        verdict = "unsupported"

    try:
        confidence = max(
            0,
            min(1, float(data.get("confidence", 0))),
        )
    except (ValueError, TypeError):
        confidence = 0

    indices = [
        i
        for i in data.get("evidence_indices", [])
        if isinstance(i, int) and 1 <= i <= len(evidence)
    ]

    return {
        "verdict": verdict,
        "confidence": confidence,
        "explanation": str(data.get("explanation", ""))[:3000],
        "evidence_indices": indices,
    }
