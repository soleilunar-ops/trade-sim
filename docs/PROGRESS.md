# 무역 실무 시뮬레이터 — 진행 상태

> 이 파일은 trade-sim/docs/PROGRESS.md에 위치합니다.
> 매 Step 완료 시 Claude Code가 자동으로 업데이트합니다.
> 새 채팅에서 이 파일을 읽으면 현재 진행 상태를 알 수 있습니다.

---

## 현재 상태

**현재 Phase**: Phase 6 완료 (프로젝트 완성)
**마지막 완료 Step**: Step 6.16: Phase 6 통합 완료 + 최종 문서화
**다음 진행할 Step**: — (프로젝트 완료)
**마지막 업데이트**: 2026-03-13

---

## 환경 설정

| 항목 | 값 | 비고 |
|---|---|---|
| 프로젝트 루트 | trade-sim/ | |
| DB 포트 | 5433 | 기존 프로젝트 충돌 방지 |
| 백엔드 포트 | 8001 | 기존 프로젝트 충돌 방지 |
| 프론트엔드 포트 | 3000 | |
| 시간대 | Asia/Seoul (KST) | |
| Docker 상태 | 실행 중 | docker-compose up -d |

---

## Phase별 완료 현황

### Phase 0: 프로젝트 초기화 ✅
- [x] Step 0.1: 폴더 구조 (38개 파일)
- [x] Step 0.2: Docker + 환경 설정
- [x] Step 0.3: Alembic + Git
- [x] Step 0.4: 외부 데이터 수집 계획
- [x] Step 0.5: 보완 (KST, CORS, 채점규칙/validator/trade_data)

### Phase 1: 기반 시스템 ✅
- [x] Step 1.1: DB 모델 — 사용자 영역 (4 테이블)
- [x] Step 1.2: DB 모델 — 태스크 정의 영역 (7 테이블)
- [x] Step 1.3: DB 모델 — 시나리오/세션/기타 (8 테이블)
- [x] Step 1.4: Alembic 마이그레이션 (19 테이블 + 인덱스)
- [x] Step 1.5: JWT 인증 시스템
- [x] Step 1.6: 프로필 CRUD API
- [x] Step 1.7: 기초 데이터 시딩 (규칙 JSON + 44태스크 + 14체인 + 하위태스크 + 보고서)
- [x] Step 1.8: 프론트엔드 기초
- [x] Step 1.9: Phase 1 통합 테스트 + Git 커밋

### Phase 2: 핵심 엔진 ✅
- [x] Step 2.1: Pydantic 스키마 21개 (task/scenario/session/submit/chain) — ScenarioPublic 보안 검증 완료
- [x] Step 2.2: 태스크/체인 조회 API (tasks 5개 + chains 4개 엔드포인트)
- [x] Step 2.3: 시나리오 조회 API (4개 엔드포인트, ScenarioPublic 보안 검증 완료)
- [x] Step 2.4: FormPanel 컴포넌트 (field_type 6종 + section 그룹화 + validation)
- [x] Step 2.5: DocViewerPanel 컴포넌트 (참조문서 뷰어 + 필드 하이라이트 + 탭 전환)
- [x] Step 2.6: GuidePanel 컴포넌트 (적응형 가이드 Lv1~3 + ON/OFF 토글)
- [x] Step 2.7: FeedbackPanel (등급배지+상대방반응+상세모달+AI평가) + ScenarioBar (브리핑+긴급배지+접기/펼치기)
- [x] Step 2.8: 조합형 레이아웃 시스템 (PanelRegistry 13개 + DesktopLayout + MobileLayout + TaskLayout)
- [x] Step 2.9: 태스크 작업 화면 페이지 (page.tsx + taskStore + Scenario타입 + API확장)
- [x] Step 2.9a: Phase 2a 코드 리뷰 통과 — 백엔드(스키마21·라우터5·모델정합성)·프론트(타입4·스토어3·패널13·페이지)·보안·Docker 전항목 이슈 없음
- [x] Step 2.10: ScenarioEngine (로딩/매칭/데이터주입 5메서드)
- [x] Step 2.11: EvaluationEngine 1단계 (auto_validate 형식 검증)
- [x] Step 2.12: EvaluationEngine 2단계 (rule_evaluate 부분점수 6종)
- [x] Step 2.13: EvaluationEngine 등급 결정 (calc_grade + override)
- [x] Step 2.14: FeedbackGenerator (등급별 피드백 선택 + 오류 요약)
- [x] Step 2.15: POST /submit API (채점 파이프라인 통합 + 결과 저장)
- [x] Step 2.16: GuideEngine (레벨 조회/조절) + guide API + submit 연동
- [x] Step 2.17: TradeDataManager + 세션 API (자동저장/복원/trade_data) + submit 연동
- [x] Step 2.18: ComparePanel (좌우 문서 대조 + 오류 마킹 + 가이드 힌트)
- [x] Step 2.19: CalcPanel (FTA RVC/관세/환율/Demurrage 계산)
- [x] Step 2.20: TreePanel (HS코드 4계층 트리 + 검색 + FormPanel 연동)
- [x] Step 2.21: EmailEditorPanel (To/Subject/Body + 무역 템플릿 + 가이드 연동)
- [x] Step 2.22: ChatPanel (시나리오 선택지 네고 + events 트리 분기)
- [x] Step 2.23: ChartPanel + ReportPanel + EventBar — Phase 2c 완료 (패널 13개 전체 구현)
- [x] Step 2.24: AIEvaluator (BackgroundTasks + 재시도3회 + 일3회 제한)
- [x] Step 2.25: CacheManager + 외부 API (환율/HS코드/FTA PSR 캐싱)
- [x] Step 2.26: Scenario Validator 스크립트 (6항목 검증)
- [x] Step 2.27: 메인 페이지 (dashboard/flow/part/result)
- [x] Step 2.28: Phase 2 통합 테스트 + Git 커밋

### Phase 3: 수출 체인2+3 ✅
- [x] Step 3.0: 데이터 수집 + 사전 준비
- [x] Step 3.1: T01 CI 작성 (완전체)
- [x] Step 3.2: 건너뜀 (Step 3.1에서 9종 전부 완료)
- [x] Step 3.3: T02 PL 작성 (1시나리오, 36가이드, 5매핑)
- [x] Step 3.4: T03 SI 작성 (4시나리오, 42가이드, 8매핑)
- [x] Step 3.5: T04 CLP 작성 (2시나리오, 33가이드, 3매핑)
- [x] Step 3.6: T05 BL 확인 (6시나리오, 45가이드, 8매핑)
- [x] Step 3.7: T06 선적통지 작성 (1시나리오, 21가이드, 4매핑)
- [x] Step 3.8: T07 HS코드 확인 (6시나리오, 21가이드, 0매핑)
- [x] Step 3.9: T08 수출요건 확인 (2시나리오, 18가이드, 1매핑)
- [x] Step 3.10: T09 수출신고서 작성 (9시나리오, 63가이드, 8매핑)
- [x] Step 3.11: 체인2 플로우 테스트 (6태스크 A/100)
- [x] Step 3.12: 체인3 플로우 테스트 (3태스크 A/100)
- [x] Step 3.13: 크로스체인 + Phase 3 통합 (9태스크 전체 통과, validator 40/40)

### Phase 4: 수출 체인1+4+5 + 이메일 ✅
- [x] Step 4.0: 데이터 수집 (스키마+필드+레이아웃+플로우+AI루브릭)
- [x] Step 4.1: T10 해외시장조사
- [x] Step 4.2: T11 바이어 선별+팔로업
- [x] Step 4.3: T12 PI 작성 + 가격 네고
- [x] Step 4.4: T13 수출계약 검토
- [x] Step 4.5: T14 오더관리
- [x] Step 4.6: T15 PSR 판정
- [x] Step 4.7: T16 원산지확인서 수집
- [x] Step 4.8: T17 C/O 발급
- [x] Step 4.9: T18 서류세트 구성
- [x] Step 4.10: T19 대금수령/은행네고
- [x] Step 4.11: T20 관세환급
- [x] Step 4.12: T21 무역 영문이메일 (20상황)
- [x] Step 4.13~4.16: 체인 통합 테스트 + Phase 4 완료

### Phase 5: 수입 + 공통 ✅
- [x] Step 5.0: 데이터 수집 + 스키마 확장 + DB 마이그레이션(T40용)
- [x] Step 5.1: T22 수입계약 + 결제조건 (3종)
- [x] Step 5.2: T23 L/C 개설 / T/T 송금 (4종)
- [x] Step 5.3: T24 구매확인서 (1종)
- [x] Step 5.4: T25 수입요건 확인 (3종)
- [x] Step 5.5: T26 수입신고서 + 과세가격 + 세액 (9종, 45필드)
- [x] Step 5.6: T27 보세화물 관리 (1종)
- [x] Step 5.7: T28 화물 추적 + 이슈 (2종)
- [x] Step 5.8: T29 D/O 교환 + 내륙운송 (2종)
- [x] Step 5.9: T30 Demurrage 관리 (2종)
- [x] Step 5.10: T31 화물 검수/보험청구 (2종)
- [x] Step 5.11: T32 수입 회계처리 (2종)
- [x] Step 5.12: T33 수입원가 분석 보고 (2종)
- [x] Step 5.13: T34 환노출 분석 (3종)
- [x] Step 5.14: T35 선물환 헤지 (3종)
- [x] Step 5.15: T36 외국환거래 신고 (1종)
- [x] Step 5.16: T37 클레임 대응 (6종)
- [x] Step 5.17: T38 원산지 검증 대응 (2종)
- [x] Step 5.18: T39 전시회 후속 업무 (3종)
- [x] Step 5.19: T40 실적분석/보고 (6종, 연차별 다른 UI)
- [x] Step 5.20: T41 휴면 바이어 재활성화 (1종)
- [x] Step 5.21: T42 인증수출자 자체평가 (1종)
- [x] Step 5.22: T43 수정신고/경정청구 (2종)
- [x] Step 5.23: T44 사업계획서 (2종)
- [x] Step 5.24: 수입 체인A→B→C→D 플로우 테스트
- [x] Step 5.25: 공통/심화 모듈 테스트
- [x] Step 5.26: Phase 5 통합 + Git 커밋

### Phase 6: 체인 연결 + 마무리 ✅
- [x] Step 6.0: 사전 점검 + 관세청 API 연동 기반 설정
- [x] Step 6.1: 관세청 API 3개 연동 (환율/실적/세관장확인)
- [x] Step 6.2: HS코드 496개 시드 + FTA PSR 6개 시드 + TreePanel API 연동
- [x] Step 6.3: APScheduler — 관세환율 주간 동기화 + 캐시 정리
- [x] Step 6.4: 크로스 체인 매핑 보완 + default_data 생성
- [x] Step 6.5: AI 평가 완전 구현 — Claude Haiku (이메일+보고서)
- [x] Step 6.6: reports 라우터 + portfolio_settings API + 스키마
- [x] Step 6.7: 포트폴리오 PDF — WeasyPrint + matplotlib 레이더 차트
- [x] Step 6.8: 대시보드 완전 교체 — 집계 API 3개 + Recharts 차트 + 8섹션 UI
- [x] Step 6.9: /portfolio 미리보기+다운로드 + /settings 페이지
- [x] Step 6.10: UX 마무리 — Skeleton/Toast/EmptyState/AutoSave + 에러 처리
- [x] Step 6.11: OAuth 소셜 로그인 (Google/Kakao)
- [x] Step 6.12: 5개 서비스 단위 테스트 — pytest 45케이스
- [x] Step 6.13: 수출/수입 전체 관통 테스트 — 44태스크 ALL PASS
- [x] Step 6.14: 계산 검증 + 177개 validator + 보안 + pytest 45 ALL PASS
- [x] Step 6.15: 배포 설정 — CI/CD GitHub Actions + .env.example 정리
- [x] Step 6.16: Phase 6 통합 완료 + 최종 문서화 + Git tag v1.0.0

---

## Git 커밋 이력

| # | 메시지 | Phase |
|---|---|---|
| 1 | Phase 0: 프로젝트 초기화 - 폴더구조, Docker, Alembic, 기본설정 | 0 |
| 2 | Phase 0: 외부 데이터 수집 계획 문서 + 데이터 폴더 구조 | 0 |
| 3 | Phase 0 보완: KST 시간대, CORS 환경변수화, 채점규칙/validator/trade_data스키마 계획 추가 | 0 |
| 4 | Phase 1: 기반 시스템 완성 - DB 19테이블, JWT인증, 프로필CRUD, 시딩44태스크, 프론트기초 | 1 |
| 5 | fix: align all models with SYSTEM_ARCHITECTURE original SQL design | 1 |
| 6 | Phase 2: Pydantic 스키마 21개 생성 (ScenarioPublic 보안 분리) | 2 |
| 7 | Step 2.2: 태스크/체인 조회 API — 9개 엔드포인트 | 2 |
| 8 | Step 2.3: 시나리오 조회 API — 4개 엔드포인트 (ScenarioPublic 보안) | 2 |
| 9 | Step 2.4: FormPanel 컴포넌트 + TaskField 타입 + formStore | 2 |
| 10 | Step 2.5: DocViewerPanel + FieldMapping/ReferenceDoc 타입 | 2 |
| 11 | Step 2.6: GuidePanel + GuideText 타입 + guideStore | 2 |
| 12 | Step 2.7: FeedbackPanel + ScenarioBar + submit 타입 | 2 |
| 13 | Step 2.8: 조합형 레이아웃 시스템 (PanelRegistry+Desktop+Mobile+TaskLayout) | 2 |
| 14 | Step 2.9: 태스크 작업 화면 페이지 (page+taskStore+Scenario타입+API확장) | 2 |
| 15 | Step 2.10: ScenarioEngine (로딩/매칭/데이터주입) | 2 |
| 16 | Step 2.11: EvaluationEngine 1단계 (auto_validate) | 2 |
| 17 | Step 2.12: EvaluationEngine 2단계 (rule_evaluate + 부분점수) | 2 |
| 18 | Step 2.13: EvaluationEngine 등급 결정 (calc_grade + override) | 2 |
| 19 | Step 2.14: FeedbackGenerator (등급별 피드백 선택 + 오류 요약) | 2 |
| 20 | Step 2.15: POST /submit API (채점 파이프라인 통합 + 결과 저장) | 2 |
| 21 | Step 2.16: GuideEngine + guide API + submit 연동 | 2 |
| 22 | Step 2.17: TradeDataManager + 세션 API + submit 연동 | 2 |
| 23 | Step 2.18: ComparePanel (좌우 대조 + 오류 마킹) | 2 |
| 24 | Step 2.19: CalcPanel (계산 시트 4종) | 2 |
| 25 | Step 2.20: TreePanel (HS코드 트리 + 검색) | 2 |
| 26 | Step 2.21: EmailEditorPanel (이메일 에디터 + 템플릿) | 2 |
| 27 | Step 2.22: ChatPanel (선택지 네고) | 2 |
| 28 | Step 2.23: ChartPanel + ReportPanel + EventBar (패널 13개 완료) | 2 |
| 29 | Step 2.24: AIEvaluator (BackgroundTasks + 재시도 + 일 제한) | 2 |
| 30 | Step 2.25: CacheManager + 외부 API (환율/HS코드/FTA PSR) | 2 |
| 31 | Step 2.26: Scenario Validator (6항목 검증 스크립트) | 2 |
| 32 | Step 2.27: 메인 페이지 (dashboard/flow/part/result) | 2 |
| 33 | Step 2.28: Phase 2 통합 테스트 (Phase 2 완료) | 2 |
| 34 | Step 3.0: 데이터 수집 + 사전 준비 (CI 15필드, 108필드, 11플로우, BL오류설계) | 3 |
| 35 | Step 3.1: T01 CI 작성 완전체 (9시나리오, 45가이드, 11매핑) | 3 |
| 36 | Step 3.3~3.10: T02~T09 시나리오 전체 (31시나리오, 279가이드, 37매핑) | 3 |
| 37 | Hotfix: ScenarioPublic JSONB 타입 + NEXT_PUBLIC_API_URL 포트 수정 | 3 |
| 38 | Step 3.11~3.13: 체인 통합 테스트 + Phase 3 완료 | 3 |
| 39 | Pre-Phase 4: DocViewerPanel 서류 템플릿 + 2-col 레이아웃 + 인라인 가이드 | 3→4 |
| 40 | Step 4.0: Phase 4 데이터 수집 — 스키마 24키, 필드 120, 플로우 13, 레이아웃 12, AI 루브릭 | 4 |
| 41 | Step 4.1: T10 해외시장조사 — 3시나리오, 30가이드, MARKET_DATA 템플릿 | 4 |
| 42 | Step 4.2: T11 바이어 선별+팔로업 — 2시나리오, 24가이드, 2매핑, 명함 5장 | 4 |
| 43 | Step 4.3: T12 PI 작성+네고 — 9시나리오, 42가이드, ChatPanel 네고 트리 | 4 |
| 44 | Step 4.4~4.5: T13 수출계약+T14 오더관리 — 15시나리오, 75가이드, 8매핑 | 4 |
| 45 | Step 4.6~4.11: T15~T20 일괄 — 39시나리오, 186가이드, PSR/OC/CO/DOC_SET/PAYMENT/DRAWBACK | 4 |
| 46 | Step 4.12: T21 무역 영문이메일 — 20시나리오(sub_task), 15가이드, AI 루브릭 연동 | 4 |
| 47 | Step 4.13~4.16: Phase 4 체인 통합 테스트 — 21태스크 ALL PASS, 114시나리오, 24플로우 | 4 |
| 48 | Step 5.0: Phase 5 데이터 수집 + 스키마 확장 + DB 마이그레이션 | 5 |
| 49 | Step 5.1: T22 수입계약 시드 — 3시나리오, 48가이드, 8매핑, 1플로우 | 5 |
| 50 | Step 5.2: T23 L/C 개설 + T/T 송금 — 4시나리오, 28필드, 54가이드 + _extract_option_values 버그 수정 | 5 |
| 51 | Step 5.3: T24 구매확인서 — 1시나리오, 11필드, 33가이드, 5매핑 | 5 |
| 52 | Step 5.4~5.6: T25~T27 수입통관 시드 — 13시나리오, 65필드, 150가이드, 8매핑, 3플로우 | 5 |
| 53 | Step 5.7~5.9: T28~T30 물류·입고 시드 — 6시나리오, 30필드, 90가이드, 5매핑, 1플로우 | 5 |
| 54 | Step 5.10~5.12: T31~T33 정산 시드 — 6시나리오, 39필드, 114가이드, 7매핑, 2플로우 | 5 |
| 55 | Step 5.13~5.15: T34~T36 환율관리 시드 — 7시나리오, 31필드, 93가이드 | 5 |
| 56 | Step 5.16~5.18: T37~T39 이슈대응+전시 시드 — 11시나리오, 41필드, 123가이드 | 5 |
| 57 | Step 5.19~5.23: T40~T44 실적+심화 시드 — 12시나리오, 88필드, 264가이드 | 5 |
| 58 | Step 5.24~5.26: Phase 5 통합 테스트 + 완료 — 177시나리오, 44태스크, 전체 PASS | 5 |
| 59 | Step 6.0: 사전 점검 + 관세청 API 연동 기반 설정 (config 7개, packages 3개, xml_parser) | 6 |
| 60 | Step 6.1: 관세청 API 3개 연동 — 환율/실적/세관장확인 + Graceful Degradation | 6 |
| 61 | Step 6.2: HS코드 496개 시드 + FTA PSR 6개 시드 + TreePanel API 연동 | 6 |
| 62 | Step 6.3: APScheduler — 관세환율 주간 동기화 + 캐시 정리 | 6 |
| 63 | Step 6.4: 크로스 체인 매핑 보완 + default_data 생성 | 6 |
| 64 | Step 6.5: AI 평가 완전 구현 — Claude Haiku (이메일+보고서) | 6 |
| 65 | Step 6.6: reports 라우터 + portfolio_settings API + 스키마 | 6 |
| 66 | Step 6.7: 포트폴리오 PDF — WeasyPrint + matplotlib 레이더 차트 | 6 |
| 67 | Step 6.8: 대시보드 완전 교체 — 집계 API 3개 + Recharts 차트 + 8섹션 UI | 6 |
| 68 | Step 6.9: /portfolio 미리보기+다운로드 + /settings 페이지 | 6 |
| 69 | Step 6.10: UX 마무리 — Skeleton/Toast/EmptyState/AutoSave + 에러 처리 | 6 |
| 70 | Step 6.11: OAuth 소셜 로그인 (Google/Kakao) — DB+백엔드+프론트 | 6 |
| 71 | Step 6.12: 5개 서비스 단위 테스트 — pytest 45케이스 | 6 |
| 72 | Step 6.13: 수출/수입 전체 관통 테스트 — 44태스크 ALL PASS | 6 |
| 73 | Step 6.14: 계산 검증 + 177개 validator + 보안 + pytest 45 ALL PASS | 6 |
| 74 | Step 6.15: 배포 설정 — CI/CD GitHub Actions + .env.example 정리 | 6 |
| 75 | Step 6.16: Phase 6 통합 완료 + 최종 문서화 + Git tag v1.0.0 | 6 |

---

## 알려진 이슈 / 변경사항

- 기존 tradeflow 프로젝트와 포트 충돌 → DB=5433, 백엔드=8001로 변경
- EvaluationEngine: 빈 문자열 비교 버그 수정 (submitted="" && expected="" → score=100)
- docker-compose.yml: NEXT_PUBLIC_API_URL 수정 (8000→8001, 브라우저에서 호스트 매핑 포트 사용)
- ScenarioPublic 스키마: JSONB 필드 타입 수정 (dict→Any, list[dict] 데이터 직렬화 오류 해결)

---

## Step 실행 로그

### Step 2.1: Pydantic 스키마 전체 정의 (2026-03-10)
- 생성/수정한 파일: backend/app/schemas/task.py, scenario.py, session.py, submit.py, chain.py
- 검증 결과: 통과 — 보안(answer_keys 미포함), 구조(5파일), import, DB 정합성 4항목 모두 통과
- 특이사항: 없음. DB 모델과 스키마 필드명 완전 일치 확인됨
- 다음 Step에 영향: 없음

### Step 2.2: 태스크/체인 조회 API (2026-03-10)
- 생성/수정한 파일: backend/app/routers/tasks.py (신규), backend/app/routers/chains.py (신규), backend/app/main.py (라우터 등록 추가)
- 검증 결과: 통과 — 9개 엔드포인트 전체 정상 응답 (tasks 44개, chains 14개, chain_tasks 6개, sub_tasks 20개 확인), 404 처리 정상
- 특이사항: 원안 대비 3건 보정 — (1) get_task_detail을 eager loading 방식으로 변경 (TaskDetailResponse 구조 일치), (2) get_chain_tasks에서 task_name 제거 (ChainTaskResponse에 없는 필드), (3) get_sub_tasks/get_chain_data_flows에 response_model 추가
- 다음 Step에 영향: 없음

### Step 2.3: 시나리오 조회 API (2026-03-10)
- 생성/수정한 파일: backend/app/routers/scenarios.py (신규), backend/app/main.py (라우터 등록 추가)
- 검증 결과: 통과 — 4개 엔드포인트 정상 응답, 404 처리 정상, 보안 검증 통과 (ScenarioPublic만 사용, answer_keys 미노출)
- 특이사항: 원안 대비 1건 보정 — /detail/{id} 라우트를 /{task_id}보다 먼저 정의하여 경로 충돌 방지 (FastAPI path parameter 우선순위 이슈)
- 다음 Step에 영향: 없음

### Step 2.4: FormPanel (2026-03-10)
- 생성/수정한 파일: frontend/src/components/panels/FormPanel.tsx (신규), frontend/src/types/task.ts (신규), frontend/src/stores/formStore.ts (신규)
- 검증 결과: 통과 — tsc 타입체크 통과, next build 성공, TaskField↔TaskFieldResponse 14필드 일치 확인
- 특이사항: 원안 TaskField 타입에 없던 is_critical, placeholder, help_text 3필드를 TaskFieldResponse 스키마에 맞춰 추가
- 다음 Step에 영향: 없음

### Step 2.5: DocViewerPanel (2026-03-10)
- 생성/수정한 파일: frontend/src/components/panels/DocViewerPanel.tsx (신규), frontend/src/types/task.ts (FieldMapping, ReferenceDoc 타입 추가)
- 검증 결과: 통과 — tsc 타입체크 통과, next build 성공, FieldMapping 4필드 DB·스키마·프론트 3중 정합성 확인
- 특이사항: ref 타입 HTMLDivElement→HTMLTableRowElement 수정 (tr 요소에 ref 할당하므로)
- 다음 Step에 영향: 없음

### Step 2.6: GuidePanel (2026-03-10)
- 생성/수정한 파일: frontend/src/components/panels/GuidePanel.tsx (신규), frontend/src/stores/guideStore.ts (신규), frontend/src/types/task.ts (GuideText 타입 추가)
- 검증 결과: 통과 — tsc 타입체크 통과, next build 성공, GuideText 3필드 DB·스키마·프론트 3중 정합성 확인
- 특이사항: 없음
- 다음 Step에 영향: 없음

### Step 2.7: FeedbackPanel + ScenarioBar (2026-03-10)
- 생성/수정한 파일: frontend/src/components/panels/FeedbackPanel.tsx (신규), frontend/src/components/panels/ScenarioBar.tsx (신규), frontend/src/types/submit.ts (신규)
- 검증 결과: 통과 — tsc 타입체크 통과, next build 성공
- 특이사항: 없음
- 다음 Step에 영향: 없음

### Step 2.8: 조합형 레이아웃 시스템 (2026-03-10)
- 생성/수정한 파일: frontend/src/components/layout/PanelRegistry.tsx (신규), DesktopLayout.tsx (신규), MobileLayout.tsx (신규), TaskLayout.tsx (신규), frontend/src/types/layout.ts (신규)
- 검증 결과: 통과 — tsc 타입체크 통과, next build 성공, task_layouts DB 컬럼(layout_desktop, layout_mobile, panel_config) 정합성 확인
- 특이사항: 미구현 패널 8개는 Placeholder 컴포넌트로 등록 (이름 표시 + "준비 중"). MobileLayout은 display:none 방식으로 unmount 방지 (폼 데이터 유지)
- 다음 Step에 영향: 없음

### Step 2.9: 태스크 작업 화면 페이지 (2026-03-10)
- 생성/수정한 파일: frontend/src/app/task/[taskId]/work/page.tsx (신규), frontend/src/stores/taskStore.ts (신규), frontend/src/types/scenario.ts (신규), frontend/src/lib/api.ts (getTaskDetail, getScenarios 추가)
- 검증 결과: 통과 — next build 성공, /task/[taskId]/work 라우트 4.17kB로 정상 등록
- 특이사항: TaskDetail.layouts의 layout_mobile 타입이 Record<string, any> | null이므로 MobileLayoutData로 타입 캐스팅 필요. 참조문서(reference_docs)는 배열/객체 모두 대응. 제출 버튼은 console.log만 (Step 2.15에서 API 연동 예정)
- 다음 Step에 영향: 없음

### Step 2.10: ScenarioEngine (2026-03-10)
- 생성/수정한 파일: backend/app/services/scenario_engine.py (신규)
- 검증 결과: 통과 — 10개 항목 전체 통과 (import, 시그니처5개, nested_value 6케이스, DB정합성 3테이블, staticmethod 5개, 보안, 기존라우터호환성, 기존코드상충없음)
- 특이사항: 원안 대비 2건 보정 — (1) tier_diff/year_diff는 tasks 테이블 컬럼이므로 Scenario.tier/career_level로 매칭, (2) TaskDataFlow.default_data 컬럼 미존재 → generate_default_data는 빈 dict 반환 (Phase 3에서 구체화 예정). 프로젝트 전체가 async이므로 AsyncSession + async 메서드로 구현
- 다음 Step에 영향: 없음

### Step 2.11: EvaluationEngine 1단계 (2026-03-10)
- 생성/수정한 파일: backend/app/services/evaluation_engine.py (신규)
- 검증 결과: 통과 — 8개 항목 전체 통과 (기존코드상충없음, import, 시그니처+static+async, 필수누락4건, 형식검증3건, 정상통과, 패턴검증, DB정합성5컬럼)
- 특이사항: 없음. task_fields 컬럼명(field_key, field_type, is_required, validation_rule, options) 전체 DB 모델과 일치. options JSONB 3가지 형식(배열/객체배열/dict) 모두 대응. rule_evaluate/calc_grade는 주석 placeholder로 남김 (Step 2.12~2.13 예정)
- 다음 Step에 영향: 없음

### Step 2.12: EvaluationEngine 2단계 (2026-03-10)
- 생성/수정한 파일: backend/app/services/evaluation_engine.py (수정 — rule_evaluate 추가)
- 검증 결과: 통과 — 9개 항목 전체 통과 (0.기존코드상충없음, 1.import+메서드유지, 2.시그니처+static+async, 3.text부분점수100/80/0, 4.number부분점수100/90/70/0, 5.HS코드100/80/50/20/0, 6.총점100.0+textarea=not_scored, 7.scoring_rules.json존재, 8.answer_keys컬럼존재)
- 특이사항: 1건 수정 — `field.is_critical` → `getattr(field, "is_critical", False)` 방어 처리 (is_critical 미보유 객체 대응). scoring_rules.json 구조와 완전 일치. answer_keys 단순/확장 형식 모두 대응. textarea는 score=null (not_scored). 편집거리 직접 구현 (외부 의존성 없음)
- 다음 Step에 영향: 없음

### Step 2.13: EvaluationEngine 등급 결정 (2026-03-10)
- 생성/수정한 파일: backend/app/services/evaluation_engine.py (수정 — calc_grade 추가, grade_rules.json 캐싱 로직 추가)
- 검증 결과: 통과 — 11개 항목 전체 통과 (0.기존코드상충없음+I/O형식일치, 1.3메서드존재, 2.시그니처+static+async, 3.A등급95→A, 4.B등급82→B, 5.필수누락→D강제, 6.중대2→C상한, 7.중대1+A→B, 8.D등급45→D, 9.grade_rules.json존재(4키), 10.summary6필드정합성)
- 특이사항: grade_rules.json의 override_rules(required_field_missing→D, major_errors_2_or_more→C_max) 2개 + 사양 명시 규칙(중대1+A→B) 1개 = 총 3개 override 규칙 적용. grade_rules.json 모듈 로딩 시 1회 캐싱 (scoring_rules.json과 동일 패턴)
- 다음 Step에 영향: 없음

### Step 2.14: FeedbackGenerator (2026-03-10)
- 생성/수정한 파일: backend/app/services/feedback_generator.py (신규)
- 검증 결과: 통과 — 8개 항목 전체 통과 (0.기존코드상충없음+신규파일+feedbacksJSONB호환, 1.import, 2.시그니처+static+async, 3.A→normal, 4.B→minor_error, 5.C/D→major_error+needs_revision, 6.None/빈dict/키누락방어, 7.error_summary구성(missing+format+incorrect+total))
- 특이사항: 없음. DB 접근 없는 순수 로직 서비스. scenarios.feedbacks JSONB 구조({normal/minor_error/major_error: {from, text}})와 정합. grade_rules.json의 feedback_mapping(A→normal, B→minor_error, C/D→major_error)과 일치
- 다음 Step에 영향: 없음

### Step 2.15: POST /submit API (2026-03-10)
- 생성/수정한 파일: backend/app/routers/submit.py (신규), backend/app/main.py (라우터 등록 추가)
- 검증 결과: 통과 — 8개 항목 전체 통과 (0.기존코드상충없음+URL충돌없음+동일인증패턴, 1.import+main등록, 2.엔드포인트2개(POST+GET), 3.TaskResult16컬럼, 4.UserProgress6컬럼, 5.서비스3개+메서드5개, 6.보안(answer_keys내부용+_strip_expected), 7.앱로딩OK). E2E 확인: CI_001→94.5점A등급, HS코드minor_error, 피드백정상, progress upsert정상, 403/404방어정상
- 특이사항: SubmitRequest 스키마(Step 2.1)에 task_id 포함되어 있으나 path parameter로도 전달됨 (라우터에서 path param 사용). score_rule 저장 시 expected 필드 제거 (_strip_expected). ai_status="skipped" 고정 (Step 2.24에서 AI 연동 예정). trade_data 업데이트는 TODO 주석 (Step 2.17)
- 다음 Step에 영향: 없음

### Step 2.16: GuideEngine + API (2026-03-10)
- 생성/수정한 파일: backend/app/services/guide_engine.py (신규), backend/app/routers/guide.py (신규), backend/app/main.py (라우터 등록), backend/app/routers/submit.py (GuideEngine.update_levels 연동)
- 검증 결과: 통과 — 7개 항목 전체 통과 (0.기존코드상충없음+신규2파일+URL충돌없음+TODO교체완료, 1.import+main등록, 2.get_levels·update_levels시그니처+static+async, 3.엔드포인트2개(GET+PUT), 4.UserGuideLevel6컬럼, 5.guide_level범위체크(0~3), 6.submit.py연동(import+호출+TODO교체)). E2E: 정답→레벨-1, 대오류→+1(cap3), 연속정답→누적감소
- 특이사항: 1건 수정 — submit.py에서 GuideEngine.update_levels()를 db.commit() 전으로 이동 (flush만으로는 별도 트랜잭션 필요). UserProfile에 guide_enabled 컬럼 없음 → toggle_guide는 클라이언트 측 관리 (서버는 echo). upsert는 pg_insert + on_conflict_do_update(index_elements) 사용 (constraint name이 auto-generated이므로)
- 다음 Step에 영향: 없음

### Step 2.17: TradeDataManager + 세션 API (2026-03-10)
- 생성/수정한 파일: backend/app/services/trade_data_manager.py (신규), backend/app/routers/sessions.py (신규), backend/app/main.py (라우터 등록), backend/app/routers/submit.py (TradeDataManager.update_trade_data 연동)
- 검증 결과: 통과 — 8개 항목 전체 통과 (0.기존코드상충없음+신규2파일+URL충돌없음+TODO전체교체, 1.import+main등록, 2.6메서드존재+static+async, 3.엔드포인트6개(POST+GET+PUT+draft PUT/GET+default-data), 4.TradeSession13컬럼정합, 5.trade_data_schema.json존재(version+top_level_keys+rules), 6.submit.py연동(import+update_trade_data호출+trade_data TODO 0건), 7.submit.py TODO전체정리완료). E2E: 세션생성→trade_data 13키, 자동저장+복원, Optimistic locking 409, submit→trade_data[ci] 연동 확인
- 특이사항: (1) trade_data_schema.json에서 top_level_keys 13개를 모듈 로딩 시 캐싱 (_INITIAL_TRADE_DATA). (2) _TASK_KEY_MAP으로 task_id→trade_data 최상위 키 매핑 (CI_001→"ci" 등). (3) Optimistic locking: client_updated_at vs server draft_updated_at 비교 (409 conflict). (4) submit.py에서 session_id 존재 시에만 trade_data 업데이트 (체인 모드 조건). (5) get_default_data는 ScenarioEngine.generate_default_data 위임 (Phase 3에서 구체화)
- 다음 Step에 영향: 없음

### Step 2.18: ComparePanel (2026-03-10)
- 생성/수정한 파일: frontend/src/components/panels/ComparePanel.tsx (신규 239줄), frontend/src/components/layout/PanelRegistry.tsx (Placeholder→실제 import 교체)
- 검증 결과: 통과 — 8개 항목 전체 통과 (0.기존코드상충없음+신규파일+Placeholder교체완료+formStore/guideStore import패턴동일+기존5패널미수정, 1.tsc타입체크+next build성공(4.18kB유지), 2.rightDoc.fields.map+grid-cols-2+leftMap[rf.key]대응매칭, 3.3단계토글(미확인→정상→오류→미확인)+사유입력+색상(회색/초록/빨간)+진행률(N/M필드확인됨), 4.FieldMark{field,status,reason}+setFormData({marked_errors,unmarked_fields}), 5.effectiveLevel=min(guideLevels)≤2+guideEnabled→힌트배너/Level3숨김, 6.grid-cols-1 md:grid-cols-2 2곳+md:ml사유입력위치, 7.기존패널미수정+빌드크기동일+Placeholder8→7개)
- 특이사항: guideStore에 단일 currentLevel 없으므로 guideLevels의 min값을 effectiveLevel로 산출 (빈 경우 default 3). formStore.setFieldValue 대신 setFormData({...formData, marked_errors, unmarked_fields})로 기존 인터페이스 활용
- 다음 Step에 영향: 없음

### Step 2.19: CalcPanel (2026-03-10)
- 생성/수정한 파일: frontend/src/components/panels/CalcPanel.tsx (신규 234줄), frontend/src/components/layout/PanelRegistry.tsx (Placeholder→실제 import 교체)
- 검증 결과: 통과 — next build 성공, PanelRegistry 교체 확인, 기존 패널 미수정
- 특이사항: 4종 계산 템플릿 내장 (rvc/customs/exchange/demurrage). panelConfig.calc_type으로 선택. 관세 계산은 원 단위 절사(Math.floor). RVC 충족 기준 40%. formStore에 calc_inputs/calc_results 저장
- 다음 Step에 영향: 없음

### Step 2.20: TreePanel (2026-03-10)
- 생성/수정한 파일: frontend/src/components/panels/TreePanel.tsx (신규 262줄), frontend/src/components/layout/PanelRegistry.tsx (Placeholder→실제 import 교체)
- 검증 결과: 통과 — next build 성공, PanelRegistry 교체 확인, 기존 패널 미수정
- 특이사항: 샘플 HS 데이터 6개 류(01,39,84,85,87,90) 내장. 검색 debounce 300ms. 선택 시 formStore[targetField]에 코드 자동 입력. 검색 매칭 시 부모 노드 자동 펼침
- 다음 Step에 영향: 없음

### Step 2.21: EmailEditorPanel (2026-03-10)
- 생성/수정한 파일: frontend/src/components/panels/EmailEditorPanel.tsx (신규 173줄), frontend/src/components/layout/PanelRegistry.tsx (Placeholder→실제 import 교체)
- 검증 결과: 통과 — next build 성공, PanelRegistry 교체 확인, 기존 패널 미수정
- 특이사항: 4개 무역 영어 템플릿 내장 (inquiry/amendment/followup/shipping). guideStore effectiveLevel≤2 시 템플릿 안내 배너. formStore에 email_data{to,cc,subject,body} 저장. word count 표시
- 다음 Step에 영향: 없음

### Step 2.22: ChatPanel (2026-03-10)
- 생성/수정한 파일: frontend/src/components/panels/ChatPanel.tsx (신규 200줄), frontend/src/components/layout/PanelRegistry.tsx (Placeholder→실제 import 교체)
- 검증 결과: 통과 — next build 성공, PanelRegistry 교체 확인, 기존 패널 미수정
- 특이사항: taskStore.activeScenario.events에서 이벤트 데이터 읽기. 선택지 클릭→다음 이벤트 분기 (트리 구조). formStore에 chat_choices/chat_last_choice 저장. 500ms 딜레이로 자연스러운 대화 흐름. AI 호출 없음 (비용 0원)
- 다음 Step에 영향: 없음

### Step 2.23: ChartPanel + ReportPanel + EventBar (2026-03-10)
- 생성/수정한 파일: frontend/src/components/panels/ChartPanel.tsx (신규), ReportPanel.tsx (신규), EventBar.tsx (신규), frontend/src/components/layout/PanelRegistry.tsx (Placeholder 전체 제거 → 13개 실제 import)
- 검증 결과: 통과 — next build 성공(4.22kB), PanelRegistry 13개 dynamic import + 0개 Placeholder, 기존 패널 미수정
- 특이사항: ChartPanel은 순수 SVG 기반 line/bar 차트 (Recharts 의존성 없음, 경량). ReportPanel은 수신/발신/제목/목적/내용/결론 6섹션 기본 템플릿. EventBar는 자동 토스트(5초)+모달+다시보기. Set spread 이슈(`[...Set]`)를 `Array.from()` 패턴으로 수정. Phase 2c 패널 전체 구현 완료
- 다음 Step에 영향: 없음

### Step 2.24: AIEvaluator (2026-03-10)
- 생성/수정한 파일: backend/app/services/ai_evaluator.py (신규 130줄), backend/app/routers/submit.py (BackgroundTasks 연동)
- 검증 결과: 통과 — import 정상, 백엔드 재시작 OK, submit.py에 AIEvaluator 통합 완료
- 특이사항: AI_EVAL_TASKS 빈 set (Phase 3 확장). FREE_DAILY_LIMIT=3, MAX_RETRIES=3, exponential backoff(2,4,8s). KST 기준 일일 리셋. _call_ai_api는 Phase 3 placeholder (빈 dict 반환). API 키 없으면 should_evaluate=False→ai_status='skipped'
- 다음 Step에 영향: 없음

### Step 2.25: CacheManager + 외부 API (2026-03-10)
- 생성/수정한 파일: backend/app/services/cache_manager.py (신규), backend/app/routers/external.py (신규), backend/app/main.py (라우터 등록)
- 검증 결과: 통과 — import 정상(3개 엔드포인트 확인), 백엔드 재시작 OK
- 특이사항: ExternalDataCache 모델 활용. upsert는 pg_insert+on_conflict_do_update(index_elements=["data_type","data_key"]). 만료 데이터도 반환 (graceful degradation). 3개 엔드포인트: exchange-rate, hs-code, fta-psr. Scheduler(APScheduler)는 Phase 3에서 추가 예정
- 다음 Step에 영향: 없음

### Step 2.26: Scenario Validator (2026-03-11)
- 생성/수정한 파일: backend/scripts/validate_scenario.py (신규 210줄)
- 검증 결과: 통과 — import 정상
- 특이사항: ScenarioValidator 클래스 (errors/warnings 분리). 6항목 검증: (1)answer_keys↔task_fields, (2)feedbacks 구조(normal/minor_error/major_error), (3)events 분기 트리(next_event→실존 확인), (4)reference_docs 문서 타입(14종 VALID_DOC_TYPES), (5)같은 task_id 시나리오 간 task_specific_data 키 일관성, (6)금지 용어(학습/실습/훈련). CLI: python -m scripts.validate_scenario [scenario_id]. validate_all()+validate_single() 2모드 지원

### Step 2.27: 메인 페이지 (2026-03-11)
- 생성/수정한 파일: frontend/src/app/dashboard/page.tsx (개선), frontend/src/app/flow/export/page.tsx (신규), frontend/src/app/flow/import/page.tsx (신규), frontend/src/app/part/[partId]/page.tsx (신규), frontend/src/app/task/[taskId]/result/page.tsx (신규), frontend/src/lib/api.ts (getTasks, getChains, getChainTasks, getTaskResult 추가)
- 검증 결과: 통과 — next build 성공 (9라우트 전체 등록)
- 특이사항: dashboard 개선 (프로필+진행률+등급분포+최근현황+수출/수입 네비). flow/export·import는 체인 탭→태스크 목록. part/[partId]는 파트별 필터. result는 등급카드+채점요약+피드백+AI폴링(3→5→10초). sessionStorage로 제출결과 전달

### Step 2.28: Phase 2 통합 테스트 (2026-03-11)
- 검증 항목 8개 전체 통과:
  1. 시나리오 로딩: ScenarioEngine.load_by_id OK (CI_001/테스트, answer_keys dict 5개)
  2. 채점 파이프라인: auto_validate→rule_evaluate→calc_grade→feedback 전체 정상 (정답=A/100점, 오답=D/0점)
  3. 세션: TradeDataManager 코드 경로 정상 (세션 미존재 시 SKIP — Phase 3에서 실데이터 테스트)
  4. 가이드 레벨: GuideEngine.get_levels + update_levels 정상
  5. 보안: ScenarioPublic에 answer_keys 미포함 확인, submit 응답에 answer_keys/expected 미포함 확인
  6. 채점 규칙: scoring_rules.json (field_types+weight_rules), grade_rules.json (grades+override_rules+feedback_mapping) 존재 및 정합
  7. Validator: validate_scenario.py 실행 → 1개 시나리오 전체 통과
  8. 프론트엔드: next build 성공 (9라우트, 4.35kB max)
- Phase 2 완료 상태: 백엔드 서비스 10개(ScenarioEngine, EvaluationEngine, FeedbackGenerator, GuideEngine, TradeDataManager, AIEvaluator, CacheManager + 라우터10개), 프론트엔드 패널 13개 + 페이지 9개

### Step 3.0: 데이터 수집 + 사전 준비 (2026-03-11)
- 생성/수정한 파일: backend/data/tasks/trade_data_schema.json (v1→v2, 수출 체인2+3 하위 필드 추가), backend/scripts/seed_phase3.py (신규 ~500줄), backend/data/scenarios/bl_error_design.json (신규), backend/app/services/trade_data_manager.py (_TASK_KEY_MAP 확장)
- 검증 결과: 통과 — seed 스크립트 실행 OK (108필드, 11데이터플로우, 9레이아웃 생성), 시나리오 validator 통과, E2E 채점 테스트 통과 (정답=A/100, 오답=C/83.5)
- 특이사항:
  1. trade_data_schema.json v2.0: ci(15), pl(12), si(14), clp(11), bl(15), ship_notice(7), hs(7), ex_req(6), export_declaration(21) 하위 필드 확정
  2. seed_phase3.py: CI_001 기존 6개 placeholder 필드 삭제 → 15개 실제 필드 교체, 나머지 8개 태스크 필드 신규 삽입
  3. 11개 task_data_flows: PI→CI(reference), CI→PL(reference), CI→SI(reference), SI→CLP(reference), CI→BL(compare), PL→BL(compare), BL→SHIP_NOTICE(reference), CI→EX_DEC(auto_fill), HS→EX_DEC(auto_fill), PL→EX_DEC(reference), HS→EX_REQ(context)
  4. BL 오류 설계 3단계: staff(5개 명백한 오류), senior(3개 중간), manager(2개 미묘한 오류)
  5. CI_001 시나리오 answer_keys를 새 15개 필드에 맞춰 업데이트
  6. _TASK_KEY_MAP에 수출 체인2+3+1+4+5 전체 task_id 매핑 추가
- 다음 Step에 영향: 없음. Phase 3 이후 Step에서 이 데이터를 기반으로 시나리오 생성

### Step 3.1: T01 CI 작성 완전체 (2026-03-11)
- 생성/수정한 파일: backend/scripts/seed_ci_scenarios.py (신규 ~600줄)
- 검증 결과: 통과 — 9개 항목 전체 통과
  1. 정답 제출(NCS/사원): A등급 100점 + 피드백 정상
  2. 오류 제출(대기업/대리): B등급 88.5점 (consignee 오타, HS코드 4자리, 수량 0.5%)
  3. 필수누락(중소/과장): D등급 강제 (consignee_name 누락)
  4. 가이드 텍스트: 45개 (15필드 × 3레벨)
  5. 필드 매핑: 11개 (PI→CI 10, CONTRACT→CI 1)
  6. ScenarioEngine.load_by_id 정상
  7. 9개 Tier×Career 조합 전체 존재 확인
  8. 보안: ScenarioPublic에 answer_keys 미포함
  9. 3 Tier별 서로 다른 회사/제품/국가 확인
- 특이사항:
  1. 9개 시나리오: NCS(스테인리스팬/베트남FOB), 대기업(반도체DRAM/중국CIF), 중소(화장품시트마스크/일본FOB)
  2. 과장급 3개 시나리오에 time_pressure 이벤트 추가 (바이어 긴급 CI 요청)
  3. 피드백: NCS=김과장, 대기업=이차장, 중소=박대표 — 현실적 직장 대화체
  4. 가이드 Lv3(상세)은 PI/계약서 참조법+L/C 유의사항까지 안내, Lv1(최소)은 키워드만
  5. 필드매핑: exporter→yellow, consignee→blue, terms→green, goods→orange 색상 구분
  6. 기존 CI_001 테스트 시나리오의 task_results FK 충돌 해결 (task_results 먼저 삭제)
- 다음 Step에 영향: 없음. CI_001이 Phase 2 엔진의 첫 완전한 실적용 사례

### Step 3.3~3.10: T02~T09 시나리오 전체 (2026-03-11)
- 생성/수정한 파일:
  - backend/scripts/seed_pl_scenarios.py (T02 PL, 1시나리오, 36가이드, 5매핑)
  - backend/scripts/seed_si_scenarios.py (T03 SI, 4시나리오, 42가이드, 8매핑)
  - backend/scripts/seed_clp_scenarios.py (T04 CLP, 2시나리오, 33가이드, 3매핑)
  - backend/scripts/seed_bl_scenarios.py (T05 BL, 6시나리오, 45가이드, 8매핑)
  - backend/scripts/seed_ship_notice_scenarios.py (T06 선적통지, 1시나리오, 21가이드, 4매핑)
  - backend/scripts/seed_hs_scenarios.py (T07 HS, 6시나리오, 21가이드, 0매핑)
  - backend/scripts/seed_ex_req_scenarios.py (T08 수출요건, 2시나리오, 18가이드, 1매핑)
  - backend/scripts/seed_ex_dec_scenarios.py (T09 수출신고서, 9시나리오, 63가이드, 8매핑)
  - backend/scripts/validate_scenario.py (BL_DRAFT, HS 문서 타입 추가)
  - backend/app/services/evaluation_engine.py (빈 문자열 비교 버그 수정)
- 검증 결과: 통과
  1. Validator: 40개 시나리오 전체 통과 (오류 0, 경고 0)
  2. E2E: 8개 태스크 전체 통과 (정답=A/100, 오답=D, 누락=D)
  3. next build: 9개 라우트 성공
- 총계: 31 시나리오 + 279 가이드텍스트 + 37 필드매핑 (CI 포함 시 40시나리오, 324가이드, 48매핑)
- 특이사항:
  1. EvaluationEngine 버그 수정: submitted="" && expected="" 시 score=100 (기존 0)
  2. BL 오류 설계: career별 3단계 오류 삽입 (staff=5개, senior=3개, manager=2개)
  3. HS_001: TreePanel 기반, field_mapping 없음 (자체 조사)
  4. EX_DEC_001: 21필드 최다, 3Tier×3Career=9시나리오, CalcPanel(exchange) 연동
  5. BL_DRAFT/HS를 validate_scenario.py VALID_DOC_TYPES에 추가
- 다음 Step에 영향: 없음

### Step 3.11~3.13: 체인 통합 테스트 (2026-03-11)
- 테스트 스크립트: backend/scripts/test_chain_integration.py
- 검증 결과:
  1. Chain2 (CI→PL→SI→CLP→BL→SHIP_NOTICE): 6태스크 전부 A/100 PASS
  2. Chain3 (HS→EX_REQ→EX_DEC): 3태스크 전부 A/100 PASS
  3. Cross-chain: CI→EX_DEC(auto_fill 8매핑), HS→EX_DEC(auto_fill 2매핑), PL→EX_DEC(reference)
  4. 데이터 플로우: 11개 전체 DB 존재 확인, _TASK_KEY_MAP 9개 전체 OK
  5. Validator: 40개 시나리오 전체 통과
  6. next build: 10개 라우트 성공
- Hotfix 포함: ScenarioPublic JSONB 타입(dict→Any), NEXT_PUBLIC_API_URL(8000→8001), 루트 redirect
- Phase 3 완료 기준 전체 충족

### Pre-Phase 4: DocViewerPanel 개선 + 레이아웃 2-col 변경 (2026-03-11)
- 생성/수정한 파일:
  - frontend/src/components/panels/DocViewerPanel.tsx (전면 리라이트: 서류 템플릿 렌더링)
  - frontend/src/components/panels/FormPanel.tsx (전면 리라이트: 인라인 가이드 통합)
  - frontend/src/app/task/[taskId]/work/page.tsx (guideTexts prop 추가)
  - frontend/src/types/task.ts (ReferenceDoc.doc_name 추가)
  - backend/scripts/seed_phase3.py (9개 레이아웃 3-col→2-col 변경)
  - backend/scripts/seed_pl_scenarios.py (CI ref 보강 + shipping_marks 가이드/답)
  - backend/scripts/seed_bl_scenarios.py (CI ref 보강)
  - backend/scripts/seed_si_scenarios.py (CI ref 보강)
  - backend/scripts/seed_ship_notice_scenarios.py (BL·CI ref 보강)
  - backend/data/tasks/trade_data_schema.json (pl.shipping_marks 추가)
- 검증 결과: 통과 — next build 성공 (10라우트, tsc 타입체크 통과)
- 변경 내용:
  1. DocViewerPanel 서류 템플릿: 8개 doc_type별 서류 양식 레이아웃 (PI, CONTRACT, CI, PL, BL, BL_DRAFT, SI, CLP). section 유형 4종 (row, grid2, list, table). 미정의 doc_type은 FallbackView. 값 없는 필드는 "—" 표시
  2. FormPanel 인라인 가이드: GuidePanel을 별도 패널에서 제거, FormPanel 내 필드 하단에 가이드 힌트 표시. ON/OFF 토글 유지. 현재 포커스 필드의 가이드만 표시
  3. 레이아웃 2-col: CI_001(Doc50/Form50), PL_001(Doc50/Form50), HS_001(Tree50/Form50), EX_REQ_001(Form100), EX_DEC_001(Doc45/Form55). 모바일 탭에 GuidePanel 유지
  4. shipping_marks 필드 추가: PL_001 task_fields에 추가, 가이드 3레벨, 정답키 추가
  5. reference_docs 보강: CI ref를 16필드 완전체로 확장 (PL/BL/SI/SHIP_NOTICE). BL ref도 14필드로 확장. PI·CONTRACT 템플릿 신규 추가
  6. 버그 수정: FormPanel select옵션 파싱({choices:[...]}→extractChoices()), ref 타입(HTMLDivElement→any 크로스 요소 대응)
- 특이사항: Phase 3 검증에서 발견된 shipping_marks 누락 + 참조문서 비완전성 + 3-col 밀집 레이아웃 문제를 Phase 4 전에 해결. 실제 서류 형태 재현을 위한 기반 작업
- 다음 Step에 영향: Phase 4 시나리오에서 PI/CONTRACT 템플릿 활용 가능

### Pre-Phase 4 보완: PI/CONTRACT 키 통일 (2026-03-11)
- 생성/수정한 파일:
  - frontend/src/components/panels/DocViewerPanel.tsx (PI/CONTRACT 템플릿 키 변경)
  - backend/scripts/seed_ci_scenarios.py (PI/CONTRACT reference_docs + field_mappings 키 변경)
  - backend/data/tasks/trade_data_schema.json (pi, contract 필드 정의 추가)
- 검증 결과: 통과 — next build 성공, validator 40/40, E2E 정답=A/100 오답=D/0
- 변경 내용:
  1. PI 키 통일: seller→exporter_name, seller_address→exporter_address, buyer→buyer_name, description→product_name (DocViewerPanel + 3 tier reference_docs + field_mappings)
  2. CONTRACT 키 통일: delivery_date→shipment_date, port_of_loading→port_of_shipment, port_of_discharge→port_of_destination (DocViewerPanel + 3 tier reference_docs)
  3. CONTRACT 템플릿에 GOODS 섹션 추가 (product_name, quantity, unit_price, total_amount)
  4. trade_data_schema.json에 pi(18필드), contract(17필드) 정의 추가
- 특이사항: Phase 4 Step 4.0 계획에서 정의한 canonical 키와 일치시키기 위한 선행 수정
- 다음 Step에 영향: PI_001, CONTRACT_001 시나리오 생성 시 통일된 키 사용

### Step 4.0: 데이터 수집 (2026-03-11)
- 생성/수정한 파일:
  - backend/data/tasks/trade_data_schema.json (co 10필드, lc 18필드, 신규 8키 추가 → 총 24키)
  - backend/app/services/trade_data_manager.py (_TASK_KEY_MAP 8개 추가 → 총 28개)
  - backend/scripts/seed_phase4.py (신규 ~600줄: 12태스크 필드+레이아웃+플로우)
  - backend/data/tasks/ai_rubric_email.json (신규: 이메일 AI 첨삭 루브릭 4카테고리)
- 검증 결과: 통과 — 10개 항목 전체 통과
  1. seed_phase4.py 실행 → DB 삽입 정상
  2. trade_data_schema.json 키 수: 24 (기존 16 + 신규 8)
  3. _TASK_KEY_MAP 매핑 수: 28 (기존 20 + 신규 8)
  4. task_fields 수: 228 (Phase 3: 108 + Phase 4: 120)
  5. task_layouts 수: 21 (Phase 3: 9 + Phase 4: 12)
  6. task_data_flows 수: 24 (Phase 3: 11 + Phase 4: 13)
  7. validator 실행 → 40/40 통과
  8. E2E 채점 테스트 → 정답=A/100, 오답=D/0
  9. next build → 성공
  10. PROGRESS.md 업데이트
- 특이사항:
  1. PI/CONTRACT 필드는 Pre-Phase 4 보완에서 이미 추가됨 (Step 4.0에서는 co, lc, 8개 신규키만 추가)
  2. seed_phase4.py는 기존 Phase 3 data_flows를 삭제하지 않음 (from/to 쌍 기준으로 Phase 4 flows만 삭제 후 재삽입)
  3. AI 루브릭: 문법 30% / 용어 30% / 톤 20% / 완성도 20% (각 5점 만점)
  4. Phase 4 data_flows 13개: 체인1 내부 4개 + 체인4 3개 + 체인5 6개 (크로스체인 포함)
  5. DRAWBACK_001 환급액 계산: drawback_rate × export_weight_kg (간이정액환급률 방식)
- 다음 Step에 영향: Step 4.1~4.12에서 각 태스크별 시나리오+가이드+매핑 생성 시 이 필드/레이아웃 사용

### Step 4.1: T10 해외시장조사 (2026-03-11)
- 생성/수정한 파일:
  - backend/scripts/seed_market_scenarios.py (신규 ~250줄)
  - backend/scripts/validate_scenario.py (MARKET_DATA 문서 타입 추가)
- 검증 결과: 통과 — 5개 항목 전체 통과
  1. seed 실행: 30 가이드텍스트 + 3 시나리오 삽입
  2. validator: 43개 시나리오 전체 통과 (오류 0, 경고 0)
  3. E2E: 정답=A/100.0, 오답=D/0.0
  4. next build: 성공
  5. PROGRESS.md 업데이트
- 특이사항:
  1. 3개 시나리오: NCS(베트남 주방용품/김과장), 대기업(중국 반도체/이차장→상무님), 중소(일본 화장품/박대표)
  2. 10필드 × 3레벨 = 30 가이드텍스트 (target_country, target_product, market_size 등)
  3. field_mappings 없음 (체인1 첫 번째 태스크이므로 이전 데이터 참조 불요)
  4. 모든 시나리오에 time_pressure 이벤트 (보고서 마감/경쟁사 정보)
  5. reference_docs: doc_type="MARKET_DATA" (validator에 추가)
  6. ReportPanel 레이아웃 (Report50/Form50)
- 다음 Step에 영향: MARKET_001 → BUYER_001 데이터 플로우 (context)

### Step 4.2: T11 바이어 선별+팔로업 (2026-03-11)
- 생성/수정한 파일:
  - backend/scripts/seed_buyer_scenarios.py (신규 ~250줄)
  - backend/scripts/validate_scenario.py (BUSINESS_CARD 문서 타입 추가)
- 검증 결과: 통과 — 4개 항목 전체 통과
  1. seed 실행: 24 가이드텍스트 + 2 필드매핑 + 2 시나리오 삽입
  2. validator: 45개 시나리오 전체 통과 (오류 0, 경고 0)
  3. E2E: 정답=A/100.0, 오답=D/0.0
  4. PROGRESS.md 업데이트
- 특이사항:
  1. 2개 시나리오: NCS(베트남 주방용품/전시회 명함 5장), 대기업(중국 반도체/심천 전자전 명함 5장)
  2. 명함 5장 중 적합 바이어 선별 — 국가/품목/거래규모/직책 등 종합 판단
  3. NCS 정답: Saigon Cookware Trading (한국 브랜드 선호, 프리미엄 주방용품 전문)
  4. 대기업 정답: Beijing CloudServer Tech (DDR5 수요 급증, 미국산 대체 물색, 연간 2천만 달러)
  5. 필드 매핑 2개: MARKET_DATA → country(blue), target_product → product_interest(green)
  6. EmailEditorPanel + DocViewerPanel(명함) 레이아웃
  7. BUSINESS_CARD doc_type을 validator VALID_DOC_TYPES에 추가
- 다음 Step에 영향: BUYER_001 → PI_001 데이터 플로우 (context)

### Step 4.3: T12 PI 작성 + 가격 네고 (2026-03-11)
- 생성/수정한 파일: seed_pi_scenarios.py, validate_scenario.py
- 검증 결과: 통과 — 54/54 시나리오, E2E A/100 D/0
- 특이사항:
  1. ChatPanel events 구조: Record<string, ChatEvent>, options에 id/text/next_event 필수
  2. 9시나리오(3 Tier × 3 Career), 42가이드(14필드 × 3레벨)
  3. 연차별 네고 트리: 사원 3노드, 대리 4노드, 과장 4노드
  4. BUYER_INQUIRY doc_type 추가
- 다음 Step에 영향: PI_001 → CONTRACT_001 데이터 플로우 (reference)

### Step 4.4~4.5: T13 수출계약 검토 + T14 오더관리 (2026-03-11)
- 생성/수정한 파일: seed_contract_scenarios.py, seed_order_scenarios.py, validate_scenario.py
- 검증 결과: 통과 — 69/69 시나리오, E2E CONTRACT A/100 D/0, ORDER A/100 D/0
- 특이사항:
  1. CONTRACT_001: 6시나리오, 45가이드, ComparePanel 불리 조항 비교
  2. ORDER_001: 9시나리오, 30가이드, 과장급 delay 이벤트
  3. CONTRACT_DRAFT, CONTRACT, PSR_TABLE, OC_LETTER, LC_EXCERPT, DRAWBACK_TABLE doc_type 추가
- 다음 Step에 영향: CONTRACT → ORDER → PSR 체인 연결

### Step 4.6~4.11: T15~T20 일괄 (2026-03-11)
- 생성/수정한 파일: seed_psr_scenarios.py, seed_oc_scenarios.py, seed_co_scenarios.py, seed_docset_scenarios.py, seed_payment_scenarios.py, seed_drawback_scenarios.py, validate_scenario.py
- 검증 결과: 통과 — 94/94 시나리오 0오류 2경고, E2E 6태스크 모두 A/100
- 특이사항:
  1. 병렬 에이전트로 6개 시드 스크립트 동시 생성
  2. 초기 40 오류: OC(remarks→bom_summary), DOC_SET(*_status→*_attached), PAYMENT(document_submission_date→discrepancy_status, exchange_rate→acceptance_date, krw_amount→remittance_no) 필드명 불일치 — DB task_fields 기준으로 수정 완료
  3. BOM, CO_FORM, DRAWBACK_RATE_TABLE, ORIGIN_CONFIRMATION_TEMPLATE, SUPPLIER_LETTER, INSPECTION doc_type 추가
  4. PSR_001: 4시나리오, CalcPanel RVC/CTH 계산
  5. OC_001: 3시나리오, EmailEditor+ComparePanel
  6. CO_001: 2시나리오, FormPanel C/O 발급
  7. DOC_SET_001: 2시나리오, ComparePanel L/C 서류 대조
  8. PAYMENT_001: 9시나리오, FormPanel 대금수령
  9. DRAWBACK_001: 3시나리오, CalcPanel 환급액 계산
  10. 경고 2건: DOC_SET/PAYMENT 시나리오 간 task_specific_data 키 차이 (대기업에만 advising_bank/lc_no 존재) — 정상 차이
- 다음 Step에 영향: Step 4.12 EMAIL_001만 남음

### Step 4.12: T21 무역 영문이메일 (2026-03-11)
- 생성/수정한 파일: backend/scripts/seed_email_scenarios.py (신규 ~500줄)
- 검증 결과: 통과 — 114/114 시나리오 0오류 2경고, E2E correct=A/100 wrong=D/40
- 특이사항:
  1. 20개 시나리오: EMAIL_SUB_01~20 (DB sub_tasks FK 연결)
  2. 20개 상황: 콜드이메일, 가격회신, PI발송, 가격협상, PO확인, 지연통보, 서류전달, 결제독촉, 클레임접수, 클레임해결, 부킹요청, B/L수정, 전시회후속, 신제품소개, 배송확인, L/C수정, 원산지증명요청, 디머리지연장, 중단통보, 감사
  3. 15 가이드텍스트 (5필드 × 3레벨)
  4. AI 루브릭 기반 채점 (grammar 30%, terminology 30%, tone 20%, completeness 20%)
  5. sub_task_id FK 제약: 커스텀 ID 불가, 기존 EMAIL_SUB_01~20 사용
  6. 경고 2건: DOC_SET/PAYMENT task_specific_data 키 차이 (이전과 동일)
- 다음 Step에 영향: 없음. Phase 4 시나리오 전체 완료

### Step 4.13~4.16: 체인 통합 테스트 + Phase 4 완료 (2026-03-11)
- 생성/수정한 파일: backend/scripts/test_phase4_integration.py (신규)
- 검증 결과: 통과 — 8개 항목 전체 통과
  1. Chain1 (MARKET→BUYER→PI→CONTRACT→ORDER): 5태스크 ALL A/100
  2. Chain4 (HS→PSR→OC→CO): 4태스크 ALL A/100
  3. Chain5 (DOC_SET→PAYMENT→DRAWBACK): 6태스크 ALL A/100 (CI/PL/BL 피드 포함)
  4. EMAIL_001: A/100, 20 scenarios, 20 sub_tasks
  5. 수출 전체 (Chain1→2→3→4→5 관통): 21태스크 ALL A/100
  6. Data flows: 24개 전체 DB 존재, _TASK_KEY_MAP 20/20 OK (EMAIL 제외)
  7. Validator: 114시나리오, 0 오류, 2 경고
  8. next build: 10라우트 성공
- 특이사항:
  1. EMAIL_001은 trade_data 불필요 (_TASK_KEY_MAP 미등록 정상)
  2. 경고 2건: DOC_SET/PAYMENT tier 간 task_specific_data 키 차이 (정상)
  3. 총계: 114시나리오, 228필드, 21레이아웃, 228가이드, 24플로우
- Phase 4 완료 기준 충족:
  - ✅ T10~T21 (12개) 모두 구현
  - ✅ 체인1, 4, 5 각각 플로우 정상
  - ✅ 수출 전체 (체인1→2→3→4→5) 관통 테스트 통과
  - ✅ 이메일 20상황 전체 동작
  - ✅ Phase 4 모든 시나리오 validator 통과
  - ✅ trade_data_schema 기준 데이터 흐름 정상
- 다음 Step에 영향: Phase 5 수입+공통 시작

### Phase 5 사전 준비 (2026-03-12)
- 작업 내용:
  1. Phase 5 잔여 데이터 정리: DB에서 35 fields, 2 layouts, 1 data_flow 삭제 + __pycache__/seed_phase5.cpython-312.pyc 삭제
  2. Docker 재빌드 + 실동작 확인: 3컨테이너 정상, API 테스트 (44 tasks, CI_001 9시나리오, 레이아웃, answer_keys 미노출 확인)
  3. docs/SETUP_GUIDE.md 생성: 시드 스크립트 실행 순서 가이드 (seed → seed_phase3 → seed_phase4 → 21개 시나리오 스크립트)
  4. docs/PHASE_5_PROMPTS.md 전면 업데이트: 17개 결정사항 반영, Step별 상세 프롬프트, trade_data 기존/신규 키 구분, DocViewerPanel 9개 신규 템플릿 설계, 시나리오 63개 총괄
- 생성/수정한 파일: docs/SETUP_GUIDE.md (신규), docs/PHASE_5_PROMPTS.md (전면 재작성), docs/PROGRESS.md
- 검증 결과: 통과 — Docker 3컨테이너 정상, API 엔드포인트 전체 동작, CI_001 E2E 확인
- 특이사항: Phase 5 코드 작업은 미시작. 프롬프트 설계와 사전 준비만 완료
- 다음 Step에 영향: Step 5.0에서 PHASE_5_PROMPTS.md의 프롬프트를 그대로 실행

### Step 5.0: 데이터 수집 + 스키마 확장 + DB 마이그레이션 (2026-03-12)
- 생성/수정한 파일:
  - backend/data/tasks/trade_data_schema.json (24키→45키: 21개 신규 키 추가 + import_declaration 40필드 확장)
  - backend/app/services/trade_data_manager.py (_TASK_KEY_MAP 27→49개: Phase 5 22매핑 추가)
  - backend/app/models/task_layout.py (career_level 컬럼 추가, UniqueConstraint 변경)
  - backend/alembic/versions/add_career_level_to_task_layouts.py (신규 마이그레이션)
  - backend/data/tasks/import_dec_fields.json (신규: 관세청 기재요령 기반 54필드 정의)
  - backend/data/tasks/customs_valuation_logic.json (신규: 관세법 30-35조 과세가격 결정 로직)
  - backend/data/tasks/icc_clauses.json (신규: ICC A/B/C 보험약관 비교)
  - backend/data/tasks/phase5_data_flows.json (신규: 수입 체인 간 6개 데이터 흐름 정의)
- 검증 결과: 통과 — 8개 항목 전체 통과
  1. trade_data_schema.json 키 수: 45 (기존 24 + 신규 21)
  2. _TASK_KEY_MAP 매핑 수: 49 (기존 27 + 신규 22, IM_DEC_001 포함)
  3. task_layouts 테이블: career_level VARCHAR(20) NULL 컬럼 추가, uq_task_layouts_task_career 제약조건
  4. Alembic 마이그레이션: db7bc4b0cc40 → a1b2c3d4e5f6 성공
  5. Validator: 114 시나리오 0 오류 2 경고 (기존과 동일)
  6. E2E: CI_001 정답=A/100 오답=D/0
  7. next build: 10 라우트 성공
  8. Backend import: OK
- 특이사항:
  1. docs/references/ PDF 참조: 수입신고서 기재요령(22p), 관세법 제30-35조, SWIFT L/C MT700, 구매확인서, 적하보험증권
  2. DB task_id와 PHASE_5_PROMPTS.md 가정 불일치 확인 — 실제 ID 사용: OV_001(not ORIGIN_VERIFY), EXHIBIT_001(not EXHIBITION), PERF_001(not PERFORMANCE), AEO_001(not CERT_EXP)
  3. LC_001은 수출 체인5에서 이미 "lc"로 매핑되어 있어 수입 L/C도 동일 키 재사용
  4. import_declaration: 빈 객체 → 40필드 확장 (8섹션: 신고정보/수입자/해외거래처/물품/운송/가격/세액/원산지증명)
  5. phase5_data_flows.json: 6개 흐름 × 27개 필드매핑 정의 (체인A→B→C→D 연결)
- 다음 Step에 영향: Step 5.1에서 import_contract 필드/시나리오 생성 시 trade_data_schema.json의 키 구조 참조

### Step 5.1: T22 수입계약 + 결제조건 (2026-03-12)
- 생성/수정한 파일:
  - backend/scripts/seed_im_contract_scenarios.py (신규 ~500줄)
  - backend/scripts/validate_scenario.py (Phase 5 수입 문서 9개 doc_type 추가)
- 검증 결과: 통과 — 5개 항목 전체 통과
  1. seed 실행: 16필드, 3시나리오, 48가이드, 8매핑, 1레이아웃, 1플로우
  2. validator: 117 시나리오 0 오류 2 경고 (기존 DOC_SET/PAYMENT 경고만)
  3. E2E: IM_CONTRACT_001 정답=A/100, 오답=D/0
  4. data_flow: IM_CONTRACT_001→LC_001 (reference, 4필드매핑)
  5. PROGRESS.md 업데이트
- 특이사항:
  1. 3개 시나리오: NCS(베트남 냉동새우/L/C at sight/$50K), 대기업(독일 CNC선반/D/A 90일/€200K), 중소(중국 스마트워치액세서리/T/T 30%/70%/$15K)
  2. Tier별 결제조건 분기: NCS=L/C, large_corp=D/A, sme=T/T (결정사항 #2 반영)
  3. IMPORT_CONTRACT 외 8개 Phase 5 doc_type을 validator에 선등록 (향후 경고 방지)
  4. 가이드 48개: 16필드(unit 제외 15필드) × 3레벨 — 사실 16필드 × 3레벨 = 48 (unit 포함)
  5. 필드매핑 8개: seller_name(yellow), product_name(orange), quantity/unit_price(green), payment_terms(blue), incoterms(purple), port_of_discharge(yellow), latest_shipment_date(blue)
- 다음 Step에 영향: LC_001에서 IM_CONTRACT 데이터 참조 (seller→beneficiary 등)

### Step 5.2: T23 L/C 개설 / T/T 송금 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_lc_open_scenarios.py (신규 ~900줄)
  - backend/app/services/evaluation_engine.py (_extract_option_values 버그 수정)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 28필드(L/C 18+T/T 10), 4시나리오, 54가이드(18필드×3레벨), 12매핑, 1레이아웃, 1플로우
  2. validator: 122 시나리오 0 오류 3 경고 (기존 DOC_SET/PAYMENT + LC_001 bank_fee_note)
  3. E2E: LC_001(NCS/L/C)=A/100, LC_001(대기업/Usance)=A/100, LC_001(T/T)=A/100, 오답=D/0
  4. data_flow: LC_001→IM_DEC_001 (reference, lc_no/amount/currency/issuing_bank)
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. **_extract_option_values 버그 수정**: {"choices": [...]} 형식 미처리 → dict.keys() 반환 → "choices"만 유효값으로 인식. 전 태스크(CI_001 등)에도 영향. 수정: "choices" 키 존재 시 재귀 호출
  2. **조건부 필드 처리**: L/C 필드와 T/T 필드를 하나의 task_id에 공존시킴. 모든 필드 is_required=False로 설정 — 프론트엔드에서 task_specific_data.payment_type 기반 조건부 필수 처리. is_critical은 유지하여 rule_evaluate 채점에 반영
  3. 4종 시나리오: NCS(L/C at sight/식품/$50K), 대기업(L/C usance 90일/기계/€200K), 중소(L/C 소금액/$15K), 중소(T/T 선금30%/전자부품/$15K)
- 다음 Step에 영향: T/T 시나리오 패턴은 향후 payment_type 분기 태스크에 재사용 가능

### Step 5.3: T24 구매확인서 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_purchase_cert_scenarios.py (신규 ~400줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 11필드, 1시나리오, 33가이드(11필드×3레벨), 5매핑, 1레이아웃, 0플로우(단독 문서)
  2. validator: 122 시나리오 0 오류 3 경고
  3. E2E: PURCHASE_CERT_001 정답=A/100, 오답=D/0
  4. data_flow: 단독 문서 — 상위/하위 연결 없음
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. 내국신용장 기반 영세율 적용 — KRW 국내 거래
  2. exporter(수출자=구매자)와 supplier(공급자=납품업체) 구분이 핵심 함정
  3. 필드매핑: exporter_name(yellow), supplier_name(orange), product_name(green), amount(blue), local_lc_no(purple)
- 다음 Step에 영향: 없음 (단독 문서)

### Step 5.4: T25 수입요건 확인 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_im_req_scenarios.py (신규 ~700줄)
  - backend/scripts/validate_scenario.py (IMPORT_REQ_GUIDE 문서 타입 추가)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 12필드, 3시나리오(식품/화학/전자), 36가이드(12필드×3레벨), 5매핑, 1레이아웃
  2. validator: 135 시나리오 0 오류 3 경고
  3. E2E: IM_REQ_001 3/3 전체 A/100 정답, D/0 오답
  4. data_flow: 없음 (Step 5.5 IM_DEC_001에서 참조)
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. 3업종 분기: 식품(NCS/staff, 식약처), 화학(large_corp/staff, 환경부), 전자(sme/staff, KC인증)
  2. 업종별 조건부 필드: labeling_required(식품), msds_required(화학), kc_cert_required(전자) — is_required=False 통일
  3. is_critical 필드 4개: hs_code, industry_type, requirement_agency, approval_status
  4. reference_docs: doc_type="IMPORT_REQ_GUIDE" (validator에 추가)
- 다음 Step에 영향: IM_REQ_001 hs_code/approval_doc_no가 IM_DEC_001에서 참조 가능

### Step 5.5: T26 수입신고서 + 과세가격 + 세액 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_im_dec_scenarios.py (신규 ~1500줄, Phase 5 최대)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 45필드(10섹션), 9시나리오(3Tier×3Career), 90가이드(30필드×3레벨), 8매핑, 1레이아웃, 2플로우
  2. validator: 135 시나리오 0 오류 3 경고
  3. E2E: IM_DEC_001 9/9 전체 A/100 정답, D/0 오답
  4. data_flow: LC_001→IM_DEC_001(reference), IM_CONTRACT_001→IM_DEC_001(reference) 2개 확인
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. Phase 5 최대 규모: 45필드, 9시나리오 (3×3 완전 매트릭스)
  2. 연차별 필드 범위: staff=30필드(기본), senior=39필드(+addition), manager=45필드(+addition+deduction+fta)
  3. 세액 계산: taxable_value_krw, duty_amount, vat_amount, total_tax → calculated 필드
  4. FTA 시나리오: manager Tier에서 0% 관세율 적용 (한-아세안 FTA 냉동새우, 한-EU FTA 선반, 한-중 FTA 티셔츠)
  5. events: senior/manager에 "세관 보완요구: HS코드 확인 필요" supplement_request 이벤트
  6. 레이아웃: 3-column (DocViewerPanel 25% + FormPanel 40% + CalcPanel 35%)
- 다음 Step에 영향: IM_DEC_001 과세가격/세액이 IM_ACCT_001에서 참조 예정

### Step 5.6: T27 보세화물 관리 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_bonded_scenarios.py (신규 ~330줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 8필드, 1시나리오(NCS/staff CY장치), 24가이드(8필드×3레벨), 0매핑, 1레이아웃
  2. validator: 135 시나리오 0 오류 3 경고
  3. E2E: BONDED_001 1/1 A/100 정답, D/0 오답
  4. data_flow: 없음 (단독 문서)
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. FormPanel 100% 단일 레이아웃 (참조문서 없음)
  2. 장치기간 calculated 필드: 반입일~현재 계산
  3. 장치기간 6개월 초과 시 매각 대상 경고 피드백
- 다음 Step에 영향: 없음 (단독 문서)

### Step 5.7: T28 화물 추적 + 이슈 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_cargo_track_scenarios.py (신규 ~500줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 10필드, 2시나리오(정상도착/태풍지연), 30가이드, 3매핑, 1레이아웃
  2. validator: 141 시나리오 0 오류 4 경고
  3. E2E: CARGO_TRACK_001 2/2 A/100 정답, D 오답
  4. data_flow: 없음 (Step 5.8에서 CARGO_TRACK→DO 추가)
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. 3-col 레이아웃: DocViewerPanel(30%) + FormPanel(40%) + EmailEditorPanel(30%)
  2. tracking_events 배열로 타임라인 표현 (선적→출항→중간기항→입항→하역)
  3. 지연 시나리오: 포워더 이메일 작성 (textarea=not_scored)
- 다음 Step에 영향: CARGO_TRACK_001 B/L 정보가 DO_001에서 참조

### Step 5.8: T29 D/O 교환 + 내륙운송 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_do_scenarios.py (신규 ~550줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 12필드, 2시나리오(부산항/인천항), 36가이드, 2매핑, 1레이아웃, 1플로우
  2. validator: 141 시나리오 0 오류 4 경고
  3. E2E: DO_001 2/2 A/100 정답, D 오답
  4. data_flow: CARGO_TRACK_001→DO_001 (reference, bl_no)
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. D/O 비용 구조: DO Fee + THC + Wharfage + Doc Fee = total_charges
  2. 인천항 시나리오: 내륙운송(트럭) 수배 포함
  3. THC 차이: 현대상선 180,000원, 에버그린 200,000원
- 다음 Step에 영향: 없음

### Step 5.9: T30 Demurrage 관리 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_demurrage_scenarios.py (신규 ~400줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 8필드, 2시나리오(Free Time 내/초과), 24가이드, 0매핑, 1레이아웃
  2. validator: 141 시나리오 0 오류 4 경고
  3. E2E: DEMURRAGE_001 2/2 A/100 정답, D/0 오답
  4. data_flow: 없음 (독립 문서)
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. CalcPanel(demurrage) 연동: calc_config에 3구간 요율 포함
  2. Demurrage 계산: Free 5일, 1-3일=$50, 4-7일=$100, 8일+=$150
  3. 초과 시나리오: 7일 초과 → 3×$50 + 4×$100 = $550
  4. 감면 요청 이메일 (textarea=not_scored)
- 다음 Step에 영향: 없음

### Step 5.10: T31 화물 검수/보험청구 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_inspect_scenarios.py (신규 ~600줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 15필드, 2시나리오(파손/수량부족), 45가이드, 4매핑, 1레이아웃
  2. validator: 147 시나리오 0 오류 4 경고
  3. E2E: INSPECT_001 2/2 A/100 정답, D/0 오답
  4. data_flow: 없음
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. ICC 약관 분기: ICC(A)=전위험, ICC(B)=열거위험, ICC(C)=최소담보
  2. 파손 시나리오: 한국해사검정 검정, 보험청구 5,000,000원
  3. 수량부족 시나리오: SGS 검정, ICC(C)에서는 수량부족 미담보
- 다음 Step에 영향: 없음

### Step 5.11: T32 수입 회계처리 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_im_acct_scenarios.py (신규 ~550줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 13필드, 2시나리오(원재료/기계장치), 36가이드, 3매핑, 1레이아웃, 1플로우
  2. validator: 147 시나리오 0 오류 4 경고
  3. E2E: IM_ACCT_001 2/2 A/100 정답, D 오답
  4. data_flow: IM_DEC_001→IM_ACCT_001 (reference, customs_duty/vat_amount)
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. 차변/대변 계정 분기: 원재료(식품) vs 기계장치(산업기계)
  2. Landed Cost 계산: 물품대금+관세+부가세+운임+보험+THC
  3. NCS: 85,355,000원, 대기업: 338,810,000원
- 다음 Step에 영향: IM_ACCT_001 Landed Cost가 IM_COST_001에서 참조

### Step 5.12: T33 수입원가 분석 보고 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_im_cost_scenarios.py (신규 ~400줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 11필드, 2시나리오(단일품목/복수품목), 33가이드, 0매핑, 1레이아웃, 1플로우
  2. validator: 147 시나리오 0 오류 4 경고
  3. E2E: IM_COST_001 2/2 A/100 정답, D/0 오답
  4. data_flow: IM_ACCT_001→IM_COST_001 (reference, total_landed_cost)
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. FormPanel 100% 단일 레이아웃 (참조문서 없음)
  2. 단위당 원가 계산: total_cost / quantity
  3. margin_analysis는 textarea=not_scored
- 다음 Step에 영향: 없음

### Step 5.13: T34 환노출 분석 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_fx_exposure_scenarios.py (신규 ~500줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 11필드, 3시나리오(수출/수입/혼합), 33가이드, 0매핑, 1레이아웃
  2. validator: 154 시나리오 0 오류 6 경고
  3. E2E: FX_EXPOSURE_001 3/3 A/100 정답, D/0 오답
  4. data_flow: 없음
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. Tier별 규모: NCS=$50K, 대기업=€2M, 중소=$200K
  2. 환율 시나리오: ±5%, ±10% 변동 시 손익 계산
  3. 자연헤지: 수출입 혼합 시 순노출만 관리
- 다음 Step에 영향: 없음

### Step 5.14: T35 선물환 헤지 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_fx_hedge_scenarios.py (신규 ~450줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 10필드, 3시나리오(매도/매입/소금액), 30가이드, 0매핑, 1레이아웃
  2. validator: 154 시나리오 0 오류 6 경고
  3. E2E: FX_HEDGE_001 3/3 A/100 정답, D/0 오답
  4. data_flow: 없음
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. 선물환율 = 현물환율 + 스왑포인트 (금리차 기반)
  2. 매도(수출)=환율하락 헤지, 매입(수입)=환율상승 헤지
  3. 헤지비용 = 계약금액 × |스왑포인트|
- 다음 Step에 영향: 없음

### Step 5.15: T36 외국환거래 신고 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_fx_report_scenarios.py (신규 ~350줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 10필드, 1시나리오(수입대금 지급), 30가이드, 0매핑, 1레이아웃
  2. validator: 154 시나리오 0 오류 6 경고
  3. E2E: FX_REPORT_001 1/1 A/100 정답, D/0 오답
  4. data_flow: 없음
  5. next build: 10 routes OK
  6. PROGRESS.md 업데이트
- 특이사항:
  1. $50,000 이상 외환거래 시 신고 의무
  2. 목적코드 331 = 수입대금 지급
  3. 신고기한: 거래일로부터 5영업일
- 다음 Step에 영향: 없음

### Step 5.16: T37 클레임 대응 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_claim_scenarios.py (신규 ~600줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 14필드, 6시나리오(수량/품질/지연 × 수출자/수입자), 42가이드, 0매핑, 1레이아웃
  2. validator: 165 시나리오 0 오류 8 경고
  3. E2E: CLAIM_001 6/6 A/100 정답, D/0~7.1 오답
  4. data_flow: 없음 (독립 태스크)
  5. next build: 10 routes OK (변경 없음)
  6. PROGRESS.md 업데이트
- 특이사항:
  1. 6종 시나리오: 3가지 클레임 유형(수량부족/품질불량/납기지연) × 2가지 역할(수출자/수입자)
  2. 레이아웃: FormPanel(50%) + EmailEditorPanel(50%)
  3. 수출자=대응(반박/수용), 수입자=제기(클레임 작성)
- 다음 Step에 영향: 없음

### Step 5.17: T38 원산지 검증 대응 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_origin_verify_scenarios.py (신규 ~500줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 12필드, 2시나리오(직접검증/간접검증), 36가이드, 4매핑, 1레이아웃
  2. validator: 165 시나리오 0 오류 8 경고
  3. E2E: OV_001 2/2 A/100 정답, D/0~7.1 오답
  4. data_flow: 없음 (독립 태스크)
  5. next build: 10 routes OK (변경 없음)
  6. PROGRESS.md 업데이트
- 특이사항:
  1. 직접검증(한-아세안 RVC) vs 간접검증(한-EU CTH) — FTA 협정별 판정기준 차이
  2. 매핑 4건: CO 원산지증명서 필드 매핑
  3. 검증 대응 기한 30일 준수 여부가 핵심
- 다음 Step에 영향: 없음

### Step 5.18: T39 전시회 후속 업무 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_exhibition_scenarios.py (신규 ~550줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 15필드, 3시나리오(NCS/대기업/중소), 45가이드, 0매핑, 1레이아웃
  2. validator: 165 시나리오 0 오류 8 경고
  3. E2E: EXHIBIT_001 3/3 A/100 정답, D/6.5 오답
  4. data_flow: 없음 (독립 태스크)
  5. next build: 10 routes OK (변경 없음)
  6. PROGRESS.md 업데이트
- 특이사항:
  1. 3단계 순차형: 명함 정리(card_input) → 이메일 팔로업(email_followup) → 보고서(report)
  2. 잠재고객 등급: A=구체적 논의, B=관심 표명, C=인사 교환만
  3. 시나리오별 연차 차이: 사원=명함+이메일, 대리=+보고서, 과장=+출장보고서
- 다음 Step에 영향: 없음

### Step 5.19: T40 실적분석/보고 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_perf_scenarios.py (신규 ~900줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 30필드, 6시나리오(3연차×2티어), 90가이드, 0매핑, 3레이아웃(연차별)
  2. validator: 177 시나리오 0 오류 11 경고
  3. E2E: PERF_001 6/6 A/100 정답, D/0 오답
  4. data_flow: 없음
  5. next build: 10 routes OK (변경 없음)
  6. PROGRESS.md 업데이트
- 특이사항:
  1. Phase 5에서 가장 복잡한 태스크 — 연차별 완전히 다른 UI
  2. 사원=FormPanel(실적 데이터 입력), 대리=EmailEditorPanel(보고 이메일), 과장=ChartPanel+ReportPanel(분석 보고서)
  3. task_layouts에 career_level별 3개 레코드 INSERT
  4. 30개 필드를 3개 섹션(사원_실적데이터/대리_보고이메일/과장_보고서)으로 분리
- 다음 Step에 영향: 없음

### Step 5.20: T41 휴면 바이어 재활성화 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_dormant_scenarios.py (신규 ~350줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 8필드, 1시나리오(NCS/사원), 24가이드, 0매핑, 1레이아웃
  2. validator: 177 시나리오 0 오류 11 경고
  3. E2E: DORMANT_001 1/1 A/100 정답, D/0 오답
  4. data_flow: 없음
  5. next build: 10 routes OK (변경 없음)
  6. PROGRESS.md 업데이트
- 특이사항:
  1. EmailEditorPanel 100% 레이아웃
  2. 피드백은 바이어 시점 (Nguyen 담당자 반응)
- 다음 Step에 영향: 없음

### Step 5.21: T42 인증수출자 자체평가 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_aeo_scenarios.py (신규 ~650줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 20필드, 1시나리오(NCS/과장), 60가이드, 0매핑, 1레이아웃
  2. validator: 177 시나리오 0 오류 11 경고
  3. E2E: AEO_001 1/1 A/100 정답, D/0 오답
  4. data_flow: 없음
  5. next build: 10 routes OK (변경 없음)
  6. PROGRESS.md 업데이트
- 특이사항:
  1. 20개 체크리스트 항목 전부 select (적합/부분적합/부적합/해당없음)
  2. 4개 카테고리: 원산지관리체계, 서류관리, 회계관리, 법규준수
  3. 과장급 한정 태스크
- 다음 Step에 영향: 없음

### Step 5.22: T43 수정신고/경정청구 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_amend_dec_scenarios.py (신규 ~500줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 15필드, 2시나리오(수정신고/경정청구), 45가이드, 0매핑, 1레이아웃
  2. validator: 177 시나리오 0 오류 11 경고
  3. E2E: AMEND_DEC_001 2/2 A/100 정답, D/0 오답
  4. data_flow: 없음
  5. next build: 10 routes OK (변경 없음)
  6. PROGRESS.md 업데이트
- 특이사항:
  1. 수정신고=자진 수정(가산세 10%), 경정청구=환급 요청
  2. CalcPanel(customs_valuation) 포함 3-col 레이아웃
  3. calculated 필드 3개: difference, penalty_amount, additional_tax
- 다음 Step에 영향: 없음

### Step 5.23: T44 사업계획서 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/seed_biz_plan_scenarios.py (신규 ~450줄)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. seed 실행: 15필드, 2시나리오(신시장 진출/기존시장 확대), 45가이드, 0매핑, 1레이아웃
  2. validator: 177 시나리오 0 오류 11 경고
  3. E2E: BIZ_PLAN_001 2/2 A/100 정답, D/0 오답
  4. data_flow: 없음
  5. next build: 10 routes OK (변경 없음)
  6. PROGRESS.md 업데이트
- 특이사항:
  1. ReportPanel 100% 레이아웃 — 과장급 한정
  2. SWOT 분석 프레임워크 적용 (강점/약점/기회/위협)
  3. 인도네시아 K-뷰티 진출 + 베트남 자동차부품 확대 2종
- 다음 Step에 영향: 없음

### Step 5.24: 수입 체인 관통 테스트 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/test_phase5_import_chain.py (신규)
- 검증 결과: 통과 — ALL CHECKS PASSED
  1. 체인A(T22~T24): 8시나리오, IM_CONTRACT→LC 데이터 플로우 정상
  2. 체인B(T25~T27): 13시나리오, IM_CONTRACT→IM_DEC, LC→IM_DEC 플로우 정상
  3. 체인C(T28~T31): 8시나리오, CARGO_TRACK→DO 플로우 정상
  4. 체인D(T32~T33): 4시나리오, IM_DEC→IM_ACCT→IM_COST 플로우 정상
  5. 데이터 플로우: 6개 연결 전체 검증 완료
  6. 전체 수입 체인 시나리오: 33개
- 특이사항: 없음
- 다음 Step에 영향: 없음

### Step 5.25: 공통/심화 모듈 테스트 (2026-03-13)
- 생성/수정한 파일:
  - backend/scripts/test_phase5_common.py (신규)
- 검증 결과: 통과 — ALL CHECKS PASSED
  1. 환율관리(T34~T36): 7시나리오, calc 필드 확인
  2. 이슈대응(T37~T38): 8시나리오, CLAIM_001 6종 전체 로딩, OV_001 매핑 4건
  3. 보고서(T39~T41): 10시나리오, PERF_001 3개 연차별 레이아웃 정상
  4. 심화(T42~T44): 5시나리오, AEO 20 select필드, AMEND_DEC 3 calculated필드, BIZ_PLAN 과장한정
  5. PERF_001 레이아웃: staff/senior/manager 3레코드, desktop+mobile 모두 존재
  6. 전체 시나리오: 177개, 0 오류
- 특이사항: 없음
- 다음 Step에 영향: 없음

### Step 5.26: Phase 5 통합 완료 (2026-03-13)
- 생성/수정한 파일:
  - docs/PROGRESS.md (Phase 5 완료 업데이트)
- 검증 결과: 통과 — Phase 5 전체 완료
  1. 전체 데이터 수량:
     - tasks: 44개
     - scenarios: 177개 (기존 114 + Phase 5 63)
     - task_fields: 577개
     - task_layouts: 46개 (T40 3개 연차별 포함)
     - task_guide_texts: 551개
     - task_field_mappings: 125개
     - task_data_flows: 30개 (기존 24 + Phase 5 6)
  2. 프론트엔드 빌드: 10 routes OK
  3. 백엔드 import: OK
- 특이사항: Phase 5 목표 시나리오 수 176개 대비 실제 177개 (T40 PERF_001이 6종으로 1개 추가)
- 다음 Step에 영향: Phase 6 시작 준비 완료

### Step 6.0: 사전 점검 + 관세청 API 연동 기반 설정 (2026-03-13)
- 생성/수정한 파일: backend/app/config.py (환경변수 7개 추가), backend/requirements.txt (패키지 3개 추가), backend/app/utils/xml_parser.py (신규), .env.example (환경변수 추가), backend/.env.example (환경변수 추가), docs/PROGRESS.md (Phase 6 체크박스 세분화)
- 검증 결과: 통과 — 4개 항목 전체 통과
  0. config.py 기존 필드(DATABASE_URL, JWT_SECRET_KEY, TIMEZONE, ALLOWED_ORIGINS 등) 유지 확인
  1. get_settings() 신규 필드 정상: CUSTOMS_API_KEY='', CUSTOMS_API_BASE_URL='http://apis.data.go.kr', OAUTH_REDIRECT_BASE='http://localhost:8001'
  2. parse_customs_xml 정상: 2개 item 파싱 OK, 빈 문자열→{}, 잘못된 XML→{}, body 없는 응답→header만 반환
  3. requirements.txt에 authlib>=1.3.0, anthropic>=0.39.0, matplotlib>=3.9.0 존재
- 특이사항: 없음. 모든 신규 환경변수는 기본값 설정으로 기존 환경 영향 없음
- 다음 Step에 영향: Step 6.1에서 CUSTOMS_API_KEY + xml_parser 사용하여 HS코드 API 연동

### Step 6.1: 관세청 API 3개 연동 (2026-03-13)
- 생성/수정한 파일: backend/app/services/customs_api_client.py (신규 ~200줄), backend/app/routers/external.py (3개 엔드포인트 추가)
- 검증 결과: 통과 — 4개 항목 전체 통과
  0. 기존 /api/external/ 엔드포인트 3개 (exchange-rate, hs-code, fta-psr) 유지 확인
  1. customs_api_client import OK
  2. Graceful Degradation 동작: API 키 없으면 모든 메서드 빈 dict 반환, is_configured=False
  3. external.py 라우터 6개 엔드포인트 (기존 3 + 신규 3) 확인
- 특이사항:
  1. 3개 API: 관세환율정보(customs_exchange_rate, TTL 7일), 수출입실적(trade_statistics, TTL 30일), 세관장확인(customs_check_items, TTL 90일)
  2. Graceful Degradation 3단계: (1)캐시 유효→캐시 반환, (2)API 키 없음→만료 캐시라도 반환, (3)캐시도 없음→에러 메시지(HTTP 200)
  3. 관세청 API URL 구조: /1220000/retrieveTrifFxrtInfo, /1220000/retrieveItemNationTradeStats, /1220000/retrieveCustHouseAgrgInfo
  4. 실제 API 호출은 .env에 CUSTOMS_API_KEY 설정 시 활성화됨
- 다음 Step에 영향: Step 6.2에서 HS코드 500개 시드 + TreePanel API 연동 시 customs-check 엔드포인트 활용 가능

### Step 6.2: HS코드 496개 시드 + FTA PSR 6개 시드 + TreePanel API 연동 (2026-03-13)
- 생성/수정한 파일: backend/scripts/seed_hs_data.py (신규), backend/scripts/seed_fta_psr_data.py (신규), backend/app/routers/external.py (수정), frontend/src/lib/api.ts (수정), frontend/src/components/panels/TreePanel.tsx (수정)
- 검증 결과: 통과 — 6개 항목 (0.py_compile 3파일 통과, 1.DB hs_code 496건 확인, 2.DB fta_psr 6건 확인, 3.계층구조 03→0306→030617 확인, 4.API 검색 새우=6건 확인, 5.tsc --noEmit 통과)
- 특이사항: HS코드 496건 (chapter 96 + heading 180 + subheading 149 + hsk 71). 6개 상세 계층 (수산물/화장품/편직의류/철강제품/기계류/전기기기). TreePanel에 API lazy loading + fallback 모드 추가
- 다음 Step에 영향: Step 6.3에서 FTA PSR API 연동 시 fta_psr 6건 시드 데이터 활용

### Step 6.3: APScheduler — 관세환율 주간 동기화 + 캐시 정리 (2026-03-13)
- 생성/수정한 파일: backend/app/services/scheduler.py (신규), backend/app/main.py (수정), backend/app/routers/external.py (수정)
- 검증 결과: 통과 — 4개 항목 (0.py_compile 3파일 통과, 1.scheduler import+job등록 확인, 2.POST sync-exchange-rates API키 미설정시 Graceful Degradation 확인, 3.서버 재시작+health OK 확인)
- 특이사항: 2개 스케줄 작업 (환율 동기화 매주 월 00:30 KST, 캐시 정리 매일 03:00 KST). APP_ENV=test 시 스케줄러 미시작. 수동 동기화 엔드포인트 추가
- 다음 Step에 영향: 없음

### Step 6.4: 크로스 체인 매핑 보완 + default_data 생성 (2026-03-13)
- 생성/수정한 파일: backend/scripts/seed_cross_chain_mappings.py (신규), backend/data/tasks/default_trade_data.json (신규), backend/app/services/trade_data_manager.py (수정)
- 검증 결과: 통과 — 4개 항목 (0.py_compile+JSON 검증 통과, 1.시드 스크립트 실행 성공 2건 신규+6건 보완, 2.크로스 체인 매핑 22건 중 field_mappings 있는 건 확인, 3.default_data 15개 키 로딩 확인)
- 특이사항: PI_001→CI_001 기존 reference→auto_fill로 변경 + field_mappings 추가. BL_001→EX_DEC_001, IM_DEC_001→DO_001 신규 삽입. 6건 기존 매핑 field_mappings 보완. 중간진입 default_data 7개 체인 프리로드 설정
- 다음 Step에 영향: 없음

### Step 6.5: AI 평가 완전 구현 — Claude Haiku (2026-03-13)
- 생성/수정한 파일: backend/app/services/ai_evaluator.py (수정), backend/data/tasks/ai_rubric_report.json (신규)
- 검증 결과: 통과 — 5개 항목 (0.py_compile 통과, 1.import+루브릭 로딩 확인, 2.should_evaluate PI_001=False/EMAIL_001=True 확인, 3.Claude Haiku API 실제 호출 성공 score=90점, 4.ai_rubric_report.json 유효 JSON)
- 특이사항: claude-3-haiku-20240307 모델 사용. AI_EVAL_TASKS 4개 등록 (EMAIL_001, MARKET_001, PERF_001, BIZ_PLAN_001). can_use_ai timezone 오류 수정 (aware→naive UTC 변환). 기존 루브릭(ai_rubric_email.json) 재활용, 보고서 루브릭 신규 생성
- 다음 Step에 영향: 없음

### Step 6.6: reports 라우터 + portfolio_settings API + 스키마 (2026-03-13)
- 생성/수정한 파일: backend/app/schemas/report.py (신규), backend/app/schemas/portfolio.py (신규), backend/app/routers/reports.py (신규), backend/app/main.py (수정), backend/app/schemas/__init__.py (수정)
- 검증 결과: 통과 — 5개 항목 (0.py_compile 4파일 통과, 1.Docker import 성공, 2.GET /templates 200 — 7개 조회, 3.GET/PUT /portfolio-settings 200 — 자동생성+업데이트 정상, 4.POST /portfolio-pdf 501 stub 정상)
- 특이사항: ReportTemplate PK가 UUID가 아닌 str 타입 (id 컬럼이 VARCHAR). PortfolioSettings에 theme 컬럼 없음 — 스키마에서 제외. 포트폴리오 기본 섹션 4개 (summary/task_list/best_works/skill_radar)
- 다음 Step에 영향: Step 6.7에서 portfolio-pdf 실제 구현 시 501 stub 교체

### Step 6.7: 포트폴리오 PDF — WeasyPrint + matplotlib 레이더 차트 (2026-03-13)
- 생성/수정한 파일: backend/app/services/pdf_generator.py (신규), backend/app/routers/reports.py (수정 — 501 stub→실제 구현), backend/Dockerfile (수정 — WeasyPrint 시스템 deps), backend/requirements.txt (수정 — weasyprint 63.1)
- 검증 결과: 통과 — 4개 항목 (0.py_compile 통과, 1.더미데이터 PDF 생성 성공 348KB, 2.API POST /portfolio-pdf 200 — 332KB PDF + Content-Type application/pdf, 3.레이더 차트 base64 이미지 정상)
- 특이사항: WeasyPrint 62.3 pydyf.transform 오류 → 63.1로 변경. Noto Sans CJK JP 폰트 사용 (KR 패키지가 JP로 등록됨). 14개 part를 6개 축(통관/FTA/서류/물류/회계/영업)으로 매핑. task_results 없어도 빈 포트폴리오 PDF 생성 가능
- 다음 Step에 영향: 없음

### Step 6.8: 대시보드 완전 교체 — 집계 API 3개 + Recharts 차트 + 8섹션 UI (2026-03-13)
- 생성/수정한 파일: backend/app/routers/profile.py (수정 — 3 endpoints 추가), frontend/src/app/dashboard/page.tsx (전면 교체), frontend/src/lib/api.ts (수정 — 4 API 함수 추가)
- 검증 결과: 통과 — 6개 항목 (0.기존 프로필 API 정상, 1.GET /stats 200 — 7키 반환, 2.GET /chain-progress 200 — 14체인, 3.GET /part-scores 200 — 6파트, 4.tsc --noEmit 통과, 5.next build 성공 — 9페이지 0에러)
- 특이사항: 14개 part를 6개 카테고리로 매핑 (pdf_generator와 동일). Recharts PieChart+RadarChart 사용. PDF 다운로드 버튼 대시보드에 통합. 대시보드 102KB (Recharts 포함)
- 다음 Step에 영향: 없음

### Step 6.9: /portfolio 미리보기+다운로드 + /settings 페이지 (2026-03-13)
- 생성/수정한 파일: frontend/src/app/portfolio/page.tsx (신규), frontend/src/app/settings/page.tsx (신규), frontend/src/app/dashboard/page.tsx (수정 — nav 링크), frontend/src/lib/api.ts (수정 — 2 API 추가)
- 검증 결과: 통과 — 4개 항목 (0.tsc --noEmit 통과, 1.next build 성공 — 11페이지 0에러, 2./portfolio 193KB + /settings 98KB, 3.기존 페이지 정상)
- 특이사항: 포트폴리오 미리보기는 HTML 기반 (PDF와 유사 레이아웃). 섹션 체크박스로 포함/제외 선택 + PUT /portfolio-settings 저장. 설정 페이지에서 프로필 생성/활성화 가능. 대시보드 헤더에 포트폴리오/설정 네비 링크 추가
- 다음 Step에 영향: 없음

### Step 6.10: UX 마무리 — Skeleton/Toast/EmptyState/AutoSave + 에러 처리 (2026-03-13)
- 생성/수정한 파일: frontend/src/components/common/Skeleton.tsx (신규), Toast.tsx (신규), EmptyState.tsx (신규), AutoSaveIndicator.tsx (신규), frontend/src/app/layout.tsx (수정 — ToastContainer), frontend/src/app/dashboard/page.tsx (수정 — Skeleton+EmptyState), frontend/src/lib/api.ts (수정 — 글로벌 에러 처리)
- 검증 결과: 통과 — 3개 항목 (0.tsc --noEmit 통과, 1.next build 성공 — 11페이지 0에러, 2.기존 기능 무영향)
- 특이사항: api.ts에 401→로그인 리다이렉트, 403→Toast, 500→Toast, 네트워크에러→Toast 처리. Toast는 동적 import로 SSR 안전. 대시보드에 Skeleton 로딩 + EmptyState 프로필 없음 적용
- 다음 Step에 영향: 없음

### Step 6.11: OAuth 소셜 로그인 (Google/Kakao) (2026-03-13)
- 생성/수정한 파일: backend/app/models/user.py (수정 — oauth_provider/oauth_id 추가, password_hash nullable), backend/alembic/versions/add_oauth_to_users.py (신규 — Alembic 마이그레이션), backend/app/routers/auth.py (수정 — OAuth 4 endpoints + 헬퍼 2개), frontend/src/app/auth/login/page.tsx (수정 — 소셜 로그인 버튼 + Suspense), frontend/src/app/auth/register/page.tsx (수정 — 소셜 로그인 버튼), frontend/src/app/auth/callback/page.tsx (신규 — OAuth 콜백 핸들러)
- 검증 결과: 통과 — 5개 항목 전체 통과
  1. Alembic 마이그레이션: a1b2c3d4e5f6 → a3f7c9d01234 성공 (oauth_provider/oauth_id 컬럼 + uq_users_oauth 제약조건)
  2. 기존 이메일 로그인: register 201 + login 200 — 토큰 발급 정상
  3. OAuth 키 미설정 시: Google/Kakao 모두 400 에러 (Graceful Degradation)
  4. Next.js 빌드: 12 페이지 성공 (auth/callback 신규 포함)
  5. Suspense 래핑: useSearchParams() SSR 프리렌더 에러 해결 (login + callback)
- 특이사항:
  1. authlib 미사용 — httpx 직접 구현 (OAuth2 코드 교환 → 사용자 정보 → JWT)
  2. _oauth_login_or_register: oauth_id 조회 → 이메일 매칭 → 신규 생성 3단계
  3. login 엔드포인트에 password_hash null 가드 추가 (OAuth 사용자 이메일 로그인 방지)
  4. 실제 OAuth 동작은 .env에 GOOGLE_CLIENT_ID/SECRET, KAKAO_CLIENT_ID/SECRET 설정 필요
- 다음 Step에 영향: 없음

### Step 6.12: 5개 서비스 단위 테스트 — pytest 45케이스 (2026-03-13)
- 생성/수정한 파일: backend/tests/conftest.py (신규 — MockTaskField + 공통 fixture), backend/tests/test_evaluation_engine.py (신규 — 15 케이스), backend/tests/test_feedback_generator.py (신규 — 8 케이스), backend/tests/test_scenario_engine.py (신규 — 8 케이스), backend/tests/test_guide_engine.py (신규 — 6 케이스), backend/tests/test_trade_data_manager.py (신규 — 8 케이스)
- 검증 결과: 통과 — 45 passed, 0 failed (1.04s)
  1. evaluation_engine: auto_validate 6개 + rule_evaluate 6개 + calc_grade 3개 = 15 케이스
  2. feedback_generator: 등급별 피드백 4개 + 오류 요약 2개 + 기본 메시지 1개 + 한국어 톤 1개 = 8 케이스
  3. scenario_engine: _get_nested_value 4개 + load/load_refs 3개 + feedbacks 구조 1개 = 8 케이스
  4. guide_engine: get_levels 1개 + update_levels 4개 + toggle 1개 = 6 케이스
  5. trade_data_manager: _TASK_KEY_MAP 3개 + _INITIAL_TRADE_DATA 2개 + update/save 3개 = 8 케이스
- 특이사항:
  1. DB 의존 메서드는 AsyncMock으로 모의 (실제 DB 불필요)
  2. evaluation_engine + feedback_generator는 순수 로직 테스트 (DB 미사용)
  3. 6 warnings: datetime.utcnow() deprecation (guide_engine, trade_data_manager) — 기능 영향 없음
- 다음 Step에 영향: 없음

### Step 6.13: 수출/수입 전체 관통 테스트 (2026-03-13)
- 생성/수정한 파일: backend/scripts/test_full_flow.py (신규 — 전체 관통 테스트 스크립트)
- 검증 결과: 통과 — 전체 관통 테스트 ALL PASS
  1. 수출 관통: 20태스크 A/100 (MARKET→BUYER→PI→CONTRACT→ORDER→CI→PL→SI→CLP→BL→SHIP_NOTICE→HS→EX_REQ→EX_DEC→PSR→OC→CO→DOC_SET→PAYMENT→DRAWBACK)
  2. 수입 관통: 12태스크 A/100 (IM_CONTRACT→LC→PURCHASE_CERT→IM_REQ→IM_DEC→BONDED→CARGO_TRACK→DO→DEMURRAGE→INSPECT→IM_ACCT→IM_COST)
  3. 공통/심화: 11태스크 A/100 (FX_EXPOSURE→FX_HEDGE→FX_REPORT→CLAIM→OV→EXHIBIT→PERF→DORMANT→AEO→AMEND_DEC→BIZ_PLAN)
  4. 이메일: 20/20 PASS (EMAIL_001 × 20 sub_tasks)
  5. 크로스체인 플로우: 32건 (PI→CI auto_fill, CI→EX_DEC auto_fill, HS→PSR context 등)
  6. DB 통계: 44 tasks, 14 chains, 177 scenarios, 577 fields, 46 layouts, 32 flows, 1653 guides
- 특이사항:
  1. 서비스 직접 호출 방식 (HTTP API 아닌 EvaluationEngine.auto_validate/rule_evaluate/calc_grade 직접)
  2. answer_keys를 submitted_data로 사용하여 100% 정답 제출 시뮬레이션
  3. APP_ENV=test로 SQL echo 비활성화
- 다음 Step에 영향: 없음

### Step 6.14: 계산 검증 + 통합 테스트 (2026-03-13)
- 생성/수정한 파일: backend/scripts/verify_calculations.py (신규 — calculated 필드 역검증)
- 검증 결과: 통과 — 6개 항목 전체 통과
  1. 계산 검증: 12태스크, 104 calculated 필드, 0 오류 (IM_DEC_001 세액 = duty + vat + agriculture_tax 확인)
  2. 시나리오 validator: 177개 0 오류 11 경고 (tier 간 task_specific_data 키 차이 — 정상)
  3. 보안 테스트: answer_keys 미노출 확인 (CI_001 9개 시나리오 응답에 answer_keys 없음)
  4. pytest: 45 passed, 0 failed (0.86s)
  5. Next.js 빌드: 12 페이지 성공
  6. DB 통계: 44 tasks, 14 chains, 177 scenarios, 577 fields, 46 layouts, 32 flows, 1653 guides
- 특이사항:
  1. total_tax = duty + vat + agriculture_tax + education_tax (초기 수식에 농특세 누락 → 수정)
  2. 12개 태스크에 calculated 필드 존재 (CI/PI/CONTRACT/ORDER/CLP/EX_DEC/PSR/IM_CONTRACT/IM_DEC/DRAWBACK/PERF/AMEND_DEC)
- 다음 Step에 영향: 없음

### Step 6.15: 배포 설정 — CI/CD GitHub Actions (2026-03-13)
- 생성/수정한 파일:
  - .github/workflows/ci.yml (신규 — 3 jobs: backend-test, frontend-build, security-check)
  - .github/workflows/deploy.yml (신규 — 2 jobs: deploy-frontend Vercel, deploy-backend Railway)
  - .env.example (수정 — BACKEND_URL 8000→8001)
  - backend/.env.example (수정 — BACKEND_URL 8000→8001)
- 검증 결과: 통과 — 4개 항목
  1. ci.yml 구조: backend-test(PostgreSQL 16 service + pytest), frontend-build(Node 20 + tsc + next build), security-check(answer_keys leak + hardcoded secrets)
  2. deploy.yml 구조: Vercel(vercel-action) + Railway(railway-deploy), main branch push 트리거
  3. .env.example: BACKEND_URL=http://localhost:8001 (기존 8000에서 수정)
  4. GitHub Secrets 의존: VERCEL_TOKEN, VERCEL_ORG_ID, VERCEL_PROJECT_ID, RAILWAY_TOKEN
- 특이사항: 없음
- 다음 Step에 영향: Step 6.16에서 배포 실행 시 이 워크플로우 사용

### Step 6.16: Phase 6 통합 완료 + 최종 문서화 (2026-03-13)
- 생성/수정한 파일:
  - docs/PROGRESS.md (최종 업데이트 — Phase 6 완료, 프로젝트 산출물 요약)
  - docs/DEPLOY_CHECKLIST.md (신규 — 배포 수동 검증 체크리스트)
- 검증 결과: 통과 — 4개 항목
  1. TypeScript 타입 체크: tsc --noEmit 통과
  2. Next.js 빌드: 13개 라우트 성공 (static 9 + dynamic 3 + not-found 1)
  3. 백엔드 import: Docker 환경에서 정상 동작 확인
  4. Git 커밋 이력: 76개 커밋 (Phase 0~6)
- 특이사항:
  1. 실제 배포(Vercel/Railway)는 GitHub 리모트 설정 및 시크릿 설정 후 진행 가능
  2. DEPLOY_CHECKLIST.md에 배포 절차 + 수동 검증 항목 정리
- 다음 Step에 영향: 없음 (프로젝트 완료)

---

## 프로젝트 최종 산출물 요약

| 영역 | 산출물 | 수량 |
|---|---|---|
| DB 모델 | SQLAlchemy 모델 (19 테이블) | 20 파일 |
| Alembic | 마이그레이션 버전 | 5 |
| API 라우터 | FastAPI 라우터 | 11 |
| 서비스 | 백엔드 비즈니스 로직 서비스 | 11 |
| 스키마 | Pydantic 스키마 | 10 파일 |
| 프론트 페이지 | Next.js App Router 페이지 | 12 |
| 패널 | 프론트엔드 패널 컴포넌트 | 13 |
| 태스크 | 메인 41 + 심화 3 | 44 |
| 체인 | 수출 5 + 수입 4 + 공통 5 | 14 |
| 시나리오 | 3-Tier x 3-Career 조합 | 177 |
| 가이드 텍스트 | 필드별 Lv1~3 | 1,653 |
| 필드 | task_fields | 577 |
| 데이터 플로우 | cross-chain mappings | 32 |
| 레이아웃 | task_layouts | 46 |
| 테스트 | pytest 케이스 | 45 |
| 스크립트 | 시드/검증/테스트 스크립트 | 58 |
| CI/CD | GitHub Actions 워크플로우 | 2 |
| Docker | Dockerfile + docker-compose | 3 |
| 백엔드 LoC | Python (app/) | ~5,500 |
| 프론트엔드 LoC | TypeScript (src/) | ~5,800 |
| Git 커밋 | Phase 0~6 | 77 |
