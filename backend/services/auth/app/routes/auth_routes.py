from datetime import datetime, timedelta, timezone
from uuid import UUID
from fastapi import APIRouter, HTTPException, Request, Response, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.services.auth_services import AuthServices
from app.database.database import get_db
from app.models.user_model import DEFAULT_TOKEN_LIMIT, TOKEN_RESET_HOURS, UserModel
from app.schemas.user_schema import UserResponse, TokenLoginRequest, ConsumeTokensRequest
from app.config.db_config import settings
from app.dependencies.get_currenyUser import get_current_user

route = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)



@route.post("/login", response_model=UserResponse)
async def login(
    token_data: TokenLoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):

    service = AuthServices(db)

    result = await service.login_with_token(token_data.id_token)

    response.set_cookie(
        key="access_token",
        value=result["access_token"],
        httponly=True,
        secure=settings.COOKIE_SECURE,          
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/"
    )

    response.set_cookie(
        key="refresh_token",
        value=result["refresh_token"],
        httponly=True,
        secure=settings.COOKIE_SECURE,         
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path="/"
    )

    return result["user"]



@route.post("/logout")
async def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):

    refresh_token = request.cookies.get(
        "refresh_token"
    )

    if refresh_token:

        service = AuthServices(db)

        await service.logout(
            refresh_token
        )

    response.delete_cookie(
        key="access_token",
        path="/",
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        httponly=True
    )

    response.delete_cookie(
        key="refresh_token",
        path="/",
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        httponly=True
    )

    return {
        "message": "Logout successful"
    }

def _ensure_token_window(user: UserModel, db: Session) -> UserModel:
    now = datetime.now(timezone.utc)
    reset_at = user.tokens_reset_at
    if reset_at is not None and reset_at.tzinfo is None:
        reset_at = reset_at.replace(tzinfo=timezone.utc)

    if reset_at is None or now >= reset_at:
        limit = user.token_limit if user.token_limit and user.token_limit > 0 else DEFAULT_TOKEN_LIMIT
        user.token_limit = limit
        user.tokens = limit
        user.tokens_reset_at = now + timedelta(hours=TOKEN_RESET_HOURS)
        db.commit()
        db.refresh(user)
    return user


@route.get("/me", response_model=UserResponse)
async def get_me(
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = db.query(UserModel).filter(UserModel.id == current_user.id).first()
    if user:
        user = _ensure_token_window(user, db)
        return UserResponse.model_validate(user)
    return current_user



# @route.post("/refresh")
# async def refresh_token(
#     request: Request,
#     response: Response,
#     db: Session = Depends(get_db)
# ):
#     refresh_token = request.cookies.get("refresh_token")
#     if not refresh_token:
#         from fastapi import HTTPException
#         raise HTTPException(status_code=401, detail="Refresh token required")

#     service = AuthServices(db)
#     result = await service.refresh_access_token(refresh_token)

#     response.set_cookie(
#         key="access_token",
#         value=result["access_token"],
#         httponly=True,
#         secure=settings.COOKIE_SECURE,
#         samesite=settings.COOKIE_SAMESITE,
#         max_age=15 * 60,
#         path="/"
#     )

#     return {"status": "success", "user": result["user"]}




@route.post("/refresh")
async def refresh_token(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    print("=== REFRESH DEBUG ===")
    print("Cookies received:", request.cookies)
    print("Refresh token:", request.cookies.get("refresh_token"))

    refresh_token = request.cookies.get("refresh_token")

    if not refresh_token:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=401,
            detail="Refresh token required"
        )

    service = AuthServices(db)
    result = await service.refresh_access_token(refresh_token)

    response.set_cookie(
        key="access_token",
        value=result["access_token"],
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=15 * 60,
        path="/"
    )

    return {
        "status": "success",
        "user": result["user"]
    }
@route.get("/tokens/{user_id}")
async def get_user_tokens(
    user_id: UUID,
    db: Session = Depends(get_db),
):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user = _ensure_token_window(user, db)
    return {
        "user_id": str(user.id),
        "tokens": user.tokens,
        "token_limit": user.token_limit,
        "tokens_reset_at": user.tokens_reset_at.isoformat(),
    }


@route.post("/tokens/consume")
async def consume_user_tokens(
    payload: ConsumeTokensRequest,
    db: Session = Depends(get_db),
):
    user = db.query(UserModel).filter(UserModel.id == payload.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user = _ensure_token_window(user, db)
    amount = max(0, int(payload.tokens_used))

    if user.tokens <= 0:
        raise HTTPException(
            status_code=429,
            detail={
                "message": "Out of tokens. Please wait for your 5-hour token reset.",
                "tokens": 0,
                "token_limit": user.token_limit,
                "tokens_reset_at": user.tokens_reset_at.isoformat(),
            },
        )

    result = db.execute(
        text(
            """
            UPDATE users
            SET tokens = GREATEST(0, tokens - :amount)
            WHERE id = :user_id
            RETURNING tokens, token_limit, tokens_reset_at
            """
        ),
        {"amount": amount, "user_id": payload.user_id},
    ).first()
    db.commit()

    return {
        "status": "success",
        "tokens": result[0],
        "token_limit": result[1],
        "tokens_reset_at": result[2].isoformat() if result[2] else None,
    }