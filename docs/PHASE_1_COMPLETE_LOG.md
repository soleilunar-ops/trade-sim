# Phase 1: 기반 시스템 — 실행 로그 (프롬프트 + 검증 결과)

> 생성일: 2026-03-10
> Phase 1 전체 Step(1.1~1.9)의 프롬프트와 검증 결과를 기록한 문서입니다.

---

## Phase 1 개요

| 항목 | 내용 |
|---|---|
| 목표 | DB 19테이블 + JWT 인증 + 프로필 CRUD + 기초 데이터 시딩 + 프론트 기초 |
| 실제 기간 | 2026-03-10 (1일, 9 Steps) |
| 최종 Git 커밋 | 0b57c16 |

---

## Step 1.1: DB 모델 — 사용자 영역 (4 테이블)

**체크리스트**: [테이블 1] users, [테이블 2] user_profiles, [테이블 15] user_guide_levels, [테이블 16] user_progress
**산출물**: backend/app/models/user.py, user_profile.py, user_guide_level.py, user_progress.py, __init__.py

### 📋 실행 프롬프트

```
trade-sim/backend/app/models/ 폴더에 사용자 영역 DB 모델 파일들을 생성해줘. SQLAlchemy 2.0 스타일(Mapped, mapped_column)을 사용하고, database.py의 Base 클래스를 상속해.

---

## 1. backend/app/models/user.py

import uuid
from datetime import datetime, date
from sqlalchemy import String, Boolean, Integer, Date, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    ai_eval_count_today: Mapped[int] = mapped_column(Integer, default=0)
    ai_eval_reset_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    profiles: Mapped[list["UserProfile"]] = relationship("UserProfile", back_populates="user", cascade="all, delete-orphan")
    sessions: Mapped[list["TradeSession"]] = relationship("TradeSession", back_populates="user", cascade="all, delete-orphan")
    results: Mapped[list["TaskResult"]] = relationship("TaskResult", back_populates="user", cascade="all, delete-orphan")
    guide_levels: Mapped[list["UserGuideLevel"]] = relationship("UserGuideLevel", back_populates="user", cascade="all, delete-orphan")
    progress: Mapped[list["UserProgress"]] = relationship("UserProgress", back_populates="user", cascade="all, delete-orphan")
    portfolio_settings: Mapped[list["PortfolioSettings"]] = relationship("PortfolioSettings", back_populates="user", cascade="all, delete-orphan")

---

## 2. backend/app/models/user_profile.py

import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    profile_name: Mapped[str] = mapped_column(String(100), nullable=False)
    tier: Mapped[str] = mapped_column(String(20), nullable=False)  # ncs, large_corp, small_corp
    career_level: Mapped[str] = mapped_column(String(20), nullable=False)  # staff, senior, manager
    industry: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="profiles")
    guide_levels: Mapped[list["UserGuideLevel"]] = relationship("UserGuideLevel", back_populates="profile", cascade="all, delete-orphan")
    progress: Mapped[list["UserProgress"]] = relationship("UserProgress", back_populates="profile", cascade="all, delete-orphan")
    sessions: Mapped[list["TradeSession"]] = relationship("TradeSession", back_populates="profile")
    results: Mapped[list["TaskResult"]] = relationship("TaskResult", back_populates="profile")

---

## 3. backend/app/models/user_guide_level.py

import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, UniqueConstraint, func, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class UserGuideLevel(Base):
    __tablename__ = "user_guide_levels"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    profile_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("user_profiles.id", ondelete="CASCADE"), nullable=False)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id"), nullable=False)
    field_key: Mapped[str] = mapped_column(String(100), nullable=False)
    guide_level: Mapped[int] = mapped_column(Integer, default=3)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "profile_id", "task_id", "field_key"),
        CheckConstraint("guide_level BETWEEN 0 AND 3", name="ck_guide_level_range"),
    )

    user: Mapped["User"] = relationship("User", back_populates="guide_levels")
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="guide_levels")

---

## 4. backend/app/models/user_progress.py

import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class UserProgress(Base):
    __tablename__ = "user_progress"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    profile_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("user_profiles.id", ondelete="CASCADE"), nullable=False)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id"), nullable=False)
    best_grade: Mapped[str | None] = mapped_column(String(5), nullable=True)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    last_attempted: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    __table_args__ = (
        UniqueConstraint("user_id", "profile_id", "task_id"),
    )

    user: Mapped["User"] = relationship("User", back_populates="progress")
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="progress")

---

## 5. backend/app/models/__init__.py 업데이트

from app.models.user import User
from app.models.user_profile import UserProfile
from app.models.user_guide_level import UserGuideLevel
from app.models.user_progress import UserProgress

__all__ = [
    "User",
    "UserProfile",
    "UserGuideLevel",
    "UserProgress",
]

---

모든 파일 생성 후:
1. 각 파일이 존재하는지 확인
2. docker-compose exec backend python -c "from app.models import User, UserProfile, UserGuideLevel, UserProgress; print('Import OK')" 로 import 테스트

## PROGRESS.md 업데이트
trade-sim/docs/PROGRESS.md 파일을 열어서:
1. "마지막 완료 Step"을 "Phase 1 - Step 1.1: DB 모델 — 사용자 영역 4 테이블"으로 변경
2. "다음 진행할 Step"을 "Phase 1 - Step 1.2: DB 모델 — 태스크 정의 영역 7 테이블"로 변경
3. Phase 1 섹션에서 Step 1.1의 [ ]를 [x]로 변경
4. "마지막 업데이트" 날짜를 오늘로 변경

결과를 알려줘.
```

### ✅ 검증 결과

```
┌───────┬────────────────────────────────────────────────────────────────────┬──────────┐
│ 단계  │                                항목                                │   결과   │
├───────┼────────────────────────────────────────────────────────────────────┼──────────┤
│ 1단계 │ 모델 파일 5개 존재                                                 │ 5/5 OK   │
├───────┼────────────────────────────────────────────────────────────────────┼──────────┤
│       │ __init__.py 4개 import                                             │ 4/4 OK   │
├───────┼────────────────────────────────────────────────────────────────────┼──────────┤
│ 2단계 │ User 9 컬럼                                                        │ OK       │
├───────┼────────────────────────────────────────────────────────────────────┼──────────┤
│       │ UserProfile 9 컬럼                                                 │ OK       │
├───────┼────────────────────────────────────────────────────────────────────┼──────────┤
│       │ UserGuideLevel 7 컬럼                                              │ OK       │
├───────┼────────────────────────────────────────────────────────────────────┼──────────┤
│       │ UserProgress 7 컬럼                                                │ OK       │
├───────┼────────────────────────────────────────────────────────────────────┼──────────┤
│ 3단계 │ User: email unique, password_hash, is_premium, ai_eval_count_today │ 4/4 True │
├───────┼────────────────────────────────────────────────────────────────────┼──────────┤
│       │ UserProfile: tier, career_level, is_active                         │ 3/3 True │
├───────┼────────────────────────────────────────────────────────────────────┼──────────┤
│       │ UserGuideLevel: CHECK 1개, UNIQUE 1개                              │ OK       │
├───────┼────────────────────────────────────────────────────────────────────┼──────────┤
│       │ UserProgress: best_grade, attempt_count, UNIQUE 1개                │ OK       │
└───────┴────────────────────────────────────────────────────────────────────┴──────────┘
전체 17/17 항목 통과, 누락 없음.
```

---

## Step 1.2: DB 모델 — 태스크 정의 영역 (7 테이블)

**체크리스트**: [테이블 3] tasks, [테이블 4] task_fields, [테이블 5] task_field_mappings, [테이블 6] task_guide_texts, [테이블 7] task_layouts, [테이블 8] task_data_flows, [테이블 9] sub_tasks
**산출물**: backend/app/models/ 에 7개 모델 파일 + __init__.py 업데이트

### 📋 실행 프롬프트

```
trade-sim/backend/app/models/ 폴더에 태스크 정의 영역 DB 모델 7개를 생성해줘. SQLAlchemy 2.0 스타일(Mapped, mapped_column). SYSTEM_ARCHITECTURE §2.2의 테이블 [3]~[9] 기반.

---

## 1. backend/app/models/task.py

import uuid
from sqlalchemy import String, Integer, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    part: Mapped[str] = mapped_column(String(50), nullable=False)
    chain_group: Mapped[str | None] = mapped_column(String(50), nullable=True)
    task_order: Mapped[int] = mapped_column(Integer, default=0)
    is_advanced: Mapped[bool] = mapped_column(Boolean, default=False)
    ai_eval_required: Mapped[bool] = mapped_column(Boolean, default=False)
    panels_used: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=30)

    # Relationships
    fields: Mapped[list["TaskField"]] = relationship("TaskField", back_populates="task", cascade="all, delete-orphan")
    field_mappings: Mapped[list["TaskFieldMapping"]] = relationship("TaskFieldMapping", back_populates="task", cascade="all, delete-orphan")
    guide_texts: Mapped[list["TaskGuideText"]] = relationship("TaskGuideText", back_populates="task", cascade="all, delete-orphan")
    layouts: Mapped[list["TaskLayout"]] = relationship("TaskLayout", back_populates="task", cascade="all, delete-orphan")
    data_flows: Mapped[list["TaskDataFlow"]] = relationship("TaskDataFlow", back_populates="task", cascade="all, delete-orphan")
    sub_tasks: Mapped[list["SubTask"]] = relationship("SubTask", back_populates="task", cascade="all, delete-orphan")
    scenarios: Mapped[list["Scenario"]] = relationship("Scenario", back_populates="task")

---

## 2. backend/app/models/task_field.py

import uuid
from sqlalchemy import String, Integer, Boolean, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskField(Base):
    __tablename__ = "task_fields"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    field_key: Mapped[str] = mapped_column(String(100), nullable=False)
    field_label: Mapped[str] = mapped_column(String(200), nullable=False)
    field_type: Mapped[str] = mapped_column(String(30), nullable=False)
    field_order: Mapped[int] = mapped_column(Integer, default=0)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True)
    is_critical: Mapped[bool] = mapped_column(Boolean, default=False)
    validation_rule: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    options: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    placeholder: Mapped[str | None] = mapped_column(String(300), nullable=True)
    help_text: Mapped[str | None] = mapped_column(Text, nullable=True)

    task: Mapped["Task"] = relationship("Task", back_populates="fields")

---

## 3. backend/app/models/task_field_mapping.py

import uuid
from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskFieldMapping(Base):
    __tablename__ = "task_field_mappings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    field_key: Mapped[str] = mapped_column(String(100), nullable=False)
    source_doc: Mapped[str] = mapped_column(String(50), nullable=False)
    source_field: Mapped[str] = mapped_column(String(100), nullable=False)
    highlight: Mapped[bool] = mapped_column(Boolean, default=True)

    task: Mapped["Task"] = relationship("Task", back_populates="field_mappings")

---

## 4. backend/app/models/task_guide_text.py

import uuid
from sqlalchemy import String, Integer, Text, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskGuideText(Base):
    __tablename__ = "task_guide_texts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    field_key: Mapped[str] = mapped_column(String(100), nullable=False)
    guide_level: Mapped[int] = mapped_column(Integer, nullable=False)
    guide_text: Mapped[str] = mapped_column(Text, nullable=False)

    __table_args__ = (
        UniqueConstraint("task_id", "field_key", "guide_level"),
        CheckConstraint("guide_level BETWEEN 1 AND 3", name="ck_guide_text_level"),
    )

    task: Mapped["Task"] = relationship("Task", back_populates="guide_texts")

---

## 5. backend/app/models/task_layout.py

import uuid
from sqlalchemy import String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskLayout(Base):
    __tablename__ = "task_layouts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, unique=True)
    layout_desktop: Mapped[dict] = mapped_column(JSONB, nullable=False)
    layout_mobile: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    panel_config: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    task: Mapped["Task"] = relationship("Task", back_populates="layouts")

---

## 6. backend/app/models/task_data_flow.py

import uuid
from sqlalchemy import String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskDataFlow(Base):
    __tablename__ = "task_data_flows"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    source_task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id"), nullable=False)
    mapping_type: Mapped[str] = mapped_column(String(20), nullable=False)
    field_mappings: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    task: Mapped["Task"] = relationship("Task", back_populates="data_flows", foreign_keys=[task_id])

---

## 7. backend/app/models/sub_task.py

import uuid
from sqlalchemy import String, Integer, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class SubTask(Base):
    __tablename__ = "sub_tasks"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    sub_order: Mapped[int] = mapped_column(Integer, default=0)
    scenario_template: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    task: Mapped["Task"] = relationship("Task", back_populates="sub_tasks")

---

## 8. backend/app/models/__init__.py 업데이트

기존 내용을 유지하면서 아래 import를 추가:

from app.models.task import Task
from app.models.task_field import TaskField
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_guide_text import TaskGuideText
from app.models.task_layout import TaskLayout
from app.models.task_data_flow import TaskDataFlow
from app.models.sub_task import SubTask

__all__에도 위 7개를 추가.

---

모든 파일 생성 후:
1. 각 파일이 존재하는지 확인
2. docker-compose exec backend python -c "from app.models import Task, TaskField, TaskFieldMapping, TaskGuideText, TaskLayout, TaskDataFlow, SubTask; print('Import OK')" 로 import 테스트

## PROGRESS.md 업데이트
trade-sim/docs/PROGRESS.md 파일을 열어서:
1. "마지막 완료 Step"을 "Phase 1 - Step 1.2: DB 모델 — 태스크 정의 영역 7 테이블"로 변경
2. "다음 진행할 Step"을 "Phase 1 - Step 1.3: DB 모델 — 시나리오/세션/기타 8 테이블"로 변경
3. Phase 1 섹션에서 Step 1.2의 [ ]를 [x]로 변경
4. "마지막 업데이트" 날짜를 오늘로 변경

결과를 알려줘.
```

### ✅ 검증 결과

```
┌───────┬───────────────────────────────────────────────────────────────┬─────────────────────┐
│ 단계  │                             항목                              │        결과         │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│ 1단계 │ 모델 파일 8개 존재                                            │ 8/8 OK              │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│       │ __init__.py import 수                                         │ 19개                │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│ 2단계 │ 8개 모델 컬럼 수 확인                                         │ All OK              │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│ 3단계 │ Scenario: answer_keys/events/feedbacks (JSONB)                │ OK                  │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│       │ TradeSession: trade_data/draft_data (JSONB), status           │ OK                  │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│       │ TaskResult: auto_score/rule_score/ai_score (JSONB), ai_status │ OK                  │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│       │ ChainTask: UNIQUE 제약                                        │ 1개 OK              │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│       │ ExternalDataCache: expires_at                                 │ OK                  │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│ 4단계 │ 전체 모델 수                                                  │ 19 models confirmed │
└───────┴───────────────────────────────────────────────────────────────┴─────────────────────┘
전체 항목 통과, 누락 없음.
```

> 참고: 검증 결과 테이블에 Step 1.3의 결과가 함께 포함되었음 (Step 1.2 실행 시점에 __init__.py는 11개, Step 1.3 완료 후 19개)

---

## Step 1.3: DB 모델 — 시나리오/세션/기타 (8 테이블)

**체크리스트**: [테이블 10] chains, [테이블 11] chain_tasks, [테이블 12] scenarios, [테이블 13] trade_sessions, [테이블 14] task_results, [테이블 17] report_templates, [테이블 18] external_data_cache, [테이블 19] portfolio_settings
**산출물**: backend/app/models/ 에 8개 모델 파일 + __init__.py 업데이트 (총 19개 모델)

### 📋 실행 프롬프트

```
trade-sim/backend/app/models/ 폴더에 시나리오/세션/기타 영역 DB 모델 8개를 생성해줘. SQLAlchemy 2.0 스타일. SYSTEM_ARCHITECTURE §2.2의 테이블 [10]~[14], [17]~[19] 기반.

---

## 1. backend/app/models/chain.py

from sqlalchemy import String, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Chain(Base):
    __tablename__ = "chains"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    chain_type: Mapped[str] = mapped_column(String(20), nullable=False)
    chain_order: Mapped[int] = mapped_column(Integer, default=0)

    chain_tasks: Mapped[list["ChainTask"]] = relationship("ChainTask", back_populates="chain", cascade="all, delete-orphan")

---

## 2. backend/app/models/chain_task.py

import uuid
from sqlalchemy import String, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class ChainTask(Base):
    __tablename__ = "chain_tasks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    chain_id: Mapped[str] = mapped_column(String(50), ForeignKey("chains.id", ondelete="CASCADE"), nullable=False)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    step_order: Mapped[int] = mapped_column(Integer, nullable=False)

    __table_args__ = (
        UniqueConstraint("chain_id", "task_id"),
    )

    chain: Mapped["Chain"] = relationship("Chain", back_populates="chain_tasks")
    task: Mapped["Task"] = relationship("Task")

---

## 3. backend/app/models/scenario.py

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Scenario(Base):
    __tablename__ = "scenarios"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    tier: Mapped[str] = mapped_column(String(20), nullable=False)
    career_level: Mapped[str] = mapped_column(String(20), nullable=False)
    scenario_name: Mapped[str] = mapped_column(String(200), nullable=False)
    scenario_text: Mapped[str | None] = mapped_column(JSONB, nullable=True)
    task_specific_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    reference_docs: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    answer_keys: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    events: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    feedbacks: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    task: Mapped["Task"] = relationship("Task", back_populates="scenarios")

---

## 4. backend/app/models/trade_session.py

import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TradeSession(Base):
    __tablename__ = "trade_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    profile_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("user_profiles.id"), nullable=False)
    chain_id: Mapped[str | None] = mapped_column(String(50), ForeignKey("chains.id"), nullable=True)
    current_task_id: Mapped[str | None] = mapped_column(String(50), ForeignKey("tasks.id"), nullable=True)
    trade_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    draft_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active")
    current_step: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    user: Mapped["User"] = relationship("User", back_populates="sessions")
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="sessions")
    results: Mapped[list["TaskResult"]] = relationship("TaskResult", back_populates="session")

---

## 5. backend/app/models/task_result.py

import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TaskResult(Base):
    __tablename__ = "task_results"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    profile_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("user_profiles.id"), nullable=False)
    task_id: Mapped[str] = mapped_column(String(50), ForeignKey("tasks.id"), nullable=False)
    scenario_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("scenarios.id"), nullable=False)
    session_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("trade_sessions.id"), nullable=True)
    submitted_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    auto_score: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    rule_score: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    ai_score: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    final_grade: Mapped[str | None] = mapped_column(String(5), nullable=True)
    ai_status: Mapped[str] = mapped_column(String(20), default="pending")
    feedback_shown: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    time_spent_sec: Mapped[int | None] = mapped_column(Integer, nullable=True)
    attempt_number: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user: Mapped["User"] = relationship("User", back_populates="results")
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="results")
    session: Mapped["TradeSession | None"] = relationship("TradeSession", back_populates="results")

---

## 6. backend/app/models/report_template.py

from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class ReportTemplate(Base):
    __tablename__ = "report_templates"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    report_type: Mapped[str] = mapped_column(String(50), nullable=False)
    recipient: Mapped[str] = mapped_column(String(100), nullable=False)
    purpose: Mapped[str] = mapped_column(String(200), nullable=False)
    template_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    feedback_approve: Mapped[str | None] = mapped_column(Text, nullable=True)
    feedback_reject: Mapped[str | None] = mapped_column(Text, nullable=True)
    feedback_revise: Mapped[str | None] = mapped_column(Text, nullable=True)

---

## 7. backend/app/models/external_data_cache.py

import uuid
from datetime import datetime
from sqlalchemy import String, Text, DateTime, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class ExternalDataCache(Base):
    __tablename__ = "external_data_cache"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    data_type: Mapped[str] = mapped_column(String(50), nullable=False)
    data_key: Mapped[str] = mapped_column(String(200), nullable=False)
    data_value: Mapped[dict] = mapped_column(JSONB, nullable=False)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

---

## 8. backend/app/models/portfolio_settings.py

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class PortfolioSettings(Base):
    __tablename__ = "portfolio_settings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    selected_tasks: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    display_options: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    user: Mapped["User"] = relationship("User", back_populates="portfolio_settings")

---

## 9. backend/app/models/__init__.py 업데이트

기존 11개 import를 유지하면서 아래 8개를 추가:

from app.models.chain import Chain
from app.models.chain_task import ChainTask
from app.models.scenario import Scenario
from app.models.trade_session import TradeSession
from app.models.task_result import TaskResult
from app.models.report_template import ReportTemplate
from app.models.external_data_cache import ExternalDataCache
from app.models.portfolio_settings import PortfolioSettings

__all__에도 위 8개를 추가. 최종 __all__은 19개 모델.

---

모든 파일 생성 후:
1. 각 파일이 존재하는지 확인
2. docker-compose exec backend python -c "from app.models import Chain, ChainTask, Scenario, TradeSession, TaskResult, ReportTemplate, ExternalDataCache, PortfolioSettings; print('Import OK')" 로 import 테스트
3. docker-compose exec backend python -c "from app.models import *; print(f'Total models in __all__: {len(__all__)}')" 로 전체 19개 확인

## PROGRESS.md 업데이트
trade-sim/docs/PROGRESS.md 파일을 열어서:
1. "마지막 완료 Step"을 "Phase 1 - Step 1.3: DB 모델 — 시나리오/세션/기타 8 테이블"로 변경
2. "다음 진행할 Step"을 "Phase 1 - Step 1.4: Alembic 마이그레이션 실행"으로 변경
3. Phase 1 섹션에서 Step 1.3의 [ ]를 [x]로 변경
4. "마지막 업데이트" 날짜를 오늘로 변경

결과를 알려줘.
```

### ✅ 검증 결과

```
┌───────┬───────────────────────────────────────────────────────────────┬─────────────────────┐
│ 단계  │                             항목                              │        결과         │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│ 1단계 │ 모델 파일 8개 존재                                            │ 8/8 OK              │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│       │ __init__.py import 수                                         │ 19개                │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│ 2단계 │ 8개 모델 컬럼 수 확인                                         │ All OK              │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│ 3단계 │ Scenario: answer_keys/events/feedbacks (JSONB)                │ OK                  │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│       │ TradeSession: trade_data/draft_data (JSONB), status           │ OK                  │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│       │ TaskResult: auto_score/rule_score/ai_score (JSONB), ai_status │ OK                  │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│       │ ChainTask: UNIQUE 제약                                        │ 1개 OK              │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│       │ ExternalDataCache: expires_at                                 │ OK                  │
├───────┼───────────────────────────────────────────────────────────────┼─────────────────────┤
│ 4단계 │ 전체 모델 수                                                  │ 19 models confirmed │
└───────┴───────────────────────────────────────────────────────────────┴─────────────────────┘
전체 항목 통과, 누락 없음.
```

---

## Step 1.4: Alembic 마이그레이션 실행 (19 테이블 + 인덱스)

**체크리스트**: 전체 인덱스 생성, 마이그레이션 테스트
**산출물**: Alembic 마이그레이션 파일, 실제 DB에 19개 테이블 + 인덱스 생성

### 📋 실행 프롬프트

```
trade-sim/backend/ 에서 Alembic 마이그레이션을 생성하고 실행해서 19개 테이블을 실제 DB에 만들어줘.

## 1단계: env.py에 모든 모델 import 확인

backend/alembic/env.py 파일을 열어서, target_metadata가 Base.metadata를 가리키고 있는지 확인해. 그리고 모든 모델이 import되도록 아래를 추가해 (이미 있으면 건너뛰기):

from app.models import *

## 2단계: 인덱스 추가

각 모델 파일에 성능을 위한 인덱스를 추가해줘. __table_args__에 Index를 넣거나 기존 __table_args__에 추가:

### user_profile.py
- Index("ix_user_profiles_user_id", "user_id")

### user_guide_level.py
- Index("ix_user_guide_levels_user_profile_task", "user_id", "profile_id", "task_id")

### user_progress.py
- Index("ix_user_progress_user_profile", "user_id", "profile_id")

### task.py
- Index("ix_tasks_part", "part")
- Index("ix_tasks_chain_group", "chain_group")

### task_field.py
- Index("ix_task_fields_task_id", "task_id")

### task_guide_text.py
- Index("ix_task_guide_texts_task_field", "task_id", "field_key")

### task_data_flow.py
- Index("ix_task_data_flows_task_id", "task_id")

### scenario.py
- Index("ix_scenarios_task_tier_career", "task_id", "tier", "career_level")

### trade_session.py
- Index("ix_trade_sessions_user_id", "user_id")
- Index("ix_trade_sessions_user_profile", "user_id", "profile_id")

### task_result.py
- Index("ix_task_results_user_task", "user_id", "task_id")
- Index("ix_task_results_session", "session_id")

### external_data_cache.py
- Index("ix_external_data_type_key", "data_type", "data_key")

sqlalchemy의 Index를 import하는 것도 잊지 마.

## 3단계: 마이그레이션 생성 + 실행

cd trade-sim
docker-compose exec backend alembic revision --autogenerate -m "create all 19 tables with indexes"
docker-compose exec backend alembic upgrade head

## 4단계: 테이블 생성 확인

docker-compose exec db psql -U trade_sim -d trade_sim_db -c "
SELECT tablename FROM pg_tables WHERE schemaname='public' AND tablename != 'alembic_version' ORDER BY tablename;
"

docker-compose exec db psql -U trade_sim -d trade_sim_db -c "
SELECT count(*) as table_count FROM pg_tables WHERE schemaname='public' AND tablename != 'alembic_version';
"

## 5단계: 인덱스 확인

docker-compose exec db psql -U trade_sim -d trade_sim_db -c "
SELECT indexname FROM pg_indexes WHERE schemaname='public' AND indexname LIKE 'ix_%' ORDER BY indexname;
"

## PROGRESS.md 업데이트
trade-sim/docs/PROGRESS.md 파일을 열어서:
1. "마지막 완료 Step"을 "Phase 1 - Step 1.4: Alembic 마이그레이션 실행 (19 테이블 + 인덱스)"로 변경
2. "다음 진행할 Step"을 "Phase 1 - Step 1.5: JWT 인증 시스템"으로 변경
3. Phase 1 섹션에서 Step 1.4의 [ ]를 [x]로 변경
4. "마지막 업데이트" 날짜를 오늘로 변경

결과를 알려줘.
```

### ✅ 검증 결과

```
┌───────┬─────────────────────────────┬────────────────────────────────────────────────────┐
│ 단계  │            항목             │                        결과                        │
├───────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ 1단계 │ 테이블 수                   │ 19개 OK                                            │
├───────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ 2단계 │ 19개 테이블 이름            │ 모두 일치 OK                                       │
├───────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ 3단계 │ CHECK 제약 조건             │ ck_guide_level_range, ck_guide_text_level — 2개 OK │
├───────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ 4단계 │ 커스텀 인덱스 (ix_*)        │ 14개 OK                                            │
├───────┼─────────────────────────────┼────────────────────────────────────────────────────┤
│ 5단계 │ FK 관계 (scenarios → tasks) │ scenarios_task_id_fkey OK                          │
└───────┴─────────────────────────────┴────────────────────────────────────────────────────┘
전체 항목 통과, 누락 없음.
```

---

## Step 1.5: JWT 인증 시스템

**체크리스트**: JWT 설정, POST /auth/register, POST /auth/login, GET /auth/me, 비밀번호 해싱, 인증 미들웨어
**산출물**: backend/app/schemas/auth.py, utils/auth.py, utils/deps.py, routers/auth.py

### 📋 실행 프롬프트

```
trade-sim/backend/app/ 에 JWT 인증 시스템을 구현해줘. bcrypt 해싱 + access/refresh 토큰 + 인증 미들웨어.

---

## 1. backend/app/schemas/auth.py

from pydantic import BaseModel, EmailStr
from uuid import UUID


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: UUID
    email: str
    name: str
    is_premium: bool
    ai_eval_count_today: int

    model_config = {"from_attributes": True}

---

## 2. backend/app/utils/auth.py

from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext
from jose import jwt, JWTError
from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

---

## 3. backend/app/utils/deps.py (인증 미들웨어)

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import JWTError
from app.database import get_db
from app.models.user import User
from app.utils.auth import decode_token

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    token = credentials.credentials
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise HTTPException(status_code=401, detail="Invalid token type")
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token expired or invalid")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

---

## 4. backend/app/routers/auth.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from app.utils.auth import hash_password, verify_password, create_access_token, create_refresh_token
from app.utils.deps import get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == req.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=req.email,
        password_hash=hash_password(req.password),
        name=req.name,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = create_refresh_token({"sub": str(user.id)})
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = create_refresh_token({"sub": str(user.id)})
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

---

## 5. backend/app/config.py 업데이트

기존 config.py의 Settings 클래스에 아래 필드들이 없으면 추가:

    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

---

## 6. backend/app/main.py 업데이트

기존 main.py에 auth 라우터를 등록:

from app.routers.auth import router as auth_router
app.include_router(auth_router)

---

## 7. 의존성 설치

requirements.txt 또는 pyproject.toml에 아래가 없으면 추가하고 컨테이너 재빌드:
- passlib[bcrypt]
- python-jose[cryptography]
- pydantic[email]

docker-compose build backend
docker-compose up -d

---

모든 파일 생성/수정 후:
1. 컨테이너 재시작: docker-compose up -d --build backend
2. API 테스트 (회원가입 → 로그인 → /me)

## PROGRESS.md 업데이트
trade-sim/docs/PROGRESS.md 파일을 열어서:
1. "마지막 완료 Step"을 "Phase 1 - Step 1.5: JWT 인증 시스템"으로 변경
2. "다음 진행할 Step"을 "Phase 1 - Step 1.6: 프로필 CRUD API"로 변경
3. Phase 1 섹션에서 Step 1.5의 [ ]를 [x]로 변경
4. "마지막 업데이트" 날짜를 오늘로 변경

결과를 알려줘.
```

### ✅ 검증 결과

```
┌───────┬──────────────────────┬────────────────────────────────┐
│ 단계  │         항목         │              결과              │
├───────┼──────────────────────┼────────────────────────────────┤
│ 1단계 │ 파일 4개 존재        │ 4/4 OK                         │
├───────┼──────────────────────┼────────────────────────────────┤
│ 2단계 │ 회원가입 → 토큰 발급 │ OK (access + refresh)          │
├───────┼──────────────────────┼────────────────────────────────┤
│       │ 중복 이메일 → 400    │ OK                             │
├───────┼──────────────────────┼────────────────────────────────┤
│       │ 로그인 → 토큰 발급   │ OK                             │
├───────┼──────────────────────┼────────────────────────────────┤
│       │ /me → 사용자 정보    │ OK (검증유저, verify@test.com) │
├───────┼──────────────────────┼────────────────────────────────┤
│       │ 잘못된 토큰 → 401    │ OK                             │
├───────┼──────────────────────┼────────────────────────────────┤
│       │ 틀린 비밀번호 → 401  │ OK                             │
└───────┴──────────────────────┴────────────────────────────────┘
전체 6/6 테스트 통과, 누락 없음.
```

---

## Step 1.6: 프로필 CRUD API

**체크리스트**: POST /profile, GET /profile, PUT /profile/{id}, PUT /profile/{id}/activate, GET /profile/{id}/progress
**산출물**: backend/app/schemas/profile.py, backend/app/routers/profile.py

### 📋 실행 프롬프트

```
trade-sim/backend/app/ 에 프로필 CRUD API를 구현해줘. 인증된 사용자만 자기 프로필을 관리할 수 있어야 해.

---

## 1. backend/app/schemas/profile.py

from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional


class ProfileCreateRequest(BaseModel):
    profile_name: str
    tier: str
    career_level: str
    industry: Optional[str] = None


class ProfileUpdateRequest(BaseModel):
    profile_name: Optional[str] = None
    tier: Optional[str] = None
    career_level: Optional[str] = None
    industry: Optional[str] = None


class ProfileResponse(BaseModel):
    id: UUID
    profile_name: str
    tier: str
    career_level: str
    industry: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProgressResponse(BaseModel):
    task_id: str
    best_grade: Optional[str]
    attempt_count: int
    last_attempted: Optional[datetime]

    model_config = {"from_attributes": True}


class ProfileProgressResponse(BaseModel):
    profile: ProfileResponse
    total_tasks: int
    completed_tasks: int
    progress: list[ProgressResponse]

---

## 2. backend/app/routers/profile.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.user_profile import UserProfile
from app.models.user_progress import UserProgress
from app.models.task import Task
from app.schemas.profile import (
    ProfileCreateRequest, ProfileUpdateRequest,
    ProfileResponse, ProfileProgressResponse, ProgressResponse,
)
from app.utils.deps import get_current_user

router = APIRouter(prefix="/api/profile", tags=["profile"])

VALID_TIERS = {"ncs", "large_corp", "small_corp"}
VALID_CAREER_LEVELS = {"staff", "senior", "manager"}


def validate_profile_fields(tier, career_level):
    if tier and tier not in VALID_TIERS:
        raise HTTPException(400, f"Invalid tier. Must be one of: {VALID_TIERS}")
    if career_level and career_level not in VALID_CAREER_LEVELS:
        raise HTTPException(400, f"Invalid career_level. Must be one of: {VALID_CAREER_LEVELS}")


@router.post("/", response_model=ProfileResponse, status_code=201)
async def create_profile(req, current_user=Depends(get_current_user), db=Depends(get_db)):
    validate_profile_fields(req.tier, req.career_level)
    # 프로필 수 제한 (최대 5개)
    result = await db.execute(select(func.count()).select_from(UserProfile).where(UserProfile.user_id == current_user.id))
    count = result.scalar()
    if count >= 5:
        raise HTTPException(400, "Maximum 5 profiles allowed")
    is_first = count == 0
    profile = UserProfile(
        user_id=current_user.id, profile_name=req.profile_name,
        tier=req.tier, career_level=req.career_level,
        industry=req.industry, is_active=is_first,
    )
    db.add(profile)
    await db.commit()
    await db.refresh(profile)
    return profile


@router.get("/", response_model=list[ProfileResponse])
async def list_profiles(current_user=Depends(get_current_user), db=Depends(get_db)):
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == current_user.id).order_by(UserProfile.created_at)
    )
    return result.scalars().all()


@router.put("/{profile_id}", response_model=ProfileResponse)
async def update_profile(profile_id: UUID, req: ProfileUpdateRequest,
                          current_user=Depends(get_current_user), db=Depends(get_db)):
    result = await db.execute(
        select(UserProfile).where(UserProfile.id == profile_id, UserProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "Profile not found")
    validate_profile_fields(req.tier, req.career_level)
    if req.profile_name is not None: profile.profile_name = req.profile_name
    if req.tier is not None: profile.tier = req.tier
    if req.career_level is not None: profile.career_level = req.career_level
    if req.industry is not None: profile.industry = req.industry
    await db.commit()
    await db.refresh(profile)
    return profile


@router.put("/{profile_id}/activate", response_model=ProfileResponse)
async def activate_profile(profile_id: UUID, current_user=Depends(get_current_user), db=Depends(get_db)):
    result = await db.execute(
        select(UserProfile).where(UserProfile.id == profile_id, UserProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "Profile not found")
    all_profiles = await db.execute(select(UserProfile).where(UserProfile.user_id == current_user.id))
    for p in all_profiles.scalars().all():
        p.is_active = (p.id == profile_id)
    await db.commit()
    await db.refresh(profile)
    return profile


@router.get("/{profile_id}/progress", response_model=ProfileProgressResponse)
async def get_profile_progress(profile_id: UUID, current_user=Depends(get_current_user), db=Depends(get_db)):
    result = await db.execute(
        select(UserProfile).where(UserProfile.id == profile_id, UserProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(404, "Profile not found")
    total_result = await db.execute(select(func.count()).select_from(Task))
    total_tasks = total_result.scalar()
    progress_result = await db.execute(
        select(UserProgress).where(UserProgress.user_id == current_user.id, UserProgress.profile_id == profile_id)
    )
    progress_list = progress_result.scalars().all()
    completed = sum(1 for p in progress_list if p.best_grade is not None)
    return ProfileProgressResponse(
        profile=profile, total_tasks=total_tasks, completed_tasks=completed,
        progress=[ProgressResponse.model_validate(p) for p in progress_list],
    )

---

## 3. backend/app/main.py 업데이트

from app.routers.profile import router as profile_router
app.include_router(profile_router)

---

모든 파일 생성/수정 후 컨테이너 재시작하고 테스트.

## PROGRESS.md 업데이트
trade-sim/docs/PROGRESS.md 파일을 열어서:
1. "마지막 완료 Step"을 "Phase 1 - Step 1.6: 프로필 CRUD API"로 변경
2. "다음 진행할 Step"을 "Phase 1 - Step 1.7: 기초 데이터 시딩"으로 변경
3. Phase 1 섹션에서 Step 1.6의 [ ]를 [x]로 변경
4. "마지막 업데이트" 날짜를 오늘로 변경

결과를 알려줘.
```

### ✅ 검증 결과

```
┌─────┬──────────────────┬─────────────────────────────────────────────┬──────────────────────────────────┬─────────┐
│  #  │      테스트      │                  기대 결과                  │            실제 결과             │  판정   │
├─────┼──────────────────┼─────────────────────────────────────────────┼──────────────────────────────────┼─────────┤
│ 1   │ 프로필 목록 조회 │ 1개 이상                                    │ 2개 반환                         │ ✅ PASS │
├─────┼──────────────────┼─────────────────────────────────────────────┼──────────────────────────────────┼─────────┤
│ 2   │ 프로필 수정      │ profile_name → "수정된 프로필"              │ "수정된 프로필" 확인             │ ✅ PASS │
├─────┼──────────────────┼─────────────────────────────────────────────┼──────────────────────────────────┼─────────┤
│ 3   │ 활성 프로필 전환 │ is_active: true                             │ "is_active": true                │ ✅ PASS │
├─────┼──────────────────┼─────────────────────────────────────────────┼──────────────────────────────────┼─────────┤
│ 4   │ 진행 현황 조회   │ total_tasks, completed_tasks, progress 필드 │ 3개 필드 모두 존재 (0, 0, [])    │ ✅ PASS │
├─────┼──────────────────┼─────────────────────────────────────────────┼──────────────────────────────────┼─────────┤
│ 5   │ 잘못된 tier      │ 400 에러                                    │ HTTP 400 + "Invalid tier" 메시지 │ ✅ PASS │
├─────┼──────────────────┼─────────────────────────────────────────────┼──────────────────────────────────┼─────────┤
│ 6   │ 인증 없이 접근   │ 401 또는 403                                │ HTTP 403 "Not authenticated"     │ ✅ PASS │
└─────┴──────────────────┴─────────────────────────────────────────────┴──────────────────────────────────┴─────────┘
6/6 테스트 모두 통과.
```

---

## Step 1.7: 기초 데이터 시딩

**체크리스트**: 44개 태스크, 14개 체인, 이메일 하위태스크 20개, 보고서 양식 7종, 채점 규칙 JSON 3개, 시딩 스크립트
**산출물**: backend/data/tasks/ JSON 3개 + backend/scripts/seed.py

### 📋 실행 프롬프트

```
trade-sim/backend/ 에 기초 데이터 시딩을 구현해줘. JSON 데이터 파일 3개 + 시딩 스크립트 1개.

---

## 1. backend/data/tasks/scoring_rules.json

{
  "version": "1.0",
  "field_types": {
    "text": {"exact_match": 100, "typo_distance_1_2": 80, "completely_wrong": 0},
    "number": {"exact": 100, "within_1_percent": 90, "within_5_percent": 70, "within_10_percent": 50, "beyond_10_percent": 0},
    "date": {"exact": 100, "within_1_day": 80, "within_7_days": 50, "beyond_7_days": 0},
    "select": {"correct": 100, "incorrect": 0},
    "calculated": {"_note": "number 규칙 적용", "exact": 100, "within_1_percent": 90, "within_5_percent": 70, "within_10_percent": 50, "beyond_10_percent": 0},
    "hs_code": {"digit_10_match": 100, "digit_6_match": 80, "digit_4_match": 50, "digit_2_match": 20, "no_match": 0}
  },
  "weight_rules": {"critical_field_multiplier": 1.5, "required_field_missing_penalty": "grade_D_forced"}
}

---

## 2. backend/data/tasks/grade_rules.json

{
  "version": "1.0",
  "grades": {
    "A": {"min_score": 90, "max_minor_errors": 1, "max_major_errors": 0, "label": "우수"},
    "B": {"min_score": 75, "max_minor_errors": 3, "max_major_errors": 0, "label": "양호"},
    "C": {"min_score": 60, "max_minor_errors": 999, "max_major_errors": 1, "label": "보통"},
    "D": {"min_score": 0, "max_minor_errors": 999, "max_major_errors": 999, "label": "미흡"}
  },
  "override_rules": {"required_field_missing": "D", "major_errors_2_or_more": "C_max"},
  "feedback_mapping": {"A": "normal", "B": "minor_error", "C": "major_error", "D": "major_error"}
}

---

## 3. backend/data/tasks/trade_data_schema.json

{
  "version": "1.0",
  "top_level_keys": {
    "trade_id": {"type": "string", "description": "거래 고유 ID"},
    "meta": {"type": "object", "fields": ["buyer", "product", "hs_code", "quantity", "unit_price", "incoterms", "payment", "destination_country"]},
    "pi": {"type": "object"}, "contract": {"type": "object"}, "ci": {"type": "object"},
    "pl": {"type": "object"}, "si": {"type": "object"}, "clp": {"type": "object"},
    "bl": {"type": "object"}, "export_declaration": {"type": "object"},
    "import_declaration": {"type": "object"}, "co": {"type": "object"}, "lc": {"type": "object"}
  },
  "rules": [
    "최상위 키는 고정. 새 문서 유형 추가 시 이 파일 업데이트 필수",
    "하위 필드는 해당 태스크의 task_fields.field_key와 동일한 키 사용",
    "task_data_flows.field_mappings에서 참조하는 키는 반드시 이 스키마에 존재",
    "각 Phase 시작 전 해당 체인의 하위 필드를 구체적으로 확정"
  ]
}

---

## 4. backend/scripts/seed.py

44개 태스크(TASKS), 14개 체인(CHAINS), 체인-태스크 매핑(CHAIN_TASKS), 이메일 하위태스크 20개(SUB_TASKS), 보고서 7종(REPORT_TEMPLATES) 데이터를 포함한 시딩 스크립트.

(데이터 상세는 대화 내 프롬프트 참조 — 총 44 태스크, 14 체인, 44 chain_tasks, 20 sub_tasks, 7 report_templates)

중복 시딩 방지: tasks 테이블에 데이터가 있으면 스킵.

---

## 5. backend/scripts/__init__.py

빈 파일.

---

docker-compose exec backend python -m scripts.seed

## PROGRESS.md 업데이트
trade-sim/docs/PROGRESS.md 파일을 열어서:
1. "마지막 완료 Step"을 "Phase 1 - Step 1.7: 기초 데이터 시딩"으로 변경
2. "다음 진행할 Step"을 "Phase 1 - Step 1.8: 프론트엔드 기초"로 변경
3. Phase 1 섹션에서 Step 1.7의 [ ]를 [x]로 변경
4. "마지막 업데이트" 날짜를 오늘로 변경

결과를 알려줘.
```

### ✅ 검증 결과

```
1단계: JSON 파일 확인
┌────────────────────────┬───────────────────┬───────────────────┬─────────┐
│          파일          │       기대        │       실제        │  판정   │
├────────────────────────┼───────────────────┼───────────────────┼─────────┤
│ scoring_rules.json     │ 6 field types     │ 6 field types     │ ✅ PASS │
├────────────────────────┼───────────────────┼───────────────────┼─────────┤
│ grade_rules.json       │ 4 grades          │ 4 grades          │ ✅ PASS │
├────────────────────────┼───────────────────┼───────────────────┼─────────┤
│ trade_data_schema.json │ 13 top-level keys │ 13 top-level keys │ ✅ PASS │
└────────────────────────┴───────────────────┴───────────────────┴─────────┘

2단계: DB 데이터 수량 확인
┌──────────────────┬──────┬──────┬─────────┐
│      테이블      │ 기대 │ 실제 │  판정   │
├──────────────────┼──────┼──────┼─────────┤
│ tasks            │ 44   │ 44   │ ✅ PASS │
├──────────────────┼──────┼──────┼─────────┤
│ chains           │ 14   │ 14   │ ✅ PASS │
├──────────────────┼──────┼──────┼─────────┤
│ chain_tasks      │ 44   │ 44   │ ✅ PASS │
├──────────────────┼──────┼──────┼─────────┤
│ sub_tasks        │ 20   │ 20   │ ✅ PASS │
├──────────────────┼──────┼──────┼─────────┤
│ report_templates │ 7    │ 7    │ ✅ PASS │
└──────────────────┴──────┴──────┴─────────┘

3단계: 데이터 정합성 — 심화 3개 OK, AI평가 19개 OK, 체인별 합계 44개 OK
4단계: 중복 시딩 방지 — 재실행 시 스킵 메시지 OK

4/4 단계 전체 통과.
```

---

## Step 1.8: 프론트엔드 기초

**체크리스트**: Zustand 설정, API 클라이언트, 로그인/회원가입 페이지, 대시보드
**산출물**: frontend/src/lib/api.ts, stores/authStore.ts, 페이지 3개

### 📋 실행 프롬프트

```
trade-sim/frontend/src/ 에 프론트엔드 기초를 구현해줘. Zustand + API 클라이언트 + 로그인/가입/대시보드 페이지.

---

## 1. frontend/src/lib/api.ts
ApiClient 클래스 — API_BASE, getToken(), request<T>(), register(), login(), getMe(), getProfiles(), createProfile(), updateProfile(), activateProfile(), getProfileProgress()

## 2. frontend/src/stores/authStore.ts
Zustand store — user, isLoading, error, login(), register(), fetchUser(), logout(), clearError()

## 3. frontend/src/app/auth/login/page.tsx
로그인 페이지 — 이메일/비밀번호 폼, 에러 표시, 회원가입 링크

## 4. frontend/src/app/auth/register/page.tsx
회원가입 페이지 — 이름/이메일/비밀번호 폼, 에러 표시, 로그인 링크

## 5. frontend/src/app/dashboard/page.tsx
임시 대시보드 — 인증 확인, 사용자 이름 표시, 로그아웃

---

(상세 코드는 대화 내 프롬프트 참조)

zustand 설치 + 프론트 재시작

## PROGRESS.md 업데이트
trade-sim/docs/PROGRESS.md 파일을 열어서:
1. "마지막 완료 Step"을 "Phase 1 - Step 1.8: 프론트엔드 기초"로 변경
2. "다음 진행할 Step"을 "Phase 1 - Step 1.9: Phase 1 통합 테스트 + Git 커밋"으로 변경
3. Phase 1 섹션에서 Step 1.8의 [ ]를 [x]로 변경
4. "마지막 업데이트" 날짜를 오늘로 변경

결과를 알려줘.
```

### ✅ 검증 결과

```
1단계: 파일 존재 확인
┌─────────────────────────────────────────┬─────────┐
│                  파일                   │  상태   │
├─────────────────────────────────────────┼─────────┤
│ frontend/src/lib/api.ts                 │ ✅ 존재 │
├─────────────────────────────────────────┼─────────┤
│ frontend/src/stores/authStore.ts        │ ✅ 존재 │
├─────────────────────────────────────────┼─────────┤
│ frontend/src/app/auth/login/page.tsx    │ ✅ 존재 │
├─────────────────────────────────────────┼─────────┤
│ frontend/src/app/auth/register/page.tsx │ ✅ 존재 │
├─────────────────────────────────────────┼─────────┤
│ frontend/src/app/dashboard/page.tsx     │ ✅ 존재 │
└─────────────────────────────────────────┴─────────┘

2단계: npm run build — 에러 없이 완료, 5개 라우트 빌드
3단계: 페이지 접근 — /auth/login 200, /auth/register 200, /dashboard 200
4단계: 페이지 내용 — "무역 실무 시뮬레이터" 발견, "회원가입" 발견

4/4 단계 전체 통과.
```

---

## Step 1.9: Phase 1 통합 테스트 + Git 커밋

**체크리스트**: Phase 1 전체 검증
**산출물**: 통합 테스트 결과, Git 커밋

### 📋 실행 프롬프트

```
Phase 1 전체 통합 테스트를 실행해줘.

## 1. DB 테이블 19개 확인
## 2. 시딩 데이터 확인 (tasks 44, chains 14, chain_tasks 44, sub_tasks 20, report_templates 7)
## 3. 인증 플로우 테스트 (회원가입 → 토큰 → /me)
## 4. 프로필 플로우 테스트 (생성 → 목록)
## 5. 프론트엔드 페이지 확인 (login, register, dashboard → 200)
## 6. 채점 규칙 JSON 로드 확인 (3개 파일)
## 7. Git 커밋

## PROGRESS.md 업데이트
trade-sim/docs/PROGRESS.md 파일을 열어서:
1. "현재 Phase"를 "Phase 1 완료, Phase 2 시작 전"으로 변경
2. "마지막 완료 Step"을 "Phase 1 - Step 1.9: Phase 1 통합 테스트 + Git 커밋"으로 변경
3. "다음 진행할 Step"을 "Phase 2 - Step 2.1: 패널 컴포넌트 (FormPanel + DocViewerPanel)"로 변경
4. Phase 1 섹션에서 Step 1.9의 [ ]를 [x]로 변경
5. "마지막 업데이트" 날짜를 오늘로 변경
6. Git 커밋 이력에 "Phase 1 완성" 커밋 추가

모든 테스트 결과를 정리해서 알려줘.
```

### ✅ 검증 결과

```
┌─────┬────────────────────────┬────────────────┬───────────────────────┬─────────┐
│  #  │          항목          │      기대      │         실제          │  판정   │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 1   │ DB 테이블 수           │ 19             │ 19                    │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 2   │ tasks                  │ 44             │ 44                    │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 2   │ chains                 │ 14             │ 14                    │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 2   │ chain_tasks            │ 44             │ 44                    │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 2   │ sub_tasks              │ 20             │ 20                    │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 2   │ report_templates       │ 7              │ 7                     │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 3   │ 회원가입 → 토큰 발급   │ 토큰 반환      │ PASS - 토큰발급       │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 4   │ /me 조회               │ 사용자 정보    │ PASS - 최종검증       │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 5   │ 프로필 생성            │ is_active=true │ PASS - is_active=True │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 6   │ 프로필 목록 조회       │ 1개 이상       │ PASS - 1개            │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 7   │ 프론트 login           │ 200            │ 200                   │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 7   │ 프론트 register        │ 200            │ 200                   │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 7   │ 프론트 dashboard       │ 200            │ 200                   │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 8   │ scoring_rules.json     │ 6 field types  │ 6 - PASS              │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 8   │ grade_rules.json       │ 4 grades       │ 4 - PASS              │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 8   │ trade_data_schema.json │ 13 keys        │ 13 - PASS             │ ✅ PASS │
├─────┼────────────────────────┼────────────────┼───────────────────────┼─────────┤
│ 9   │ Git 커밋               │ 커밋 존재      │ 0b57c16               │ ✅ PASS │
└─────┴────────────────────────┴────────────────┴───────────────────────┴─────────┘
9/9 항목 전체 통과. 누락 항목 없음. Phase 1 완료 확정.
```

---

## Phase 1 최종 산출물 요약

| 카테고리 | 산출물 | 수량 |
|---|---|---|
| DB 테이블 | users ~ portfolio_settings | 19개 |
| DB 인덱스 | ix_* 커스텀 인덱스 | 14개 |
| DB 제약조건 | CHECK + UNIQUE | 다수 |
| API 엔드포인트 | auth 3 + profile 5 | 8개 |
| 시딩 데이터 | tasks + chains + chain_tasks + sub_tasks + report_templates | 44+14+44+20+7 = 129건 |
| JSON 규칙 파일 | scoring_rules + grade_rules + trade_data_schema | 3개 |
| 프론트 페이지 | login + register + dashboard | 3개 |
| 프론트 공통 | api.ts + authStore.ts | 2개 |
| Git 커밋 | Phase 1 완성 | 0b57c16 |

---

## 다음 Phase 안내

**Phase 2: 핵심 엔진** — 패널 13개, 시나리오 엔진, 채점 3단계, 피드백, 가이드, 자동저장, 메인 페이지
새 채팅에서 "이어서 진행해줘" → PROGRESS.md 확인 → Phase 2 Step 2.1부터 시작

---

## 스키마 정렬: SYSTEM_ARCHITECTURE 원본 SQL에 모델 일치화

**사유**: Phase 1 프롬프트에서 SQLAlchemy 모델을 작성할 때 SYSTEM_ARCHITECTURE 원본 SQL 대비 컬럼명 변경/누락이 발생. Phase 2 프롬프트의 Pydantic 스키마가 원본 기준으로 작성되어 있어서 불일치 해소 필요.
**시점**: Phase 1 완료 후, Phase 2 시작 전
**산출물**: Alembic 마이그레이션 + 시딩 데이터 수정 + Git 커밋

### 변경 내역

| 모델 | 변경 내용 |
|---|---|
| task.py | chain_group→chain, task_order→part_order, estimated_minutes→est_time_min/max, name_detail/chain_order/tier_diff/year_diff/modification 추가 |
| task_field.py | calculation, section 추가, UNIQUE(task_id, field_key) 추가 |
| task_field_mapping.py | highlight→highlight_color, UNIQUE 추가 |
| task_data_flow.py | task_id→from_task_id, source_task_id→to_task_id, CHECK+UNIQUE 추가 |
| sub_task.py | task_id→parent_task_id, est_time_min/max 추가 |
| chain.py | chain_type→flow_type, est_time_hours 추가 |
| chain_task.py | is_integrated 추가 |
| scenario.py | sub_task_id/industry/situation_from/time_pressure/difficulty/version 추가, scenario_text JSONB→Text |
| trade_session.py | session_type/draft_task_id/draft_updated_at 추가 |
| task_result.py | final_grade→grade, auto_score→score_auto, rule_score→score_rule, ai_score→score_ai, sub_task_id 추가 |
| external_data_cache.py | UNIQUE 추가, expires_at NOT NULL |
| portfolio_settings.py | selected_tasks/display_options→sections 교체 |
| seed.py | chain_group→chain, task_order→part_order, estimated_minutes→est_time_min/max, chain_type→flow_type, task_id→parent_task_id, 12개 common 태스크 chain 값 채움 |

### ✅ 검증 결과

```
┌──────┬────────────────────────────────────────────────────────────────────────────────────┬─────────────────────────────────────────────┬─────────┐
│  #   │                                    검증 항목                                       │                    실제                      │  판정   │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 1    │ 모델 import 19개                                                                   │ 19 models OK                                │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 2    │ DB 테이블 수                                                                       │ 19                                          │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 3    │ 시딩 데이터 (tasks/chains/chain_tasks/sub_tasks/report_templates)                   │ 44/14/44/20/7                               │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 4    │ tasks: chain, part_order, est_time_min/max, name_detail, chain_order, tier/year_diff│ 모두 존재                                   │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 4b   │ tasks: estimated_minutes, chain_group, task_order 제거                              │ 없음 확인                                   │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 5    │ chain IS NULL 태스크                                                                │ 0                                           │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 6    │ task_data_flows: from_task_id, to_task_id                                           │ 존재 (task_id/source_task_id 없음)           │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 7    │ scenarios: sub_task_id, industry, situation_from, time_pressure, difficulty, version │ 6개 모두 존재                               │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 8    │ task_results: grade, score_auto, score_rule, score_ai, sub_task_id                  │ 존재 (final_grade/auto_score 등 없음)        │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 9    │ sub_tasks: parent_task_id, est_time_min, est_time_max                               │ 존재 (task_id 없음)                          │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 10   │ chains: flow_type, est_time_hours                                                   │ 존재 (chain_type 없음)                       │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 11   │ chain_tasks: is_integrated                                                          │ 존재                                        │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 12   │ task_fields: calculation, section                                                    │ 존재                                        │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 13   │ trade_sessions: session_type, draft_task_id, draft_updated_at                       │ 존재                                        │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 14   │ task_field_mappings: highlight_color                                                 │ 존재 (highlight 없음)                        │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 15   │ portfolio_settings: sections                                                        │ 존재 (selected_tasks/display_options 없음)    │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 16   │ 로그인 API                                                                          │ Login OK                                    │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 17   │ 프로필 API                                                                          │ 2개 OK                                      │ ✅ PASS │
├──────┼────────────────────────────────────────────────────────────────────────────────────┼─────────────────────────────────────────────┼─────────┤
│ 18   │ Git 커밋                                                                            │ 0f18b48                                     │ ✅ PASS │
└──────┴────────────────────────────────────────────────────────────────────────────────────┴─────────────────────────────────────────────┴─────────┘
18/18 항목 전체 통과. 스키마 정렬 정상 완료.
```
