"""
ExamAttempt schemas
"""
from datetime import datetime
from uuid import UUID
from typing import Optional
from pydantic import BaseModel

from app.utils.enums import ExamAttemptStatus
from app.schemas.exam import ExamResponse
from app.schemas.question import QuestionResponse, QuestionWithScoreResponse


class ExamAttemptCreate(BaseModel):
    """Schema for creating an exam attempt"""
    exam_id: UUID


class ExamAttemptResponse(BaseModel):
    """Schema for exam attempt response"""
    id: UUID
    exam_id: UUID
    student_id: UUID
    started_at: datetime
    submitted_at: Optional[datetime] = None
    time_remaining: Optional[int] = None
    total_score: Optional[int] = None
    status: ExamAttemptStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ExamAttemptDetailResponse(ExamAttemptResponse):
    """Schema for detailed exam attempt response with exam info"""
    exam: ExamResponse

    class Config:
        from_attributes = True


class ExamAttemptWithQuestionsResponse(ExamAttemptResponse):
    """Schema for exam attempt with questions (for taking exam)"""
    exam: ExamResponse
    questions: list[QuestionWithScoreResponse]

    class Config:
        from_attributes = True


class ExamSubmitResponse(BaseModel):
    """Schema for exam submission response"""
    id: UUID
    status: ExamAttemptStatus
    submitted_at: datetime
    total_score: int
    message: str

