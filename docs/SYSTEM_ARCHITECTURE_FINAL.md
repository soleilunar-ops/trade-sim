# 무역 실무 시뮬레이터 — 시스템 아키텍처 v2.1
> v2.0 대비 변경: config.py에 TIMEZONE/ALLOWED_ORIGINS 추가, CORS 환경변수화, 채점규칙/validator/trade_data스키마 참조 추가.

---

## 1. 전체 아키텍처 개요

```
┌──────────────────────────────────────────────────────────┐
│                    CLIENT (Browser)                       │
│  ┌────────────────────────────────────────────────────┐  │
│  │            Next.js + TypeScript + Tailwind          │  │
│  │                                                    │  │
│  │  ┌─────────────────────────────────────────────┐  │  │
│  │  │          조합형 레이아웃 시스템               │  │  │
│  │  │  (13개 패널을 태스크별 JSON 설정으로 배치)     │  │  │
│  │  │                                             │  │  │
│  │  │  FormPanel │ DocViewer │ EmailEditor │ Chat  │  │  │
│  │  │  Compare   │ Calc     │ Tree       │ Chart │  │  │
│  │  │  Report    │ Guide    │ Feedback   │ Event │  │  │
│  │  │  ScenarioBar                                │  │  │
│  │  └─────────────────────────────────────────────┘  │  │
│  │                                                    │  │
│  │  Zustand (상태관리+자동저장) + React Hook Form     │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────────┬───────────────────────────────────┘
                       │ REST API (JSON)
                       ▼
┌──────────────────────────────────────────────────────────┐
│                   SERVER (FastAPI)                        │
│                                                          │
│  ┌── Routers ──────────────────────────────────────┐    │
│  │ auth │ profile │ tasks │ chains │ scenarios      │    │
│  │ sessions │ submit │ evaluate │ guide │ reports   │    │
│  │ external                                         │    │
│  └──────────────────────────────────────────────────┘    │
│                                                          │
│  ┌── Core Services ─────────────────────────────────┐   │
│  │ ScenarioEngine    — 시나리오 로딩/분기/이벤트      │   │
│  │ EvaluationEngine  — 3단계 채점 (동기1,2 + 비동기3) │   │
│  │ FeedbackGenerator — 상대방 반응 멘트 선택         │   │
│  │ GuideEngine       — 적응형 레벨 관리              │   │
│  │ TradeDataManager  — 거래 데이터 + 태스크간 흐름    │   │
│  │ PDFGenerator      — 포트폴리오 PDF 생성           │   │
│  │ CacheManager      — 외부 API 데이터 캐싱          │   │
│  └──────────────────────────────────────────────────┘   │
└───────────┬──────────────┬──────────────┬───────────────┘
            ▼              ▼              ▼
     ┌────────────┐ ┌──────────┐ ┌──────────────┐
     │ PostgreSQL │ │ Claude/  │ │ External API │
     │ (19 tables)│ │ GPT API  │ │ Cache Layer  │
     │            │ │ (비동기)  │ │              │
     │            │ │          │ │ 한국은행 환율  │
     │            │ │          │ │ 관세청 HS DB  │
     │            │ │          │ │ FTA포털 PSR  │
     └────────────┘ └──────────┘ └──────────────┘
```

### v1→v2 핵심 변경
| 변경 | v1 | v2 |
|---|---|---|
| 화면 시스템 | 5가지 고정 유형 | **13개 패널 조합형** |
| 데이터 흐름 | trade_data JSONB 하나 | **task_data_flows 테이블 + 4가지 연결 방식** |
| AI 평가 | 동기 처리 | **비동기 (1~2단계 즉시 + 3단계 백그라운드)** |
| 시나리오 | 스키마 없음 | **상위 구조 고정 + 내용 유연** |
| 프로필 | 1인 1프로필 | **복수 프로필** |
| 이메일 태스크 | 일반 태스크 | **sub_tasks 구조** |
| 외부 API | 실시간 호출 | **로컬 캐시 + 주기적 동기화** |
| 자동저장 | 미설계 | **브라우저 + 서버 이중 저장** |
| 모바일 | 미설계 | **레이아웃 JSON에 mobile 탭 포함** |
| DB 테이블 | 15개 | **19개** |

---

## 2. 데이터베이스 설계 (PostgreSQL, 19 테이블)

### 2.1 ERD 개요
```
[사용자 영역]
users ──┬── user_profiles (복수 프로필)
        ├── user_progress (프로필별 진행상태)
        ├── user_guide_levels (필드별 가이드 레벨)
        └── trade_sessions ──┬── task_results
                             └── (draft_data: 자동저장)

[태스크 정의 영역]
tasks ──┬── task_fields (양식 필드)
        ├── task_field_mappings (참조 하이라이트)
        ├── task_guide_texts (가이드 텍스트 Lv1~3)
        ├── task_layouts (패널 조합 레이아웃 — 데스크톱+모바일)
        ├── task_data_flows (태스크 간 데이터 흐름)
        └── sub_tasks (이메일 등 하위 태스크)

[시나리오 영역]
scenarios ──┬── (events: JSONB 내장)
            └── (feedbacks: JSONB 내장)

[구조 영역]
chains ── chain_tasks
report_templates

[캐시 영역]
external_data_cache
```

### 2.2 테이블 상세 (19개)

#### [1] users
```sql
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email           VARCHAR(255) UNIQUE NOT NULL,
    password_hash   VARCHAR(255) NOT NULL,
    name            VARCHAR(100) NOT NULL,
    is_premium      BOOLEAN DEFAULT FALSE,
    ai_eval_count_today INT DEFAULT 0,      -- 무료 사용자 일일 AI 평가 횟수
    ai_eval_reset_date  DATE,               -- AI 횟수 리셋 날짜
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW()
);
```

#### [2] user_profiles (복수 프로필 허용)
```sql
CREATE TABLE user_profiles (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES users(id) ON DELETE CASCADE,
    profile_name    VARCHAR(100) NOT NULL,    -- "내 중소기업 사원 프로필"
    tier            VARCHAR(20) NOT NULL CHECK (tier IN ('ncs','large_corp','small_corp')),
    career_level    VARCHAR(20) NOT NULL CHECK (career_level IN ('staff','senior','manager')),
    industry        VARCHAR(50),
    is_active       BOOLEAN DEFAULT TRUE,     -- 현재 활성 프로필
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW()
    -- UNIQUE 제약 없음: 같은 user_id로 여러 프로필 가능
);
```

#### [3] tasks (41+3개 태스크 (44개) 정의)
```sql
CREATE TABLE tasks (
    id              VARCHAR(50) PRIMARY KEY,
    name            VARCHAR(200) NOT NULL,      -- 업무용어 태스크명
    name_detail     VARCHAR(300),               -- 상세명 (리디자인 방향 포함)
    part            VARCHAR(50) NOT NULL,
    part_order      INT NOT NULL,
    chain           VARCHAR(100) NOT NULL,
    chain_order     INT NOT NULL,
    tier_diff       VARCHAR(10) DEFAULT 'none', -- high/medium/none
    year_diff       VARCHAR(10) DEFAULT 'none', -- high/medium/none
    est_time_min    INT,
    est_time_max    INT,
    is_advanced     BOOLEAN DEFAULT FALSE,
    modification    VARCHAR(30),
    description     TEXT,
    created_at      TIMESTAMP DEFAULT NOW()
);
```

#### [4] task_fields (양식 필드 정의)
```sql
CREATE TABLE task_fields (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id         VARCHAR(50) REFERENCES tasks(id),
    field_key       VARCHAR(100) NOT NULL,
    field_label     VARCHAR(200) NOT NULL,
    field_type      VARCHAR(30) NOT NULL,      -- text/number/date/select/textarea/calculated
    field_order     INT NOT NULL,
    is_required     BOOLEAN DEFAULT TRUE,
    validation_rule JSONB,                     -- {"type":"format","pattern":"^\\d{10}$"}
    options         JSONB,                     -- select 타입 선택지
    calculation     VARCHAR(500),              -- calculated 타입 수식
    section         VARCHAR(100),              -- 필드 그룹
    UNIQUE(task_id, field_key)
);
```

#### [5] task_field_mappings (참조 하이라이트 — 가이드 방식4)
```sql
CREATE TABLE task_field_mappings (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id         VARCHAR(50) REFERENCES tasks(id),
    field_key       VARCHAR(100) NOT NULL,
    source_doc      VARCHAR(50) NOT NULL,       -- PI/CONTRACT/PO/LC 등
    source_field    VARCHAR(100) NOT NULL,
    highlight_color VARCHAR(20) DEFAULT 'yellow',
    UNIQUE(task_id, field_key)
);
```

#### [6] task_guide_texts (적응형 가이드 텍스트 — 가이드 방식3)
```sql
CREATE TABLE task_guide_texts (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id         VARCHAR(50) REFERENCES tasks(id),
    field_key       VARCHAR(100) NOT NULL,
    guide_level     INT NOT NULL CHECK (guide_level BETWEEN 1 AND 3),
    guide_text      TEXT NOT NULL,
    UNIQUE(task_id, field_key, guide_level)
);
```

#### [7] task_layouts (패널 조합 레이아웃 — 핵심 신규)
```sql
CREATE TABLE task_layouts (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id         VARCHAR(50) REFERENCES tasks(id) UNIQUE,
    layout_desktop  JSONB NOT NULL,
    -- {"top":"ScenarioBar","left":"DocViewerPanel","center":"FormPanel","right":"GuidePanel","bottom":"EventBar"}
    layout_mobile   JSONB NOT NULL,
    -- {"tabs":[{"name":"서류작성","panel":"FormPanel"},{"name":"참조문서","panel":"DocViewerPanel"}],"default_tab":"서류작성"}
    panel_config    JSONB DEFAULT '{}',
    -- 패널별 추가 설정 (DocViewer에 어떤 문서를 표시할지 등)
    created_at      TIMESTAMP DEFAULT NOW()
);
```

#### [8] task_data_flows (태스크 간 데이터 흐름 — 핵심 신규)
```sql
CREATE TABLE task_data_flows (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    from_task_id    VARCHAR(50) REFERENCES tasks(id),
    to_task_id      VARCHAR(50) REFERENCES tasks(id),
    mapping_type    VARCHAR(20) NOT NULL CHECK (mapping_type IN ('reference','compare','auto_fill','context')),
    -- reference: 참조문서로 표시
    -- compare: 대조 문서로 표시 (오류 찾기)
    -- auto_fill: 특정 필드 자동 기입
    -- context: 배경 정보로 제공
    field_mappings  JSONB DEFAULT '{}',       -- 구체적 필드 매핑 (나중에 채움)
    description     TEXT,
    UNIQUE(from_task_id, to_task_id)
);
```

#### [9] sub_tasks (이메일 등 하위 태스크 — 신규)
```sql
CREATE TABLE sub_tasks (
    id              VARCHAR(50) PRIMARY KEY,
    parent_task_id  VARCHAR(50) REFERENCES tasks(id),
    name            VARCHAR(200) NOT NULL,
    sub_order       INT NOT NULL,
    description     TEXT,
    est_time_min    INT,
    est_time_max    INT
);
```

#### [10] chains (체인 정의)
```sql
CREATE TABLE chains (
    id              VARCHAR(50) PRIMARY KEY,
    name            VARCHAR(200) NOT NULL,
    flow_type       VARCHAR(20) NOT NULL,     -- export/import/common
    chain_order     INT NOT NULL,
    est_time_hours  DECIMAL(3,1),
    description     TEXT
);
```

#### [11] chain_tasks
```sql
CREATE TABLE chain_tasks (
    chain_id        VARCHAR(50) REFERENCES chains(id),
    task_id         VARCHAR(50) REFERENCES tasks(id),
    step_order      INT NOT NULL,
    is_integrated   BOOLEAN DEFAULT FALSE,
    PRIMARY KEY (chain_id, task_id)
);
```

#### [12] scenarios (167개 시나리오 — 스키마 개선)
```sql
CREATE TABLE scenarios (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id         VARCHAR(50) REFERENCES tasks(id),
    sub_task_id     VARCHAR(50) REFERENCES sub_tasks(id),  -- 이메일 하위태스크용
    tier            VARCHAR(20) NOT NULL,
    career_level    VARCHAR(20) NOT NULL,
    industry        VARCHAR(50),
    -- 상위 구조 (고정)
    scenario_text   TEXT NOT NULL,
    situation_from  VARCHAR(50),               -- manager/forwarder/buyer/system
    time_pressure   BOOLEAN DEFAULT FALSE,
    -- 유연한 구조 (태스크마다 다름)
    reference_docs  JSONB DEFAULT '[]',        -- 참조문서 데이터
    task_specific_data JSONB NOT NULL,          -- 태스크별 고유 데이터
    answer_keys     JSONB NOT NULL,             -- 정답 (서버 전용, 프론트 전송 금지!)
    events          JSONB DEFAULT '[]',         -- 이벤트 [{trigger, type, text, requires_response}]
    feedbacks       JSONB NOT NULL,             -- {normal:{from,text}, minor_error:{from,text}, major_error:{from,text}}
    difficulty      INT DEFAULT 1,
    version         VARCHAR(10) DEFAULT '1.0',
    created_at      TIMESTAMP DEFAULT NOW()
);
```

#### [13] trade_sessions (거래 세션 + 자동저장)
```sql
CREATE TABLE trade_sessions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES users(id) ON DELETE CASCADE,
    profile_id      UUID REFERENCES user_profiles(id),
    session_type    VARCHAR(20) NOT NULL,      -- chain/individual
    chain_id        VARCHAR(50) REFERENCES chains(id),
    trade_data      JSONB NOT NULL DEFAULT '{}',
    current_task_id VARCHAR(50),
    -- 자동저장 (신규)
    draft_data      JSONB DEFAULT '{}',
    draft_task_id   VARCHAR(50),
    draft_updated_at TIMESTAMP,
    -- 상태
    status          VARCHAR(20) DEFAULT 'in_progress',
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW()
);
```

#### [14] task_results (수행 결과 + AI 비동기 상태)
```sql
CREATE TABLE task_results (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES users(id) ON DELETE CASCADE,
    profile_id      UUID REFERENCES user_profiles(id),
    task_id         VARCHAR(50) REFERENCES tasks(id),
    sub_task_id     VARCHAR(50) REFERENCES sub_tasks(id),
    scenario_id     UUID REFERENCES scenarios(id),
    session_id      UUID REFERENCES trade_sessions(id),
    submitted_data  JSONB NOT NULL,
    grade           VARCHAR(5),
    score_auto      JSONB,
    score_rule      JSONB,
    score_ai        JSONB,
    ai_status       VARCHAR(20) DEFAULT 'pending',  -- pending/processing/completed/skipped
    feedback_shown  JSONB,
    time_spent_sec  INT,
    attempt_number  INT DEFAULT 1,
    created_at      TIMESTAMP DEFAULT NOW()
);
```

#### [15] user_guide_levels (적응형 가이드 레벨)
```sql
CREATE TABLE user_guide_levels (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES users(id) ON DELETE CASCADE,
    profile_id      UUID REFERENCES user_profiles(id),
    task_id         VARCHAR(50) REFERENCES tasks(id),
    field_key       VARCHAR(100) NOT NULL,
    guide_level     INT DEFAULT 3 CHECK (guide_level BETWEEN 0 AND 3),
    updated_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, profile_id, task_id, field_key)
);
```

#### [16] user_progress (진행 현황 — 프로필별)
```sql
CREATE TABLE user_progress (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES users(id) ON DELETE CASCADE,
    profile_id      UUID REFERENCES user_profiles(id),
    task_id         VARCHAR(50) REFERENCES tasks(id),
    best_grade      VARCHAR(5),
    attempt_count   INT DEFAULT 0,
    last_attempted  TIMESTAMP,
    UNIQUE(user_id, profile_id, task_id)
);
```

#### [17] report_templates (보고서 양식 7종)
```sql
CREATE TABLE report_templates (
    id              VARCHAR(50) PRIMARY KEY,
    name            VARCHAR(200) NOT NULL,
    report_type     VARCHAR(50) NOT NULL,
    recipient       VARCHAR(100) NOT NULL,
    purpose         VARCHAR(200) NOT NULL,
    template_data   JSONB NOT NULL,
    feedback_approve TEXT,
    feedback_reject  TEXT,
    feedback_revise  TEXT
);
```

#### [18] external_data_cache (외부 API 캐시 — 신규)
```sql
CREATE TABLE external_data_cache (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    data_type       VARCHAR(50) NOT NULL,     -- exchange_rate/hs_code/fta_psr
    data_key        VARCHAR(200) NOT NULL,
    data_value      JSONB NOT NULL,
    fetched_at      TIMESTAMP NOT NULL,
    expires_at      TIMESTAMP NOT NULL,
    UNIQUE(data_type, data_key)
);
```

#### [19] portfolio_settings (포트폴리오 PDF 설정 — 신규, report_templates 대신 분리)
```sql
CREATE TABLE portfolio_settings (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES users(id) ON DELETE CASCADE,
    sections        JSONB NOT NULL DEFAULT '[
        {"type":"summary","title":"업무 경험 요약"},
        {"type":"task_list","title":"수행한 업무 목록","show_grade":true},
        {"type":"best_works","title":"우수 결과물","max_items":3},
        {"type":"skill_radar","title":"역량 분포"}
    ]',
    created_at      TIMESTAMP DEFAULT NOW()
);
```

### 2.3 인덱스
```sql
CREATE INDEX idx_user_profiles_user ON user_profiles(user_id, is_active);
CREATE INDEX idx_scenarios_task ON scenarios(task_id, tier, career_level);
CREATE INDEX idx_scenarios_sub ON scenarios(sub_task_id);
CREATE INDEX idx_task_results_user ON task_results(user_id, profile_id, task_id);
CREATE INDEX idx_trade_sessions_user ON trade_sessions(user_id, status);
CREATE INDEX idx_user_guide_levels ON user_guide_levels(user_id, profile_id, task_id);
CREATE INDEX idx_user_progress ON user_progress(user_id, profile_id);
CREATE INDEX idx_ext_cache ON external_data_cache(data_type, data_key, expires_at);
CREATE INDEX idx_data_flows ON task_data_flows(from_task_id);
CREATE INDEX idx_data_flows_to ON task_data_flows(to_task_id);
CREATE INDEX idx_sub_tasks ON sub_tasks(parent_task_id);
```

---

## 3. 조합형 레이아웃 시스템 (v2 핵심)

### 3.1 패널 컴포넌트 13개

| 패널 | 역할 | 사용 태스크 예시 |
|---|---|---|
| **FormPanel** | 양식 필드 기입 (React Hook Form) | CI, PL, 수출신고서, PI, S/I 등 (~20개) |
| **DocViewerPanel** | 참조문서 뷰어 + 하이라이트 | CI작성시 PI 표시, 수출신고시 CI 표시 |
| **EmailEditorPanel** | 이메일 에디터 (To/Subject/Body) | 영문이메일, Amendment요청, 팔로업 |
| **ChatPanel** | 시나리오 선택지 (네고 판단/클레임 대응). 바이어/포워더의 제안에 대해 2~3개 선택지 중 택1. 영어 소통은 EmailEditorPanel에서 별도 수행 | PI 네고, 클레임 대응, 바이어 팔로업 (~3개) |
| **ComparePanel** | 좌우 문서 대조 + 오류 마킹. B/L의 각 필드를 클릭하면 "정상/오류" 토글 + 오류 시 사유 입력. 사원급에는 GuidePanel에서 "여기 확인하세요" 힌트 제공 | B/L 확인, L/C 서류대조, 수출계약 검토 (~5개) |
| **CalcPanel** | 계산 시트 | FTA RVC, 과세가격, 환노출, Demurrage |
| **TreePanel** | 트리 탐색 (계층 드릴다운) | HS코드 관세율표, 전략물자 분류표 |
| **ChartPanel** | 차트 (Recharts) | 환율 그래프, 실적 차트 |
| **ReportPanel** | 보고서 양식 (수신자+목적 표시) | 품의서, 시장조사, 클레임 보고서 |
| **GuidePanel** | 적응형 가이드 + 참조 하이라이트 | 전체 태스크 |
| **FeedbackPanel** | 상대방 반응 + 등급 + 상세보기 | 전체 태스크 (제출 후) |
| **EventBar** | 돌발 이벤트 (세관 보완요구 등) | 수출신고, 수입통관, L/C 등 |
| **ScenarioBar** | 시나리오 설명 + 상황 브리핑 | 전체 태스크 (상단) |

### 3.2 레이아웃 정의 예시

```json
// task_layouts 테이블에 저장

// CI 작성: 양식 + 참조 + 가이드
{
  "task_id": "CI_001",
  "layout_desktop": {
    "top": "ScenarioBar",
    "left": {"panel": "DocViewerPanel", "width": "30%"},
    "center": {"panel": "FormPanel", "width": "40%"},
    "right": {"panel": "GuidePanel", "width": "30%"},
    "bottom": "FeedbackPanel"
  },
  "layout_mobile": {
    "tabs": [
      {"name": "서류작성", "panel": "FormPanel"},
      {"name": "참조문서", "panel": "DocViewerPanel"},
      {"name": "가이드", "panel": "GuidePanel"}
    ],
    "default_tab": "서류작성",
    "bottom_fixed": "FeedbackPanel"
  },
  "panel_config": {
    "DocViewerPanel": {"docs": ["PI", "CONTRACT"]},
    "FormPanel": {"auto_save": true},
    "GuidePanel": {"adaptive": true, "highlight": true}
  }
}

// PI + 네고: 양식 + 이메일 + 채팅
{
  "task_id": "PI_NEGO_001",
  "layout_desktop": {
    "top": "ScenarioBar",
    "left": {"panel": "FormPanel", "width": "35%"},
    "center": {"panel": "EmailEditorPanel", "width": "35%"},
    "right": {"panel": "ChatPanel", "width": "30%"},
    "bottom": "FeedbackPanel"
  },
  "layout_mobile": {
    "tabs": [
      {"name": "PI작성", "panel": "FormPanel"},
      {"name": "이메일", "panel": "EmailEditorPanel"},
      {"name": "바이어대화", "panel": "ChatPanel"}
    ],
    "default_tab": "PI작성",
    "bottom_fixed": "FeedbackPanel"
  }
}

// HS코드: 트리 + 양식 + 가이드
{
  "task_id": "HS_CODE_001",
  "layout_desktop": {
    "top": "ScenarioBar",
    "left": {"panel": "TreePanel", "width": "35%"},
    "center": {"panel": "FormPanel", "width": "35%"},
    "right": {"panel": "GuidePanel", "width": "30%"},
    "bottom": "EventBar"
  }
}

// B/L 확인: 문서대조 + 이메일
{
  "task_id": "BL_CHECK_001",
  "layout_desktop": {
    "top": "ScenarioBar",
    "left": {"panel": "ComparePanel", "width": "60%"},
    "right": {"panel": "EmailEditorPanel", "width": "40%"},
    "bottom": "FeedbackPanel"
  }
}

// 환노출: 계산 + 차트 + 보고서
{
  "task_id": "FX_EXPOSURE_001",
  "layout_desktop": {
    "top": "ScenarioBar",
    "left": {"panel": "CalcPanel", "width": "40%"},
    "center": {"panel": "ChartPanel", "width": "30%"},
    "right": {"panel": "ReportPanel", "width": "30%"},
    "bottom": "FeedbackPanel"
  }
}

// --- 모바일 레이아웃 예시 ---

// 클레임 대응: 양식+선택지+이메일 (모바일 3탭)
{
  "task_id": "CLAIM_001",
  "layout_mobile": {
    "tabs": [
      {"name": "클레임접수", "panel": "FormPanel"},
      {"name": "바이어대응", "panel": "ChatPanel"},
      {"name": "이메일", "panel": "EmailEditorPanel"}
    ],
    "default_tab": "클레임접수",
    "bottom_fixed": "FeedbackPanel"
  }
}

// 환노출 분석: 계산+차트+보고서 (모바일 3탭)  
{
  "task_id": "FX_EXPOSURE_001",
  "layout_mobile": {
    "tabs": [
      {"name": "데이터입력", "panel": "CalcPanel"},
      {"name": "환율차트", "panel": "ChartPanel"},
      {"name": "보고서", "panel": "ReportPanel"}
    ],
    "default_tab": "데이터입력"
  }
}
```
```

### 3.3 설계 원칙: "코드는 엔진, JSON은 콘텐츠"

| 코드로 구현 (변경 시 배포) | JSON으로 설정 (변경 시 DB만 수정) |
|---|---|---|
| 패널 13개 컴포넌트 | 태스크별 패널 배치 (task_layouts) |
| 채점 3단계 엔진 | 태스크별 정답/부분점수 (scenarios.answer_keys) |
| 가이드 레벨 조절 로직 | 필드별 가이드 텍스트 (task_guide_texts) |
| 피드백 선택 로직 | 피드백 멘트 텍스트 (scenarios.feedbacks) |
| 시나리오 로딩/분기 | 시나리오 내용 (scenarios.*) |
| mapping_type 처리 로직 | 태스크 간 매핑 (task_data_flows.field_mappings) |
| 자동저장 로직 | 저장 간격 설정 |
| 모바일 탭 렌더링 | 탭 구조 (task_layouts.layout_mobile) |

---

## 4. API 설계 (FastAPI)

### 4.1 라우터 구조
```
/api
├── /auth
│   ├── POST /register
│   ├── POST /login
│   └── GET  /me
│
├── /profile
│   ├── GET  /                  — 전체 프로필 목록
│   ├── POST /                  — 새 프로필 생성
│   ├── PUT  /{profile_id}      — 프로필 수정
│   ├── PUT  /{profile_id}/activate — 활성 프로필 전환
│   └── GET  /{profile_id}/progress — 프로필별 진행 현황
│
├── /tasks
│   ├── GET  /                  — 태스크 목록 (체인별/파트별/전체)
│   ├── GET  /{task_id}         — 태스크 상세 (레이아웃+필드+가이드)
│   ├── GET  /{task_id}/layout  — 레이아웃 JSON (데스크톱+모바일)
│   └── GET  /{task_id}/sub-tasks — 하위 태스크 목록 (이메일 등)
│
├── /chains
│   ├── GET  /                  — 체인 목록
│   ├── GET  /{chain_id}        — 체인 상세 + 태스크 순서
│   └── GET  /{chain_id}/data-flows — 체인 내 태스크 간 데이터 흐름
│
├── /scenarios
│   ├── GET  /{task_id}         — 매칭 시나리오 로딩 (answer_keys 제외!)
│   ├── GET  /{task_id}/sub/{sub_id} — 하위 태스크 시나리오
│   └── GET  /{scenario_id}/refs — 참조문서 데이터
│
├── /sessions
│   ├── POST /                  — 새 세션 생성
│   ├── GET  /{session_id}      — 세션 조회
│   ├── PUT  /{session_id}      — 세션 업데이트 (태스크 완료 시)
│   ├── PUT  /{session_id}/draft — 자동저장 (30초마다)
│   ├── GET  /{session_id}/draft — 임시저장 데이터 복원
│   └── GET  /{session_id}/default-data — 중간 진입 시 기본 데이터
│
├── /submit
│   ├── POST /{task_id}         — 제출 (1~2단계 즉시 + 3단계 비동기)
│   ├── POST /{task_id}/revise  — 수정 후 재제출
│   ├── POST /{task_id}/event-response — 이벤트 대응
│   └── GET  /{result_id}/ai-status — AI 평가 상태 확인 (폴링)
│
├── /evaluate
│   └── GET  /{result_id}/detail — 상세 평가 결과
│
├── /guide
│   ├── GET  /{task_id}/levels   — 가이드 레벨 조회
│   └── PUT  /toggle             — 가이드 ON/OFF
│
├── /reports
│   ├── GET  /templates
│   ├── POST /submit
│   └── POST /portfolio-pdf
│
└── /external
    ├── GET  /exchange-rate
    ├── GET  /hs-code/{code}
    └── GET  /fta-psr/{fta}/{hs}
```

### 4.2 핵심 API: 제출 + 비동기 AI 평가

```python
# POST /api/submit/{task_id}
# 1~2단계 즉시 반환 + 3단계 백그라운드

async def submit_task(task_id, data, user):
    scenario = await get_scenario_with_answers(data.scenario_id)  # 서버에서만
    
    # 1단계: 자동검증 (즉시)
    auto = auto_validate(data.submitted_data, task_fields)
    
    # 2단계: 규칙기반 (즉시) — scoring_rules.json 기준으로 부분점수 적용
    rule = rule_evaluate(data.submitted_data, scenario.answer_keys)
    
    # 등급 (1+2단계 기준 임시) — grade_rules.json 기준
    temp_grade = calc_grade(auto, rule)
    
    # 피드백 선택
    feedback = select_feedback(scenario.feedbacks, temp_grade, auto, rule)
    
    # 결과 저장
    result = save_result(grade=temp_grade, ai_status='pending')
    
    # 3단계: AI 평가 비동기 시작 (해당 태스크만)
    if task_id in AI_EVAL_TASKS and user_can_use_ai(user):
        background_tasks.add_task(run_ai_evaluation, result.id)
    else:
        result.ai_status = 'skipped'
    
    # 거래 데이터 업데이트 (체인 모드)
    if data.session_id:
        update_trade_data(data.session_id, task_id, data.submitted_data)
    
    # 가이드 레벨 업데이트
    update_guide_levels(user, task_id, auto, rule)
    
    # 즉시 반환 (answer_keys는 절대 포함하지 않음)
    return {
        "result_id": result.id,
        "feedback": feedback,  # {"from":"과장님","text":"...","type":"minor_error"}
        "grade": temp_grade,
        "score_summary": {"auto": auto.summary, "rule": rule.summary},
        "ai_status": result.ai_status,
        "needs_revision": temp_grade in ['C','D']
    }
```

### 4.3 보안 원칙
- scenarios 로딩 시 `answer_keys` 필드 **반드시 제외** — Pydantic에서 `ScenarioPublic`(answer_keys 없음)과 `ScenarioFull`(answer_keys 포함, 서버 전용) 스키마를 분리하여 구현
- 채점은 서버에서만 수행
- 정답 자체는 프론트에 전달하지 않음 (결과/피드백만 전달)
- 상세 평가에서 "이 필드가 틀렸다"는 알려주되 "정답이 뭐다"는 안 알려줌
  (단, 모범답안 비교 기능은 별도 제공 — AI 평가 태스크에 한해)
- **통합 테스트에서 모든 /scenarios/* 응답에 answer_keys 키가 없는지 자동 검증**

---

## 5. 프론트엔드 설계

### 5.1 페이지 구조
```
/app
├── / (랜딩)
├── /auth/login, /auth/register
├── /setup (프로필 설정)
├── /dashboard (업무 경험 현황)
├── /flow/export, /flow/import, /flow/common (체인 모드)
├── /part/{partId} (파트 모드)
├── /task/{taskId}/scenario (시나리오 브리핑)
├── /task/{taskId}/work (작업 화면 — 조합형 레이아웃)
├── /task/{taskId}/result (결과/피드백)
├── /task/{taskId}/detail (상세 평가)
├── /portfolio
└── /settings
```

### 5.2 Zustand 상태관리 + 자동저장

```typescript
interface TaskState {
  currentTask: Task | null;
  currentScenario: Scenario | null;
  currentSession: TradeSession | null;
  formData: Record<string, any>;
  guideLevels: Record<string, number>;
  guideEnabled: boolean;
  lastFeedback: Feedback | null;
  pendingEvents: ScenarioEvent[];
  aiEvalStatus: 'pending' | 'processing' | 'completed' | 'skipped';
}

// 자동저장: Zustand persist (localStorage) + 서버 30초 동기화
// persist: 브라우저 닫아도 localStorage에 formData 보존
// 서버 동기화: 30초마다 PUT /sessions/{id}/draft
```

---

## 6. 시나리오 상위 스키마 (Pydantic)

```python
class ScenarioMeta(BaseModel):
    task_id: str
    sub_task_id: str | None = None
    tier: Literal['ncs', 'large_corp', 'small_corp']
    career_level: Literal['staff', 'senior', 'manager']
    industry: str | None = None
    difficulty: int = Field(ge=1, le=5)
    version: str = "1.0"

class ScenarioBriefing(BaseModel):
    scenario_text: str
    situation_from: str  # manager/forwarder/buyer/system
    time_pressure: bool = False

class ScenarioFeedbacks(BaseModel):
    normal: dict       # {"from": "과장님", "text": "확인. 다음 진행해."}
    minor_error: dict   # {"from": "과장님", "text": "HS코드 확인 좀."}
    major_error: dict   # {"from": "과장님", "text": "이거 다시 해."}

class Scenario(BaseModel):
    meta: ScenarioMeta
    briefing: ScenarioBriefing
    reference_docs: list[dict] = []      # 유연
    task_specific_data: dict             # 완전 유연 (태스크마다 다름)
    answer_keys: dict                    # 서버 전용
    events: list[dict] = []              # 유연
    feedbacks: ScenarioFeedbacks
```

---

## 7. 외부 API 캐싱 전략

| 데이터 | 동기화 주기 | 캐시 만료 | 장애 시 |
|---|---|---|---|
| 한국은행 환율 | 하루 1회 (새벽 3시) | 24시간 | 전일 데이터 사용 |
| 관세청 HS코드 | 월 1회 | 30일 | 이전 데이터 사용 |
| FTA포털 PSR | 분기 1회 | 90일 | 이전 데이터 사용 |

---


## 8. 기술 스택 (확정)

| 영역 | 기술 |
|---|---|
| Backend | FastAPI + PostgreSQL + JWT |
| Frontend | Next.js + TypeScript + Tailwind + React Hook Form + Zustand |
| PDF 생성 | WeasyPrint / reportlab |
| 배포 | Vercel(프론트) + Railway(백엔드+DB) + GitHub Actions CI/CD |
| AI 평가 | Claude/GPT API (유형3 태스크, 비동기) |
| 비동기 처리 | FastAPI BackgroundTasks (AI 평가용) |
| 스케줄러 | APScheduler (외부 API 캐시 동기화) |
| 테스트 | pytest |

### 8.1 배포 아키텍처

```
[사용자 브라우저]
       ↓ 화면 요청
[Vercel] ← 프론트엔드 (Next.js)
  - GitHub push → 자동 배포
  - 글로벌 CDN (전 세계 빠른 응답)
  - 무료~$20/월
       ↓ API 요청 (REST)
[Railway] ← 백엔드 (FastAPI) + DB (PostgreSQL)
  - GitHub push → 자동 배포
  - Docker 기반
  - PostgreSQL 내장 제공
  - $5~20/월
       ↓ 외부 호출
[Claude/GPT API] ← AI 평가 (비동기)
  - $8~30/월
[한국은행/관세청 API] ← 외부 데이터 (캐시)
```

| 구분 | 플랫폼 | 비용 (월) | 비고 |
|---|---|---|---|
| 프론트엔드 | Vercel | $0~20 | Next.js 최적화, 자동 배포 |
| 백엔드 + DB | Railway | $5~20 | FastAPI + PostgreSQL, Docker |
| AI 평가 | Claude/GPT API | $8~30 | 유형3 태스크 비동기 평가 |
| **합계** | | **$13~70** | 사용자 1,000명 기준 $40~60 |

**배포 프로세스:**
1. 개발자가 GitHub에 push
2. Vercel: 프론트 자동 빌드 + 배포 (1~2분)
3. Railway: 백엔드 자동 빌드 + 배포 (2~3분)
4. 환경변수: Railway에서 DATABASE_URL, JWT_SECRET, CLAUDE_API_KEY 설정
5. 프론트 → 백엔드 연결: Vercel 환경변수에 NEXT_PUBLIC_API_URL = Railway URL 설정

**도메인:**
- 프론트: trade-sim.vercel.app (무료) 또는 커스텀 도메인
- 백엔드: trade-sim-api.up.railway.app (무료) 또는 커스텀 도메인


## 9. 디렉토리 구조

### Backend
```
backend/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/          (19 테이블 모델)
│   ├── schemas/         (Pydantic 스키마)
│   ├── routers/         (11 라우터)
│   ├── services/
│   │   ├── scenario_engine.py
│   │   ├── evaluation_engine.py
│   │   ├── feedback_generator.py
│   │   ├── guide_engine.py
│   │   ├── trade_data_manager.py
│   │   ├── pdf_generator.py
│   │   ├── ai_evaluator.py
│   │   ├── cache_manager.py     (신규)
│   │   └── scheduler.py         (APScheduler: 캐시 동기화)
│   └── utils/
├── data/scenarios/     (167개 시나리오 JSON)
├── data/tasks/         (41개 메인 태스크 정의 + scoring_rules.json + grade_rules.json + trade_data_schema.json)
├── data/layouts/       (44개 레이아웃 JSON — 신규)
├── data/external/      (HS코드, FTA PSR, 환급률표, 환율 캐시)
├── data/templates/     (보고서 양식 7종)
├── data/seed.py
├── tests/
├── alembic/
└── Dockerfile
```

### Frontend
```
frontend/
├── src/
│   ├── app/              (Next.js App Router)
│   ├── components/
│   │   ├── panels/       (13개 패널 컴포넌트 — 핵심)
│   │   │   ├── FormPanel.tsx
│   │   │   ├── DocViewerPanel.tsx
│   │   │   ├── EmailEditorPanel.tsx
│   │   │   ├── ChatPanel.tsx
│   │   │   ├── ComparePanel.tsx
│   │   │   ├── CalcPanel.tsx
│   │   │   ├── TreePanel.tsx
│   │   │   ├── ChartPanel.tsx
│   │   │   ├── ReportPanel.tsx
│   │   │   ├── GuidePanel.tsx
│   │   │   ├── FeedbackPanel.tsx
│   │   │   ├── EventBar.tsx
│   │   │   └── ScenarioBar.tsx
│   │   ├── layout/
│   │   │   ├── DesktopLayout.tsx   (패널 배치 렌더러)
│   │   │   └── MobileLayout.tsx    (탭 전환 렌더러)
│   │   └── common/
│   ├── stores/           (Zustand)
│   ├── hooks/
│   ├── lib/api.ts
│   └── types/
├── Dockerfile
└── package.json
```

---

## 10. 사전 확정 데이터 파일 (v2.1 추가)

개발 시작 전에 확정해야 하는 규칙/스키마 파일. "코드=엔진, JSON=콘텐츠" 원칙의 확장.

| 파일 | 위치 | 용도 | 확정 시점 |
|---|---|---|---|
| scoring_rules.json | backend/data/tasks/ | 필드 유형별 부분점수 규칙 (EvaluationEngine 참조) | Phase 1 시딩 시 |
| grade_rules.json | backend/data/tasks/ | 점수→등급 매핑 규칙 (calc_grade 참조) | Phase 1 시딩 시 |
| trade_data_schema.json | backend/data/tasks/ | 체인 모드 거래 데이터의 최상위 키 + 주요 하위 필드 | 각 Phase 시작 전 해당 체인분 |
| validator_spec.md | docs/ | 시나리오 JSON 자동 검증 도구의 검증 항목 사양 | Phase 2 validator 구현 전 |

---

## 11. 개발 순서 (전체 44개, 체인 단위)

| Phase | 내용 | 기간 | 산출물 |
|---|---|---|---|
| 1 | 기반 시스템 (DB 19테이블 + Auth + 시딩) | 2~3주 | DB + 인증 + 기초 데이터 |
| 2 | 핵심 엔진 (패널 13개 + 조합형 레이아웃 + 채점 + 가이드 + 피드백) | 4~5주 | 프론트 뼈대 + 백엔드 엔진 |
| 3 | 수출 체인2+3 (서류선적+통관 = 9개 태스크) | 2~3주 | 첫 번째 완성된 체인 |
| 4 | 수출 체인1+4+5 (영업+FTA+대금 = 11개) + 이메일 | 3~4주 | 수출 플로우 완성 |
| 5 | 수입 전체 (체인A~D = 14개) + 공통 (환율+이슈+보고서 = 9개) | 4~5주 | 수입+공통 완성 |
| 6 | 심화 3개 + 체인 간 데이터 연결 완성 + PDF + 마무리 | 2~3주 | 전체 완성 |
| **합계** | | **17~23주 (4~6개월)** | |

