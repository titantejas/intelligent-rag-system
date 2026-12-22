
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    BigInteger,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Document(Base):
    __tablename__ = "documents"

    # Keep the existing UUID-style document ID
    id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
        index=True,
    )

    # Owner of this PDF
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    file_path: Mapped[str] = mapped_column(
        String(1000),
        nullable=False,
    )

    file_size_bytes: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
    )

    page_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    total_characters: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    chunk_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    vector_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    extraction_mode: Mapped[str] = mapped_column(
        String(20),
        default="text",
    )

    ocr_page_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    text_page_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="processed",
    )

    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relationship to the user
    owner: Mapped["User"] = relationship(
        "User",
        back_populates="documents",
    )
