"""시나리오 answer_keys 계산 필드 역검증.

Step 6.14: calculated 필드의 값이 수식과 일치하는지 확인.
실행: docker-compose exec backend python -m scripts.verify_calculations
"""
import asyncio
import logging
import math
import os
import sys

logging.getLogger("sqlalchemy").setLevel(logging.WARNING)
os.environ["APP_ENV"] = "test"

from sqlalchemy import select
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_field import TaskField


async def verify_calculated_fields():
    """calculated 타입 필드의 answer_keys 값 검증."""
    print("=" * 60)
    print(" 계산 필드 역검증 — Step 6.14")
    print("=" * 60)

    async with async_session() as db:
        # 1. calculated 필드가 있는 태스크 조회
        result = await db.execute(
            select(TaskField.task_id, TaskField.field_key, TaskField.calculation)
            .where(TaskField.field_type == "calculated")
            .order_by(TaskField.task_id)
        )
        calc_fields = result.all()
        print(f"\ncalculated 필드: {len(calc_fields)}개")

        task_calc_map: dict[str, list[tuple[str, str | None]]] = {}
        for task_id, field_key, calculation in calc_fields:
            task_calc_map.setdefault(task_id, []).append((field_key, calculation))

        # 2. 태스크별 시나리오 조회 + answer_keys 확인
        total_checked = 0
        total_errors = 0
        tasks_checked = set()

        for task_id, fields in task_calc_map.items():
            result = await db.execute(
                select(Scenario).where(Scenario.task_id == task_id)
            )
            scenarios = result.scalars().all()
            if not scenarios:
                continue

            print(f"\n--- {task_id} ({len(scenarios)} 시나리오, {len(fields)} calculated 필드) ---")
            tasks_checked.add(task_id)

            for scenario in scenarios:
                answer_keys = scenario.answer_keys or {}
                scenario_label = f"{scenario.tier}/{scenario.career_level}"

                for field_key, calculation in fields:
                    if field_key not in answer_keys:
                        continue

                    expected_value = answer_keys[field_key]
                    total_checked += 1

                    # 숫자 변환 가능 여부 확인
                    try:
                        val = float(str(expected_value).replace(",", ""))
                    except (ValueError, TypeError):
                        print(f"  ⚠ {scenario_label} {field_key}: 비숫자 값 '{expected_value}'")
                        continue

                    # 관련 입력값이 answer_keys에 있는지 확인
                    # (역검증: answer_keys 내 다른 값으로 계산 가능한 경우)
                    ok = True

                    # ── 수입신고서 (IM_DEC_001) 세액 검증 ──
                    if task_id == "IM_DEC_001":
                        if field_key == "duty_amount":
                            taxable = _get_num(answer_keys, "taxable_value_krw")
                            rate = _get_num(answer_keys, "duty_rate")
                            if taxable and rate is not None:
                                expected_duty = math.floor(taxable * rate / 100 / 10) * 10
                                if abs(expected_duty - val) > 10:
                                    print(f"  ❌ {scenario_label} duty_amount: 예상={expected_duty} 실제={val}")
                                    total_errors += 1
                                    ok = False
                        elif field_key == "vat_amount":
                            taxable = _get_num(answer_keys, "taxable_value_krw")
                            duty = _get_num(answer_keys, "duty_amount")
                            if taxable and duty is not None:
                                expected_vat = math.floor((taxable + duty) * 0.1 / 10) * 10
                                if abs(expected_vat - val) > 10:
                                    print(f"  ❌ {scenario_label} vat_amount: 예상={expected_vat} 실제={val}")
                                    total_errors += 1
                                    ok = False
                        elif field_key == "total_tax":
                            duty = _get_num(answer_keys, "duty_amount")
                            vat = _get_num(answer_keys, "vat_amount")
                            agr = _get_num(answer_keys, "agriculture_tax") or 0
                            edu = _get_num(answer_keys, "education_tax") or 0
                            if duty is not None and vat is not None:
                                expected_total = duty + vat + agr + edu
                                if abs(expected_total - val) > 10:
                                    print(f"  ❌ {scenario_label} total_tax: 예상={expected_total} 실제={val}")
                                    total_errors += 1
                                    ok = False

                    # ── Demurrage (DEMURRAGE_001) ──
                    if task_id == "DEMURRAGE_001" and field_key == "demurrage_amount":
                        free_days = _get_num(answer_keys, "free_time_days")
                        actual_days = _get_num(answer_keys, "storage_days")
                        if free_days is not None and actual_days is not None:
                            over = max(0, actual_days - free_days)
                            # 검증만: over > 0이면 demurrage > 0이어야 함
                            if over > 0 and val <= 0:
                                print(f"  ❌ {scenario_label} demurrage: 초과일수={over} but amount=0")
                                total_errors += 1
                                ok = False

                    if ok:
                        total_checked_ok = True

        print(f"\n{'=' * 60}")
        print(f" 결과: {total_checked} 필드 확인, {total_errors} 오류")
        print(f" 태스크: {sorted(tasks_checked)}")
        print(f"{'=' * 60}")

        return total_errors == 0


def _get_num(d: dict, key: str) -> float | None:
    """딕셔너리에서 숫자 추출."""
    val = d.get(key)
    if val is None:
        return None
    try:
        return float(str(val).replace(",", ""))
    except (ValueError, TypeError):
        return None


if __name__ == "__main__":
    ok = asyncio.run(verify_calculated_fields())
    if not ok:
        sys.exit(1)
