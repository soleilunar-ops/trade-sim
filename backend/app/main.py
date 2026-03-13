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

    # 스케줄러 시작 (test 환경 제외)
    if settings.APP_ENV != "test":
        from app.services.scheduler import scheduler, register_jobs
        register_jobs()
        scheduler.start()
        print("⏰ 스케줄러 시작 (환율 동기화 + 캐시 정리)")

    yield

    # Shutdown
    if settings.APP_ENV != "test":
        from app.services.scheduler import scheduler as _scheduler
        _scheduler.shutdown(wait=False)
    print("🛑 서버 종료")


app = FastAPI(
    title="무역 실무 시뮬레이터 API",
    description="한국 무역업계 실무 업무플로우를 경험하는 시뮬레이터",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — 허용 도메인을 환경변수로 관리 (배포 시 .env에서 변경)
allowed_origins = [
    origin.strip()
    for origin in settings.ALLOWED_ORIGINS.split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Routers
from app.routers.auth import router as auth_router
from app.routers.profile import router as profile_router
from app.routers.tasks import router as tasks_router
from app.routers.chains import router as chains_router
from app.routers.scenarios import router as scenarios_router
from app.routers.submit import router as submit_router
from app.routers.guide import router as guide_router
from app.routers.sessions import router as sessions_router
from app.routers.external import router as external_router
from app.routers.reports import router as reports_router
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(tasks_router)
app.include_router(chains_router)
app.include_router(scenarios_router)
app.include_router(submit_router)
app.include_router(guide_router)
app.include_router(sessions_router)
app.include_router(external_router)
app.include_router(reports_router)


@app.get("/")
async def root():
    return {"message": "무역 실무 시뮬레이터 API", "status": "running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "env": settings.APP_ENV}
