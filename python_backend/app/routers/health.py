from fastapi import APIRouter
from app.schemas.common import ApiResponse

router = APIRouter(tags=["Health"], prefix="")


@router.get("/health", response_model=ApiResponse)
async def health():
    return ApiResponse.ok({"status": "UP"})