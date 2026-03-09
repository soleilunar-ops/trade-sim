# 무역 실무 시뮬레이터 (Trade Practice Simulator)

한국 무역업계 전 직무 파트의 실무 업무플로우를 직접 경험하는 웹 시뮬레이터 플랫폼.

## 기술 스택
- **Backend**: FastAPI + PostgreSQL + JWT
- **Frontend**: Next.js + TypeScript + Tailwind + React Hook Form + Zustand
- **배포**: Vercel (프론트) + Railway (백엔드+DB)
- **AI 평가**: Claude/GPT API (비동기)

## 개발 환경 실행
```bash
docker-compose up -d
```

## 구조
- `backend/` — FastAPI 서버 (19 DB 테이블, 11 라우터, 7 서비스)
- `frontend/` — Next.js 앱 (13개 패널 컴포넌트, 조합형 레이아웃)
- `data/` — 시나리오 JSON, 태스크 정의, 레이아웃 설정
