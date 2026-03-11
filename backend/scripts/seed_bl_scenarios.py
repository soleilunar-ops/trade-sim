"""Step 3.6: BL_001 시드 — 6 시나리오 + 45 가이드텍스트 + 8 필드매핑.

B/L Draft 확인은 ComparePanel 중심. 연차별 오류 개수/난이도가 다름.
bl_error_design.json의 오류를 reference_docs에 삽입, answer_keys에 정답(CI/PL 기준) 기재.
실행: docker-compose exec backend python -m scripts.seed_bl_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "BL_001"

BL_GUIDE_TEXTS = [
    {"field_key": "bl_no", "guide_level": 3, "guide_text": "B/L 번호는 선사/포워더가 부여합니다. Draft에 기재된 번호를 확인만 하세요."},
    {"field_key": "bl_no", "guide_level": 2, "guide_text": "선사 부여 번호. 확인만."},
    {"field_key": "bl_no", "guide_level": 1, "guide_text": "확인"},

    {"field_key": "shipper", "guide_level": 3, "guide_text": "Shipper(수출자)가 CI의 Exporter와 일치하는지 확인하세요. 철자, 주소까지 정확히 대조합니다."},
    {"field_key": "shipper", "guide_level": 2, "guide_text": "CI Exporter와 대조. 철자 확인."},
    {"field_key": "shipper", "guide_level": 1, "guide_text": "CI 대조"},

    {"field_key": "consignee", "guide_level": 3, "guide_text": "Consignee가 CI와 일치하는지 확인하세요. L/C 건은 'To Order of 은행'인지 확인. 이름, 주소, 층수까지 꼼꼼히 대조합니다."},
    {"field_key": "consignee", "guide_level": 2, "guide_text": "CI Consignee 대조. 주소·층수 확인."},
    {"field_key": "consignee", "guide_level": 1, "guide_text": "CI 대조"},

    {"field_key": "notify_party", "guide_level": 3, "guide_text": "Notify Party가 S/I와 일치하는지 확인하세요. 통상 Consignee와 동일합니다."},
    {"field_key": "notify_party", "guide_level": 2, "guide_text": "S/I와 대조."},
    {"field_key": "notify_party", "guide_level": 1, "guide_text": "S/I 참조"},

    {"field_key": "vessel_name", "guide_level": 3, "guide_text": "선박명이 S/I의 선박명과 일치하는지 확인하세요. Voyage No.가 포함되어 있는지도 확인합니다(예: EVER GIVEN V.001E)."},
    {"field_key": "vessel_name", "guide_level": 2, "guide_text": "S/I 대조. Voyage No. 포함 확인."},
    {"field_key": "vessel_name", "guide_level": 1, "guide_text": "선명+항차"},

    {"field_key": "voyage_no", "guide_level": 3, "guide_text": "항차번호(Voyage No.)를 확인하세요. 선박명과 함께 기재됩니다."},
    {"field_key": "voyage_no", "guide_level": 2, "guide_text": "선명과 함께 확인."},
    {"field_key": "voyage_no", "guide_level": 1, "guide_text": "확인"},

    {"field_key": "port_of_loading", "guide_level": 3, "guide_text": "선적항이 CI/S/I와 일치하는지 확인하세요. 부산항이 인천항으로 잘못 기재되는 경우가 있습니다."},
    {"field_key": "port_of_loading", "guide_level": 2, "guide_text": "CI/S/I 선적항 대조."},
    {"field_key": "port_of_loading", "guide_level": 1, "guide_text": "CI 대조"},

    {"field_key": "port_of_discharge", "guide_level": 3, "guide_text": "양하항이 CI/S/I와 일치하는지 확인하세요."},
    {"field_key": "port_of_discharge", "guide_level": 2, "guide_text": "CI/S/I 양하항 대조."},
    {"field_key": "port_of_discharge", "guide_level": 1, "guide_text": "CI 대조"},

    {"field_key": "description", "guide_level": 3, "guide_text": "품명이 CI와 일치하는지 확인하세요. 약어 사용(Computer→Comp.)이나 품명 생략이 없는지 주의합니다."},
    {"field_key": "description", "guide_level": 2, "guide_text": "CI 품명 대조. 약어·생략 주의."},
    {"field_key": "description", "guide_level": 1, "guide_text": "CI 대조"},

    {"field_key": "hs_code", "guide_level": 3, "guide_text": "HS코드가 CI와 일치하는지 확인하세요. 끝 4자리까지 정확히 대조합니다."},
    {"field_key": "hs_code", "guide_level": 2, "guide_text": "CI HS코드 대조. 10자리 전체."},
    {"field_key": "hs_code", "guide_level": 1, "guide_text": "CI 대조"},

    {"field_key": "quantity", "guide_level": 3, "guide_text": "수량이 CI/PL과 일치하는지 확인하세요. B/L 수량이 CI와 다르면 Discrepancy입니다."},
    {"field_key": "quantity", "guide_level": 2, "guide_text": "CI/PL 수량 대조."},
    {"field_key": "quantity", "guide_level": 1, "guide_text": "CI 대조"},

    {"field_key": "gross_weight_kg", "guide_level": 3, "guide_text": "총중량이 PL과 일치하는지 확인하세요. 소수점 단위까지 정확히 대조합니다."},
    {"field_key": "gross_weight_kg", "guide_level": 2, "guide_text": "PL 총중량 대조. 소수점 확인."},
    {"field_key": "gross_weight_kg", "guide_level": 1, "guide_text": "PL 대조"},

    {"field_key": "measurement_cbm", "guide_level": 3, "guide_text": "용적이 PL과 일치하는지 확인하세요."},
    {"field_key": "measurement_cbm", "guide_level": 2, "guide_text": "PL CBM 대조."},
    {"field_key": "measurement_cbm", "guide_level": 1, "guide_text": "PL 대조"},

    {"field_key": "freight_terms", "guide_level": 3, "guide_text": "운임 조건이 인코텀즈와 일치하는지 확인하세요. FOB=Freight Collect, CIF=Freight Prepaid. 이 불일치는 실무에서 가장 흔한 오류 중 하나입니다."},
    {"field_key": "freight_terms", "guide_level": 2, "guide_text": "FOB=Collect, CIF=Prepaid. 인코텀즈 대조."},
    {"field_key": "freight_terms", "guide_level": 1, "guide_text": "인코텀즈 확인"},

    {"field_key": "date_of_issue", "guide_level": 3, "guide_text": "B/L 발행일이 실제 선적일과 일치하는지 확인하세요. On Board Date와 B/L Date가 다를 수 있습니다."},
    {"field_key": "date_of_issue", "guide_level": 2, "guide_text": "선적일과 대조. On Board Date 확인."},
    {"field_key": "date_of_issue", "guide_level": 1, "guide_text": "날짜 확인"},
]

BL_FIELD_MAPPINGS = [
    {"field_key": "shipper",          "source_doc": "CI", "source_field": "exporter_name",    "highlight_color": "yellow"},
    {"field_key": "consignee",        "source_doc": "CI", "source_field": "consignee_name",   "highlight_color": "blue"},
    {"field_key": "description",      "source_doc": "CI", "source_field": "description",      "highlight_color": "orange"},
    {"field_key": "hs_code",          "source_doc": "CI", "source_field": "hs_code",          "highlight_color": "orange"},
    {"field_key": "quantity",         "source_doc": "CI", "source_field": "quantity",          "highlight_color": "orange"},
    {"field_key": "gross_weight_kg",  "source_doc": "PL", "source_field": "gross_weight_kg",  "highlight_color": "orange"},
    {"field_key": "measurement_cbm",  "source_doc": "PL", "source_field": "measurement_cbm",  "highlight_color": "orange"},
    {"field_key": "port_of_loading",  "source_doc": "CI", "source_field": "port_of_loading",  "highlight_color": "green"},
]

# 정답: CI/PL 기준 정확한 B/L 데이터
_NCS_BL_CORRECT = {
    "bl_no": "HJSCBUS0326001", "shipper": "Hansung Kitchenware Co., Ltd.",
    "consignee": "VN Home Supplies Co., Ltd.",
    "notify_party": "VN Home Supplies Co., Ltd.",
    "vessel_name": "EVER GIVEN", "voyage_no": "V.001E",
    "port_of_loading": "Busan, Korea", "port_of_discharge": "Ho Chi Minh City, Vietnam",
    "description": "Stainless Steel Frying Pan 28cm, Model HK-FP28, Non-stick Coating",
    "hs_code": "7323.93.1000", "quantity": 2000,
    "gross_weight_kg": 2000.0, "measurement_cbm": 3.50,
    "freight_terms": "Freight Collect", "date_of_issue": "2026-04-01",
}

_LARGE_BL_CORRECT = {
    "bl_no": "MAEU0326SH042", "shipper": "KoreSemi Inc.",
    "consignee": "To Order of Bank of China",
    "notify_party": "Shanghai Digital Technology Co., Ltd.",
    "vessel_name": "MSC OSCAR", "voyage_no": "V.042E",
    "port_of_loading": "Busan, Korea", "port_of_discharge": "Shanghai, China",
    "description": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800, RoHS Compliant",
    "hs_code": "8542.32.1010", "quantity": 10000,
    "gross_weight_kg": 500.0, "measurement_cbm": 2.00,
    "freight_terms": "Freight Prepaid", "date_of_issue": "2026-04-15",
}

# 완전한 CI 참조 데이터 (DocViewerPanel 서류 템플릿 대응)
_NCS_CI_REF_DATA = {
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

_LARGE_CI_REF_DATA = {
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


def _bl_draft_with_errors(correct, error_level):
    """정답 데이터에 연차별 오류를 삽입한 B/L Draft 생성."""
    draft = dict(correct)
    if error_level == "staff":
        draft["consignee"] = draft["consignee"].replace("Co., Ltd.", "Co., Ldt.")  # typo
        draft["hs_code"] = draft["hs_code"][:-4] + "2000"  # 끝4자리 변경
        draft["quantity"] = int(draft["quantity"] * 1.04)  # 수량 4% 차이
        draft["port_of_loading"] = "Incheon, Korea"  # 선적항 오류
        draft["date_of_issue"] = "2026-04-06"  # 날짜 5일 차이
    elif error_level == "senior":
        draft["consignee"] = draft["consignee"].replace("Street", "St.")  # 주소 약어
        draft["gross_weight_kg"] = correct["gross_weight_kg"] + 0.5  # 소수점 차이
        draft["description"] = draft["description"].split(",")[0]  # 품명 축약
    elif error_level == "manager":
        # FOB인데 Prepaid, CIF인데 Collect — 인코텀즈 불일치
        if correct["freight_terms"] == "Freight Collect":
            draft["freight_terms"] = "Freight Prepaid"
        else:
            draft["freight_terms"] = "Freight Collect"
        draft["voyage_no"] = ""  # Voyage No. 누락
    return draft

def _bl_feedbacks(who):
    return {
        "normal": {"from": who, "text": "B/L Draft 확인 잘 했어요. 오류 없이 정확합니다. Original B/L 발행 진행하겠습니다."},
        "minor_error": {"from": who, "text": "일부 오류를 놓쳤어요. CI/PL이랑 다시 한 번 대조해보세요."},
        "major_error": {"from": who, "text": "중요한 오류를 발견하지 못했습니다. 선적항, 운임 조건 등 핵심 항목을 다시 확인하세요."},
    }

BL_SCENARIOS = []
for tier, correct, who, ci_ref in [
    ("ncs", _NCS_BL_CORRECT, "김과장", _NCS_CI_REF_DATA),
    ("large_corp", _LARGE_BL_CORRECT, "이차장", _LARGE_CI_REF_DATA),
]:
    for career in ["staff", "senior", "manager"]:
        draft = _bl_draft_with_errors(correct, career)
        d = {"staff": 1, "senior": 3, "manager": 5}[career]
        tp = career == "manager"
        events = [{"trigger": "on_load", "type": "time_pressure", "text": "선사에서 Original B/L 발행 전 최종 확인을 요청했습니다. 오늘 중 회신해야 합니다.", "requires_response": False}] if tp else []
        label = {"ncs": "NCS", "large_corp": "대기업"}[tier]
        cl = {"staff": "사원", "senior": "대리", "manager": "과장"}[career]
        BL_SCENARIOS.append({
            "task_id": TASK_ID, "tier": tier, "career_level": career,
            "scenario_name": f"B/L 확인 — {label}/{cl}",
            "scenario_text": f"포워더로부터 B/L Draft가 도착했습니다. CI, PL 데이터와 대조하여 오류가 있는지 확인하세요. 오류 발견 시 Amendment 요청 이메일을 작성하세요.",
            "situation_from": "forwarder", "time_pressure": tp, "difficulty": d,
            "version": "1.0", "industry": None,
            "task_specific_data": {"bl_draft": draft, "error_level": career},
            "reference_docs": [
                {"doc_type": "BL_DRAFT", "doc_name": "B/L Draft", "data": draft},
                {"doc_type": "CI", "doc_name": "Commercial Invoice", "data": ci_ref},
            ],
            "answer_keys": correct, "events": events, "feedbacks": _bl_feedbacks(who),
        })


async def seed():
    async with async_session() as db:
        ids = (await db.execute(select(Scenario.id).where(Scenario.task_id == TASK_ID))).scalars().all()
        if ids:
            await db.execute(delete(TaskResult).where(TaskResult.scenario_id.in_(ids)))
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()
        for gt in BL_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        for fm in BL_FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        for s in BL_SCENARIOS:
            db.add(Scenario(**s))
        await db.commit()
        print(f"🎉 {TASK_ID} 시딩 완료! GuideTexts:{len(BL_GUIDE_TEXTS)}, Mappings:{len(BL_FIELD_MAPPINGS)}, Scenarios:{len(BL_SCENARIOS)}")

if __name__ == "__main__":
    asyncio.run(seed())
