"""
Student exam participation endpoints
"""
from typing import Annotated
from uuid import UUID
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.exam import ExamResponse, ExamListResponse
from app.schemas.exam_attempt import (
    ExamAttemptResponse,
    ExamAttemptWithQuestionsResponse,
    ExamSubmitResponse,
)
from app.schemas.answer import AnswerCreate, AnswerResponse
from app.crud.exam import exam_crud
from app.crud.exam_attempt import exam_attempt_crud
from app.crud.answer import answer_crud
from app.core.dependencies import CurrentStudent
from app.core.exceptions import NotFoundException, BadRequestException, ForbiddenException
from app.utils.enums import ExamAttemptStatus
from app.services.grading_service import grading_service


router = APIRouter(prefix="/student/exams", tags=["Student Exams"])


@router.get("/available", response_model=ExamListResponse)
async def get_available_exams(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_student: CurrentStudent,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100)
):
    """
    Get list of available exams for students (excluding already submitted exams)
    """
    skip = (page - 1) * page_size
    
    exams, total = await exam_crud.get_available_for_student(
        db,
        student_id=current_student.id,
        skip=skip,
        limit=page_size
    )
    
    pages = (total + page_size - 1) // page_size
    
    return ExamListResponse(
        items=exams,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages
    )


@router.get("/{exam_id}", response_model=ExamResponse)
async def get_exam_details(
    exam_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_student: CurrentStudent
):
    """
    Get exam details (without questions and correct answers)
    """
    exam = await exam_crud.get(db, id=exam_id)
    if not exam:
        raise NotFoundException(detail="Exam not found")
    
    if not exam.is_published:
        raise ForbiddenException(detail="Exam is not available")
    
    # Check time window
    now = datetime.now(timezone.utc)
    if now < exam.start_time or now > exam.end_time:
        raise ForbiddenException(detail="Exam is not available at this time")
    
    return exam


@router.post("/{exam_id}/start", response_model=ExamAttemptWithQuestionsResponse)
async def start_exam(
    exam_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_student: CurrentStudent
):
    """
    Start an exam (create exam attempt)
    """
    # Get exam
    exam = await exam_crud.get_with_questions(db, id=exam_id)
    if not exam:
        raise NotFoundException(detail="Exam not found")
    
    if not exam.is_published:
        raise ForbiddenException(detail="Exam is not available")
    
    # Check time window
    now = datetime.now(timezone.utc)
    if now < exam.start_time or now > exam.end_time:
        raise ForbiddenException(detail="Exam is not available at this time")
    
    # Check if student already has an attempt
    existing_attempt = await exam_attempt_crud.get_by_exam_and_student(
        db,
        exam_id=exam_id,
        student_id=current_student.id
    )
    
    if existing_attempt:
        if existing_attempt.status == ExamAttemptStatus.SUBMITTED:
            raise BadRequestException(detail="You have already submitted this exam")
        
        # Return existing in-progress attempt (resume functionality)
        if existing_attempt.status == ExamAttemptStatus.IN_PROGRESS:
            # Get questions with scores (without correct answers)
            questions = []
            for eq in exam.exam_questions:
                question_dict = {
                    **eq.question.__dict__,
                    'question_score': eq.question_score
                }
                questions.append(question_dict)
            
            return ExamAttemptWithQuestionsResponse(
                **existing_attempt.__dict__,
                exam=exam,
                questions=questions
            )
    
    # Create new exam attempt
    attempt = await exam_attempt_crud.create(
        db,
        obj_in={
            "exam_id": exam_id,
            "student_id": current_student.id,
            "started_at": now,
            "time_remaining": exam.duration * 60,  # Convert minutes to seconds
            "status": ExamAttemptStatus.IN_PROGRESS
        }
    )
    
    # Get questions with scores (without correct answers)
    questions = []
    for eq in exam.exam_questions:
        question_dict = {
            **eq.question.__dict__,
            'question_score': eq.question_score
        }
        questions.append(question_dict)
    
    return ExamAttemptWithQuestionsResponse(
        **attempt.__dict__,
        exam=exam,
        questions=questions
    )


@router.get("/attempts/{attempt_id}", response_model=ExamAttemptWithQuestionsResponse)
async def get_exam_attempt(
    attempt_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_student: CurrentStudent
):
    """
    Get exam attempt details (for resume functionality)
    """
    attempt = await exam_attempt_crud.get_with_answers(db, id=attempt_id)
    if not attempt:
        raise NotFoundException(detail="Exam attempt not found")
    
    # Check if attempt belongs to current student
    if attempt.student_id != current_student.id:
        raise ForbiddenException(detail="You don't have access to this exam attempt")
    
    # Get exam with questions
    exam = await exam_crud.get_with_questions(db, id=attempt.exam_id)
    questions = []
    for eq in exam.exam_questions:
        question_dict = {
            **eq.question.__dict__,
            'question_score': eq.question_score
        }
        questions.append(question_dict)
    
    return ExamAttemptWithQuestionsResponse(
        **attempt.__dict__,
        exam=exam,
        questions=questions
    )


@router.post("/attempts/{attempt_id}/submit", response_model=ExamSubmitResponse)
async def submit_exam(
    attempt_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_student: CurrentStudent
):
    """
    Submit exam and calculate score
    """
    # Get attempt with answers
    attempt = await exam_attempt_crud.get_with_answers(db, id=attempt_id)
    if not attempt:
        raise NotFoundException(detail="Exam attempt not found")
    
    # Check if attempt belongs to current student
    if attempt.student_id != current_student.id:
        raise ForbiddenException(detail="You don't have access to this exam attempt")
    
    # Check if already submitted
    if attempt.status == ExamAttemptStatus.SUBMITTED:
        raise BadRequestException(detail="Exam already submitted")
    
    # Get exam with questions
    exam = await exam_crud.get_with_questions(db, id=attempt.exam_id)
    
    # Grade all answers
    total_score = 0
    for exam_question in exam.exam_questions:
        # Find answer for this question
        answer = next(
            (a for a in attempt.answers if a.question_id == exam_question.question_id),
            None
        )
        
        if answer:
            # Grade the answer
            is_correct, score = grading_service.grade_answer(
                exam_question.question,
                answer,
                exam_question.question_score
            )
            
            # Update answer with grade
            answer.is_correct = is_correct
            answer.score = score
            db.add(answer)
            
            if score is not None:
                total_score += score
    
    # Update attempt status
    now = datetime.now(timezone.utc)
    attempt.status = ExamAttemptStatus.SUBMITTED
    attempt.submitted_at = now
    attempt.total_score = total_score
    db.add(attempt)
    
    await db.commit()
    
    return ExamSubmitResponse(
        id=attempt.id,
        status=ExamAttemptStatus.SUBMITTED,
        submitted_at=now,
        total_score=total_score,
        message="Exam submitted successfully"
    )

