"""
Question schemas
"""
from datetime import datetime
from uuid import UUID
from typing import Optional, Any
from pydantic import BaseModel, Field, field_validator

from app.utils.enums import QuestionType
from app.utils.validators import validate_options, validate_correct_answers, parse_tags


class QuestionBase(BaseModel):
    """Base question schema"""
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    complexity: str = Field(..., min_length=1, max_length=100)
    type: QuestionType
    options: Optional[list[str]] = None
    correct_answers: Optional[str | list[str]] = None
    max_score: int = Field(default=1, ge=1)
    tags: Optional[list[str]] = None


class QuestionCreate(QuestionBase):
    """Schema for creating a question"""
    
    @field_validator("options")
    @classmethod
    def validate_options(cls, v: Any, info) -> list | None:
        question_type = info.data.get("type")
        if question_type:
            return validate_options(v, question_type.value)
        return v
    
    @field_validator("correct_answers")
    @classmethod
    def validate_correct_answers(cls, v: Any, info) -> Any:
        question_type = info.data.get("type")
        if question_type:
            return validate_correct_answers(v, question_type.value)
        return v


class QuestionUpdate(BaseModel):
    """Schema for updating a question"""
    title: Optional[str] = Field(None, min_length=1)
    description: Optional[str] = None
    complexity: Optional[str] = Field(None, min_length=1, max_length=100)
    type: Optional[QuestionType] = None
    options: Optional[list[str]] = None
    correct_answers: Optional[str | list[str]] = None
    max_score: Optional[int] = Field(None, ge=1)
    tags: Optional[list[str]] = None


class QuestionResponse(QuestionBase):
    """Schema for question response (without correct answers for students)"""
    id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class QuestionDetailResponse(QuestionResponse):
    """Schema for question detail response (with correct answers for admins)"""
    pass


class QuestionListResponse(BaseModel):
    """Schema for paginated question list"""
    items: list[QuestionResponse]
    total: int
    page: int
    page_size: int
    pages: int


class ExcelImportPreview(BaseModel):
    """Schema for Excel import preview"""
    valid_questions: list[QuestionCreate]
    errors: list[dict[str, Any]]
    total_rows: int
    valid_count: int
    error_count: int


class ExcelImportResult(BaseModel):
    """Schema for Excel import result"""
    success: bool
    imported_count: int
    errors: list[dict[str, Any]]


class QuestionWithScoreResponse(QuestionResponse):
    """Schema for question with exam-specific score"""
    question_score: int = Field(..., description="Score for this question in the exam")

