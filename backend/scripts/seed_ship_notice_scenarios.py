"""Step 3.7: SHIP_NOTICE_001 시드 — 1 시나리오 + 21 가이드텍스트 + 4 필드매핑.

선적통지는 EmailEditorPanel 중심. Tier/연차 차이 없음 → 1종.
실행: docker-compose exec backend python -m scripts.seed_ship_notice_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "SHIP_NOTICE_001"

SHIP_GUIDE_TEXTS = [
    {"field_key": "bl_no", "guide_level": 3, "guide_text": "B/L 번호를 입력하세요. 선적 완료 후 발행된 B/L의 번호입니다. 바이어가 화물 추적에 사용합니다."},
    {"field_key": "bl_no", "guide_level": 2, "guide_text": "B/L 번호. 바이어 화물 추적용."},
    {"field_key": "bl_no", "guide_level": 1, "guide_text": "B/L No."},

    {"field_key": "vessel_name", "guide_level": 3, "guide_text": "선박명을 입력하세요. B/L에 기재된 선박명과 일치해야 합니다. Voyage No.도 함께 기재합니다."},
    {"field_key": "vessel_name", "guide_level": 2, "guide_text": "B/L 선박명 + Voyage No."},
    {"field_key": "vessel_name", "guide_level": 1, "guide_text": "B/L 참조"},

    {"field_key": "sailing_date", "guide_level": 3, "guide_text": "출항일(ETD)을 입력하세요. 실제 선적 완료 후의 출항 날짜입니다. B/L의 On Board Date를 참조하세요."},
    {"field_key": "sailing_date", "guide_level": 2, "guide_text": "실제 출항일. B/L On Board Date 참조."},
    {"field_key": "sailing_date", "guide_level": 1, "guide_text": "출항일"},

    {"field_key": "eta", "guide_level": 3, "guide_text": "도착예정일(ETA)을 입력하세요. 선사 스케줄에서 확인합니다. 바이어가 입항 준비를 위해 필요한 정보입니다."},
    {"field_key": "eta", "guide_level": 2, "guide_text": "도착예정일. 선사 스케줄 확인."},
    {"field_key": "eta", "guide_level": 1, "guide_text": "ETA"},

    {"field_key": "description", "guide_level": 3, "guide_text": "화물 설명을 간략히 입력하세요. CI/B/L의 품명을 참조합니다."},
    {"field_key": "description", "guide_level": 2, "guide_text": "CI/B/L 품명 참조."},
    {"field_key": "description", "guide_level": 1, "guide_text": "품명"},

    {"field_key": "quantity", "guide_level": 3, "guide_text": "선적 수량을 입력하세요. CI/B/L 수량과 일치해야 합니다."},
    {"field_key": "quantity", "guide_level": 2, "guide_text": "CI/B/L 수량 일치."},
    {"field_key": "quantity", "guide_level": 1, "guide_text": "수량"},

    {"field_key": "total_amount", "guide_level": 3, "guide_text": "총 금액을 입력하세요. CI의 Total Amount와 일치합니다."},
    {"field_key": "total_amount", "guide_level": 2, "guide_text": "CI Total Amount."},
    {"field_key": "total_amount", "guide_level": 1, "guide_text": "CI 금액"},
]

SHIP_FIELD_MAPPINGS = [
    {"field_key": "bl_no",       "source_doc": "BL", "source_field": "bl_no",       "highlight_color": "green"},
    {"field_key": "vessel_name", "source_doc": "BL", "source_field": "vessel_name", "highlight_color": "green"},
    {"field_key": "description", "source_doc": "CI", "source_field": "description", "highlight_color": "orange"},
    {"field_key": "quantity",    "source_doc": "CI", "source_field": "quantity",    "highlight_color": "orange"},
]

SHIP_SCENARIOS = [{
    "task_id": TASK_ID, "tier": "ncs", "career_level": "staff",
    "scenario_name": "선적통지 작성 — 기본",
    "scenario_text": "김과장: \"선적 완료됐어요. 바이어한테 선적통지(Shipping Advice) 이메일 보내주세요. B/L 번호, 선박명, 출항일, 도착예정일 꼭 포함시키고요.\"",
    "situation_from": "manager", "time_pressure": False, "difficulty": 1, "version": "1.0", "industry": None,
    "task_specific_data": {"product_name": "스테인리스 프라이팬 28cm", "email_to": "buyer@vnhome.vn"},
    "reference_docs": [
        {"doc_type": "BL", "doc_name": "B/L HJSCBUS0326001", "data": {
            "bl_no": "HJSCBUS0326001", "date_of_issue": "2026-04-01",
            "shipper": "Hansung Kitchenware Co., Ltd.",
            "consignee": "VN Home Supplies Co., Ltd.",
            "notify_party": "VN Home Supplies Co., Ltd.",
            "vessel_name": "EVER GIVEN", "voyage_no": "V.001E",
            "port_of_loading": "Busan, Korea", "port_of_discharge": "Ho Chi Minh City, Vietnam",
            "description": "Stainless Steel Frying Pan 28cm, Model HK-FP28, Non-stick Coating",
            "hs_code": "7323.93.1000", "quantity": 2000,
            "gross_weight_kg": 2000.0, "measurement_cbm": 3.50,
            "freight_terms": "Freight Collect",
        }},
        {"doc_type": "CI", "doc_name": "Commercial Invoice CI-2026-018", "data": {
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
        }},
    ],
    "answer_keys": {
        "bl_no": "HJSCBUS0326001", "vessel_name": "EVER GIVEN V.001E",
        "sailing_date": "2026-04-01", "eta": "2026-04-10",
        "description": "Stainless Steel Frying Pan 28cm, Model HK-FP28",
        "quantity": 2000, "total_amount": 17000.00,
    },
    "events": [],
    "feedbacks": {
        "normal": {"from": "김과장", "text": "선적통지 잘 작성했어요. 바이어한테 발송하겠습니다."},
        "minor_error": {"from": "김과장", "text": "일부 정보가 빠졌거나 다른 것 같아요. B/L 정보 다시 확인해주세요."},
        "major_error": {"from": "김과장", "text": "필수 정보가 누락되었습니다. B/L 번호, 선박명, 출항일은 반드시 포함해야 해요."},
    },
}]


async def seed():
    async with async_session() as db:
        ids = (await db.execute(select(Scenario.id).where(Scenario.task_id == TASK_ID))).scalars().all()
        if ids:
            await db.execute(delete(TaskResult).where(TaskResult.scenario_id.in_(ids)))
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()
        for gt in SHIP_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        for fm in SHIP_FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        for s in SHIP_SCENARIOS:
            db.add(Scenario(**s))
        await db.commit()
        print(f"🎉 {TASK_ID} 시딩 완료! GuideTexts:{len(SHIP_GUIDE_TEXTS)}, Mappings:{len(SHIP_FIELD_MAPPINGS)}, Scenarios:{len(SHIP_SCENARIOS)}")

if __name__ == "__main__":
    asyncio.run(seed())
