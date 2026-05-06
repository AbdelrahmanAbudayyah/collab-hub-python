from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.exceptions import UnauthorizedException
from app.limiter import limiter
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest
from app.schemas.common import ApiResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Auth"])

REFRESH_COOKIE = "refresh_token"
COOKIE_MAX_AGE = 7 * 24 * 60 * 60


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE,
        value=token,
        httponly=True,
        secure=True,
        samesite="strict",
        max_age=COOKIE_MAX_AGE,
    )


@router.post("/register", response_model=ApiResponse[AuthResponse], status_code=201)
@limiter.limit("10/minute")
async def register(
    request: Request,
    data: RegisterRequest,
    response: Response,
    session: AsyncSession = Depends(get_db),
):
    auth_resp, raw_refresh = await auth_service.register(session, data)
    _set_refresh_cookie(response, raw_refresh)
    return ApiResponse.ok(auth_resp)


@router.post("/login", response_model=ApiResponse[AuthResponse])
@limiter.limit("10/minute")
async def login(
    request: Request,
    data: LoginRequest,
    response: Response,
    session: AsyncSession = Depends(get_db),
):
    auth_resp, raw_refresh = await auth_service.login(session, data.email, data.password)
    _set_refresh_cookie(response, raw_refresh)
    return ApiResponse.ok(auth_resp)


@router.post("/refresh", response_model=ApiResponse[AuthResponse])
@limiter.limit("20/minute")
async def refresh(
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_db),
):
    raw_refresh = request.cookies.get(REFRESH_COOKIE)
    if not raw_refresh:
        raise UnauthorizedException("Missing refresh token")
    auth_resp, new_raw = await auth_service.refresh(session, raw_refresh)
    _set_refresh_cookie(response, new_raw)
    return ApiResponse.ok(auth_resp)


@router.post("/logout", response_model=ApiResponse)
async def logout(
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_db),
):
    raw_refresh = request.cookies.get(REFRESH_COOKIE)
    if raw_refresh:
        await auth_service.logout(session, raw_refresh)
    response.delete_cookie(REFRESH_COOKIE)
    return ApiResponse.ok(None)