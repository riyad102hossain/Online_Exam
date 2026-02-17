"""
Exam management endpoints (Admin only)
"""
from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.exam import (
    ExamCreate,
    ExamUpdate,
    ExamResponse,
    ExamDetailResponse,
    ExamListResponse,
    ExamQuestionAdd,
    ExamPublishResponse,
)
from app.crud.exam import exam_crud
from app.crud.question import question_crud
from app.core.dependencies import CurrentAdmin
from app.core.exceptions import NotFoundException, BadRequestException, ConflictException
from app.config import settings


router = APIRouter(prefix="/exams", tags=["Exams (Admin)"])


@router.get("/", response_model=ExamListResponse)
async def list_exams(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100)
):
    """
    List all exams (admin view)
    """
    skip = (page - 1) * page_size
    
    exams = await exam_crud.get_multi(db, skip=skip, limit=page_size)
    total = await exam_crud.count(db)
    pages = (total + page_size - 1) // page_size
    
    return ExamListResponse(
        items=exams,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages
    )


@router.get("/{exam_id}", response_model=ExamDetailResponse)
async def get_exam(
    exam_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Get exam details with questions
    """
    exam = await exam_crud.get_with_questions(db, id=exam_id)
    if not exam:
        raise NotFoundException(detail="Exam not found")
    
    return exam


@router.post("/", response_model=ExamResponse, status_code=201)
async def create_exam(
    exam_in: ExamCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Create a new exam
    """
    exam_data = exam_in.model_dump()
    exam_data["created_by"] = current_admin.id
    
    exam = await exam_crud.create(db, obj_in=exam_data)
    return exam


@router.put("/{exam_id}", response_model=ExamResponse)
async def update_exam(
    exam_id: UUID,
    exam_in: ExamUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Update an exam
    """
    exam = await exam_crud.get(db, id=exam_id)
    if not exam:
        raise NotFoundException(detail="Exam not found")
    
    update_data = exam_in.model_dump(exclude_unset=True)
    exam = await exam_crud.update(db, db_obj=exam, obj_in=update_data)
    
    return exam


@router.delete("/{exam_id}", status_code=204)
async def delete_exam(
    exam_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Delete an exam
    """
    exam = await exam_crud.delete(db, id=exam_id)
    if not exam:
        raise NotFoundException(detail="Exam not found")
    
    return None


@router.post("/{exam_id}/questions", status_code=201)
async def add_question_to_exam(
    exam_id: UUID,
    question_data: ExamQuestionAdd,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Add a question to an exam
    """
    # Check if exam exists
    exam = await exam_crud.get(db, id=exam_id)
    if not exam:
        raise NotFoundException(detail="Exam not found")
    
    # Check if question exists
    question = await question_crud.get(db, id=question_data.question_id)
    if not question:
        raise NotFoundException(detail="Question not found")
    
    # Add question to exam
    try:
        exam_question = await exam_crud.add_question(
            db,
            exam_id=exam_id,
            question_id=question_data.question_id,
            order=question_data.order,
            question_score=question_data.question_score
        )
        return {"message": "Question added to exam successfully"}
    except Exception as e:
        raise ConflictException(
            detail="Question already exists in exam or order conflict"
        )


@router.delete("/{exam_id}/questions/{question_id}", status_code=204)
async def remove_question_from_exam(
    exam_id: UUID,
    question_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Remove a question from an exam
    """
    removed = await exam_crud.remove_question(
        db,
        exam_id=exam_id,
        question_id=question_id
    )
    
    if not removed:
        raise NotFoundException(detail="Question not found in exam")
    
    return None


@router.patch("/{exam_id}/publish", response_model=ExamPublishResponse)
async def publish_exam(
    exam_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Publish an exam (make it available to students)
    """
    exam = await exam_crud.get(db, id=exam_id)
    if not exam:
        raise NotFoundException(detail="Exam not found")
    
    # Check if exam has questions
    exam_with_questions = await exam_crud.get_with_questions(db, id=exam_id)
    if not exam_with_questions or len(exam_with_questions.exam_questions) == 0:
        raise BadRequestException(
            detail="Cannot publish exam without questions"
        )
    
    exam = await exam_crud.update(
        db,
        db_obj=exam,
        obj_in={"is_published": True}
    )
    
    return ExamPublishResponse(
        id=exam.id,
        is_published=True,
        message="Exam published successfully"
    )


@router.patch("/{exam_id}/unpublish", response_model=ExamPublishResponse)
async def unpublish_exam(
    exam_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Unpublish an exam (make it unavailable to students)
    """
    exam = await exam_crud.get(db, id=exam_id)
    if not exam:
        raise NotFoundException(detail="Exam not found")
    
    exam = await exam_crud.update(
        db,
        db_obj=exam,
        obj_in={"is_published": False}
    )
    
    return ExamPublishResponse(
        id=exam.id,
        is_published=False,
        message="Exam unpublished successfully"
    )

