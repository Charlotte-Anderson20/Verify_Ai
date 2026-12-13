# VerifyAI — Database Structure

VerifyAI uses PostgreSQL with the `pgvector` extension. The schema is defined in `backend/migrations/001_init.sql`. Apply that migration to the target database before starting the application.

## Tables

| Table | Purpose | Important fields |
|---|---|---|
| `users` | Registered users and roles | `id`, `email`, `full_name`, `password_hash`, `role`, `created_at` |
| `sources` | Uploaded documents and ingested URLs | `id`, `owner_id`, `title`, `source_type`, `source_url`, `filename`, `mime_type`, `content` |
| `source_chunks` | Text chunks used for semantic retrieval | `id`, `source_id`, `chunk_index`, `content`, `embedding` |
| `verifications` | Submitted answers and saved report metadata | `id`, `owner_id`, `title`, `answer_text`, `status`, `is_saved`, timestamps |
| `claims` | Individual extracted claims and their verdicts | `id`, `verification_id`, `claim_text`, `verdict`, `confidence`, `explanation`, reviewer fields |
| `evidence` | Retrieved passages linked to claims | `id`, `claim_id`, `chunk_id`, `quote`, `source_title`, `source_url`, `relevance` |
| `comments` | User comments on verification reports | `id`, `verification_id`, `user_id`, `body`, `created_at` |
| `review_audit` | Audit history of reviewer verdict changes | `id`, `claim_id`, `reviewer_id`, `old_verdict`, `new_verdict`, `note`, `created_at` |

## Relationships

- One user can own many sources and verification reports.
- One source can contain many source chunks.
- One verification report can contain many claims and comments.
- One claim can be supported by multiple evidence records.
- Evidence can reference a source chunk; deleting a chunk sets the evidence `chunk_id` to `NULL` so the evidence record itself can remain available.
- Reviewer audit records reference the claim and the reviewer who made the change.

## Simplified relationship diagram

```text
users
 ├──< sources ──< source_chunks ──< evidence >── claims >── verifications >── users
 └──< verifications ──< comments >── users

claims ──< review_audit >── users (reviewer)
```

## Important constraints and implementation notes

- Primary keys are UUIDs.
- User email addresses are unique.
- User roles are restricted to `user` and `reviewer`.
- Source types are restricted to `upload` and `url`.
- `source_chunks.embedding` uses `vector(768)` to match the configured embedding dimension.
- An IVFFlat cosine-distance index is created for vector similarity search.
- User-owned sources and reports are removed when their owning user is deleted (`ON DELETE CASCADE`).
- Passwords are stored as Argon2 hashes, never as plaintext.

## Migration

The canonical schema is `backend/migrations/001_init.sql`. Run it in the Supabase SQL Editor after enabling the `vector` extension. Keep future schema changes in additional numbered SQL migration files rather than editing production tables manually without recording the change.

The backend connects through SQLAlchemy and the psycopg PostgreSQL driver. Prisma is not used.
