from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import get_settings
from app.database import init_db

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 무역 실무 시뮬레이터 서버 시작")
    await init_db()
    yield
    # Shutdown
    print("🛑 서버 종료")


app = FastAPI(
    title="무역 실무 시뮬레이터 API",
    description="한국 무역업계 실무 업무플로우를 경험하는 시뮬레이터",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "무역 실무 시뮬레이터 API", "status": "running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "env": settings.APP_ENV}
