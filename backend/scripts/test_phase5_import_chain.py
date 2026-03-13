"""Phase 5: 수입 체인 A→B→C→D 통합 테스트.

Chain A: 수입계약→L/C→구매확인서 (T22~T24)
Chain B: 수입요건→수입신고→보세화물 (T25~T27)
Chain C: 화물추적→D/O→Demurrage→검수 (T28~T31)
Chain D: 수입회계→수입원가 (T32~T33)
"""
import asyncio
import sys
from app.database import async_session
from app.services.evaluation_engine import EvaluationEngine
from app.services.trade_data_manager import _TASK_KEY_MAP
from sqlalchemy import text, select


class FieldObj:
    def __init__(self, r):
        self.id = r[0]
        self.field_key = r[1]
        self.field_type = r[2]
        self.is_required = r[3]
        self.validation_rule = r[4]
        self.options = r[5]


async def count_scenarios(db, task_id):
    """태스크의 시나리오 수를 반환."""
    r = await db.execute(
        text("SELECT COUNT(*) FROM scenarios WHERE task_id = :tid"),
        {"tid": task_id},
    )
    return r.scalar()


async def score_task(db, tid):
    """태스크의 첫 시나리오로 정답 채점."""
    r = await db.execute(
        text("SELECT id, answer_keys, feedbacks FROM scenarios WHERE task_id = :tid LIMIT 1"),
        {"tid": tid},
    )
    row = r.fetchone()
    if not row:
        return "N/A", 0, {}, tid.lower(), 0, 0
    answer_keys, feedbacks = row[1], row[2]

    r = await db.execute(
        text("SELECT id, field_key, field_type, is_required, validation_rule, options FROM task_fields WHERE task_id = :tid"),
        {"tid": tid},
    )
    task_fields = [FieldObj(fr) for fr in r.fetchall()]
    submitted = dict(answer_keys) if answer_keys else {}

    auto_result = await EvaluationEngine.auto_validate(submitted, task_fields)
    rule_result = await EvaluationEngine.rule_evaluate(submitted, answer_keys, task_fields)
    grade_info = await EvaluationEngine.calc_grade(auto_result, rule_result)

    grade, score = grade_info["grade"], grade_info["total_score"]
    key = _TASK_KEY_MAP.get(tid, tid.lower())
    return grade, score, submitted, key, len(task_fields), len(submitted)


async def get_scenario_tiers(db, task_id):
    """시나리오별 tier/career_level 조합 반환."""
    r = await db.execute(
        text("SELECT scenario_name, tier, career_level FROM scenarios WHERE task_id = :tid ORDER BY scenario_name"),
        {"tid": task_id},
    )
    return r.fetchall()


async def check_data_flow(db, from_tid, to_tid):
    """두 태스크 간 data_flow 레코드 존재 여부 확인."""
    r = await db.execute(
        text(
            "SELECT id, mapping_type, field_mappings, description "
            "FROM task_data_flows "
            "WHERE from_task_id = :from_tid AND to_task_id = :to_tid"
        ),
        {"from_tid": from_tid, "to_tid": to_tid},
    )
    return r.fetchone()


async def check_fields_include(db, task_id, expected_keywords):
    """태스크 필드 중 특정 키워드를 포함하는 필드가 있는지 확인."""
    r = await db.execute(
        text("SELECT field_key FROM task_fields WHERE task_id = :tid"),
        {"tid": task_id},
    )
    field_keys = [row[0] for row in r.fetchall()]
    found = []
    for kw in expected_keywords:
        for fk in field_keys:
            if kw.lower() in fk.lower():
                found.append(fk)
                break
    return field_keys, found


async def main():
    all_pass = True
    failures = []

    def check(label, condition, detail=""):
        nonlocal all_pass
        if condition:
            print(f"  [PASS] {label}" + (f" — {detail}" if detail else ""))
        else:
            all_pass = False
            failures.append(label)
            print(f"  [FAIL] {label}" + (f" — {detail}" if detail else ""))

    async with async_session() as db:

        # ================================================================
        # Chain A: 수입계약→L/C→구매확인서 (T22~T24)
        # ================================================================
        print("=" * 70)
        print("CHAIN A: 수입계약 → L/C 개설 → 구매확인서 (T22~T24)")
        print("=" * 70)

        # --- T22: IM_CONTRACT_001 ---
        print("\n--- T22: IM_CONTRACT_001 (수입계약) ---")
        sc_count = await count_scenarios(db, "IM_CONTRACT_001")
        check("T22 scenarios exist", sc_count > 0, f"count={sc_count}")

        grade, score, submitted, key, nf, na = await score_task(db, "IM_CONTRACT_001")
        check(
            "T22 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # --- T23: LC_001 ---
        print("\n--- T23: LC_001 (L/C 개설) ---")
        sc_count_lc = await count_scenarios(db, "LC_001")
        check("T23 scenarios exist", sc_count_lc > 0, f"count={sc_count_lc}")

        grade, score, submitted, key, nf, na = await score_task(db, "LC_001")
        check(
            "T23 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # LC can reference contract data
        flow_a1 = await check_data_flow(db, "IM_CONTRACT_001", "LC_001")
        check(
            "T23 can reference contract data (IM_CONTRACT→LC flow)",
            flow_a1 is not None,
            f"mapping_type={flow_a1[1]}" if flow_a1 else "NO FLOW RECORD",
        )

        # --- T24: PURCHASE_CERT_001 ---
        print("\n--- T24: PURCHASE_CERT_001 (구매확인서) ---")
        sc_count_pc = await count_scenarios(db, "PURCHASE_CERT_001")
        check("T24 scenarios exist", sc_count_pc > 0, f"count={sc_count_pc}")

        grade, score, submitted, key, nf, na = await score_task(db, "PURCHASE_CERT_001")
        check(
            "T24 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # ================================================================
        # Chain B: 수입요건→수입신고→보세화물 (T25~T27)
        # ================================================================
        print("\n" + "=" * 70)
        print("CHAIN B: 수입요건 → 수입신고 → 보세화물 (T25~T27)")
        print("=" * 70)

        # --- T25: IM_REQ_001 ---
        print("\n--- T25: IM_REQ_001 (수입요건 확인) ---")
        sc_count_req = await count_scenarios(db, "IM_REQ_001")
        check("T25 scenarios: 3 (3업종)", sc_count_req == 3, f"count={sc_count_req}")

        tiers = await get_scenario_tiers(db, "IM_REQ_001")
        for t in tiers:
            print(f"    scenario={t[0]}, tier={t[1]}, career={t[2]}")

        grade, score, submitted, key, nf, na = await score_task(db, "IM_REQ_001")
        check(
            "T25 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # --- T26: IM_DEC_001 ---
        print("\n--- T26: IM_DEC_001 (수입신고) ---")
        sc_count_dec = await count_scenarios(db, "IM_DEC_001")
        check("T26 scenarios: 9", sc_count_dec == 9, f"count={sc_count_dec}")

        # Verify customs calculation fields
        customs_keywords = ["duty", "tax", "tariff", "vat", "customs", "rate"]
        field_keys, found_customs = await check_fields_include(db, "IM_DEC_001", customs_keywords)
        check(
            "T26 fields include customs calculations",
            len(found_customs) > 0,
            f"found={found_customs} (total fields={len(field_keys)})",
        )

        grade, score, submitted, key, nf, na = await score_task(db, "IM_DEC_001")
        check(
            "T26 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # --- T27: BONDED_001 ---
        print("\n--- T27: BONDED_001 (보세화물) ---")
        sc_count_bond = await count_scenarios(db, "BONDED_001")
        check("T27 scenarios: 1", sc_count_bond == 1, f"count={sc_count_bond}")

        grade, score, submitted, key, nf, na = await score_task(db, "BONDED_001")
        check(
            "T27 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # ================================================================
        # Chain C: 화물추적→D/O→Demurrage→검수 (T28~T31)
        # ================================================================
        print("\n" + "=" * 70)
        print("CHAIN C: 화물추적 → D/O → Demurrage → 검수 (T28~T31)")
        print("=" * 70)

        # --- T28: CARGO_TRACK_001 ---
        print("\n--- T28: CARGO_TRACK_001 (화물추적) ---")
        sc_count_cargo = await count_scenarios(db, "CARGO_TRACK_001")
        check("T28 scenarios: 2", sc_count_cargo == 2, f"count={sc_count_cargo}")

        grade, score, submitted, key, nf, na = await score_task(db, "CARGO_TRACK_001")
        check(
            "T28 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # --- T29: DO_001 ---
        print("\n--- T29: DO_001 (D/O 교환) ---")
        sc_count_do = await count_scenarios(db, "DO_001")
        check("T29 scenarios: 2", sc_count_do == 2, f"count={sc_count_do}")

        flow_c1 = await check_data_flow(db, "CARGO_TRACK_001", "DO_001")
        check(
            "T29 data flow FROM CARGO_TRACK_001",
            flow_c1 is not None,
            f"mapping_type={flow_c1[1]}" if flow_c1 else "NO FLOW RECORD",
        )

        grade, score, submitted, key, nf, na = await score_task(db, "DO_001")
        check(
            "T29 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # --- T30: DEMURRAGE_001 ---
        print("\n--- T30: DEMURRAGE_001 (Demurrage) ---")
        sc_count_dem = await count_scenarios(db, "DEMURRAGE_001")
        check("T30 scenarios: 2", sc_count_dem == 2, f"count={sc_count_dem}")

        grade, score, submitted, key, nf, na = await score_task(db, "DEMURRAGE_001")
        check(
            "T30 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # --- T31: INSPECT_001 ---
        print("\n--- T31: INSPECT_001 (검수) ---")
        sc_count_ins = await count_scenarios(db, "INSPECT_001")
        check("T31 scenarios: 2", sc_count_ins == 2, f"count={sc_count_ins}")

        grade, score, submitted, key, nf, na = await score_task(db, "INSPECT_001")
        check(
            "T31 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # ================================================================
        # Chain D: 수입회계→수입원가 (T32~T33)
        # ================================================================
        print("\n" + "=" * 70)
        print("CHAIN D: 수입회계 → 수입원가 (T32~T33)")
        print("=" * 70)

        # --- T32: IM_ACCT_001 ---
        print("\n--- T32: IM_ACCT_001 (수입회계) ---")
        sc_count_acct = await count_scenarios(db, "IM_ACCT_001")
        check("T32 scenarios: 2", sc_count_acct == 2, f"count={sc_count_acct}")

        flow_d1 = await check_data_flow(db, "IM_DEC_001", "IM_ACCT_001")
        check(
            "T32 data flow FROM IM_DEC_001",
            flow_d1 is not None,
            f"mapping_type={flow_d1[1]}" if flow_d1 else "NO FLOW RECORD",
        )

        grade, score, submitted, key, nf, na = await score_task(db, "IM_ACCT_001")
        check(
            "T32 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # --- T33: IM_COST_001 ---
        print("\n--- T33: IM_COST_001 (수입원가) ---")
        sc_count_cost = await count_scenarios(db, "IM_COST_001")
        check("T33 scenarios: 2", sc_count_cost == 2, f"count={sc_count_cost}")

        flow_d2 = await check_data_flow(db, "IM_ACCT_001", "IM_COST_001")
        check(
            "T33 data flow FROM IM_ACCT_001",
            flow_d2 is not None,
            f"mapping_type={flow_d2[1]}" if flow_d2 else "NO FLOW RECORD",
        )

        grade, score, submitted, key, nf, na = await score_task(db, "IM_COST_001")
        check(
            "T33 answer_keys produce A grade",
            grade == "A" and score == 100,
            f"grade={grade}, score={score}, fields={nf}, answers={na}",
        )

        # ================================================================
        # Data flow connectivity: 수입 체인 전체 연결 검증
        # ================================================================
        print("\n" + "=" * 70)
        print("DATA FLOW CONNECTIVITY: 수입 체인 전체 연결")
        print("=" * 70)

        import_tasks = [
            "IM_CONTRACT_001", "LC_001", "PURCHASE_CERT_001",
            "IM_REQ_001", "IM_DEC_001", "BONDED_001",
            "CARGO_TRACK_001", "DO_001", "DEMURRAGE_001", "INSPECT_001",
            "IM_ACCT_001", "IM_COST_001",
        ]

        # 수입 체인 관련 모든 data_flow 조회
        r = await db.execute(
            text(
                "SELECT from_task_id, to_task_id, mapping_type, field_mappings, description "
                "FROM task_data_flows "
                "WHERE from_task_id = ANY(:tids) OR to_task_id = ANY(:tids) "
                "ORDER BY from_task_id, to_task_id"
            ),
            {"tids": import_tasks},
        )
        flows = r.fetchall()

        print(f"\n  Total data_flow records for import chain: {len(flows)}")
        check("Data flows exist for import chain", len(flows) > 0, f"count={len(flows)}")

        print("\n  from_task_id → to_task_id connections:")
        for f in flows:
            from_tid, to_tid, mtype, mappings, desc = f
            mapping_keys = list(mappings.keys()) if mappings else []
            print(f"    {from_tid} → {to_tid} ({mtype})")
            if mapping_keys:
                print(f"      fields: {mapping_keys}")
            if desc:
                print(f"      desc: {desc}")

        # Expected data flow connections
        expected_flows = [
            ("IM_CONTRACT_001", "LC_001"),
            ("CARGO_TRACK_001", "DO_001"),
            ("IM_DEC_001", "IM_ACCT_001"),
            ("IM_ACCT_001", "IM_COST_001"),
        ]

        print("\n  Expected flow connections:")
        for from_tid, to_tid in expected_flows:
            found = any(f[0] == from_tid and f[1] == to_tid for f in flows)
            check(
                f"Flow {from_tid} → {to_tid}",
                found,
                "exists" if found else "MISSING",
            )

        # ================================================================
        # Scenario count summary
        # ================================================================
        print("\n" + "=" * 70)
        print("SCENARIO COUNT SUMMARY (수입 체인)")
        print("=" * 70)

        task_expected = {
            "IM_CONTRACT_001": ("T22", "수입계약", None),
            "LC_001": ("T23", "L/C 개설", None),
            "PURCHASE_CERT_001": ("T24", "구매확인서", None),
            "IM_REQ_001": ("T25", "수입요건 확인", 3),
            "IM_DEC_001": ("T26", "수입신고", 9),
            "BONDED_001": ("T27", "보세화물", 1),
            "CARGO_TRACK_001": ("T28", "화물추적", 2),
            "DO_001": ("T29", "D/O 교환", 2),
            "DEMURRAGE_001": ("T30", "Demurrage", 2),
            "INSPECT_001": ("T31", "검수", 2),
            "IM_ACCT_001": ("T32", "수입회계", 2),
            "IM_COST_001": ("T33", "수입원가", 2),
        }

        total_import_scenarios = 0
        print(f"\n  {'Task ID':<22} {'#':<5} {'Name':<16} {'Expected':<10} {'Status'}")
        print(f"  {'-'*22} {'-'*5} {'-'*16} {'-'*10} {'-'*8}")

        for tid, (tnum, tname, expected) in task_expected.items():
            sc = await count_scenarios(db, tid)
            total_import_scenarios += sc
            if expected is not None:
                status = "OK" if sc == expected else f"MISMATCH (expected {expected})"
            else:
                status = "OK" if sc > 0 else "EMPTY"
            print(f"  {tid:<22} {sc:<5} {tname:<16} {str(expected) if expected else 'any':<10} {status}")

        print(f"\n  Total import chain scenarios: {total_import_scenarios}")

        # _TASK_KEY_MAP 검증
        print("\n  _TASK_KEY_MAP coverage:")
        for tid in import_tasks:
            key = _TASK_KEY_MAP.get(tid)
            ok = "OK" if key else "MISS"
            if not key:
                all_pass = False
                failures.append(f"TASK_KEY_MAP missing: {tid}")
            print(f"    [{ok}] {tid} → {key}")

        # ================================================================
        # FINAL SUMMARY
        # ================================================================
        print("\n" + "=" * 70)
        total_checks = len(failures)
        if all_pass:
            print("RESULT: ALL CHECKS PASSED — Import Chain A→B→C→D Integration Complete!")
            print(f"  Total import scenarios: {total_import_scenarios}")
            print(f"  Total data flows: {len(flows)}")
        else:
            print(f"RESULT: {total_checks} FAILURE(S):")
            for f in failures:
                print(f"  - {f}")
        print("=" * 70)

    if not all_pass:
        sys.exit(1)


asyncio.run(main())
