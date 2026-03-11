"""PAYMENT_001 시드 — 9 시나리오 + 36 가이드텍스트 + 2 필드매핑.

대금수령/은행네고: FormPanel(50%) + DocViewerPanel(50%)
3 Tier(NCS/대기업/중소) × 3 Career(사원/대리/과장) = 9 시나리오.
실행: docker-compose exec backend python -m scripts.seed_payment_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "PAYMENT_001"

# ============================================================
# 1. 가이드 텍스트: 12 필드 × 3 레벨 = 36개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

PAYMENT_GUIDE_TEXTS = [
    # payment_method
    {"field_key": "payment_method", "guide_level": 3,
     "guide_text": "결제 방식을 선택하세요. T/T(전신환송금), L/C at sight(일람불 신용장), L/C usance(기한부 신용장), D/P(지급인도조건), D/A(인수인도조건)가 있습니다. 계약서 또는 PI에 명시된 결제 조건과 일치해야 합니다."},
    {"field_key": "payment_method", "guide_level": 2,
     "guide_text": "계약서/PI 결제 조건 확인. T/T, L/C, D/P, D/A 중 선택."},
    {"field_key": "payment_method", "guide_level": 1,
     "guide_text": "계약 조건 참조"},

    # lc_no
    {"field_key": "lc_no", "guide_level": 3,
     "guide_text": "L/C 건이면 신용장 번호를 입력하세요. 은행으로부터 받은 L/C 원본의 번호입니다. T/T 건은 비워두세요. L/C 번호가 네고 서류 전체에서 일관되어야 합니다."},
    {"field_key": "lc_no", "guide_level": 2,
     "guide_text": "L/C 건만 입력. T/T 건은 빈칸."},
    {"field_key": "lc_no", "guide_level": 1,
     "guide_text": "L/C 번호"},

    # bank_name
    {"field_key": "bank_name", "guide_level": 3,
     "guide_text": "네고 은행(매입 은행)명을 입력하세요. 수출 대금을 매입하는 거래 은행입니다. 지점명까지 정확히 기재합니다. 예: KEB하나은행 무역센터지점."},
    {"field_key": "bank_name", "guide_level": 2,
     "guide_text": "매입 은행 + 지점명. 거래 은행 확인."},
    {"field_key": "bank_name", "guide_level": 1,
     "guide_text": "거래 은행"},

    # negotiation_date
    {"field_key": "negotiation_date", "guide_level": 3,
     "guide_text": "네고(매입) 신청일을 입력하세요. 은행에 수출서류를 제출하여 대금 매입을 요청하는 날짜입니다. L/C 건은 L/C 유효기일 내여야 합니다. 선적일로부터 21일 이내가 일반적입니다."},
    {"field_key": "negotiation_date", "guide_level": 2,
     "guide_text": "서류 매입 신청일. L/C 유효기일 내 확인."},
    {"field_key": "negotiation_date", "guide_level": 1,
     "guide_text": "매입 신청일"},

    # discrepancy_status
    {"field_key": "discrepancy_status", "guide_level": 3,
     "guide_text": "서류 하자(Discrepancy) 상태를 선택하세요. 은행 심사 결과 하자 없음이면 '정상', 하자 발견 시 '하자발견', 하자 해소 후 '해소완료'를 선택합니다. 하자가 있으면 대금 수령이 지연됩니다."},
    {"field_key": "discrepancy_status", "guide_level": 2,
     "guide_text": "은행 서류 심사 결과. 정상/하자발견/해소완료 선택."},
    {"field_key": "discrepancy_status", "guide_level": 1,
     "guide_text": "하자 상태"},

    # maturity_date
    {"field_key": "maturity_date", "guide_level": 3,
     "guide_text": "만기일을 입력하세요. L/C usance 건은 만기일에 대금이 결제됩니다. T/T나 L/C at sight 건은 비워두세요. Usance 기간(30일, 60일, 90일 등)은 L/C에 명시되어 있습니다."},
    {"field_key": "maturity_date", "guide_level": 2,
     "guide_text": "Usance 건만 입력. At sight/T/T는 빈칸."},
    {"field_key": "maturity_date", "guide_level": 1,
     "guide_text": "Usance만"},

    # amount
    {"field_key": "amount", "guide_level": 3,
     "guide_text": "대금 금액을 입력하세요. CI(Commercial Invoice)의 Total Amount와 정확히 일치해야 합니다. L/C 건은 L/C 금액을 초과할 수 없습니다. 소수점 이하도 정확히 기재하세요."},
    {"field_key": "amount", "guide_level": 2,
     "guide_text": "CI Total Amount 일치. L/C 금액 초과 불가."},
    {"field_key": "amount", "guide_level": 1,
     "guide_text": "CI 금액 확인"},

    # currency
    {"field_key": "currency", "guide_level": 3,
     "guide_text": "통화를 선택하세요. CI에 명시된 결제 통화와 일치해야 합니다. USD(미국 달러), EUR(유로), JPY(일본 엔), CNY(중국 위안) 중 선택합니다."},
    {"field_key": "currency", "guide_level": 2,
     "guide_text": "CI 결제 통화. USD/EUR/JPY/CNY."},
    {"field_key": "currency", "guide_level": 1,
     "guide_text": "CI 통화"},

    # acceptance_date
    {"field_key": "acceptance_date", "guide_level": 3,
     "guide_text": "은행 인수일(Acceptance Date)을 입력하세요. 은행이 네고 서류를 검토하여 매입을 승인(인수)한 날짜입니다. L/C usance 건은 이 날짜부터 만기가 기산됩니다. At sight 건은 네고일과 동일합니다."},
    {"field_key": "acceptance_date", "guide_level": 2,
     "guide_text": "은행 서류 인수일. Usance 건 만기 기산일."},
    {"field_key": "acceptance_date", "guide_level": 1,
     "guide_text": "인수일"},

    # remittance_no
    {"field_key": "remittance_no", "guide_level": 3,
     "guide_text": "송금 번호를 입력하세요. 은행에서 대금 입금 시 부여하는 송금 확인 번호입니다. 입금 확인서나 은행 통지서에 기재되어 있습니다. T/T 건은 송금인이 보내는 전신환 번호입니다."},
    {"field_key": "remittance_no", "guide_level": 2,
     "guide_text": "은행 송금 확인 번호. 입금 확인서 참조."},
    {"field_key": "remittance_no", "guide_level": 1,
     "guide_text": "송금 번호"},

    # status
    {"field_key": "status", "guide_level": 3,
     "guide_text": "현재 대금 수령 진행 상태를 선택하세요. 서류제출 → 심사중 → 매입완료 → 대금수령 순서로 진행됩니다. 하자(Discrepancy) 발견 시 '하자통보'를 선택합니다."},
    {"field_key": "status", "guide_level": 2,
     "guide_text": "진행 상태 선택. 서류제출→심사중→매입완료→대금수령."},
    {"field_key": "status", "guide_level": 1,
     "guide_text": "진행 상태"},

    # remarks
    {"field_key": "remarks", "guide_level": 3,
     "guide_text": "특이사항이 있으면 기재하세요. 환율 우대 적용, 서류 하자 내용, 은행 담당자 연락처 등 참고 정보를 메모합니다. 없으면 비워두어도 됩니다."},
    {"field_key": "remarks", "guide_level": 2,
     "guide_text": "특이사항 메모. 없으면 빈칸."},
    {"field_key": "remarks", "guide_level": 1,
     "guide_text": "메모"},
]

# ============================================================
# 2. 필드 매핑: DOC_SET_001(LC) → PAYMENT_001 필드
# ============================================================

PAYMENT_FIELD_MAPPINGS = [
    {"field_key": "lc_no",  "source_doc": "LC", "source_field": "lc_no",  "highlight_color": "blue"},
    {"field_key": "amount", "source_doc": "LC", "source_field": "amount", "highlight_color": "orange"},
]


# ============================================================
# 3. 시나리오: 3 Tier × 3 Career Level = 9개 (factory pattern)
# ============================================================

# --- Tier별 기본 데이터 ---

_NCS_ANSWER_KEYS = {
    "payment_method": "T/T",
    "lc_no": "",
    "bank_name": "KEB하나은행 무역센터지점",
    "negotiation_date": "2026-04-10",
    "maturity_date": "",
    "amount": "42500",
    "currency": "USD",
    "discrepancy_status": "정상",
    "acceptance_date": "2026-04-10",
    "remittance_no": "TT-HN-2026-04-0158",
    "status": "대금수령",
    "remarks": "",
}

_NCS_REF_DOCS = [
    {
        "doc_type": "CI",
        "doc_name": "Commercial Invoice CI-2026-018",
        "data": {
            "invoice_no": "CI-2026-018",
            "invoice_date": "2026-03-15",
            "exporter_name": "Hansung Kitchenware Co., Ltd.",
            "consignee_name": "VN Home Supplies Co., Ltd.",
            "description": "Stainless Steel Frying Pan 28cm, Model HK-FP28, Non-stick Coating",
            "quantity": 2000,
            "unit_price": 21.25,
            "total_amount": 42500.00,
            "currency": "USD",
            "payment_terms": "T/T after shipment",
            "incoterms": "FOB",
        },
    },
]

_NCS_TASK_DATA = {
    "buyer_company": "VN Home Supplies Co., Ltd.",
    "buyer_country": "Vietnam",
    "seller_company": "Hansung Kitchenware Co., Ltd.",
    "product_name": "스테인리스 프라이팬 28cm (HK-FP28)",
    "product_name_en": "Stainless Steel Frying Pan 28cm, Model HK-FP28",
    "payment_method": "T/T",
    "total_amount": 42500.00,
    "currency": "USD",
}


_LARGE_ANSWER_KEYS = {
    "payment_method": "L/C at sight",
    "lc_no": "BOCHK/2026/LC/001589",
    "bank_name": "우리은행 여의도금융센터지점",
    "negotiation_date": "2026-04-18",
    "maturity_date": "",
    "amount": "2500000",
    "currency": "USD",
    "discrepancy_status": "정상",
    "acceptance_date": "2026-04-18",
    "remittance_no": "LC-WR-2026-04-0589",
    "status": "대금수령",
    "remarks": "",
}

_LARGE_REF_DOCS = [
    {
        "doc_type": "CI",
        "doc_name": "Commercial Invoice CI-2026-042",
        "data": {
            "invoice_no": "CI-2026-042",
            "invoice_date": "2026-03-20",
            "exporter_name": "KoreSemi Inc.",
            "consignee_name": "Shanghai Digital Technology Co., Ltd.",
            "description": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800, RoHS Compliant",
            "quantity": 10000,
            "unit_price": 250.00,
            "total_amount": 2500000.00,
            "currency": "USD",
            "payment_terms": "L/C at sight",
            "incoterms": "CIF",
        },
    },
    {
        "doc_type": "LC",
        "doc_name": "L/C BOCHK/2026/LC/001589",
        "data": {
            "lc_no": "BOCHK/2026/LC/001589",
            "issuing_bank": "Bank of China, Hong Kong Branch",
            "advising_bank": "우리은행 여의도금융센터지점",
            "applicant": "Shanghai Digital Technology Co., Ltd.",
            "beneficiary": "KoreSemi Inc.",
            "amount": 2500000.00,
            "currency": "USD",
            "expiry_date": "2026-05-15",
            "latest_shipment_date": "2026-04-30",
            "payment_terms": "at sight",
        },
    },
]

_LARGE_TASK_DATA = {
    "buyer_company": "Shanghai Digital Technology Co., Ltd.",
    "buyer_country": "China",
    "seller_company": "KoreSemi Inc.",
    "product_name": "DDR5 SDRAM 모듈 16GB (KS-D5-16G-4800)",
    "product_name_en": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800",
    "payment_method": "L/C at sight",
    "total_amount": 2500000.00,
    "currency": "USD",
    "lc_no": "BOCHK/2026/LC/001589",
}


_SMALL_ANSWER_KEYS = {
    "payment_method": "T/T",
    "lc_no": "",
    "bank_name": "신한은행 성수동지점",
    "negotiation_date": "2026-04-12",
    "maturity_date": "",
    "amount": "32000",
    "currency": "USD",
    "discrepancy_status": "정상",
    "acceptance_date": "2026-04-12",
    "remittance_no": "TT-SH-2026-04-0073",
    "status": "대금수령",
    "remarks": "",
}

_SMALL_REF_DOCS = [
    {
        "doc_type": "CI",
        "doc_name": "Commercial Invoice CI-2026-007",
        "data": {
            "invoice_no": "CI-2026-007",
            "invoice_date": "2026-03-12",
            "exporter_name": "K-Beauty Lab Co., Ltd.",
            "consignee_name": "Tokyo Beauty Import Inc.",
            "description": "Premium Sheet Mask Set (10 types x 100ea), Hyaluronic Acid Formula",
            "quantity": 5000,
            "unit_price": 6.40,
            "total_amount": 32000.00,
            "currency": "USD",
            "payment_terms": "T/T after shipment",
            "incoterms": "FOB",
        },
    },
]

_SMALL_TASK_DATA = {
    "buyer_company": "Tokyo Beauty Import Inc.",
    "buyer_country": "Japan",
    "seller_company": "K-Beauty Lab Co., Ltd.",
    "product_name": "프리미엄 시트 마스크 세트",
    "product_name_en": "Premium Sheet Mask Set (10 types x 100ea)",
    "payment_method": "T/T",
    "total_amount": 32000.00,
    "currency": "USD",
}


# --- 피드백 ---

def _feedbacks_ncs(career):
    base = {
        "normal": {
            "from": "김과장",
            "text": "네, 대금 수령 처리 잘 했어요. 입금 확인서 출력해서 파일에 넣어두세요.",
        },
        "minor_error": {
            "from": "김과장",
            "text": "금액이나 환율 부분 한 번 더 확인해보세요. 은행 서류랑 맞는지 대조해봐요.",
        },
        "major_error": {
            "from": "김과장",
            "text": "결제 방식이나 금액이 CI랑 안 맞아요. 은행에 제출하기 전에 꼭 수정해주세요.",
        },
    }
    if career == "manager":
        base["normal"]["text"] = "확인 완료. 입금 확인서 파일링해."
        base["minor_error"]["text"] = "환율 재확인. 은행 서류 대조해."
        base["major_error"]["text"] = "금액 불일치. 수정 후 재제출해."
    return base


def _feedbacks_large(career):
    base = {
        "normal": {
            "from": "이차장",
            "text": "네고 서류 확인 완료. 은행 매입 진행하겠습니다. ERP에 입력해주세요.",
        },
        "minor_error": {
            "from": "이차장",
            "text": "L/C 금액이랑 대조해보세요. 소수점 단위까지 정확해야 합니다.",
        },
        "major_error": {
            "from": "이차장",
            "text": "L/C 조건이랑 불일치하는 부분이 있어요. 이대로 네고하면 Discrepancy 발생합니다. 수정 필수예요.",
        },
    }
    if career == "manager":
        base["normal"]["text"] = "OK. ERP 반영 후 결재 올려."
        base["minor_error"]["text"] = "L/C 금액 재확인. 수정 후 올려."
        base["major_error"]["text"] = "Discrepancy 우려. 서류 전면 재확인 필요."
    return base


def _feedbacks_small(career):
    base = {
        "normal": {
            "from": "박대표",
            "text": "잘 처리했네. 입금 확인되면 바로 알려줘.",
        },
        "minor_error": {
            "from": "박대표",
            "text": "환율이나 금액 좀 다시 봐봐. 은행 통지서랑 맞는지 확인해.",
        },
        "major_error": {
            "from": "박대표",
            "text": "이거 은행에 내면 안 돼. CI 금액이랑 맞는지부터 다시 확인해.",
        },
    }
    if career == "manager":
        base["normal"]["text"] = "OK. 입금 확인되면 보고해."
        base["minor_error"]["text"] = "환율 재확인해."
        base["major_error"]["text"] = "금액 불일치. 수정 후 재제출."
    return base


# --- 과장급 이벤트: L/C discrepancy 발견 ---

_MANAGER_EVENTS = {
    "discrepancy_alert": {
        "trigger": "discrepancy_alert",
        "type": "time_pressure",
        "text": "은행에서 연락 왔습니다. 서류에 하자(discrepancy)가 발견되었다고 합니다. 수정 서류를 제출해야 합니다.",
        "options": [
            {"id": "A", "text": "즉시 수정 서류 준비하여 은행에 재제출", "next_event": "resolved"},
            {"id": "B", "text": "바이어에게 연락하여 하자 수용(waiver) 요청", "next_event": "resolved"},
        ],
    },
    "resolved": {
        "trigger": "resolved",
        "type": "info",
        "text": "상황이 정리되었습니다. 대금 수령 절차를 진행합니다.",
        "options": [],
    },
}


def _events_by_career(career):
    """과장급만 discrepancy 이벤트 발생."""
    if career == "manager":
        return _MANAGER_EVENTS
    return {}


# --- 시나리오 텍스트 ---

_SCENARIO_TEXTS = {
    ("ncs", "staff"): (
        "한성키친웨어 수출팀 신입사원. 김과장이 '베트남 바이어한테 선적 완료됐으니 "
        "대금 수령 처리 해줘. T/T 건이니까 은행에 서류 제출하고 입금 확인까지 진행해'라고 지시했다."
    ),
    ("ncs", "senior"): (
        "한성키친웨어 수출팀 2년차 대리. 베트남 바이어 건 선적이 완료되었다. "
        "T/T 대금 수령을 위해 은행 네고 서류를 준비하고 입금 절차를 진행하라."
    ),
    ("ncs", "manager"): (
        "한성키친웨어 수출팀 과장. 베트남 바이어 건 대금 수령이 지연되고 있다. "
        "환율 변동이 우려되니 신속하게 처리하라."
    ),
    ("large_corp", "staff"): (
        "코어세미 해외영업팀 신입. 이차장이 '상해 건 L/C 네고 서류 준비해줘. "
        "CI, B/L 등 서류 다 갖춰서 은행에 매입 신청해야 해. L/C 조건이랑 정확히 맞춰야 해'라고 지시했다."
    ),
    ("large_corp", "senior"): (
        "코어세미 해외영업팀 3년차 대리. 상해 건 L/C at sight 네고를 진행해야 한다. "
        "서류 매입 신청을 위해 은행에 제출할 네고 서류를 준비하라."
    ),
    ("large_corp", "manager"): (
        "코어세미 해외영업팀 과장. 상해 건 L/C 유효기일이 임박하여 긴급 네고를 진행해야 한다. "
        "환율 변동도 심하니 신속하게 처리하라."
    ),
    ("small_corp", "staff"): (
        "K-뷰티랩 수출팀 신입. 박대표가 '도쿄 바이어 건 선적 끝났으니 대금 받아야지. "
        "은행 가서 서류 제출하고 입금 처리해줘'라고 말했다."
    ),
    ("small_corp", "senior"): (
        "K-뷰티랩 수출팀 대리. 도쿄 바이어 건 T/T 대금 수령 절차를 진행해야 한다. "
        "은행에 서류를 제출하고 입금을 확인하라."
    ),
    ("small_corp", "manager"): (
        "K-뷰티랩 수출 담당 과장. 도쿄 바이어 건 대금이 아직 입금되지 않았다. "
        "환율이 계속 떨어지고 있어 빠른 처리가 필요하다."
    ),
}

# --- 시나리오명 ---

_SCENARIO_NAMES = {
    ("ncs", "staff"): "대금수령 — NCS/사원",
    ("ncs", "senior"): "대금수령 — NCS/대리",
    ("ncs", "manager"): "대금수령 — NCS/과장",
    ("large_corp", "staff"): "대금수령 — 대기업/사원",
    ("large_corp", "senior"): "대금수령 — 대기업/대리",
    ("large_corp", "manager"): "대금수령 — 대기업/과장",
    ("small_corp", "staff"): "대금수령 — 중소/사원",
    ("small_corp", "senior"): "대금수령 — 중소/대리",
    ("small_corp", "manager"): "대금수령 — 중소/과장",
}


# --- Factory ---

def _build_scenarios():
    """3 Tier × 3 Career = 9 시나리오 생성."""
    scenarios = []

    tier_configs = [
        {
            "tier": "ncs",
            "answer_keys": _NCS_ANSWER_KEYS,
            "ref_docs": _NCS_REF_DOCS,
            "task_data": _NCS_TASK_DATA,
            "feedbacks_fn": _feedbacks_ncs,
            "industry": None,
            "situation_from_map": {
                "staff": "manager",
                "senior": "manager",
                "manager": "system",
            },
        },
        {
            "tier": "large_corp",
            "answer_keys": _LARGE_ANSWER_KEYS,
            "ref_docs": _LARGE_REF_DOCS,
            "task_data": _LARGE_TASK_DATA,
            "feedbacks_fn": _feedbacks_large,
            "industry": "반도체",
            "situation_from_map": {
                "staff": "manager",
                "senior": "manager",
                "manager": "system",
            },
        },
        {
            "tier": "small_corp",
            "answer_keys": _SMALL_ANSWER_KEYS,
            "ref_docs": _SMALL_REF_DOCS,
            "task_data": _SMALL_TASK_DATA,
            "feedbacks_fn": _feedbacks_small,
            "industry": "화장품",
            "situation_from_map": {
                "staff": "manager",
                "senior": "manager",
                "manager": "buyer",
            },
        },
    ]

    career_configs = {
        "staff": {"difficulty": 2, "time_pressure": False},
        "senior": {"difficulty": 3, "time_pressure": False},
        "manager": {"difficulty": 4, "time_pressure": True},
    }

    for tc in tier_configs:
        for career, cc in career_configs.items():
            key = (tc["tier"], career)
            scenarios.append({
                "task_id": TASK_ID,
                "tier": tc["tier"],
                "career_level": career,
                "scenario_name": _SCENARIO_NAMES[key],
                "scenario_text": _SCENARIO_TEXTS[key],
                "situation_from": tc["situation_from_map"][career],
                "time_pressure": cc["time_pressure"],
                "difficulty": cc["difficulty"],
                "version": "1.0",
                "industry": tc["industry"],
                "task_specific_data": tc["task_data"],
                "reference_docs": tc["ref_docs"],
                "answer_keys": tc["answer_keys"],
                "events": _events_by_career(career),
                "feedbacks": tc["feedbacks_fn"](career),
            })

    return scenarios


PAYMENT_SCENARIOS = _build_scenarios()


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # 1. 기존 PAYMENT_001 관련 데이터 삭제 (task_results FK 먼저)
        scenario_ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == TASK_ID)
        )).scalars().all()
        if scenario_ids:
            await db.execute(
                delete(TaskResult).where(TaskResult.scenario_id.in_(scenario_ids))
            )
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()

        # 2. 가이드 텍스트 삽입
        for gt in PAYMENT_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        await db.flush()

        # 3. 필드 매핑 삽입
        for fm in PAYMENT_FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        await db.flush()

        # 4. 시나리오 삽입
        for s_data in PAYMENT_SCENARIOS:
            db.add(Scenario(**s_data))
        await db.flush()

        await db.commit()

        # 5. 요약
        print(f"\n{TASK_ID} 시딩 완료!")
        print(f"   TaskGuideTexts: {len(PAYMENT_GUIDE_TEXTS)}개 (12필드 x 3레벨)")
        print(f"   TaskFieldMappings: {len(PAYMENT_FIELD_MAPPINGS)}개")
        print(f"   Scenarios: {len(PAYMENT_SCENARIOS)}개 (3 Tier x 3 Career)")
        print(f"\n   시나리오 목록:")
        for s in PAYMENT_SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
