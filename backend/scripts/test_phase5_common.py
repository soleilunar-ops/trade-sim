"""Phase 5 공통 + 심화 모듈 통합 테스트.

환율관리 (T34~T36): FX_EXPOSURE_001, FX_HEDGE_001, FX_REPORT_001
이슈대응 (T37~T38): CLAIM_001, OV_001
보고서   (T39~T41): EXHIBIT_001, PERF_001, DORMANT_001
심화     (T42~T44): AEO_001, AMEND_DEC_001, BIZ_PLAN_001

실행: docker-compose exec backend python -m scripts.test_phase5_common
"""
import asyncio
import sys
from app.database import async_session
from sqlalchemy import text, select


all_pass = True
failures = []


def check(label: str, condition: bool, detail: str = ""):
    global all_pass
    if condition:
        print(f"  [PASS] {label}" + (f" — {detail}" if detail else ""))
    else:
        all_pass = False
        msg = f"{label}" + (f" — {detail}" if detail else "")
        failures.append(msg)
        print(f"  [FAIL] {label}" + (f" — {detail}" if detail else ""))


async def main():
    async with async_session() as db:

        # ============================================================
        # 1. 환율관리 (T34~T36)
        # ============================================================
        print("=" * 60)
        print("1. 환율관리 (T34~T36)")
        print("=" * 60)

        # --- FX_EXPOSURE_001: 3 scenarios, fields include calc fields ---
        r = await db.execute(
            text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'FX_EXPOSURE_001'")
        )
        fx_exp_count = r.scalar()
        check("FX_EXPOSURE_001 scenario count", fx_exp_count == 3,
              f"expected 3, got {fx_exp_count}")

        r = await db.execute(
            text("SELECT field_key, field_type FROM task_fields WHERE task_id = 'FX_EXPOSURE_001' ORDER BY field_order")
        )
        fx_exp_fields = r.fetchall()
        fx_exp_keys = [f[0] for f in fx_exp_fields]
        fx_exp_types = {f[0]: f[1] for f in fx_exp_fields}
        # calc-related fields: exposure_gain_loss, hedged_amount, unhedged_amount
        calc_like = ["exposure_gain_loss", "hedged_amount", "unhedged_amount"]
        for ck in calc_like:
            check(f"FX_EXPOSURE_001 field '{ck}' exists", ck in fx_exp_keys)
        check("FX_EXPOSURE_001 total fields", len(fx_exp_fields) >= 10,
              f"got {len(fx_exp_fields)}")

        # --- FX_HEDGE_001: 3 scenarios ---
        r = await db.execute(
            text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'FX_HEDGE_001'")
        )
        fx_hedge_count = r.scalar()
        check("FX_HEDGE_001 scenario count", fx_hedge_count == 3,
              f"expected 3, got {fx_hedge_count}")

        # --- FX_REPORT_001: 1 scenario ---
        r = await db.execute(
            text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'FX_REPORT_001'")
        )
        fx_report_count = r.scalar()
        check("FX_REPORT_001 scenario count", fx_report_count == 1,
              f"expected 1, got {fx_report_count}")

        # ============================================================
        # 2. 이슈대응 (T37~T38)
        # ============================================================
        print("\n" + "=" * 60)
        print("2. 이슈대응 (T37~T38)")
        print("=" * 60)

        # --- CLAIM_001: 6 scenarios (3 types x 2 roles) ---
        r = await db.execute(
            text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'CLAIM_001'")
        )
        claim_count = r.scalar()
        check("CLAIM_001 scenario count", claim_count == 6,
              f"expected 6, got {claim_count}")

        # Verify all 6 load (have answer_keys)
        r = await db.execute(
            text("SELECT scenario_name, answer_keys FROM scenarios WHERE task_id = 'CLAIM_001'")
        )
        claim_rows = r.fetchall()
        claim_all_load = all(row[1] is not None for row in claim_rows)
        check("CLAIM_001 all scenarios have answer_keys", claim_all_load,
              f"{sum(1 for row in claim_rows if row[1] is not None)}/6 have answer_keys")

        # --- OV_001: 2 scenarios, 4 field_mappings ---
        r = await db.execute(
            text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'OV_001'")
        )
        ov_count = r.scalar()
        check("OV_001 scenario count", ov_count == 2,
              f"expected 2, got {ov_count}")

        r = await db.execute(
            text("SELECT COUNT(*) FROM task_field_mappings WHERE task_id = 'OV_001'")
        )
        ov_mappings = r.scalar()
        check("OV_001 field_mappings count", ov_mappings == 4,
              f"expected 4, got {ov_mappings}")

        # ============================================================
        # 3. 보고서 (T39~T41)
        # ============================================================
        print("\n" + "=" * 60)
        print("3. 보고서 (T39~T41)")
        print("=" * 60)

        # --- EXHIBIT_001: 3 scenarios ---
        r = await db.execute(
            text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'EXHIBIT_001'")
        )
        exhibit_count = r.scalar()
        check("EXHIBIT_001 scenario count", exhibit_count == 3,
              f"expected 3, got {exhibit_count}")

        # --- PERF_001: 6 scenarios ---
        r = await db.execute(
            text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'PERF_001'")
        )
        perf_count = r.scalar()
        check("PERF_001 scenario count", perf_count == 6,
              f"expected 6, got {perf_count}")

        # --- PERF_001: 3 career-level layouts (staff/senior/manager) ---
        r = await db.execute(
            text("SELECT career_level FROM task_layouts WHERE task_id = 'PERF_001' ORDER BY career_level")
        )
        perf_layouts = [row[0] for row in r.fetchall()]
        check("PERF_001 layout count", len(perf_layouts) == 3,
              f"expected 3, got {len(perf_layouts)}")
        for cl in ["manager", "senior", "staff"]:
            check(f"PERF_001 layout career_level='{cl}'", cl in perf_layouts,
                  f"found: {perf_layouts}")

        # --- DORMANT_001: 1 scenario ---
        r = await db.execute(
            text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'DORMANT_001'")
        )
        dormant_count = r.scalar()
        check("DORMANT_001 scenario count", dormant_count == 1,
              f"expected 1, got {dormant_count}")

        # ============================================================
        # 4. 심화 (T42~T44)
        # ============================================================
        print("\n" + "=" * 60)
        print("4. 심화 (T42~T44)")
        print("=" * 60)

        # --- AEO_001: 1 scenario, 20 select-type fields ---
        r = await db.execute(
            text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'AEO_001'")
        )
        aeo_count = r.scalar()
        check("AEO_001 scenario count", aeo_count == 1,
              f"expected 1, got {aeo_count}")

        r = await db.execute(
            text("SELECT COUNT(*) FROM task_fields WHERE task_id = 'AEO_001' AND field_type = 'select'")
        )
        aeo_select_count = r.scalar()
        check("AEO_001 select-type fields", aeo_select_count == 20,
              f"expected 20, got {aeo_select_count}")

        # --- AMEND_DEC_001: 2 scenarios, calculated fields exist ---
        r = await db.execute(
            text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'AMEND_DEC_001'")
        )
        amend_count = r.scalar()
        check("AMEND_DEC_001 scenario count", amend_count == 2,
              f"expected 2, got {amend_count}")

        r = await db.execute(
            text("SELECT COUNT(*) FROM task_fields WHERE task_id = 'AMEND_DEC_001' AND field_type = 'calculated'")
        )
        amend_calc_count = r.scalar()
        check("AMEND_DEC_001 calculated fields exist", amend_calc_count > 0,
              f"got {amend_calc_count} calculated fields")

        # --- BIZ_PLAN_001: 2 scenarios, manager-only ---
        r = await db.execute(
            text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'BIZ_PLAN_001'")
        )
        biz_count = r.scalar()
        check("BIZ_PLAN_001 scenario count", biz_count == 2,
              f"expected 2, got {biz_count}")

        r = await db.execute(
            text("SELECT DISTINCT career_level FROM scenarios WHERE task_id = 'BIZ_PLAN_001'")
        )
        biz_careers = [row[0] for row in r.fetchall()]
        check("BIZ_PLAN_001 manager-only", biz_careers == ["manager"],
              f"expected ['manager'], got {biz_careers}")

        # ============================================================
        # 5. Career-level layout verification for PERF_001
        # ============================================================
        print("\n" + "=" * 60)
        print("5. PERF_001 career-level layout 상세")
        print("=" * 60)

        r = await db.execute(
            text("""
                SELECT career_level, layout_desktop, layout_mobile
                FROM task_layouts
                WHERE task_id = 'PERF_001'
                ORDER BY career_level
            """)
        )
        perf_layout_rows = r.fetchall()
        check("PERF_001 layout records", len(perf_layout_rows) == 3,
              f"expected 3, got {len(perf_layout_rows)}")

        expected_careers = {"manager", "senior", "staff"}
        actual_careers = {row[0] for row in perf_layout_rows}
        check("PERF_001 career levels match",
              actual_careers == expected_careers,
              f"expected {sorted(expected_careers)}, got {sorted(actual_careers)}")

        for row in perf_layout_rows:
            cl, desktop, mobile = row
            has_desktop = desktop is not None and isinstance(desktop, dict) and len(desktop) > 0
            has_mobile = mobile is not None and isinstance(mobile, dict) and len(mobile) > 0
            check(f"PERF_001 layout[{cl}] has desktop", has_desktop)
            check(f"PERF_001 layout[{cl}] has mobile", has_mobile)

        # ============================================================
        # 6. Full scenario validator
        # ============================================================
        print("\n" + "=" * 60)
        print("6. 전체 시나리오 카운트")
        print("=" * 60)

        r = await db.execute(text("SELECT COUNT(*) FROM scenarios"))
        total_scenarios = r.scalar()
        # Phase 5 expects ~177 total scenarios
        check("Total scenario count", total_scenarios >= 170,
              f"expected ~177, got {total_scenarios}")

        # Per-task breakdown
        r = await db.execute(
            text("""
                SELECT task_id, COUNT(*) as cnt
                FROM scenarios
                GROUP BY task_id
                ORDER BY task_id
            """)
        )
        task_counts = r.fetchall()
        print(f"\n  Scenario breakdown ({total_scenarios} total):")
        for row in task_counts:
            print(f"    {row[0]:20s}: {row[1]} scenarios")

        # Task / Field / Layout / Guide / Mapping stats
        r = await db.execute(text("SELECT COUNT(*) FROM tasks"))
        total_tasks = r.scalar()
        r = await db.execute(text("SELECT COUNT(*) FROM task_fields"))
        total_fields = r.scalar()
        r = await db.execute(text("SELECT COUNT(*) FROM task_layouts"))
        total_layouts = r.scalar()
        r = await db.execute(text("SELECT COUNT(DISTINCT field_key || task_id) FROM task_guide_texts"))
        total_guides = r.scalar()
        r = await db.execute(text("SELECT COUNT(*) FROM task_field_mappings"))
        total_mappings = r.scalar()

        print(f"\n  Tasks:          {total_tasks}")
        print(f"  Task fields:    {total_fields}")
        print(f"  Task layouts:   {total_layouts}")
        print(f"  Guide texts:    {total_guides}")
        print(f"  Field mappings: {total_mappings}")
        print(f"  Scenarios:      {total_scenarios}")

        # ============================================================
        # Summary
        # ============================================================
        print("\n" + "=" * 60)
        if all_pass:
            print("RESULT: ALL CHECKS PASSED — Phase 5 Common + Advanced OK!")
        else:
            print(f"RESULT: {len(failures)} FAILURE(S):")
            for f in failures:
                print(f"  - {f}")
        print("=" * 60)

    if not all_pass:
        sys.exit(1)


asyncio.run(main())
