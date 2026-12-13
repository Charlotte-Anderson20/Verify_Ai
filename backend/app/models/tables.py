import uuid
from datetime import datetime
from sqlalchemy import String, Text, Boolean, DateTime, Float, ForeignKey, Integer, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from pgvector.sqlalchemy import Vector
from app.core.db import Base
from app.core.config import settings
class User(Base):
    __tablename__="users"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    email: Mapped[str]=mapped_column(String(255),unique=True,index=True)
    full_name: Mapped[str]=mapped_column(String(120))
    password_hash: Mapped[str]=mapped_column(Text)
    role: Mapped[str]=mapped_column(String(20),default="user")
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
class Source(Base):
    __tablename__="sources"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    owner_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"))
    title: Mapped[str]=mapped_column(String(255)); source_type: Mapped[str]=mapped_column(String(20))
    source_url: Mapped[str|None]=mapped_column(Text,nullable=True); filename: Mapped[str|None]=mapped_column(String(255),nullable=True)
    mime_type: Mapped[str|None]=mapped_column(String(120),nullable=True); content: Mapped[str]=mapped_column(Text)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
class SourceChunk(Base):
    __tablename__="source_chunks"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    source_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("sources.id",ondelete="CASCADE"),index=True)
    chunk_index: Mapped[int]=mapped_column(Integer); content: Mapped[str]=mapped_column(Text)
    embedding: Mapped[list|None]=mapped_column(Vector(settings.embedding_dimensions),nullable=True)
class Verification(Base):
    __tablename__="verifications"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    owner_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    title: Mapped[str]=mapped_column(String(255)); answer_text: Mapped[str]=mapped_column(Text)
    status: Mapped[str]=mapped_column(String(20),default="processing"); is_saved: Mapped[bool]=mapped_column(Boolean,default=False)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
    updated_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now())
class Claim(Base):
    __tablename__="claims"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    verification_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("verifications.id",ondelete="CASCADE"),index=True)
    claim_text: Mapped[str]=mapped_column(Text); verdict: Mapped[str]=mapped_column(String(24),default="unsupported")
    confidence: Mapped[float]=mapped_column(Float,default=0); explanation: Mapped[str]=mapped_column(Text,default="")
    reviewer_verdict: Mapped[str|None]=mapped_column(String(24),nullable=True); reviewer_note: Mapped[str|None]=mapped_column(Text,nullable=True)
class Evidence(Base):
    __tablename__="evidence"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    claim_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("claims.id",ondelete="CASCADE"),index=True)
    chunk_id: Mapped[uuid.UUID|None]=mapped_column(ForeignKey("source_chunks.id",ondelete="SET NULL"),nullable=True)
    quote: Mapped[str]=mapped_column(Text); source_title: Mapped[str]=mapped_column(Text)
    source_url: Mapped[str|None]=mapped_column(Text,nullable=True); relevance: Mapped[float]=mapped_column(Float,default=0)
class Comment(Base):
    __tablename__="comments"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    verification_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("verifications.id",ondelete="CASCADE"),index=True)
    user_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"))
    body: Mapped[str]=mapped_column(Text); created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
class ReviewAudit(Base):
    __tablename__="review_audit"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    claim_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("claims.id",ondelete="CASCADE")); reviewer_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("users.id"))
    old_verdict: Mapped[str|None]=mapped_column(String(24)); new_verdict: Mapped[str]=mapped_column(String(24)); note: Mapped[str|None]=mapped_column(Text)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
