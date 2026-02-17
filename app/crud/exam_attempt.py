"""
CRUD operations for ExamAttempt model
"""
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.exam_attempt import ExamAttempt
from app.models.answer import Answer
from app.utils.enums import ExamAttemptStatus


class CRUDExamAttempt(CRUDBase[ExamAttempt]):
    """CRUD operations for ExamAttempt"""
    
    async def get_by_exam_and_student(
        self,
        db: AsyncSession,
        *,
        exam_id: UUID,
        student_id: UUID
    ) -> ExamAttempt | None:
        """
        Get the most recent exam attempt by exam and student
        
        Args:
            db: Database session
            exam_id: Exam ID
            student_id: Student ID
            
        Returns:
            Most recent ExamAttempt instance or None
        """
        result = await db.execute(
            select(ExamAttempt)
            .where(
                ExamAttempt.exam_id == exam_id,
                ExamAttempt.student_id == student_id
            )
            .order_by(ExamAttempt.created_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()
    
    async def get_with_answers(
        self,
        db: AsyncSession,
        *,
        id: UUID
    ) -> ExamAttempt | None:
        """
        Get exam attempt with all answers loaded
        
        Args:
            db: Database session
            id: ExamAttempt ID
            
        Returns:
            ExamAttempt instance with answers or None
        """
        result = await db.execute(
            select(ExamAttempt)
            .where(ExamAttempt.id == id)
            .options(selectinload(ExamAttempt.answers))
        )
        return result.scalar_one_or_none()
    
    async def get_in_progress_by_student(
        self,
        db: AsyncSession,
        *,
        student_id: UUID,
        exam_id: UUID | None = None
    ) -> list[ExamAttempt]:
        """
        Get in-progress exam attempts for a student
        
        Args:
            db: Database session
            student_id: Student ID
            exam_id: Optional exam ID to filter
            
        Returns:
            List of in-progress exam attempts
        """
        query = select(ExamAttempt).where(
            ExamAttempt.student_id == student_id,
            ExamAttempt.status == ExamAttemptStatus.IN_PROGRESS
        )
        
        if exam_id:
            query = query.where(ExamAttempt.exam_id == exam_id)
        
        result = await db.execute(query)
        return list(result.scalars().all())
    
    async def get_by_exam(
        self,
        db: AsyncSession,
        *,
        exam_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> list[ExamAttempt]:
        """
        Get all attempts for an exam (for admin)
        Returns only the most recent attempt per student to avoid showing duplicates
        
        Args:
            db: Database session
            exam_id: Exam ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of exam attempts (most recent per student)
        """
        from sqlalchemy import func
        
        # Subquery to get the max created_at for each student
        subquery = (
            select(
                ExamAttempt.student_id,
                func.max(ExamAttempt.created_at).label('max_created_at')
            )
            .where(ExamAttempt.exam_id == exam_id)
            .group_by(ExamAttempt.student_id)
            .subquery()
        )
        
        # Main query to get attempts matching the max created_at for each student
        result = await db.execute(
            select(ExamAttempt)
            .join(
                subquery,
                (ExamAttempt.student_id == subquery.c.student_id) &
                (ExamAttempt.created_at == subquery.c.max_created_at) &
                (ExamAttempt.exam_id == exam_id)
            )
            .order_by(ExamAttempt.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())


# Create instance
exam_attempt_crud = CRUDExamAttempt(ExamAttempt)

