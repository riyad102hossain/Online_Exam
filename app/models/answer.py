"""
Answer model
"""
from datetime import datetime
from sqlalchemy import Integer, DateTime, ForeignKey, Boolean, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING, Optional

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.exam_attempt import ExamAttempt
    from app.models.question import Question
    from app.models.user import User


class Answer(BaseModel):
    """Answer model - stores student answers"""
    
    __tablename__ = "answers"
    
    attempt_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("exam_attempts.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    question_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # JSONB field to store answer (flexible for all types)
    # - single_choice: string
    # - multi_choice: array of strings
    # - text: string
    # - image_upload: file path string
    answer_value: Mapped[Optional[dict | list | str]] = mapped_column(
        JSONB,
        nullable=True
    )
    
    is_correct: Mapped[Optional[bool]] = mapped_column(
        Boolean,
        nullable=True,
        comment="Null for text/image questions before manual grading"
    )
    
    score: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Score awarded for this answer"
    )
    
    graded_by: Mapped[Optional[UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="Admin who manually graded (for text/image questions)"
    )
    
    answered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    
    # Relationships
    exam_attempt: Mapped["ExamAttempt"] = relationship(
        "ExamAttempt",
        back_populates="answers"
    )
    
    question: Mapped["Question"] = relationship(
        "Question"
    )
    
    # Constraints - one answer per question per attempt
    __table_args__ = (
        UniqueConstraint("attempt_id", "question_id", name="uq_attempt_question"),
    )
    
    def __repr__(self) -> str:
        return f"<Answer attempt={self.attempt_id} question={self.question_id} score={self.score}>"

