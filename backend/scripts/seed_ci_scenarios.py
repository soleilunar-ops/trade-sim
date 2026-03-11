"""Step 3.1: CI_001 완전체 시드 — 9 시나리오 + 45 가이드텍스트 + 필드매핑.

실행: docker-compose exec backend python -m scripts.seed_ci_scenarios
"""
import asyncio
import uuid
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult


# ============================================================
# 1. 가이드 텍스트: 15 필드 × 3 레벨 = 45개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

CI_GUIDE_TEXTS = [
    # invoice_no
    {"field_key": "invoice_no", "guide_level": 3,
     "guide_text": "회사 채번 규칙에 따라 Invoice 번호를 작성하세요. 예: CI-2026-001. 보통 'CI' 또는 'INV' + 연도 + 일련번호 형식입니다. PI 번호와 혼동하지 않도록 주의하세요."},
    {"field_key": "invoice_no", "guide_level": 2,
     "guide_text": "회사 채번 규칙 확인. CI 또는 INV + 연도 + 번호 형식."},
    {"field_key": "invoice_no", "guide_level": 1,
     "guide_text": "채번 규칙 참조"},

    # invoice_date
    {"field_key": "invoice_date", "guide_level": 3,
     "guide_text": "CI 발행일을 입력하세요. 보통 선적일 전후로 발행합니다. L/C 건은 L/C에 명시된 서류 제출 기한 내여야 합니다. 선적 전 발행이 일반적입니다."},
    {"field_key": "invoice_date", "guide_level": 2,
     "guide_text": "선적일 전후. L/C 건은 서류 제출 기한 확인."},
    {"field_key": "invoice_date", "guide_level": 1,
     "guide_text": "발행일"},

    # exporter_name
    {"field_key": "exporter_name", "guide_level": 3,
     "guide_text": "수출자(Seller)의 정식 영문 상호를 입력하세요. 사업자등록증의 영문 상호와 정확히 일치해야 합니다. 'Co., Ltd.' 등 법인 형태도 빠짐없이 기재하세요."},
    {"field_key": "exporter_name", "guide_level": 2,
     "guide_text": "사업자등록증 영문 상호. 법인 형태(Co., Ltd.) 포함."},
    {"field_key": "exporter_name", "guide_level": 1,
     "guide_text": "정식 영문 상호"},

    # exporter_address
    {"field_key": "exporter_address", "guide_level": 3,
     "guide_text": "수출자의 영문 주소를 입력하세요. 도로명+건물번호, 구/시, 우편번호, 국가 순서입니다. L/C 건은 L/C 기재 주소와 정확히 일치해야 합니다."},
    {"field_key": "exporter_address", "guide_level": 2,
     "guide_text": "영문 주소 전체. L/C 건은 L/C와 일치 필수."},
    {"field_key": "exporter_address", "guide_level": 1,
     "guide_text": "영문 주소"},

    # consignee_name
    {"field_key": "consignee_name", "guide_level": 3,
     "guide_text": "수입자(Buyer/Consignee)의 정식 영문 상호입니다. PI의 Buyer 정보를 참조하세요. L/C 건은 L/C의 Applicant와 일치해야 합니다. 철자 한 글자라도 다르면 B/L 발행 시 문제됩니다."},
    {"field_key": "consignee_name", "guide_level": 2,
     "guide_text": "PI의 Buyer 참조. L/C는 Applicant와 일치 필수."},
    {"field_key": "consignee_name", "guide_level": 1,
     "guide_text": "PI 참조"},

    # consignee_address
    {"field_key": "consignee_address", "guide_level": 3,
     "guide_text": "수입자의 영문 주소 전체를 입력하세요. PI에 기재된 주소를 그대로 옮기면 됩니다. B/L, 수출신고서에도 동일 주소가 사용되므로 정확하게 기재하세요."},
    {"field_key": "consignee_address", "guide_level": 2,
     "guide_text": "PI 주소 참조. B/L·신고서에도 동일 사용."},
    {"field_key": "consignee_address", "guide_level": 1,
     "guide_text": "PI 주소 참조"},

    # lc_no
    {"field_key": "lc_no", "guide_level": 3,
     "guide_text": "L/C 건이면 L/C 번호를, T/T 건이면 계약서(Contract) 또는 PO(Purchase Order) 번호를 입력하세요. L/C 번호는 은행 SWIFT 메시지의 20번 필드에 있습니다."},
    {"field_key": "lc_no", "guide_level": 2,
     "guide_text": "L/C 번호 또는 계약서/PO 번호."},
    {"field_key": "lc_no", "guide_level": 1,
     "guide_text": "참조 번호"},

    # payment_terms
    {"field_key": "payment_terms", "guide_level": 3,
     "guide_text": "결제 조건을 선택하세요. PI/계약서에 명시된 조건과 일치해야 합니다. T/T(전신환), L/C(신용장), D/P(지급인도조건), D/A(인수인도조건) 등이 있습니다."},
    {"field_key": "payment_terms", "guide_level": 2,
     "guide_text": "PI/계약서 결제 조건 확인."},
    {"field_key": "payment_terms", "guide_level": 1,
     "guide_text": "PI 참조"},

    # incoterms
    {"field_key": "incoterms", "guide_level": 3,
     "guide_text": "무역 조건(Incoterms 2020)을 선택하세요. PI와 반드시 일치해야 합니다. FOB=본선인도(운임 수입자 부담), CIF=운임보험료포함(운임 수출자 부담). 인코텀즈에 따라 B/L의 Freight 조건도 달라집니다."},
    {"field_key": "incoterms", "guide_level": 2,
     "guide_text": "PI와 일치. FOB=Freight Collect, CIF=Prepaid."},
    {"field_key": "incoterms", "guide_level": 1,
     "guide_text": "PI 확인"},

    # country_of_origin
    {"field_key": "country_of_origin", "guide_level": 3,
     "guide_text": "원산지 국가를 입력하세요. 한국산 수출이면 'Republic of Korea' 또는 'Korea'입니다. FTA C/O 발급 시 이 원산지가 기준이 됩니다."},
    {"field_key": "country_of_origin", "guide_level": 2,
     "guide_text": "한국산이면 Republic of Korea."},
    {"field_key": "country_of_origin", "guide_level": 1,
     "guide_text": "원산지"},

    # description
    {"field_key": "description", "guide_level": 3,
     "guide_text": "상품명과 규격을 영문으로 구체적으로 기재하세요. 품명, 모델번호, 재질, 규격 등을 포함합니다. PI의 Description을 참조하되, L/C 건은 L/C에 기재된 품명과 일치해야 합니다."},
    {"field_key": "description", "guide_level": 2,
     "guide_text": "품명+모델+규격. PI 참조. L/C는 L/C와 일치."},
    {"field_key": "description", "guide_level": 1,
     "guide_text": "PI 품명 참조"},

    # hs_code
    {"field_key": "hs_code", "guide_level": 3,
     "guide_text": "HS코드 10자리를 입력하세요 (예: 8471.30.1000). 관세청 품목분류표에서 정확한 코드를 확인하세요. 수출신고 시 이 코드가 사용되며, 잘못 기재하면 통관 지연됩니다. PI/계약서의 HS코드를 참조하세요."},
    {"field_key": "hs_code", "guide_level": 2,
     "guide_text": "10자리. PI 참조. 관세청 품목분류표 확인."},
    {"field_key": "hs_code", "guide_level": 1,
     "guide_text": "10자리 코드"},

    # quantity
    {"field_key": "quantity", "guide_level": 3,
     "guide_text": "수량을 입력하세요. PI에 명시된 수량과 정확히 일치해야 합니다. L/C 건은 L/C 허용 수량 범위(±5% 등) 내여야 합니다. 수량이 PL, B/L과 모두 일치해야 하므로 정확히 기재하세요."},
    {"field_key": "quantity", "guide_level": 2,
     "guide_text": "PI 수량과 일치. L/C 허용 범위 확인."},
    {"field_key": "quantity", "guide_level": 1,
     "guide_text": "PI 확인"},

    # unit_price
    {"field_key": "unit_price", "guide_level": 3,
     "guide_text": "단가(USD)를 입력하세요. PI에 명시된 단가와 일치해야 합니다. 소수점 이하 자릿수도 PI와 동일하게 맞추세요. CIF 조건이면 운임·보험료가 포함된 가격입니다."},
    {"field_key": "unit_price", "guide_level": 2,
     "guide_text": "PI 단가 확인. 소수점 자릿수 일치."},
    {"field_key": "unit_price", "guide_level": 1,
     "guide_text": "PI 단가"},

    # total_amount
    {"field_key": "total_amount", "guide_level": 3,
     "guide_text": "총 금액은 Quantity × Unit Price로 자동 계산됩니다. 수량과 단가가 정확한지 확인하세요. L/C 건은 L/C 금액을 초과하면 안 됩니다."},
    {"field_key": "total_amount", "guide_level": 2,
     "guide_text": "자동 계산. L/C 금액 초과 불가."},
    {"field_key": "total_amount", "guide_level": 1,
     "guide_text": "자동 계산"},
]

# ============================================================
# 2. 필드 매핑: CI 필드 ← PI/CONTRACT 참조 출처
# ============================================================

CI_FIELD_MAPPINGS = [
    {"field_key": "exporter_name",    "source_doc": "PI", "source_field": "exporter_name",    "highlight_color": "yellow"},
    {"field_key": "exporter_address", "source_doc": "PI", "source_field": "exporter_address","highlight_color": "yellow"},
    {"field_key": "consignee_name",   "source_doc": "PI", "source_field": "buyer_name",      "highlight_color": "blue"},
    {"field_key": "consignee_address","source_doc": "PI", "source_field": "buyer_address",   "highlight_color": "blue"},
    {"field_key": "payment_terms",    "source_doc": "PI", "source_field": "payment_terms", "highlight_color": "green"},
    {"field_key": "incoterms",        "source_doc": "PI", "source_field": "incoterms",     "highlight_color": "green"},
    {"field_key": "description",      "source_doc": "PI", "source_field": "product_name",   "highlight_color": "orange"},
    {"field_key": "hs_code",          "source_doc": "CONTRACT", "source_field": "hs_code", "highlight_color": "orange"},
    {"field_key": "quantity",         "source_doc": "PI", "source_field": "quantity",      "highlight_color": "orange"},
    {"field_key": "unit_price",       "source_doc": "PI", "source_field": "unit_price",    "highlight_color": "orange"},
    {"field_key": "lc_no",            "source_doc": "CONTRACT", "source_field": "contract_no", "highlight_color": "green"},
]


# ============================================================
# 3. 시나리오: 3 Tier × 3 Career Level = 9개
# ============================================================

# --- 공통 헬퍼 ---
def _make_scenario(tier, career, name, text, situation_from, time_pressure,
                   difficulty, industry, task_data, ref_docs, answer_keys, events, feedbacks):
    return {
        "task_id": "CI_001",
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


# ── NCS (교과서) — 스테인리스 팬 / 베트남 ──

_NCS_REF_DOCS = [
    {
        "doc_type": "PI",
        "doc_name": "Proforma Invoice PI-2026-0315",
        "data": {
            "exporter_name": "Hansung Kitchenware Co., Ltd.",
            "exporter_address": "27 Gasan Digital 1-ro, Geumcheon-gu, Seoul 08505, Korea",
            "buyer_name": "VN Home Supplies Co., Ltd.",
            "buyer_address": "789 Le Loi Street, District 1, Ho Chi Minh City, Vietnam",
            "product_name": "Stainless Steel Frying Pan 28cm, Model HK-FP28, Non-stick Coating",
            "hs_code": "7323.93.1000",
            "quantity": 2000,
            "unit_price": 8.50,
            "total_amount": 17000.00,
            "payment_terms": "T/T after shipment",
            "incoterms": "FOB",
            "currency": "USD",
        },
    },
    {
        "doc_type": "CONTRACT",
        "doc_name": "Sales Contract SC-2026-VN-018",
        "data": {
            "contract_no": "SC-2026-VN-018",
            "hs_code": "7323.93.1000",
            "shipment_date": "2026-04-15",
            "port_of_shipment": "Busan, Korea",
            "port_of_destination": "Ho Chi Minh City, Vietnam",
        },
    },
]

_NCS_ANSWER_KEYS = {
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
}

_NCS_TASK_DATA = {
    "buyer_company": "VN Home Supplies Co., Ltd.",
    "buyer_country": "Vietnam",
    "seller_company": "Hansung Kitchenware Co., Ltd.",
    "product_name": "스테인리스 프라이팬 28cm (HK-FP28)",
    "product_name_en": "Stainless Steel Frying Pan 28cm, Model HK-FP28",
}


# ── Large Corp (대기업) — 반도체 메모리 / 중국 ──

_LARGE_REF_DOCS = [
    {
        "doc_type": "PI",
        "doc_name": "Proforma Invoice PI-2026-SH-042",
        "data": {
            "exporter_name": "KoreSemi Inc.",
            "exporter_address": "150 Pangyo-ro, Bundang-gu, Seongnam-si, Gyeonggi-do 13494, Korea",
            "buyer_name": "Shanghai Digital Technology Co., Ltd.",
            "buyer_address": "Building 8, No.388 Zhangjiang Road, Pudong, Shanghai 201203, China",
            "product_name": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800, RoHS Compliant",
            "hs_code": "8542.32.1010",
            "quantity": 10000,
            "unit_price": 45.00,
            "total_amount": 450000.00,
            "payment_terms": "L/C at sight",
            "incoterms": "CIF",
            "currency": "USD",
        },
    },
    {
        "doc_type": "CONTRACT",
        "doc_name": "Framework Agreement FA-2026-CN-005",
        "data": {
            "contract_no": "FA-2026-CN-005",
            "hs_code": "8542.32.1010",
            "shipment_date": "2026-04-30",
            "port_of_shipment": "Busan, Korea",
            "port_of_destination": "Shanghai, China",
            "lc_no": "BOCHK/2026/LC/001589",
        },
    },
]

_LARGE_ANSWER_KEYS = {
    "invoice_no": "CI-2026-042",
    "invoice_date": "2026-03-20",
    "exporter_name": "KoreSemi Inc.",
    "exporter_address": "150 Pangyo-ro, Bundang-gu, Seongnam-si, Gyeonggi-do 13494, Korea",
    "consignee_name": "Shanghai Digital Technology Co., Ltd.",
    "consignee_address": "Building 8, No.388 Zhangjiang Road, Pudong, Shanghai 201203, China",
    "lc_no": "BOCHK/2026/LC/001589",
    "payment_terms": "L/C at sight",
    "incoterms": "CIF",
    "country_of_origin": "Republic of Korea",
    "description": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800, RoHS Compliant",
    "hs_code": "8542.32.1010",
    "quantity": 10000,
    "unit_price": 45.00,
    "total_amount": 450000.00,
}

_LARGE_TASK_DATA = {
    "buyer_company": "Shanghai Digital Technology Co., Ltd.",
    "buyer_country": "China",
    "seller_company": "KoreSemi Inc.",
    "product_name": "DDR5 SDRAM 모듈 16GB (KS-D5-16G-4800)",
    "product_name_en": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800",
}


# ── Small Corp (중소기업) — 화장품 / 일본 ──

_SMALL_REF_DOCS = [
    {
        "doc_type": "PI",
        "doc_name": "Proforma Invoice PI-2026-JP-007",
        "data": {
            "exporter_name": "K-Beauty Lab Co., Ltd.",
            "exporter_address": "12 Seongsu-ro, Seongdong-gu, Seoul 04780, Korea",
            "buyer_name": "Tokyo Beauty Import Inc.",
            "buyer_address": "3-5-7 Ginza, Chuo-ku, Tokyo 104-0061, Japan",
            "product_name": "Premium Sheet Mask Set (10 types × 100ea), Hyaluronic Acid Formula",
            "hs_code": "3304.99.1000",
            "quantity": 5000,
            "unit_price": 3.20,
            "total_amount": 16000.00,
            "payment_terms": "T/T in advance",
            "incoterms": "FOB",
            "currency": "USD",
        },
    },
    {
        "doc_type": "CONTRACT",
        "doc_name": "Purchase Order PO-2026-JP-1205",
        "data": {
            "contract_no": "PO-2026-JP-1205",
            "hs_code": "3304.99.1000",
            "shipment_date": "2026-04-10",
            "port_of_shipment": "Busan, Korea",
            "port_of_destination": "Tokyo, Japan",
        },
    },
]

_SMALL_ANSWER_KEYS = {
    "invoice_no": "CI-2026-007",
    "invoice_date": "2026-03-12",
    "exporter_name": "K-Beauty Lab Co., Ltd.",
    "exporter_address": "12 Seongsu-ro, Seongdong-gu, Seoul 04780, Korea",
    "consignee_name": "Tokyo Beauty Import Inc.",
    "consignee_address": "3-5-7 Ginza, Chuo-ku, Tokyo 104-0061, Japan",
    "lc_no": "PO-2026-JP-1205",
    "payment_terms": "T/T in advance",
    "incoterms": "FOB",
    "country_of_origin": "Republic of Korea",
    "description": "Premium Sheet Mask Set (10 types × 100ea), Hyaluronic Acid Formula",
    "hs_code": "3304.99.1000",
    "quantity": 5000,
    "unit_price": 3.20,
    "total_amount": 16000.00,
}

_SMALL_TASK_DATA = {
    "buyer_company": "Tokyo Beauty Import Inc.",
    "buyer_country": "Japan",
    "seller_company": "K-Beauty Lab Co., Ltd.",
    "product_name": "프리미엄 시트 마스크 세트",
    "product_name_en": "Premium Sheet Mask Set (10 types × 100ea)",
}


# ── 시나리오별 피드백 ──

def _feedbacks_ncs(career):
    base = {
        "normal": {
            "from": "김과장",
            "text": "네, CI 확인했어요. 깔끔하게 잘 작성했네요. 다음은 Packing List 작성 부탁해요.",
        },
        "minor_error": {
            "from": "김과장",
            "text": "대부분 괜찮은데, 몇 군데 확인이 필요해요. PI 정보랑 한 번 더 대조해보세요.",
        },
        "major_error": {
            "from": "김과장",
            "text": "CI에 누락된 항목이 있거나, PI랑 다른 부분이 보여요. 바이어한테 보내기 전에 수정해주세요.",
        },
    }
    if career == "manager":
        base["normal"]["text"] = "확인했어. 다음 PL 진행해."
        base["minor_error"]["text"] = "여기 좀 확인해봐. PI랑 안 맞는 부분 있는 것 같은데."
        base["major_error"]["text"] = "이거 이대로 보내면 안 돼. PI 다시 보고 수정해."
    return base


def _feedbacks_large(career):
    base = {
        "normal": {
            "from": "이차장",
            "text": "CI 확인 완료. ERP 데이터와 일치합니다. 결재 올려주세요.",
        },
        "minor_error": {
            "from": "이차장",
            "text": "ERP 데이터와 약간 차이가 있네요. 한 번 더 확인하고 수정해서 올려주세요.",
        },
        "major_error": {
            "from": "이차장",
            "text": "L/C 조건이랑 맞지 않는 부분이 있어요. 이대로 제출하면 Discrepancy 발생합니다. 수정 필수예요.",
        },
    }
    if career == "manager":
        base["normal"]["text"] = "OK, 결재 진행해."
        base["minor_error"]["text"] = "ERP 데이터 재확인 필요. 수정 후 올려."
        base["major_error"]["text"] = "L/C 조건 불일치. 은행 네고 전 반드시 수정해야 해."
    return base


def _feedbacks_small(career):
    base = {
        "normal": {
            "from": "박대표",
            "text": "잘 만들었네. 바이어한테 메일로 같이 보내줘.",
        },
        "minor_error": {
            "from": "박대표",
            "text": "PO 정보랑 좀 다른 것 같은데? 한 번 더 확인해봐.",
        },
        "major_error": {
            "from": "박대표",
            "text": "이거 바이어한테 보내면 클레임 올 수도 있어. 확인하고 다시 해줘.",
        },
    }
    if career == "manager":
        base["normal"]["text"] = "OK. 바이어 메일 발송해."
        base["minor_error"]["text"] = "PO 대조 재확인."
        base["major_error"]["text"] = "수정 필수. 이대로 보내면 안 돼."
    return base


# ── 이벤트 시나리오 ──

def _events_by_career(career):
    """과장급만 시간 압박 이벤트 발생."""
    if career == "manager":
        return [
            {
                "trigger": "on_load",
                "type": "time_pressure",
                "text": "바이어가 오늘 중으로 CI 달라고 합니다. 선적 일정 맞추려면 서둘러야 해요.",
                "requires_response": False,
            }
        ]
    return []


# ── 9개 시나리오 생성 ──

CI_SCENARIOS = [
    # === NCS ===
    _make_scenario(
        tier="ncs", career="staff",
        name="CI 작성 — NCS/사원",
        text="한성키친웨어 수출팀 신입사원으로 입사한 첫 주. 김과장이 베트남 바이어 VN Home Supplies에 스테인리스 프라이팬 2,000개를 FOB Busan 조건으로 판매하기로 했다며, PI와 계약서를 건네주고 '이 정보 보고 CI 작성해줄래요?'라고 지시했다.",
        situation_from="manager", time_pressure=False, difficulty=1, industry=None,
        task_data=_NCS_TASK_DATA, ref_docs=_NCS_REF_DOCS,
        answer_keys=_NCS_ANSWER_KEYS, events=_events_by_career("staff"),
        feedbacks=_feedbacks_ncs("staff"),
    ),
    _make_scenario(
        tier="ncs", career="senior",
        name="CI 작성 — NCS/대리",
        text="한성키친웨어 수출팀 2년차 대리. 베트남 바이어와의 거래가 확정되어 CI를 작성해야 한다. PI와 계약서가 시스템에 있으니 확인하고 CI를 완성하라.",
        situation_from="manager", time_pressure=False, difficulty=3, industry=None,
        task_data=_NCS_TASK_DATA, ref_docs=_NCS_REF_DOCS,
        answer_keys=_NCS_ANSWER_KEYS, events=_events_by_career("senior"),
        feedbacks=_feedbacks_ncs("senior"),
    ),
    _make_scenario(
        tier="ncs", career="manager",
        name="CI 작성 — NCS/과장",
        text="한성키친웨어 수출팀 과장. 베트남 바이어 건 CI를 직접 작성해야 한다. PI와 계약서 참조. 바이어가 오늘 중 CI를 요청하고 있다.",
        situation_from="buyer", time_pressure=True, difficulty=5, industry=None,
        task_data=_NCS_TASK_DATA, ref_docs=_NCS_REF_DOCS,
        answer_keys=_NCS_ANSWER_KEYS, events=_events_by_career("manager"),
        feedbacks=_feedbacks_ncs("manager"),
    ),

    # === Large Corp ===
    _make_scenario(
        tier="large_corp", career="staff",
        name="CI 작성 — 대기업/사원",
        text="코어세미(반도체 제조사) 해외영업팀 신입. 이차장이 '상해 Digital Technology 건 L/C가 도착했으니 CI 발행해줘. ERP에 PI 데이터 있으니 참고하고, L/C 조건이랑 정확히 맞춰야 해'라고 지시했다.",
        situation_from="manager", time_pressure=False, difficulty=2, industry="반도체",
        task_data=_LARGE_TASK_DATA, ref_docs=_LARGE_REF_DOCS,
        answer_keys=_LARGE_ANSWER_KEYS, events=_events_by_career("staff"),
        feedbacks=_feedbacks_large("staff"),
    ),
    _make_scenario(
        tier="large_corp", career="senior",
        name="CI 작성 — 대기업/대리",
        text="코어세미 해외영업팀 3년차 대리. 상해 Digital Technology 건 L/C 도착. PI 데이터를 기반으로 CI를 발행하라. L/C 조건(금액, 품명, 선적기일)과 정확히 일치해야 한다.",
        situation_from="manager", time_pressure=False, difficulty=3, industry="반도체",
        task_data=_LARGE_TASK_DATA, ref_docs=_LARGE_REF_DOCS,
        answer_keys=_LARGE_ANSWER_KEYS, events=_events_by_career("senior"),
        feedbacks=_feedbacks_large("senior"),
    ),
    _make_scenario(
        tier="large_corp", career="manager",
        name="CI 작성 — 대기업/과장",
        text="코어세미 해외영업팀 과장. 상해 건 L/C 기한이 임박하여 CI를 긴급 발행해야 한다. PI 및 L/C 조건 대조 후 CI 완성.",
        situation_from="system", time_pressure=True, difficulty=5, industry="반도체",
        task_data=_LARGE_TASK_DATA, ref_docs=_LARGE_REF_DOCS,
        answer_keys=_LARGE_ANSWER_KEYS, events=_events_by_career("manager"),
        feedbacks=_feedbacks_large("manager"),
    ),

    # === Small Corp ===
    _make_scenario(
        tier="small_corp", career="staff",
        name="CI 작성 — 중소/사원",
        text="K-뷰티랩 수출팀 신입. 박대표가 '도쿄 Beauty Import 건 PO 왔으니까 CI 만들어서 나한테 보여줘. PI는 지난번에 보낸 거 참고하면 돼'라고 말했다.",
        situation_from="manager", time_pressure=False, difficulty=1, industry="화장품",
        task_data=_SMALL_TASK_DATA, ref_docs=_SMALL_REF_DOCS,
        answer_keys=_SMALL_ANSWER_KEYS, events=_events_by_career("staff"),
        feedbacks=_feedbacks_small("staff"),
    ),
    _make_scenario(
        tier="small_corp", career="senior",
        name="CI 작성 — 중소/대리",
        text="K-뷰티랩 수출팀 대리. 도쿄 바이어 건 PO가 확정되었다. PI와 PO를 대조하여 CI를 작성하고 대표에게 보고하라.",
        situation_from="manager", time_pressure=False, difficulty=3, industry="화장품",
        task_data=_SMALL_TASK_DATA, ref_docs=_SMALL_REF_DOCS,
        answer_keys=_SMALL_ANSWER_KEYS, events=_events_by_career("senior"),
        feedbacks=_feedbacks_small("senior"),
    ),
    _make_scenario(
        tier="small_corp", career="manager",
        name="CI 작성 — 중소/과장",
        text="K-뷰티랩 수출 담당 과장. 도쿄 바이어가 급하게 CI를 요청했다. PI 참조하여 CI를 작성하고 바이어에게 메일로 발송해야 한다.",
        situation_from="buyer", time_pressure=True, difficulty=5, industry="화장품",
        task_data=_SMALL_TASK_DATA, ref_docs=_SMALL_REF_DOCS,
        answer_keys=_SMALL_ANSWER_KEYS, events=_events_by_career("manager"),
        feedbacks=_feedbacks_small("manager"),
    ),
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 CI_001 관련 데이터 삭제 (task_results FK 먼저) ──
        # task_results가 scenario_id를 참조하므로 먼저 삭제
        ci_scenario_ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == "CI_001")
        )).scalars().all()
        if ci_scenario_ids:
            await db.execute(
                delete(TaskResult).where(TaskResult.scenario_id.in_(ci_scenario_ids))
            )
        await db.execute(delete(Scenario).where(Scenario.task_id == "CI_001"))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == "CI_001"))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == "CI_001"))
        await db.flush()
        print("🗑️  기존 CI_001 시나리오/가이드/매핑 삭제 완료")

        # ── 2. 가이드 텍스트 삽입 ──
        for gt in CI_GUIDE_TEXTS:
            obj = TaskGuideText(task_id="CI_001", **gt)
            db.add(obj)
        await db.flush()
        print(f"✅ TaskGuideTexts: {len(CI_GUIDE_TEXTS)}개 추가 (15필드 × 3레벨)")

        # ── 3. 필드 매핑 삽입 ──
        for fm in CI_FIELD_MAPPINGS:
            obj = TaskFieldMapping(task_id="CI_001", **fm)
            db.add(obj)
        await db.flush()
        print(f"✅ TaskFieldMappings: {len(CI_FIELD_MAPPINGS)}개 추가")

        # ── 4. 시나리오 삽입 ──
        for s_data in CI_SCENARIOS:
            scenario = Scenario(**s_data)
            db.add(scenario)
        await db.flush()
        print(f"✅ Scenarios: {len(CI_SCENARIOS)}개 추가 (3 Tier × 3 Career)")

        await db.commit()

        # ── 5. 요약 ──
        print(f"\n🎉 Step 3.1 CI_001 완전체 시딩 완료!")
        print(f"   TaskGuideTexts: {len(CI_GUIDE_TEXTS)}개")
        print(f"   TaskFieldMappings: {len(CI_FIELD_MAPPINGS)}개")
        print(f"   Scenarios: {len(CI_SCENARIOS)}개")
        print(f"\n📋 시나리오 목록:")
        for s in CI_SCENARIOS:
            print(f"   {s['tier']:12s} × {s['career_level']:8s} → {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
