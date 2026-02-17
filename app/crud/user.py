"""
CRUD operations for User model
"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.user import User
from app.core.security import get_password_hash, verify_password


class CRUDUser(CRUDBase[User]):
    """CRUD operations for User"""
    
    async def get_by_email(self, db: AsyncSession, *, email: str) -> User | None:
        """
        Get user by email
        
        Args:
            db: Database session
            email: User email
            
        Returns:
            User instance or None
        """
        result = await db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def create(self, db: AsyncSession, *, obj_in: dict) -> User:
        """
        Create a new user with hashed password
        
        Args:
            db: Database session
            obj_in: Dictionary with user data (must include 'password')
            
        Returns:
            Created user instance
        """
        # Hash the password
        hashed_password = get_password_hash(obj_in.pop("password"))
        
        # Create user
        db_obj = User(
            **obj_in,
            hashed_password=hashed_password
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def authenticate(
        self,
        db: AsyncSession,
        *,
        email: str,
        password: str
    ) -> User | None:
        """
        Authenticate a user
        
        Args:
            db: Database session
            email: User email
            password: Plain text password
            
        Returns:
            User instance if authenticated, None otherwise
        """
        user = await self.get_by_email(db, email=email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user


# Create instance
user_crud = CRUDUser(User)

