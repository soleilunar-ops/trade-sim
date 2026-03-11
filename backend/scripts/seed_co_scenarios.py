"""CO_001 시드 — 2 시나리오 + 30 가이드텍스트 + 2 필드매핑.

C/O(원산지증명서) 발급 태스크.
NCS(베트남 주방용품, 한-아세안 AK Form) + Large(중국 반도체, 한-중 FTA).
레이아웃: FormPanel(50%) + DocViewerPanel(50%). 사용자가 C/O 양식을 작성.

실행: docker-compose exec backend python -m scripts.seed_co_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "CO_001"


# ============================================================
# 1. 가이드 텍스트: 10 필드 x 3 레벨 = 30개
# ============================================================
# Lv3 = 상세 (사원용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

CO_GUIDE_TEXTS = [
    # certificate_no
    {"field_key": "certificate_no", "guide_level": 3,
     "guide_text": "원산지증명서 번호를 입력하세요. 협정별 채번 형식이 다릅니다. 한-아세안은 'KR-AK-연도-일련번호', 한-중은 'KR-CN-연도-일련번호' 형식입니다. 대한상공회의소 또는 관세청에서 부여한 번호를 기재하세요."},
    {"field_key": "certificate_no", "guide_level": 2,
     "guide_text": "협정별 채번 형식 확인. 한-아세안: KR-AK-연도-번호, 한-중: KR-CN-연도-번호."},
    {"field_key": "certificate_no", "guide_level": 1,
     "guide_text": "협정별 채번 규칙 참조"},

    # agreement_type
    {"field_key": "agreement_type", "guide_level": 3,
     "guide_text": "해당 거래에 적용되는 FTA 협정을 선택하세요. 수입국에 따라 적용 가능한 협정이 달라집니다. 베트남은 한-아세안 또는 RCEP, 중국은 한-중 FTA 또는 RCEP, EU는 한-EU FTA, 미국은 한-미 FTA가 적용됩니다. 바이어가 요청한 협정과 일치해야 합니다."},
    {"field_key": "agreement_type", "guide_level": 2,
     "guide_text": "수입국별 적용 협정 확인. 바이어 요청 협정과 일치."},
    {"field_key": "agreement_type", "guide_level": 1,
     "guide_text": "수입국별 협정 선택"},

    # exporter_name
    {"field_key": "exporter_name", "guide_level": 3,
     "guide_text": "수출자(발급 신청인)의 정식 영문 상호를 입력하세요. 사업자등록증 영문 상호와 정확히 일치해야 합니다. 'Co., Ltd.' 등 법인 형태도 빠짐없이 기재하세요. CI의 Exporter와 동일해야 합니다."},
    {"field_key": "exporter_name", "guide_level": 2,
     "guide_text": "사업자등록증 영문 상호. CI의 Exporter와 일치 필수."},
    {"field_key": "exporter_name", "guide_level": 1,
     "guide_text": "CI Exporter 참조"},

    # consignee_name
    {"field_key": "consignee_name", "guide_level": 3,
     "guide_text": "수입자(Consignee)의 정식 영문 상호를 입력하세요. CI의 Consignee와 정확히 일치해야 합니다. C/O상 수입자 정보가 CI와 다르면 수입국 통관 시 FTA 특혜 적용이 거부될 수 있습니다."},
    {"field_key": "consignee_name", "guide_level": 2,
     "guide_text": "CI Consignee와 일치 필수. 불일치 시 특혜 거부 가능."},
    {"field_key": "consignee_name", "guide_level": 1,
     "guide_text": "CI Consignee 참조"},

    # producer
    {"field_key": "producer", "guide_level": 3,
     "guide_text": "제조자(Producer/Manufacturer) 정보를 입력하세요. 자사 생산이면 수출자와 동일하게 기재하고 '(자사 생산)' 또는 'Same as exporter'를 표기합니다. 외주 생산이면 실제 제조업체명을 기재하세요. OC(거래명세서)의 supplier 정보를 참조하세요."},
    {"field_key": "producer", "guide_level": 2,
     "guide_text": "자사 생산이면 수출자와 동일. OC의 supplier 참조."},
    {"field_key": "producer", "guide_level": 1,
     "guide_text": "OC supplier 참조"},

    # product_name
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "상품명을 영문으로 정확히 기재하세요. CI의 Description과 일치하는 것이 원칙입니다. HS코드 품목분류와 부합하는 명칭이어야 하며, 원산지 판정에 영향을 줄 수 있으므로 구체적으로 작성하세요. 모델명, 규격 등을 포함합니다."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "CI Description과 일치. HS코드 품목분류와 부합."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "CI 품명 참조"},

    # hs_code
    {"field_key": "hs_code", "guide_level": 3,
     "guide_text": "HS코드 10자리를 입력하세요 (예: 7323.93.0000). C/O의 HS코드는 수출국 기준 코드를 기재합니다. CI, 수출신고서의 HS코드와 일치해야 합니다. 잘못 기재하면 수입국에서 원산지 검증 대상이 될 수 있으므로 정확하게 기재하세요."},
    {"field_key": "hs_code", "guide_level": 2,
     "guide_text": "10자리. CI/수출신고서와 일치. 수출국 기준 코드."},
    {"field_key": "hs_code", "guide_level": 1,
     "guide_text": "CI HS코드 참조"},

    # origin_criteria
    {"field_key": "origin_criteria", "guide_level": 3,
     "guide_text": "원산지 결정기준을 선택하세요. WO=완전생산(원재료부터 국내 생산), RVC=부가가치기준(역내 부가가치 비율 충족), CTC=세번변경기준(원재료→완제품 HS코드 변경), SP=특정공정기준. 해당 품목의 FTA 협정별 원산지 결정기준을 확인하세요."},
    {"field_key": "origin_criteria", "guide_level": 2,
     "guide_text": "WO/RVC/CTC/SP 중 선택. 품목별 협정 기준 확인."},
    {"field_key": "origin_criteria", "guide_level": 1,
     "guide_text": "협정별 기준 확인"},

    # fob_value
    {"field_key": "fob_value", "guide_level": 3,
     "guide_text": "FOB 가격(USD)을 입력하세요. C/O에 기재하는 금액은 FOB 기준입니다. CI가 CIF 조건이면 운임과 보험료를 제외한 FOB 가격을 산출해야 합니다. CI가 FOB 조건이면 CI 금액을 그대로 기재하면 됩니다."},
    {"field_key": "fob_value", "guide_level": 2,
     "guide_text": "FOB 기준 금액. CIF 조건이면 운임·보험료 제외."},
    {"field_key": "fob_value", "guide_level": 1,
     "guide_text": "FOB 금액"},

    # issue_date
    {"field_key": "issue_date", "guide_level": 3,
     "guide_text": "C/O 발급일을 입력하세요. 선적일 이전 또는 선적일에 발급하는 것이 원칙입니다. 선적 후 발급(소급발급)은 별도 절차가 필요하며, 협정에 따라 소급발급 기한이 다릅니다. 한-아세안은 선적 후 3일 이내, 한-중은 선적 후 발급 불가가 원칙입니다."},
    {"field_key": "issue_date", "guide_level": 2,
     "guide_text": "선적일 이전 발급 원칙. 소급발급 시 협정별 기한 확인."},
    {"field_key": "issue_date", "guide_level": 1,
     "guide_text": "선적일 전후 발급"},
]


# ============================================================
# 2. 필드 매핑: CO 필드 ← OC_001 참조 출처
# ============================================================
# OC_LETTER(거래명세서)에서 producer, hs_code를 참조

CO_FIELD_MAPPINGS = [
    {"field_key": "producer", "source_doc": "OC_LETTER", "source_field": "supplier_name", "highlight_color": "yellow"},
    {"field_key": "hs_code",  "source_doc": "OC_LETTER", "source_field": "hs_code",       "highlight_color": "blue"},
]


# ============================================================
# 3. 시나리오: 2종 (NCS 사원 + Large 사원)
# ============================================================

# --- 공통 헬퍼 ---
def _make_scenario(tier, career, name, text, situation_from, time_pressure,
                   difficulty, industry, task_data, ref_docs, answer_keys, events, feedbacks):
    return {
        "task_id": TASK_ID,
        "tier": tier,
        "career_level": career,
        "scenario_name": name,
        "scenario_text": text,
        "situation_from": situation_from,
        "time_pressure": time_pressure,
        "difficulty": difficulty,
        "version": "1.0",
        "industry": industry,
        "task_specific_data": task_data,
        "reference_docs": ref_docs,
        "answer_keys": answer_keys,
        "events": events,
        "feedbacks": feedbacks,
    }


# ── NCS (베트남 주방용품) — 한-아세안 FTA C/O (AK Form) ──

_NCS_REF_DOCS = [
    {
        "doc_type": "CO_FORM",
        "doc_name": "Certificate of Origin (AK Form) — Blank Template",
        "data": {
            "form_type": "AK Form (한-아세안 FTA)",
            "fields": [
                {"label": "Reference No.", "key": "certificate_no", "value": ""},
                {"label": "Applicable FTA Agreement", "key": "agreement_type", "value": ""},
                {"label": "Exporter (Name & Address)", "key": "exporter_name", "value": ""},
                {"label": "Consignee (Name & Address)", "key": "consignee_name", "value": ""},
                {"label": "Producer / Manufacturer", "key": "producer", "value": ""},
                {"label": "Description of Goods", "key": "product_name", "value": ""},
                {"label": "HS Code", "key": "hs_code", "value": ""},
                {"label": "Origin Criteria", "key": "origin_criteria", "value": ""},
                {"label": "FOB Value (USD)", "key": "fob_value", "value": ""},
                {"label": "Date of Issue", "key": "issue_date", "value": ""},
            ],
            "instructions": "아래 항목을 CI, 계약서, OC 정보를 참조하여 빠짐없이 기재하세요.",
        },
    },
    {
        "doc_type": "OC_LETTER",
        "doc_name": "거래명세서 (OC) — Hansung Kitchenware",
        "data": {
            "supplier_name": "한성키친웨어 (자사 생산)",
            "supplier_name_en": "Hansung Kitchenware Co., Ltd. (In-house Production)",
            "hs_code": "7323.93.0000",
            "product_name": "Stainless Steel Frying Pan 28cm",
            "material_origin": "Korea (국산 STS304 스테인리스강)",
            "rvc_ratio": "68%",
            "origin_country": "Republic of Korea",
        },
    },
    {
        "doc_type": "CI",
        "doc_name": "Commercial Invoice CI-2026-018",
        "data": {
            "invoice_no": "CI-2026-018",
            "exporter_name": "Hansung Kitchenware Co., Ltd.",
            "exporter_address": "27 Gasan Digital 1-ro, Geumcheon-gu, Seoul 08505, Korea",
            "consignee_name": "Saigon Cookware Trading",
            "consignee_address": "456 Nguyen Hue Blvd, District 1, Ho Chi Minh City, Vietnam",
            "product_name": "Stainless Steel Frying Pan 28cm",
            "hs_code": "7323.93.0000",
            "quantity": 5000,
            "unit_price": 8.50,
            "total_amount": 42500.00,
            "incoterms": "FOB",
            "currency": "USD",
            "shipment_date": "2026-04-05",
        },
    },
]

_NCS_ANSWER_KEYS = {
    "certificate_no": "KR-AK-2026-00123",
    "agreement_type": "한-아세안",
    "exporter_name": "Hansung Kitchenware Co., Ltd.",
    "consignee_name": "Saigon Cookware Trading",
    "producer": "한성키친웨어 (자사 생산)",
    "product_name": "Stainless Steel Frying Pan 28cm",
    "hs_code": "7323.93.0000",
    "origin_criteria": "RVC",
    "fob_value": "42500",
    "issue_date": "2026-04-01",
}

_NCS_TASK_DATA = {
    "buyer_company": "Saigon Cookware Trading",
    "buyer_country": "Vietnam",
    "seller_company": "Hansung Kitchenware Co., Ltd.",
    "product_name": "스테인리스 프라이팬 28cm",
    "product_name_en": "Stainless Steel Frying Pan 28cm",
    "fta_agreement": "한-아세안 FTA",
    "co_form_type": "AK Form",
}


# ── Large Corp (중국 반도체) — 한-중 FTA C/O ──

_LARGE_REF_DOCS = [
    {
        "doc_type": "CO_FORM",
        "doc_name": "Certificate of Origin (한-중 FTA) — Blank Template",
        "data": {
            "form_type": "한-중 FTA C/O",
            "fields": [
                {"label": "Reference No.", "key": "certificate_no", "value": ""},
                {"label": "Applicable FTA Agreement", "key": "agreement_type", "value": ""},
                {"label": "Exporter (Name & Address)", "key": "exporter_name", "value": ""},
                {"label": "Consignee (Name & Address)", "key": "consignee_name", "value": ""},
                {"label": "Producer / Manufacturer", "key": "producer", "value": ""},
                {"label": "Description of Goods", "key": "product_name", "value": ""},
                {"label": "HS Code", "key": "hs_code", "value": ""},
                {"label": "Origin Criteria", "key": "origin_criteria", "value": ""},
                {"label": "FOB Value (USD)", "key": "fob_value", "value": ""},
                {"label": "Date of Issue", "key": "issue_date", "value": ""},
            ],
            "instructions": "아래 항목을 CI, 계약서, OC 정보를 참조하여 빠짐없이 기재하세요.",
        },
    },
    {
        "doc_type": "OC_LETTER",
        "doc_name": "거래명세서 (OC) — KoreSemi",
        "data": {
            "supplier_name": "KoreSemi Inc. (자사 팹 생산)",
            "supplier_name_en": "KoreSemi Inc. (In-house Fab Production)",
            "hs_code": "8542.32.0000",
            "product_name": "DDR5 SDRAM Module 16GB",
            "material_origin": "Korea (국산 웨이퍼 + 패키징)",
            "rvc_ratio": "72%",
            "origin_country": "Republic of Korea",
        },
    },
    {
        "doc_type": "CI",
        "doc_name": "Commercial Invoice CI-2026-SH-042",
        "data": {
            "invoice_no": "CI-2026-SH-042",
            "exporter_name": "KoreSemi Inc.",
            "exporter_address": "150 Pangyo-ro, Bundang-gu, Seongnam-si, Gyeonggi-do 13494, Korea",
            "consignee_name": "Shanghai Digital Technology Co., Ltd.",
            "consignee_address": "Building 8, No.388 Zhangjiang Road, Pudong, Shanghai 201203, China",
            "product_name": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800",
            "hs_code": "8542.32.0000",
            "quantity": 10000,
            "unit_price": 45.00,
            "total_amount": 450000.00,
            "incoterms": "CIF",
            "insurance": 900.00,
            "freight": 3600.00,
            "fob_value": 445500.00,
            "currency": "USD",
            "shipment_date": "2026-04-25",
        },
    },
]

_LARGE_ANSWER_KEYS = {
    "certificate_no": "KR-CN-2026-00587",
    "agreement_type": "한-중",
    "exporter_name": "KoreSemi Inc.",
    "consignee_name": "Shanghai Digital Technology Co., Ltd.",
    "producer": "KoreSemi Inc. (자사 팹 생산)",
    "product_name": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800",
    "hs_code": "8542.32.0000",
    "origin_criteria": "RVC",
    "fob_value": "445500",
    "issue_date": "2026-04-20",
}

_LARGE_TASK_DATA = {
    "buyer_company": "Shanghai Digital Technology Co., Ltd.",
    "buyer_country": "China",
    "seller_company": "KoreSemi Inc.",
    "product_name": "DDR5 SDRAM 모듈 16GB (KS-D5-16G-4800)",
    "product_name_en": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800",
    "fta_agreement": "한-중 FTA",
    "co_form_type": "한-중 FTA C/O",
}


# ── 시나리오별 피드백 ──

def _feedbacks_ncs():
    return {
        "normal": {
            "from": "김과장",
            "text": "C/O 확인했어요. 협정 유형이랑 HS코드 정확하게 잘 기재했네요. 대한상의에 접수 진행할게요.",
        },
        "minor_error": {
            "from": "김과장",
            "text": "대부분 잘 작성했는데, 일부 항목이 CI 정보랑 안 맞는 것 같아요. 한 번 더 대조해보세요.",
        },
        "major_error": {
            "from": "김과장",
            "text": "C/O에 누락된 항목이 있거나 HS코드가 틀려요. 이대로 제출하면 바이어 통관에서 FTA 특혜가 거부돼요. 수정해주세요.",
        },
    }


def _feedbacks_large():
    return {
        "normal": {
            "from": "이차장",
            "text": "C/O 확인 완료. FOB 금액 산출도 정확하네요. 원산지증명서 발급 신청 올려주세요.",
        },
        "minor_error": {
            "from": "이차장",
            "text": "FOB 금액 산출이나 HS코드에 약간 차이가 보여요. CIF 조건이니까 운임·보험료 제외 금액 다시 확인해보세요.",
        },
        "major_error": {
            "from": "이차장",
            "text": "협정 유형이 잘못되었거나 HS코드가 CI와 다릅니다. 한-중 FTA 조건 다시 확인하고 수정하세요. 이대로 제출하면 원산지 검증에 걸립니다.",
        },
    }


# ── 2개 시나리오 생성 (NCS 사원 + Large 사원) ──

CO_SCENARIOS = [
    # === NCS ===
    _make_scenario(
        tier="ncs", career="staff",
        name="C/O 발급 — NCS/사원",
        text=(
            "한성키친웨어 수출팀 신입사원. 김과장이 베트남 바이어 Saigon Cookware Trading에 "
            "스테인리스 프라이팬 5,000개를 FOB 조건으로 수출하는 건에 대해 "
            "'이번에 한-아세안 FTA C/O 발급해야 하니까, CI랑 거래명세서(OC) 보고 "
            "원산지증명서 양식 작성해줄래요? AK Form이에요.'라고 지시했다."
        ),
        situation_from="manager", time_pressure=False, difficulty=2, industry="주방용품",
        task_data=_NCS_TASK_DATA, ref_docs=_NCS_REF_DOCS,
        answer_keys=_NCS_ANSWER_KEYS, events=[],
        feedbacks=_feedbacks_ncs(),
    ),

    # === Large Corp ===
    _make_scenario(
        tier="large_corp", career="staff",
        name="C/O 발급 — 대기업/사원",
        text=(
            "코어세미(반도체 제조사) 해외영업팀 신입. 이차장이 '상해 Digital Technology 건 "
            "한-중 FTA C/O 발급해야 해. CI가 CIF 조건이니까 FOB 금액 산출 잘 해야 돼. "
            "거래명세서(OC)에 제조자 정보랑 HS코드 있으니까 참고하고, "
            "원산지증명서 양식 작성해서 보여줘.'라고 지시했다."
        ),
        situation_from="manager", time_pressure=False, difficulty=3, industry="반도체",
        task_data=_LARGE_TASK_DATA, ref_docs=_LARGE_REF_DOCS,
        answer_keys=_LARGE_ANSWER_KEYS, events=[],
        feedbacks=_feedbacks_large(),
    ),
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 CO_001 관련 데이터 삭제 (task_results FK 먼저) ──
        co_scenario_ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == TASK_ID)
        )).scalars().all()
        if co_scenario_ids:
            await db.execute(
                delete(TaskResult).where(TaskResult.scenario_id.in_(co_scenario_ids))
            )
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()
        print("기존 CO_001 시나리오/가이드/매핑 삭제 완료")

        # ── 2. 가이드 텍스트 삽입 ──
        for gt in CO_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        await db.flush()
        print(f"TaskGuideTexts: {len(CO_GUIDE_TEXTS)}개 추가 (10필드 x 3레벨)")

        # ── 3. 필드 매핑 삽입 ──
        for fm in CO_FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        await db.flush()
        print(f"TaskFieldMappings: {len(CO_FIELD_MAPPINGS)}개 추가")

        # ── 4. 시나리오 삽입 ──
        for s_data in CO_SCENARIOS:
            db.add(Scenario(**s_data))
        await db.flush()
        print(f"Scenarios: {len(CO_SCENARIOS)}개 추가")

        await db.commit()

        # ── 5. 요약 ──
        print(f"\nCO_001 시딩 완료!")
        print(f"   TaskGuideTexts: {len(CO_GUIDE_TEXTS)}개")
        print(f"   TaskFieldMappings: {len(CO_FIELD_MAPPINGS)}개")
        print(f"   Scenarios: {len(CO_SCENARIOS)}개")
        print(f"\n시나리오 목록:")
        for s in CO_SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
