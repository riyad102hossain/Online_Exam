"""
Question model
"""
from sqlalchemy import String, Integer, Text, Enum as SQLEnum, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING, Optional

from app.models.base import BaseModel
from app.utils.enums import QuestionType

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.exam_question import ExamQuestion


class Question(BaseModel):
    """Question model for question bank"""
    
    __tablename__ = "questions"
    
    title: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    
    complexity: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True
    )
    
    type: Mapped[QuestionType] = mapped_column(
        SQLEnum(QuestionType, name="question_type"),
        nullable=False,
        index=True
    )
    
    # JSON field for options (for choice questions)
    options: Mapped[Optional[list]] = mapped_column(
        JSONB,
        nullable=True
    )
    
    # JSON field for correct answers (can be string or array)
    correct_answers: Mapped[Optional[dict | list | str]] = mapped_column(
        JSONB,
        nullable=True
    )
    
    max_score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1
    )
    
    tags: Mapped[Optional[list[str]]] = mapped_column(
        ARRAY(String),
        nullable=True
    )
    
    # Foreign key
    created_by: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    
    # Relationships
    creator: Mapped["User"] = relationship(
        "User",
        back_populates="created_questions"
    )
    
    exam_questions: Mapped[list["ExamQuestion"]] = relationship(
        "ExamQuestion",
        back_populates="question",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Question {self.title[:50]} ({self.type})>"

