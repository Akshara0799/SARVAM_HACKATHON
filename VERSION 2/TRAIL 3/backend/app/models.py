"""Saved data. The users, conversations and messages tables match the first AccentVerse version,
so an existing database file keeps working. Practice results live in a new table."""

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    target_role: Mapped[str] = mapped_column(String(200))  # why they are practising English
    daily_minutes: Mapped[int] = mapped_column(Integer, default=10)
    language: Mapped[str] = mapped_column(String(20), default="en-IN")  # used to explain corrections
    experience_level: Mapped[str] = mapped_column(String(50), default="beginner")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class Conversation(Base):
    __tablename__ = "conversations"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(300))  # the scenario id
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    messages: Mapped[list["Message"]] = relationship(
        back_populates="conversation", cascade="all, delete-orphan", order_by="Message.id")


class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id"))
    role: Mapped[str] = mapped_column(String(20))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    conversation: Mapped["Conversation"] = relationship(back_populates="messages")


class PracticeActivity(Base):
    """One finished piece of practice. Every number on the progress page comes from these rows."""

    __tablename__ = "practice_activities"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    kind: Mapped[str] = mapped_column(String(20))  # conversation, speaking or listening
    ref: Mapped[str] = mapped_column(String(100), default="")
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)  # percent
    words: Mapped[int] = mapped_column(Integer, default=0)  # words the learner said or wrote
    seconds: Mapped[int] = mapped_column(Integer, default=0)  # recorded speech only
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
