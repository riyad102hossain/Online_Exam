"""
ExamAttempt model
"""
from datetime import datetime
from sqlalchemy import Integer, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING, Optional

from app.models.base import BaseModel
from app.utils.enums import ExamAttemptStatus

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.exam import Exam
    from app.models.answer import Answer


class ExamAttempt(BaseModel):
    """ExamAttempt model - represents a student's attempt at an exam"""
    
    __tablename__ = "exam_attempts"
    
    exam_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("exams.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    student_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    
    submitted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    
    time_remaining: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Time remaining in seconds (for resume functionality)"
    )
    
    total_score: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Total score calculated after submission"
    )
    
    status: Mapped[ExamAttemptStatus] = mapped_column(
        SQLEnum(ExamAttemptStatus, name="exam_attempt_status"),
        nullable=False,
        default=ExamAttemptStatus.IN_PROGRESS
    )
    
    # Relationships
    exam: Mapped["Exam"] = relationship(
        "Exam",
        back_populates="exam_attempts"
    )
    
    student: Mapped["User"] = relationship(
        "User",
        back_populates="exam_attempts"
    )
    
    answers: Mapped[list["Answer"]] = relationship(
        "Answer",
        back_populates="exam_attempt",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<ExamAttempt exam={self.exam_id} student={self.student_id} status={self.status}>"

