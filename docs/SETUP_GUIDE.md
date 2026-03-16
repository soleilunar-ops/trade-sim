# 무역 실무 시뮬레이터 — 셋업 가이드

> 처음부터 프로젝트를 설정하거나, DB를 초기화한 후 시드 데이터를 넣는 절차.

---

## 1. 사전 요구사항

| 항목 | 버전 |
|---|---|
| Docker & Docker Compose | 20.x+ / v2+ |
| Git | 2.x+ |
| (선택) Node.js | 18+ — 로컬 프론트엔드 개발 시 |
| (선택) Python | 3.12+ — 로컬 백엔드 개발 시 |

---

## 2. 프로젝트 클론 및 환경변수

```bash
git clone <repository-url>
cd trade-sim
```

`.env` 파일이 루트에 있어야 함 (이미 포함됨). 주요 설정:

| 변수 | 기본값 | 비고 |
|---|---|---|
| POSTGRES_USER | trade_sim | |
| POSTGRES_PASSWORD | trade_sim_dev_2024 | 프로덕션에서 변경 필요 |
| POSTGRES_DB | trade_sim_db | |
| DATABASE_URL | postgresql+asyncpg://trade_sim:...@db:5432/trade_sim_db | Docker 내부 |
| JWT_SECRET_KEY | dev-secret-key-... | 프로덕션에서 변경 필요 |
| BACKEND_URL | http://localhost:8000 | |
| FRONTEND_URL | http://localhost:3000 | |

---

## 3. Docker 컨테이너 기동

```bash
docker-compose up -d --build
```

3개 컨테이너가 실행됨:

| 컨테이너 | 포트 (호스트:내부) | 비고 |
|---|---|---|
| trade_sim_db | 5433:5432 | PostgreSQL 16-alpine |
| trade_sim_backend | 8001:8000 | FastAPI + uvicorn (reload) |
| trade_sim_frontend | 3000:3000 | Next.js 14 dev server |

컨테이너 상태 확인:
```bash
docker ps
docker logs trade_sim_backend
docker logs trade_sim_frontend
```

> 백엔드 시작 시 `init_db()`가 자동으로 `Base.metadata.create_all`을 실행하여 19개 테이블을 생성함.
> Alembic 마이그레이션은 별도로 실행하지 않아도 됨 (개발 환경).

---

## 4. 시드 스크립트 실행 순서

> **중요**: 반드시 아래 순서대로 실행. 각 스크립트는 이전 단계의 데이터에 의존함.

### 4-1. 기초 데이터 (Phase 1~2)

```bash
docker-compose exec backend python -m scripts.seed
```

**생성 데이터**: 44개 tasks + 5개 chains + chain_tasks 매핑 + report_templates

이 스크립트는 모든 후속 시드의 **전제 조건**. tasks 테이블의 `id`가 FK로 참조됨.

---

### 4-2. 수출 체인2+3 필드/레이아웃 (Phase 3)

```bash
docker-compose exec backend python -m scripts.seed_phase3
```

**생성 데이터**:
- task_fields (9개 태스크: CI, PL, SI, CLP, BL, SHIP_NOTICE, HS, EX_REQ, EX_DEC)
- task_data_flows (체인2 내부 + 체인3 내부 + 체인2→체인3 간)
- task_layouts (9개 태스크 데스크톱+모바일)

---

### 4-3. 수출 체인1+4+5 필드/레이아웃 (Phase 4)

```bash
docker-compose exec backend python -m scripts.seed_phase4
```

**생성 데이터**:
- task_fields (12개 태스크: MARKET, BUYER, PI, CONTRACT, ORDER, PSR, OC, CO, DOC_SET, PAYMENT, DRAWBACK, EMAIL)
- task_data_flows (체인1→체인2, 체인4, 체인5 내부 및 간)
- task_layouts (12개 태스크 데스크톱+모바일)

---

### 4-4. 시나리오 시드 (Phase 3~4, 태스크별)

> 시나리오 스크립트는 해당 태스크의 task_fields가 존재해야 함.
> 각 스크립트는 독립 실행 가능하나, 아래 순서가 체인 흐름에 부합.

#### 수출 체인2 시나리오 (6개)
```bash
docker-compose exec backend python -m scripts.seed_ci_scenarios
docker-compose exec backend python -m scripts.seed_pl_scenarios
docker-compose exec backend python -m scripts.seed_si_scenarios
docker-compose exec backend python -m scripts.seed_clp_scenarios
docker-compose exec backend python -m scripts.seed_bl_scenarios
docker-compose exec backend python -m scripts.seed_ship_notice_scenarios
```

#### 수출 체인3 시나리오 (3개)
```bash
docker-compose exec backend python -m scripts.seed_hs_scenarios
docker-compose exec backend python -m scripts.seed_ex_req_scenarios
docker-compose exec backend python -m scripts.seed_ex_dec_scenarios
```

#### 수출 체인1 시나리오 (5개)
```bash
docker-compose exec backend python -m scripts.seed_market_scenarios
docker-compose exec backend python -m scripts.seed_buyer_scenarios
docker-compose exec backend python -m scripts.seed_pi_scenarios
docker-compose exec backend python -m scripts.seed_contract_scenarios
docker-compose exec backend python -m scripts.seed_order_scenarios
```

#### 수출 체인4+5 시나리오 (7개)
```bash
docker-compose exec backend python -m scripts.seed_psr_scenarios
docker-compose exec backend python -m scripts.seed_oc_scenarios
docker-compose exec backend python -m scripts.seed_co_scenarios
docker-compose exec backend python -m scripts.seed_docset_scenarios
docker-compose exec backend python -m scripts.seed_payment_scenarios
docker-compose exec backend python -m scripts.seed_drawback_scenarios
docker-compose exec backend python -m scripts.seed_email_scenarios
```

---

### 4-5. 전체 한 번에 실행 (편의용)

```bash
# 기초 → Phase 3 → Phase 4 → 시나리오 순서
docker-compose exec backend bash -c "
  python -m scripts.seed &&
  python -m scripts.seed_phase3 &&
  python -m scripts.seed_phase4 &&
  python -m scripts.seed_ci_scenarios &&
  python -m scripts.seed_pl_scenarios &&
  python -m scripts.seed_si_scenarios &&
  python -m scripts.seed_clp_scenarios &&
  python -m scripts.seed_bl_scenarios &&
  python -m scripts.seed_ship_notice_scenarios &&
  python -m scripts.seed_hs_scenarios &&
  python -m scripts.seed_ex_req_scenarios &&
  python -m scripts.seed_ex_dec_scenarios &&
  python -m scripts.seed_market_scenarios &&
  python -m scripts.seed_buyer_scenarios &&
  python -m scripts.seed_pi_scenarios &&
  python -m scripts.seed_contract_scenarios &&
  python -m scripts.seed_order_scenarios &&
  python -m scripts.seed_psr_scenarios &&
  python -m scripts.seed_oc_scenarios &&
  python -m scripts.seed_co_scenarios &&
  python -m scripts.seed_docset_scenarios &&
  python -m scripts.seed_payment_scenarios &&
  python -m scripts.seed_drawback_scenarios &&
  python -m scripts.seed_email_scenarios
"
```

---

## 5. 시드 결과 검증

```bash
# DB 직접 확인
docker exec trade_sim_db psql -U trade_sim -d trade_sim_db -c "
  SELECT 'tasks' as tbl, COUNT(*) FROM tasks
  UNION ALL SELECT 'scenarios', COUNT(*) FROM scenarios
  UNION ALL SELECT 'task_fields', COUNT(*) FROM task_fields
  UNION ALL SELECT 'task_layouts', COUNT(*) FROM task_layouts
  UNION ALL SELECT 'task_guide_texts', COUNT(*) FROM task_guide_texts
  UNION ALL SELECT 'task_field_mappings', COUNT(*) FROM task_field_mappings
  UNION ALL SELECT 'task_data_flows', COUNT(*) FROM task_data_flows;
"
```

**기대 결과** (Phase 4 완료 후):

| 테이블 | 예상 행 수 |
|---|---|
| tasks | 44 |
| scenarios | 114 |
| task_fields | 228 |
| task_layouts | 21 |
| task_guide_texts | 684 |
| task_field_mappings | 71 |
| task_data_flows | 24 |

```bash
# API 확인
curl -s http://localhost:8001/api/tasks/ | python3 -c "import sys,json; print(f'Tasks: {len(json.load(sys.stdin))}')"
curl -s http://localhost:8001/api/scenarios/CI_001 | python3 -c "import sys,json; print(f'CI_001 scenarios: {len(json.load(sys.stdin))}')"
curl -s http://localhost:8001/api/tasks/CI_001/layout | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'CI_001 layout: {bool(d.get(\"layout_desktop\"))}')"
```

---

## 6. 검증 스크립트

```bash
# 시나리오 유효성 검증
docker-compose exec backend python -m scripts.validate_scenario

# 체인 통합 테스트 (수출 체인2→3 데이터 흐름)
docker-compose exec backend python -m scripts.test_chain_integration

# Phase 4 통합 테스트
docker-compose exec backend python -m scripts.test_phase4_integration
```

---

## 7. DB 초기화 (완전 리셋)

```bash
# 볼륨 포함 삭제 후 재시작
docker-compose down -v
docker-compose up -d --build

# 서버 시작 후 시드 재실행 (4단계부터)
```

> `-v` 옵션은 postgres_data 볼륨을 삭제하므로 모든 데이터가 사라짐.

---

## 8. 시드 스크립트 작성 규칙 (Phase 5+ 참고)

### 각 시드 스크립트의 구조
```python
"""Step X.X: TASK_ID 시드 — N 시나리오 + M 가이드텍스트 + K 필드매핑.
실행: docker-compose exec backend python -m scripts.seed_xxx_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.xxx import XxxModel

# 데이터 정의 (상수)
FIELDS = [...]
SCENARIOS = [...]
GUIDE_TEXTS = [...]

async def seed():
    async with async_session() as session:
        # 기존 데이터 삭제 (멱등성)
        await session.execute(delete(Model).where(Model.task_id == "TASK_ID"))
        # 새 데이터 삽입
        session.add_all([Model(**d) for d in DATA])
        await session.commit()

if __name__ == "__main__":
    asyncio.run(seed())
```

### 필수 포함 데이터
| 항목 | 테이블 | 비고 |
|---|---|---|
| 필드 정의 | task_fields | field_key, field_type, section, validation_rule |
| 레이아웃 | task_layouts | layout_desktop (2-col), layout_mobile (tabs) |
| 시나리오 | scenarios | tier/career_level 매칭, answer_keys 포함 |
| 가이드 텍스트 | task_guide_texts | 필드당 3레벨 (Lv1/Lv2/Lv3) |
| 필드 매핑 | task_field_mappings | 이전 태스크 → 현재 태스크 필드 매핑 |
| 데이터 흐름 | task_data_flows | 태스크 간 trade_data 전달 |

### 시나리오 데이터 규칙
- `answer_keys`: 서버용 정답 (프론트에 노출 금지)
- `reference_docs`: DocViewerPanel에 표시할 참조문서
- `task_specific_data`: 태스크 고유 데이터 (CalcPanel 설정, 이벤트 등)
- `feedbacks`: 등급별 피드백 메시지 (A/B/C/D)

---

## 9. 포트 충돌 해결

| 포트 | 서비스 | 충돌 시 |
|---|---|---|
| 5433 | PostgreSQL | `.env`의 포트 또는 `docker-compose.yml` 수정 |
| 8001 | Backend API | `docker-compose.yml`의 `8001:8000` 수정 |
| 3000 | Frontend | `docker-compose.yml`의 `3000:3000` 수정 |

```bash
# 포트 사용 확인
lsof -i :5433
lsof -i :8001
lsof -i :3000
```
