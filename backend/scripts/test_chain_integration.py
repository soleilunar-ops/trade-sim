"""Step 3.11~3.13: Chain2/3 통합 테스트"""
import asyncio
from app.database import async_session
from app.services.evaluation_engine import EvaluationEngine
from app.services.feedback_generator import FeedbackGenerator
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
    r = await db.execute(
        text("SELECT id, answer_keys, feedbacks FROM scenarios WHERE task_id = :tid LIMIT 1"),
        {"tid": tid},
    )
    row = r.fetchone()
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

        # === Step 3.11: Chain2 ===
        print("=" * 60)
        print("Step 3.11: Chain2 E2E (CI->PL->SI->CLP->BL->SHIP_NOTICE)")
        print("=" * 60)
        chain2 = ["CI_001", "PL_001", "SI_001", "CLP_001", "BL_001", "SHIP_NOTICE_001"]
        for tid in chain2:
            grade, score, submitted, key, nf, na = await score_task(db, tid)
            trade_data[key] = submitted
            ok = "PASS" if grade == "A" and score == 100 else "FAIL"
            if ok == "FAIL":
                all_pass = False
            print(f"  {tid}: {grade}/{score} [{ok}] (fields={nf}, answers={na})")

        # Chain2 데이터 플로우 검증
        ci = trade_data.get("ci", {})
        bl = trade_data.get("bl", {})
        sn = trade_data.get("ship_notice", {})
        print(f"\n  CI->PL: exporter_name={ci.get('exporter_name', 'N/A')}")
        print(f"  CI->BL: CI.hs={ci.get('hs_code', 'N/A')}, BL.hs={bl.get('hs_code', 'N/A')}")
        print(f"  BL->SHIP: BL.bl_no={bl.get('bl_no', 'N/A')}, SHIP.bl_no={sn.get('bl_no', 'N/A')}")

        # === Step 3.12: Chain3 ===
        print("\n" + "=" * 60)
        print("Step 3.12: Chain3 E2E (HS->EX_REQ->EX_DEC)")
        print("=" * 60)
        chain3 = ["HS_001", "EX_REQ_001", "EX_DEC_001"]
        for tid in chain3:
            grade, score, submitted, key, nf, na = await score_task(db, tid)
            trade_data[key] = submitted
            ok = "PASS" if grade == "A" and score == 100 else "FAIL"
            if ok == "FAIL":
                all_pass = False
            print(f"  {tid}: {grade}/{score} [{ok}] (fields={nf}, answers={na})")

        hs = trade_data.get("hs", {})
        ex_req = trade_data.get("ex_req", {})
        ex_dec = trade_data.get("export_declaration", {})
        print(f"\n  HS->EX_REQ: HS.hs_code_10={hs.get('hs_code_10', 'N/A')}, EX_REQ.hs_code={ex_req.get('hs_code', 'N/A')}")
        print(f"  HS->EX_DEC: HS.hs_code_10={hs.get('hs_code_10', 'N/A')}, EX_DEC.hs_code={ex_dec.get('hs_code', 'N/A')}")

        # === Step 3.13: Cross-chain + 통합 ===
        print("\n" + "=" * 60)
        print("Step 3.13: Cross-chain + 통합 검증")
        print("=" * 60)

        # CI->EX_DEC 매핑
        r = await db.execute(text(
            "SELECT field_mappings FROM task_data_flows "
            "WHERE from_task_id = 'CI_001' AND to_task_id = 'EX_DEC_001'"
        ))
        ci_to_exdec = r.scalar()
        print(f"\n  CI->EX_DEC mappings: {ci_to_exdec}")

        r = await db.execute(text("SELECT answer_keys FROM scenarios WHERE task_id = 'CI_001' LIMIT 1"))
        ci_ak = r.scalar()
        r = await db.execute(text("SELECT answer_keys FROM scenarios WHERE task_id = 'EX_DEC_001' LIMIT 1"))
        exdec_ak = r.scalar()

        if ci_to_exdec:
            print("\n  CI->EX_DEC field check:")
            for src, dst in ci_to_exdec.items():
                ci_v = ci_ak.get(src, "N/A") if ci_ak else "N/A"
                ed_v = exdec_ak.get(dst, "N/A") if exdec_ak else "N/A"
                ok = "OK" if ci_v != "N/A" else "MISS"
                print(f"    [{ok}] CI.{src}={ci_v} -> EX_DEC.{dst}={ed_v}")

        # HS->EX_DEC 매핑
        r = await db.execute(text(
            "SELECT field_mappings FROM task_data_flows "
            "WHERE from_task_id = 'HS_001' AND to_task_id = 'EX_DEC_001'"
        ))
        hs_to_exdec = r.scalar()
        print(f"\n  HS->EX_DEC mappings: {hs_to_exdec}")

        # 시나리오 통계
        r = await db.execute(text("SELECT COUNT(*) FROM scenarios"))
        total = r.scalar()
        r = await db.execute(text("SELECT COUNT(*) FROM scenarios WHERE answer_keys IS NOT NULL"))
        with_ak = r.scalar()
        r = await db.execute(text("SELECT COUNT(*) FROM scenarios WHERE feedbacks IS NOT NULL"))
        with_fb = r.scalar()
        print(f"\n  Scenarios: {total}, with answer_keys: {with_ak}, with feedbacks: {with_fb}")

        # _TASK_KEY_MAP 검증
        print("\n  _TASK_KEY_MAP:")
        for tid in chain2 + chain3:
            key = _TASK_KEY_MAP.get(tid)
            ok = "OK" if key else "MISS"
            print(f"    [{ok}] {tid} -> {key}")

        # trade_data 키 확인
        print(f"\n  trade_data keys: {sorted(trade_data.keys())}")

        # 최종 결과
        print("\n" + "=" * 60)
        if all_pass:
            print("RESULT: ALL 9 TASKS PASSED (A/100)")
        else:
            print("RESULT: SOME TASKS FAILED")
        print("=" * 60)


asyncio.run(main())
