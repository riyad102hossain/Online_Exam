"""
Answer endpoints (for auto-save functionality)
"""
from typing import Annotated
from uuid import UUID
from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.answer import AnswerUpdate, AnswerResponse
from app.crud.exam_attempt import exam_attempt_crud
from app.crud.answer import answer_crud
from app.core.dependencies import CurrentStudent
from app.core.exceptions import NotFoundException, ForbiddenException, BadRequestException
from app.utils.enums import ExamAttemptStatus


router = APIRouter(prefix="/answers", tags=["Answers"])


@router.put("/attempts/{attempt_id}/questions/{question_id}", response_model=AnswerResponse)
async def save_answer(
    attempt_id: UUID,
    question_id: UUID,
    answer_in: AnswerUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_student: CurrentStudent
):
    """
    Save or update an answer (auto-save functionality)
    """
    # Get exam attempt
    attempt = await exam_attempt_crud.get(db, id=attempt_id)
    if not attempt:
        raise NotFoundException(detail="Exam attempt not found")
    
    # Check if attempt belongs to current student
    if attempt.student_id != current_student.id:
        raise ForbiddenException(detail="You don't have access to this exam attempt")
    
    # Check if exam is still in progress
    if attempt.status != ExamAttemptStatus.IN_PROGRESS:
        raise BadRequestException(detail="Cannot save answer for submitted or expired exam")
    
    # Create or update answer
    answer = await answer_crud.upsert(
        db,
        attempt_id=attempt_id,
        question_id=question_id,
        answer_value=answer_in.answer_value,
        answered_at=datetime.now(timezone.utc)
    )
    
    return answer


@router.get("/attempts/{attempt_id}", response_model=list[AnswerResponse])
async def get_attempt_answers(
    attempt_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_student: CurrentStudent
):
    """
    Get all answers for an exam attempt
    """
    # Get exam attempt
    attempt = await exam_attempt_crud.get(db, id=attempt_id)
    if not attempt:
        raise NotFoundException(detail="Exam attempt not found")
    
    # Check if attempt belongs to current student
    if attempt.student_id != current_student.id:
        raise ForbiddenException(detail="You don't have access to this exam attempt")
    
    # Get answers
    answers = await answer_crud.get_by_attempt(db, attempt_id=attempt_id)
    
    return answers

