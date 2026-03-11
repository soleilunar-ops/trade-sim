"""Step 3.9: EX_REQ_001 시드 — 2 시나리오 + 18 가이드텍스트 + 1 필드매핑.

수출요건 확인은 체크리스트 UI. 연차 차이 중간 → 2종(사원/과장).
실행: docker-compose exec backend python -m scripts.seed_ex_req_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "EX_REQ_001"

EX_REQ_GUIDE_TEXTS = [
    {"field_key": "hs_code", "guide_level": 3, "guide_text": "수출 상품의 HS코드를 입력하세요. 앞서 확인한 HS코드를 그대로 기재합니다. 이 코드를 기준으로 수출요건을 조회합니다."},
    {"field_key": "hs_code", "guide_level": 2, "guide_text": "확인된 HS코드 기재. 수출요건 조회 기준."},
    {"field_key": "hs_code", "guide_level": 1, "guide_text": "HS코드"},

    {"field_key": "requirement_type", "guide_level": 3, "guide_text": "수출요건 유형을 선택하세요. 관세청 수출요건 조회에서 HS코드로 검색하면 해당 요건이 나옵니다. 대부분의 일반 공산품은 '해당없음'입니다. 전략물자, 식품, 의약품 등은 별도 허가가 필요합니다."},
    {"field_key": "requirement_type", "guide_level": 2, "guide_text": "관세청 조회. 일반 공산품은 '해당없음'."},
    {"field_key": "requirement_type", "guide_level": 1, "guide_text": "요건 조회"},

    {"field_key": "requirement_agency", "guide_level": 3, "guide_text": "요건 확인 기관을 입력하세요. 전략물자=산업통상자원부, 식품위생=식약처, 동식물검역=농림축산검역본부 등. 해당없음이면 비워두세요."},
    {"field_key": "requirement_agency", "guide_level": 2, "guide_text": "전략물자=산자부, 식품=식약처. 해당없음 시 공란."},
    {"field_key": "requirement_agency", "guide_level": 1, "guide_text": "해당 기관"},

    {"field_key": "approval_status", "guide_level": 3, "guide_text": "승인 상태를 선택하세요. 요건이 있는 경우 승인 여부를 확인합니다. 사전 승인이 필요한 경우 수출신고 전에 완료해야 합니다."},
    {"field_key": "approval_status", "guide_level": 2, "guide_text": "요건 승인 여부. 신고 전 완료 필수."},
    {"field_key": "approval_status", "guide_level": 1, "guide_text": "승인 상태"},

    {"field_key": "strategic_goods", "guide_level": 3, "guide_text": "전략물자 해당 여부를 선택하세요. 전략물자통합정보시스템(www.yestrade.go.kr)에서 자가판정할 수 있습니다. 반도체, 정밀기기 등은 주의 필요합니다. 비해당이면 '비해당' 선택."},
    {"field_key": "strategic_goods", "guide_level": 2, "guide_text": "yestrade.go.kr 자가판정. 반도체 주의."},
    {"field_key": "strategic_goods", "guide_level": 1, "guide_text": "전략물자 판정"},

    {"field_key": "approval_doc_no", "guide_level": 3, "guide_text": "승인 문서 번호를 입력하세요. 수출허가서, 검역증명서 등의 문서 번호입니다. 해당없음이면 비워두세요."},
    {"field_key": "approval_doc_no", "guide_level": 2, "guide_text": "허가서/증명서 번호. 해당없음 시 공란."},
    {"field_key": "approval_doc_no", "guide_level": 1, "guide_text": "문서 번호"},
]

EX_REQ_FIELD_MAPPINGS = [
    {"field_key": "hs_code", "source_doc": "HS", "source_field": "hs_code_10", "highlight_color": "orange"},
]

# 스테인리스 프라이팬: 수출요건 없음 (일반 공산품)
_NCS_EX_REQ_ANSWER = {
    "hs_code": "7323931000",
    "requirement_type": "해당없음",
    "requirement_agency": "",
    "approval_status": "해당없음",
    "strategic_goods": "비해당",
    "approval_doc_no": "",
}

# DDR5 DRAM: 전략물자 자가판정 필요 (반도체)
_LARGE_EX_REQ_ANSWER = {
    "hs_code": "8542321010",
    "requirement_type": "전략물자",
    "requirement_agency": "산업통상자원부",
    "approval_status": "승인완료",
    "strategic_goods": "자가판정 완료",
    "approval_doc_no": "SG-2026-00589",
}

EX_REQ_SCENARIOS = [
    {
        "task_id": TASK_ID, "tier": "ncs", "career_level": "staff",
        "scenario_name": "수출요건 확인 — NCS/사원",
        "scenario_text": "김과장: \"수출신고 전에 수출요건 확인해야 해요. HS코드 기준으로 전략물자 해당 여부, 기타 수출요건 있는지 체크해주세요. 프라이팬은 아마 별도 요건 없을 거예요.\"",
        "situation_from": "manager", "time_pressure": False, "difficulty": 1, "version": "1.0", "industry": None,
        "task_specific_data": {"product_name": "스테인리스 프라이팬 28cm", "hs_code": "7323931000"},
        "reference_docs": [{"doc_type": "HS", "doc_name": "HS코드 확인 결과", "data": {"hs_code_10": "7323931000", "product_name": "스테인리스강 프라이팬"}}],
        "answer_keys": _NCS_EX_REQ_ANSWER, "events": [],
        "feedbacks": {
            "normal": {"from": "김과장", "text": "수출요건 확인 잘했어요. 별도 요건 없으니 수출신고 진행하면 됩니다."},
            "minor_error": {"from": "김과장", "text": "확인 내용 중 일부가 정확하지 않아요. HS코드 기준으로 다시 조회해보세요."},
            "major_error": {"from": "김과장", "text": "수출요건 확인이 잘못되었습니다. 전략물자 여부를 정확히 판단해주세요."},
        },
    },
    {
        "task_id": TASK_ID, "tier": "large_corp", "career_level": "manager",
        "scenario_name": "수출요건 확인 — 대기업/과장",
        "scenario_text": "반도체(DDR5 DRAM)의 수출요건을 확인하라. 전략물자 해당 여부를 자가판정하고, 필요 시 산업통상자원부 수출허가 절차를 확인하라.",
        "situation_from": "system", "time_pressure": True, "difficulty": 4, "version": "1.0", "industry": "반도체",
        "task_specific_data": {"product_name": "DDR5 SDRAM 모듈 16GB", "hs_code": "8542321010"},
        "reference_docs": [{"doc_type": "HS", "doc_name": "HS코드 확인 결과", "data": {"hs_code_10": "8542321010", "product_name": "DDR5 SDRAM 모듈"}}],
        "answer_keys": _LARGE_EX_REQ_ANSWER,
        "events": [{"trigger": "on_load", "type": "info", "text": "반도체 제품은 전략물자에 해당할 수 있습니다. 자가판정 결과를 확인하세요.", "requires_response": False}],
        "feedbacks": {
            "normal": {"from": "이차장", "text": "수출요건 확인 완료. 전략물자 자가판정도 정확합니다."},
            "minor_error": {"from": "이차장", "text": "전략물자 판정은 맞는데 세부 사항이 부족합니다. 승인 문서 번호를 확인하세요."},
            "major_error": {"from": "이차장", "text": "전략물자 판정이 잘못되었습니다. 반도체는 전략물자 자가판정이 필수입니다."},
        },
    },
]


async def seed():
    async with async_session() as db:
        ids = (await db.execute(select(Scenario.id).where(Scenario.task_id == TASK_ID))).scalars().all()
        if ids:
            await db.execute(delete(TaskResult).where(TaskResult.scenario_id.in_(ids)))
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()
        for gt in EX_REQ_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        for fm in EX_REQ_FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        for s in EX_REQ_SCENARIOS:
            db.add(Scenario(**s))
        await db.commit()
        print(f"🎉 {TASK_ID} 시딩 완료! GuideTexts:{len(EX_REQ_GUIDE_TEXTS)}, Mappings:{len(EX_REQ_FIELD_MAPPINGS)}, Scenarios:{len(EX_REQ_SCENARIOS)}")

if __name__ == "__main__":
    asyncio.run(seed())
