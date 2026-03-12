"""Step 5.1: IM_CONTRACT_001 시드 — 3 시나리오 + 45 가이드텍스트 + 8 매핑 + 15 필드 + 1 레이아웃 + 1 데이터플로우.

수입계약서 확인: DocViewerPanel(40%) + FormPanel(60%).
셀러가 보낸 수입계약서(Import Contract)를 확인하고 주요 내용을 양식에 정확히 기입.
3종: NCS(사원/L/C) + 대기업(사원/D/A) + 중소(사원/T/T).
실행: docker-compose exec backend python -m scripts.seed_im_contract_scenarios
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

TASK_ID = "IM_CONTRACT_001"

# ============================================================
# 1. 가이드 텍스트: 15 필드 × 3 레벨 = 45개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # contract_no
    {"field_key": "contract_no", "guide_level": 3,
     "guide_text": "계약서에 기재된 계약번호를 그대로 입력하세요. 수입계약서 상단이나 제목 옆에 있습니다. 예: IC-2026-VN-001. 이 번호가 L/C 개설, 수입신고 등 후속 업무의 기준이 되므로 정확히 옮겨야 합니다."},
    {"field_key": "contract_no", "guide_level": 2,
     "guide_text": "계약서 상단의 계약번호. 후속 서류에서 계속 참조됨."},
    {"field_key": "contract_no", "guide_level": 1,
     "guide_text": "계약서 참조"},

    # contract_date
    {"field_key": "contract_date", "guide_level": 3,
     "guide_text": "계약 체결일을 입력하세요. 계약서에 기재된 날짜를 그대로 옮기면 됩니다. 이 날짜를 기준으로 선적기일, L/C 개설 기한 등이 산정되므로 정확하게 확인하세요."},
    {"field_key": "contract_date", "guide_level": 2,
     "guide_text": "계약서 기재 날짜. 선적기일 산정 기준."},
    {"field_key": "contract_date", "guide_level": 1,
     "guide_text": "계약일 확인"},

    # seller_name
    {"field_key": "seller_name", "guide_level": 3,
     "guide_text": "매도인(Seller)의 정식 영문 상호를 입력하세요. 계약서에 기재된 상호를 정확히 옮겨야 합니다. 'Co., Ltd.', 'GmbH', 'Inc.' 등 법인 형태까지 빠짐없이 기재하세요. L/C 개설 시 Beneficiary로 사용됩니다."},
    {"field_key": "seller_name", "guide_level": 2,
     "guide_text": "계약서 기재 Seller 상호. L/C의 Beneficiary가 됨."},
    {"field_key": "seller_name", "guide_level": 1,
     "guide_text": "Seller 상호"},

    # seller_country
    {"field_key": "seller_country", "guide_level": 3,
     "guide_text": "매도인(Seller)의 소재 국가를 입력하세요. 계약서의 Seller 주소에서 확인할 수 있습니다. 원산지와 다를 수 있으니 주의하세요. 수입신고 시 '수출국' 항목에 사용됩니다."},
    {"field_key": "seller_country", "guide_level": 2,
     "guide_text": "Seller 소재 국가. 수입신고 시 수출국 항목에 사용."},
    {"field_key": "seller_country", "guide_level": 1,
     "guide_text": "수출국 확인"},

    # product_name
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "수입 상품의 품명을 입력하세요. 계약서의 Description of Goods에 기재된 내용을 정확히 옮깁니다. 모델번호, 규격, 재질 등이 포함되어 있으면 모두 기재하세요. 이 품명이 L/C, 수입신고서에서 동일하게 사용됩니다."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "계약서 품명 그대로. 모델번호, 규격 포함 기재."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "계약서 품명"},

    # hs_code
    {"field_key": "hs_code", "guide_level": 3,
     "guide_text": "HS코드를 입력하세요. 계약서에 기재된 HS코드를 확인합니다. 형식은 0000.00-0000 (4자리.2자리-4자리)입니다. 이 코드로 관세율이 결정되고, FTA 혜택 적용 여부도 판단하므로 정확히 입력해야 합니다."},
    {"field_key": "hs_code", "guide_level": 2,
     "guide_text": "계약서 HS코드. 관세율과 FTA 적용 기준."},
    {"field_key": "hs_code", "guide_level": 1,
     "guide_text": "HS코드 확인"},

    # quantity
    {"field_key": "quantity", "guide_level": 3,
     "guide_text": "수량을 입력하세요. 계약서에 명시된 수량을 정확히 옮깁니다. 단위(MT, PCS, SET 등)도 확인하세요. L/C 개설 시 이 수량이 기준이 되며, 실제 선적 수량과 일치해야 합니다."},
    {"field_key": "quantity", "guide_level": 2,
     "guide_text": "계약서 수량. 단위 확인. L/C 개설 기준."},
    {"field_key": "quantity", "guide_level": 1,
     "guide_text": "수량 확인"},

    # unit
    {"field_key": "unit", "guide_level": 3,
     "guide_text": "수량의 단위를 입력하세요. 계약서에 기재된 단위를 그대로 옮깁니다. MT(메트릭톤), PCS(개), SET(세트), KG(킬로그램) 등이 있습니다. 빈칸이면 해당 없음으로 처리됩니다."},
    {"field_key": "unit", "guide_level": 2,
     "guide_text": "계약서 기재 단위. MT, PCS, SET, KG 등."},
    {"field_key": "unit", "guide_level": 1,
     "guide_text": "단위"},

    # unit_price
    {"field_key": "unit_price", "guide_level": 3,
     "guide_text": "단가를 입력하세요. 계약서에 명시된 단가를 그대로 기재합니다. 인코텀즈에 따라 단가에 운임/보험료 포함 여부가 달라집니다. FOB면 물품가격만, CIF면 운임+보험료 포함입니다. 소수점 이하 자릿수도 계약서와 동일하게 맞추세요."},
    {"field_key": "unit_price", "guide_level": 2,
     "guide_text": "계약서 단가. 인코텀즈별 포함 범위 확인."},
    {"field_key": "unit_price", "guide_level": 1,
     "guide_text": "단가 확인"},

    # total_amount
    {"field_key": "total_amount", "guide_level": 3,
     "guide_text": "총 금액은 Quantity x Unit Price로 자동 계산됩니다. 수량과 단가가 정확하면 자동으로 맞습니다. 계약서의 Total Amount와 일치하는지 반드시 확인하세요. L/C 개설 금액의 기준이 됩니다."},
    {"field_key": "total_amount", "guide_level": 2,
     "guide_text": "자동 계산. 계약서 금액과 대조 확인."},
    {"field_key": "total_amount", "guide_level": 1,
     "guide_text": "자동 계산"},

    # payment_terms
    {"field_key": "payment_terms", "guide_level": 3,
     "guide_text": "결제 조건을 선택하세요. 계약서의 Payment Terms 항목을 확인합니다. L/C(신용장), D/A(인수인도), D/P(지급인도), T/T(전신환송금) 등이 있습니다. 결제 조건에 따라 은행 업무 절차가 완전히 달라지므로 정확히 확인해야 합니다."},
    {"field_key": "payment_terms", "guide_level": 2,
     "guide_text": "계약서 결제조건. L/C, D/A, D/P, T/T 중 선택."},
    {"field_key": "payment_terms", "guide_level": 1,
     "guide_text": "결제조건"},

    # incoterms
    {"field_key": "incoterms", "guide_level": 3,
     "guide_text": "인코텀즈(무역 조건)를 선택하세요. 계약서의 Trade Terms 또는 Price Terms 항목에 있습니다. FOB=본선인도(운임 수입자 부담), CIF=운임보험료포함(운임 수출자 부담), CFR=운임포함. 인코텀즈에 따라 비용 부담과 위험 이전 시점이 달라집니다."},
    {"field_key": "incoterms", "guide_level": 2,
     "guide_text": "계약서 무역조건. FOB/CIF/CFR 등. 비용 부담 구분."},
    {"field_key": "incoterms", "guide_level": 1,
     "guide_text": "무역조건"},

    # currency
    {"field_key": "currency", "guide_level": 3,
     "guide_text": "결제 통화를 선택하세요. 계약서에 명시된 통화입니다. USD(미국 달러), EUR(유로), JPY(일본 엔), CNY(중국 위안) 중 선택합니다. 통화에 따라 환율 리스크가 달라지며, L/C 개설 시 이 통화가 적용됩니다."},
    {"field_key": "currency", "guide_level": 2,
     "guide_text": "계약서 결제 통화. L/C 개설 통화."},
    {"field_key": "currency", "guide_level": 1,
     "guide_text": "통화 확인"},

    # port_of_loading
    {"field_key": "port_of_loading", "guide_level": 3,
     "guide_text": "선적항(Port of Loading)을 입력하세요. 계약서에 기재된 선적항을 확인합니다. 수출국에 있는 항구입니다. 예: Ho Chi Minh, Vietnam. 선적항이 명시되어 있지 않으면 비워둬도 됩니다."},
    {"field_key": "port_of_loading", "guide_level": 2,
     "guide_text": "계약서 선적항. 수출국 항구."},
    {"field_key": "port_of_loading", "guide_level": 1,
     "guide_text": "선적항"},

    # port_of_discharge
    {"field_key": "port_of_discharge", "guide_level": 3,
     "guide_text": "양륙항(Port of Discharge)을 입력하세요. 계약서에 기재된 도착항입니다. 한국의 항구가 됩니다. 예: Busan, Korea. 이 항구에서 수입통관이 이루어지며, L/C에도 동일하게 기재됩니다."},
    {"field_key": "port_of_discharge", "guide_level": 2,
     "guide_text": "계약서 양륙항. 수입통관 항구."},
    {"field_key": "port_of_discharge", "guide_level": 1,
     "guide_text": "양륙항"},

    # latest_shipment_date
    {"field_key": "latest_shipment_date", "guide_level": 3,
     "guide_text": "최종 선적기일을 입력하세요. 계약서에 명시된 Latest Shipment Date 또는 Shipping Date입니다. 이 날짜까지 선적이 완료되어야 합니다. L/C에도 이 기일이 반영되며, 초과 시 계약 위반이 됩니다."},
    {"field_key": "latest_shipment_date", "guide_level": 2,
     "guide_text": "계약서 최종 선적일. L/C 조건에 반영."},
    {"field_key": "latest_shipment_date", "guide_level": 1,
     "guide_text": "선적기일"},
]

# ============================================================
# 2. 필드 매핑: IMPORT_CONTRACT → FormPanel (DocViewerPanel 하이라이트)
# ============================================================

FIELD_MAPPINGS = [
    {"field_key": "seller_name",          "source_doc": "IMPORT_CONTRACT", "source_field": "seller_name",          "highlight_color": "yellow"},
    {"field_key": "product_name",         "source_doc": "IMPORT_CONTRACT", "source_field": "product_name",         "highlight_color": "orange"},
    {"field_key": "quantity",             "source_doc": "IMPORT_CONTRACT", "source_field": "quantity",             "highlight_color": "green"},
    {"field_key": "unit_price",           "source_doc": "IMPORT_CONTRACT", "source_field": "unit_price",           "highlight_color": "green"},
    {"field_key": "payment_terms",        "source_doc": "IMPORT_CONTRACT", "source_field": "payment_terms",        "highlight_color": "blue"},
    {"field_key": "incoterms",            "source_doc": "IMPORT_CONTRACT", "source_field": "incoterms",            "highlight_color": "purple"},
    {"field_key": "port_of_discharge",    "source_doc": "IMPORT_CONTRACT", "source_field": "port_of_discharge",    "highlight_color": "yellow"},
    {"field_key": "latest_shipment_date", "source_doc": "IMPORT_CONTRACT", "source_field": "latest_shipment_date", "highlight_color": "blue"},
]

# ============================================================
# 3. 태스크 필드: 15개
# ============================================================

FIELDS = [
    # Section: basic (기본 정보)
    {
        "field_key": "contract_no", "field_label": "Contract No. (계약번호)",
        "field_type": "text", "field_order": 1, "is_required": True, "is_critical": False,
        "section": "basic", "placeholder": "IC-2026-VN-001",
        "help_text": "수입계약서에 기재된 계약번호",
    },
    {
        "field_key": "contract_date", "field_label": "Contract Date (계약일)",
        "field_type": "date", "field_order": 2, "is_required": True, "is_critical": False,
        "section": "basic", "placeholder": "2026-03-10",
    },
    {
        "field_key": "seller_name", "field_label": "Seller (매도인)",
        "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True,
        "section": "basic", "placeholder": "ABC Trading Co., Ltd.",
        "help_text": "매도인 정식 영문 상호. L/C의 Beneficiary가 됨",
    },
    {
        "field_key": "seller_country", "field_label": "Seller Country (매도인 국가)",
        "field_type": "text", "field_order": 4, "is_required": True, "is_critical": False,
        "section": "basic", "placeholder": "Vietnam",
        "help_text": "매도인 소재 국가",
    },

    # Section: goods (상품 정보)
    {
        "field_key": "product_name", "field_label": "Description of Goods (품명)",
        "field_type": "text", "field_order": 5, "is_required": True, "is_critical": False,
        "section": "goods", "placeholder": "Frozen Shrimp Product",
        "help_text": "수입 상품의 품명, 모델번호, 규격",
    },
    {
        "field_key": "hs_code", "field_label": "HS Code",
        "field_type": "text", "field_order": 6, "is_required": True, "is_critical": False,
        "section": "goods", "placeholder": "1605.21-0000",
        "help_text": "10자리 HS코드. 관세율 결정 기준",
        "validation_rule": {"pattern": "^\\d{4}\\.\\d{2}-\\d{4}$"},
    },
    {
        "field_key": "quantity", "field_label": "Quantity (수량)",
        "field_type": "number", "field_order": 7, "is_required": True, "is_critical": False,
        "section": "goods", "placeholder": "10",
        "validation_rule": {"min": 0.01},
    },
    {
        "field_key": "unit", "field_label": "Unit (단위)",
        "field_type": "text", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "goods", "placeholder": "MT, PCS, SET",
    },
    {
        "field_key": "unit_price", "field_label": "Unit Price (단가)",
        "field_type": "number", "field_order": 9, "is_required": True, "is_critical": False,
        "section": "goods", "placeholder": "5000.00",
        "validation_rule": {"min": 0.01},
    },
    {
        "field_key": "total_amount", "field_label": "Total Amount (총 금액)",
        "field_type": "calculated", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "goods",
        "calculation": "quantity * unit_price",
        "help_text": "Quantity x Unit Price 자동 계산",
    },

    # Section: terms (거래 조건)
    {
        "field_key": "payment_terms", "field_label": "Payment Terms (결제 조건)",
        "field_type": "select", "field_order": 11, "is_required": True, "is_critical": True,
        "section": "terms",
        "options": {"choices": ["L/C at sight", "L/C usance 30 days", "L/C usance 60 days", "L/C usance 90 days", "D/A 30 days", "D/A 60 days", "D/A 90 days", "D/P at sight", "T/T in advance", "T/T after B/L copy"]},
    },
    {
        "field_key": "incoterms", "field_label": "Incoterms (무역 조건)",
        "field_type": "select", "field_order": 12, "is_required": True, "is_critical": False,
        "section": "terms",
        "options": {"choices": ["FOB", "CIF", "CFR", "EXW", "DAP"]},
        "help_text": "계약서에 명시된 인코텀즈",
    },
    {
        "field_key": "currency", "field_label": "Currency (결제 통화)",
        "field_type": "select", "field_order": 13, "is_required": True, "is_critical": False,
        "section": "terms",
        "options": {"choices": ["USD", "EUR", "JPY", "CNY"]},
    },

    # Section: shipping (선적 정보)
    {
        "field_key": "port_of_loading", "field_label": "Port of Loading (선적항)",
        "field_type": "text", "field_order": 14, "is_required": False, "is_critical": False,
        "section": "shipping", "placeholder": "Ho Chi Minh, Vietnam",
    },
    {
        "field_key": "port_of_discharge", "field_label": "Port of Discharge (양륙항)",
        "field_type": "text", "field_order": 15, "is_required": True, "is_critical": False,
        "section": "shipping", "placeholder": "Busan, Korea",
        "help_text": "수입통관이 이루어지는 항구",
    },
    {
        "field_key": "latest_shipment_date", "field_label": "Latest Shipment Date (최종 선적기일)",
        "field_type": "date", "field_order": 16, "is_required": True, "is_critical": False,
        "section": "shipping",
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
        {"name": "계약서", "panel": "DocViewerPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 3종
# ============================================================

# ── Scenario 1: NCS / staff — L/C at sight (베트남 냉동새우) ──

_NCS_REF_DOCS = [
    {
        "doc_type": "IMPORT_CONTRACT",
        "doc_name": "수입계약서 IC-2026-VN-038",
        "data": {
            "contract_no": "IC-2026-VN-038",
            "contract_date": "2026-03-05",
            "seller": {
                "name": "Saigon Seafood Processing Co., Ltd.",
                "address": "88 Nguyen Van Linh, Binh Chanh District, Ho Chi Minh City, Vietnam",
                "country": "Vietnam",
            },
            "buyer": {
                "name": "한양식품 주식회사 (Hanyang Foods Co., Ltd.)",
                "address": "15 Yangjae-daero, Seocho-gu, Seoul 06774, Korea",
            },
            "goods": {
                "description": "Frozen Processed Shrimp (Black Tiger, Peeled & Deveined, IQF), Size: 26/30",
                "hs_code": "1605.21-0000",
                "quantity": 10,
                "unit": "MT",
                "unit_price": 5000.00,
                "total_amount": 50000.00,
                "currency": "USD",
            },
            "terms": {
                "payment_terms": "L/C at sight",
                "incoterms": "FOB",
                "trade_terms_detail": "FOB Ho Chi Minh City, Vietnam",
            },
            "shipping": {
                "port_of_loading": "Ho Chi Minh, Vietnam",
                "port_of_discharge": "Busan, Korea",
                "latest_shipment_date": "2026-04-20",
                "partial_shipment": "Not Allowed",
                "transshipment": "Allowed",
            },
            "special_conditions": "Phytosanitary Certificate and Health Certificate required. Packing: 10kg carton box x 1,000 boxes per MT.",
        },
    },
]

_NCS_ANSWER_KEYS = {
    "contract_no": "IC-2026-VN-038",
    "contract_date": "2026-03-05",
    "seller_name": "Saigon Seafood Processing Co., Ltd.",
    "seller_country": "Vietnam",
    "product_name": "Frozen Processed Shrimp (Black Tiger, Peeled & Deveined, IQF), Size: 26/30",
    "hs_code": "1605.21-0000",
    "quantity": 10,
    "unit": "MT",
    "unit_price": 5000.00,
    "total_amount": 50000.00,
    "payment_terms": "L/C at sight",
    "incoterms": "FOB",
    "currency": "USD",
    "port_of_loading": "Ho Chi Minh, Vietnam",
    "port_of_discharge": "Busan, Korea",
    "latest_shipment_date": "2026-04-20",
}

_NCS_TASK_DATA = {
    "buyer_company": "한양식품 주식회사 (Hanyang Foods Co., Ltd.)",
    "buyer_country": "Korea",
    "seller_company": "Saigon Seafood Processing Co., Ltd.",
    "seller_country": "Vietnam",
    "product_name": "냉동새우 가공품 (Black Tiger, IQF)",
    "product_name_en": "Frozen Processed Shrimp (Black Tiger, Peeled & Deveined, IQF)",
    "payment_method": "L/C at sight",
    "incoterms": "FOB",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "네, 계약서 내용 정확하게 확인했어요. L/C 조건도 맞고, 선적일정도 잘 파악했네요. 이제 이 내용 기반으로 L/C 개설 신청 준비해주세요.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "결제조건이랑 인코텀즈를 다시 한번 확인해봐. 계약서에 나와 있는 내용이랑 좀 다른 것 같아.",
    },
    "major_error": {
        "from": "김과장",
        "text": "이건 좀 문제가 있어. 기본적인 계약 내용을 제대로 읽지 않은 것 같은데? 계약서를 처음부터 다시 읽고 다시 해봐.",
    },
}

# ── Scenario 2: large_corp / staff — D/A 90 days (독일 CNC 선반) ──

_LARGE_REF_DOCS = [
    {
        "doc_type": "IMPORT_CONTRACT",
        "doc_name": "수입계약서 IC-2026-DE-012",
        "data": {
            "contract_no": "IC-2026-DE-012",
            "contract_date": "2026-02-28",
            "seller": {
                "name": "Muller Maschinenbau GmbH",
                "address": "Industriestrasse 45, 70469 Stuttgart, Germany",
                "country": "Germany",
            },
            "buyer": {
                "name": "대한정밀기계 주식회사 (Daehan Precision Machinery Co., Ltd.)",
                "address": "220 Gongdan-ro, Namdong-gu, Incheon 21634, Korea",
            },
            "goods": {
                "description": "CNC Lathe Machine, Model: ML-3200X, Spindle Speed 4500RPM, Chuck Size 300mm",
                "hs_code": "8458.11-0000",
                "quantity": 2,
                "unit": "UNIT",
                "unit_price": 100000.00,
                "total_amount": 200000.00,
                "currency": "EUR",
            },
            "terms": {
                "payment_terms": "D/A 90 days",
                "incoterms": "CIF",
                "trade_terms_detail": "CIF Busan, Korea",
            },
            "shipping": {
                "port_of_loading": "Hamburg, Germany",
                "port_of_discharge": "Busan, Korea",
                "latest_shipment_date": "2026-05-15",
                "partial_shipment": "Not Allowed",
                "transshipment": "Allowed",
            },
            "special_conditions": "Installation manual and test run certificate required. Warranty: 24 months from date of installation. Seller to provide 2 engineers for installation support (max 5 days).",
        },
    },
]

_LARGE_ANSWER_KEYS = {
    "contract_no": "IC-2026-DE-012",
    "contract_date": "2026-02-28",
    "seller_name": "Muller Maschinenbau GmbH",
    "seller_country": "Germany",
    "product_name": "CNC Lathe Machine, Model: ML-3200X, Spindle Speed 4500RPM, Chuck Size 300mm",
    "hs_code": "8458.11-0000",
    "quantity": 2,
    "unit": "UNIT",
    "unit_price": 100000.00,
    "total_amount": 200000.00,
    "payment_terms": "D/A 90 days",
    "incoterms": "CIF",
    "currency": "EUR",
    "port_of_loading": "Hamburg, Germany",
    "port_of_discharge": "Busan, Korea",
    "latest_shipment_date": "2026-05-15",
}

_LARGE_TASK_DATA = {
    "buyer_company": "대한정밀기계 주식회사 (Daehan Precision Machinery Co., Ltd.)",
    "buyer_country": "Korea",
    "seller_company": "Muller Maschinenbau GmbH",
    "seller_country": "Germany",
    "product_name": "CNC 선반 (ML-3200X)",
    "product_name_en": "CNC Lathe Machine, Model: ML-3200X",
    "payment_method": "D/A 90 days",
    "incoterms": "CIF",
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "계약서 내용 정확하게 파악했네요. D/A 조건이랑 CIF 부산 맞고, 선적기일도 잘 확인했어요. 구매팀에 공유하고 통관 준비 진행해주세요.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "대체로 잘 봤는데, 결제조건이나 인코텀즈 쪽을 다시 한번 확인해보세요. 계약서 원본이랑 대조해봐야 할 것 같아요.",
    },
    "major_error": {
        "from": "이차장",
        "text": "계약 내용 파악이 부족해요. 이 금액 규모의 설비 수입인데 기본 사항을 놓치면 안 됩니다. 계약서를 다시 꼼꼼히 읽고 수정해주세요.",
    },
}

# ── Scenario 3: sme / staff — T/T (중국 스마트워치 액세서리) ──

_SME_REF_DOCS = [
    {
        "doc_type": "IMPORT_CONTRACT",
        "doc_name": "수입계약서 IC-2026-CN-055",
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
            "special_conditions": "Quality inspection certificate required before shipment. Defective rate must be less than 2%. Replacement for defective items within 30 days.",
        },
    },
]

_SME_ANSWER_KEYS = {
    "contract_no": "IC-2026-CN-055",
    "contract_date": "2026-03-08",
    "seller_name": "Shenzhen SmartTech Trading Co., Ltd.",
    "seller_country": "China",
    "product_name": "Smartwatch Accessories Set (Silicone Band + Tempered Glass + Charging Cable), Compatible: Galaxy Watch 6",
    "hs_code": "9102.12-0000",
    "quantity": 5000,
    "unit": "PCS",
    "unit_price": 3.00,
    "total_amount": 15000.00,
    "payment_terms": "T/T (30% advance, 70% after B/L copy)",
    "incoterms": "FOB",
    "currency": "USD",
    "port_of_loading": "Shenzhen, China",
    "port_of_discharge": "Incheon, Korea",
    "latest_shipment_date": "2026-04-05",
}

_SME_TASK_DATA = {
    "buyer_company": "주식회사 모바일플러스 (MobilePlus Inc.)",
    "buyer_country": "Korea",
    "seller_company": "Shenzhen SmartTech Trading Co., Ltd.",
    "seller_country": "China",
    "product_name": "스마트워치 액세서리 세트",
    "product_name_en": "Smartwatch Accessories Set (Silicone Band + Tempered Glass + Charging Cable)",
    "payment_method": "T/T (30% advance, 70% after B/L copy)",
    "incoterms": "FOB",
}

_SME_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "네, 계약서 내용 잘 확인했어. T/T 조건이랑 선적일정도 맞고. 이제 선금 30% 송금 준비하면 돼. 잘했어.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "대충 맞긴 한데, 결제조건이랑 금액 부분 다시 한번 봐봐. 계약서에 적힌 거랑 좀 다른 것 같아.",
    },
    "major_error": {
        "from": "박대표",
        "text": "이건 안 되겠는데. 계약서를 제대로 안 읽은 것 같아. 금액도 다르고 조건도 다르면 돈 보내고 나서 문제 생겨. 다시 해봐.",
    },
}

# ── 시나리오 3종 ──

SCENARIOS = [
    # NCS / staff — L/C, 베트남 냉동새우
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "수입계약 확인 — NCS/사원 (L/C)",
        "scenario_text": (
            "한양식품 수입팀에 입사한 첫 주. 김과장이 베트남 Saigon Seafood Processing에서 "
            "냉동새우 가공품 10MT을 수입하기로 했다며, 수입계약서를 건네주고 "
            "'이 계약서 내용 확인해서 주요 항목 정리해줘요. 결제조건이 L/C at sight이니까 "
            "L/C 개설 신청할 때 필요한 정보들이야. 정확하게 봐야 해요.'라고 지시했다."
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

    # large_corp / staff — D/A, 독일 CNC 선반
    {
        "tier": "large_corp",
        "career_level": "staff",
        "scenario_name": "수입계약 확인 — 대기업/사원 (D/A)",
        "scenario_text": (
            "대한정밀기계 구매팀 신입. 이차장이 '독일 Muller Maschinenbau에서 CNC 선반 2대를 "
            "수입하기로 했어. 계약서 왔으니까 내용 확인해서 정리해줘. D/A 90일 조건이고 "
            "CIF 부산이야. 금액이 크니까 꼼꼼하게 봐야 해. 결제조건, 인코텀즈, 선적기일 "
            "특히 주의해서 확인해.'라고 지시했다."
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

    # sme / staff — T/T, 중국 스마트워치 액세서리
    {
        "tier": "small_corp",
        "career_level": "staff",
        "scenario_name": "수입계약 확인 — 중소/사원 (T/T)",
        "scenario_text": (
            "모바일플러스에 입사한 지 한 달. 박대표가 '중국 Shenzhen SmartTech에서 "
            "스마트워치 액세서리 5,000개 수입하기로 했어. 계약서 보내왔으니까 "
            "내용 확인해봐. T/T 조건이니까 선금 30% 먼저 보내야 하거든. "
            "금액이랑 조건 틀리면 안 되니까 계약서 잘 읽어봐.'라고 말했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "전자부품",
        "task_specific_data": _SME_TASK_DATA,
        "reference_docs": _SME_REF_DOCS,
        "answer_keys": _SME_ANSWER_KEYS,
        "events": [],
        "feedbacks": _SME_FEEDBACKS,
    },
]

# ============================================================
# 6. 데이터 플로우: IM_CONTRACT_001 → LC_001
# ============================================================

DATA_FLOW = {
    "from_task_id": TASK_ID,
    "to_task_id": "LC_001",
    "mapping_type": "reference",
    "description": "수입계약서 정보를 L/C 개설 신청 시 참조",
    "field_mappings": {
        "seller_name": "beneficiary",
        "product_name": "description_of_goods",
        "total_amount": "amount",
        "currency": "currency",
    },
}


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 IM_CONTRACT_001 관련 데이터 삭제 (idempotent) ──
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (15필드 x 3레벨)")

        # ── 6. 필드 매핑 삽입 ──
        for m in FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **m))
        await db.flush()
        print(f"  TaskFieldMappings: {len(FIELD_MAPPINGS)}개 추가")

        # ── 7. 데이터 플로우 삽입 ──
        db.add(TaskDataFlow(**DATA_FLOW))
        await db.flush()
        print(f"  TaskDataFlow: 1개 추가 ({TASK_ID} -> LC_001)")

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
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
