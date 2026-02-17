"""
User model
"""
from sqlalchemy import String, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

from app.models.base import BaseModel
from app.utils.enums import UserRole

if TYPE_CHECKING:
    from app.models.question import Question
    from app.models.exam import Exam
    from app.models.exam_attempt import ExamAttempt


class User(BaseModel):
    """User model for both admin and student"""
    
    __tablename__ = "users"
    
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )
    
    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    
    full_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    
    role: Mapped[UserRole] = mapped_column(
        SQLEnum(UserRole, name="user_role"),
        nullable=False,
        default=UserRole.STUDENT
    )
    
    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False
    )
    
    # Relationships
    created_questions: Mapped[list["Question"]] = relationship(
        "Question",
        back_populates="creator",
        cascade="all, delete-orphan"
    )
    
    created_exams: Mapped[list["Exam"]] = relationship(
        "Exam",
        back_populates="creator",
        cascade="all, delete-orphan"
    )
    
    exam_attempts: Mapped[list["ExamAttempt"]] = relationship(
        "ExamAttempt",
        back_populates="student",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<User {self.email} ({self.role})>"

