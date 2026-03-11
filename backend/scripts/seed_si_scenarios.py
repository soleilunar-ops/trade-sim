"""Step 3.4: SI_001 시드 — 4 시나리오 + 42 가이드텍스트 + 8 필드매핑.

S/I(Shipping Instruction)는 Tier별 차이 큼(포워더/선사 지정 등), 연차 차이 중간.
실행: docker-compose exec backend python -m scripts.seed_si_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "SI_001"

# ============================================================
# 1. 가이드 텍스트: 14 필드 × 3 레벨 = 42개
# ============================================================

SI_GUIDE_TEXTS = [
    {"field_key": "shipper_name", "guide_level": 3,
     "guide_text": "수출자(Shipper) 상호를 입력하세요. CI의 Exporter와 동일해야 합니다. B/L의 Shipper란에도 같은 정보가 기재되므로 정확히 입력하세요."},
    {"field_key": "shipper_name", "guide_level": 2, "guide_text": "CI의 Exporter와 일치. B/L Shipper 동일."},
    {"field_key": "shipper_name", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "shipper_address", "guide_level": 3,
     "guide_text": "수출자 주소를 입력하세요. CI의 수출자 주소와 동일합니다. 포워더가 B/L 발행 시 이 주소를 사용합니다."},
    {"field_key": "shipper_address", "guide_level": 2, "guide_text": "CI 수출자 주소 동일."},
    {"field_key": "shipper_address", "guide_level": 1, "guide_text": "CI 주소"},

    {"field_key": "consignee_name", "guide_level": 3,
     "guide_text": "수입자(Consignee)를 입력하세요. CI의 Consignee와 동일합니다. L/C 건은 'To Order of 개설은행'으로 기재하는 경우도 있습니다."},
    {"field_key": "consignee_name", "guide_level": 2, "guide_text": "CI Consignee 동일. L/C는 'To Order' 가능."},
    {"field_key": "consignee_name", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "consignee_address", "guide_level": 3,
     "guide_text": "수입자 주소를 입력하세요. CI의 수입자 주소와 동일합니다."},
    {"field_key": "consignee_address", "guide_level": 2, "guide_text": "CI 수입자 주소."},
    {"field_key": "consignee_address", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "notify_party", "guide_level": 3,
     "guide_text": "도착지에서 화물 도착 통보를 받을 당사자입니다. 보통 Consignee와 동일하지만, L/C 건에서 Consignee가 'To Order'이면 실제 수입자를 Notify Party에 기재합니다."},
    {"field_key": "notify_party", "guide_level": 2, "guide_text": "보통 Consignee 동일. 'To Order' 시 실수입자 기재."},
    {"field_key": "notify_party", "guide_level": 1, "guide_text": "Consignee 참조"},

    {"field_key": "port_of_loading", "guide_level": 3,
     "guide_text": "선적항을 입력하세요. CI/계약서에 명시된 항구와 일치해야 합니다. 한국 주요 항구: Busan(KRPUS), Incheon(KRINC), Gwangyang(KRKWA). 포워더에게 부킹 시 이 항구 기준입니다."},
    {"field_key": "port_of_loading", "guide_level": 2, "guide_text": "CI 선적항 일치. Busan/Incheon/Gwangyang."},
    {"field_key": "port_of_loading", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "port_of_discharge", "guide_level": 3,
     "guide_text": "양하항(목적항)을 입력하세요. CI/계약서에 명시된 항구와 일치합니다. 포워더가 이 항구까지의 운임을 견적합니다."},
    {"field_key": "port_of_discharge", "guide_level": 2, "guide_text": "CI 양하항 일치."},
    {"field_key": "port_of_discharge", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "vessel_name", "guide_level": 3,
     "guide_text": "선박명/항차를 입력하세요. 부킹 시점에 미확정이면 'TBN(To Be Nominated)'으로 기재합니다. 포워더가 스케줄 확정 후 알려줍니다."},
    {"field_key": "vessel_name", "guide_level": 2, "guide_text": "미확정 시 TBN. 포워더 확인 후 기재."},
    {"field_key": "vessel_name", "guide_level": 1, "guide_text": "TBN 또는 선명"},

    {"field_key": "sailing_date", "guide_level": 3,
     "guide_text": "출항일(ETD)을 입력하세요. 포워더에게 희망 출항일을 전달합니다. 선적기일(L/C Latest Shipment Date)을 넘기지 않도록 주의하세요."},
    {"field_key": "sailing_date", "guide_level": 2, "guide_text": "희망 출항일. L/C 선적기일 이전."},
    {"field_key": "sailing_date", "guide_level": 1, "guide_text": "출항일"},

    {"field_key": "cargo_description", "guide_level": 3,
     "guide_text": "화물 설명을 입력하세요. CI의 Description과 동일합니다. 포워더가 B/L에 기재할 품명이므로 정확히 기재하세요."},
    {"field_key": "cargo_description", "guide_level": 2, "guide_text": "CI Description 동일."},
    {"field_key": "cargo_description", "guide_level": 1, "guide_text": "CI 품명"},

    {"field_key": "gross_weight_kg", "guide_level": 3,
     "guide_text": "총중량(Gross Weight)을 KG 단위로 입력하세요. PL의 Gross Weight와 동일해야 합니다. 선사 부킹 시 정확한 중량 정보가 필요합니다."},
    {"field_key": "gross_weight_kg", "guide_level": 2, "guide_text": "PL Gross Weight 동일."},
    {"field_key": "gross_weight_kg", "guide_level": 1, "guide_text": "PL 참조"},

    {"field_key": "measurement_cbm", "guide_level": 3,
     "guide_text": "용적(CBM)을 입력하세요. PL의 Measurement와 동일해야 합니다. 컨테이너 타입 결정과 운임 산정에 사용됩니다."},
    {"field_key": "measurement_cbm", "guide_level": 2, "guide_text": "PL CBM 동일."},
    {"field_key": "measurement_cbm", "guide_level": 1, "guide_text": "PL 참조"},

    {"field_key": "freight_terms", "guide_level": 3,
     "guide_text": "운임 조건을 선택하세요. FOB/FCA 조건이면 'Freight Collect'(수입자 부담), CIF/CFR/CIP/CPT 조건이면 'Freight Prepaid'(수출자 부담)입니다. 인코텀즈와 반드시 일치해야 합니다."},
    {"field_key": "freight_terms", "guide_level": 2, "guide_text": "FOB=Collect, CIF=Prepaid. 인코텀즈 일치."},
    {"field_key": "freight_terms", "guide_level": 1, "guide_text": "인코텀즈 확인"},

    {"field_key": "special_instruction", "guide_level": 3,
     "guide_text": "특별 지시사항이 있으면 입력하세요. 예: 'Mark & Nos: As per attached', '온도 유지 필요', '위험물(DG) 표시 필요' 등. 없으면 비워두세요."},
    {"field_key": "special_instruction", "guide_level": 2, "guide_text": "특별 요청사항 기재. 없으면 공란."},
    {"field_key": "special_instruction", "guide_level": 1, "guide_text": "선택사항"},
]

# ============================================================
# 2. 필드 매핑: SI 필드 ← CI/PL 참조 출처
# ============================================================

SI_FIELD_MAPPINGS = [
    {"field_key": "shipper_name",      "source_doc": "CI", "source_field": "exporter_name",    "highlight_color": "yellow"},
    {"field_key": "shipper_address",   "source_doc": "CI", "source_field": "exporter_address", "highlight_color": "yellow"},
    {"field_key": "consignee_name",    "source_doc": "CI", "source_field": "consignee_name",   "highlight_color": "blue"},
    {"field_key": "consignee_address", "source_doc": "CI", "source_field": "consignee_address","highlight_color": "blue"},
    {"field_key": "cargo_description", "source_doc": "CI", "source_field": "description",      "highlight_color": "orange"},
    {"field_key": "gross_weight_kg",   "source_doc": "PL", "source_field": "gross_weight_kg",  "highlight_color": "orange"},
    {"field_key": "measurement_cbm",   "source_doc": "PL", "source_field": "measurement_cbm",  "highlight_color": "orange"},
    {"field_key": "port_of_loading",   "source_doc": "CI", "source_field": "port_of_loading",  "highlight_color": "green"},
]

# ============================================================
# 3. 시나리오: 4종 (NCS/staff, NCS/manager, Large/staff, Small/staff)
# ============================================================

_NCS_SI_ANSWER = {
    "shipper_name": "Hansung Kitchenware Co., Ltd.",
    "shipper_address": "27 Gasan Digital 1-ro, Geumcheon-gu, Seoul 08505, Korea",
    "consignee_name": "VN Home Supplies Co., Ltd.",
    "consignee_address": "789 Le Loi Street, District 1, Ho Chi Minh City, Vietnam",
    "notify_party": "VN Home Supplies Co., Ltd.",
    "port_of_loading": "Busan, Korea",
    "port_of_discharge": "Ho Chi Minh City, Vietnam",
    "vessel_name": "TBN",
    "sailing_date": "2026-04-01",
    "cargo_description": "Stainless Steel Frying Pan 28cm, Model HK-FP28, Non-stick Coating",
    "gross_weight_kg": 2000.0,
    "measurement_cbm": 3.50,
    "freight_terms": "Freight Collect",
    "special_instruction": "",
}

_LARGE_SI_ANSWER = {
    "shipper_name": "KoreSemi Inc.",
    "shipper_address": "150 Pangyo-ro, Bundang-gu, Seongnam-si, Gyeonggi-do 13494, Korea",
    "consignee_name": "To Order of Bank of China",
    "consignee_address": "Building 8, No.388 Zhangjiang Road, Pudong, Shanghai 201203, China",
    "notify_party": "Shanghai Digital Technology Co., Ltd.",
    "port_of_loading": "Busan, Korea",
    "port_of_discharge": "Shanghai, China",
    "vessel_name": "TBN",
    "sailing_date": "2026-04-15",
    "cargo_description": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800, RoHS Compliant",
    "gross_weight_kg": 500.0,
    "measurement_cbm": 2.00,
    "freight_terms": "Freight Prepaid",
    "special_instruction": "Static-sensitive cargo. Handle with care.",
}

_SMALL_SI_ANSWER = {
    "shipper_name": "K-Beauty Lab Co., Ltd.",
    "shipper_address": "12 Seongsu-ro, Seongdong-gu, Seoul 04780, Korea",
    "consignee_name": "Tokyo Beauty Import Inc.",
    "consignee_address": "3-5-7 Ginza, Chuo-ku, Tokyo 104-0061, Japan",
    "notify_party": "Tokyo Beauty Import Inc.",
    "port_of_loading": "Busan, Korea",
    "port_of_discharge": "Tokyo, Japan",
    "vessel_name": "TBN",
    "sailing_date": "2026-03-28",
    "cargo_description": "Premium Sheet Mask Set (10 types x 100ea), Hyaluronic Acid Formula",
    "gross_weight_kg": 350.0,
    "measurement_cbm": 1.80,
    "freight_terms": "Freight Collect",
    "special_instruction": "",
}

# 완전한 CI 참조 데이터 (DocViewerPanel 서류 템플릿 대응)
_NCS_CI_REF = {
    "invoice_no": "CI-2026-018", "invoice_date": "2026-03-15",
    "exporter_name": "Hansung Kitchenware Co., Ltd.",
    "exporter_address": "27 Gasan Digital 1-ro, Geumcheon-gu, Seoul 08505, Korea",
    "consignee_name": "VN Home Supplies Co., Ltd.",
    "consignee_address": "789 Le Loi Street, District 1, Ho Chi Minh City, Vietnam",
    "lc_no": "SC-2026-VN-018", "payment_terms": "T/T after shipment",
    "incoterms": "FOB", "country_of_origin": "Republic of Korea",
    "description": "Stainless Steel Frying Pan 28cm, Model HK-FP28, Non-stick Coating",
    "hs_code": "7323.93.1000", "quantity": 2000,
    "unit_price": 8.50, "total_amount": 17000.00, "currency": "USD",
}

_LARGE_CI_REF = {
    "invoice_no": "CI-2026-042", "invoice_date": "2026-03-20",
    "exporter_name": "KoreSemi Inc.",
    "exporter_address": "150 Pangyo-ro, Bundang-gu, Seongnam-si, Gyeonggi-do 13494, Korea",
    "consignee_name": "Shanghai Digital Technology Co., Ltd.",
    "consignee_address": "Building 8, No.388 Zhangjiang Road, Pudong, Shanghai 201203, China",
    "lc_no": "BOCHK/2026/LC/001589", "payment_terms": "L/C at sight",
    "incoterms": "CIF", "country_of_origin": "Republic of Korea",
    "description": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800, RoHS Compliant",
    "hs_code": "8542.32.1010", "quantity": 10000,
    "unit_price": 45.00, "total_amount": 450000.00, "currency": "USD",
}

_SMALL_CI_REF = {
    "invoice_no": "CI-2026-007", "invoice_date": "2026-03-12",
    "exporter_name": "K-Beauty Lab Co., Ltd.",
    "exporter_address": "12 Seongsu-ro, Seongdong-gu, Seoul 04780, Korea",
    "consignee_name": "Tokyo Beauty Import Inc.",
    "consignee_address": "3-5-7 Ginza, Chuo-ku, Tokyo 104-0061, Japan",
    "lc_no": "PO-2026-JP-1205", "payment_terms": "T/T in advance",
    "incoterms": "FOB", "country_of_origin": "Republic of Korea",
    "description": "Premium Sheet Mask Set (10 types x 100ea), Hyaluronic Acid Formula",
    "hs_code": "3304.99.1000", "quantity": 5000,
    "unit_price": 3.20, "total_amount": 16000.00, "currency": "USD",
}


def _si_ref_docs(ci_data):
    return [{"doc_type": "CI", "doc_name": "Commercial Invoice", "data": ci_data}]

def _si_feedbacks(who):
    return {
        "normal": {"from": who, "text": "S/I 확인했습니다. 포워더에게 전달하겠습니다."},
        "minor_error": {"from": who, "text": "S/I에 일부 수정이 필요합니다. CI/PL 정보와 대조해보세요."},
        "major_error": {"from": who, "text": "S/I에 중요한 오류가 있습니다. 선적항, 운임 조건 등을 다시 확인해주세요."},
    }

SI_SCENARIOS = [
    {
        "task_id": TASK_ID, "tier": "ncs", "career_level": "staff",
        "scenario_name": "S/I 작성 — NCS/사원",
        "scenario_text": "김과장: \"CI, PL 다 됐으니 이제 포워더한테 선적지시서(S/I) 보내야 해요. CI/PL 참고해서 S/I 작성해주세요. FOB 조건이니까 운임은 Collect로 하면 됩니다.\"",
        "situation_from": "manager", "time_pressure": False, "difficulty": 1, "version": "1.0", "industry": None,
        "task_specific_data": {"product_name": "스테인리스 프라이팬 28cm", "forwarder": "한진해운 부산지점"},
        "reference_docs": _si_ref_docs(_NCS_CI_REF),
        "answer_keys": _NCS_SI_ANSWER, "events": [], "feedbacks": _si_feedbacks("김과장"),
    },
    {
        "task_id": TASK_ID, "tier": "ncs", "career_level": "manager",
        "scenario_name": "S/I 작성 — NCS/과장",
        "scenario_text": "선적일이 임박했다. 포워더에게 S/I를 당일 중으로 전달해야 한다. CI/PL 데이터를 기반으로 S/I를 작성하라.",
        "situation_from": "system", "time_pressure": True, "difficulty": 4, "version": "1.0", "industry": None,
        "task_specific_data": {"product_name": "스테인리스 프라이팬 28cm", "forwarder": "한진해운 부산지점"},
        "reference_docs": _si_ref_docs(_NCS_CI_REF),
        "answer_keys": _NCS_SI_ANSWER, "events": [{"trigger": "on_load", "type": "time_pressure", "text": "포워더가 오늘 마감이라 S/I를 급히 요청합니다.", "requires_response": False}],
        "feedbacks": _si_feedbacks("김과장"),
    },
    {
        "task_id": TASK_ID, "tier": "large_corp", "career_level": "staff",
        "scenario_name": "S/I 작성 — 대기업/사원",
        "scenario_text": "이차장: \"상해 건 L/C 선적기일이 4월 말까지야. 포워더한테 S/I 넣어야 하니까 작성해줘. CIF 조건이니까 운임은 Prepaid야. Consignee는 L/C 건이라 'To Order of Bank of China'로 넣어.\"",
        "situation_from": "manager", "time_pressure": False, "difficulty": 2, "version": "1.0", "industry": "반도체",
        "task_specific_data": {"product_name": "DDR5 SDRAM 모듈", "forwarder": "Maersk Korea"},
        "reference_docs": _si_ref_docs(_LARGE_CI_REF),
        "answer_keys": _LARGE_SI_ANSWER, "events": [], "feedbacks": _si_feedbacks("이차장"),
    },
    {
        "task_id": TASK_ID, "tier": "small_corp", "career_level": "staff",
        "scenario_name": "S/I 작성 — 중소/사원",
        "scenario_text": "박대표: \"도쿄 건 빨리 포워더한테 연락해서 부킹 잡아야 해. S/I 작성해서 포워더 메일로 보내줘. CI/PL 참고하면 돼.\"",
        "situation_from": "manager", "time_pressure": False, "difficulty": 1, "version": "1.0", "industry": "화장품",
        "task_specific_data": {"product_name": "프리미엄 시트 마스크 세트", "forwarder": "범한판토스"},
        "reference_docs": _si_ref_docs(_SMALL_CI_REF),
        "answer_keys": _SMALL_SI_ANSWER, "events": [], "feedbacks": _si_feedbacks("박대표"),
    },
]


async def seed():
    async with async_session() as db:
        si_ids = (await db.execute(select(Scenario.id).where(Scenario.task_id == TASK_ID))).scalars().all()
        if si_ids:
            await db.execute(delete(TaskResult).where(TaskResult.scenario_id.in_(si_ids)))
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()

        for gt in SI_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        await db.flush()
        print(f"✅ {TASK_ID} GuideTexts: {len(SI_GUIDE_TEXTS)}개")

        for fm in SI_FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        await db.flush()
        print(f"✅ {TASK_ID} FieldMappings: {len(SI_FIELD_MAPPINGS)}개")

        for s in SI_SCENARIOS:
            db.add(Scenario(**s))
        await db.flush()
        print(f"✅ {TASK_ID} Scenarios: {len(SI_SCENARIOS)}개")

        await db.commit()
        print(f"🎉 {TASK_ID} 시딩 완료!")

if __name__ == "__main__":
    asyncio.run(seed())
