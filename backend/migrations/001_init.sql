CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS users (
 id UUID PRIMARY KEY, email VARCHAR(255) UNIQUE NOT NULL, full_name VARCHAR(120) NOT NULL,
 password_hash TEXT NOT NULL, role VARCHAR(20) NOT NULL DEFAULT 'user' CHECK (role IN ('user','reviewer')),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS sources (
 id UUID PRIMARY KEY, owner_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 title VARCHAR(255) NOT NULL, source_type VARCHAR(20) NOT NULL CHECK (source_type IN ('upload','url')),
 source_url TEXT, filename VARCHAR(255), mime_type VARCHAR(120), content TEXT NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS source_chunks (
 id UUID PRIMARY KEY, source_id UUID NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
 chunk_index INTEGER NOT NULL, content TEXT NOT NULL, embedding vector(768),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS source_chunks_embedding_idx ON source_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
CREATE TABLE IF NOT EXISTS verifications (
 id UUID PRIMARY KEY, owner_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 title VARCHAR(255) NOT NULL, answer_text TEXT NOT NULL, status VARCHAR(20) NOT NULL DEFAULT 'processing',
 is_saved BOOLEAN NOT NULL DEFAULT false, created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS claims (
 id UUID PRIMARY KEY, verification_id UUID NOT NULL REFERENCES verifications(id) ON DELETE CASCADE,
 claim_text TEXT NOT NULL, verdict VARCHAR(24) NOT NULL DEFAULT 'unsupported', confidence DOUBLE PRECISION NOT NULL DEFAULT 0,
 explanation TEXT NOT NULL DEFAULT '', reviewer_verdict VARCHAR(24), reviewer_note TEXT,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS evidence (
 id UUID PRIMARY KEY, claim_id UUID NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
 chunk_id UUID REFERENCES source_chunks(id) ON DELETE SET NULL, quote TEXT NOT NULL,
 source_title TEXT NOT NULL, source_url TEXT, relevance DOUBLE PRECISION NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS comments (
 id UUID PRIMARY KEY, verification_id UUID NOT NULL REFERENCES verifications(id) ON DELETE CASCADE,
 user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE, body TEXT NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS review_audit (
 id UUID PRIMARY KEY, claim_id UUID NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
 reviewer_id UUID NOT NULL REFERENCES users(id), old_verdict VARCHAR(24), new_verdict VARCHAR(24) NOT NULL,
 note TEXT, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
