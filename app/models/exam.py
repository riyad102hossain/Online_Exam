"""
Exam model
"""
from datetime import datetime
from sqlalchemy import String, Integer, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING, Optional

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.exam_question import ExamQuestion
    from app.models.exam_attempt import ExamAttempt


class Exam(BaseModel):
    """Exam model"""
    
    __tablename__ = "exams"
    
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    
    start_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    
    end_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    
    duration: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Duration in minutes"
    )
    
    is_published: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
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
        back_populates="created_exams"
    )
    
    exam_questions: Mapped[list["ExamQuestion"]] = relationship(
        "ExamQuestion",
        back_populates="exam",
        cascade="all, delete-orphan",
        order_by="ExamQuestion.order"
    )
    
    exam_attempts: Mapped[list["ExamAttempt"]] = relationship(
        "ExamAttempt",
        back_populates="exam",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Exam {self.title} ({'Published' if self.is_published else 'Draft'})>"

