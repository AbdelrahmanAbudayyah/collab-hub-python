import uuid
from pathlib import Path

from fastapi import UploadFile

from app.config import settings
from app.exceptions import BadRequestException

ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}


async def save_file(file: UploadFile) -> str:
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise BadRequestException(f"File type not allowed: {file.content_type}")

    contents = await file.read()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(contents) > max_bytes:
        raise BadRequestException(f"File exceeds {settings.max_upload_size_mb}MB limit")

    ext = Path(file.filename).suffix.lower() if file.filename else ".bin"
    filename = f"{uuid.uuid4().hex}{ext}"

    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    dest = upload_dir / filename
    dest.write_bytes(contents)

    return filename