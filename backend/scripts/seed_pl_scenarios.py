"""Step 3.3: PL_001 시드 — 1 시나리오 + 39 가이드텍스트 + 5 필드매핑.

PL은 Tier/연차 차이가 미미하므로 시나리오 1종만 생성.
CI의 NCS 제품(스테인리스 프라이팬)을 기반으로 작성.

실행: docker-compose exec backend python -m scripts.seed_pl_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult


# ============================================================
# 1. 가이드 텍스트: 13 필드 × 3 레벨 = 39개
# ============================================================

PL_GUIDE_TEXTS = [
    # pl_no
    {"field_key": "pl_no", "guide_level": 3,
     "guide_text": "Packing List 번호를 입력하세요. 보통 대응하는 CI 번호에 맞춰 채번합니다. 예: CI-2026-018에 대한 PL이면 PL-2026-018. CI와 세트로 관리되므로 번호 체계를 맞추는 것이 좋습니다."},
    {"field_key": "pl_no", "guide_level": 2,
     "guide_text": "CI 번호에 맞춰 채번. 예: PL-2026-018."},
    {"field_key": "pl_no", "guide_level": 1,
     "guide_text": "CI 번호 참조 채번"},

    # pl_date
    {"field_key": "pl_date", "guide_level": 3,
     "guide_text": "PL 발행일을 입력하세요. 보통 CI와 같은 날짜로 발행합니다. 선적 전 발행이 일반적이며, B/L 발행일보다 앞서야 합니다. L/C 건은 서류 제출 기한 내여야 합니다."},
    {"field_key": "pl_date", "guide_level": 2,
     "guide_text": "CI와 동일 날짜. B/L 발행일 이전."},
    {"field_key": "pl_date", "guide_level": 1,
     "guide_text": "CI 발행일 참조"},

    # exporter_name
    {"field_key": "exporter_name", "guide_level": 3,
     "guide_text": "수출자(Seller) 상호를 입력하세요. CI의 Exporter와 정확히 일치해야 합니다. 사업자등록증 영문 상호 그대로 기재하세요. PL·CI·B/L에서 수출자 정보가 다르면 서류 불일치(Discrepancy)가 됩니다."},
    {"field_key": "exporter_name", "guide_level": 2,
     "guide_text": "CI의 Exporter와 일치 필수. 사업자등록증 영문 상호."},
    {"field_key": "exporter_name", "guide_level": 1,
     "guide_text": "CI 참조"},

    # consignee_name
    {"field_key": "consignee_name", "guide_level": 3,
     "guide_text": "수입자(Buyer/Consignee) 상호를 입력하세요. CI의 Consignee와 정확히 일치해야 합니다. 철자 하나라도 다르면 B/L 발행 시 문제가 됩니다. L/C 건은 L/C의 Applicant와도 일치 확인하세요."},
    {"field_key": "consignee_name", "guide_level": 2,
     "guide_text": "CI의 Consignee와 일치 필수."},
    {"field_key": "consignee_name", "guide_level": 1,
     "guide_text": "CI 참조"},

    # invoice_no
    {"field_key": "invoice_no", "guide_level": 3,
     "guide_text": "이 PL이 대응하는 CI의 Invoice 번호를 입력하세요. PL과 CI는 세트 서류이므로, Invoice No.로 연결됩니다. 앞서 작성한 CI의 번호를 정확히 기재하세요."},
    {"field_key": "invoice_no", "guide_level": 2,
     "guide_text": "대응하는 CI의 Invoice No. 기재."},
    {"field_key": "invoice_no", "guide_level": 1,
     "guide_text": "CI Invoice No."},

    # description
    {"field_key": "description", "guide_level": 3,
     "guide_text": "상품 설명을 입력하세요. CI의 Description과 일치해야 합니다. PL에서는 품명 외에 포장 방법(예: 'Packed in Carton Box')을 추가로 기재하기도 합니다. L/C 건은 L/C 품명과 정확히 일치해야 합니다."},
    {"field_key": "description", "guide_level": 2,
     "guide_text": "CI Description과 일치. 포장 방법 추가 가능."},
    {"field_key": "description", "guide_level": 1,
     "guide_text": "CI 품명 참조"},

    # quantity
    {"field_key": "quantity", "guide_level": 3,
     "guide_text": "총 수량을 입력하세요. CI의 Quantity와 정확히 일치해야 합니다. PL은 실제 포장된 수량이므로, CI 수량과 다르면 서류 불일치입니다. 선적 전 최종 수량을 확인하세요."},
    {"field_key": "quantity", "guide_level": 2,
     "guide_text": "CI Quantity와 일치 필수."},
    {"field_key": "quantity", "guide_level": 1,
     "guide_text": "CI 수량 확인"},

    # package_type
    {"field_key": "package_type", "guide_level": 3,
     "guide_text": "포장 유형을 선택하세요. Carton(골판지박스), Pallet(팔레트), Crate(나무상자), Drum(드럼통), Bag(포대), Bundle(묶음) 중 실제 포장 방식에 맞게 선택합니다. 일반 공산품은 대부분 Carton입니다."},
    {"field_key": "package_type", "guide_level": 2,
     "guide_text": "실제 포장에 맞게 선택. 일반 공산품은 Carton."},
    {"field_key": "package_type", "guide_level": 1,
     "guide_text": "포장 유형"},

    # total_packages
    {"field_key": "total_packages", "guide_level": 3,
     "guide_text": "총 포장 개수(박스 수)를 입력하세요. '총수량 ÷ 박스당 입수'로 계산합니다. 예: 2,000개 제품을 20개씩 포장하면 100 cartons. B/L에도 동일 수량이 기재되므로 정확히 계산하세요."},
    {"field_key": "total_packages", "guide_level": 2,
     "guide_text": "총수량 ÷ 박스당 입수. B/L과 일치 필수."},
    {"field_key": "total_packages", "guide_level": 1,
     "guide_text": "포장 수량 계산"},

    # net_weight_kg
    {"field_key": "net_weight_kg", "guide_level": 3,
     "guide_text": "순중량(Net Weight)을 KG 단위로 입력하세요. 포장재를 제외한 상품 자체의 무게입니다. '개당 무게 × 수량'으로 계산합니다. 예: 프라이팬 1개 0.9kg × 2,000개 = 1,800kg. 수출신고서에도 사용됩니다."},
    {"field_key": "net_weight_kg", "guide_level": 2,
     "guide_text": "상품 순중량. 개당 무게 × 수량."},
    {"field_key": "net_weight_kg", "guide_level": 1,
     "guide_text": "순중량(KG)"},

    # gross_weight_kg
    {"field_key": "gross_weight_kg", "guide_level": 3,
     "guide_text": "총중량(Gross Weight)을 KG 단위로 입력하세요. 포장재 무게를 포함한 전체 무게입니다. Net Weight + 포장재 중량으로 계산합니다. B/L, 수출신고서에도 총중량이 기재되므로 정확히 계산하세요. 선사에 신고하는 VGM(검증총중량)과도 관련됩니다."},
    {"field_key": "gross_weight_kg", "guide_level": 2,
     "guide_text": "Net Weight + 포장재. B/L·신고서에 사용."},
    {"field_key": "gross_weight_kg", "guide_level": 1,
     "guide_text": "총중량(KG)"},

    # shipping_marks
    {"field_key": "shipping_marks", "guide_level": 3,
     "guide_text": "포장 외부에 표시하는 식별 마크(화인)를 입력하세요. 통상 'N/M(No Marks)'이거나 바이어 지정 마크를 기재합니다. CI·PL·B/L에서 Shipping Marks가 모두 일치해야 합니다. L/C 건은 L/C에 지정된 마크와 동일해야 합니다."},
    {"field_key": "shipping_marks", "guide_level": 2,
     "guide_text": "포장 외부 마크. N/M 또는 바이어 지정. CI·BL과 일치."},
    {"field_key": "shipping_marks", "guide_level": 1,
     "guide_text": "화인 (CI·BL 일치)"},

    # measurement_cbm
    {"field_key": "measurement_cbm", "guide_level": 3,
     "guide_text": "용적(Measurement)을 CBM(Cubic Meter) 단위로 입력하세요. '가로(m) × 세로(m) × 높이(m) × 박스 수'로 계산합니다. 예: 0.40m × 0.35m × 0.25m × 100박스 = 3.5 CBM. 컨테이너 적재 계획(CLP)과 해상운임 산정에 사용됩니다."},
    {"field_key": "measurement_cbm", "guide_level": 2,
     "guide_text": "가로×세로×높이(m)×박스수. 운임 산정 기준."},
    {"field_key": "measurement_cbm", "guide_level": 1,
     "guide_text": "용적(CBM)"},
]

# ============================================================
# 2. 필드 매핑: PL 필드 ← CI 참조 출처
# ============================================================

PL_FIELD_MAPPINGS = [
    {"field_key": "exporter_name",  "source_doc": "CI", "source_field": "exporter_name",  "highlight_color": "yellow"},
    {"field_key": "consignee_name", "source_doc": "CI", "source_field": "consignee_name", "highlight_color": "blue"},
    {"field_key": "invoice_no",     "source_doc": "CI", "source_field": "invoice_no",     "highlight_color": "green"},
    {"field_key": "description",    "source_doc": "CI", "source_field": "description",    "highlight_color": "orange"},
    {"field_key": "quantity",       "source_doc": "CI", "source_field": "quantity",       "highlight_color": "orange"},
]


# ============================================================
# 3. 시나리오: 1종 (NCS 제품 기반, 범용)
# ============================================================
# PL은 Tier/연차 차이가 미미하므로 1종만 생성.
# NCS 스테인리스 프라이팬 2,000개 기준.
# 포장: 20개/Carton → 100 Cartons
# Net Weight: 0.9kg × 2,000 = 1,800 kg
# Gross Weight: 1,800 + (100 × 2.0kg 포장재) = 2,000 kg
# CBM: 0.40m × 0.35m × 0.25m × 100 = 3.50 CBM

PL_SCENARIOS = [
    {
        "task_id": "PL_001",
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "PL 작성 — 기본",
        "scenario_text": (
            "김과장: \"CI 보내준 거 확인했어요. 이제 Packing List 작성해주세요. "
            "프라이팬 2,000개를 Carton에 20개씩 포장했으니까, "
            "박스 수랑 중량 잘 계산해서 작성해줘요. "
            "CI 정보 참고하고, 무게는 제조팀에서 받은 스펙 확인하세요.\""
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": None,
        "task_specific_data": {
            "product_name": "스테인리스 프라이팬 28cm (HK-FP28)",
            "product_name_en": "Stainless Steel Frying Pan 28cm, Model HK-FP28",
            "packing_spec": "20 pcs per Carton",
            "unit_net_weight_kg": 0.9,
            "carton_weight_kg": 2.0,
            "carton_dimensions_cm": "40 × 35 × 25",
        },
        "reference_docs": [
            {
                "doc_type": "CI",
                "doc_name": "Commercial Invoice CI-2026-018",
                "data": {
                    "invoice_no": "CI-2026-018",
                    "invoice_date": "2026-03-15",
                    "exporter_name": "Hansung Kitchenware Co., Ltd.",
                    "exporter_address": "27 Gasan Digital 1-ro, Geumcheon-gu, Seoul 08505, Korea",
                    "consignee_name": "VN Home Supplies Co., Ltd.",
                    "consignee_address": "789 Le Loi Street, District 1, Ho Chi Minh City, Vietnam",
                    "lc_no": "SC-2026-VN-018",
                    "payment_terms": "T/T after shipment",
                    "incoterms": "FOB",
                    "country_of_origin": "Republic of Korea",
                    "description": "Stainless Steel Frying Pan 28cm, Model HK-FP28, Non-stick Coating",
                    "hs_code": "7323.93.1000",
                    "quantity": 2000,
                    "unit_price": 8.50,
                    "total_amount": 17000.00,
                    "currency": "USD",
                },
            },
        ],
        "answer_keys": {
            "pl_no": "PL-2026-018",
            "pl_date": "2026-03-15",
            "exporter_name": "Hansung Kitchenware Co., Ltd.",
            "consignee_name": "VN Home Supplies Co., Ltd.",
            "invoice_no": "CI-2026-018",
            "description": "Stainless Steel Frying Pan 28cm, Model HK-FP28, Non-stick Coating",
            "quantity": 2000,
            "package_type": "Carton",
            "total_packages": 100,
            "shipping_marks": "N/M",
            "net_weight_kg": 1800.0,
            "gross_weight_kg": 2000.0,
            "measurement_cbm": 3.50,
        },
        "events": [],
        "feedbacks": {
            "normal": {
                "from": "김과장",
                "text": "PL 확인했어요. 중량이랑 CBM 정확하네요. 다음은 S/I(선적지시서) 작성해주세요.",
            },
            "minor_error": {
                "from": "김과장",
                "text": "중량이나 박스 수가 좀 안 맞는 것 같은데, 다시 계산해보세요. CI 수량이랑도 맞는지 확인해주세요.",
            },
            "major_error": {
                "from": "김과장",
                "text": "PL에 빠진 항목이 있거나 CI 정보랑 다릅니다. 수출서류는 CI·PL·B/L이 전부 일치해야 해요. 수정해주세요.",
            },
        },
    },
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 PL_001 관련 데이터 삭제 ──
        pl_scenario_ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == "PL_001")
        )).scalars().all()
        if pl_scenario_ids:
            await db.execute(
                delete(TaskResult).where(TaskResult.scenario_id.in_(pl_scenario_ids))
            )
        await db.execute(delete(Scenario).where(Scenario.task_id == "PL_001"))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == "PL_001"))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == "PL_001"))
        await db.flush()
        print("🗑️  기존 PL_001 시나리오/가이드/매핑 삭제 완료")

        # ── 2. 가이드 텍스트 삽입 ──
        for gt in PL_GUIDE_TEXTS:
            obj = TaskGuideText(task_id="PL_001", **gt)
            db.add(obj)
        await db.flush()
        print(f"✅ TaskGuideTexts: {len(PL_GUIDE_TEXTS)}개 추가 (12필드 × 3레벨)")

        # ── 3. 필드 매핑 삽입 ──
        for fm in PL_FIELD_MAPPINGS:
            obj = TaskFieldMapping(task_id="PL_001", **fm)
            db.add(obj)
        await db.flush()
        print(f"✅ TaskFieldMappings: {len(PL_FIELD_MAPPINGS)}개 추가")

        # ── 4. 시나리오 삽입 ──
        for s_data in PL_SCENARIOS:
            scenario = Scenario(**s_data)
            db.add(scenario)
        await db.flush()
        print(f"✅ Scenarios: {len(PL_SCENARIOS)}개 추가")

        await db.commit()

        # ── 5. 요약 ──
        print(f"\n🎉 Step 3.3 PL_001 시딩 완료!")
        print(f"   TaskGuideTexts: {len(PL_GUIDE_TEXTS)}개")
        print(f"   TaskFieldMappings: {len(PL_FIELD_MAPPINGS)}개")
        print(f"   Scenarios: {len(PL_SCENARIOS)}개")


if __name__ == "__main__":
    asyncio.run(seed())
