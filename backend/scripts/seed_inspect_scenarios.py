"""T31: INSPECT_001 시드 — 2 시나리오 + 45 가이드텍스트 + 4 매핑 + 15 필드 + 1 레이아웃.

화물 검수/보험청구: ScenarioBar + DocViewerPanel(DAMAGE_REPORT, 40%) + FormPanel(60%) + FeedbackPanel.
화물 사고보고서 기반 검수 결과 정리 및 ICC 약관에 따른 보험청구서 작성.
2종: NCS(사원) — 파손(ICC(A) 전위험담보), SME(사원) — 수량부족(ICC(C) 최소담보).
실행: docker-compose exec backend python -m scripts.seed_inspect_scenarios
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

TASK_ID = "INSPECT_001"

# ============================================================
# 1. 가이드 텍스트: 15 필드 × 3 레벨 = 45개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # ── Section: inspection ──

    # bl_no
    {"field_key": "bl_no", "guide_level": 3,
     "guide_text": "선하증권(B/L) 번호를 입력하세요. B/L 번호는 화물 사고보고서에 기재되어 있으며, 해당 선적 건을 식별하는 고유 번호입니다. 보험청구 시에도 B/L 번호가 반드시 필요하므로 정확하게 옮겨 적어야 합니다. 알파벳과 숫자 조합으로 구성되며, 선사별로 번호 체계가 다릅니다."},
    {"field_key": "bl_no", "guide_level": 2,
     "guide_text": "B/L 번호. 사고보고서에서 확인. 보험청구 시 필수 식별 정보."},
    {"field_key": "bl_no", "guide_level": 1,
     "guide_text": "B/L 번호 확인"},

    # container_no
    {"field_key": "container_no", "guide_level": 3,
     "guide_text": "컨테이너 번호를 입력하세요. 컨테이너 번호는 알파벳 4자리(소유자 코드 3자리 + 장비구분 1자리) + 숫자 7자리로 구성됩니다. 사고보고서에 기재된 컨테이너 번호와 정확히 일치해야 합니다. 검수 대상 화물이 어느 컨테이너에 적입되어 있었는지 확인하는 용도입니다."},
    {"field_key": "container_no", "guide_level": 2,
     "guide_text": "컨테이너 번호. 알파벳 4자리 + 숫자 7자리. 사고보고서에서 확인."},
    {"field_key": "container_no", "guide_level": 1,
     "guide_text": "컨테이너 번호 확인"},

    # inspection_date
    {"field_key": "inspection_date", "guide_level": 3,
     "guide_text": "화물 검수(검정)가 실시된 날짜를 입력하세요. 검수일은 사고보고서에 기재되어 있으며, 보험청구의 시효 기산점이 됩니다. 해상적하보험의 경우 화물 인도일로부터 일정 기간 내에 청구해야 하므로 정확한 날짜 확인이 중요합니다."},
    {"field_key": "inspection_date", "guide_level": 2,
     "guide_text": "검수(검정) 실시일. 사고보고서 기준. 보험청구 시효 기산점."},
    {"field_key": "inspection_date", "guide_level": 1,
     "guide_text": "검수일 확인"},

    # damage_type
    {"field_key": "damage_type", "guide_level": 3,
     "guide_text": "사고 유형을 선택하세요. '파손'은 화물이 물리적으로 손상된 경우(충격, 압착, 찢어짐 등), '수량부족'은 계약 수량보다 적게 도착한 경우(분실, 누락), '변질'은 화물의 품질이 저하된 경우(온도 변화, 습기, 오염 등)입니다. ICC 약관에 따라 담보 범위가 다르므로 정확한 유형 선택이 중요합니다."},
    {"field_key": "damage_type", "guide_level": 2,
     "guide_text": "사고 유형. 파손=물리적 손상, 수량부족=계약 대비 부족, 변질=품질 저하. ICC 약관별 담보 범위 상이."},
    {"field_key": "damage_type", "guide_level": 1,
     "guide_text": "사고 유형 선택"},

    # damage_description
    {"field_key": "damage_description", "guide_level": 3,
     "guide_text": "사고 상세 내용을 기술하세요. 손상의 구체적인 상태, 원인 추정, 발견 경위 등을 상세하게 작성합니다. 예를 들어 '외부 충격에 의한 포장 파손, 내용물 일부 손상 확인' 등으로 기재합니다. 사고보고서의 내용을 참고하되, 보험청구 시 증빙 자료가 되므로 구체적으로 작성해야 합니다."},
    {"field_key": "damage_description", "guide_level": 2,
     "guide_text": "손상 상세 기술. 상태, 원인, 발견 경위 등. 보험청구 증빙 자료로 활용."},
    {"field_key": "damage_description", "guide_level": 1,
     "guide_text": "사고 내용 기술"},

    # damage_quantity
    {"field_key": "damage_quantity", "guide_level": 3,
     "guide_text": "손상된 화물의 수량을 입력하세요. 전체 화물 중 실제로 손상되거나 부족한 수량만 기재합니다. 단위는 사고보고서의 단위(MT, CTN, PCS 등)와 동일하게 맞추세요. 이 수량이 보험청구 금액 산정의 기준이 됩니다."},
    {"field_key": "damage_quantity", "guide_level": 2,
     "guide_text": "손상/부족 수량. 사고보고서 단위 기준. 보험청구 금액 산정 근거."},
    {"field_key": "damage_quantity", "guide_level": 1,
     "guide_text": "손상 수량 입력"},

    # damage_amount
    {"field_key": "damage_amount", "guide_level": 3,
     "guide_text": "손해 금액을 원화(KRW)로 입력하세요. 손상 또는 부족한 화물의 금전적 가치를 산정합니다. 일반적으로 상업송장(Commercial Invoice) 금액을 기준으로 손상 비율을 적용하여 계산합니다. 예를 들어 전체 75,000,000원 중 2MT 파손이면 비율에 따라 계산합니다. 이 금액이 보험청구의 기초 금액이 됩니다."},
    {"field_key": "damage_amount", "guide_level": 2,
     "guide_text": "손해 금액(KRW). 인보이스 기준 손상 비율 적용. 보험청구 기초 금액."},
    {"field_key": "damage_amount", "guide_level": 1,
     "guide_text": "손해액 산정"},

    # ── Section: insurance ──

    # insurance_policy_no
    {"field_key": "insurance_policy_no", "guide_level": 3,
     "guide_text": "해상적하보험 증권 번호를 입력하세요. 보험증권(Insurance Policy)에 기재된 고유 번호입니다. 보험청구 시 이 번호로 해당 계약을 식별하므로 정확히 입력해야 합니다. CIF 조건이면 수출자가, FOB 조건이면 수입자가 보험을 가입하며, 보험증권을 확인하여 번호를 기재합니다."},
    {"field_key": "insurance_policy_no", "guide_level": 2,
     "guide_text": "보험증권 번호. 보험청구 시 계약 식별 번호. CIF=수출자 부보, FOB=수입자 부보."},
    {"field_key": "insurance_policy_no", "guide_level": 1,
     "guide_text": "보험증권 번호 확인"},

    # icc_clause
    {"field_key": "icc_clause", "guide_level": 3,
     "guide_text": "적용되는 ICC(Institute Cargo Clauses) 약관을 선택하세요. ICC(A)는 전위험담보로 거의 모든 위험을 보상합니다(파손, 수량부족, 변질 등). ICC(B)는 열거위험담보로 화재, 폭발, 좌초, 침몰, 지진 등 열거된 위험만 보상합니다. ICC(C)는 최소담보로 화재, 폭발, 좌초, 침몰 등 최소한의 위험만 보상합니다. 수량부족이나 단순 파손은 ICC(C)에서 보상되지 않을 수 있습니다."},
    {"field_key": "icc_clause", "guide_level": 2,
     "guide_text": "ICC 약관. (A)=전위험, (B)=열거위험, (C)=최소담보. 사고 유형이 담보 범위 내인지 확인 필요."},
    {"field_key": "icc_clause", "guide_level": 1,
     "guide_text": "ICC 약관 선택"},

    # insured_amount
    {"field_key": "insured_amount", "guide_level": 3,
     "guide_text": "보험가입금액을 원화(KRW)로 입력하세요. 보험가입금액은 보험증권에 명시된 부보 금액으로, 보상 한도의 기준이 됩니다. 일반적으로 CIF 가격의 110%로 부보합니다. 청구 금액은 보험가입금액을 초과할 수 없으며, 실제 손해액과 보험가입금액 중 적은 금액이 보상 한도입니다."},
    {"field_key": "insured_amount", "guide_level": 2,
     "guide_text": "보험가입금액(KRW). 보통 CIF x 110%. 보상 한도의 기준."},
    {"field_key": "insured_amount", "guide_level": 1,
     "guide_text": "부보 금액 확인"},

    # claim_amount
    {"field_key": "claim_amount", "guide_level": 3,
     "guide_text": "보험청구 금액을 원화(KRW)로 입력하세요. 실제 손해 금액을 기준으로 보험청구 금액을 산정합니다. 청구 금액은 손해 금액과 동일하거나, 면책금액(deductible)을 차감한 금액입니다. 보험가입금액을 초과할 수 없습니다. 정확한 금액을 기재해야 원활한 보험금 수령이 가능합니다."},
    {"field_key": "claim_amount", "guide_level": 2,
     "guide_text": "보험청구 금액(KRW). 손해액 기준. 면책금액 차감, 부보금액 한도 내."},
    {"field_key": "claim_amount", "guide_level": 1,
     "guide_text": "청구 금액 산정"},

    # claim_date
    {"field_key": "claim_date", "guide_level": 3,
     "guide_text": "보험청구 날짜를 입력하세요. 화물 인도일 또는 손해 발견일로부터 가능한 빨리 보험사에 통지하고 청구해야 합니다. 해상적하보험은 통상 화물 인도일로부터 60일 이내에 청구하는 것이 일반적입니다. 지연 시 보험사가 청구를 거절할 수 있으므로 신속한 처리가 중요합니다."},
    {"field_key": "claim_date", "guide_level": 2,
     "guide_text": "보험청구 날짜. 손해 발견 후 가능한 빨리. 통상 인도일로부터 60일 이내."},
    {"field_key": "claim_date", "guide_level": 1,
     "guide_text": "청구일 확인"},

    # ── Section: report ──

    # surveyor_name
    {"field_key": "surveyor_name", "guide_level": 3,
     "guide_text": "검정인(Surveyor) 이름 또는 기관명을 입력하세요. 검정인은 화물의 손상 상태를 공정하게 조사하고 보고서를 작성하는 전문 기관입니다. 한국해사검정, SGS Korea, Bureau Veritas 등이 대표적입니다. 사고보고서에 기재된 검정 기관명을 그대로 옮겨 적으세요. 보험청구 시 검정보고서가 핵심 증빙입니다."},
    {"field_key": "surveyor_name", "guide_level": 2,
     "guide_text": "검정 기관명. 사고보고서에서 확인. 보험청구 시 검정보고서가 핵심 증빙."},
    {"field_key": "surveyor_name", "guide_level": 1,
     "guide_text": "검정인 확인"},

    # survey_report_no
    {"field_key": "survey_report_no", "guide_level": 3,
     "guide_text": "검정보고서 번호를 입력하세요. 검정 기관이 발급한 사고조사 보고서의 고유 번호입니다. 사고보고서에 기재되어 있으며, 보험사에 보험청구 시 이 번호로 검정보고서를 특정합니다. 보험사는 검정보고서를 기반으로 보상 여부와 금액을 결정하므로 정확한 번호 기재가 필요합니다."},
    {"field_key": "survey_report_no", "guide_level": 2,
     "guide_text": "검정보고서 번호. 사고보고서에서 확인. 보험사 보상 결정의 기준 문서."},
    {"field_key": "survey_report_no", "guide_level": 1,
     "guide_text": "보고서 번호 확인"},

    # action_required
    {"field_key": "action_required", "guide_level": 3,
     "guide_text": "향후 조치 사항을 기술하세요. 보험청구 외에 추가로 필요한 조치를 정리합니다. 예를 들어 선사에 대한 클레임 제기, 수출자에게 대체 화물 요청, 세관 신고, 폐기 처리 등이 있을 수 있습니다. 특별한 조치가 없으면 비워두어도 됩니다."},
    {"field_key": "action_required", "guide_level": 2,
     "guide_text": "추가 조치 사항. 선사 클레임, 대체 화물 요청, 세관 신고 등. 없으면 공란."},
    {"field_key": "action_required", "guide_level": 1,
     "guide_text": "추가 조치 정리"},
]

# ============================================================
# 2. 필드 매핑: 4개 (DAMAGE_REPORT → FormPanel 필드 하이라이트)
# ============================================================

FIELD_MAPPINGS = [
    {"field_key": "bl_no", "source_doc": "DAMAGE_REPORT", "source_field": "bl_no", "highlight_color": "yellow"},
    {"field_key": "container_no", "source_doc": "DAMAGE_REPORT", "source_field": "container_no", "highlight_color": "blue"},
    {"field_key": "damage_type", "source_doc": "DAMAGE_REPORT", "source_field": "damage_type", "highlight_color": "orange"},
    {"field_key": "surveyor_name", "source_doc": "DAMAGE_REPORT", "source_field": "surveyor", "highlight_color": "green"},
]

# ============================================================
# 3. 태스크 필드: 15개
# ============================================================

FIELDS = [
    # Section: inspection (검수 정보)
    {
        "field_key": "bl_no", "field_label": "B/L 번호",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "inspection",
        "help_text": "선하증권 번호 (사고보고서에서 확인)",
    },
    {
        "field_key": "container_no", "field_label": "컨테이너 번호",
        "field_type": "text", "field_order": 2, "is_required": False, "is_critical": False,
        "section": "inspection",
        "help_text": "검수 대상 컨테이너 번호",
    },
    {
        "field_key": "inspection_date", "field_label": "검수일",
        "field_type": "date", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "inspection", "placeholder": "2026-03-15",
        "help_text": "화물 검수(검정) 실시 날짜",
    },
    {
        "field_key": "damage_type", "field_label": "사고 유형",
        "field_type": "select", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "inspection",
        "options": {"choices": ["파손", "수량부족", "변질"]},
        "help_text": "화물 사고 유형 선택",
    },
    {
        "field_key": "damage_description", "field_label": "사고 상세 내용",
        "field_type": "textarea", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "inspection",
        "help_text": "손상 상태, 원인 추정, 발견 경위 등 상세 기술",
    },
    {
        "field_key": "damage_quantity", "field_label": "손상 수량",
        "field_type": "number", "field_order": 6, "is_required": False, "is_critical": False,
        "section": "inspection",
        "help_text": "손상 또는 부족 수량",
    },
    {
        "field_key": "damage_amount", "field_label": "손해 금액 (원)",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": True,
        "section": "inspection",
        "help_text": "손해 금액 (KRW)",
    },

    # Section: insurance (보험 정보)
    {
        "field_key": "insurance_policy_no", "field_label": "보험증권 번호",
        "field_type": "text", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "insurance",
        "help_text": "해상적하보험 증권 번호",
    },
    {
        "field_key": "icc_clause", "field_label": "ICC 약관",
        "field_type": "select", "field_order": 9, "is_required": False, "is_critical": True,
        "section": "insurance",
        "options": {"choices": ["ICC(A)", "ICC(B)", "ICC(C)"]},
        "help_text": "적용 ICC 약관 (A=전위험, B=열거위험, C=최소담보)",
    },
    {
        "field_key": "insured_amount", "field_label": "보험가입금액 (원)",
        "field_type": "number", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "insurance",
        "help_text": "보험 부보 금액 (KRW)",
    },
    {
        "field_key": "claim_amount", "field_label": "보험청구 금액 (원)",
        "field_type": "number", "field_order": 11, "is_required": False, "is_critical": True,
        "section": "insurance",
        "help_text": "보험사에 청구할 금액 (KRW)",
    },
    {
        "field_key": "claim_date", "field_label": "보험청구일",
        "field_type": "date", "field_order": 12, "is_required": False, "is_critical": False,
        "section": "insurance", "placeholder": "2026-03-16",
        "help_text": "보험청구 날짜",
    },

    # Section: report (보고서 정보)
    {
        "field_key": "surveyor_name", "field_label": "검정 기관",
        "field_type": "text", "field_order": 13, "is_required": False, "is_critical": False,
        "section": "report",
        "help_text": "검정인(Surveyor) 기관명",
    },
    {
        "field_key": "survey_report_no", "field_label": "검정보고서 번호",
        "field_type": "text", "field_order": 14, "is_required": False, "is_critical": False,
        "section": "report",
        "help_text": "검정 기관이 발급한 보고서 번호",
    },
    {
        "field_key": "action_required", "field_label": "향후 조치 사항",
        "field_type": "textarea", "field_order": 15, "is_required": False, "is_critical": False,
        "section": "report",
        "help_text": "추가로 필요한 조치 사항 (없으면 공란)",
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
        {"name": "보고서", "panel": "DocViewerPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 2종
# ============================================================

# ── Scenario 1: NCS / staff — 파손, ICC(A) 전위험담보 ──

_NCS_ANSWER_KEYS = {
    "bl_no": "HDMU1234567890",
    "container_no": "HDMU-1234567",
    "inspection_date": "2026-03-15",
    "damage_type": "파손",
    "damage_description": "",       # textarea → not_scored
    "damage_quantity": "2",
    "damage_amount": "5000000",
    "insurance_policy_no": "MARINE-2026-001",
    "icc_clause": "ICC(A)",
    "insured_amount": "75000000",
    "claim_amount": "5000000",
    "claim_date": "2026-03-16",
    "surveyor_name": "한국해사검정",
    "survey_report_no": "KMSC-2026-0315",
    "action_required": "",          # textarea → not_scored
}

_NCS_TASK_DATA = {
    "icc_type": "ICC(A)",
    "coverage": "전위험담보",
    "insured_value": 75000000,
}

_NCS_REF_DOCS = [
    {
        "doc_type": "DAMAGE_REPORT",
        "doc_name": "화물사고보고서",
        "fields": {
            "bl_no": "HDMU1234567890",
            "container_no": "HDMU-1234567",
            "inspection_date": "2026-03-15",
            "damage_type": "파손",
            "damage_description": "외부 충격에 의한 포장 파손. 20MT 중 2MT 파손",
            "surveyor": "한국해사검정",
            "report_no": "KMSC-2026-0315",
        },
    },
]

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "사고보고서 잘 정리했어요. ICC(A)니까 파손도 보상 대상이에요. 보험사에 바로 청구하면 돼.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "파손 수량이나 금액이 좀 다른 것 같아. 사고보고서 다시 확인해봐.",
    },
    "major_error": {
        "from": "김과장",
        "text": "사고 유형이랑 ICC 약관을 정확히 확인해야 보험 청구가 가능해. 기본부터 다시 정리해봐.",
    },
}

# ── Scenario 2: SME / staff — 수량부족, ICC(C) 최소담보 ──

_SME_ANSWER_KEYS = {
    "bl_no": "EGLV5678901234",
    "container_no": "EGLV-9876543",
    "inspection_date": "2026-03-18",
    "damage_type": "수량부족",
    "damage_description": "",       # textarea → not_scored
    "damage_quantity": "25",
    "damage_amount": "2500000",
    "insurance_policy_no": "MARINE-2026-002",
    "icc_clause": "ICC(C)",
    "insured_amount": "50000000",
    "claim_amount": "2500000",
    "claim_date": "2026-03-19",
    "surveyor_name": "SGS Korea",
    "survey_report_no": "SGS-2026-0318",
    "action_required": "",          # textarea → not_scored
}

_SME_TASK_DATA = {
    "icc_type": "ICC(C)",
    "coverage": "최소담보",
    "insured_value": 50000000,
}

_SME_REF_DOCS = [
    {
        "doc_type": "DAMAGE_REPORT",
        "doc_name": "화물사고보고서",
        "fields": {
            "bl_no": "EGLV5678901234",
            "container_no": "EGLV-9876543",
            "inspection_date": "2026-03-18",
            "damage_type": "수량부족",
            "damage_description": "계약 500CTN 중 475CTN 입고. 25CTN 부족 (5%)",
            "surveyor": "SGS Korea",
            "report_no": "SGS-2026-0318",
        },
    },
]

_SME_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "수량 부족 정리 잘 했어요. ICC(C)라 수량부족은 담보 범위 밖이긴 한데, 선사나 수출자한테 클레임은 걸 수 있어.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "부족 수량이랑 금액을 다시 확인해봐. 사고보고서 기준으로 정확히.",
    },
    "major_error": {
        "from": "박대표",
        "text": "ICC(C)에서 수량부족이 보상되는지 확인했어? 기본 약관부터 다시 검토해.",
    },
}

SCENARIOS = [
    # NCS / staff — 파손 (ICC(A) 전위험담보)
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "화물 검수/보험청구 — NCS/사원 (파손, ICC(A))",
        "scenario_text": (
            "한양식품 수입팀에서 근무 중이다. 김과장이 "
            "'부산항에서 하역한 냉동새우 컨테이너에서 파손이 발견됐어. "
            "20MT 중 2MT가 외부 충격으로 포장이 파손됐는데, "
            "한국해사검정에서 검정 나와서 사고보고서 작성했어. "
            "ICC(A) 전위험담보로 보험 가입되어 있으니까 보험청구 준비해줘. "
            "파손 수량, 금액 정리하고 보험청구서 작성해.'라고 지시했다."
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
    # SME / staff — 수량부족 (ICC(C) 최소담보)
    {
        "tier": "sme",
        "career_level": "staff",
        "scenario_name": "화물 검수/보험청구 — SME/사원 (수량부족, ICC(C))",
        "scenario_text": (
            "세진전자 무역팀 신입사원이다. 박대표가 "
            "'인천항에서 입고한 전자부품 확인해봤더니 500CTN 주문인데 475CTN만 들어왔어. "
            "25카톤이 부족해. SGS에서 검정 나왔으니까 사고보고서 보고 정리해줘. "
            "보험이 ICC(C)인데 수량부족이 보상되는지도 확인하고, "
            "보험청구서 작성해봐.'라고 말했다."
        ),
        "situation_from": "ceo",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "전자",
        "task_specific_data": _SME_TASK_DATA,
        "reference_docs": _SME_REF_DOCS,
        "answer_keys": _SME_ANSWER_KEYS,
        "events": [],
        "feedbacks": _SME_FEEDBACKS,
    },
]

# ============================================================
# 6. 데이터 플로우 없음
# ============================================================


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 INSPECT_001 관련 데이터 삭제 (idempotent) ──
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

        await db.commit()

        # ── 7. 요약 ──
        print(f"\n  {TASK_ID}: "
              f"{len(FIELDS)}필드, "
              f"{len(SCENARIOS)}시나리오, "
              f"{len(GUIDE_TEXTS)}가이드, "
              f"{len(FIELD_MAPPINGS)}매핑, "
              f"1레이아웃, "
              f"0플로우")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
