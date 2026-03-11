"""Step 3.5: CLP_001 시드 — 2 시나리오 + 33 가이드텍스트 + 3 필드매핑.

CLP(Container Load Plan)는 Tier 차이 중간, 연차 차이 없음 → 2종.
실행: docker-compose exec backend python -m scripts.seed_clp_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "CLP_001"

CLP_GUIDE_TEXTS = [
    {"field_key": "container_no", "guide_level": 3,
     "guide_text": "컨테이너 번호를 입력하세요. 알파벳 4자 + 숫자 7자 형식(ISO 6346). 예: MSCU1234567. 포워더/선사가 배정한 번호를 기재합니다."},
    {"field_key": "container_no", "guide_level": 2, "guide_text": "알파벳4자+숫자7자. 포워더 배정 번호."},
    {"field_key": "container_no", "guide_level": 1, "guide_text": "ISO 6346 형식"},

    {"field_key": "container_type", "guide_level": 3,
     "guide_text": "컨테이너 타입을 선택하세요. 20ft(~33CBM), 40ft(~67CBM), 40ft HC(~76CBM). 냉동화물은 Reefer 선택. 화물 용적과 중량에 맞는 타입을 선택합니다."},
    {"field_key": "container_type", "guide_level": 2, "guide_text": "20ft/40ft/HC. 화물 크기에 맞게 선택."},
    {"field_key": "container_type", "guide_level": 1, "guide_text": "컨테이너 크기"},

    {"field_key": "seal_no", "guide_level": 3,
     "guide_text": "봉인(Seal) 번호를 입력하세요. 컨테이너 적입 후 봉인할 때 부여되는 번호입니다. 세관 통관 및 B/L에도 기재됩니다."},
    {"field_key": "seal_no", "guide_level": 2, "guide_text": "적입 후 봉인 번호. B/L에도 기재."},
    {"field_key": "seal_no", "guide_level": 1, "guide_text": "봉인 번호"},

    {"field_key": "description", "guide_level": 3,
     "guide_text": "화물 설명을 입력하세요. S/I의 Cargo Description과 동일합니다."},
    {"field_key": "description", "guide_level": 2, "guide_text": "S/I Cargo Description 동일."},
    {"field_key": "description", "guide_level": 1, "guide_text": "S/I 참조"},

    {"field_key": "quantity", "guide_level": 3,
     "guide_text": "적재 수량을 입력하세요. PL의 수량과 일치해야 합니다. 컨테이너 1개에 전량 적재 시 PL 수량 = CLP 수량입니다."},
    {"field_key": "quantity", "guide_level": 2, "guide_text": "PL 수량과 일치."},
    {"field_key": "quantity", "guide_level": 1, "guide_text": "PL 확인"},

    {"field_key": "gross_weight_kg", "guide_level": 3,
     "guide_text": "총중량(Gross Weight)을 입력하세요. PL의 총중량과 일치합니다. 컨테이너 Max Payload를 초과하면 안 됩니다. 20ft: 약 21,800kg, 40ft: 약 26,680kg."},
    {"field_key": "gross_weight_kg", "guide_level": 2, "guide_text": "PL 총중량. Max Payload 초과 불가."},
    {"field_key": "gross_weight_kg", "guide_level": 1, "guide_text": "PL 참조"},

    {"field_key": "measurement_cbm", "guide_level": 3,
     "guide_text": "용적(CBM)을 입력하세요. PL의 CBM과 일치합니다. 컨테이너 용적 초과 시 추가 컨테이너가 필요합니다."},
    {"field_key": "measurement_cbm", "guide_level": 2, "guide_text": "PL CBM 동일. 컨테이너 용적 확인."},
    {"field_key": "measurement_cbm", "guide_level": 1, "guide_text": "PL 참조"},

    {"field_key": "max_payload_kg", "guide_level": 3,
     "guide_text": "컨테이너 최대 적재중량을 입력하세요. 20ft Dry: 21,800kg, 40ft Dry: 26,680kg, 40ft HC: 26,460kg. 선사/컨테이너별로 다를 수 있으니 포워더 확인하세요."},
    {"field_key": "max_payload_kg", "guide_level": 2, "guide_text": "20ft:21800, 40ft:26680, HC:26460."},
    {"field_key": "max_payload_kg", "guide_level": 1, "guide_text": "컨테이너 스펙 확인"},

    {"field_key": "max_cbm", "guide_level": 3,
     "guide_text": "컨테이너 최대 용적을 입력하세요. 20ft Dry: 33.2CBM, 40ft Dry: 67.7CBM, 40ft HC: 76.3CBM."},
    {"field_key": "max_cbm", "guide_level": 2, "guide_text": "20ft:33.2, 40ft:67.7, HC:76.3."},
    {"field_key": "max_cbm", "guide_level": 1, "guide_text": "컨테이너 스펙"},

    {"field_key": "loading_rate_weight", "guide_level": 3,
     "guide_text": "중량 적재율은 자동 계산됩니다 (총중량 ÷ 최대적재중량 × 100). 80% 이상이면 적정, 50% 미만이면 컨테이너 타입 변경을 고려하세요."},
    {"field_key": "loading_rate_weight", "guide_level": 2, "guide_text": "자동 계산. 80% 이상 적정."},
    {"field_key": "loading_rate_weight", "guide_level": 1, "guide_text": "자동 계산"},

    {"field_key": "loading_rate_volume", "guide_level": 3,
     "guide_text": "용적 적재율은 자동 계산됩니다 (CBM ÷ 최대용적 × 100). 중량과 용적 적재율 중 높은 쪽이 실질 적재율입니다."},
    {"field_key": "loading_rate_volume", "guide_level": 2, "guide_text": "자동 계산. 중량/용적 중 높은 쪽이 실질."},
    {"field_key": "loading_rate_volume", "guide_level": 1, "guide_text": "자동 계산"},
]

CLP_FIELD_MAPPINGS = [
    {"field_key": "description",    "source_doc": "SI", "source_field": "cargo_description", "highlight_color": "orange"},
    {"field_key": "gross_weight_kg","source_doc": "PL", "source_field": "gross_weight_kg",   "highlight_color": "orange"},
    {"field_key": "measurement_cbm","source_doc": "PL", "source_field": "measurement_cbm",   "highlight_color": "orange"},
]

def _clp_feedbacks(who):
    return {
        "normal": {"from": who, "text": "CLP 확인했어요. 적재율 괜찮네요. 적입 진행하세요."},
        "minor_error": {"from": who, "text": "CLP에 일부 수치가 안 맞는 것 같아요. PL 중량/CBM 다시 확인해보세요."},
        "major_error": {"from": who, "text": "적재중량 초과이거나 컨테이너 타입이 맞지 않습니다. 수정해주세요."},
    }

CLP_SCENARIOS = [
    {
        "task_id": TASK_ID, "tier": "ncs", "career_level": "staff",
        "scenario_name": "CLP 작성 — NCS/사원",
        "scenario_text": "김과장: \"포워더가 20ft 컨테이너 배정해줬어요. CLP 작성해서 적재 계획 확인해주세요. PL 중량이랑 CBM 기준으로 적재율도 확인하고요.\"",
        "situation_from": "manager", "time_pressure": False, "difficulty": 1, "version": "1.0", "industry": None,
        "task_specific_data": {"product_name": "스테인리스 프라이팬 28cm"},
        "reference_docs": [{"doc_type": "PL", "doc_name": "Packing List PL-2026-018", "data": {"gross_weight_kg": 2000.0, "measurement_cbm": 3.50, "quantity": 2000, "description": "Stainless Steel Frying Pan 28cm, Model HK-FP28"}}],
        "answer_keys": {
            "container_no": "MSCU1234567", "container_type": "20ft Dry", "seal_no": "SL20260401",
            "description": "Stainless Steel Frying Pan 28cm, Model HK-FP28",
            "quantity": 2000, "gross_weight_kg": 2000.0, "measurement_cbm": 3.50,
            "max_payload_kg": 21800.0, "max_cbm": 33.2,
            "loading_rate_weight": 9.17, "loading_rate_volume": 10.54,
        },
        "events": [], "feedbacks": _clp_feedbacks("김과장"),
    },
    {
        "task_id": TASK_ID, "tier": "large_corp", "career_level": "staff",
        "scenario_name": "CLP 작성 — 대기업/사원",
        "scenario_text": "이차장: \"상해 건 40ft HC 컨테이너로 진행해. DRAM 10,000개면 무게는 가벼운데 박스가 좀 되니까 용적 확인해봐.\"",
        "situation_from": "manager", "time_pressure": False, "difficulty": 2, "version": "1.0", "industry": "반도체",
        "task_specific_data": {"product_name": "DDR5 SDRAM 모듈"},
        "reference_docs": [{"doc_type": "PL", "doc_name": "Packing List", "data": {"gross_weight_kg": 500.0, "measurement_cbm": 2.00, "quantity": 10000, "description": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800"}}],
        "answer_keys": {
            "container_no": "EGLV5678901", "container_type": "40ft HC", "seal_no": "SL20260415",
            "description": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800",
            "quantity": 10000, "gross_weight_kg": 500.0, "measurement_cbm": 2.00,
            "max_payload_kg": 26460.0, "max_cbm": 76.3,
            "loading_rate_weight": 1.89, "loading_rate_volume": 2.62,
        },
        "events": [], "feedbacks": _clp_feedbacks("이차장"),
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
        for gt in CLP_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        for fm in CLP_FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        for s in CLP_SCENARIOS:
            db.add(Scenario(**s))
        await db.commit()
        print(f"🎉 {TASK_ID} 시딩 완료! GuideTexts:{len(CLP_GUIDE_TEXTS)}, Mappings:{len(CLP_FIELD_MAPPINGS)}, Scenarios:{len(CLP_SCENARIOS)}")

if __name__ == "__main__":
    asyncio.run(seed())
