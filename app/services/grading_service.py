"""
Auto-grading service for exam answers
"""
from typing import Any
from app.models.question import Question
from app.models.answer import Answer
from app.utils.enums import QuestionType


class GradingService:
    """Service for auto-grading exam answers"""
    
    def grade_answer(
        self,
        question: Question,
        answer: Answer,
        question_score: int
    ) -> tuple[bool | None, int | None]:
        """
        Grade a single answer
        
        Args:
            question: Question model
            answer: Answer model
            question_score: Maximum score for this question in the exam
            
        Returns:
            Tuple of (is_correct, score)
            - For objective questions: (True/False, score)
            - For subjective questions: (None, None) - needs manual grading
        """
        if question.type == QuestionType.SINGLE_CHOICE:
            return self._grade_single_choice(question, answer, question_score)
        
        elif question.type == QuestionType.MULTI_CHOICE:
            return self._grade_multi_choice(question, answer, question_score)
        
        elif question.type in [QuestionType.TEXT, QuestionType.IMAGE_UPLOAD]:
            # These need manual grading
            return None, None
        
        return None, None
    
    def _grade_single_choice(
        self,
        question: Question,
        answer: Answer,
        question_score: int
    ) -> tuple[bool, int]:
        """
        Grade a single-choice question
        
        Args:
            question: Question model
            answer: Answer model
            question_score: Maximum score
            
        Returns:
            Tuple of (is_correct, score)
        """
        if answer.answer_value is None:
            return False, 0
        
        correct_answer = question.correct_answers
        student_answer = answer.answer_value
        
        # Normalize to string for comparison
        if isinstance(student_answer, dict):
            student_answer = student_answer.get("value", "")
        student_answer = str(student_answer).strip()
        correct_answer = str(correct_answer).strip()
        
        is_correct = student_answer == correct_answer
        score = question_score if is_correct else 0
        
        return is_correct, score
    
    def _grade_multi_choice(
        self,
        question: Question,
        answer: Answer,
        question_score: int,
        partial_credit: bool = True
    ) -> tuple[bool, int]:
        """
        Grade a multi-choice question
        
        Args:
            question: Question model
            answer: Answer model
            question_score: Maximum score
            partial_credit: Whether to give partial credit
            
        Returns:
            Tuple of (is_correct, score)
        """
        if answer.answer_value is None:
            return False, 0
        
        correct_answers = question.correct_answers
        student_answers = answer.answer_value
        
        # Ensure both are lists
        if not isinstance(correct_answers, list):
            correct_answers = [correct_answers]
        
        if isinstance(student_answers, dict):
            student_answers = student_answers.get("value", [])
        
        if not isinstance(student_answers, list):
            student_answers = [student_answers]
        
        # Normalize to strings and create sets
        correct_set = set(str(ans).strip() for ans in correct_answers)
        student_set = set(str(ans).strip() for ans in student_answers)
        
        # Check if completely correct
        is_correct = correct_set == student_set
        
        if is_correct:
            return True, question_score
        
        if partial_credit:
            # Calculate partial credit
            # Score = (correct selections - wrong selections) / total correct * max_score
            correct_selections = len(correct_set & student_set)
            wrong_selections = len(student_set - correct_set)
            total_correct = len(correct_set)
            
            if total_correct == 0:
                return False, 0
            
            # Calculate score (minimum 0)
            score = max(0, (correct_selections - wrong_selections) / total_correct * question_score)
            score = int(score)  # Round down to integer
            
            return False, score
        else:
            # No partial credit - all or nothing
            return False, 0
    
    def calculate_total_score(self, answers: list[Answer]) -> int:
        """
        Calculate total score from a list of answers
        
        Args:
            answers: List of Answer models
            
        Returns:
            Total score
        """
        total = 0
        for answer in answers:
            if answer.score is not None:
                total += answer.score
        return total


# Create service instance
grading_service = GradingService()

