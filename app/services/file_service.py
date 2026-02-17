"""
File upload and storage service
"""
import os
import aiofiles
from datetime import datetime
from pathlib import Path
from uuid import UUID
from fastapi import UploadFile

from app.config import settings


class FileService:
    """Service for handling file uploads and storage"""
    
    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.max_size_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        self.allowed_extensions = settings.ALLOWED_IMAGE_EXTENSIONS
    
    async def save_excel(self, file: UploadFile) -> str:
        """
        Save uploaded Excel file
        
        Args:
            file: Uploaded Excel file
            
        Returns:
            Path to saved file
            
        Raises:
            ValueError: If file is invalid
        """
        # Validate file extension
        if not file.filename or not file.filename.endswith(('.xlsx', '.xls')):
            raise ValueError("Invalid file type. Only .xlsx and .xls files are allowed")
        
        # Create directory if it doesn't exist
        excel_dir = self.upload_dir / "excel"
        excel_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{file.filename}"
        file_path = excel_dir / filename
        
        # Save file
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            
            # Check file size
            if len(content) > self.max_size_bytes:
                raise ValueError(
                    f"File too large. Maximum size is {settings.MAX_UPLOAD_SIZE_MB}MB"
                )
            
            await f.write(content)
        
        return str(file_path)
    
    async def save_image(
        self,
        file: UploadFile,
        attempt_id: UUID,
        question_id: UUID
    ) -> str:
        """
        Save uploaded image for a question answer
        
        Args:
            file: Uploaded image file
            attempt_id: Exam attempt ID
            question_id: Question ID
            
        Returns:
            Relative path to saved file
            
        Raises:
            ValueError: If file is invalid
        """
        # Validate file extension
        if not file.filename:
            raise ValueError("No filename provided")
        
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in self.allowed_extensions:
            raise ValueError(
                f"Invalid file type. Allowed types: {', '.join(self.allowed_extensions)}"
            )
        
        # Create directory structure: uploads/images/{attempt_id}/
        images_dir = self.upload_dir / "images" / str(attempt_id)
        images_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate filename: {question_id}_{timestamp}{ext}
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{question_id}_{timestamp}{file_ext}"
        file_path = images_dir / filename
        
        # Save file
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            
            # Check file size
            if len(content) > self.max_size_bytes:
                raise ValueError(
                    f"File too large. Maximum size is {settings.MAX_UPLOAD_SIZE_MB}MB"
                )
            
            await f.write(content)
        
        # Return relative path
        relative_path = f"images/{attempt_id}/{filename}"
        return relative_path
    
    async def delete_file(self, file_path: str) -> bool:
        """
        Delete a file
        
        Args:
            file_path: Path to file (relative or absolute)
            
        Returns:
            True if deleted, False if file not found
        """
        # Convert to absolute path if relative
        if not Path(file_path).is_absolute():
            file_path = self.upload_dir / file_path
        else:
            file_path = Path(file_path)
        
        try:
            if file_path.exists():
                file_path.unlink()
                return True
        except Exception:
            pass
        
        return False


# Create service instance
file_service = FileService()

