from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://trade_sim:trade_sim_dev_2024@db:5432/trade_sim_db"

    # JWT
    JWT_SECRET_KEY: str = "dev-secret-key-change-in-production-2024"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # AI API
    CLAUDE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    # 관세청 공공데이터 API
    CUSTOMS_API_KEY: str = ""
    CUSTOMS_API_BASE_URL: str = "http://apis.data.go.kr"

    # OAuth (Step 6.11에서 사용)
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    KAKAO_CLIENT_ID: str = ""
    KAKAO_CLIENT_SECRET: str = ""
    OAUTH_REDIRECT_BASE: str = "http://localhost:8001"

    # App
    APP_ENV: str = "development"
    BACKEND_URL: str = "http://localhost:8000"
    FRONTEND_URL: str = "http://localhost:3000"

    # Timezone
    TIMEZONE: str = "Asia/Seoul"  # KST 기준 (AI 평가 일일 횟수 리셋 등)

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000"  # 콤마 구분으로 여러 도메인 가능

    class Config:
        env_file = ".env"
        extra = "allow"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
