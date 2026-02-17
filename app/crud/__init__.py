"""
CRUD operations
"""
from app.crud.user import user_crud
from app.crud.question import question_crud
from app.crud.exam import exam_crud
from app.crud.exam_attempt import exam_attempt_crud
from app.crud.answer import answer_crud

__all__ = [
    "user_crud",
    "question_crud",
    "exam_crud",
    "exam_attempt_crud",
    "answer_crud",
]

