# 무역 실무 시뮬레이터 — 구현 체크리스트 v1.1

> 이 문서는 모든 구현 항목을 추적합니다.
> 완료 시 □ → ✅ 로 변경합니다.
> 새 대화를 시작할 때 이 문서를 먼저 확인하여 진행 상태를 파악합니다.

---

## Phase 0: 프로젝트 초기화 + 보완

### 0.1 프로젝트 폴더 구조
- ✅ 프로젝트 폴더 구조 생성 (backend/frontend/data)

### 0.2 Docker + 환경 설정
- ✅ Docker Compose (PostgreSQL + FastAPI + Next.js)
- ✅ .env / .env.example 생성
- ✅ config.py / database.py / main.py 기본 설정
- ✅ 프론트엔드 Next.js + Tailwind 초기화

### 0.3 Alembic + Git
- ✅ Alembic 비동기 마이그레이션 설정
- ✅ Git 초기화 + 첫 커밋

### 0.4 외부 데이터 수집 계획
- ✅ docs/EXTERNAL_DATA_PLAN.md 작성
- ✅ backend/data/external/ 폴더 구조 생성

### 0.5 보완 (냉정 검토 반영)
- ✅ config.py에 TIMEZONE = "Asia/Seoul" 추가
- ✅ CORS 허용 도메인을 환경변수(ALLOWED_ORIGINS)로 관리
- ✅ EXTERNAL_DATA_PLAN.md에 채점 규칙 확정 항목 추가
- ✅ EXTERNAL_DATA_PLAN.md에 시나리오 validator 설계 항목 추가
- ✅ EXTERNAL_DATA_PLAN.md에 trade_data 스키마 정의 항목 추가

---

## Phase 1: 기반 시스템 (2~3주)

### 1.1 DB 설계 + 마이그레이션
- □ PostgreSQL 설정 + Docker Compose
- □ Alembic 초기화
- □ [테이블 1] users 생성
- □ [테이블 2] user_profiles 생성
- □ [테이블 3] tasks 생성
- □ [테이블 4] task_fields 생성
- □ [테이블 5] task_field_mappings 생성
- □ [테이블 6] task_guide_texts 생성
- □ [테이블 7] task_layouts 생성
- □ [테이블 8] task_data_flows 생성
- □ [테이블 9] sub_tasks 생성
- □ [테이블 10] chains 생성
- □ [테이블 11] chain_tasks 생성
- □ [테이블 12] scenarios 생성
- □ [테이블 13] trade_sessions 생성
- □ [테이블 14] task_results 생성
- □ [테이블 15] user_guide_levels 생성
- □ [테이블 16] user_progress 생성
- □ [테이블 17] report_templates 생성
- □ [테이블 18] external_data_cache 생성
- □ [테이블 19] portfolio_settings 생성
- □ 전체 인덱스 생성
- □ 마이그레이션 테스트

### 1.2 인증 시스템
- □ JWT 설정 (access + refresh token)
- □ POST /auth/register
- □ POST /auth/login
- □ GET /auth/me
- □ 비밀번호 해싱 (bcrypt)
- □ 인증 미들웨어 (Depends)

### 1.3 프로필 시스템
- □ POST /profile (새 프로필 생성)
- □ GET /profile (프로필 목록)
- □ PUT /profile/{id} (수정)
- □ PUT /profile/{id}/activate (활성 전환)
- □ GET /profile/{id}/progress (진행 현황)

### 1.4 기초 데이터 시딩
- □ 41개 메인 + 3개 심화 = 44개 태스크 데이터 (tasks 테이블)
- □ 14개 체인 데이터 (chains + chain_tasks)
- □ 이메일 하위 태스크 20개 (sub_tasks)
- □ 보고서 양식 7종 (report_templates)
- □ 채점 규칙 (scoring_rules.json + grade_rules.json)
- □ 거래 데이터 스키마 (trade_data_schema.json) — 최상위 키 정의
- □ 시딩 스크립트 (seed.py)
- □ 시딩 테스트

### 1.5 프론트 기초
- □ Next.js 프로젝트 초기화
- □ Tailwind 설정
- □ Zustand 설정 (authStore, taskStore, guideStore)
- □ API 클라이언트 (lib/api.ts)
- □ 로그인/회원가입 페이지
- □ 프로필 설정 페이지 (/setup)
- □ 기본 레이아웃 (네비게이션, 사이드바)

---

## Phase 2: 핵심 엔진 (4~5주)

### 2.1 패널 컴포넌트 13개
- □ FormPanel (양식 기입 — React Hook Form 연동)
- □ DocViewerPanel (참조문서 뷰어 — 하이라이트 지원)
- □ EmailEditorPanel (이메일 에디터)
- □ ChatPanel (시나리오 선택지 — 네고/클레임 판단용. 2~3개 선택지 UI)
- □ ComparePanel (좌우 문서 대조 — 필드 클릭→정상/오류 토글+사유입력. 사원급 힌트는 GuidePanel 연동)
- □ CalcPanel (계산 시트)
- □ TreePanel (트리 탐색 — HS코드 관세율표)
- □ ChartPanel (차트 — Recharts)
- □ ReportPanel (보고서 양식)
- □ GuidePanel (적응형 가이드 + 참조 하이라이트)
- □ FeedbackPanel (상대방 반응 + 등급 + 상세보기)
- □ EventBar (돌발 이벤트)
- □ ScenarioBar (시나리오 브리핑)

### 2.2 조합형 레이아웃 시스템
- □ DesktopLayout.tsx (패널 배치 렌더러)
- □ MobileLayout.tsx (탭 전환 렌더러)
- □ 레이아웃 JSON 로딩 (task_layouts → 패널 렌더링)
- □ 반응형 전환 (데스크톱↔모바일 자동 감지)

### 2.3 시나리오 엔진 (백엔드)
- □ ScenarioEngine.load() — 프로필 매칭 시나리오 로딩
- □ ScenarioEngine.load_refs() — 참조문서 데이터 로딩
- □ ScenarioEngine.inject_trade_data() — 체인 모드: 이전 데이터 주입
- □ ScenarioEngine.generate_default() — 개별 모드: 기본 데이터 생성
- □ GET /scenarios/{task_id} (answer_keys 제외 보안)
- □ GET /scenarios/{scenario_id}/refs

### 2.4 채점 엔진 (3단계)
- □ scoring_rules.json 로딩 서비스
- □ grade_rules.json 로딩 서비스
- □ EvaluationEngine.auto_validate() — 1단계: 필드 검증
- □ EvaluationEngine.rule_evaluate() — 2단계: 정답 DB 비교 + 부분점수 (scoring_rules.json 기준)
- □ EvaluationEngine.calc_grade() — 등급 결정 (grade_rules.json 기준)
- □ AI Evaluator — 3단계: Claude/GPT API 비동기 호출
- □ POST /submit/{task_id} — 1~2단계 즉시 + 3단계 비동기
- □ GET /submit/{result_id}/ai-status — AI 상태 폴링
- □ 무료 사용자 일일 AI 평가 횟수 제한 (3회, KST 기준 리셋)
- □ ScenarioPublic/ScenarioFull Pydantic 스키마 분리 (answer_keys 보안)
- □ answer_keys 미노출 자동 테스트

### 2.5 피드백 시스템
- □ FeedbackGenerator.select() — 등급/오류유형별 멘트 선택
- □ 피드백 표시 UI (FeedbackPanel)
- □ 상세보기 모달 (필드별 ✅⚠️❌)

### 2.6 가이드 시스템
- □ GuideEngine.get_levels() — 사용자별 가이드 레벨 조회
- □ GuideEngine.update_levels() — 결과에 따른 레벨 조절
- □ 적응형 가이드 UI (guide_level별 말풍선)
- □ 참조 하이라이트 UI (필드 클릭 → 참조문서 하이라이트)
- □ 가이드 토글 (ON/OFF)

### 2.7 세션/자동저장
- □ TradeDataManager — 거래 데이터 관리
- □ POST /sessions — 새 세션 생성
- □ PUT /sessions/{id}/draft — 자동저장 (서버)
- □ Zustand persist (localStorage 자동저장)
- □ 30초 서버 동기화 로직
- □ 임시저장 복원 UI

### 2.8 외부 API 캐싱
- □ CacheManager — 캐시 동기화 서비스
- □ 한국은행 환율 동기화 (하루 1회)
- □ 관세청 HS코드 동기화 (월 1회)
- □ GET /external/exchange-rate (캐시에서 응답)
- □ GET /external/hs-code/{code} (캐시에서 응답)

### 2.9 시나리오 Validator (v1.1 추가)
- □ validator_spec.md 기반 Python 스크립트 구현
- □ answer_keys ↔ task_fields field_key 일치 검증
- □ feedbacks에 normal/minor_error/major_error 존재 검증
- □ events 분기 트리 유효성 검증 (끊긴 노드 없음)
- □ 같은 태스크의 시나리오 간 task_specific_data 구조 일치 검증
- □ CI에 validator 자동 실행 연동

### 2.10 메인 페이지
- □ 대시보드 (/dashboard) — 진행 현황
- □ 체인 모드 선택 (/flow/export, /flow/import)
- □ 파트 모드 선택 (/part/{partId})
- □ 개별 태스크 선택
- □ 태스크 작업 화면 (/task/{taskId}/work)
- □ 결과 화면 (/task/{taskId}/result)

---

## Phase 3: 수출 체인2+3 (서류선적 + 통관, 9개 태스크)

### 수출 체인2: 서류·선적

#### T01: CI 작성
- □ 레이아웃 JSON (task_layouts)
- □ 필드 정의 (task_fields) — 약 15필드
- □ 참조 매핑 (task_field_mappings) — PI→CI 필드 매핑
- □ 가이드 텍스트 Lv1~3 (task_guide_texts) — 필드별 3단계
- □ 데이터 흐름 (task_data_flows) — PI→CI (reference), CI→BL (compare)
- □ 시나리오: NCS×사원 / NCS×대리 / NCS×과장
- □ 시나리오: 대기업×사원 / 대기업×대리 / 대기업×과장
- □ 시나리오: 중소×사원 / 중소×대리 / 중소×과장
- □ 정답 데이터 (answer_keys) — 시나리오별
- □ 피드백 멘트 (정상/경미/중대) — 시나리오별
- □ 이벤트 시나리오 (있으면)
- □ 통합 테스트

#### T02: PL 작성
- □ 레이아웃 JSON
- □ 필드 정의 — 중량/CBM 계산 포함
- □ 참조 매핑 — CI→PL
- □ 가이드 텍스트 Lv1~3
- □ 데이터 흐름 — CI→PL (reference)
- □ 시나리오 (Tier/연차 차이 미미 → 1종만)
- □ 정답 + 피드백
- □ 통합 테스트

#### T03: S/I 작성 + 포워더 Booking
- □ 레이아웃 JSON (양식+이메일)
- □ 필드 정의
- □ 참조 매핑 — CI/PL→S/I
- □ 가이드 텍스트 Lv1~3
- □ 데이터 흐름 — CI→S/I (reference)
- □ 시나리오: 3-Tier×연차 (약 4종)
- □ 정답 + 피드백
- □ 통합 테스트

#### T04: CLP 작성
- □ 레이아웃 JSON
- □ 필드 정의 — 컨테이너 적재 계산
- □ 가이드 텍스트
- □ 시나리오 (약 2종)
- □ 정답 + 피드백
- □ 통합 테스트

#### T05: B/L Draft 확인 + Amendment
- □ 레이아웃 JSON (ComparePanel 중심)
- □ 의도적 오류 삽입 로직
- □ 오류 마킹 UI
- □ 데이터 흐름 — CI/PL→B/L (compare)
- □ 시나리오: 3-Tier×연차 (약 6종)
- □ Amendment 이메일 에디터
- □ 정답(오류 위치) + 피드백
- □ 통합 테스트

#### T06: 선적통지 (체인 내 통합)
- □ 이메일 에디터 (필수정보: 선박명/ETD/ETA/B/L No)
- □ 시나리오 (1종)
- □ 정답 + 피드백
- □ 통합 테스트

### 수출 체인3: 통관

#### T07: HS코드 확인
- □ 레이아웃 JSON (TreePanel 중심)
- □ TreePanel에 관세율표 데이터 연동 (external_data_cache)
- □ 분류 근거 작성 폼
- □ 가이드 텍스트
- □ 시나리오: 연차별 (약 6종)
- □ 정답(HS 10단위) + 부분점수(6단위=80%)
- □ 피드백
- □ 통합 테스트

#### T08: 수출요건 확인 (전략물자 포함)
- □ 레이아웃 JSON
- □ 체크리스트 UI (전략물자/226조/대외무역법)
- □ 시나리오 (약 2종)
- □ 정답 + 피드백
- □ 통합 테스트

#### T09: 수출신고서 작성
- □ 레이아웃 JSON (양식+참조+이벤트)
- □ 필드 정의 — 약 40필드
- □ 참조 매핑 — CI/PL→신고서
- □ 가이드 텍스트 Lv1~3 — 40필드 × 3레벨
- □ FOB 환율 환산 계산 (CalcPanel or 자동계산)
- □ 데이터 흐름 — CI→신고서 (reference+auto_fill)
- □ 세관 보완요구 이벤트
- □ 시나리오: 3-Tier×연차 (9종)
- □ 정답 + 피드백
- □ 통합 테스트

### Phase 3 완료 체크
- □ 체인2 전체 플로우 테스트 (CI→PL→S/I→CLP→B/L→선적통지)
- □ 체인3 전체 플로우 테스트 (HS→요건→신고서)
- □ 체인2→3 데이터 흐름 테스트 (CI 데이터가 신고서에 반영, trade_data_schema 기준)
- □ 체인2+3 모든 시나리오 validator 통과 확인
- □ 체인2+3 모든 채점이 scoring_rules/grade_rules 기준으로 작동 확인

---

## Phase 4: 수출 체인1+4+5 + 이메일 (15개 태스크)

### 수출 체인1: 영업·계약

#### T10: 해외시장조사 (리디자인: 상사 지시 대응형)
- □ 레이아웃 JSON
- □ 리디자인 시나리오 재설계 (급한 업무지시 맥락)
- □ 보고서 양식 (수신자: 과장/대표)
- □ 시나리오 (약 3종)
- □ 정답 + 피드백 (상사 반응)
- □ 통합 테스트

#### T11: 바이어 선별+팔로업 (리디자인: 명함 기반)
- □ 레이아웃 JSON (리스트+이메일)
- □ 리디자인 시나리오 재설계 (명함 5장 기반)
- □ AI 바이어 응답 시뮬
- □ 시나리오 (약 2종)
- □ 정답 + 피드백
- □ 통합 테스트

#### T12: PI 작성 + 가격 네고 (시나리오수정)
- □ 레이아웃 JSON (양식+이메일+ChatPanel)
- □ 원가 데이터 사전 제공 (시작점 변경)
- □ AI 바이어 네고 ChatPanel 연동
- □ 품의서 양식 (ReportPanel)
- □ 시나리오: 3-Tier×연차 (9종)
- □ 정답 + 피드백
- □ 통합 테스트

#### T13: 수출계약 검토 (리디자인: 작성→검토로 변경)
- □ 레이아웃 JSON (ComparePanel 중심 — 계약서 검토)
- □ 리디자인: 바이어 계약서에 의도적 불리 조항 삽입
- □ 조항 마킹 UI
- □ 수정요청 이메일 에디터
- □ 시나리오: 3-Tier×연차 (약 6종)
- □ 정답(불리 조항 위치) + 피드백
- □ 통합 테스트

#### T14: 오더관리
- □ 레이아웃 JSON (양식+일정표+이메일)
- □ PO 뷰어
- □ 오더관리 대장 (엑셀형 UI)
- □ 납기 추적 UI
- □ 지연 이벤트
- □ 시나리오: 3-Tier×연차 (9종)
- □ 정답 + 피드백
- □ 통합 테스트

### 수출 체인4: FTA·원산지

#### T15: PSR 판정 (BOM 기반)
- □ 레이아웃 JSON (CalcPanel 중심)
- □ FTA포털 PSR 데이터 연동 (캐시)
- □ CTC/RVC 계산 시트
- □ 판정 결과서 양식
- □ 시나리오: 연차별 (약 6종)
- □ 정답 + 피드백
- □ 통합 테스트

#### T16: 원산지확인서 수집
- □ 레이아웃 JSON (리스트+이메일+양식)
- □ 공급업체 요청 이메일
- □ 확인서 검토 UI (의도적 오류)
- □ 관리대장 양식
- □ 시나리오 (약 3종)
- □ 정답 + 피드백
- □ 통합 테스트

#### T17: C/O 발급
- □ 레이아웃 JSON
- □ C/O 양식 (협정별: Form AK/EUR.1/자율증명)
- □ 시나리오 (약 2종)
- □ 정답 + 피드백
- □ 통합 테스트

### 수출 체인5: 대금·마무리

#### T18: 서류세트 구성 (L/C건)
- □ 레이아웃 JSON (체크리스트+ComparePanel)
- □ L/C Documents Required 대조
- □ 시나리오 (약 2종)
- □ 정답 + 피드백
- □ 통합 테스트

#### T19: 대금수령(T/T) or 은행네고(L/C)
- □ 레이아웃 JSON (2가지: T/T용, L/C용)
- □ T/T: 입금확인+송금신청서+미수금관리
- □ L/C: MT700 뷰어+서류대조+Discrepancy 대응
- □ 시나리오: 3-Tier×연차 (9종)
- □ 정답 + 피드백
- □ 통합 테스트

#### T20: 관세환급 + 회계처리 (통합)
- □ 레이아웃 JSON
- □ 간이정액환급률표 연동 (캐시)
- □ 환급액 계산 + 회계전표
- □ 시나리오: 시나리오수정 (약 3종)
- □ 정답 + 피드백
- □ 통합 테스트

### 공통: 이메일

#### T21: 무역 영문이메일 (20+ 상황)
- □ 레이아웃 JSON (EmailEditorPanel 중심)
- □ 상황 선택 UI (20개 하위 태스크)
- □ AI 첨삭 연동 (Claude/GPT)
- □ 모범답안 비교 뷰어
- □ 하위 태스크별 시나리오 20개
- □ AI 평가 루브릭 (문법30%/용어30%/톤20%/완성도20%)
- □ 통합 테스트

### Phase 4 완료 체크
- □ 체인1 전체 플로우 테스트
- □ 체인4 전체 플로우 테스트
- □ 체인5 전체 플로우 테스트
- □ 수출 전체 플로우 (체인1→2→3→4→5) 데이터 흐름 테스트 (trade_data_schema 기준)
- □ 이메일 20상황 전체 테스트
- □ Phase 4 모든 시나리오 validator 통과 확인

---

## Phase 5: 수입 전체 + 공통 (23개 태스크)

### 수입 체인A: 계약·발주

#### T22: 수입계약 + 결제조건 결정
- □ 레이아웃 + 필드 + 시나리오 (약 3종) + 정답 + 피드백 + 테스트

#### T23: L/C 개설 or T/T 송금
- □ 레이아웃 + 필드 + 시나리오 (약 4종) + 정답 + 피드백 + 테스트

#### T24: 구매확인서 (시나리오수정)
- □ 레이아웃 + 필드 + 시나리오 (1종) + 정답 + 피드백 + 테스트

### 수입 체인B: 수입통관

#### T25: 수입요건 확인 (업종 선택형)
- □ 레이아웃 + 업종 선택 UI + 시나리오 (약 2종) + 테스트

#### T26: 수입신고서 + 과세가격 + 세액산출
- □ 레이아웃 + 필드(40+) + 과세가격 계산 + FTA 비교 + 시나리오 (9종) + 테스트

#### T27: 보세화물 관리 (체인 내 통합)
- □ 레이아웃 + 장치기간 계산 + 시나리오 (1종) + 테스트

### 수입 체인C: 물류·입고

#### T28: 화물 추적 + 이슈 대응
- □ 레이아웃 + 추적 UI + 이벤트 + 이메일 + 시나리오 (약 2종) + 테스트

#### T29: D/O 교환 + 내륙운송
- □ 레이아웃 + 절차 UI + 비용 명세 + 시나리오 (약 2종) + 테스트

#### T30: Demurrage 관리
- □ 레이아웃 + Free Time 계산 + 비용 산출 + 연장 이메일 + 시나리오 (약 2종) + 테스트

#### T31: 화물 검수 (보험청구)
- □ 레이아웃 + 사고보고서 + 보험청구서 + 이메일 + 시나리오 (약 2종) + 테스트

### 수입 체인D: 정산

#### T32: 수입 회계처리
- □ 레이아웃 + 회계전표 + Landed Cost 계산 + 시나리오 (약 2종) + 테스트

#### T33: 수입원가 분석 보고
- □ 레이아웃 + 보고서 양식 + 시나리오 (약 2종) + 테스트

### 공통: 환율관리

#### T34: 환노출 분석 (시나리오수정)
- □ 레이아웃 (CalcPanel+ChartPanel) + 시나리오 (약 3종) + 테스트

#### T35: 선물환 헤지 (시나리오수정)
- □ 레이아웃 + 헤지 시뮬 + 시나리오 (약 3종) + 테스트

#### T36: 외국환거래 신고
- □ 레이아웃 + 신고서 양식 + 시나리오 (1종) + 테스트

### 공통: 이슈대응

#### T37: 클레임 대응 (시나리오수정)
- □ 레이아웃 (양식+이메일+ChatPanel) + 사내 소통 + AI 바이어 + 시나리오 (약 6종) + 테스트

#### T38: 원산지 검증 대응
- □ 레이아웃 + 소명서 작성 + 자료 체크리스트 + 시나리오 (약 2종) + 테스트

### 공통: 보고서

#### T39: 전시회 후속 업무 + 보고 (리디자인)
- □ 리디자인: 명함 분석→팔로업→보고
- □ 레이아웃 + 보고서 양식 + 시나리오 (약 3종) + 테스트

#### T40: 실적분석/보고 (리디자인: 연차별 분리)
- □ 리디자인: 사원=데이터 정리, 대리=간단 보고, 과장=전략 보고서
- □ 레이아웃 + ChartPanel + 시나리오 (약 6종) + 테스트

#### T41: 휴면 바이어 재활성화 (리디자인)
- □ 리디자인: 거래선관리 → 이메일 발송 중심
- □ 레이아웃 + 이메일 + 시나리오 (1종) + 테스트

### 심화 모듈

#### T42: 인증수출자 자체평가
- □ 핵심 20항목 체크리스트 + 개선계획 양식 + 시나리오 + 테스트

#### T43: 수정신고/경정청구
- □ 양식 + 세액 차이 계산 + 가산세 계산 + 시나리오 + 테스트

#### T44: 사업계획서 (과장급 한정)
- □ 보고서 양식 + 시나리오 + 테스트

### Phase 5 완료 체크
- □ 수입 체인A→B→C→D 전체 플로우 테스트
- □ 공통 모듈 전체 테스트
- □ 심화 모듈 전체 테스트
- □ Phase 5 모든 시나리오 validator 통과 확인

---

## Phase 6: 체인 연결 + 마무리 (2~3주)

### 6.1 체인 간 데이터 흐름 완성
- □ trade_data_schema.json의 전체 체인 field_mappings 구체화
- □ 수출 체인1→2 데이터 흐름 (PI/계약→CI)
- □ 수출 체인2→3 데이터 흐름 (CI→수출신고서)
- □ 수출 체인3→4 데이터 흐름 (HS코드→PSR)
- □ 수출 체인4→5 데이터 흐름 (C/O→서류세트)
- □ 수입 체인A→B 데이터 흐름
- □ 수입 체인B→C 데이터 흐름
- □ 수입 체인C→D 데이터 흐름
- □ 전체 수출 플로우 (1→2→3→4→5) 관통 테스트
- □ 전체 수입 플로우 (A→B→C→D) 관통 테스트

### 6.2 포트폴리오 PDF
- □ PDF 생성 엔진 (WeasyPrint/reportlab)
- □ 업무 경험 요약 섹션
- □ 수행 업무 목록 + 등급 섹션
- □ 우수 결과물 섹션 (CI/이메일 샘플)
- □ 역량 분포 레이더 차트
- □ PDF 다운로드 API

### 6.3 대시보드
- □ 전체 진행 현황 (44개 중 N개 완료)
- □ 체인별 진행 상태
- □ 파트별 진행 상태
- □ 최근 수행 이력
- □ 등급 분포

### 6.4 최종 마무리
- □ 전체 태스크 통합 테스트
- □ 전체 시나리오 validator 일괄 실행 (167개 전체 통과 확인)
- □ 에러 처리 (네트워크 오류, API 오류)
- □ 로딩 상태 UI
- □ 빈 상태(empty state) UI
- □ ALLOWED_ORIGINS에 배포 도메인 추가
- □ Docker Compose 최종 설정
- □ GitHub Actions CI/CD
- □ 배포

---

## 참조: 태스크별 시나리오 수 요약

| No | 태스크 | 3-Tier 차이 | 연차 차이 | 실질 시나리오 수 |
|---|---|---|---|---|
| T01 | CI 작성 | ✅ 큼 | ✅ 큼 | 9 |
| T02 | PL 작성 | ❌ | ❌ | 1 |
| T03 | S/I + Booking | ✅ 큼 | ⚠️ 중 | 4 |
| T04 | CLP 작성 | ⚠️ 중 | ❌ | 2 |
| T05 | B/L 확인 | ⚠️ 중 | ✅ 큼 | 6 |
| T06 | 선적통지 | ❌ | ❌ | 1 |
| T07 | HS코드 | ⚠️ 중 | ✅ 큼 | 6 |
| T08 | 수출요건 | ❌ | ⚠️ 중 | 2 |
| T09 | 수출신고서 | ✅ 큼 | ✅ 큼 | 9 |
| T10 | 시장조사 | ⚠️ 중 | ⚠️ 중 | 3 |
| T11 | 바이어 선별 | ⚠️ 중 | ❌ | 2 |
| T12 | PI+네고 | ✅ 큼 | ✅ 큼 | 9 |
| T13 | 계약 검토 | ✅ 큼 | ✅ 큼 | 6 |
| T14 | 오더관리 | ✅ 큼 | ✅ 큼 | 9 |
| T15 | PSR 판정 | ⚠️ 중 | ✅ 큼 | 6 |
| T16 | 원산지확인서 | ⚠️ 중 | ⚠️ 중 | 3 |
| T17 | C/O 발급 | ❌ | ⚠️ 중 | 2 |
| T18 | 서류세트 | ❌ | ⚠️ 중 | 2 |
| T19 | 대금수령/네고 | ✅ 큼 | ✅ 큼 | 9 |
| T20 | 관세환급 | ⚠️ 중 | ⚠️ 중 | 3 |
| T21 | 이메일(20상황) | ❌ | ❌ | 20(하위) |
| T22 | 수입계약 | ⚠️ 중 | ⚠️ 중 | 3 |
| T23 | L/C개설/TT | ✅ 큼 | ⚠️ 중 | 4 |
| T24 | 구매확인서 | ❌ | ❌ | 1 |
| T25 | 수입요건 | ❌ | ⚠️ 중 | 2 |
| T26 | 수입신고서 | ✅ 큼 | ✅ 큼 | 9 |
| T27 | 보세화물 | ❌ | ❌ | 1 |
| T28 | 화물추적 | ❌ | ⚠️ 중 | 2 |
| T29 | D/O 교환 | ⚠️ 중 | ❌ | 2 |
| T30 | Demurrage | ❌ | ⚠️ 중 | 2 |
| T31 | 화물검수 | ❌ | ⚠️ 중 | 2 |
| T32 | 수입 회계 | ❌ | ⚠️ 중 | 2 |
| T33 | 수입원가 | ⚠️ 중 | ⚠️ 중 | 2 |
| T34 | 환노출 | ✅ 큼 | ⚠️ 중 | 3 |
| T35 | 선물환 | ✅ 큼 | ⚠️ 중 | 3 |
| T36 | 외환신고 | ❌ | ❌ | 1 |
| T37 | 클레임 | ⚠️ 중 | ✅ 큼 | 6 |
| T38 | 원산지 검증 | ❌ | ⚠️ 중 | 2 |
| T39 | 전시회 후속 | ⚠️ 중 | ⚠️ 중 | 3 |
| T40 | 실적분석 | ⚠️ 중 | ✅ 큼 | 6 |
| T41 | 휴면바이어 | ❌ | ❌ | 1 |
| T42 | 인증수출자 | ❌ | ❌ | 1 |
| T43 | 수정신고 | ❌ | ⚠️ 중 | 2 |
| T44 | 사업계획서 | ⚠️ 중 | ⚠️ 중 | 2 |
| **합계** | | | | **~167개 (이메일 20상황 포함)** |

