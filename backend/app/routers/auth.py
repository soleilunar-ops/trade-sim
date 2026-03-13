from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import httpx

from app.database import get_db
from app.config import get_settings
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from app.utils.auth import hash_password, verify_password, create_access_token, create_refresh_token
from app.utils.deps import get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])
settings = get_settings()


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # 이메일 중복 체크
    existing = await db.execute(select(User).where(User.email == req.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=req.email,
        password_hash=hash_password(req.password),
        name=req.name,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = create_refresh_token({"sub": str(user.id)})
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()
    if not user or not user.password_hash or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = create_refresh_token({"sub": str(user.id)})
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


# ────────────────────────────────────────
# OAuth: Google
# ────────────────────────────────────────

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"


@router.get("/google")
async def google_login():
    if not settings.GOOGLE_CLIENT_ID:
        raise HTTPException(400, "Google OAuth가 설정되지 않았습니다")
    redirect_uri = f"{settings.OAUTH_REDIRECT_BASE}/api/auth/google/callback"
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
    }
    url = f"{GOOGLE_AUTH_URL}?" + "&".join(f"{k}={v}" for k, v in params.items())
    return RedirectResponse(url)


@router.get("/google/callback")
async def google_callback(code: str, db: AsyncSession = Depends(get_db)):
    redirect_uri = f"{settings.OAUTH_REDIRECT_BASE}/api/auth/google/callback"

    # 코드 → 토큰 교환
    async with httpx.AsyncClient() as client:
        token_resp = await client.post(GOOGLE_TOKEN_URL, data={
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        })
    if token_resp.status_code != 200:
        return _oauth_error_redirect("Google 인증에 실패했습니다")

    token_data = token_resp.json()
    access_token = token_data.get("access_token")

    # 사용자 정보 조회
    async with httpx.AsyncClient() as client:
        user_resp = await client.get(
            GOOGLE_USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )
    if user_resp.status_code != 200:
        return _oauth_error_redirect("Google 사용자 정보를 가져올 수 없습니다")

    user_info = user_resp.json()
    google_id = user_info.get("sub")
    email = user_info.get("email")
    name = user_info.get("name", email.split("@")[0] if email else "User")

    jwt = await _oauth_login_or_register(db, "google", google_id, email, name)
    frontend_url = settings.ALLOWED_ORIGINS.split(",")[0].strip()
    return RedirectResponse(f"{frontend_url}/auth/callback?token={jwt}")


# ────────────────────────────────────────
# OAuth: Kakao
# ────────────────────────────────────────

KAKAO_AUTH_URL = "https://kauth.kakao.com/oauth/authorize"
KAKAO_TOKEN_URL = "https://kauth.kakao.com/oauth/token"
KAKAO_USERINFO_URL = "https://kapi.kakao.com/v2/user/me"


@router.get("/kakao")
async def kakao_login():
    if not settings.KAKAO_CLIENT_ID:
        raise HTTPException(400, "Kakao OAuth가 설정되지 않았습니다")
    redirect_uri = f"{settings.OAUTH_REDIRECT_BASE}/api/auth/kakao/callback"
    params = {
        "client_id": settings.KAKAO_CLIENT_ID,
        "redirect_uri": redirect_uri,
        "response_type": "code",
    }
    url = f"{KAKAO_AUTH_URL}?" + "&".join(f"{k}={v}" for k, v in params.items())
    return RedirectResponse(url)


@router.get("/kakao/callback")
async def kakao_callback(code: str, db: AsyncSession = Depends(get_db)):
    redirect_uri = f"{settings.OAUTH_REDIRECT_BASE}/api/auth/kakao/callback"

    # 코드 → 토큰 교환
    async with httpx.AsyncClient() as client:
        token_resp = await client.post(KAKAO_TOKEN_URL, data={
            "grant_type": "authorization_code",
            "client_id": settings.KAKAO_CLIENT_ID,
            "client_secret": settings.KAKAO_CLIENT_SECRET,
            "redirect_uri": redirect_uri,
            "code": code,
        })
    if token_resp.status_code != 200:
        return _oauth_error_redirect("Kakao 인증에 실패했습니다")

    token_data = token_resp.json()
    access_token = token_data.get("access_token")

    # 사용자 정보 조회
    async with httpx.AsyncClient() as client:
        user_resp = await client.get(
            KAKAO_USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )
    if user_resp.status_code != 200:
        return _oauth_error_redirect("Kakao 사용자 정보를 가져올 수 없습니다")

    user_info = user_resp.json()
    kakao_id = str(user_info.get("id"))
    account = user_info.get("kakao_account", {})
    email = account.get("email", f"kakao_{kakao_id}@kakao.local")
    profile = account.get("profile", {})
    name = profile.get("nickname", f"카카오 사용자")

    jwt = await _oauth_login_or_register(db, "kakao", kakao_id, email, name)
    frontend_url = settings.ALLOWED_ORIGINS.split(",")[0].strip()
    return RedirectResponse(f"{frontend_url}/auth/callback?token={jwt}")


# ────────────────────────────────────────
# 공통 헬퍼
# ────────────────────────────────────────

async def _oauth_login_or_register(
    db: AsyncSession, provider: str, oauth_id: str, email: str, name: str
) -> str:
    """OAuth 사용자 조회/생성 후 JWT 반환."""
    # 1. oauth_id로 조회
    result = await db.execute(
        select(User).where(User.oauth_provider == provider, User.oauth_id == oauth_id)
    )
    user = result.scalar_one_or_none()

    if not user:
        # 2. 이메일로 기존 사용자 조회 (이메일 연결)
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if user:
            # 기존 이메일 사용자에 OAuth 연결
            user.oauth_provider = provider
            user.oauth_id = oauth_id
        else:
            # 3. 신규 생성
            user = User(
                email=email,
                name=name,
                password_hash=None,
                oauth_provider=provider,
                oauth_id=oauth_id,
            )
            db.add(user)

        await db.commit()
        await db.refresh(user)

    return create_access_token({"sub": str(user.id)})


def _oauth_error_redirect(message: str) -> RedirectResponse:
    """OAuth 에러 시 프론트 로그인 페이지로 리다이렉트."""
    frontend_url = settings.ALLOWED_ORIGINS.split(",")[0].strip()
    return RedirectResponse(f"{frontend_url}/auth/login?error={message}")
