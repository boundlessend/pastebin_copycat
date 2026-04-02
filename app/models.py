from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional  # ← ADD THIS
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Snippet(Base):
    __tablename__ = "snippets"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )  # ← FIXED
    language: Mapped[Optional[str]] = mapped_column(  # ← FIXED
        String(50), nullable=True, index=True
    )
    is_public: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(  # ← FIXED
        DateTime(timezone=True),
        nullable=True,
        index=True,
    )
