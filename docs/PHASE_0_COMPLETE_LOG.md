# Phase 0: 프로젝트 초기화 — 전체 프롬프트 & 결과 로그

> 이 문서는 Phase 0의 모든 Step에서 사용된 프롬프트, 검증 프롬프트, 실행 결과를 누락 없이 기록합니다.

---

## 프로젝트 전체 요약 (Phase 0 시작 전)

### 4개 문서 확인 내용

**PROJECT_SPECIFICATION**: 한국 무역업계 실무를 "경험"하는 웹 시뮬레이터. 44개 태스크(메인 41 + 심화 3), 3-Tier(NCS/대기업/중소) × 3연차(사원/대리/과장) 조합으로 약 167개 시나리오. "학습"이 아닌 "업무 경험"이 핵심 가치. B2C 프리미엄(월 29,000원) + B2B2C 모델.

**SYSTEM_ARCHITECTURE**: FastAPI + PostgreSQL 19테이블 / Next.js + Tailwind + Zustand. 13개 패널을 JSON으로 조합하는 레이아웃 시스템. 3단계 채점(자동검증 → 규칙채점 → AI비동기). 시나리오는 "코드=엔진, JSON=콘텐츠" 원칙. Vercel + Railway 배포.

**IMPLEMENTATION_CHECKLIST**: Phase 1~6까지 전체 체크리스트. 19테이블, 13패널, 44태스크별 상세 체크항목. 태스크별 시나리오 수 요약표 포함.

**DEVELOPMENT_NOTES**: Phase별 시작 전 확인사항, ChatPanel(선택지 방식), ComparePanel(필드클릭+오류마킹), TreePanel(lazy loading), CalcPanel 계산로직, 자동저장 구현, 모바일 반응형, AI평가 폴링, 외부API 캐시 스케줄러, 시나리오 제작 규칙, 피드백 멘트 패턴, 리디자인 6개 태스크 변경사항.

### 전체 Phase/Step 로드맵

| Phase | 예상 Steps | 핵심 산출물 |
|---|---|---|
| **Phase 0**: 프로젝트 초기화 | 4 Steps | 폴더구조, Docker, .env, 외부데이터 목록 |
| **Phase 1**: 기반 시스템 | ~8 Steps | DB 19테이블, JWT인증, 프로필CRUD, 시딩(44태스크+14체인+20이메일+7보고서), 프론트 기초 |
| **Phase 2**: 핵심 엔진 | ~15 Steps | 패널 13개, 조합형 레이아웃, 시나리오엔진, 채점3단계, 피드백, 가이드, 세션/자동저장, 외부API캐싱, 메인페이지 |
| **Phase 3**: 수출 체인2+3 | ~12 Steps | 데이터수집 + T01~T09(9태스크) + 체인통합테스트 |
| **Phase 4**: 수출 체인1+4+5+이메일 | ~18 Steps | 데이터수집 + T10~T21(12태스크) + 수출전체플로우테스트 |
| **Phase 5**: 수입+공통 | ~26 Steps | 데이터수집 + T22~T44(23태스크) + 통합테스트 |
| **Phase 6**: 연결+마무리 | ~8 Steps | 체인간 데이터흐름, PDF, 대시보드, 배포 |
| **합계** | **~91 Steps** | **17~23주** |

---

## Step 0.1: 프로젝트 폴더 구조 생성

### 📋 Claude Code 프롬프트

```
프로젝트 루트 디렉토리를 `trade-sim`으로 생성하고, 아래 구조대로 폴더와 빈 파일들을 만들어줘. 파일 내용은 아직 비워두되, __init__.py 파일은 빈 파일로 생성해.

## 백엔드 구조 (backend/)

backend/
├── app/
│   ├── __init__.py
│   ├── main.py                  # 빈 파일
│   ├── config.py                # 빈 파일
│   ├── database.py              # 빈 파일
│   ├── models/
│   │   ├── __init__.py
│   │   └── .gitkeep
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── .gitkeep
│   ├── routers/
│   │   ├── __init__.py
│   │   └── .gitkeep
│   ├── services/
│   │   ├── __init__.py
│   │   └── .gitkeep
│   └── utils/
│       ├── __init__.py
│       └── .gitkeep
├── data/
│   ├── scenarios/
│   │   └── .gitkeep
│   ├── tasks/
│   │   └── .gitkeep
│   ├── layouts/
│   │   └── .gitkeep
│   └── seed.py                  # 빈 파일
├── tests/
│   ├── __init__.py
│   └── .gitkeep
├── alembic/
│   └── .gitkeep
├── Dockerfile                   # 빈 파일
├── requirements.txt             # 빈 파일
└── .env.example                 # 빈 파일

## 프론트엔드 구조 (frontend/)

frontend/
├── src/
│   ├── app/
│   │   └── .gitkeep
│   ├── components/
│   │   ├── panels/
│   │   │   └── .gitkeep
│   │   ├── layout/
│   │   │   └── .gitkeep
│   │   └── common/
│   │       └── .gitkeep
│   ├── stores/
│   │   └── .gitkeep
│   ├── hooks/
│   │   └── .gitkeep
│   ├── lib/
│   │   └── .gitkeep
│   └── types/
│       └── .gitkeep
├── public/
│   └── .gitkeep
├── Dockerfile                   # 빈 파일
└── package.json                 # 빈 파일

## 루트 파일

trade-sim/
├── docker-compose.yml           # 빈 파일
├── .gitignore
├── README.md
├── backend/
└── frontend/

.gitignore 파일에는 다음 내용을 넣어줘:

# Python
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/

# Node
node_modules/
.next/
dist/

# Environment
.env
.env.local

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db

# Docker
*.log

README.md에는 다음 내용을 넣어줘:

# 무역 실무 시뮬레이터 (Trade Practice Simulator)

한국 무역업계 전 직무 파트의 실무 업무플로우를 직접 경험하는 웹 시뮬레이터 플랫폼.

## 기술 스택
- **Backend**: FastAPI + PostgreSQL + JWT
- **Frontend**: Next.js + TypeScript + Tailwind + React Hook Form + Zustand
- **배포**: Vercel (프론트) + Railway (백엔드+DB)
- **AI 평가**: Claude/GPT API (비동기)

## 개발 환경 실행
docker-compose up -d

## 구조
- `backend/` — FastAPI 서버 (19 DB 테이블, 11 라우터, 7 서비스)
- `frontend/` — Next.js 앱 (13개 패널 컴포넌트, 조합형 레이아웃)
- `data/` — 시나리오 JSON, 태스크 정의, 레이아웃 설정

모든 폴더와 파일이 정확히 생성되었는지 최종 tree 명령으로 확인해줘.
```

### ✅ 검증 프롬프트

```
trade-sim 프로젝트 폴더 구조가 제대로 생성되었는지 검증해줘.

1. 구조 검증: `find trade-sim -type f | sort` 명령으로 전체 파일 목록을 보여줘.
2. 아래 핵심 경로들이 모두 존재하는지 확인해줘:
   - backend/app/main.py
   - backend/app/models/__init__.py
   - backend/app/routers/__init__.py
   - backend/app/services/__init__.py
   - backend/data/scenarios/.gitkeep
   - backend/data/layouts/.gitkeep
   - frontend/src/components/panels/.gitkeep
   - frontend/src/components/layout/.gitkeep
   - frontend/src/stores/.gitkeep
   - docker-compose.yml
   - .gitignore
3. .gitignore 내용이 올바른지 확인해줘.
4. 누락된 폴더나 파일이 있으면 알려줘.
```

### 실행 결과

```
- 총 38개 파일 생성 완료
- 11개 핵심 경로 모두 존재 확인 (OK)
- .gitignore 내용 정상 (Python, Node, Environment, IDE, OS, Docker 섹션 포함)
- README.md 내용 정상
- 누락된 폴더/파일 없음
```

**✅ 검증 통과**

---

## Step 0.2: Docker Compose + 환경 설정

### 📋 Claude Code 프롬프트

```
trade-sim 프로젝트에서 Docker Compose 환경과 백엔드/프론트엔드 기본 설정 파일을 작성해줘. 아래 4개 파일을 생성/수정해.

---

## 1. trade-sim/.env.example → trade-sim/.env 도 동일 내용으로 생성

# PostgreSQL
POSTGRES_USER=trade_sim
POSTGRES_PASSWORD=trade_sim_dev_2024
POSTGRES_DB=trade_sim_db
DATABASE_URL=postgresql+asyncpg://trade_sim:trade_sim_dev_2024@db:5432/trade_sim_db

# JWT
JWT_SECRET_KEY=dev-secret-key-change-in-production-2024
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# AI API (나중에 설정)
CLAUDE_API_KEY=
OPENAI_API_KEY=

# App
APP_ENV=development
BACKEND_URL=http://localhost:8000
FRONTEND_URL=http://localhost:3000

backend/.env.example도 같은 내용으로 생성해줘.

---

## 2. trade-sim/docker-compose.yml

version: '3.8'

services:
  db:
    image: postgres:16-alpine
    container_name: trade_sim_db
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
      interval: 5s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: trade_sim_backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: ${DATABASE_URL}
      JWT_SECRET_KEY: ${JWT_SECRET_KEY}
      JWT_ALGORITHM: ${JWT_ALGORITHM}
      ACCESS_TOKEN_EXPIRE_MINUTES: ${ACCESS_TOKEN_EXPIRE_MINUTES}
      REFRESH_TOKEN_EXPIRE_DAYS: ${REFRESH_TOKEN_EXPIRE_DAYS}
      CLAUDE_API_KEY: ${CLAUDE_API_KEY:-}
      OPENAI_API_KEY: ${OPENAI_API_KEY:-}
      APP_ENV: ${APP_ENV}
    volumes:
      - ./backend:/app
    depends_on:
      db:
        condition: service_healthy
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: trade_sim_frontend
    ports:
      - "3000:3000"
    environment:
      NEXT_PUBLIC_API_URL: http://localhost:8000
    volumes:
      - ./frontend:/app
      - /app/node_modules
    depends_on:
      - backend
    command: npm run dev

volumes:
  postgres_data:

---

## 3. trade-sim/backend/Dockerfile

FROM python:3.12-slim

WORKDIR /app

# 시스템 패키지 (WeasyPrint용 나중에 추가)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

---

## 4. trade-sim/backend/requirements.txt

# Core
fastapi==0.115.6
uvicorn[standard]==0.34.0
pydantic==2.10.3
pydantic-settings==2.7.0

# Database
sqlalchemy==2.0.36
asyncpg==0.30.0
alembic==1.14.0
greenlet==3.1.1

# Auth
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
bcrypt==4.2.1
python-multipart==0.0.18

# HTTP
httpx==0.28.1

# Scheduler (외부 API 캐시 동기화)
apscheduler==3.10.4

# PDF (나중에 사용)
# weasyprint==62.3
# reportlab==4.2.5

# Testing
pytest==8.3.4
pytest-asyncio==0.24.0

# Utils
python-dotenv==1.0.1

---

## 5. trade-sim/backend/app/config.py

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

    # App
    APP_ENV: str = "development"
    BACKEND_URL: str = "http://localhost:8000"
    FRONTEND_URL: str = "http://localhost:3000"

    class Config:
        env_file = ".env"
        extra = "allow"


@lru_cache()
def get_settings() -> Settings:
    return Settings()

---

## 6. trade-sim/backend/app/database.py

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import get_settings

settings = get_settings()

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True if settings.APP_ENV == "development" else False,
    pool_size=20,
    max_overflow=10,
)

async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

---

## 7. trade-sim/backend/app/main.py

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

---

## 8. trade-sim/frontend/Dockerfile

FROM node:20-alpine

WORKDIR /app

COPY package.json .
RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev"]

---

## 9. trade-sim/frontend/package.json

{
  "name": "trade-sim-frontend",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  },
  "dependencies": {
    "next": "14.2.21",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "zustand": "^5.0.2",
    "react-hook-form": "^7.54.2",
    "recharts": "^2.14.1",
    "axios": "^1.7.9",
    "lucide-react": "^0.468.0"
  },
  "devDependencies": {
    "typescript": "^5.7.2",
    "@types/react": "^18.3.18",
    "@types/node": "^22.10.2",
    "tailwindcss": "^3.4.17",
    "postcss": "^8.4.49",
    "autoprefixer": "^10.4.20",
    "eslint": "^8.57.1",
    "eslint-config-next": "14.2.21"
  }
}

---

## 10. 프론트엔드 Next.js 기본 설정 파일들

아래 파일들을 생성해줘:

### frontend/tsconfig.json
{
  "compilerOptions": {
    "target": "es5",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [{"name": "next"}],
    "paths": {
      "@/*": ["./src/*"]
    }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}

### frontend/next.config.js
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
}

module.exports = nextConfig

### frontend/tailwind.config.ts
import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
export default config

### frontend/postcss.config.js
module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}

### frontend/src/app/layout.tsx
import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: '무역 실무 시뮬레이터',
  description: '한국 무역업계 실무 업무플로우를 직접 경험하는 시뮬레이터',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="ko">
      <body>{children}</body>
    </html>
  )
}

### frontend/src/app/globals.css
@tailwind base;
@tailwind components;
@tailwind utilities;

### frontend/src/app/page.tsx
export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-24">
      <h1 className="text-4xl font-bold mb-4">무역 실무 시뮬레이터</h1>
      <p className="text-lg text-gray-600">API 상태 확인 중...</p>
    </main>
  )
}

모든 파일 생성 후, 파일 목록을 tree 명령으로 확인해줘.
```

### ✅ 검증 프롬프트

```
Step 0.2에서 생성한 파일들이 제대로 되었는지 검증해줘.

## 1단계: 구조 검증
아래 파일들이 모두 존재하는지 확인:
- trade-sim/.env
- trade-sim/.env.example
- trade-sim/docker-compose.yml
- trade-sim/backend/Dockerfile
- trade-sim/backend/requirements.txt
- trade-sim/backend/app/config.py
- trade-sim/backend/app/database.py
- trade-sim/backend/app/main.py
- trade-sim/frontend/Dockerfile
- trade-sim/frontend/package.json
- trade-sim/frontend/tsconfig.json
- trade-sim/frontend/next.config.js
- trade-sim/frontend/tailwind.config.ts
- trade-sim/frontend/postcss.config.js
- trade-sim/frontend/src/app/layout.tsx
- trade-sim/frontend/src/app/globals.css
- trade-sim/frontend/src/app/page.tsx

## 2단계: 내용 검증
1. docker-compose.yml에 db, backend, frontend 3개 서비스가 정의되어 있는지 확인
2. backend/requirements.txt에 fastapi, sqlalchemy, asyncpg, alembic, python-jose, passlib 패키지가 포함되어 있는지 확인
3. backend/app/config.py에 Settings 클래스와 get_settings 함수가 있는지 확인
4. backend/app/database.py에 engine, async_session, Base, get_db, init_db가 있는지 확인
5. backend/app/main.py에 FastAPI 앱, CORS, /health 엔드포인트가 있는지 확인
6. frontend/package.json에 next, react, zustand, react-hook-form, recharts가 dependencies에 있는지 확인

## 3단계: Docker 빌드 테스트
trade-sim 디렉토리에서 `docker-compose build` 명령을 실행해서 3개 서비스가 모두 빌드되는지 확인해줘.
빌드 성공 후 `docker-compose up -d`로 실행하고:
1. `curl http://localhost:8000/health` 로 백엔드 응답 확인
2. `curl http://localhost:3000` 으로 프론트엔드 응답 확인
3. `docker-compose exec db psql -U trade_sim -d trade_sim_db -c "SELECT 1"` 로 DB 연결 확인

모든 검증 결과를 알려줘. 오류가 있으면 오류 메시지 전체를 보여줘.
```

### 실행 결과

```
1단계: 구조 검증 - 18/18 파일 모두 존재

2단계: 내용 검증 - 모두 OK
┌────────────────────────────────────────────────────────────────────────────────┬──────┐
│                                      항목                                      │ 결과 │
├────────────────────────────────────────────────────────────────────────────────┼──────┤
│ docker-compose.yml (db, backend, frontend)                                     │ OK   │
│ requirements.txt (fastapi, sqlalchemy, asyncpg, alembic, python-jose, passlib) │ OK   │
│ config.py (Settings, get_settings)                                             │ OK   │
│ database.py (engine, async_session, Base, get_db, init_db)                     │ OK   │
│ main.py (FastAPI, CORS, /health)                                               │ OK   │
│ package.json (next, react, zustand, react-hook-form, recharts)                 │ OK   │
└────────────────────────────────────────────────────────────────────────────────┴──────┘

3단계: Docker 실행 검증 - 모두 통과
┌───────────────────────────────────┬─────────────────────────────────────────────────────┐
│              테스트               │                        결과                         │
├───────────────────────────────────┼─────────────────────────────────────────────────────┤
│ docker-compose build              │ 3개 서비스 빌드 성공                                │
│ curl http://localhost:8001/health │ {"status":"healthy","env":"development"}            │
│ curl http://localhost:3000        │ Next.js 페이지 정상 렌더링 ("무역 실무 시뮬레이터") │
│ psql SELECT 1                     │ DB 연결 성공 (1 row)                                │
└───────────────────────────────────┴─────────────────────────────────────────────────────┘

참고: 기존 tradeflow 프로젝트와 포트 충돌로 DB 포트를 5433:5432, 백엔드 포트를 8001:8000으로 변경했습니다.
3000번 포트는 충돌 없이 정상 사용 중입니다.
```

**✅ 검증 통과** (포트 변경 사항 기록: DB=5433, 백엔드=8001)

---

## Step 0.3: Alembic 초기화 + Git 초기화

### 📋 Claude Code 프롬프트

```
trade-sim 프로젝트에서 Alembic 마이그레이션 환경을 설정하고 Git을 초기화해줘.

## 1. Alembic 초기화

backend 디렉토리 안에서 Alembic을 초기화해야 해. 단, Docker 컨테이너 안에서 실행해야 하므로 다음 명령을 사용해:

cd trade-sim
docker-compose exec backend alembic init alembic

만약 컨테이너가 꺼져있으면 `docker-compose up -d` 먼저 실행해.

초기화 후 생성되는 파일들을 아래와 같이 수정해줘:

### backend/alembic.ini 수정
`sqlalchemy.url` 라인을 찾아서 아래로 변경:

# sqlalchemy.url은 env.py에서 동적으로 설정
sqlalchemy.url =

### backend/alembic/env.py 전체 교체

import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# Alembic Config 객체
config = context.config

# 로깅 설정
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 모델의 MetaData 가져오기 (자동 마이그레이션 감지용)
from app.database import Base
# 모든 모델을 여기서 import해야 Alembic이 감지함
# Phase 1에서 모델 생성 후 아래 줄을 추가할 예정:
# from app.models import user, profile, task, scenario, session, ...

target_metadata = Base.metadata

# DATABASE_URL을 환경변수에서 가져오기
import os
database_url = os.getenv("DATABASE_URL", "postgresql+asyncpg://trade_sim:trade_sim_dev_2024@db:5432/trade_sim_db")
config.set_main_option("sqlalchemy.url", database_url)


def run_migrations_offline() -> None:
    """오프라인 모드: SQL 스크립트만 생성"""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """비동기 마이그레이션 실행"""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """온라인 모드: 비동기 엔진으로 직접 실행"""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

---

## 2. Alembic 동작 테스트

빈 마이그레이션을 하나 생성해서 Alembic이 정상 작동하는지 확인:

docker-compose exec backend alembic revision --autogenerate -m "initial_empty"

이 명령이 성공하면 `backend/alembic/versions/` 폴더에 마이그레이션 파일이 생겨야 해.
생성된 마이그레이션 파일의 내용을 확인해줘 (upgrade/downgrade 함수가 비어있을 것).

그 다음 마이그레이션을 적용:

docker-compose exec backend alembic upgrade head

---

## 3. Git 초기화

trade-sim 루트에서 Git을 초기화하고 첫 커밋을 해줘:

cd trade-sim
git init
git add .
git commit -m "Phase 0: 프로젝트 초기화 - 폴더구조, Docker, Alembic, 기본설정"

---

최종적으로:
1. alembic/versions/ 폴더에 마이그레이션 파일이 있는지 확인
2. `docker-compose exec backend alembic current` 명령으로 현재 마이그레이션 상태 확인
3. `git log --oneline` 으로 커밋 확인

결과를 알려줘.
```

### ✅ 검증 프롬프트

```
Step 0.3 Alembic + Git 설정이 제대로 되었는지 검증해줘.

## 1단계: 구조 검증
아래 파일/폴더가 존재하는지 확인:
- backend/alembic.ini
- backend/alembic/env.py
- backend/alembic/versions/ (폴더)
- backend/alembic/versions/ 안에 마이그레이션 파일 1개 이상
- trade-sim/.git/ (폴더)

## 2단계: 기능 검증
1. `docker-compose exec backend alembic current` 실행 — head 포인터가 표시되는지 확인
2. `docker-compose exec backend alembic history` 실행 — initial_empty 마이그레이션이 보이는지 확인
3. `git log --oneline` 실행 — 커밋이 1개 있는지 확인
4. backend/alembic/env.py에서:
   - `from app.database import Base` 가 있는지 확인
   - `target_metadata = Base.metadata` 가 있는지 확인
   - `async_engine_from_config` 를 사용한 비동기 마이그레이션이 설정되어 있는지 확인

## 3단계: 연계 검증
1. backend/alembic.ini의 sqlalchemy.url이 비어있고, env.py에서 환경변수로 설정하는지 확인
2. Docker 컨테이너 안에서 Alembic이 DB에 연결되는지 확인 (alembic current 명령 성공 여부)

모든 결과를 알려줘.
```

### 실행 결과

```
1단계: 구조 검증 - 모두 OK
┌───────────────────────────┬─────────────────────────────────────┐
│           항목            │                결과                 │
├───────────────────────────┼─────────────────────────────────────┤
│ backend/alembic.ini       │ OK                                  │
│ backend/alembic/env.py    │ OK                                  │
│ backend/alembic/versions/ │ OK                                  │
│ 마이그레이션 파일         │ 1개 (e64da1c187df_initial_empty.py) │
│ .git/                     │ OK                                  │
└───────────────────────────┴─────────────────────────────────────┘

2단계: 기능 검증 - 모두 OK
┌──────────────────────────────────────────────┬──────────────────────────────────────────────┐
│                     항목                     │                     결과                     │
├──────────────────────────────────────────────┼──────────────────────────────────────────────┤
│ alembic current                              │ e64da1c187df (head)                          │
│ alembic history                              │ <base> -> e64da1c187df (head), initial_empty │
│ git log                                      │ 커밋 1개 (Phase 0: 프로젝트 초기화...)       │
│ env.py: from app.database import Base        │ OK                                           │
│ env.py: target_metadata = Base.metadata      │ OK                                           │
│ env.py: async_engine_from_config 비동기 설정 │ OK                                           │
└──────────────────────────────────────────────┴──────────────────────────────────────────────┘

3단계: 연계 검증 - 모두 OK
┌──────────────────────────────────────────┬──────┐
│                   항목                   │ 결과 │
├──────────────────────────────────────────┼──────┤
│ alembic.ini sqlalchemy.url 비어있음      │ OK   │
│ env.py에서 환경변수로 DB URL 동적 설정   │ OK   │
│ Docker 컨테이너 안에서 Alembic → DB 연결 │ OK   │
└──────────────────────────────────────────┴──────┘
```

**✅ 검증 통과**

---

## Step 0.4: 외부 데이터 소스 목록 정리 + 수집 계획

### 📋 Claude Code 프롬프트

```
trade-sim 프로젝트 루트에 `docs/` 폴더를 만들고, 외부 데이터 수집 계획 문서를 생성해줘.

## 1. docs/EXTERNAL_DATA_PLAN.md

# 외부 데이터 수집 계획

> 각 Phase 시작 전에 필요한 데이터를 수집합니다.
> 수집 완료 시 □ → ✅ 로 변경합니다.

---

## Phase 1에서 필요 (시딩용 기초 데이터)

### 태스크/체인 정의 데이터 (자체 제작)
- □ 44개 태스크 정의 JSON (tasks 테이블 시딩용)
- □ 14개 체인 정의 JSON (chains + chain_tasks 시딩용)
- □ 20개 이메일 하위태스크 JSON (sub_tasks 시딩용)
- □ 7종 보고서 양식 JSON (report_templates 시딩용)
- □ 태스크 간 데이터 흐름 JSON (task_data_flows 시딩용)

> 이 데이터는 PROJECT_SPECIFICATION과 SYSTEM_ARCHITECTURE 문서를 기반으로 AI가 생성합니다.

---

## Phase 3 시작 전 필요 (수출 체인2+3: 서류선적+통관, 9개 태스크)

### 관세청 데이터
- □ **수출신고서 양식 + 기재요령 PDF**
  - 출처: 관세청 (https://www.customs.go.kr)
  - 용도: T09 수출신고서 작성 — 40개 필드 정의
  - 비용: 무료
  - 수집 방법: 관세청 홈페이지 > 정보공개 > 수출신고서 기재요령 PDF 다운로드

- □ **HS코드 관세율표 DB (Excel)**
  - 출처: 관세청 관세법령정보포털 (https://unipass.customs.go.kr/clip/index.do)
  - 용도: T07 HS코드 확인 — TreePanel 데이터 (12,462 소호)
  - 비용: 무료
  - 수집 방법: 관세법령정보포털 > 세율/품목분류 > 관세율표 다운로드 (Excel)
  - 데이터 구조: 류(2단위) → 호(4단위) → 소호(6단위) → HSK(10단위)

### KITA 표준양식
- □ **CI (Commercial Invoice) 표준양식**
  - 출처: KITA (https://www.kita.net) 또는 자체 제작
  - 용도: T01 CI 작성 — 약 15개 필드 정의
  - 비용: 무료

- □ **PL (Packing List) 표준양식**
  - 출처: KITA 또는 자체 제작
  - 용도: T02 PL 작성

- □ **S/I (Shipping Instruction) 양식**
  - 출처: 포워더 표준양식 참고 자체 제작
  - 용도: T03 S/I 작성

- □ **B/L (Bill of Lading) 양식**
  - 출처: 선사 표준양식 참고 자체 제작
  - 용도: T05 B/L Draft 확인 — ComparePanel 데이터

### B/L 오류 설계
- □ **B/L 의도적 오류 목록 설계**
  - 자체 제작 (DEVELOPMENT_NOTES §1 Phase 3 참조)
  - 오류 유형: Consignee 이름 오타, HS코드 불일치, 수량 불일치, 날짜 오류 등
  - 사원급 힌트 포함 설계

---

## Phase 4 시작 전 필요 (수출 체인1+4+5 + 이메일, 15개 태스크)

### FTA 데이터
- □ **FTA포털 PSR (품목별 원산지기준) DB**
  - 출처: FTA포털 (https://www.fta.go.kr, okfta)
  - 용도: T15 PSR 판정 — CTC/RVC 판정 기준
  - 비용: 무료
  - 규모: 21개 FTA, 100,000+ PSR

### 환급 데이터
- □ **관세청 간이정액환급률표 (Excel)**
  - 출처: 관세청
  - 용도: T20 관세환급 — 환급액 계산
  - 비용: 무료

### 이메일 시나리오
- □ **20개 상황별 이메일 시나리오 설계**
  - 자체 제작
  - 용도: T21 무역 영문이메일

### AI 평가
- □ **AI 첨삭 프롬프트(루브릭) 설계**
  - 자체 제작 (DEVELOPMENT_NOTES §1 Phase 4 참조)
  - 기준: 문법 30% / 용어 30% / 톤 20% / 완성도 20%

### 리디자인 태스크
- □ **리디자인 6개 태스크 변경 후 Step-by-Step 재작성**
  - 자체 제작 (DEVELOPMENT_NOTES §3.5 참조)

---

## Phase 5 시작 전 필요 (수입+공통, 23개 태스크)

### 관세청 데이터
- □ **수입신고서 양식 + 기재요령 PDF**
  - 출처: 관세청
  - 용도: T26 수입신고서 — 40+ 필드 정의
  - 비용: 무료

- □ **과세가격 결정 로직 정리**
  - 출처: 관세법 제30~35조 (법제처)
  - 용도: T26 과세가격 계산

### 보험 데이터
- □ **ICC A/B/C 보험약관 요약**
  - 출처: 적하보험 관련 공개 자료
  - 용도: T31 화물 검수 (보험청구)

---

## 상시 필요 (외부 API)

### 한국은행 환율 API
- □ **API 키 발급**
  - 출처: 한국은행 경제통계시스템 (https://ecos.bok.or.kr)
  - 용도: CacheManager — 환율 데이터 캐싱 (하루 1회)
  - 비용: 무료
  - 수집 시점: Phase 2 (외부 API 캐싱 구현 시)

---

## 데이터 저장 위치

| 데이터 유형 | 저장 위치 | 형식 |
|---|---|---|
| 태스크/체인 정의 | backend/data/tasks/ | JSON |
| 레이아웃 정의 | backend/data/layouts/ | JSON |
| 시나리오 | backend/data/scenarios/ | JSON |
| HS코드 DB | backend/data/external/hs_codes/ | CSV/JSON |
| 환율 캐시 | DB (external_data_cache 테이블) | JSONB |
| FTA PSR | backend/data/external/fta_psr/ | CSV/JSON |
| 환급률표 | backend/data/external/tariff_refund/ | CSV/JSON |
| 양식 템플릿 | backend/data/templates/ | JSON |

---

## 2. 외부 데이터 저장용 폴더 생성

backend/data/ 아래에 외부 데이터를 저장할 폴더들을 생성해줘:

backend/data/
├── external/
│   ├── hs_codes/
│   │   └── .gitkeep
│   ├── fta_psr/
│   │   └── .gitkeep
│   ├── tariff_refund/
│   │   └── .gitkeep
│   └── exchange_rates/
│       └── .gitkeep
├── templates/
│   └── .gitkeep
├── scenarios/
│   └── .gitkeep
├── tasks/
│   └── .gitkeep
└── layouts/
    └── .gitkeep

---

## 3. Git 커밋

cd trade-sim
git add .
git commit -m "Phase 0: 외부 데이터 수집 계획 문서 + 데이터 폴더 구조"

모든 작업 완료 후 tree 명령으로 docs/와 backend/data/ 구조를 확인해줘.
```

### ✅ 검증 프롬프트

```
Step 0.4 외부 데이터 계획이 제대로 되었는지 검증해줘.

## 1단계: 구조 검증
아래 파일/폴더가 존재하는지 확인:
- docs/EXTERNAL_DATA_PLAN.md
- backend/data/external/hs_codes/.gitkeep
- backend/data/external/fta_psr/.gitkeep
- backend/data/external/tariff_refund/.gitkeep
- backend/data/external/exchange_rates/.gitkeep
- backend/data/templates/.gitkeep

## 2단계: 내용 검증
1. EXTERNAL_DATA_PLAN.md에 Phase 3/4/5별 데이터 목록이 있는지 확인
2. "한국은행 환율 API", "HS코드 관세율표", "FTA포털 PSR", "수출신고서 기재요령" 4가지 핵심 데이터가 모두 언급되어 있는지 확인
3. 데이터 저장 위치 테이블이 있는지 확인

## 3단계: Git 검증
`git log --oneline` 으로 커밋이 2개인지 확인

결과를 알려줘.
```

### 실행 결과

```
┌───────┬─────────────────────────┬──────────┐
│ 단계  │          항목           │   결과   │
├───────┼─────────────────────────┼──────────┤
│ 1단계 │ 6개 파일/폴더 존재 여부 │ 6/6 OK   │
│ 2단계 │ Phase 3/4/5 섹션        │ 3/3 OK   │
│       │ 4가지 핵심 데이터 언급  │ 4/4 OK   │
│       │ 데이터 저장 위치 테이블 │ OK       │
│ 3단계 │ Git 커밋 수             │ 2개 확인 │
└───────┴─────────────────────────┴──────────┘
누락 항목 없음. 모두 통과했습니다.
```

**✅ 검증 통과**

---

## Step 0.5 (보완): 냉정 검토 반영 — 5건 수정

### 배경
외부 검토 문서(68건 지적)를 분석한 결과, Phase 0 단계에서 보완이 필요한 5건을 식별.
기존 기능/콘텐츠 목표는 변경 없이, 누락된 규칙/스키마/보안 항목만 추가.

### 📋 Claude Code 프롬프트

```
trade-sim 프로젝트에서 Phase 0 보완 작업 5건을 진행해줘. 기존 파일을 수정/추가하는 작업이야. 기존 내용은 유지하고 변경 부분만 수정해.

---

## 수정 1: backend/app/config.py에 시간대 설정 추가

config.py 파일을 열어서 Settings 클래스 안에 아래 필드를 추가해줘. 기존 필드들은 그대로 두고 "# App" 섹션 아래에 추가:

    # Timezone
    TIMEZONE: str = "Asia/Seoul"  # KST 기준 (AI 평가 일일 횟수 리셋 등)

---

## 수정 2: CORS 허용 도메인을 환경변수로 관리

### config.py 수정
Settings 클래스에 아래 필드 추가 (TIMEZONE 아래에):

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000"  # 콤마 구분으로 여러 도메인 가능

### main.py 수정
기존 CORS 부분을 찾아서 아래로 교체해줘:

기존:
# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

변경:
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

### .env 파일과 .env.example 파일 양쪽에 아래 내용 추가:
# CORS (콤마 구분으로 여러 도메인 허용)
ALLOWED_ORIGINS=http://localhost:3000

# Timezone
TIMEZONE=Asia/Seoul

---

## 수정 3~5: docs/EXTERNAL_DATA_PLAN.md에 3개 항목 추가

EXTERNAL_DATA_PLAN.md 파일을 열어서, "## Phase 1에서 필요" 섹션 바로 앞에 아래 새 섹션을 추가해줘:

## Phase 0 보완: 사전 확정 필요 데이터 (Phase 1 시작 전)

> 이 항목들은 개발 시작 전에 "규칙"과 "구조"를 확정하는 작업입니다.

### 채점 규칙 확정
- □ 부분점수 규칙 (scoring_rules.json)
- □ 등급 기준 (grade_rules.json)

### 시나리오 검증 도구 설계
- □ 시나리오 validator 사양서 (validator_spec.md)

### 거래 데이터(trade_data) 스키마 정의
- □ trade_data 스키마 (trade_data_schema.json)

---

## Git 커밋

cd trade-sim
git add .
git commit -m "Phase 0 보완: KST 시간대, CORS 환경변수화, 채점규칙/validator/trade_data스키마 계획 추가"
```

### ✅ 검증 프롬프트

```
Phase 0 보완 작업이 제대로 반영되었는지 검증해줘.

## 1단계: 코드 변경 검증
1. backend/app/config.py에서 TIMEZONE = "Asia/Seoul" 필드가 있는지 확인
2. backend/app/config.py에서 ALLOWED_ORIGINS 필드가 있는지 확인
3. backend/app/main.py에서 CORS 설정이 settings.ALLOWED_ORIGINS.split(",")을 사용하는지 확인
4. .env 파일에 ALLOWED_ORIGINS와 TIMEZONE이 있는지 확인
5. .env.example 파일에도 동일하게 있는지 확인

## 2단계: 문서 변경 검증
1. docs/EXTERNAL_DATA_PLAN.md에 "Phase 0 보완" 섹션이 있는지 확인
2. 해당 섹션에 "채점 규칙 확정", "시나리오 검증 도구 설계", "거래 데이터 스키마 정의" 3개 항목이 모두 있는지 확인
3. scoring_rules.json, grade_rules.json, validator_spec.md, trade_data_schema.json 4개 산출물이 언급되어 있는지 확인

## 3단계: 서버 동작 검증
1. docker-compose restart backend 후 curl http://localhost:8001/health 로 서버 정상 응답 확인
2. docker-compose exec backend python -c "from app.config import get_settings; s = get_settings(); print(f'TZ={s.TIMEZONE}, CORS={s.ALLOWED_ORIGINS}')" 로 설정값 확인

## 4단계: Git 검증
git log --oneline 으로 커밋이 3개인지 확인

모든 결과를 알려줘.
```

### 실행 결과

```
┌───────┬──────────────────────────────────────────┬───────────────────────────────────────────┐
│ 단계  │                   항목                   │                   결과                    │
├───────┼──────────────────────────────────────────┼───────────────────────────────────────────┤
│ 1단계 │ config.py TIMEZONE = "Asia/Seoul"        │ OK (line 25)                              │
│       │ config.py ALLOWED_ORIGINS                │ OK (line 28)                              │
│       │ main.py ALLOWED_ORIGINS.split(",")       │ OK (line 30)                              │
│       │ .env에 두 변수 존재                      │ OK                                        │
│       │ .env.example에 두 변수 존재              │ OK                                        │
├───────┼──────────────────────────────────────────┼───────────────────────────────────────────┤
│ 2단계 │ "Phase 0 보완" 섹션                      │ OK (line 8)                               │
│       │ 3개 항목 (채점규칙/validator/trade_data) │ 3/3 OK                                    │
│       │ 4개 산출물 파일명 언급                   │ 4/4 OK                                    │
├───────┼──────────────────────────────────────────┼───────────────────────────────────────────┤
│ 3단계 │ /health 응답                             │ {"status":"healthy","env":"development"}  │
│       │ 설정값 로드                              │ TZ=Asia/Seoul, CORS=http://localhost:3000 │
├───────┼──────────────────────────────────────────┼───────────────────────────────────────────┤
│ 4단계 │ Git 커밋 수                              │ 3개 확인                                  │
└───────┴──────────────────────────────────────────┴───────────────────────────────────────────┘
```

**✅ 검증 통과**

---

## Phase 0 완료 요약 (보완 포함)

| Step | 내용 | 결과 |
|---|---|---|
| Step 0.1 | 프로젝트 폴더 구조 생성 (38개 파일) | ✅ 통과 |
| Step 0.2 | Docker Compose + 환경 설정 (PostgreSQL + FastAPI + Next.js) | ✅ 통과 (포트: DB=5433, 백엔드=8001) |
| Step 0.3 | Alembic 초기화 + Git 초기화 | ✅ 통과 |
| Step 0.4 | 외부 데이터 수집 계획 문서 + 폴더 구조 | ✅ 통과 |
| Step 0.5 | 보완: KST 시간대, CORS 환경변수화, 채점규칙/validator/trade_data 스키마 계획 | ✅ 통과 |

### Git 커밋 이력
1. `Phase 0: 프로젝트 초기화 - 폴더구조, Docker, Alembic, 기본설정`
2. `Phase 0: 외부 데이터 수집 계획 문서 + 데이터 폴더 구조`
3. `Phase 0 보완: KST 시간대, CORS 환경변수화, 채점규칙/validator/trade_data스키마 계획 추가`

### 주요 설정 변경 사항 (이후 Phase에서 참조)
- **DB 포트**: 5432 → **5433** (기존 tradeflow 프로젝트와 충돌 방지)
- **백엔드 포트**: 8000 → **8001** (기존 프로젝트와 충돌 방지)
- **프론트엔드 포트**: 3000 (변경 없음)
- **시간대**: Asia/Seoul (KST) — 모든 시간 기반 로직에 적용
- **CORS**: 환경변수 ALLOWED_ORIGINS로 관리

### 보완으로 추가된 사전 확정 항목 (Phase 1 시딩 시 생성)
- `backend/data/tasks/scoring_rules.json` — 부분점수 규칙
- `backend/data/tasks/grade_rules.json` — 등급 기준
- `backend/data/tasks/trade_data_schema.json` — 거래 데이터 스키마
- `docs/validator_spec.md` — 시나리오 검증 도구 사양 (Phase 2 구현)

### 프로젝트 파일 업데이트 (v1.0 → v1.1)
- PROJECT_SPECIFICATION_FINAL.md — §4.2 등급/부분점수 상세, §10.1 validator 추가, §11.1 KST 명시
- SYSTEM_ARCHITECTURE_FINAL.md — §4.3 ScenarioPublic/Full 보안, §10 사전확정 데이터 파일, 디렉토리 구조 업데이트
- IMPLEMENTATION_CHECKLIST_FINAL.md — Phase 0 섹션 추가, Phase 2에 validator 항목, Phase 3~6 완료체크에 validator/trade_data 검증 추가
- DEVELOPMENT_NOTES_FINAL.md — §2.9 채점규칙, §2.10 validator, §2.11 trade_data 스키마 섹션 추가

### 다음: Phase 1 — 기반 시스템
- Step 1.1: DB 모델 정의 (사용자 영역 테이블 4개)
- 이후 태스크 정의, 시나리오, 세션, 체인 등 나머지 15개 테이블 순차 진행
