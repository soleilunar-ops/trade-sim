"""수출/수입/공통 전체 관통 테스트.

Step 6.13: 44개 태스크 크로스 체인 관통 테스트.
- 수출: 체인1→2→3→4→5 (21개 태스크)
- 수입: 체인A→B→C→D (12개 태스크)
- 공통/심화: 11개 태스크

실행: docker-compose exec backend python -m scripts.test_full_flow
"""
import asyncio
import logging
import os
import sys

# SQL 로깅 억제
logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
logging.getLogger("sqlalchemy").setLevel(logging.WARNING)
os.environ["APP_ENV"] = "test"  # echo=False

from sqlalchemy import select, text
from app.database import async_session as AsyncSessionFactory
from app.models.scenario import Scenario
from app.models.user import User
from app.models.user_profile import UserProfile
from app.models.task_field import TaskField
from app.models.trade_session import TradeSession
from app.services.evaluation_engine import EvaluationEngine
from app.services.feedback_generator import FeedbackGenerator
from app.services.trade_data_manager import TradeDataManager, _TASK_KEY_MAP


# ──────────────────────────────────────
# 체인 정의
# ──────────────────────────────────────

EXPORT_CHAIN1 = ["MARKET_001", "BUYER_001", "PI_001", "CONTRACT_001", "ORDER_001"]
EXPORT_CHAIN2 = ["CI_001", "PL_001", "SI_001", "CLP_001", "BL_001", "SHIP_NOTICE_001"]
EXPORT_CHAIN3 = ["HS_001", "EX_REQ_001", "EX_DEC_001"]
EXPORT_CHAIN4 = ["PSR_001", "OC_001", "CO_001"]
EXPORT_CHAIN5 = ["DOC_SET_001", "PAYMENT_001", "DRAWBACK_001"]
EXPORT_ALL = EXPORT_CHAIN1 + EXPORT_CHAIN2 + EXPORT_CHAIN3 + EXPORT_CHAIN4 + EXPORT_CHAIN5

IMPORT_CHAIN_A = ["IM_CONTRACT_001", "LC_001", "PURCHASE_CERT_001"]
IMPORT_CHAIN_B = ["IM_REQ_001", "IM_DEC_001", "BONDED_001"]
IMPORT_CHAIN_C = ["CARGO_TRACK_001", "DO_001", "DEMURRAGE_001", "INSPECT_001"]
IMPORT_CHAIN_D = ["IM_ACCT_001", "IM_COST_001"]
IMPORT_ALL = IMPORT_CHAIN_A + IMPORT_CHAIN_B + IMPORT_CHAIN_C + IMPORT_CHAIN_D

COMMON_TASKS = [
    "FX_EXPOSURE_001", "FX_HEDGE_001", "FX_REPORT_001",  # 환율관리
    "CLAIM_001", "OV_001",                                 # 이슈대응
    "EXHIBIT_001", "PERF_001", "DORMANT_001",             # 보고서
    "AEO_001", "AMEND_DEC_001", "BIZ_PLAN_001",          # 심화
]


# ──────────────────────────────────────
# 헬퍼 함수
# ──────────────────────────────────────

async def get_scenario_with_answer(db, task_id: str, tier: str = "ncs", career_level: str = "staff"):
    """시나리오 조회 (answer_keys 포함 — 서버 내부 전용)."""
    query = select(Scenario).where(
        Scenario.task_id == task_id,
        Scenario.tier == tier,
        Scenario.career_level == career_level,
    )
    result = await db.execute(query)
    scenario = result.scalars().first()
    if not scenario:
        # 정확한 매칭 실패 시 tier만으로 재시도
        query = select(Scenario).where(
            Scenario.task_id == task_id,
            Scenario.tier == tier,
        )
        result = await db.execute(query)
        scenario = result.scalars().first()
    if not scenario:
        # 아무거나
        query = select(Scenario).where(Scenario.task_id == task_id)
        result = await db.execute(query)
        scenario = result.scalars().first()
    return scenario


async def evaluate_task(db, task_id: str, scenario, submitted_data: dict):
    """태스크 채점 (서비스 직접 호출)."""
    result = await db.execute(
        select(TaskField).where(TaskField.task_id == task_id)
    )
    task_fields = result.scalars().all()

    auto_result = await EvaluationEngine.auto_validate(submitted_data, task_fields)
    answer_keys = scenario.answer_keys or {}
    rule_result = await EvaluationEngine.rule_evaluate(submitted_data, answer_keys, task_fields)
    grade_result = await EvaluationEngine.calc_grade(auto_result, rule_result)

    return {
        "grade": grade_result["grade"],
        "total_score": grade_result["total_score"],
        "overrides": grade_result["overrides_applied"],
        "auto_valid": auto_result["valid"],
        "auto_errors": auto_result["error_count"],
    }


# ──────────────────────────────────────
# 수출 전체 관통
# ──────────────────────────────────────

async def test_export_full_flow(db):
    """수출 21개 태스크 순차 실행 (NCS × 사원)."""
    print("\n=== 수출 전체 관통 테스트 ===")
    passed = 0
    failed = 0

    for task_id in EXPORT_ALL:
        scenario = await get_scenario_with_answer(db, task_id)
        if not scenario:
            print(f"  ⚠ {task_id}: 시나리오 없음 — SKIP")
            continue

        answer_keys = scenario.answer_keys or {}
        result = await evaluate_task(db, task_id, scenario, answer_keys)

        grade = result["grade"]
        score = result["total_score"]
        symbol = "✅" if grade in ("A", "B") else "❌"
        print(f"  {symbol} {task_id}: {grade}/{score}")

        if grade in ("A", "B"):
            passed += 1
        else:
            failed += 1
            print(f"     overrides: {result['overrides']}, auto_errors: {result['auto_errors']}")

    print(f"\n수출 결과: {passed} PASS / {failed} FAIL (총 {passed + failed})")

    # trade_data 키 확인
    expected_keys = ["pi", "contract", "ci", "pl", "bl"]
    for key in expected_keys:
        mapped_tasks = [tid for tid, k in _TASK_KEY_MAP.items() if k == key]
        if mapped_tasks:
            print(f"  ✓ trade_data.{key} → {mapped_tasks[0]}")

    return failed == 0


# ──────────────────────────────────────
# 수입 전체 관통
# ──────────────────────────────────────

async def test_import_full_flow(db):
    """수입 12개 태스크 순차 실행 (NCS × 사원)."""
    print("\n=== 수입 전체 관통 테스트 ===")
    passed = 0
    failed = 0

    for task_id in IMPORT_ALL:
        scenario = await get_scenario_with_answer(db, task_id)
        if not scenario:
            print(f"  ⚠ {task_id}: 시나리오 없음 — SKIP")
            continue

        answer_keys = scenario.answer_keys or {}
        result = await evaluate_task(db, task_id, scenario, answer_keys)

        grade = result["grade"]
        score = result["total_score"]
        symbol = "✅" if grade in ("A", "B") else "❌"
        print(f"  {symbol} {task_id}: {grade}/{score}")

        if grade in ("A", "B"):
            passed += 1
        else:
            failed += 1
            print(f"     overrides: {result['overrides']}, auto_errors: {result['auto_errors']}")

    print(f"\n수입 결과: {passed} PASS / {failed} FAIL (총 {passed + failed})")
    return failed == 0


# ──────────────────────────────────────
# 공통/심화 테스트
# ──────────────────────────────────────

async def test_common_tasks(db):
    """공통 11개 태스크 독립 실행."""
    print("\n=== 공통/심화 테스트 ===")
    passed = 0
    failed = 0

    for task_id in COMMON_TASKS:
        # 공통 태스크는 tier/career 다양 — 가용 시나리오 사용
        scenario = await get_scenario_with_answer(db, task_id)
        if not scenario:
            print(f"  ⚠ {task_id}: 시나리오 없음 — SKIP")
            continue

        answer_keys = scenario.answer_keys or {}
        result = await evaluate_task(db, task_id, scenario, answer_keys)

        grade = result["grade"]
        score = result["total_score"]
        symbol = "✅" if grade in ("A", "B") else "❌"
        print(f"  {symbol} {task_id}: {grade}/{score}")

        if grade in ("A", "B"):
            passed += 1
        else:
            failed += 1
            print(f"     overrides: {result['overrides']}, auto_errors: {result['auto_errors']}")

    print(f"\n공통 결과: {passed} PASS / {failed} FAIL (총 {passed + failed})")
    return failed == 0


# ──────────────────────────────────────
# EMAIL_001 (20 sub_tasks)
# ──────────────────────────────────────

async def test_email_tasks(db):
    """이메일 20개 서브 태스크 테스트."""
    print("\n=== 이메일 서브 태스크 테스트 ===")
    query = select(Scenario).where(Scenario.task_id == "EMAIL_001")
    result = await db.execute(query)
    scenarios = result.scalars().all()

    passed = 0
    for s in scenarios:
        answer_keys = s.answer_keys or {}
        if not answer_keys:
            passed += 1  # textarea only, no auto-scoring
            continue
        r = await evaluate_task(db, "EMAIL_001", s, answer_keys)
        if r["grade"] in ("A", "B"):
            passed += 1
        else:
            print(f"  ❌ EMAIL {s.sub_task_id}: {r['grade']}/{r['total_score']}")

    print(f"\n이메일 결과: {passed}/{len(scenarios)} PASS")
    return passed == len(scenarios)


# ──────────────────────────────────────
# 크로스 체인 데이터 플로우 검증
# ──────────────────────────────────────

async def test_cross_chain_data_flows(db):
    """크로스 체인 데이터 흐름 매핑 검증."""
    print("\n=== 크로스 체인 데이터 플로우 ===")
    from app.models.task_data_flow import TaskDataFlow
    result = await db.execute(select(TaskDataFlow))
    flows = result.scalars().all()

    print(f"  총 데이터 플로우: {len(flows)}건")
    for f in flows:
        print(f"  ✓ {f.from_task_id} → {f.to_task_id} ({f.mapping_type})")

    return len(flows) > 0


# ──────────────────────────────────────
# DB 통계
# ──────────────────────────────────────

async def test_db_stats(db):
    """DB 테이블 통계."""
    print("\n=== DB 통계 ===")
    tables = {
        "tasks": "tasks",
        "chains": "chains",
        "scenarios": "scenarios",
        "task_fields": "task_fields",
        "task_layouts": "task_layouts",
        "task_data_flows": "task_data_flows",
        "task_guide_texts": "task_guide_texts",
    }
    for name, table in tables.items():
        result = await db.execute(text(f"SELECT count(*) FROM {table}"))
        count = result.scalar()
        print(f"  {name}: {count}")
    return True


# ──────────────────────────────────────
# 메인
# ──────────────────────────────────────

async def main():
    print("=" * 60)
    print(" 수출/수입 전체 관통 테스트 — Step 6.13")
    print("=" * 60)

    async with AsyncSessionFactory() as db:
        results = []

        results.append(("DB 통계", await test_db_stats(db)))
        results.append(("수출 관통 (21태스크)", await test_export_full_flow(db)))
        results.append(("수입 관통 (12태스크)", await test_import_full_flow(db)))
        results.append(("공통/심화 (11태스크)", await test_common_tasks(db)))
        results.append(("이메일 (20서브태스크)", await test_email_tasks(db)))
        results.append(("크로스체인 플로우", await test_cross_chain_data_flows(db)))

        print("\n" + "=" * 60)
        print(" 최종 결과")
        print("=" * 60)
        all_pass = True
        for name, ok in results:
            symbol = "✅" if ok else "❌"
            print(f"  {symbol} {name}")
            if not ok:
                all_pass = False

        if all_pass:
            print("\n🎉 전체 관통 테스트 ALL PASS")
        else:
            print("\n⚠ 일부 테스트 실패")
            sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
