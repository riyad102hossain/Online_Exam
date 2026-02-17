"""
CRUD operations for Question model
"""
from uuid import UUID
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.question import Question
from app.utils.enums import QuestionType


class CRUDQuestion(CRUDBase[Question]):
    """CRUD operations for Question"""
    
    async def get_multi_filtered(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        complexity: str | None = None,
        question_type: QuestionType | None = None,
        tags: list[str] | None = None,
        search: str | None = None
    ) -> tuple[list[Question], int]:
        """
        Get questions with filters and pagination
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            complexity: Filter by complexity
            question_type: Filter by question type
            tags: Filter by tags
            search: Search in title and description
            
        Returns:
            Tuple of (questions list, total count)
        """
        query = select(Question)
        count_query = select(func.count()).select_from(Question)
        
        # Apply filters
        if complexity:
            query = query.where(Question.complexity == complexity)
            count_query = count_query.where(Question.complexity == complexity)
        
        if question_type:
            query = query.where(Question.type == question_type)
            count_query = count_query.where(Question.type == question_type)
        
        if tags:
            # Filter questions that have any of the specified tags
            query = query.where(Question.tags.overlap(tags))
            count_query = count_query.where(Question.tags.overlap(tags))
        
        if search:
            search_filter = or_(
                Question.title.ilike(f"%{search}%"),
                Question.description.ilike(f"%{search}%")
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar_one()
        
        # Get paginated results
        query = query.offset(skip).limit(limit).order_by(Question.created_at.desc())
        result = await db.execute(query)
        questions = list(result.scalars().all())
        
        return questions, total
    
    async def create_bulk(
        self,
        db: AsyncSession,
        *,
        questions: list[dict],
        created_by: UUID
    ) -> list[Question]:
        """
        Create multiple questions at once
        
        Args:
            db: Database session
            questions: List of question dictionaries
            created_by: User ID who created the questions
            
        Returns:
            List of created questions
        """
        db_objects = [
            Question(**question, created_by=created_by)
            for question in questions
        ]
        
        db.add_all(db_objects)
        await db.commit()
        
        # Refresh all objects
        for obj in db_objects:
            await db.refresh(obj)
        
        return db_objects


# Create instance
question_crud = CRUDQuestion(Question)

