"""
Answer schemas
"""
from datetime import datetime
from uuid import UUID
from typing import Optional, Any
from pydantic import BaseModel


class AnswerBase(BaseModel):
    """Base answer schema"""
    answer_value: Optional[str | list[str] | dict] = None


class AnswerCreate(AnswerBase):
    """Schema for creating/updating an answer"""
    question_id: UUID


class AnswerUpdate(AnswerBase):
    """Schema for updating an answer"""
    pass


class AnswerResponse(BaseModel):
    """Schema for answer response"""
    id: UUID
    attempt_id: UUID
    question_id: UUID
    answer_value: Optional[str | list[str] | dict] = None
    is_correct: Optional[bool] = None
    score: Optional[int] = None
    answered_at: datetime
    question: Optional[dict] = None  # Include question details for grading

    class Config:
        from_attributes = True


class AnswerGradeRequest(BaseModel):
    """Schema for manual grading request"""
    score: int
    is_correct: bool


class AnswerGradeResponse(BaseModel):
    """Schema for answer grading response"""
    id: UUID
    score: int
    is_correct: bool
    graded_by: UUID
    message: str

