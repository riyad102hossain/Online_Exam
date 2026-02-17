"""
Validation utility functions
"""
from typing import Any, List
import json


def validate_json_field(value: Any) -> dict | list | None:
    """
    Validate and parse JSON field
    
    Args:
        value: Value to validate (can be string, dict, list, or None)
        
    Returns:
        Parsed JSON value or None
        
    Raises:
        ValueError: If value is not valid JSON
    """
    if value is None:
        return None
    
    if isinstance(value, (dict, list)):
        return value
    
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON: {e}")
    
    raise ValueError(f"Invalid type for JSON field: {type(value)}")


def validate_options(options: Any, question_type: str) -> list | None:
    """
    Validate question options based on question type
    
    Args:
        options: Options to validate
        question_type: Type of question
        
    Returns:
        Validated options list or None
        
    Raises:
        ValueError: If options are invalid for the question type
    """
    if question_type in ["TEXT", "IMAGE_UPLOAD"]:
        return None
    
    if question_type in ["SINGLE_CHOICE", "MULTI_CHOICE"]:
        if options is None:
            raise ValueError(f"{question_type} questions must have options")
        
        parsed_options = validate_json_field(options)
        
        if not isinstance(parsed_options, list):
            raise ValueError("Options must be a list")
        
        if len(parsed_options) < 2:
            raise ValueError("Options must have at least 2 items")
        
        return parsed_options
    
    return None


def validate_correct_answers(correct_answers: Any, question_type: str) -> Any:
    """
    Validate correct answers based on question type
    
    Args:
        correct_answers: Correct answers to validate
        question_type: Type of question
        
    Returns:
        Validated correct answers
        
    Raises:
        ValueError: If correct answers are invalid for the question type
    """
    if question_type in ["TEXT", "IMAGE_UPLOAD"]:
        return None
    
    if question_type == "SINGLE_CHOICE":
        # If it's already a string (not JSON), use it directly
        if isinstance(correct_answers, str):
            return correct_answers
        
        # Otherwise, try to parse as JSON
        parsed = validate_json_field(correct_answers)
        if not isinstance(parsed, str):
            raise ValueError("Single choice correct answer must be a string")
        return parsed
    
    if question_type == "MULTI_CHOICE":
        # If it's already a list, validate it
        if isinstance(correct_answers, list):
            if len(correct_answers) == 0:
                raise ValueError("Multi choice must have at least one correct answer")
            return correct_answers
        
        # Otherwise, try to parse as JSON
        parsed = validate_json_field(correct_answers)
        if not isinstance(parsed, list):
            raise ValueError("Multi choice correct answers must be a list")
        if len(parsed) == 0:
            raise ValueError("Multi choice must have at least one correct answer")
        return parsed
    
    return correct_answers


def parse_tags(tags: Any) -> List[str]:
    """
    Parse tags from various formats (CSV string, list, etc.)
    
    Args:
        tags: Tags to parse
        
    Returns:
        List of tag strings
    """
    if tags is None:
        return []
    
    if isinstance(tags, list):
        return [str(tag).strip() for tag in tags if tag]
    
    if isinstance(tags, str):
        return [tag.strip() for tag in tags.split(",") if tag.strip()]
    
    return []

