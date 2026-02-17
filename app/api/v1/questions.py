"""
Question management endpoints (Admin only)
"""
from typing import Annotated, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.question import (
    QuestionCreate,
    QuestionUpdate,
    QuestionResponse,
    QuestionDetailResponse,
    QuestionListResponse,
    ExcelImportPreview,
    ExcelImportResult,
)
from app.crud.question import question_crud
from app.services.excel_parser import excel_parser_service
from app.services.file_service import file_service
from app.core.dependencies import CurrentAdmin
from app.core.exceptions import NotFoundException, BadRequestException
from app.utils.enums import QuestionType
from app.config import settings


router = APIRouter(prefix="/questions", tags=["Questions (Admin)"])


@router.post("/import-excel", response_model=ExcelImportPreview)
async def import_excel_preview(
    current_admin: CurrentAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(...)
):
    """
    Upload and preview Excel file for question import
    Returns validation results without saving to database
    """
    # Save Excel file
    try:
        file_path = await file_service.save_excel(file)
    except ValueError as e:
        raise BadRequestException(detail=str(e))
    
    # Parse and validate Excel
    preview = await excel_parser_service.parse_excel(file_path)
    
    return preview


@router.post("/import-excel/confirm", response_model=ExcelImportResult)
async def import_excel_confirm(
    current_admin: CurrentAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(...)
):
    """
    Confirm and import questions from Excel file into database
    """
    # Save Excel file
    try:
        file_path = await file_service.save_excel(file)
    except ValueError as e:
        raise BadRequestException(detail=str(e))
    
    # Parse and validate Excel
    preview = await excel_parser_service.parse_excel(file_path)
    
    if preview.error_count > 0:
        raise BadRequestException(
            detail=f"Excel file contains {preview.error_count} errors. "
                   "Please fix errors and try again."
        )
    
    # Import valid questions
    questions_data = [q.model_dump() for q in preview.valid_questions]
    imported_questions = await question_crud.create_bulk(
        db,
        questions=questions_data,
        created_by=current_admin.id
    )
    
    # Clean up Excel file
    await file_service.delete_file(file_path)
    
    return ExcelImportResult(
        success=True,
        imported_count=len(imported_questions),
        errors=[]
    )


@router.get("/", response_model=QuestionListResponse)
async def list_questions(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    complexity: Optional[str] = Query(None),
    question_type: Optional[QuestionType] = Query(None),
    tags: Optional[str] = Query(None, description="Comma-separated tags"),
    search: Optional[str] = Query(None, description="Search in title and description")
):
    """
    List questions with filters and pagination
    """
    # Parse tags
    tag_list = [t.strip() for t in tags.split(",")] if tags else None
    
    # Calculate skip
    skip = (page - 1) * page_size
    
    # Get questions
    questions, total = await question_crud.get_multi_filtered(
        db,
        skip=skip,
        limit=page_size,
        complexity=complexity,
        question_type=question_type,
        tags=tag_list,
        search=search
    )
    
    # Calculate pages
    pages = (total + page_size - 1) // page_size
    
    return QuestionListResponse(
        items=questions,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages
    )


@router.get("/{question_id}", response_model=QuestionDetailResponse)
async def get_question(
    question_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Get question details by ID (includes correct answers)
    """
    question = await question_crud.get(db, id=question_id)
    if not question:
        raise NotFoundException(detail="Question not found")
    
    return question


@router.post("/", response_model=QuestionResponse, status_code=201)
async def create_question(
    question_in: QuestionCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Create a new question
    """
    question_data = question_in.model_dump()
    question_data["created_by"] = current_admin.id
    
    question = await question_crud.create(db, obj_in=question_data)
    return question


@router.put("/{question_id}", response_model=QuestionResponse)
async def update_question(
    question_id: UUID,
    question_in: QuestionUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Update a question
    """
    question = await question_crud.get(db, id=question_id)
    if not question:
        raise NotFoundException(detail="Question not found")
    
    # Get only fields that were provided
    update_data = question_in.model_dump(exclude_unset=True)
    
    question = await question_crud.update(
        db,
        db_obj=question,
        obj_in=update_data
    )
    
    return question


@router.delete("/{question_id}", status_code=204)
async def delete_question(
    question_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_admin: CurrentAdmin
):
    """
    Delete a question
    """
    question = await question_crud.delete(db, id=question_id)
    if not question:
        raise NotFoundException(detail="Question not found")
    
    return None

