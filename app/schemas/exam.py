"""
Exam schemas
"""
from datetime import datetime
from uuid import UUID
from typing import Optional
from pydantic import BaseModel, Field, field_validator

from app.schemas.question import QuestionResponse


class ExamBase(BaseModel):
    """Base exam schema"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    duration: int = Field(..., ge=1, description="Duration in minutes")
    
    @field_validator("end_time")
    @classmethod
    def validate_end_time(cls, v: datetime, info) -> datetime:
        start_time = info.data.get("start_time")
        if start_time and v <= start_time:
            raise ValueError("end_time must be after start_time")
        return v


class ExamCreate(ExamBase):
    """Schema for creating an exam"""
    pass


class ExamUpdate(BaseModel):
    """Schema for updating an exam"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration: Optional[int] = Field(None, ge=1)
    is_published: Optional[bool] = None


class ExamQuestionAdd(BaseModel):
    """Schema for adding a question to an exam"""
    question_id: UUID
    order: int = Field(..., ge=1)
    question_score: int = Field(..., ge=1)


class ExamQuestionResponse(BaseModel):
    """Schema for exam question response"""
    id: UUID
    question_id: UUID
    order: int
    question_score: int
    question: QuestionResponse

    class Config:
        from_attributes = True


class ExamResponse(ExamBase):
    """Schema for exam response"""
    id: UUID
    is_published: bool
    created_by: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ExamDetailResponse(ExamResponse):
    """Schema for detailed exam response with questions"""
    exam_questions: list[ExamQuestionResponse]

    class Config:
        from_attributes = True


class ExamListResponse(BaseModel):
    """Schema for paginated exam list"""
    items: list[ExamResponse]
    total: int
    page: int
    page_size: int
    pages: int


class ExamPublishResponse(BaseModel):
    """Schema for exam publish response"""
    id: UUID
    is_published: bool
    message: str

