"""Step 5.2: LC_001 시드 — 4 시나리오 + 54 가이드텍스트 + 12 매핑 + 28 필드 + 1 레이아웃.

L/C 개설 / T/T 송금: DocViewerPanel(40%) + FormPanel(60%).
수입계약서를 기반으로 L/C 개설 신청서를 작성하거나 T/T 송금 신청서를 작성.
4종: NCS(사원/L/C at sight) + 대기업(사원/L/C usance) + 중소(사원/L/C 소금액) + 중소(사원/T/T).
실행: docker-compose exec backend python -m scripts.seed_lc_open_scenarios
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

TASK_ID = "LC_001"

# ============================================================
# 1. 가이드 텍스트: 18 필드(L/C) × 3 레벨 = 54개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # ── L/C 필드 가이드 ──

    # lc_no
    {"field_key": "lc_no", "guide_level": 3,
     "guide_text": "L/C 번호를 입력하세요. 개설은행에서 부여하는 고유번호입니다. SWIFT MT700 양식 상단(Field 20)에 기재됩니다. 아직 개설 전이라면 은행에서 부여받을 예정 번호를 기재하거나 비워둡니다."},
    {"field_key": "lc_no", "guide_level": 2,
     "guide_text": "개설은행 부여 L/C 번호. MT700 Field 20."},
    {"field_key": "lc_no", "guide_level": 1,
     "guide_text": "L/C 번호"},

    # issuing_bank
    {"field_key": "issuing_bank", "guide_level": 3,
     "guide_text": "개설은행을 입력하세요. L/C를 발행하는 한국 측 은행입니다. 거래은행의 영문 정식명칭을 기재합니다. 예: KEB Hana Bank, Seoul. 개설은행의 SWIFT코드(BIC)도 확인해두면 좋습니다."},
    {"field_key": "issuing_bank", "guide_level": 2,
     "guide_text": "L/C 발행 은행. 거래은행의 영문 정식명칭 기재."},
    {"field_key": "issuing_bank", "guide_level": 1,
     "guide_text": "개설은행"},

    # date_of_issue
    {"field_key": "date_of_issue", "guide_level": 3,
     "guide_text": "L/C 개설일을 입력하세요. MT700 Field 31C에 해당합니다. 은행에서 실제로 L/C를 발행하는 날짜입니다. 개설 신청일과 다를 수 있으니, 은행 확인 후 기재하세요."},
    {"field_key": "date_of_issue", "guide_level": 2,
     "guide_text": "L/C 발행일 (Field 31C). 은행 확인 후 기재."},
    {"field_key": "date_of_issue", "guide_level": 1,
     "guide_text": "개설일"},

    # expiry_date
    {"field_key": "expiry_date", "guide_level": 3,
     "guide_text": "L/C 유효기일을 입력하세요. MT700 Field 31D에 해당합니다. 이 날짜까지 수출자가 서류를 제시해야 합니다. 보통 최종 선적일로부터 21일을 더한 날짜로 설정합니다. 유효기일이 지나면 L/C가 무효가 됩니다."},
    {"field_key": "expiry_date", "guide_level": 2,
     "guide_text": "L/C 유효기일 (Field 31D). 선적일 + 21일이 일반적."},
    {"field_key": "expiry_date", "guide_level": 1,
     "guide_text": "유효기일"},

    # applicant
    {"field_key": "applicant", "guide_level": 3,
     "guide_text": "개설의뢰인(Applicant)을 입력하세요. MT700 Field 50에 해당합니다. L/C를 개설 요청하는 수입자(우리 회사)의 정식 영문 상호와 주소를 기재합니다. 수입계약서의 Buyer와 동일해야 합니다."},
    {"field_key": "applicant", "guide_level": 2,
     "guide_text": "개설의뢰인 (Field 50). 수입자 영문 상호 + 주소."},
    {"field_key": "applicant", "guide_level": 1,
     "guide_text": "개설의뢰인"},

    # beneficiary
    {"field_key": "beneficiary", "guide_level": 3,
     "guide_text": "수익자(Beneficiary)를 입력하세요. MT700 Field 59에 해당합니다. L/C 대금을 수령할 수출자(상대방)의 정식 영문 상호와 주소를 기재합니다. 수입계약서의 Seller와 정확히 일치해야 합니다. 한 글자라도 다르면 은행에서 거절할 수 있습니다."},
    {"field_key": "beneficiary", "guide_level": 2,
     "guide_text": "수익자 (Field 59). 계약서 Seller 상호와 정확히 일치 필수."},
    {"field_key": "beneficiary", "guide_level": 1,
     "guide_text": "수익자 (Seller)"},

    # amount
    {"field_key": "amount", "guide_level": 3,
     "guide_text": "L/C 금액을 입력하세요. MT700 Field 32B에 해당합니다. 수입계약서의 총 금액(Total Amount)과 일치해야 합니다. 통화 코드와 함께 기재합니다. L/C 금액이 계약 금액보다 적으면 수출자가 선적을 거부할 수 있습니다."},
    {"field_key": "amount", "guide_level": 2,
     "guide_text": "L/C 금액 (Field 32B). 계약서 Total Amount와 일치 확인."},
    {"field_key": "amount", "guide_level": 1,
     "guide_text": "L/C 금액"},

    # currency
    {"field_key": "currency", "guide_level": 3,
     "guide_text": "결제 통화를 선택하세요. 수입계약서에 명시된 통화를 선택합니다. USD(미국 달러), EUR(유로), JPY(일본 엔), CNY(중국 위안) 중 하나입니다. L/C 금액의 통화와 일치해야 합니다."},
    {"field_key": "currency", "guide_level": 2,
     "guide_text": "결제 통화. 계약서 통화와 동일."},
    {"field_key": "currency", "guide_level": 1,
     "guide_text": "통화"},

    # available_with
    {"field_key": "available_with", "guide_level": 3,
     "guide_text": "매입은행(Available With)을 입력하세요. MT700 Field 41A에 해당합니다. 수출자가 서류를 제시하고 대금을 수령할 은행입니다. 보통 'Any bank in beneficiary's country'로 지정하거나, 수출자 거래은행을 지정합니다."},
    {"field_key": "available_with", "guide_level": 2,
     "guide_text": "매입은행 (Field 41A). 수출자 측 서류 제시 은행."},
    {"field_key": "available_with", "guide_level": 1,
     "guide_text": "매입은행"},

    # drafts_at
    {"field_key": "drafts_at", "guide_level": 3,
     "guide_text": "환어음 지급 조건을 입력하세요. MT700 Field 42C에 해당합니다. 'at sight'는 서류 도착 즉시 지급, 'XX days after sight'는 서류 확인 후 XX일 후 지급입니다. 계약서의 결제조건과 일치해야 합니다."},
    {"field_key": "drafts_at", "guide_level": 2,
     "guide_text": "환어음 조건 (Field 42C). at sight = 일람불, XX days = 기한부."},
    {"field_key": "drafts_at", "guide_level": 1,
     "guide_text": "환어음 조건"},

    # partial_shipment
    {"field_key": "partial_shipment", "guide_level": 3,
     "guide_text": "분할선적 허용 여부를 선택하세요. MT700 Field 43P에 해당합니다. 'Allowed'는 여러 번에 나눠 선적 가능, 'Not Allowed'는 1회 선적만 가능합니다. 수입계약서의 조건을 확인하세요."},
    {"field_key": "partial_shipment", "guide_level": 2,
     "guide_text": "분할선적 (Field 43P). 계약서 조건 확인."},
    {"field_key": "partial_shipment", "guide_level": 1,
     "guide_text": "분할선적"},

    # transshipment
    {"field_key": "transshipment", "guide_level": 3,
     "guide_text": "환적 허용 여부를 선택하세요. MT700 Field 43T에 해당합니다. 'Allowed'는 중간 항구에서 다른 선박으로 옮겨 싣기 가능, 'Not Allowed'는 직항만 가능합니다. 대부분의 경우 환적을 허용합니다."},
    {"field_key": "transshipment", "guide_level": 2,
     "guide_text": "환적 (Field 43T). 대부분 Allowed가 일반적."},
    {"field_key": "transshipment", "guide_level": 1,
     "guide_text": "환적"},

    # port_of_loading
    {"field_key": "port_of_loading", "guide_level": 3,
     "guide_text": "선적항을 입력하세요. MT700 Field 44E에 해당합니다. 수출국의 항구이며, 수입계약서에 기재된 선적항과 일치해야 합니다. 예: Ho Chi Minh, Vietnam. 선적항이 L/C와 B/L에서 다르면 하자(discrepancy)가 됩니다."},
    {"field_key": "port_of_loading", "guide_level": 2,
     "guide_text": "선적항 (Field 44E). 계약서 선적항과 일치 필수."},
    {"field_key": "port_of_loading", "guide_level": 1,
     "guide_text": "선적항"},

    # port_of_discharge
    {"field_key": "port_of_discharge", "guide_level": 3,
     "guide_text": "양륙항을 입력하세요. MT700 Field 44F에 해당합니다. 수입국(한국)의 항구입니다. 수입계약서의 도착항과 일치해야 합니다. 예: Busan, Korea. 이 항구에서 수입통관이 이루어집니다."},
    {"field_key": "port_of_discharge", "guide_level": 2,
     "guide_text": "양륙항 (Field 44F). 계약서 양륙항과 일치."},
    {"field_key": "port_of_discharge", "guide_level": 1,
     "guide_text": "양륙항"},

    # latest_shipment_date
    {"field_key": "latest_shipment_date", "guide_level": 3,
     "guide_text": "최종 선적기일을 입력하세요. MT700 Field 44C에 해당합니다. 이 날짜까지 수출자가 물품을 선적해야 합니다. 수입계약서의 선적기일과 일치해야 합니다. 선적기일이 L/C 유효기일보다 앞서야 합니다."},
    {"field_key": "latest_shipment_date", "guide_level": 2,
     "guide_text": "최종 선적일 (Field 44C). 계약서 선적일과 일치. 유효기일보다 앞서야 함."},
    {"field_key": "latest_shipment_date", "guide_level": 1,
     "guide_text": "최종 선적일"},

    # description_of_goods
    {"field_key": "description_of_goods", "guide_level": 3,
     "guide_text": "물품 명세를 입력하세요. MT700 Field 45A에 해당합니다. 수입계약서의 품명, 규격, 수량, 단가를 기재합니다. Commercial Invoice(CI)와 정확히 일치해야 하므로, 계약서 문구를 그대로 옮기는 것이 안전합니다."},
    {"field_key": "description_of_goods", "guide_level": 2,
     "guide_text": "물품 명세 (Field 45A). 계약서 Description of Goods 그대로 기재."},
    {"field_key": "description_of_goods", "guide_level": 1,
     "guide_text": "물품 명세"},

    # documents_required
    {"field_key": "documents_required", "guide_level": 3,
     "guide_text": "요구서류를 입력하세요. MT700 Field 46A에 해당합니다. 수출자가 제시해야 할 서류 목록입니다. 일반적으로 Signed Commercial Invoice, Packing List, Bill of Lading (3/3 original)을 포함합니다. 업종에 따라 검역증명서, 건강증명서, 원산지증명서 등을 추가합니다."},
    {"field_key": "documents_required", "guide_level": 2,
     "guide_text": "요구서류 (Field 46A). CI, PL, B/L 3/3 기본 + 업종별 추가 서류."},
    {"field_key": "documents_required", "guide_level": 1,
     "guide_text": "요구서류"},

    # additional_conditions
    {"field_key": "additional_conditions", "guide_level": 3,
     "guide_text": "추가 조건을 입력하세요. MT700 Field 47A에 해당합니다. L/C에 별도로 명시할 특약사항입니다. 예: 'All documents must indicate L/C number', 'Third party documents acceptable' 등. 수입계약서의 Special Conditions을 참조하세요."},
    {"field_key": "additional_conditions", "guide_level": 2,
     "guide_text": "추가 조건 (Field 47A). 계약서 Special Conditions 참조."},
    {"field_key": "additional_conditions", "guide_level": 1,
     "guide_text": "추가 조건"},
]

# ============================================================
# 2. 필드 매핑: LC_MT700 / IMPORT_CONTRACT → FormPanel (DocViewerPanel 하이라이트)
# ============================================================

FIELD_MAPPINGS = [
    # L/C 시나리오용: LC_MT700 문서에서 FormPanel 필드로 매핑
    {"field_key": "beneficiary",          "source_doc": "LC_MT700",        "source_field": "beneficiary",          "highlight_color": "yellow"},
    {"field_key": "amount",               "source_doc": "LC_MT700",        "source_field": "amount",               "highlight_color": "green"},
    {"field_key": "currency",             "source_doc": "LC_MT700",        "source_field": "currency",             "highlight_color": "green"},
    {"field_key": "drafts_at",            "source_doc": "LC_MT700",        "source_field": "drafts_at",            "highlight_color": "blue"},
    {"field_key": "port_of_loading",      "source_doc": "LC_MT700",        "source_field": "port_of_loading",      "highlight_color": "orange"},
    {"field_key": "port_of_discharge",    "source_doc": "LC_MT700",        "source_field": "port_of_discharge",    "highlight_color": "orange"},
    {"field_key": "latest_shipment_date", "source_doc": "LC_MT700",        "source_field": "latest_shipment_date", "highlight_color": "purple"},
    {"field_key": "partial_shipment",     "source_doc": "LC_MT700",        "source_field": "partial_shipment",     "highlight_color": "blue"},
    {"field_key": "transshipment",        "source_doc": "LC_MT700",        "source_field": "transshipment",        "highlight_color": "blue"},
    {"field_key": "description_of_goods", "source_doc": "LC_MT700",        "source_field": "description_of_goods", "highlight_color": "yellow"},
    {"field_key": "documents_required",   "source_doc": "LC_MT700",        "source_field": "documents_required",   "highlight_color": "purple"},
    {"field_key": "additional_conditions","source_doc": "LC_MT700",        "source_field": "additional_conditions", "highlight_color": "purple"},
]

# ============================================================
# 3. 태스크 필드: L/C 18개 + T/T 10개 = 28개 (payment_type 분기)
# ============================================================
# 주의: LC_001은 L/C와 T/T 두 가지 결제방식을 하나의 task_id로 처리.
# is_required=False로 통일: 프론트엔드에서 payment_type 기반 조건부 필수 처리.
# is_critical: 채점 시 중요도 반영 (rule_evaluate에서 사용).

FIELDS = [
    # ── Section: lc_basic (L/C 기본 정보) ──
    {
        "field_key": "lc_no", "field_label": "L/C No. (신용장 번호)",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": False,
        "section": "lc_basic", "placeholder": "M052620XXXXX",
        "help_text": "개설은행에서 부여하는 L/C 고유번호 (MT700 Field 20)",
    },
    {
        "field_key": "issuing_bank", "field_label": "Issuing Bank (개설은행)",
        "field_type": "text", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "lc_basic", "placeholder": "KEB Hana Bank, Seoul",
        "help_text": "L/C를 발행하는 은행의 영문 정식명칭",
    },
    {
        "field_key": "date_of_issue", "field_label": "Date of Issue (개설일)",
        "field_type": "date", "field_order": 3, "is_required": False, "is_critical": False,
        "section": "lc_basic", "placeholder": "2026-03-15",
    },
    {
        "field_key": "expiry_date", "field_label": "Date of Expiry (유효기일)",
        "field_type": "date", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "lc_basic", "placeholder": "2026-05-11",
        "help_text": "최종 선적일 + 21일이 일반적. Field 31D",
    },

    # ── Section: lc_parties (당사자) ──
    {
        "field_key": "applicant", "field_label": "Applicant (개설의뢰인/수입자)",
        "field_type": "textarea", "field_order": 5, "is_required": False, "is_critical": True,
        "section": "lc_parties", "placeholder": "Hanyang Foods Co., Ltd.\n15 Yangjae-daero, Seocho-gu, Seoul, Korea",
        "help_text": "수입자(우리 회사) 영문 상호 + 주소. Field 50",
    },
    {
        "field_key": "beneficiary", "field_label": "Beneficiary (수익자/수출자)",
        "field_type": "textarea", "field_order": 6, "is_required": False, "is_critical": True,
        "section": "lc_parties", "placeholder": "Saigon Seafood Processing Co., Ltd.\n88 Nguyen Van Linh, Ho Chi Minh, Vietnam",
        "help_text": "수출자 영문 상호 + 주소. 계약서 Seller와 정확히 일치 필수. Field 59",
    },

    # ── Section: lc_amount (금액) ──
    {
        "field_key": "amount", "field_label": "Amount (금액)",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": True,
        "section": "lc_amount", "placeholder": "50000.00",
        "help_text": "계약서 Total Amount와 일치. Field 32B",
        "validation_rule": {"min": 0.01},
    },
    {
        "field_key": "currency", "field_label": "Currency (통화)",
        "field_type": "select", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "lc_amount",
        "options": {"choices": ["USD", "EUR", "JPY", "CNY"]},
    },

    # ── Section: lc_terms (L/C 조건) ──
    {
        "field_key": "available_with", "field_label": "Available With (매입은행)",
        "field_type": "text", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "lc_terms", "placeholder": "Any bank in beneficiary's country",
        "help_text": "수출자 측 서류 제시 은행. Field 41A",
    },
    {
        "field_key": "drafts_at", "field_label": "Drafts at (환어음 조건)",
        "field_type": "select", "field_order": 10, "is_required": False, "is_critical": True,
        "section": "lc_terms",
        "options": {"choices": ["at sight", "30 days after sight", "60 days after sight", "90 days after sight"]},
        "help_text": "at sight = 일람불, XX days = 기한부. Field 42C",
    },
    {
        "field_key": "confirmation", "field_label": "Confirmation (확인)",
        "field_type": "select", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "lc_terms",
        "options": {"choices": ["Without", "Confirm", "May Add"]},
        "help_text": "확인은행 추가 여부. Without이 일반적",
    },

    # ── Section: lc_shipping (선적 조건) ──
    {
        "field_key": "partial_shipment", "field_label": "Partial Shipment (분할선적)",
        "field_type": "select", "field_order": 12, "is_required": False, "is_critical": False,
        "section": "lc_shipping",
        "options": {"choices": ["Allowed", "Not Allowed"]},
        "help_text": "계약서 조건 확인. Field 43P",
    },
    {
        "field_key": "transshipment", "field_label": "Transshipment (환적)",
        "field_type": "select", "field_order": 13, "is_required": False, "is_critical": False,
        "section": "lc_shipping",
        "options": {"choices": ["Allowed", "Not Allowed"]},
        "help_text": "대부분 Allowed. Field 43T",
    },
    {
        "field_key": "port_of_loading", "field_label": "Port of Loading (선적항)",
        "field_type": "text", "field_order": 14, "is_required": False, "is_critical": False,
        "section": "lc_shipping", "placeholder": "Ho Chi Minh, Vietnam",
        "help_text": "수출국 항구. Field 44E",
    },
    {
        "field_key": "port_of_discharge", "field_label": "Port of Discharge (양륙항)",
        "field_type": "text", "field_order": 15, "is_required": False, "is_critical": False,
        "section": "lc_shipping", "placeholder": "Busan, Korea",
        "help_text": "수입통관 항구. Field 44F",
    },
    {
        "field_key": "latest_shipment_date", "field_label": "Latest Shipment Date (최종 선적기일)",
        "field_type": "date", "field_order": 16, "is_required": False, "is_critical": True,
        "section": "lc_shipping",
        "help_text": "계약서 선적기일과 일치. 유효기일보다 앞서야 함. Field 44C",
    },

    # ── Section: lc_docs (서류 및 물품) ──
    {
        "field_key": "description_of_goods", "field_label": "Description of Goods (물품 명세)",
        "field_type": "textarea", "field_order": 17, "is_required": False, "is_critical": True,
        "section": "lc_docs",
        "placeholder": "Frozen Processed Shrimp (Black Tiger, Peeled & Deveined, IQF), Size: 26/30\n10 MT at USD 5,000.00/MT\nFOB Ho Chi Minh, Vietnam",
        "help_text": "계약서 Description of Goods 그대로 기재. CI와 일치 필수. Field 45A",
    },
    {
        "field_key": "documents_required", "field_label": "Documents Required (요구서류)",
        "field_type": "textarea", "field_order": 18, "is_required": False, "is_critical": True,
        "section": "lc_docs",
        "placeholder": "Signed Commercial Invoice in triplicate\nPacking List in triplicate\nFull set (3/3) of clean on board Bill of Lading...",
        "help_text": "수출자가 제시할 서류 목록. CI, PL, B/L 3/3 기본. Field 46A",
    },
    {
        "field_key": "additional_conditions", "field_label": "Additional Conditions (추가 조건)",
        "field_type": "textarea", "field_order": 19, "is_required": False, "is_critical": False,
        "section": "lc_docs",
        "placeholder": "All documents must indicate L/C number and contract number...",
        "help_text": "L/C 특약사항. Field 47A",
    },

    # ── Section: tt_info (T/T 송금 정보) — T/T 시나리오 전용 ──
    # is_required/is_critical = False: 프론트엔드에서 payment_type=tt일 때만 노출/필수 처리
    {
        "field_key": "remittance_type", "field_label": "Remittance Type (송금 유형)",
        "field_type": "select", "field_order": 20, "is_required": False, "is_critical": False,
        "section": "tt_info",
        "options": {"choices": ["Advance (선지급)", "Deferred (후지급)", "Split (분할)"]},
        "help_text": "송금 방식 선택. Split은 선지급+후지급 분할",
    },
    {
        "field_key": "advance_ratio", "field_label": "Advance Ratio (선지급 비율 %)",
        "field_type": "number", "field_order": 21, "is_required": False, "is_critical": False,
        "section": "tt_info", "placeholder": "30",
        "help_text": "Split 송금 시 선지급 비율. 예: 30%",
        "validation_rule": {"min": 0, "max": 100},
    },
    {
        "field_key": "beneficiary_bank", "field_label": "Beneficiary Bank (수취은행)",
        "field_type": "text", "field_order": 22, "is_required": False, "is_critical": False,
        "section": "tt_info", "placeholder": "Bank of China, Shenzhen Branch",
        "help_text": "수출자 거래은행의 영문명",
    },
    {
        "field_key": "beneficiary_account", "field_label": "Beneficiary Account (수취계좌)",
        "field_type": "text", "field_order": 23, "is_required": False, "is_critical": False,
        "section": "tt_info", "placeholder": "6228 4800 XXXX XXXX XXX",
        "help_text": "수출자 계좌번호",
    },
    {
        "field_key": "swift_code", "field_label": "SWIFT/BIC Code",
        "field_type": "text", "field_order": 24, "is_required": False, "is_critical": False,
        "section": "tt_info", "placeholder": "BKCHCNBJ45A",
        "help_text": "수취은행의 SWIFT 코드 (8 또는 11자리)",
        "validation_rule": {"pattern": "^[A-Z]{4}[A-Z]{2}[A-Z0-9]{2}([A-Z0-9]{3})?$"},
    },
    {
        "field_key": "remittance_amount", "field_label": "Remittance Amount (송금 금액)",
        "field_type": "number", "field_order": 25, "is_required": False, "is_critical": False,
        "section": "tt_info", "placeholder": "4500.00",
        "help_text": "이번에 송금할 금액. Split이면 선지급 금액",
        "validation_rule": {"min": 0.01},
    },
    {
        "field_key": "remittance_currency", "field_label": "Currency (송금 통화)",
        "field_type": "select", "field_order": 26, "is_required": False, "is_critical": False,
        "section": "tt_info",
        "options": {"choices": ["USD", "EUR", "JPY", "CNY"]},
    },
    {
        "field_key": "purpose_code", "field_label": "Purpose Code (거래 사유)",
        "field_type": "select", "field_order": 27, "is_required": False, "is_critical": False,
        "section": "tt_info",
        "options": {"choices": ["물품 대금 (수입)", "서비스 대금", "기타"]},
        "help_text": "외국환거래 목적 코드",
    },
    {
        "field_key": "reference_no", "field_label": "Reference No. (참조번호)",
        "field_type": "text", "field_order": 28, "is_required": False, "is_critical": False,
        "section": "tt_info", "placeholder": "IC-2026-CN-055",
        "help_text": "수입계약 번호 등 참조 정보",
    },
]

# ============================================================
# 4. 레이아웃
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "left": {"panel": "DocViewerPanel", "width": "40%"},
    "center": {"panel": "FormPanel", "width": "60%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "FormPanel"},
        {"name": "참조문서", "panel": "DocViewerPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 4종
# ============================================================

# ── Scenario 1: NCS / staff — L/C at sight (베트남 냉동새우, 수입) ──

_NCS_REF_DOCS = [
    {
        "doc_type": "LC_MT700",
        "doc_name": "L/C 개설신청서 (MT700 양식)",
        "data": {
            "form_type": "MT700",
            "field_20_documentary_credit_number": "(은행 부여 예정)",
            "field_31C_date_of_issue": "2026-03-15",
            "field_31D_date_of_expiry": "2026-05-11",
            "field_31D_place_of_expiry": "Vietnam",
            "field_50_applicant": "Hanyang Foods Co., Ltd.\n15 Yangjae-daero, Seocho-gu, Seoul 06774, Korea",
            "field_59_beneficiary": "Saigon Seafood Processing Co., Ltd.\n88 Nguyen Van Linh, Binh Chanh District, Ho Chi Minh City, Vietnam",
            "field_32B_currency_code": "USD",
            "field_32B_amount": 50000.00,
            "field_41A_available_with": "Any bank in Vietnam",
            "field_42C_drafts_at": "at sight",
            "field_43P_partial_shipment": "Not Allowed",
            "field_43T_transshipment": "Allowed",
            "field_44E_port_of_loading": "Ho Chi Minh, Vietnam",
            "field_44F_port_of_discharge": "Busan, Korea",
            "field_44C_latest_shipment_date": "2026-04-20",
            "field_45A_description_of_goods": (
                "Frozen Processed Shrimp (Black Tiger, Peeled & Deveined, IQF), Size: 26/30\n"
                "Quantity: 10 MT at USD 5,000.00 per MT\n"
                "FOB Ho Chi Minh, Vietnam\n"
                "Contract No.: IC-2026-VN-038"
            ),
            "field_46A_documents_required": (
                "+Signed Commercial Invoice in triplicate\n"
                "+Full set of Packing List in triplicate\n"
                "+Full set (3/3) of clean on board ocean Bill of Lading made out to order of KEB Hana Bank, "
                "Seoul, marked 'Freight Collect', notify applicant\n"
                "+Phytosanitary Certificate issued by competent authority of exporting country\n"
                "+Health Certificate issued by competent authority of exporting country"
            ),
            "field_47A_additional_conditions": (
                "+All documents must indicate L/C number and contract number IC-2026-VN-038\n"
                "+Insurance covered by applicant\n"
                "+Packing: 10kg carton box\n"
                "+Third party documents not acceptable"
            ),
            "field_49_confirmation": "Without",
            "issuing_bank": "KEB Hana Bank, Seoul",
            "contract_reference": "IC-2026-VN-038",
        },
    },
]

_NCS_ANSWER_KEYS = {
    "lc_no": "",
    "issuing_bank": "KEB Hana Bank, Seoul",
    "date_of_issue": "2026-03-15",
    "expiry_date": "2026-05-11",
    "applicant": "Hanyang Foods Co., Ltd.\n15 Yangjae-daero, Seocho-gu, Seoul 06774, Korea",
    "beneficiary": "Saigon Seafood Processing Co., Ltd.\n88 Nguyen Van Linh, Binh Chanh District, Ho Chi Minh City, Vietnam",
    "amount": 50000.00,
    "currency": "USD",
    "available_with": "Any bank in Vietnam",
    "drafts_at": "at sight",
    "partial_shipment": "Not Allowed",
    "transshipment": "Allowed",
    "port_of_loading": "Ho Chi Minh, Vietnam",
    "port_of_discharge": "Busan, Korea",
    "latest_shipment_date": "2026-04-20",
    "description_of_goods": (
        "Frozen Processed Shrimp (Black Tiger, Peeled & Deveined, IQF), Size: 26/30\n"
        "Quantity: 10 MT at USD 5,000.00 per MT\n"
        "FOB Ho Chi Minh, Vietnam\n"
        "Contract No.: IC-2026-VN-038"
    ),
    "documents_required": (
        "Signed Commercial Invoice in triplicate\n"
        "Full set of Packing List in triplicate\n"
        "Full set (3/3) of clean on board ocean Bill of Lading made out to order of KEB Hana Bank, "
        "Seoul, marked 'Freight Collect', notify applicant\n"
        "Phytosanitary Certificate issued by competent authority of exporting country\n"
        "Health Certificate issued by competent authority of exporting country"
    ),
    "additional_conditions": (
        "All documents must indicate L/C number and contract number IC-2026-VN-038\n"
        "Insurance covered by applicant\n"
        "Packing: 10kg carton box\n"
        "Third party documents not acceptable"
    ),
}

_NCS_TASK_DATA = {
    "payment_type": "lc",
    "direction": "import",
    "buyer_company": "한양식품 주식회사 (Hanyang Foods Co., Ltd.)",
    "seller_company": "Saigon Seafood Processing Co., Ltd.",
    "contract_no": "IC-2026-VN-038",
    "product_name": "냉동새우 가공품 (Black Tiger, IQF)",
    "product_name_en": "Frozen Processed Shrimp (Black Tiger, Peeled & Deveined, IQF)",
    "total_amount": 50000.00,
    "currency": "USD",
    "incoterms": "FOB",
    "payment_method": "L/C at sight",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "네, L/C 개설 신청서 잘 작성했어요. Beneficiary 정보도 계약서랑 일치하고, 요구서류도 빠짐없이 넣었네요. 이제 은행에 제출하면 됩니다. 검역증명서랑 건강증명서 요구한 것도 잘했어요.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "대체로 괜찮은데, 몇 가지 확인해봐요. Beneficiary 이름이 계약서랑 정확히 일치하는지, 그리고 요구서류에 검역 관련 서류가 빠지지 않았는지 다시 한번 봐주세요.",
    },
    "major_error": {
        "from": "김과장",
        "text": "이건 좀 심각해요. L/C 금액이 계약서랑 다르거나, Beneficiary 정보가 틀리면 은행에서 거절당해요. 계약서를 다시 확인하고 처음부터 작성해주세요. L/C는 한 글자라도 틀리면 하자가 됩니다.",
    },
}

# ── Scenario 2: large_corp / staff — L/C usance 90 days (독일 기계, 대금액, 수입) ──

_LARGE_REF_DOCS = [
    {
        "doc_type": "LC_MT700",
        "doc_name": "L/C 개설신청서 (MT700 양식) — Usance",
        "data": {
            "form_type": "MT700",
            "field_20_documentary_credit_number": "(은행 부여 예정)",
            "field_31C_date_of_issue": "2026-03-12",
            "field_31D_date_of_expiry": "2026-06-30",
            "field_31D_place_of_expiry": "Germany",
            "field_50_applicant": "Daehan Precision Machinery Co., Ltd.\n220 Gongdan-ro, Namdong-gu, Incheon 21634, Korea",
            "field_59_beneficiary": "Muller Maschinenbau GmbH\nIndustriestrasse 45, 70469 Stuttgart, Germany",
            "field_32B_currency_code": "EUR",
            "field_32B_amount": 200000.00,
            "field_41A_available_with": "Deutsche Bank AG, Stuttgart",
            "field_42C_drafts_at": "90 days after sight",
            "field_43P_partial_shipment": "Allowed",
            "field_43T_transshipment": "Allowed",
            "field_44E_port_of_loading": "Hamburg, Germany",
            "field_44F_port_of_discharge": "Busan, Korea",
            "field_44C_latest_shipment_date": "2026-05-15",
            "field_45A_description_of_goods": (
                "CNC Lathe Machine, Model: ML-3200X\n"
                "Spindle Speed: 4500RPM, Chuck Size: 300mm\n"
                "Quantity: 2 UNITS at EUR 100,000.00 per UNIT\n"
                "CIF Busan, Korea\n"
                "Contract No.: IC-2026-DE-012"
            ),
            "field_46A_documents_required": (
                "+Signed Commercial Invoice in triplicate\n"
                "+Full set of Packing List in triplicate\n"
                "+Full set (3/3) of clean on board ocean Bill of Lading made out to order of "
                "Shinhan Bank, Seoul, marked 'Freight Prepaid', notify applicant\n"
                "+Certificate of Origin issued by German Chamber of Commerce\n"
                "+Installation Manual (1 copy)\n"
                "+Test Run Certificate issued by manufacturer"
            ),
            "field_47A_additional_conditions": (
                "+All documents must indicate L/C number and contract number IC-2026-DE-012\n"
                "+Insurance covered by beneficiary (CIF terms) — minimum 110% of invoice value, ICC(A)\n"
                "+Seller to provide 2 engineers for installation support (max 5 days), cost included in contract price\n"
                "+Warranty: 24 months from date of installation"
            ),
            "field_49_confirmation": "May Add",
            "issuing_bank": "Shinhan Bank, Seoul",
            "contract_reference": "IC-2026-DE-012",
        },
    },
]

_LARGE_ANSWER_KEYS = {
    "lc_no": "",
    "issuing_bank": "Shinhan Bank, Seoul",
    "date_of_issue": "2026-03-12",
    "expiry_date": "2026-06-30",
    "applicant": "Daehan Precision Machinery Co., Ltd.\n220 Gongdan-ro, Namdong-gu, Incheon 21634, Korea",
    "beneficiary": "Muller Maschinenbau GmbH\nIndustriestrasse 45, 70469 Stuttgart, Germany",
    "amount": 200000.00,
    "currency": "EUR",
    "available_with": "Deutsche Bank AG, Stuttgart",
    "drafts_at": "90 days after sight",
    "confirmation": "May Add",
    "partial_shipment": "Allowed",
    "transshipment": "Allowed",
    "port_of_loading": "Hamburg, Germany",
    "port_of_discharge": "Busan, Korea",
    "latest_shipment_date": "2026-05-15",
    "description_of_goods": (
        "CNC Lathe Machine, Model: ML-3200X\n"
        "Spindle Speed: 4500RPM, Chuck Size: 300mm\n"
        "Quantity: 2 UNITS at EUR 100,000.00 per UNIT\n"
        "CIF Busan, Korea\n"
        "Contract No.: IC-2026-DE-012"
    ),
    "documents_required": (
        "Signed Commercial Invoice in triplicate\n"
        "Full set of Packing List in triplicate\n"
        "Full set (3/3) of clean on board ocean Bill of Lading made out to order of "
        "Shinhan Bank, Seoul, marked 'Freight Prepaid', notify applicant\n"
        "Certificate of Origin issued by German Chamber of Commerce\n"
        "Installation Manual (1 copy)\n"
        "Test Run Certificate issued by manufacturer"
    ),
    "additional_conditions": (
        "All documents must indicate L/C number and contract number IC-2026-DE-012\n"
        "Insurance covered by beneficiary (CIF terms) — minimum 110% of invoice value, ICC(A)\n"
        "Seller to provide 2 engineers for installation support (max 5 days), cost included in contract price\n"
        "Warranty: 24 months from date of installation"
    ),
}

_LARGE_TASK_DATA = {
    "payment_type": "lc",
    "direction": "import",
    "buyer_company": "대한정밀기계 주식회사 (Daehan Precision Machinery Co., Ltd.)",
    "seller_company": "Muller Maschinenbau GmbH",
    "contract_no": "IC-2026-DE-012",
    "product_name": "CNC 선반 (ML-3200X)",
    "product_name_en": "CNC Lathe Machine, Model: ML-3200X",
    "total_amount": 200000.00,
    "currency": "EUR",
    "incoterms": "CIF",
    "payment_method": "L/C usance 90 days",
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "L/C 개설 신청서 잘 정리했네요. Usance 90일 조건 맞고, 금액도 20만 유로 정확합니다. CIF 조건이니까 보험은 수출자 부담인 거 맞고, 확인은행 May Add도 적절해요. 은행 제출하세요.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "전체적으로 나쁘지 않은데, 몇 가지 확인해보세요. 유효기일이 선적일로부터 충분한 여유가 있는지, 그리고 설비 수입이니까 설치 매뉴얼이나 시운전 성적서가 요구서류에 포함되어 있는지 다시 봐주세요.",
    },
    "major_error": {
        "from": "이차장",
        "text": "이건 그대로 은행에 제출하면 안 됩니다. 20만 유로짜리 설비 L/C인데 기본 조건이 틀려 있어요. 금액, Beneficiary 정보, 환어음 조건을 계약서와 대조해서 다시 작성하세요. 이 금액 규모에서 실수하면 회사 신용 문제가 됩니다.",
    },
}

# ── Scenario 3: sme (small_corp) / staff — L/C at sight (중국 소비재, 소금액, 수입) ──

_SME_LC_REF_DOCS = [
    {
        "doc_type": "LC_MT700",
        "doc_name": "L/C 개설신청서 (MT700 양식) — 소금액",
        "data": {
            "form_type": "MT700",
            "field_20_documentary_credit_number": "(은행 부여 예정)",
            "field_31C_date_of_issue": "2026-03-18",
            "field_31D_date_of_expiry": "2026-05-05",
            "field_31D_place_of_expiry": "China",
            "field_50_applicant": "Greenworld Trading Co., Ltd.\n78 Jungang-daero, Jung-gu, Busan 48939, Korea",
            "field_59_beneficiary": "Ningbo Evergreen Home Products Co., Ltd.\nRoom 2205, World Trade Center, Haishu District, Ningbo 315000, China",
            "field_32B_currency_code": "USD",
            "field_32B_amount": 15000.00,
            "field_41A_available_with": "Any bank in China",
            "field_42C_drafts_at": "at sight",
            "field_43P_partial_shipment": "Allowed",
            "field_43T_transshipment": "Allowed",
            "field_44E_port_of_loading": "Ningbo, China",
            "field_44F_port_of_discharge": "Busan, Korea",
            "field_44C_latest_shipment_date": "2026-04-10",
            "field_45A_description_of_goods": (
                "Bamboo Kitchen Utensil Set (Spatula, Ladle, Tongs, Spoon) — 12 PCS/Set\n"
                "Quantity: 500 Sets at USD 30.00 per Set\n"
                "FOB Ningbo, China\n"
                "Contract No.: IC-2026-CN-088"
            ),
            "field_46A_documents_required": (
                "+Signed Commercial Invoice in triplicate\n"
                "+Full set of Packing List in triplicate\n"
                "+Full set (3/3) of clean on board ocean Bill of Lading made out to order of "
                "Woori Bank, Busan, marked 'Freight Collect', notify applicant\n"
                "+Quality Inspection Certificate"
            ),
            "field_47A_additional_conditions": (
                "+All documents must indicate L/C number and contract number IC-2026-CN-088\n"
                "+Insurance covered by applicant\n"
                "+Packing in export standard carton boxes"
            ),
            "field_49_confirmation": "Without",
            "issuing_bank": "Woori Bank, Busan Branch",
            "contract_reference": "IC-2026-CN-088",
            "bank_note": "소금액 L/C — 개설수수료 약 0.15%, 최저수수료 USD 50 적용 가능",
        },
    },
]

_SME_LC_ANSWER_KEYS = {
    "lc_no": "",
    "issuing_bank": "Woori Bank, Busan Branch",
    "date_of_issue": "2026-03-18",
    "expiry_date": "2026-05-05",
    "applicant": "Greenworld Trading Co., Ltd.\n78 Jungang-daero, Jung-gu, Busan 48939, Korea",
    "beneficiary": "Ningbo Evergreen Home Products Co., Ltd.\nRoom 2205, World Trade Center, Haishu District, Ningbo 315000, China",
    "amount": 15000.00,
    "currency": "USD",
    "available_with": "Any bank in China",
    "drafts_at": "at sight",
    "partial_shipment": "Allowed",
    "transshipment": "Allowed",
    "port_of_loading": "Ningbo, China",
    "port_of_discharge": "Busan, Korea",
    "latest_shipment_date": "2026-04-10",
    "description_of_goods": (
        "Bamboo Kitchen Utensil Set (Spatula, Ladle, Tongs, Spoon) — 12 PCS/Set\n"
        "Quantity: 500 Sets at USD 30.00 per Set\n"
        "FOB Ningbo, China\n"
        "Contract No.: IC-2026-CN-088"
    ),
    "documents_required": (
        "Signed Commercial Invoice in triplicate\n"
        "Full set of Packing List in triplicate\n"
        "Full set (3/3) of clean on board ocean Bill of Lading made out to order of "
        "Woori Bank, Busan, marked 'Freight Collect', notify applicant\n"
        "Quality Inspection Certificate"
    ),
    "additional_conditions": (
        "All documents must indicate L/C number and contract number IC-2026-CN-088\n"
        "Insurance covered by applicant\n"
        "Packing in export standard carton boxes"
    ),
}

_SME_LC_TASK_DATA = {
    "payment_type": "lc",
    "direction": "import",
    "buyer_company": "그린월드무역 주식회사 (Greenworld Trading Co., Ltd.)",
    "seller_company": "Ningbo Evergreen Home Products Co., Ltd.",
    "contract_no": "IC-2026-CN-088",
    "product_name": "대나무 주방용품 세트",
    "product_name_en": "Bamboo Kitchen Utensil Set (Spatula, Ladle, Tongs, Spoon)",
    "total_amount": 15000.00,
    "currency": "USD",
    "incoterms": "FOB",
    "payment_method": "L/C at sight",
    "bank_fee_note": "소금액 L/C — 은행 수수료가 금액 대비 높을 수 있음 (최저수수료 적용)",
}

_SME_LC_FEEDBACKS = {
    "normal": {
        "from": "한팀장",
        "text": "네, L/C 신청서 잘 작성했어요. 금액이 1만 5천 달러라 소금액이긴 한데, L/C 개설하면 거래가 안전하니까 괜찮아요. 수수료 부담이 좀 있을 수 있는데, 이건 우리가 감수하는 부분이에요.",
    },
    "minor_error": {
        "from": "한팀장",
        "text": "거의 다 맞는데, 선적항이랑 유효기일을 다시 한번 확인해봐. 그리고 소금액이라 은행에서 최저수수료를 적용할 수 있으니까 그것도 참고해.",
    },
    "major_error": {
        "from": "한팀장",
        "text": "이건 안 되겠어. 기본 항목이 틀려 있으면 은행에서 바로 반려돼. Beneficiary 정보랑 금액, 선적조건을 계약서랑 대조해서 다시 써봐. 소금액이라고 대충 하면 안 돼.",
    },
}

# ── Scenario 4: sme (small_corp) / staff — T/T 송금 (중국 소비재, 수입) ──

_SME_TT_REF_DOCS = [
    {
        "doc_type": "IMPORT_CONTRACT",
        "doc_name": "수입계약서 IC-2026-CN-055 (T/T 결제)",
        "data": {
            "contract_no": "IC-2026-CN-055",
            "contract_date": "2026-03-08",
            "seller": {
                "name": "Shenzhen SmartTech Trading Co., Ltd.",
                "address": "Room 1208, Tech Tower, Nanshan District, Shenzhen 518057, China",
                "country": "China",
            },
            "buyer": {
                "name": "주식회사 모바일플러스 (MobilePlus Inc.)",
                "address": "42 Digital-ro, Guro-gu, Seoul 08390, Korea",
            },
            "goods": {
                "description": "Smartwatch Accessories Set (Silicone Band + Tempered Glass + Charging Cable), Compatible: Galaxy Watch 6",
                "hs_code": "9102.12-0000",
                "quantity": 5000,
                "unit": "PCS",
                "unit_price": 3.00,
                "total_amount": 15000.00,
                "currency": "USD",
            },
            "terms": {
                "payment_terms": "T/T (30% advance, 70% after B/L copy)",
                "incoterms": "FOB",
                "trade_terms_detail": "FOB Shenzhen, China",
            },
            "shipping": {
                "port_of_loading": "Shenzhen, China",
                "port_of_discharge": "Incheon, Korea",
                "latest_shipment_date": "2026-04-05",
                "partial_shipment": "Allowed",
                "transshipment": "Allowed",
            },
            "seller_bank_info": {
                "bank_name": "Bank of China, Shenzhen Nanshan Sub-branch",
                "swift_code": "BKCHCNBJ45A",
                "account_no": "7559 1100 8827 3301",
                "account_name": "Shenzhen SmartTech Trading Co., Ltd.",
            },
            "special_conditions": "Quality inspection certificate required before shipment. Defective rate must be less than 2%. Replacement for defective items within 30 days.",
        },
    },
]

_SME_TT_ANSWER_KEYS = {
    "remittance_type": "Split (분할)",
    "advance_ratio": 30,
    "beneficiary_bank": "Bank of China, Shenzhen Nanshan Sub-branch",
    "beneficiary_account": "7559 1100 8827 3301",
    "swift_code": "BKCHCNBJ45A",
    "remittance_amount": 4500.00,
    "remittance_currency": "USD",
    "purpose_code": "물품 대금 (수입)",
    "reference_no": "IC-2026-CN-055",
}

_SME_TT_TASK_DATA = {
    "payment_type": "tt",
    "direction": "import",
    "buyer_company": "주식회사 모바일플러스 (MobilePlus Inc.)",
    "seller_company": "Shenzhen SmartTech Trading Co., Ltd.",
    "contract_no": "IC-2026-CN-055",
    "product_name": "스마트워치 액세서리 세트",
    "product_name_en": "Smartwatch Accessories Set (Silicone Band + Tempered Glass + Charging Cable)",
    "total_amount": 15000.00,
    "currency": "USD",
    "incoterms": "FOB",
    "payment_method": "T/T (30% advance, 70% after B/L copy)",
    "advance_amount": 4500.00,
    "balance_amount": 10500.00,
}

_SME_TT_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "네, 송금 신청 잘 정리했어. 선금 30%에 4,500달러 맞고, SWIFT 코드도 확인했고. 이제 은행 가서 송금 처리해. 잔금 70%는 B/L 카피 받은 후에 보내면 돼.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "거의 맞긴 한데, 송금액이나 계좌번호 다시 한번 확인해봐. 계약서에 있는 은행 정보랑 대조해봐야 해. 한 자리라도 틀리면 송금이 안 돌아가거든.",
    },
    "major_error": {
        "from": "박대표",
        "text": "이건 안 돼. 송금 금액이 틀리거나 계좌 정보가 맞지 않으면 돈이 엉뚱한 데로 가. SWIFT 코드, 계좌번호, 금액 다 계약서 은행 정보에서 정확하게 옮겨 적어. 다시 해봐.",
    },
}

# ── 시나리오 4종 ──

SCENARIOS = [
    # NCS / staff — L/C at sight, 베트남 냉동새우 (수입)
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "L/C 개설 (수입) — NCS/사원 (At Sight)",
        "scenario_text": (
            "한양식품 수입팀 김과장이 'Saigon Seafood Processing에서 냉동새우 10MT 수입하기로 한 건, "
            "계약서 확인은 끝났지? 이제 L/C 개설 신청서를 작성해야 해요. MT700 양식에 맞춰서 "
            "은행에 제출할 내용을 정리해줘요. Beneficiary 정보, 금액, 선적조건, 요구서류를 "
            "계약서 기반으로 정확하게 기입해야 합니다. 특히 식품이니까 검역증명서도 "
            "요구서류에 넣어야 해요.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _NCS_TASK_DATA,
        "reference_docs": _NCS_REF_DOCS,
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
    },

    # large_corp / staff — L/C usance 90 days, 독일 CNC 선반 (수입)
    {
        "tier": "large_corp",
        "career_level": "staff",
        "scenario_name": "L/C 개설 (수입) — 대기업/사원 (Usance 90일)",
        "scenario_text": (
            "대한정밀기계 구매팀 이차장이 '독일 Muller Maschinenbau에서 CNC 선반 2대 수입 건, "
            "L/C 개설 신청 준비해주세요. Usance 90일 조건이고 금액이 20만 유로라 "
            "꼼꼼하게 작성해야 합니다. CIF 조건이니까 보험은 수출자 부담이에요. "
            "설비 수입이라 설치 매뉴얼이랑 시운전 성적서도 요구서류에 넣어야 하고, "
            "확인은행 추가도 검토해보세요. 금액이 크니까 실수 없이 해주세요.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "기계",
        "task_specific_data": _LARGE_TASK_DATA,
        "reference_docs": _LARGE_REF_DOCS,
        "answer_keys": _LARGE_ANSWER_KEYS,
        "events": [],
        "feedbacks": _LARGE_FEEDBACKS,
    },

    # sme (small_corp) / staff — L/C at sight, 중국 소비재, 소금액 (수입)
    {
        "tier": "small_corp",
        "career_level": "staff",
        "scenario_name": "L/C 개설 (수입) — 중소/사원 (소금액 At Sight)",
        "scenario_text": (
            "그린월드무역 한팀장이 '중국 Ningbo Evergreen에서 대나무 주방용품 세트 500세트 "
            "수입하기로 했어. 금액이 1만 5천 달러라 소금액이긴 한데, 첫 거래라 L/C로 "
            "가기로 했거든. L/C 개설 신청서 작성해봐. 소금액이라 은행 수수료가 "
            "금액 대비 좀 높을 수 있는데, 그래도 안전한 게 낫잖아. "
            "계약서 기반으로 정리해줘.'라고 말했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "생활용품",
        "task_specific_data": _SME_LC_TASK_DATA,
        "reference_docs": _SME_LC_REF_DOCS,
        "answer_keys": _SME_LC_ANSWER_KEYS,
        "events": [],
        "feedbacks": _SME_LC_FEEDBACKS,
    },

    # sme (small_corp) / staff — T/T 송금, 중국 전자부품 (수입)
    {
        "tier": "small_corp",
        "career_level": "staff",
        "scenario_name": "T/T 송금 (수입) — 중소/사원 (선금 30%)",
        "scenario_text": (
            "모바일플러스 박대표가 '중국 Shenzhen SmartTech에서 스마트워치 액세서리 5,000개 "
            "수입하는 건, 계약서는 확인했지? T/T 조건이니까 이제 선금 30% 송금 준비해줘. "
            "계약서에 있는 은행 정보 보고 송금 신청서 작성해봐. "
            "SWIFT 코드, 계좌번호 틀리면 돈이 안 가니까 정확하게 확인해야 해. "
            "선금 4,500달러 맞지? 이거 오늘 중으로 처리하자.'라고 말했다."
        ),
        "situation_from": "manager",
        "time_pressure": True,
        "difficulty": 1,
        "version": "1.0",
        "industry": "전자부품",
        "task_specific_data": _SME_TT_TASK_DATA,
        "reference_docs": _SME_TT_REF_DOCS,
        "answer_keys": _SME_TT_ANSWER_KEYS,
        "events": [],
        "feedbacks": _SME_TT_FEEDBACKS,
    },
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 LC_001 관련 데이터 삭제 (idempotent) ──
        # task_results가 scenario_id를 참조하므로 먼저 삭제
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
        # 데이터 플로우: IM_CONTRACT_001 → LC_001은 seed_im_contract_scenarios.py에서 관리
        # 여기서는 LC_001이 from_task_id인 플로우만 삭제 (향후 LC_001 → IM_DEC_001 등)
        await db.execute(delete(TaskDataFlow).where(TaskDataFlow.from_task_id == TASK_ID))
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (18필드 x 3레벨)")

        # ── 6. 필드 매핑 삽입 ──
        for m in FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **m))
        await db.flush()
        print(f"  TaskFieldMappings: {len(FIELD_MAPPINGS)}개 추가")

        # ── 7. 데이터 플로우 삽입 ──
        # LC_001 → IM_DEC_001 (L/C 번호, 금액 → 수입신고서)
        db.add(TaskDataFlow(
            from_task_id=TASK_ID,
            to_task_id="IM_DEC_001",
            mapping_type="reference",
            description="L/C 개설 정보를 수입신고서 작성 시 참조",
            field_mappings={
                "lc_no": "lc_no",
                "amount": "settlement_amount",
                "currency": "settlement_currency",
                "issuing_bank": "issuing_bank",
            },
        ))
        await db.flush()
        print(f"  TaskDataFlow: 1개 추가 ({TASK_ID} -> IM_DEC_001)")

        await db.commit()

        # ── 8. 요약 ──
        print(f"\n  {TASK_ID}: "
              f"{len(FIELDS)}필드, "
              f"{len(SCENARIOS)}시나리오, "
              f"{len(GUIDE_TEXTS)}가이드, "
              f"{len(FIELD_MAPPINGS)}매핑, "
              f"1레이아웃, "
              f"1플로우")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            pt = s["task_specific_data"].get("payment_type", "?")
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']} [{pt}]")


if __name__ == "__main__":
    asyncio.run(seed())
