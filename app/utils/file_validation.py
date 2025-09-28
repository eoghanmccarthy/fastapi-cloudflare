from fastapi import HTTPException, UploadFile


def validate_file_type(file: UploadFile, allowed_types: list[str] = None) -> None:
    """Validate file content type"""
    if allowed_types is None:
        allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file.content_type} not allowed. Use: {', '.join(allowed_types)}"
        )


def validate_file_size(file: UploadFile, max_size: int = None) -> int:
    """Validate file size and return the size in bytes"""
    if max_size is None:
        max_size = 10 * 1024 * 1024  # 10MB default

    # Get file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning

    if file_size > max_size:
        max_size_mb = max_size // (1024 * 1024)
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {max_size_mb}MB"
        )

    return file_size


def validate_upload_file(file: UploadFile) -> int:
    """Complete file validation - returns file_size"""
    validate_file_type(file)
    return validate_file_size(file)