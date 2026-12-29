"""Saved data. Table names differ from the earlier AccentVerse version on purpose, so an old
database file can stay in place without clashing with these columns."""

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Learner(Base):
    __tablename__ = "learners"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    base_language: Mapped[str] = mapped_column(String(10))
    target_language: Mapped[str] = mapped_column(String(10))
    level: Mapped[str] = mapped_column(String(20), default="beginner")
    goal: Mapped[str] = mapped_column(String(300), default="")
    daily_goal: Mapped[int] = mapped_column(Integer, default=3)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class LearnerCode(Base):
    """A private code that opens a learner's progress on another device."""

    __tablename__ = "learner_codes"
    learner_id: Mapped[int] = mapped_column(ForeignKey("learners.id"), primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, index=True)


class Activity(Base):
    """One finished piece of practice. Every progress number is computed from these rows."""

    __tablename__ = "activities"
    id: Mapped[int] = mapped_column(primary_key=True)
    learner_id: Mapped[int] = mapped_column(ForeignKey("learners.id"), index=True)
    language: Mapped[str] = mapped_column(String(10))
    kind: Mapped[str] = mapped_column(String(20))  # one of ACTIVITY_KINDS in path.py
    ref: Mapped[str] = mapped_column(String(100), default="")
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)  # percent
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class PartnerChat(Base):
    __tablename__ = "partner_chats"
    id: Mapped[int] = mapped_column(primary_key=True)
    learner_id: Mapped[int] = mapped_column(ForeignKey("learners.id"), index=True)
    language: Mapped[str] = mapped_column(String(10))
    scenario: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    turns: Mapped[list["PartnerTurn"]] = relationship(
        back_populates="chat", cascade="all, delete-orphan", order_by="PartnerTurn.id")


class PartnerTurn(Base):
    __tablename__ = "partner_turns"
    id: Mapped[int] = mapped_column(primary_key=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("partner_chats.id"), index=True)
    role: Mapped[str] = mapped_column(String(10))
    text: Mapped[str] = mapped_column(Text)
    chat: Mapped["PartnerChat"] = relationship(back_populates="turns")


class ItemMemory(Base):
    """How well a learner knows one word or phrase, and when to ask about it again."""

    __tablename__ = "item_memory"
    __table_args__ = (UniqueConstraint("learner_id", "language", "phrase_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    learner_id: Mapped[int] = mapped_column(ForeignKey("learners.id"), index=True)
    language: Mapped[str] = mapped_column(String(10))
    phrase_id: Mapped[str] = mapped_column(String(50))
    box: Mapped[int] = mapped_column(Integer, default=0)
    due_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
