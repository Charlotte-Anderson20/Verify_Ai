# VerifyAI — AI and RAG Configuration

VerifyAI uses Google's Gemini API for claim extraction, text embeddings, and evidence-grounded claim assessment. PostgreSQL with pgvector stores source embeddings and supports semantic retrieval.

## 1. Get a Gemini API key

1. Open [Google AI Studio API keys](https://aistudio.google.com/app/apikey).
2. Sign in and create an API key.
3. Keep the key private. Never put it in frontend code, a public repository, screenshots, or client-side environment variables.
4. Add it to `backend/.env` as `GEMINI_API_KEY`.

## 2. Environment settings

```dotenv
GEMINI_API_KEY=YOUR_API_KEY
GEMINI_MODEL=gemini-2.5-flash
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
EMBEDDING_DIMENSIONS=768
```

The model names and quota availability can change. Check Google's current Gemini API model and pricing documentation before deployment: https://ai.google.dev/gemini-api/docs/pricing and https://ai.google.dev/gemini-api/docs/models.

## 3. How the RAG verification flow works

1. A user submits an AI-generated answer and selects or uploads source material.
2. The backend asks Gemini to extract individual factual claims from the answer.
3. Source text is split into smaller chunks.
4. The backend creates embeddings for those chunks and stores them in PostgreSQL's `source_chunks.embedding` vector column.
5. For each claim, the backend embeds the claim and retrieves relevant chunks using vector similarity search.
6. Gemini assesses the claim against the retrieved passages and returns a structured verdict, explanation, and confidence estimate.
7. The backend stores claims and their evidence mappings, so the report can be revisited later.

The important RAG property is that evidence retrieval happens before the assessment call. The system should not treat a model's general knowledge as source evidence.

## 4. Verdict meanings

- `supported`: retrieved evidence supports the claim.
- `partially_supported`: evidence supports only part of the claim or requires qualification.
- `unsupported`: the retrieved sources do not provide enough support for the claim.
- `contradicted`: retrieved evidence conflicts with the claim.

An unsupported claim is not automatically false. A contradiction warning should be based on evidence that actually conflicts with the claim.

## 5. Confidence and limitations

The confidence value is a model-estimated score, not a statistically calibrated probability. It should be interpreted alongside the quoted evidence and source quality. Retrieval can miss relevant information, sources can be outdated or incorrect, and a model can misread evidence. Users and reviewers should inspect citations before relying on a verdict.

## 6. Free-tier considerations

Google may offer no-cost usage for selected models, but eligibility, request limits, quotas, model availability, and data-use terms vary and can change. Check the current official pricing and terms. Do not assume unlimited free API access. For testing, use short answers and a small number of source documents to reduce token and embedding usage.

## 7. Security

- Store `GEMINI_API_KEY` only in the backend environment.
- Do not expose it through `NEXT_PUBLIC_*` variables.
- Do not commit `.env` files.
- Avoid submitting confidential or personal documents unless you have permission and have reviewed Google's current data-use terms.
