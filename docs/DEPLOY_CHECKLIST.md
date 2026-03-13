# 배포 체크리스트

## 1. 사전 준비

### GitHub 리포지토리
```bash
git remote add origin <GITHUB_URL>
git push -u origin master
```

### GitHub Secrets 설정
| Secret | 용도 |
|---|---|
| VERCEL_TOKEN | Vercel 배포 토큰 |
| VERCEL_ORG_ID | Vercel 조직 ID |
| VERCEL_PROJECT_ID | Vercel 프로젝트 ID |
| RAILWAY_TOKEN | Railway 배포 토큰 |

---

## 2. Vercel 배포 (프론트엔드)

| 항목 | 값 |
|---|---|
| Root Directory | frontend |
| Framework | Next.js |
| Build Command | npm run build |
| Output Directory | .next |

### 환경변수
```
NEXT_PUBLIC_API_URL=https://<railway-backend-url>
NEXT_PUBLIC_APP_NAME=무역 실무 시뮬레이터
```

---

## 3. Railway 배포 (백엔드 + DB)

| 항목 | 값 |
|---|---|
| Root Directory | backend |
| Start Command | uvicorn app.main:app --host 0.0.0.0 --port $PORT |
| PostgreSQL | Railway 서비스 추가 |

### 환경변수
```
DATABASE_URL=<Railway PostgreSQL URL>
JWT_SECRET_KEY=<생성한 시크릿 (openssl rand -hex 32)>
APP_ENV=production
ALLOWED_ORIGINS=https://<vercel-url>
FRONTEND_URL=https://<vercel-url>
BACKEND_URL=https://<railway-url>
CLAUDE_API_KEY=<있으면>
CUSTOMS_API_KEY=<관세청 API 키>
GOOGLE_CLIENT_ID=<있으면>
GOOGLE_CLIENT_SECRET=<있으면>
KAKAO_CLIENT_ID=<있으면>
KAKAO_CLIENT_SECRET=<있으면>
OAUTH_REDIRECT_BASE=https://<railway-url>
```

---

## 4. 배포 후 초기 설정

```bash
# Alembic 마이그레이션
railway run alembic upgrade head

# 기초 데이터 시딩 (순서대로)
railway run python -m scripts.seed
railway run python -m scripts.seed_hs_data
# Phase 3~5 시나리오 시드 스크립트 순차 실행
```

---

## 5. 수동 검증 체크리스트

### 인증
- [ ] 이메일 회원가입 → 로그인 → 대시보드 이동
- [ ] Google OAuth (설정된 경우) → 로그인 성공
- [ ] Kakao OAuth (설정된 경우) → 로그인 성공
- [ ] 로그아웃 → 로그인 페이지 이동

### 프로필
- [ ] 프로필 생성 (NCS x 사원)
- [ ] 프로필 전환
- [ ] 대시보드에 프로필 정보 반영

### 태스크 수행 (핵심 5개)
- [ ] T01 CI 작성: 시나리오 로딩 → 양식 기입 → 제출 → A등급
- [ ] T09 수출신고서: 필드 기입 → 계산 필드 자동 계산 → 등급
- [ ] T21 이메일: 이메일 작성 → AI 첨삭 (CLAUDE_API_KEY 설정 시)
- [ ] T26 수입신고서: 45필드 → 과세가격 → 세액 확인
- [ ] T37 클레임: 선택지 대화 → 이메일 작성 → 등급

### 데이터 흐름
- [ ] PI 작성 후 CI에서 auto_fill 확인
- [ ] 수입계약 후 LC 개설에서 데이터 참조 확인

### 대시보드
- [ ] 전체 현황 카드 표시
- [ ] 체인별 진행률 바
- [ ] PieChart 등급 분포
- [ ] RadarChart 파트별 역량
- [ ] 다음 추천 태스크

### 포트폴리오
- [ ] /portfolio 페이지 접근
- [ ] PDF 다운로드 → 한글 정상 + 차트 정상

### UX
- [ ] 로딩 시 Skeleton UI 표시
- [ ] 프로필 없을 때 EmptyState 표시
- [ ] 자동저장 상태 표시
- [ ] 모바일 반응형 (크롬 DevTools)

### 보안
- [ ] 브라우저 DevTools Network 탭에서 scenarios 응답에 answer_keys 없음
- [ ] JWT 만료 후 자동 로그아웃
- [ ] CORS: 허용된 도메인만 접근 가능
