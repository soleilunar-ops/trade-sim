"""Step 5.11: IM_ACCT_001 시드 — 2 시나리오 + 36 가이드텍스트 + 3 매핑 + 13 필드 + 1 레이아웃 + 1 데이터플로우.

수입 회계처리: DocViewerPanel(ACCOUNTING_SLIP, 40%) + FormPanel(60%).
수입 회계전표 작성 — 차변/대변 계정 설정 및 Landed Cost 계산.
2종: NCS(사원) — 기본 수입 회계전표 (원재료/외상매입금), 대기업(대리) — 기계장치 Landed Cost 포함.
실행: docker-compose exec backend python -m scripts.seed_im_acct_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_field import TaskField
from app.models.task_layout import TaskLayout
from app.models.task_data_flow import TaskDataFlow
from app.models.task_result import TaskResult

TASK_ID = "IM_ACCT_001"

# ============================================================
# 1. 가이드 텍스트: 12 필드 × 3 레벨 = 36개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # ── section: entry ──

    # journal_date
    {"field_key": "journal_date", "guide_level": 3,
     "guide_text": "분개 전표의 기표일을 입력하세요. 수입 회계전표의 기표일은 통관 완료일(수입신고 수리일)을 기준으로 합니다. 통관이 완료되어야 관세 납부 의무가 확정되고, 그 시점에 매입 인식이 가능합니다. YYYY-MM-DD 형식으로 입력합니다."},
    {"field_key": "journal_date", "guide_level": 2,
     "guide_text": "기표일 = 통관 완료일(수입신고 수리일). 매입 인식 시점."},
    {"field_key": "journal_date", "guide_level": 1,
     "guide_text": "기표일 확인"},

    # account_debit
    {"field_key": "account_debit", "guide_level": 3,
     "guide_text": "차변 계정과목을 선택하세요. 수입 거래에서 차변은 자산의 증가를 의미합니다. 원재료를 수입하면 '원재료', 상품을 수입하면 '상품', 기계·설비를 수입하면 '기계장치', 소모성 물품이면 '소모품'을 선택합니다. 수입하는 물품의 성격에 따라 적절한 계정을 선택해야 합니다."},
    {"field_key": "account_debit", "guide_level": 2,
     "guide_text": "차변 = 자산 증가. 원재료/상품/기계장치/소모품 중 물품 성격에 맞게 선택."},
    {"field_key": "account_debit", "guide_level": 1,
     "guide_text": "차변 계정 선택"},

    # account_credit
    {"field_key": "account_credit", "guide_level": 3,
     "guide_text": "대변 계정과목을 선택하세요. 수입 거래에서 대변은 채무의 발생을 의미합니다. 수입대금 미지급 시 '외상매입금', 관세가 미납이면 '미지급관세', 은행에서 바로 결제했으면 '보통예금' 또는 '당좌예금'을 선택합니다. 일반적으로 수입대금은 외상매입금, 관세는 별도로 미지급관세로 처리합니다."},
    {"field_key": "account_credit", "guide_level": 2,
     "guide_text": "대변 = 채무 발생. 외상매입금(수입대금), 미지급관세(관세), 보통/당좌예금(즉시결제)."},
    {"field_key": "account_credit", "guide_level": 1,
     "guide_text": "대변 계정 선택"},

    # amount_krw
    {"field_key": "amount_krw", "guide_level": 3,
     "guide_text": "분개 금액을 원화(KRW)로 입력하세요. 수입대금이 외화인 경우 통관일 기준 관세청 고시 환율을 적용하여 원화로 환산합니다. 수입신고필증의 과세가격(원화)을 참고하면 됩니다. 원 단위까지 정확하게 입력합니다."},
    {"field_key": "amount_krw", "guide_level": 2,
     "guide_text": "분개 금액(원화). 수입신고필증 과세가격 참조. 환율 적용 후 원화 금액."},
    {"field_key": "amount_krw", "guide_level": 1,
     "guide_text": "원화 금액 입력"},

    # reference_no
    {"field_key": "reference_no", "guide_level": 3,
     "guide_text": "참조번호를 입력하세요. 수입 회계전표에서는 수입신고번호를 참조번호로 사용합니다. 수입신고필증에 기재된 신고번호(예: 123-45-6789)를 입력합니다. 이 번호로 세관 신고 내역과 회계전표를 연결할 수 있습니다."},
    {"field_key": "reference_no", "guide_level": 2,
     "guide_text": "참조번호 = 수입신고번호. 세관 신고 내역과 연결."},
    {"field_key": "reference_no", "guide_level": 1,
     "guide_text": "수입신고번호 입력"},

    # ── section: landed_cost ──

    # purchase_price
    {"field_key": "purchase_price", "guide_level": 3,
     "guide_text": "매입 단가(구매가격)를 원화로 입력하세요. Landed Cost 계산의 기본이 되는 금액으로, 수입대금(Invoice 금액)을 원화로 환산한 금액입니다. FOB 조건이면 물품 가격만, CIF 조건이면 운임+보험이 포함된 가격일 수 있으니 무역조건(Incoterms)을 확인하세요."},
    {"field_key": "purchase_price", "guide_level": 2,
     "guide_text": "구매가격(원화). Invoice 금액 환산. FOB/CIF에 따라 포함 범위 상이."},
    {"field_key": "purchase_price", "guide_level": 1,
     "guide_text": "구매가격 입력"},

    # customs_duty
    {"field_key": "customs_duty", "guide_level": 3,
     "guide_text": "관세액을 입력하세요. 관세는 수입신고필증에 기재된 관세액을 그대로 입력합니다. 관세 = 과세가격 × 관세율이며, HS코드에 따라 세율이 다릅니다. FTA 협정세율이 적용되면 기본세율보다 낮을 수 있습니다. Landed Cost에 포함되는 필수 항목입니다."},
    {"field_key": "customs_duty", "guide_level": 2,
     "guide_text": "관세액. 수입신고필증 확인. 과세가격 × 관세율. Landed Cost 필수 포함."},
    {"field_key": "customs_duty", "guide_level": 1,
     "guide_text": "관세액 입력"},

    # vat_amount
    {"field_key": "vat_amount", "guide_level": 3,
     "guide_text": "부가가치세(VAT) 금액을 입력하세요. 수입 부가세 = (과세가격 + 관세액) × 10%입니다. 수입신고필증에 기재된 부가세액을 확인하여 입력합니다. 부가세는 매입세액 공제 대상이므로 정확하게 기재해야 합니다. Landed Cost에는 일반적으로 부가세를 포함하지 않지만, 총 수입원가 산출 시 참고합니다."},
    {"field_key": "vat_amount", "guide_level": 2,
     "guide_text": "부가세 = (과세가격+관세) × 10%. 매입세액 공제 대상. 수입신고필증 확인."},
    {"field_key": "vat_amount", "guide_level": 1,
     "guide_text": "부가세 입력"},

    # freight_cost
    {"field_key": "freight_cost", "guide_level": 3,
     "guide_text": "해상/항공 운임을 입력하세요. 수출국에서 수입항까지의 국제 운송비입니다. FOB 조건이면 운임이 별도이므로 Landed Cost에 가산해야 하고, CIF 조건이면 이미 Invoice 금액에 포함되어 있을 수 있습니다. 운임 영수증(Freight Invoice)이나 B/L에서 확인합니다."},
    {"field_key": "freight_cost", "guide_level": 2,
     "guide_text": "국제 운임. FOB면 별도 가산, CIF면 포함 여부 확인. B/L 참조."},
    {"field_key": "freight_cost", "guide_level": 1,
     "guide_text": "운임 입력"},

    # insurance_cost
    {"field_key": "insurance_cost", "guide_level": 3,
     "guide_text": "적하보험료를 입력하세요. 수입 화물에 대한 해상보험료입니다. CIF 조건이면 보험료가 Invoice에 포함되어 있을 수 있고, FOB/CFR 조건이면 수입자가 별도로 부보합니다. 보험증권(Insurance Policy)에서 보험료를 확인합니다. 보험 미가입 시 0을 입력합니다."},
    {"field_key": "insurance_cost", "guide_level": 2,
     "guide_text": "적하보험료. CIF 포함 여부 확인. 미가입 시 0."},
    {"field_key": "insurance_cost", "guide_level": 1,
     "guide_text": "보험료 입력"},

    # thc
    {"field_key": "thc", "guide_level": 3,
     "guide_text": "THC(Terminal Handling Charge, 터미널 화물 처리비)를 입력하세요. 수입항 터미널에서 컨테이너를 하역·이동하는 데 드는 비용입니다. 선사 또는 터미널 운영사에서 청구하며, 컨테이너 크기(20ft/40ft)에 따라 금액이 다릅니다. D/O 교환 시 확인한 비용을 입력합니다."},
    {"field_key": "thc", "guide_level": 2,
     "guide_text": "THC = 터미널 화물 처리비. 컨테이너 크기별 상이. D/O 비용 참조."},
    {"field_key": "thc", "guide_level": 1,
     "guide_text": "THC 입력"},

    # total_landed_cost
    {"field_key": "total_landed_cost", "guide_level": 3,
     "guide_text": "총 Landed Cost(총 수입원가)를 계산하여 입력하세요. Landed Cost = 구매가격 + 관세 + 부가세 + 운임 + 보험료 + THC입니다. 이 금액이 실제 수입 물품의 취득원가가 되며, 재고 평가와 원가 계산의 기준이 됩니다. 각 항목을 모두 합산하여 정확하게 계산하세요."},
    {"field_key": "total_landed_cost", "guide_level": 2,
     "guide_text": "총 Landed Cost = 구매가격+관세+부가세+운임+보험료+THC. 취득원가 기준."},
    {"field_key": "total_landed_cost", "guide_level": 1,
     "guide_text": "총 수입원가 계산"},
]

# ============================================================
# 2. 필드 매핑: 3개 (DocViewerPanel 하이라이트)
# ============================================================

FIELD_MAPPINGS = [
    {"field_key": "journal_date",  "source_doc": "ACCOUNTING_SLIP", "source_field": "journal_date",  "highlight_color": "yellow"},
    {"field_key": "account_debit", "source_doc": "ACCOUNTING_SLIP", "source_field": "debit_account", "highlight_color": "blue"},
    {"field_key": "amount_krw",    "source_doc": "ACCOUNTING_SLIP", "source_field": "amount",        "highlight_color": "green"},
]

# ============================================================
# 3. 태스크 필드: 13개 (2 sections)
# ============================================================

FIELDS = [
    # ── Section: entry (분개 정보) ── 6 fields
    {
        "field_key": "journal_date", "field_label": "기표일",
        "field_type": "date", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "entry", "placeholder": "2026-03-20",
        "help_text": "회계전표 기표일 (통관 완료일 기준)",
    },
    {
        "field_key": "account_debit", "field_label": "차변 계정",
        "field_type": "select", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "entry",
        "options": {"choices": ["원재료", "상품", "기계장치", "소모품"]},
        "help_text": "차변(자산 증가) 계정과목",
    },
    {
        "field_key": "account_credit", "field_label": "대변 계정",
        "field_type": "select", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "entry",
        "options": {"choices": ["외상매입금", "미지급관세", "보통예금", "당좌예금"]},
        "help_text": "대변(채무 발생) 계정과목",
    },
    {
        "field_key": "amount_krw", "field_label": "분개 금액 (원)",
        "field_type": "number", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "entry", "placeholder": "67500000",
        "help_text": "수입대금 원화 환산액",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "description", "field_label": "적요",
        "field_type": "text", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "entry", "placeholder": "베트남산 냉동새우 수입대금",
        "help_text": "거래 적요 (품명·거래성격)",
    },
    {
        "field_key": "reference_no", "field_label": "참조번호",
        "field_type": "text", "field_order": 6, "is_required": False, "is_critical": False,
        "section": "entry", "placeholder": "123-45-6789",
        "help_text": "수입신고번호 등 참조번호",
    },

    # ── Section: landed_cost (Landed Cost 계산) ── 7 fields
    {
        "field_key": "purchase_price", "field_label": "구매가격 (원)",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": True,
        "section": "landed_cost", "placeholder": "67500000",
        "help_text": "Invoice 금액 원화 환산. Landed Cost 기본 금액",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "customs_duty", "field_label": "관세액 (원)",
        "field_type": "number", "field_order": 8, "is_required": False, "is_critical": True,
        "section": "landed_cost", "placeholder": "6750000",
        "help_text": "수입신고필증 관세액. 과세가격 × 관세율",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "vat_amount", "field_label": "부가세 (원)",
        "field_type": "number", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "landed_cost", "placeholder": "7425000",
        "help_text": "(과세가격+관세) × 10%",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "freight_cost", "field_label": "운임 (원)",
        "field_type": "number", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "landed_cost", "placeholder": "3000000",
        "help_text": "해상/항공 국제운임",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "insurance_cost", "field_label": "보험료 (원)",
        "field_type": "number", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "landed_cost", "placeholder": "500000",
        "help_text": "적하보험료. 미가입 시 0",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "thc", "field_label": "THC (원)",
        "field_type": "number", "field_order": 12, "is_required": False, "is_critical": False,
        "section": "landed_cost", "placeholder": "180000",
        "help_text": "Terminal Handling Charge (터미널 화물 처리비)",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "total_landed_cost", "field_label": "총 Landed Cost (원)",
        "field_type": "number", "field_order": 13, "is_required": False, "is_critical": True,
        "section": "landed_cost", "placeholder": "85355000",
        "help_text": "총 수입원가 = 구매가격+관세+부가세+운임+보험료+THC",
        "validation_rule": {"min": 0},
    },
]

# ============================================================
# 4. 레이아웃: DocViewerPanel(ACCOUNTING_SLIP, 40%) + FormPanel(60%)
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "left": {"panel": "DocViewerPanel", "doc_type": "ACCOUNTING_SLIP", "width": "40%"},
    "center": {"panel": "FormPanel", "width": "60%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "FormPanel"},
        {"name": "전표", "panel": "DocViewerPanel", "doc_type": "ACCOUNTING_SLIP"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 2종
# ============================================================

# ── Scenario 1: NCS / staff — 기본 수입 회계전표 작성 ──

_NCS_ANSWER_KEYS = {
    "journal_date": "2026-03-20",
    "account_debit": "원재료",
    "account_credit": "외상매입금",
    "amount_krw": "67500000",
    "description": "",
    "reference_no": "123-45-6789",
    "purchase_price": "67500000",
    "customs_duty": "6750000",
    "vat_amount": "7425000",
    "freight_cost": "3000000",
    "insurance_cost": "500000",
    "thc": "180000",
    "total_landed_cost": "85355000",
}

_NCS_TASK_DATA = {
    "import_dec_no": "123-45-6789",
    "product": "냉동새우",
    "origin": "베트남",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "회계전표 잘 작성했어요. 차변 원재료, 대변 외상매입금 맞고, Landed Cost까지 정확하게 계산했네.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "세액이나 운임 항목이 좀 틀린 것 같아. 수입신고필증 보고 다시 확인해봐.",
    },
    "major_error": {
        "from": "김과장",
        "text": "차변/대변 계정이 맞지 않아. 수입거래는 원재료 차변, 외상매입금 대변이 기본이야.",
    },
}

_NCS_REFERENCE_DOCS = [
    {
        "doc_type": "ACCOUNTING_SLIP",
        "doc_name": "수입 회계전표 양식",
        "fields": {
            "journal_date": "2026-03-20",
            "debit_account": "원재료",
            "credit_account": "외상매입금",
            "amount": "67,500,000",
            "description": "베트남산 냉동새우 수입대금",
            "reference": "수입신고번호 123-45-6789",
        },
    },
]

# ── Scenario 2: large_corp / senior — 기계장치 Landed Cost 포함 ──

_LARGE_ANSWER_KEYS = {
    "journal_date": "2026-03-22",
    "account_debit": "기계장치",
    "account_credit": "외상매입금",
    "amount_krw": "270000000",
    "description": "",
    "reference_no": "987-65-4321",
    "purchase_price": "270000000",
    "customs_duty": "21600000",
    "vat_amount": "29160000",
    "freight_cost": "15000000",
    "insurance_cost": "2700000",
    "thc": "350000",
    "total_landed_cost": "338810000",
}

_LARGE_TASK_DATA = {
    "import_dec_no": "987-65-4321",
    "product": "산업기계",
    "origin": "독일",
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "기계장치 수입 회계처리 정확해요. Landed Cost 항목별로 빠짐없이 잘 정리했네. 자산 등록 준비하면 돼.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "운임이나 보험료 확인해봐. CIF 조건이면 운임+보험이 포함된 금액인지 별도인지 구분해야 해.",
    },
    "major_error": {
        "from": "이차장",
        "text": "기계장치 수입이면 차변 계정을 기계장치로 잡아야 해. 원재료가 아니라.",
    },
}

_LARGE_REFERENCE_DOCS = [
    {
        "doc_type": "ACCOUNTING_SLIP",
        "doc_name": "수입 회계전표 양식",
        "fields": {
            "journal_date": "2026-03-22",
            "debit_account": "기계장치",
            "credit_account": "외상매입금",
            "amount": "270,000,000",
            "description": "독일산 산업기계 수입",
            "reference": "수입신고번호 987-65-4321",
        },
    },
]

SCENARIOS = [
    # NCS / staff — 기본 수입 회계전표 작성 (원재료 / 외상매입금)
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "수입 회계처리 — NCS/사원 (원재료 수입)",
        "scenario_text": (
            "한양식품 수입팀에서 근무 중이다. 김과장이 "
            "'베트남산 냉동새우 수입 건 통관 완료됐으니까 회계전표 작성해줘. "
            "수입대금 67,500,000원 기준으로 차변은 원재료, 대변은 외상매입금으로 잡고. "
            "관세 6,750,000원, 부가세 7,425,000원도 별도로 정리해. "
            "그리고 Landed Cost도 계산해서 총 수입원가가 얼마인지 알려줘.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _NCS_TASK_DATA,
        "reference_docs": _NCS_REFERENCE_DOCS,
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
    },
    # large_corp / senior — 기계장치 수입 Landed Cost 포함
    {
        "tier": "large_corp",
        "career_level": "senior",
        "scenario_name": "수입 회계처리 — 대기업/대리 (기계장치 Landed Cost)",
        "scenario_text": (
            "대한무역 재무팀 대리로 근무 중이다. 이차장이 "
            "'독일에서 산업기계 수입한 건 통관 끝났으니까 회계전표 작성해. "
            "수입대금 270,000,000원이고 차변은 기계장치로 잡아. "
            "관세 8% 적용이니까 21,600,000원, 부가세까지 정리하고. "
            "Landed Cost 계산도 해서 총 자산 취득원가 산출해줘. "
            "운임 1,500만, 보험료 270만, THC 35만 포함이야.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "기계",
        "task_specific_data": _LARGE_TASK_DATA,
        "reference_docs": _LARGE_REFERENCE_DOCS,
        "answer_keys": _LARGE_ANSWER_KEYS,
        "events": [],
        "feedbacks": _LARGE_FEEDBACKS,
    },
]

# ============================================================
# 6. 데이터 플로우: 1개 (IM_DEC_001 → IM_ACCT_001)
# ============================================================

DATA_FLOWS = [
    {
        "from_task_id": "IM_DEC_001",
        "to_task_id": TASK_ID,
        "mapping_type": "reference",
        "description": "수입신고서 과세가격/세액을 회계처리 시 참조",
        "field_mappings": {
            "customs_duty": "customs_duty",
            "vat_amount": "vat_amount",
        },
    },
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 IM_ACCT_001 관련 데이터 삭제 (idempotent) ──
        existing_scenario_ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == TASK_ID)
        )).scalars().all()
        if existing_scenario_ids:
            await db.execute(
                delete(TaskResult).where(TaskResult.scenario_id.in_(existing_scenario_ids))
            )
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.execute(delete(TaskField).where(TaskField.task_id == TASK_ID))
        await db.execute(delete(TaskLayout).where(TaskLayout.task_id == TASK_ID))
        await db.execute(delete(TaskDataFlow).where(
            (TaskDataFlow.from_task_id == TASK_ID) | (TaskDataFlow.to_task_id == TASK_ID)
        ))
        await db.flush()
        print(f"  기존 {TASK_ID} 관련 데이터 삭제 완료")

        # ── 2. task_fields 삽입 ──
        for f in FIELDS:
            db.add(TaskField(task_id=TASK_ID, **f))
        await db.flush()
        print(f"  TaskFields: {len(FIELDS)}개 추가")

        # ── 3. task_layout 삽입 ──
        db.add(TaskLayout(
            task_id=TASK_ID,
            layout_desktop=LAYOUT_DESKTOP,
            layout_mobile=LAYOUT_MOBILE,
        ))
        await db.flush()
        print(f"  TaskLayout: 1개 추가")

        # ── 4. 시나리오 삽입 ──
        for s in SCENARIOS:
            db.add(Scenario(task_id=TASK_ID, **s))
        await db.flush()
        print(f"  Scenarios: {len(SCENARIOS)}개 추가")

        # ── 5. 가이드 텍스트 삽입 ──
        for g in GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **g))
        await db.flush()
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (12필드 x 3레벨)")

        # ── 6. 필드 매핑 삽입 ──
        for m in FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **m))
        await db.flush()
        print(f"  TaskFieldMappings: {len(FIELD_MAPPINGS)}개 추가")

        # ── 7. 데이터 플로우 삽입 ──
        for df in DATA_FLOWS:
            db.add(TaskDataFlow(**df))
        await db.flush()
        print(f"  TaskDataFlows: {len(DATA_FLOWS)}개 추가")

        await db.commit()

        # ── 8. 요약 ──
        print(f"\n{'='*60}")
        print(f"  {TASK_ID} 시딩 완료!")
        print(f"{'='*60}")
        print(f"  필드:       {len(FIELDS)}개 (2 sections)")
        print(f"  시나리오:   {len(SCENARIOS)}개 (NCS/사원 + 대기업/대리)")
        print(f"  가이드:     {len(GUIDE_TEXTS)}개 (12 필드 x 3 레벨)")
        print(f"  매핑:       {len(FIELD_MAPPINGS)}개")
        print(f"  레이아웃:   1개 (Desktop + Mobile)")
        print(f"  데이터플로우: {len(DATA_FLOWS)}개")
        print(f"{'='*60}")

        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            events_count = len(s.get("events", []))
            answer_count = len(s.get("answer_keys", {}))
            print(
                f"    {s['tier']:12s} x {s['career_level']:8s} "
                f"-> {s['scenario_name']} "
                f"(난이도:{s['difficulty']}, 정답:{answer_count}필드, 이벤트:{events_count}개)"
            )


if __name__ == "__main__":
    asyncio.run(seed())
