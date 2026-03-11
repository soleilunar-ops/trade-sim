"""Step 4.13~4.16: Phase 4 체인 통합 테스트.

체인1: MARKET→BUYER→PI→CONTRACT→ORDER
체인4: HS→PSR→OC→CO
체인5: DOC_SET(CI,PL,BL,CO 참조)→PAYMENT→DRAWBACK
이메일: EMAIL_001 (20 sub_task)
수출 전체: 체인1→2→3→4→5 관통
"""
import asyncio
from app.database import async_session
from app.services.evaluation_engine import EvaluationEngine
from app.services.trade_data_manager import _TASK_KEY_MAP
from sqlalchemy import text


class FieldObj:
    def __init__(self, r):
        self.id = r[0]
        self.field_key = r[1]
        self.field_type = r[2]
        self.is_required = r[3]
        self.validation_rule = r[4]
        self.options = r[5]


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


async def main():
    async with async_session() as db:
        trade_data = {}
        all_pass = True
        failures = []

        def check(tid, grade, score):
            nonlocal all_pass
            ok = "PASS" if grade == "A" and score == 100 else "FAIL"
            if ok == "FAIL":
                all_pass = False
                failures.append(f"{tid}: {grade}/{score}")
            return ok

        # === Step 4.13: Chain1 (수출 영업) ===
        print("=" * 60)
        print("Step 4.13: Chain1 E2E (MARKET→BUYER→PI→CONTRACT→ORDER)")
        print("=" * 60)
        chain1 = ["MARKET_001", "BUYER_001", "PI_001", "CONTRACT_001", "ORDER_001"]
        for tid in chain1:
            grade, score, submitted, key, nf, na = await score_task(db, tid)
            trade_data[key] = submitted
            ok = check(tid, grade, score)
            print(f"  {tid}: {grade}/{score} [{ok}] (fields={nf}, answers={na})")

        # Chain1 데이터 플로우
        mr = trade_data.get("market_research", {})
        buyer = trade_data.get("buyer", {})
        pi = trade_data.get("pi", {})
        contract = trade_data.get("contract", {})
        order = trade_data.get("order", {})
        print(f"\n  MARKET→BUYER: country={mr.get('target_country', 'N/A')} → {buyer.get('country', 'N/A')}")
        print(f"  BUYER→PI: buyer={buyer.get('company_name', 'N/A')} → {pi.get('buyer_name', 'N/A')}")
        print(f"  PI→CONTRACT: product={pi.get('product_name', 'N/A')} → {contract.get('product_name', 'N/A')}")
        print(f"  CONTRACT→ORDER: contract_no={contract.get('contract_no', 'N/A')} → order.contract_ref=N/A (context)")

        # === Step 4.14: Chain4 (원산지) ===
        print("\n" + "=" * 60)
        print("Step 4.14: Chain4 E2E (HS→PSR→OC→CO)")
        print("=" * 60)
        # HS_001 is from chain3 but feeds into chain4
        chain4_feed = ["HS_001"]
        chain4 = ["PSR_001", "OC_001", "CO_001"]
        for tid in chain4_feed + chain4:
            if tid not in trade_data:
                grade, score, submitted, key, nf, na = await score_task(db, tid)
                trade_data[key] = submitted
                ok = check(tid, grade, score)
                print(f"  {tid}: {grade}/{score} [{ok}] (fields={nf}, answers={na})")
            else:
                print(f"  {tid}: (already scored)")

        hs = trade_data.get("hs", {})
        psr = trade_data.get("psr", {})
        oc = trade_data.get("oc", {})
        co = trade_data.get("co", {})
        print(f"\n  HS→PSR: hs_code={hs.get('hs_code_10', 'N/A')} → {psr.get('hs_code', 'N/A')}")
        print(f"  PSR→OC: criteria={psr.get('origin_criteria', 'N/A')} → {oc.get('origin_criteria_met', 'N/A')}")
        print(f"  OC→CO: product={oc.get('product_name', 'N/A')} → {co.get('product_name', 'N/A')}")

        # === Step 4.15: Chain5 (서류/결제) ===
        print("\n" + "=" * 60)
        print("Step 4.15: Chain5 E2E (DOC_SET→PAYMENT→DRAWBACK)")
        print("=" * 60)
        # CI, PL, BL, CO feed into DOC_SET
        chain5_feeds = ["CI_001", "PL_001", "BL_001"]
        chain5 = ["DOC_SET_001", "PAYMENT_001", "DRAWBACK_001"]
        for tid in chain5_feeds:
            if tid not in trade_data:
                grade, score, submitted, key, nf, na = await score_task(db, tid)
                trade_data[key] = submitted
                ok = check(tid, grade, score)
                print(f"  {tid}: {grade}/{score} [{ok}] (feed, fields={nf}, answers={na})")
            else:
                print(f"  {tid}: (already scored)")

        for tid in chain5:
            grade, score, submitted, key, nf, na = await score_task(db, tid)
            trade_data[key] = submitted
            ok = check(tid, grade, score)
            print(f"  {tid}: {grade}/{score} [{ok}] (fields={nf}, answers={na})")

        doc_set = trade_data.get("doc_set", {})
        payment = trade_data.get("payment", {})
        drawback = trade_data.get("drawback", {})
        print(f"\n  CI/PL/BL/CO→DOC_SET: ci_attached={doc_set.get('ci_attached', 'N/A')}")
        print(f"  DOC_SET→PAYMENT: lc_no={doc_set.get('lc_no', 'N/A')} → {payment.get('lc_no', 'N/A')}")
        print(f"  CI→DRAWBACK: amount={drawback.get('export_amount_krw', 'N/A')}")

        # === EMAIL_001 ===
        print("\n" + "=" * 60)
        print("EMAIL_001: 20 sub_task 채점 (첫 시나리오)")
        print("=" * 60)
        grade, score, submitted, key, nf, na = await score_task(db, "EMAIL_001")
        ok = check("EMAIL_001", grade, score)
        print(f"  EMAIL_001: {grade}/{score} [{ok}] (fields={nf}, answers={na})")

        # Sub-task 수 확인
        r = await db.execute(text("SELECT COUNT(*) FROM scenarios WHERE task_id = 'EMAIL_001'"))
        email_count = r.scalar()
        r = await db.execute(text("SELECT COUNT(*) FROM sub_tasks WHERE parent_task_id = 'EMAIL_001'"))
        sub_count = r.scalar()
        print(f"  Scenarios: {email_count}, Sub-tasks: {sub_count}")

        # === Step 4.16: 수출 전체 통합 ===
        print("\n" + "=" * 60)
        print("Step 4.16: 수출 전체 통합 검증")
        print("=" * 60)

        # 1. 모든 21개 task E2E
        remaining = ["SI_001", "CLP_001", "SHIP_NOTICE_001", "EX_REQ_001", "EX_DEC_001"]
        for tid in remaining:
            if tid not in trade_data:
                grade, score, submitted, key, nf, na = await score_task(db, tid)
                trade_data[key] = submitted
                ok = check(tid, grade, score)
                print(f"  {tid}: {grade}/{score} [{ok}]")

        # 2. 전체 data_flows 확인
        r = await db.execute(text("SELECT COUNT(*) FROM task_data_flows"))
        total_flows = r.scalar()
        r = await db.execute(text("SELECT from_task_id, to_task_id, mapping_type FROM task_data_flows ORDER BY from_task_id, to_task_id"))
        flows = r.fetchall()
        print(f"\n  Total data_flows: {total_flows}")
        for f in flows:
            print(f"    {f[0]} → {f[1]} ({f[2]})")

        # 3. _TASK_KEY_MAP 검증
        # EMAIL_001 has no trade_data key (email-only task)
        all_tasks = [
            "MARKET_001", "BUYER_001", "PI_001", "CONTRACT_001", "ORDER_001",
            "CI_001", "PL_001", "SI_001", "CLP_001", "BL_001", "SHIP_NOTICE_001",
            "HS_001", "EX_REQ_001", "EX_DEC_001",
            "PSR_001", "OC_001", "CO_001",
            "DOC_SET_001", "PAYMENT_001", "DRAWBACK_001",
        ]
        no_trade_data_tasks = ["EMAIL_001"]  # 이메일은 trade_data 불필요
        print(f"\n  _TASK_KEY_MAP ({len(_TASK_KEY_MAP)} entries):")
        for tid in all_tasks:
            key = _TASK_KEY_MAP.get(tid)
            ok = "OK" if key else "MISS"
            if ok == "MISS":
                all_pass = False
                failures.append(f"TASK_KEY_MAP missing: {tid}")
            print(f"    [{ok}] {tid} → {key}")
        for tid in no_trade_data_tasks:
            print(f"    [SKIP] {tid} (no trade_data)")

        # 4. trade_data 키 확인
        print(f"\n  trade_data keys ({len(trade_data)}): {sorted(trade_data.keys())}")

        # 5. 시나리오 통계
        r = await db.execute(text("SELECT COUNT(*) FROM scenarios"))
        total_scenarios = r.scalar()
        r = await db.execute(text("SELECT COUNT(*) FROM scenarios WHERE answer_keys IS NOT NULL"))
        with_ak = r.scalar()
        r = await db.execute(text("SELECT COUNT(*) FROM scenarios WHERE feedbacks IS NOT NULL"))
        with_fb = r.scalar()
        r = await db.execute(text("SELECT COUNT(*) FROM task_fields"))
        total_fields = r.scalar()
        r = await db.execute(text("SELECT COUNT(*) FROM task_layouts"))
        total_layouts = r.scalar()
        r = await db.execute(text("SELECT COUNT(DISTINCT field_key || task_id) FROM task_guide_texts"))
        total_guides = r.scalar()

        print(f"\n  Scenarios: {total_scenarios} (with AK: {with_ak}, with FB: {with_fb})")
        print(f"  Task fields: {total_fields}")
        print(f"  Task layouts: {total_layouts}")
        print(f"  Guide texts: {total_guides}")
        print(f"  Data flows: {total_flows}")

        # 6. Validator
        print("\n  Running validator...")
        r = await db.execute(text("""
            SELECT s.task_id, s.scenario_name, s.answer_keys, tf_keys.keys
            FROM scenarios s
            LEFT JOIN (
                SELECT task_id, array_agg(field_key) as keys
                FROM task_fields
                GROUP BY task_id
            ) tf_keys ON s.task_id = tf_keys.task_id
            WHERE s.answer_keys IS NOT NULL
        """))
        rows = r.fetchall()
        ak_errors = 0
        for row in rows:
            task_id, sname, answer_keys, field_keys = row
            if answer_keys and field_keys:
                for ak_key in answer_keys:
                    if ak_key not in field_keys:
                        print(f"    ERROR: {task_id}/{sname} answer_key '{ak_key}' not in task_fields")
                        ak_errors += 1
        print(f"  Answer key validation: {ak_errors} errors")
        if ak_errors > 0:
            all_pass = False
            failures.append(f"Answer key validation: {ak_errors} errors")

        # === 최종 결과 ===
        print("\n" + "=" * 60)
        if all_pass:
            print("RESULT: ALL 21 TASKS PASSED — Phase 4 Integration Complete!")
        else:
            print(f"RESULT: FAILURES ({len(failures)}):")
            for f in failures:
                print(f"  - {f}")
        print("=" * 60)


asyncio.run(main())
