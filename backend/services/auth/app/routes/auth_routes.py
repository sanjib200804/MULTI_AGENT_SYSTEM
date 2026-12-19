from fastapi import APIRouter, HTTPException, Request, Response, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.services.auth_services import AuthServices
from app.database.database import get_db
from app.schemas.user_schema import UserResponse, TokenLoginRequest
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

@route.get("/me")
async def get_me(
    current_user: UserResponse = Depends(get_current_user)
):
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
from uuid import UUID

@route.get("/get_message/{user_id}/{agent}")
async def deduct_user_credits(
    user_id: UUID,
    agent: str,
    db: Session = Depends(get_db)
):
    cost = 1
    result = db.execute(
        text(
            """
            UPDATE users
            SET credit = COALESCE(credit, 100) - :cost
            WHERE id = :user_id AND COALESCE(credit, 100) >= :cost
            RETURNING credit, "totalCredits"
            """
        ),
        {"cost": cost, "user_id": user_id},
    ).first()

    if not result:
        exists = db.execute(
            text("SELECT 1 FROM users WHERE id = :user_id"),
            {"user_id": user_id},
        ).first()
        if not exists:
            raise HTTPException(status_code=404, detail="User not found")
        raise HTTPException(status_code=402, detail="Insufficient credits")

    db.commit()

    return {
        "status": "success",
        "credits": result[0],
        "totalCredits": result[1],
    }