"""
CRUD operations for Answer model
"""
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.answer import Answer


class CRUDAnswer(CRUDBase[Answer]):
    """CRUD operations for Answer"""
    
    async def get_by_attempt_and_question(
        self,
        db: AsyncSession,
        *,
        attempt_id: UUID,
        question_id: UUID
    ) -> Answer | None:
        """
        Get answer by attempt and question
        
        Args:
            db: Database session
            attempt_id: ExamAttempt ID
            question_id: Question ID
            
        Returns:
            Answer instance or None
        """
        result = await db.execute(
            select(Answer).where(
                Answer.attempt_id == attempt_id,
                Answer.question_id == question_id
            )
        )
        return result.scalar_one_or_none()
    
    async def get_by_attempt(
        self,
        db: AsyncSession,
        *,
        attempt_id: UUID
    ) -> list[Answer]:
        """
        Get all answers for an exam attempt with question details
        
        Args:
            db: Database session
            attempt_id: ExamAttempt ID
            
        Returns:
            List of answers with question details loaded
        """
        result = await db.execute(
            select(Answer)
            .where(Answer.attempt_id == attempt_id)
            .options(selectinload(Answer.question))
        )
        return list(result.scalars().all())
    
    async def upsert(
        self,
        db: AsyncSession,
        *,
        attempt_id: UUID,
        question_id: UUID,
        answer_value: dict | list | str,
        answered_at
    ) -> Answer:
        """
        Create or update an answer (for auto-save functionality)
        
        Args:
            db: Database session
            attempt_id: ExamAttempt ID
            question_id: Question ID
            answer_value: Answer value
            answered_at: Timestamp when answered
            
        Returns:
            Answer instance
        """
        # Try to get existing answer
        answer = await self.get_by_attempt_and_question(
            db,
            attempt_id=attempt_id,
            question_id=question_id
        )
        
        if answer:
            # Update existing answer
            answer.answer_value = answer_value
            answer.answered_at = answered_at
            db.add(answer)
        else:
            # Create new answer
            answer = Answer(
                attempt_id=attempt_id,
                question_id=question_id,
                answer_value=answer_value,
                answered_at=answered_at
            )
            db.add(answer)
        
        await db.commit()
        await db.refresh(answer)
        return answer


# Create instance
answer_crud = CRUDAnswer(Answer)

