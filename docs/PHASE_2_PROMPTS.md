# Phase 2: 핵심 엔진 — 전체 프롬프트 마스터

> Phase 2는 가장 크고 복잡한 Phase입니다. 13개 패널 + 채점/시나리오/가이드/피드백 엔진 + 메인 페이지.
> 약 6~8주 소요. Step을 2a/2b/2c/2d로 세분화하여 진행합니다.

---
### ⚠️ 매 Step 완료 시 PROGRESS.md 업데이트 필수

모든 Step의 프롬프트 마지막에 아래를 반드시 포함해야 합니다:
- trade-sim/docs/PROGRESS.md에서 마지막 완료 Step, 다음 Step, 체크박스를 업데이트
- Git 커밋이 있었으면 커밋 이력에 추가
- 이 규칙은 Phase 1~6 모든 프롬프트에 동일 적용됩니다.

---|---|
| 목표 | 13 패널 + 조합형 레이아웃 + 시나리오/채점/가이드/피드백 엔진 + 세션 + 외부API + 메인페이지 |
| 기간 | 6~8주 |
| 참조 | SYSTEM_ARCHITECTURE §3 (레이아웃), §4 (API), §5 (프론트) / DEVELOPMENT_NOTES §2 전체 |

### Step 그룹 및 의존 관계

```
[Phase 2a: 최소 작동 패널 + 레이아웃] (2주)
  Step 2.1: Pydantic 스키마 (ScenarioPublic/Full, Task, Layout 등)
  Step 2.2: 태스크/체인 조회 API
  Step 2.3: 시나리오 조회 API (answer_keys 제외 보안)
  Step 2.4: FormPanel + React Hook Form
  Step 2.5: DocViewerPanel + 하이라이트
  Step 2.6: GuidePanel (적응형)
  Step 2.7: FeedbackPanel + ScenarioBar
  Step 2.8: DesktopLayout + MobileLayout (조합형 레이아웃)
  Step 2.9: 태스크 작업 화면 (/task/{taskId}/work)

[Phase 2b: 채점 + 시나리오 + 세션] (2주)
  Step 2.10: ScenarioEngine (로딩/매칭/이벤트)
  Step 2.11: EvaluationEngine 1단계 (auto_validate)
  Step 2.12: EvaluationEngine 2단계 (rule_evaluate + scoring_rules.json)
  Step 2.13: EvaluationEngine 등급결정 (calc_grade + grade_rules.json)
  Step 2.14: FeedbackGenerator
  Step 2.15: POST /submit/{task_id} API
  Step 2.16: GuideEngine (레벨 관리)
  Step 2.17: TradeDataManager + 세션/자동저장 API

[Phase 2c: 나머지 패널] (1~2주)
  Step 2.18: ComparePanel (필드 클릭 오류 마킹)
  Step 2.19: CalcPanel (계산 시트)
  Step 2.20: TreePanel (HS코드 트리, lazy loading)
  Step 2.21: EmailEditorPanel
  Step 2.22: ChatPanel (시나리오 선택지)
  Step 2.23: ChartPanel + ReportPanel + EventBar

[Phase 2d: AI 평가 + 외부API + Validator + 메인페이지] (1주)
  Step 2.24: AI Evaluator (비동기 + 폴링)
  Step 2.25: CacheManager + 외부 API 캐싱
  Step 2.26: 시나리오 Validator 스크립트
  Step 2.27: 메인 페이지 (대시보드, 체인/파트 선택)
  Step 2.28: Phase 2 통합 테스트 + Git 커밋
```

---

## Step 2.1: Pydantic 스키마 전체 정의

**의존**: Phase 1 (모든 DB 모델)
**산출물**: backend/app/schemas/ 에 스키마 파일들
**핵심**: ScenarioPublic (answer_keys 제외!)와 ScenarioFull (서버 전용) 분리

### 📋 Cursor 프롬프트

```
trade-sim/backend/app/schemas/ 폴더에 API 응답용 Pydantic 스키마들을 생성해줘.

## 핵심 보안 요구사항:
scenarios 응답에 answer_keys가 절대 포함되면 안 됨. ScenarioPublic과 ScenarioFull을 분리하고, 라우터에서는 ScenarioPublic만 사용해야 함.

---

## 1. backend/app/schemas/task.py

from pydantic import BaseModel
from typing import Optional, List
import uuid


class TaskResponse(BaseModel):
    id: str
    name: str
    name_detail: Optional[str]
    part: str
    part_order: int
    chain: str
    chain_order: int
    tier_diff: str
    year_diff: str
    est_time_min: Optional[int]
    est_time_max: Optional[int]
    is_advanced: bool
    modification: Optional[str]
    description: Optional[str]

    model_config = {"from_attributes": True}


class TaskFieldResponse(BaseModel):
    id: uuid.UUID
    field_key: str
    field_label: str
    field_type: str
    field_order: int
    is_required: bool
    validation_rule: Optional[dict]
    options: Optional[dict]
    calculation: Optional[str]
    section: Optional[str]

    model_config = {"from_attributes": True}


class TaskLayoutResponse(BaseModel):
    task_id: str
    layout_desktop: dict
    layout_mobile: dict
    panel_config: dict

    model_config = {"from_attributes": True}


class TaskGuideTextResponse(BaseModel):
    field_key: str
    guide_level: int
    guide_text: str

    model_config = {"from_attributes": True}


class TaskDetailResponse(BaseModel):
    task: TaskResponse
    fields: List[TaskFieldResponse]
    layout: Optional[TaskLayoutResponse]
    guide_texts: List[TaskGuideTextResponse]

---

## 2. backend/app/schemas/scenario.py

from pydantic import BaseModel
from typing import Optional, List
import uuid


# 프론트에 전달되는 스키마 — answer_keys 절대 포함 금지!
class ScenarioPublic(BaseModel):
    id: uuid.UUID
    task_id: str
    sub_task_id: Optional[str]
    tier: str
    career_level: str
    industry: Optional[str]
    scenario_text: str
    situation_from: Optional[str]
    time_pressure: bool
    reference_docs: list
    task_specific_data: dict
    events: list
    feedbacks: dict  # 피드백 멘트는 제출 전에도 볼 수 없지만, 제출 후 서버가 선택해서 보냄
    difficulty: int
    version: str
    # answer_keys 필드가 여기에 없음 = 프론트에 절대 전달 안 됨

    model_config = {"from_attributes": True}


# 서버 내부에서만 사용 — 채점 시 answer_keys 접근
class ScenarioFull(ScenarioPublic):
    answer_keys: dict  # 서버 전용!

    model_config = {"from_attributes": True}

---

## 3. backend/app/schemas/session.py

from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime


class SessionCreateRequest(BaseModel):
    session_type: str  # chain/individual
    chain_id: Optional[str] = None
    profile_id: uuid.UUID


class SessionResponse(BaseModel):
    id: uuid.UUID
    session_type: str
    chain_id: Optional[str]
    trade_data: dict
    current_task_id: Optional[str]
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DraftSaveRequest(BaseModel):
    task_id: str
    form_data: dict

---

## 4. backend/app/schemas/submit.py

from pydantic import BaseModel
from typing import Optional
import uuid


class SubmitRequest(BaseModel):
    scenario_id: uuid.UUID
    submitted_data: dict
    session_id: Optional[uuid.UUID] = None
    time_spent_sec: Optional[int] = None


class SubmitResponse(BaseModel):
    result_id: uuid.UUID
    feedback: dict
    grade: str
    score_summary: dict
    ai_status: str
    needs_revision: bool

---

## 5. backend/app/schemas/chain.py

from pydantic import BaseModel
from typing import Optional, List


class ChainResponse(BaseModel):
    id: str
    name: str
    flow_type: str
    chain_order: int
    est_time_hours: Optional[float]
    description: Optional[str]

    model_config = {"from_attributes": True}


class ChainTaskResponse(BaseModel):
    task_id: str
    task_name: str
    step_order: int
    is_integrated: bool

---

모든 파일 생성 후:
docker-compose exec backend python -c "
from app.schemas.scenario import ScenarioPublic, ScenarioFull
# ScenarioPublic에 answer_keys가 없는지 확인
pub_fields = set(ScenarioPublic.model_fields.keys())
full_fields = set(ScenarioFull.model_fields.keys())
assert 'answer_keys' not in pub_fields, 'SECURITY ERROR: answer_keys in ScenarioPublic!'
assert 'answer_keys' in full_fields, 'ScenarioFull must have answer_keys'
print(f'ScenarioPublic fields: {len(pub_fields)} (no answer_keys) ✅')
print(f'ScenarioFull fields: {len(full_fields)} (has answer_keys) ✅')
print('Security check passed')
"
```

### ✅ 검증

```
Step 2.1 스키마 검증해줘.

## 보안 검증 (최우선)
docker-compose exec backend python -c "
from app.schemas.scenario import ScenarioPublic, ScenarioFull
assert 'answer_keys' not in ScenarioPublic.model_fields, 'CRITICAL: answer_keys exposed!'
print('Security: ScenarioPublic has no answer_keys ✅')
"

## 구조 검증
아래 파일 존재 확인:
- backend/app/schemas/task.py
- backend/app/schemas/scenario.py
- backend/app/schemas/session.py
- backend/app/schemas/submit.py
- backend/app/schemas/chain.py

## import 검증
docker-compose exec backend python -c "
from app.schemas.task import TaskResponse, TaskDetailResponse
from app.schemas.scenario import ScenarioPublic, ScenarioFull
from app.schemas.session import SessionCreateRequest, SessionResponse
from app.schemas.submit import SubmitRequest, SubmitResponse
from app.schemas.chain import ChainResponse
print('All schemas imported OK')
"

결과를 알려줘.
```

### 실행 결과
> (실행 후 여기에 기록)

---

## Step 2.2 ~ 2.9: Phase 2a 나머지

> 이하 Step들은 동일한 패턴으로 진행됩니다:
> 📋 프롬프트 → ✅ 검증 → 실행 결과 기록

### Step 2.2: 태스크/체인 조회 API
**산출물**: backend/app/routers/tasks.py, backend/app/routers/chains.py
```
[프롬프트 내용]
- GET /api/tasks — 전체 태스크 목록 (체인별/파트별 필터)
- GET /api/tasks/{task_id} — 태스크 상세 (레이아웃+필드+가이드)
- GET /api/tasks/{task_id}/layout — 레이아웃 JSON
- GET /api/tasks/{task_id}/sub-tasks — 하위 태스크 목록
- GET /api/chains — 체인 목록
- GET /api/chains/{chain_id} — 체인 상세 + 태스크 순서
- main.py에 라우터 등록
[검증: curl로 API 호출, 44개 태스크 반환 확인]
```

### Step 2.3: 시나리오 조회 API
**산출물**: backend/app/routers/scenarios.py
**핵심**: response_model=ScenarioPublic 사용 (answer_keys 제외!)
```
[프롬프트 내용]
- GET /api/scenarios/{task_id} — 프로필 매칭 시나리오 (answer_keys 절대 제외)
- GET /api/scenarios/{scenario_id}/refs — 참조문서 데이터
- 보안 테스트: 응답에 answer_keys 키가 없는지 자동 검증
[검증: 응답 JSON에 'answer_keys' 키 부재 확인]
```

### Step 2.4: FormPanel
**산출물**: frontend/src/components/panels/FormPanel.tsx
```
[프롬프트 내용]
- React Hook Form 연동
- task_fields 기반 동적 폼 렌더링
- field_type별 입력 컴포넌트 (text, number, date, select, textarea, calculated)
- Zustand formStore 동기화 (RHF = 진실의 원천)
[검증: 더미 필드로 렌더링 확인]
```

### Step 2.5: DocViewerPanel
**산출물**: frontend/src/components/panels/DocViewerPanel.tsx
```
[프롬프트 내용]
- 참조문서 뷰어
- task_field_mappings 기반 하이라이트 (필드 클릭 → 참조문서 해당 부분 노란색)
[검증: 더미 문서로 렌더링 확인]
```

### Step 2.6: GuidePanel
**산출물**: frontend/src/components/panels/GuidePanel.tsx, stores/guideStore.ts
```
[프롬프트 내용]
- guide_level별 말풍선 표시 (Lv3=상세, Lv2=간략, Lv1=최소, Lv0=없음)
- 가이드 토글 ON/OFF
- 현재 선택된 필드의 가이드 표시
[검증: 가이드 렌더링 확인]
```

### Step 2.7: FeedbackPanel + ScenarioBar
**산출물**: frontend/src/components/panels/FeedbackPanel.tsx, ScenarioBar.tsx
```
[프롬프트 내용]
- FeedbackPanel: 상대방 반응 표시 + 등급 + 상세보기 모달
- ScenarioBar: 시나리오 설명 + 상황 브리핑
[검증: 더미 데이터로 렌더링 확인]
```

### Step 2.8: 조합형 레이아웃 시스템
**산출물**: frontend/src/components/layout/DesktopLayout.tsx, MobileLayout.tsx
**참조**: SYSTEM_ARCHITECTURE §3.2 레이아웃 JSON 예시
```
[프롬프트 내용]
- task_layouts JSON을 읽어서 패널 배치
- 데스크톱: left/center/right 분할 + top(ScenarioBar) + bottom(FeedbackPanel)
- 모바일: 탭 전환 (display:none으로 숨기기, unmount 방지)
- 반응형 전환 (1024px 기준)
[검증: CI 작성 레이아웃 JSON으로 렌더링 확인]
```

### Step 2.9: 태스크 작업 화면
**산출물**: frontend/src/app/task/[taskId]/work/page.tsx
```
[프롬프트 내용]
- 시나리오 로딩 → 레이아웃 렌더링 → 패널 배치
- Zustand taskStore (currentTask, currentScenario, formData)
- 제출 버튼 (Phase 2b에서 연결)
[검증: /task/CI_001/work 접속 시 레이아웃 렌더링 확인]
```

---

## Step 2.10 ~ 2.17: Phase 2b (채점 + 시나리오 + 세션)

### Step 2.10: ScenarioEngine
**산출물**: backend/app/services/scenario_engine.py
```
[프롬프트 내용]
- load(task_id, profile) → 프로필 매칭 시나리오 반환
  - tier, career_level 매칭. industry는 null이면 전체 매칭
- load_refs(scenario_id) → 참조문서 데이터
- inject_trade_data(scenario, session) → 체인 모드: 이전 데이터 주입
- generate_default(task_id, chain_id) → 개별 모드: 기본 데이터 생성
[검증: 더미 시나리오로 매칭 로직 테스트]
```

### Step 2.11: EvaluationEngine 1단계
**산출물**: backend/app/services/evaluation_engine.py (부분)
```
[프롬프트 내용]
- auto_validate(submitted_data, task_fields) → 1단계: 필드 검증
  - 필수필드 누락 체크
  - 숫자 형식 검증
  - 날짜 형식 검증
  - select 옵션 유효성
[검증: 테스트 데이터로 validation 결과 확인]
```

### Step 2.12: EvaluationEngine 2단계
**산출물**: backend/app/services/evaluation_engine.py (확장)
**참조**: DEVELOPMENT_NOTES §2.9 채점 규칙
```
[프롬프트 내용]
- rule_evaluate(submitted_data, answer_keys) → 2단계: 정답 비교 + 부분점수
  - scoring_rules.json 로딩
  - 필드 유형별 부분점수 계산 (text→편집거리, number→오차비율, date→일수차이 등)
  - HS코드 특수 처리 (10단위/6단위/4단위)
[검증: CI 필드 예시로 채점 결과 확인]
```

### Step 2.13: EvaluationEngine 등급 결정
**산출물**: backend/app/services/evaluation_engine.py (확장)
**참조**: DEVELOPMENT_NOTES §2.9 등급 결정 순서
```
[프롬프트 내용]
- calc_grade(auto_result, rule_result) → 등급 결정
  - grade_rules.json 로딩
  - 총점 기반 등급 매핑
  - override_rules 적용 (필수필드 누락 → D강제, 중대오류2+ → C상한)
[검증: 다양한 점수 시나리오로 등급 결과 확인]
```

### Step 2.14: FeedbackGenerator
**산출물**: backend/app/services/feedback_generator.py
```
[프롬프트 내용]
- select(feedbacks, grade, auto_result, rule_result) → 피드백 멘트 선택
  - A등급 → feedbacks.normal
  - B등급 → feedbacks.minor_error
  - C/D등급 → feedbacks.major_error
[검증: 등급별 피드백 선택 결과 확인]
```

### Step 2.15: POST /submit/{task_id} API
**산출물**: backend/app/routers/submit.py
**참조**: SYSTEM_ARCHITECTURE §4.2 핵심 API
```
[프롬프트 내용]
- POST /api/submit/{task_id} — 1~2단계 즉시 + 3단계 비동기
  - ScenarioFull로 answer_keys 서버에서 로딩
  - auto_validate → rule_evaluate → calc_grade → select_feedback
  - 결과 저장 (task_results)
  - trade_data 업데이트 (체인 모드)
  - 가이드 레벨 업데이트
  - 응답에 answer_keys 절대 미포함
- GET /api/submit/{result_id}/ai-status — AI 상태 폴링
- main.py에 라우터 등록
[검증: 더미 데이터로 제출→채점→피드백 파이프라인 테스트]
```

### Step 2.16: GuideEngine
**산출물**: backend/app/services/guide_engine.py, backend/app/routers/guide.py
```
[프롬프트 내용]
- get_levels(user_id, profile_id, task_id) → 필드별 가이드 레벨 조회
  - 레코드 없으면 guide_level=3으로 간주
- update_levels(user_id, profile_id, task_id, auto_result, rule_result) → 레벨 조절
  - 정확 → guide_level -= 1 (최소 0)
  - 오류 → 유지 또는 +1 (최대 3)
- GET /api/guide/{task_id}/levels
- PUT /api/guide/toggle
[검증: 레벨 조회/업데이트 테스트]
```

### Step 2.17: TradeDataManager + 세션 API
**산출물**: backend/app/services/trade_data_manager.py, backend/app/routers/sessions.py
**참조**: DEVELOPMENT_NOTES §2.5 자동저장, §2.11 trade_data 스키마
```
[프롬프트 내용]
- TradeDataManager: trade_data 조회/업데이트, 스키마 검증
- POST /api/sessions — 새 세션 생성
- GET /api/sessions/{id} — 세션 조회
- PUT /api/sessions/{id}/draft — 자동저장 (optimistic locking: draft_updated_at 비교)
- GET /api/sessions/{id}/draft — 임시저장 복원
- main.py에 라우터 등록
- 프론트: Zustand persist + 30초 서버 동기화
[검증: 세션 생성→자동저장→복원 테스트]
```

---

## Step 2.18 ~ 2.23: Phase 2c (나머지 패널)

### Step 2.18: ComparePanel
**참조**: DEVELOPMENT_NOTES §2.2
```
[프롬프트 내용]
- 좌우 문서 대조 + 필드 클릭 → "정상/오류" 토글 + 사유 입력
- 사원급 힌트: GuidePanel 연동 (추가 개발 불필요, 기존 가이드 시스템 활용)
- marked_errors 데이터 구조: [{field, status, reason}]
[검증: B/L 확인 태스크용 더미 데이터로 오류 마킹 UI 확인]
```

### Step 2.19: CalcPanel
**참조**: DEVELOPMENT_NOTES §2.4
```
[프롬프트 내용]
- 계산 시트: FTA RVC, 관세, 환율, Demurrage
- 정수 기반 계산 (부동소수점 방지) 또는 toFixed(2)
- 소수점 처리 규칙 통일
[검증: RVC 계산 예시로 결과 확인]
```

### Step 2.20: TreePanel
**참조**: DEVELOPMENT_NOTES §2.3
```
[프롬프트 내용]
- HS코드 관세율표 4계층 트리 (류→호→소호→HSK)
- Lazy loading (펼칠 때 하위 로딩)
- 검색 기능 (debounce 300ms)
- 선택 시 FormPanel의 hs_code 필드에 자동 입력
[검증: 류 목록 로딩 + 펼치기 + 검색 테스트]
```

### Step 2.21: EmailEditorPanel
```
[프롬프트 내용]
- 이메일 에디터 (To/Subject/Body)
- 무역 영어 템플릿 힌트 (GuidePanel 연동)
[검증: 이메일 작성 UI 렌더링 확인]
```

### Step 2.22: ChatPanel
**참조**: DEVELOPMENT_NOTES §2.1
```
[프롬프트 내용]
- 시나리오 선택지 방식 (실시간 AI 아닌 미리 만든 선택지)
- 바이어/포워더 제안 → 2~3개 선택지 → 다음 이벤트 분기
- scenarios.events 데이터 기반 트리 구조
[검증: 네고 대화 예시로 선택지 UI 확인]
```

### Step 2.23: ChartPanel + ReportPanel + EventBar
```
[프롬프트 내용]
- ChartPanel: Recharts 기반 차트 (환율 그래프, 실적 차트)
- ReportPanel: 보고서 양식 (수신자+목적 표시)
- EventBar: 돌발 이벤트 토스트 (3초 자동 닫힘 + 클릭 시 모달)
[검증: 각 컴포넌트 독립 렌더링 확인]
```

---

## Step 2.24 ~ 2.28: Phase 2d (AI + 외부API + Validator + 메인페이지)

### Step 2.24: AI Evaluator
**참조**: DEVELOPMENT_NOTES §2.7
```
[프롬프트 내용]
- backend/app/services/ai_evaluator.py
- Claude/GPT API 비동기 호출 (BackgroundTasks)
- 재시도 3회 (exponential backoff)
- 3회 실패 시 ai_status='failed'
- 무료 사용자 일 3회 제한 (KST 기준 리셋)
- 폴링: GET /submit/{result_id}/ai-status (점진적 간격 3초→5초→10초)
[검증: 더미 데이터로 AI 호출 테스트 (API 키 없으면 skipped)]
```

### Step 2.25: CacheManager + 외부 API
**참조**: DEVELOPMENT_NOTES §2.8
```
[프롬프트 내용]
- backend/app/services/cache_manager.py
- backend/app/services/scheduler.py (APScheduler)
- 한국은행 환율 동기화 (하루 1회 새벽 3시)
- 관세청 HS코드 동기화 (월 1회)
- GET /api/external/exchange-rate
- GET /api/external/hs-code/{code}
[검증: 캐시 테이블에 더미 데이터 삽입 후 API 조회]
```

### Step 2.26: 시나리오 Validator 스크립트
**참조**: DEVELOPMENT_NOTES §2.10
```
[프롬프트 내용]
- backend/scripts/validate_scenario.py
- 검증 항목:
  1. answer_keys ↔ task_fields field_key 일치
  2. feedbacks에 normal/minor_error/major_error 존재
  3. events 분기 트리 유효성
  4. reference_docs 문서 타입 유효
  5. 같은 태스크의 시나리오 간 task_specific_data 구조 일치
  6. 금지 용어("학습", "실습", "훈련") 없음
- docker-compose exec backend python -m scripts.validate_scenario {파일경로}
- docker-compose exec backend python -m scripts.validate_all_scenarios
[검증: 의도적 오류가 있는 테스트 시나리오로 validator 동작 확인]
```

### Step 2.27: 메인 페이지
```
[프롬프트 내용]
- /dashboard — 업무 경험 현황 (진행 태스크 수, 등급 분포)
- /flow/export — 수출 체인 선택
- /flow/import — 수입 체인 선택
- /part/{partId} — 파트별 태스크 선택
- /task/{taskId}/result — 결과 화면
[검증: 각 페이지 접근 + 태스크 목록 표시 확인]
```

### Step 2.28: Phase 2 통합 테스트 + Git 커밋
```
[프롬프트 내용]
전체 파이프라인 테스트:
1. 시나리오 로딩 → 레이아웃 렌더링 → 양식 표시
2. 양식 입력 → 제출 → 1~2단계 채점 → 피드백 표시
3. 세션 자동저장 → 복원
4. 가이드 레벨 조회 → 표시
5. 모든 /scenarios/* 응답에 answer_keys 미포함 확인 (보안)
6. scoring_rules/grade_rules 기반 채점 결과 정확성
7. validator로 시나리오 검증
8. Git 커밋
```

---

## 교차 참조 일관성 테이블

| Phase 2 산출물 | Phase 3+에서 참조하는 곳 |
|---|---|
| `ScenarioPublic/Full` 스키마 | 모든 시나리오 API |
| `EvaluationEngine` | 모든 태스크 채점 |
| `scoring_rules.json` 로딩 | 모든 rule_evaluate() 호출 |
| `grade_rules.json` 로딩 | 모든 calc_grade() 호출 |
| `FeedbackGenerator` | 모든 태스크 피드백 |
| `GuideEngine` | 모든 가이드 표시 |
| `TradeDataManager` | 모든 체인 모드 데이터 흐름 |
| `Validator` | 모든 시나리오 JSON 제작 시 |
| `FormPanel` | CI, PL, 수출신고서 등 ~20개 태스크 |
| `ComparePanel` | B/L, L/C, 수출계약 등 ~5개 태스크 |
| `CalcPanel` | FTA RVC, 과세가격, 환노출 등 |
| `TreePanel` | HS코드 확인 태스크 |
| `ChatPanel` | PI+네고, 클레임, 팔로업 3개 태스크 |
| `EmailEditorPanel` | 이메일 20상황 + Amendment 등 |
| `DesktopLayout/MobileLayout` | 모든 태스크 작업 화면 |
