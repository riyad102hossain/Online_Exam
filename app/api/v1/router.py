"""
Main API v1 router
"""
from fastapi import APIRouter

from app.api.v1 import auth, questions, exams, student_exams, answers, results


api_router = APIRouter()

# Include all route modules
api_router.include_router(auth.router)
api_router.include_router(questions.router)
api_router.include_router(exams.router)
api_router.include_router(student_exams.router)
api_router.include_router(answers.router)
api_router.include_router(results.router)

