"""
CRUD operations for Exam model
"""
from datetime import datetime, timezone
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.exam import Exam
from app.models.exam_question import ExamQuestion


class CRUDExam(CRUDBase[Exam]):
    """CRUD operations for Exam"""
    
    async def get_with_questions(self, db: AsyncSession, *, id: UUID) -> Exam | None:
        """
        Get exam with all questions loaded
        
        Args:
            db: Database session
            id: Exam ID
            
        Returns:
            Exam instance with questions or None
        """
        result = await db.execute(
            select(Exam)
            .where(Exam.id == id)
            .options(
                selectinload(Exam.exam_questions).selectinload(ExamQuestion.question)
            )
        )
        return result.scalar_one_or_none()
    
    async def get_available_for_student(
        self,
        db: AsyncSession,
        *,
        student_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Exam], int]:
        """
        Get available exams for students (published, within time window, and not yet submitted)
        
        Args:
            db: Database session
            student_id: Student ID to filter out submitted exams
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            Tuple of (exams list, total count)
        """
        from app.models.exam_attempt import ExamAttempt
        from app.utils.enums import ExamAttemptStatus
        
        now = datetime.now(timezone.utc)
        
        # Subquery to get exam IDs where student has submitted
        submitted_exams_subquery = (
            select(ExamAttempt.exam_id)
            .where(
                ExamAttempt.student_id == student_id,
                ExamAttempt.status == ExamAttemptStatus.SUBMITTED
            )
        )
        
        query = select(Exam).where(
            Exam.is_published == True,
            Exam.start_time <= now,
            Exam.end_time >= now,
            Exam.id.not_in(submitted_exams_subquery)
        )
        
        count_query = select(func.count()).select_from(Exam).where(
            Exam.is_published == True,
            Exam.start_time <= now,
            Exam.end_time >= now,
            Exam.id.not_in(submitted_exams_subquery)
        )
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar_one()
        
        # Get paginated results
        query = query.offset(skip).limit(limit).order_by(Exam.start_time.desc())
        result = await db.execute(query)
        exams = list(result.scalars().all())
        
        return exams, total
    
    async def add_question(
        self,
        db: AsyncSession,
        *,
        exam_id: UUID,
        question_id: UUID,
        order: int,
        question_score: int
    ) -> ExamQuestion:
        """
        Add a question to an exam
        
        Args:
            db: Database session
            exam_id: Exam ID
            question_id: Question ID
            order: Question order
            question_score: Score for this question
            
        Returns:
            Created ExamQuestion instance
        """
        exam_question = ExamQuestion(
            exam_id=exam_id,
            question_id=question_id,
            order=order,
            question_score=question_score
        )
        db.add(exam_question)
        await db.commit()
        await db.refresh(exam_question)
        return exam_question
    
    async def remove_question(
        self,
        db: AsyncSession,
        *,
        exam_id: UUID,
        question_id: UUID
    ) -> bool:
        """
        Remove a question from an exam
        
        Args:
            db: Database session
            exam_id: Exam ID
            question_id: Question ID
            
        Returns:
            True if removed, False if not found
        """
        result = await db.execute(
            select(ExamQuestion).where(
                ExamQuestion.exam_id == exam_id,
                ExamQuestion.question_id == question_id
            )
        )
        exam_question = result.scalar_one_or_none()
        
        if exam_question:
            await db.delete(exam_question)
            await db.commit()
            return True
        return False


# Create instance
exam_crud = CRUDExam(Exam)

