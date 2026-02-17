"""
Results viewing endpoints
"""
from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.exam_attempt import ExamAttemptDetailResponse
from app.schemas.answer import AnswerResponse, AnswerGradeRequest, AnswerGradeResponse
from app.crud.exam_attempt import exam_attempt_crud
from app.crud.answer import answer_crud
from app.crud.exam import exam_crud
from app.core.dependencies import CurrentUser, CurrentAdmin
from app.core.exceptions import NotFoundException, ForbiddenException, BadRequestException
from app.utils.enums import UserRole


router = APIRouter(prefix="/results", tags=["Results"])


@router.get("/attempts/{attempt_id}", response_model=ExamAttemptDetailResponse)
async def get_exam_result(
    attempt_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser
):
    """
    Get exam attempt result
    - Students can view their own results
    - Admins can view any result
    """
    attempt = await exam_attempt_crud.get_with_answers(db, id=attempt_id)
    if not attempt:
        raise NotFoundException(detail="Exam attempt not found")
    
    # Check permissions
    if current_user.role == UserRole.STUDENT:
        if attempt.student_id != current_user.id:
            raise ForbiddenException(detail="You don't have access to this result")
    
    # Get exam details with questions to calculate total possible score
    from app.crud.exam import exam_crud
    exam = await exam_crud.get_with_questions(db, id=attempt.exam_id)
    
    return ExamAttemptDetailResponse(
        **attempt.__dict__,
        exam=exam
    )


@router.get("/attempts/{attempt_id}/answers", response_model=list[AnswerResponse])
async def get_exam_answers(
    attempt_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: CurrentUser
):
    """
    Get all answers for an exam attempt with question details
    - Students can view their own answers
    - Admins can view any answers
    """
    attempt = await exam_attempt_crud.get(db, id=attempt_id)
    if not attempt:
        raise NotFoundException(detail="Exam attempt not found")
    
    # Check permissions
    if current_user.role == UserRole.STUDENT:
        if attempt.student_id != current_user.id:
            raise ForbiddenException(detail="You don't have access to these answers")
    
    # Get answers with question details
    answers = await answer_crud.get_by_attempt(db, attempt_id=attempt_id)
    
    # Get exam to find question scores
    from app.crud.exam import exam_crud
    exam = await exam_crud.get_with_questions(db, id=attempt.exam_id)
    
    # Convert to dict to include question details with exam-specific scores
    answers_with_questions = []
    for answer in answers:
        # Find the question's score in this exam
        exam_question = next(
            (eq for eq in exam.exam_questions if eq.question_id == answer.question_id),
            None
        )
        
        answer_dict = {
            "id": answer.id,
            "attempt_id": answer.attempt_id,
            "question_id": answer.question_id,
            "answer_value": answer.answer_value,
            "is_correct": answer.is_correct,
            "score": answer.score,
            "answered_at": answer.answered_at,
            "question": {
                "id": answer.question.id,
                "title": answer.question.title,
                "type": answer.question.type,
                "max_score": answer.question.max_score,
                "question_score": exam_question.question_score if exam_question else answer.question.max_score
            } if answer.question else None
        }
        answers_with_questions.append(answer_dict)
    
    return answers_with_questions


@router.get("/exams/{exam_id}", response_model=list[ExamAttemptDetailResponse])
async def get_exam_results(
    exam_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Get all results for an exam (Admin only)
    """
    from app.crud.exam import exam_crud
    
    # Check if exam exists
    exam = await exam_crud.get(db, id=exam_id)
    if not exam:
        raise NotFoundException(detail="Exam not found")
    
    # Get all attempts for this exam
    attempts = await exam_attempt_crud.get_by_exam(db, exam_id=exam_id)
    
    # Add exam details to each attempt
    results = []
    for attempt in attempts:
        results.append(ExamAttemptDetailResponse(
            **attempt.__dict__,
            exam=exam
        ))
    
    return results


@router.patch("/answers/{answer_id}/grade", response_model=AnswerGradeResponse)
async def manual_grade_answer(
    answer_id: UUID,
    grade_in: AnswerGradeRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Manually grade an answer (for text/image questions)
    Admin only
    """
    answer = await answer_crud.get(db, id=answer_id)
    if not answer:
        raise NotFoundException(detail="Answer not found")
    
    # Get attempt and exam to find the question score for validation
    attempt = await exam_attempt_crud.get(db, id=answer.attempt_id)
    if not attempt:
        raise NotFoundException(detail="Exam attempt not found")
    
    exam = await exam_crud.get_with_questions(db, id=attempt.exam_id)
    if not exam:
        raise NotFoundException(detail="Exam not found")
    
    # Find the question's score in this exam
    exam_question = next(
        (eq for eq in exam.exam_questions if eq.question_id == answer.question_id),
        None
    )
    
    if not exam_question:
        raise NotFoundException(detail="Question not found in exam")
    
    # Validate score doesn't exceed question_score
    if grade_in.score > exam_question.question_score:
        raise BadRequestException(
            detail=f"Score ({grade_in.score}) cannot exceed maximum score ({exam_question.question_score}) for this question"
        )
    
    # Store the answer ID before update
    answer_id_value = answer.id
    attempt_id_value = answer.attempt_id
    
    # Update answer with manual grade
    updated_answer = await answer_crud.update(
        db,
        db_obj=answer,
        obj_in={
            "score": grade_in.score,
            "is_correct": grade_in.is_correct,
            "graded_by": current_admin.id
        }
    )
    
    # Recalculate total score for the attempt
    attempt = await exam_attempt_crud.get_with_answers(db, id=attempt_id_value)
    total_score = sum(a.score for a in attempt.answers if a.score is not None)
    
    await exam_attempt_crud.update(
        db,
        db_obj=attempt,
        obj_in={"total_score": total_score}
    )
    
    return AnswerGradeResponse(
        id=answer_id_value,
        score=grade_in.score,
        is_correct=grade_in.is_correct,
        graded_by=current_admin.id,
        message="Answer graded successfully"
    )

