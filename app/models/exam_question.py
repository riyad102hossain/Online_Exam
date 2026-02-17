"""
ExamQuestion model (Many-to-Many relationship between Exam and Question)
"""
from sqlalchemy import Integer, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.exam import Exam
    from app.models.question import Question


class ExamQuestion(BaseModel):
    """ExamQuestion model - represents questions in an exam"""
    
    __tablename__ = "exam_questions"
    
    exam_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("exams.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    question_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Order of question in exam"
    )
    
    question_score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Score for this question (can override question's max_score)"
    )
    
    # Relationships
    exam: Mapped["Exam"] = relationship(
        "Exam",
        back_populates="exam_questions"
    )
    
    question: Mapped["Question"] = relationship(
        "Question",
        back_populates="exam_questions"
    )
    
    # Constraints
    __table_args__ = (
        UniqueConstraint("exam_id", "question_id", name="uq_exam_question"),
        UniqueConstraint("exam_id", "order", name="uq_exam_order"),
    )
    
    def __repr__(self) -> str:
        return f"<ExamQuestion exam={self.exam_id} question={self.question_id} order={self.order}>"

