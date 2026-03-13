"""T??: AMEND_DEC_001 시드 — 2 시나리오 + 45 가이드텍스트 + 0 매핑 + 15 필드 + 1 레이아웃.

수정신고/경정청구: ScenarioBar + DocViewerPanel(25%) + FormPanel(50%) + CalcPanel(25%) + FeedbackPanel.
2종: NCS/대리 — HS코드 오류 수정신고, 대기업/과장 — FTA 미적용 경정청구.
실행: docker-compose exec backend python -m scripts.seed_amend_dec_scenarios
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

TASK_ID = "AMEND_DEC_001"

# ============================================================
# 1. 가이드 텍스트: 15 필드 × 3 레벨 = 45개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # ── Section: 원본정보 ──

    # original_dec_no
    {"field_key": "original_dec_no", "guide_level": 3,
     "guide_text": "원래 수입신고 시 부여받은 신고번호를 입력하세요. 신고번호는 '세관부호(5자리)-연도(2자리)-일련번호(6자리)U' 형식입니다. 예: 12345-24-000123U. 이 번호는 수입신고필증에 기재되어 있으며, 수정신고나 경정청구 시 원본 신고를 특정하기 위해 반드시 필요합니다. 관세청 전자통관시스템(UNI-PASS)에서도 조회 가능합니다."},
    {"field_key": "original_dec_no", "guide_level": 2,
     "guide_text": "원 수입신고번호. '세관부호-연도-일련번호U' 형식. 수입신고필증 또는 UNI-PASS에서 확인."},
    {"field_key": "original_dec_no", "guide_level": 1,
     "guide_text": "원 신고번호 입력"},

    # original_hs_code
    {"field_key": "original_hs_code", "guide_level": 3,
     "guide_text": "원래 수입신고 시 적용한 HS코드를 입력하세요. HS코드는 6자리 국제 공통코드에 4자리 한국 세번을 추가한 10자리이지만, 여기서는 소호(6자리) 또는 호(4자리) 수준으로 입력합니다. 예: 8471.30. HS코드에 따라 관세율이 달라지므로, 분류 오류는 세액 차이의 직접적 원인이 됩니다. 원본 수입신고필증의 세번 란을 확인하세요."},
    {"field_key": "original_hs_code", "guide_level": 2,
     "guide_text": "원 신고 시 적용 HS코드. 수입신고필증의 세번 란 확인. 소호 수준(예: 8471.30)으로 입력."},
    {"field_key": "original_hs_code", "guide_level": 1,
     "guide_text": "원 HS코드 입력"},

    # original_customs_value
    {"field_key": "original_customs_value", "guide_level": 3,
     "guide_text": "원래 수입신고 시 적용한 과세가격(Customs Value)을 입력하세요. 과세가격은 CIF 조건 기준의 물품 가격으로, 관세 산출의 기초가 됩니다. 숫자만 입력하며 통화 단위는 USD입니다. 수입신고필증의 과세가격 란에서 확인할 수 있습니다. 수정신고 시 과세가격이 변경되지 않는 경우에도 원본 금액을 정확히 기재해야 합니다."},
    {"field_key": "original_customs_value", "guide_level": 2,
     "guide_text": "원 과세가격(USD). CIF 기준. 수입신고필증 확인. 숫자만 입력."},
    {"field_key": "original_customs_value", "guide_level": 1,
     "guide_text": "원 과세가격 입력"},

    # original_tax_amount
    {"field_key": "original_tax_amount", "guide_level": 3,
     "guide_text": "원래 수입신고 시 납부한 관세액을 입력하세요. 관세액은 '과세가격 × 관세율'로 산출됩니다. 예를 들어 과세가격 $25,000에 관세율 8%라면 관세액은 $2,000입니다. 수입신고필증의 세액 란에서 확인할 수 있습니다. 이 금액이 수정 후 세액과 비교되어 추가 납부액 또는 환급액이 결정됩니다."},
    {"field_key": "original_tax_amount", "guide_level": 2,
     "guide_text": "원 납부 관세액. 과세가격 × 관세율. 수입신고필증의 세액 확인."},
    {"field_key": "original_tax_amount", "guide_level": 1,
     "guide_text": "원 세액 입력"},

    # ── Section: 수정정보 ──

    # corrected_hs_code
    {"field_key": "corrected_hs_code", "guide_level": 3,
     "guide_text": "수정 후 적용할 올바른 HS코드를 입력하세요. HS코드 변경이 없는 경우(관세율 적용 오류 등)에는 원본과 동일한 코드를 입력합니다. HS코드 분류가 변경되면 관세율이 달라지므로 세액이 변동됩니다. 예: 8471.30(포터블 컴퓨터, 8%) → 8471.49(기타 자동자료처리기계, 10%). 관세청 품목분류 사전심사 제도를 활용하면 정확한 분류를 받을 수 있습니다."},
    {"field_key": "corrected_hs_code", "guide_level": 2,
     "guide_text": "수정 HS코드. 변경 없으면 원본과 동일 입력. 코드 변경 시 관세율 변동 확인."},
    {"field_key": "corrected_hs_code", "guide_level": 1,
     "guide_text": "수정 HS코드 입력"},

    # corrected_customs_value
    {"field_key": "corrected_customs_value", "guide_level": 3,
     "guide_text": "수정 후 적용할 과세가격을 입력하세요. 과세가격 변경이 없는 경우 원본과 동일한 금액을 입력합니다. 과세가격이 변경되는 사유로는 인보이스 금액 오류, 운임·보험료 산정 오류, 가산금액 누락 등이 있습니다. FTA 경정청구의 경우 과세가격은 변경되지 않고 세율만 변경되는 것이 일반적입니다."},
    {"field_key": "corrected_customs_value", "guide_level": 2,
     "guide_text": "수정 과세가격(USD). 변경 없으면 원본과 동일. FTA 경정 시 보통 과세가격은 동일."},
    {"field_key": "corrected_customs_value", "guide_level": 1,
     "guide_text": "수정 과세가격 입력"},

    # corrected_tax_amount
    {"field_key": "corrected_tax_amount", "guide_level": 3,
     "guide_text": "수정 후 정확한 관세액을 입력하세요. '수정 과세가격 × 수정 관세율'로 계산합니다. 예를 들어 HS코드 변경으로 관세율이 8%에서 10%로 변경되면, $25,000 × 10% = $2,500이 수정 세액입니다. FTA 적용 경정청구의 경우 협정세율이 0%이면 수정 세액도 0이 됩니다. 원 세액과의 차이가 추가 납부 또는 환급의 근거가 됩니다."},
    {"field_key": "corrected_tax_amount", "guide_level": 2,
     "guide_text": "수정 관세액 = 수정 과세가격 × 수정 관세율. FTA 0%면 세액 0."},
    {"field_key": "corrected_tax_amount", "guide_level": 1,
     "guide_text": "수정 세액 입력"},

    # difference
    {"field_key": "difference", "guide_level": 3,
     "guide_text": "수정 세액에서 원 세액을 뺀 차이입니다. 양수(+)이면 과소납부(추가 납부 필요), 음수(-)이면 과다납부(환급 대상)입니다. 예: 수정 세액 $2,500 - 원 세액 $2,000 = +$500 (추가 납부). 이 값이 수정신고의 경우 가산세 계산의 기초가 되고, 경정청구의 경우 환급액의 기초가 됩니다."},
    {"field_key": "difference", "guide_level": 2,
     "guide_text": "세액 차이 = 수정 세액 - 원 세액. (+)면 추가 납부, (-)면 환급."},
    {"field_key": "difference", "guide_level": 1,
     "guide_text": "세액 차이 확인"},

    # ── Section: 가산세_환급 ──

    # amendment_type
    {"field_key": "amendment_type", "guide_level": 3,
     "guide_text": "신고 유형을 선택하세요. '수정신고'는 세액이 과소 신고된 경우 납세자가 자진하여 수정하는 것이고, '경정청구'는 세액이 과다 신고된 경우 관세를 환급받기 위해 청구하는 것입니다. 관세법 제38조의2(수정신고)와 제38조의3(경정청구) 규정에 따릅니다. 수정신고는 가산세 감면 혜택(자진신고 시)이 있고, 경정청구는 최초 신고일로부터 5년 이내에 해야 합니다."},
    {"field_key": "amendment_type", "guide_level": 2,
     "guide_text": "수정신고=과소납부 자진 수정. 경정청구=과다납부 환급 청구. 관세법 제38조의2, 3 참조."},
    {"field_key": "amendment_type", "guide_level": 1,
     "guide_text": "수정신고/경정청구 선택"},

    # penalty_rate
    {"field_key": "penalty_rate", "guide_level": 3,
     "guide_text": "가산세율을 입력하세요(%). 수정신고의 경우 과소납부 세액에 대해 가산세가 부과됩니다. 자진 수정신고 시 가산세율은 10%(관세법 기준)이며, 세관 통보 후 수정신고 시에는 20%가 적용됩니다. 경정청구(환급)의 경우 가산세가 없으므로 0을 입력합니다. 가산세는 세액 차이(추가 납부분)에 대해서만 부과됩니다."},
    {"field_key": "penalty_rate", "guide_level": 2,
     "guide_text": "가산세율(%). 자진 수정신고 10%, 통보 후 20%. 경정청구는 0%."},
    {"field_key": "penalty_rate", "guide_level": 1,
     "guide_text": "가산세율 입력"},

    # penalty_amount
    {"field_key": "penalty_amount", "guide_level": 3,
     "guide_text": "가산세(또는 환급액 중 가산세 해당분)를 계산한 값입니다. 수정신고의 경우: 세액 차이 × 가산세율 / 100. 예: $500 × 10% = $50. 경정청구의 경우 가산세가 없으므로 0입니다. 가산세는 세액 차이가 양수인 경우(과소납부)에만 발생합니다. 자진 수정신고 시 최초 신고일로부터 기간에 따라 감면율이 달라질 수 있습니다."},
    {"field_key": "penalty_amount", "guide_level": 2,
     "guide_text": "가산세 = 세액 차이 × 가산세율. 경정청구면 0."},
    {"field_key": "penalty_amount", "guide_level": 1,
     "guide_text": "가산세 확인"},

    # additional_tax
    {"field_key": "additional_tax", "guide_level": 3,
     "guide_text": "최종 추가 납부(또는 환급) 세액입니다. 수정신고의 경우: 세액 차이 + 가산세 = 추가 납부액. 예: $500 + $50 = $550 추가 납부. 경정청구의 경우: 세액 차이가 음수이므로 그 금액이 환급액이 됩니다. 예: -$12,000이면 $12,000 환급. 이 금액이 실제 납부서 또는 환급 신청서에 기재될 최종 금액입니다."},
    {"field_key": "additional_tax", "guide_level": 2,
     "guide_text": "추가 납부 = 세액 차이 + 가산세. 경정청구면 환급액(음수)."},
    {"field_key": "additional_tax", "guide_level": 1,
     "guide_text": "최종 납부/환급액 확인"},

    # ── Section: 신청정보 ──

    # application_date
    {"field_key": "application_date", "guide_level": 3,
     "guide_text": "수정신고 또는 경정청구 신청일을 입력하세요. YYYY-MM-DD 형식입니다. 수정신고는 가능한 빨리 하는 것이 가산세 감면에 유리합니다. 경정청구는 최초 수입신고 수리일로부터 5년 이내에 해야 합니다(관세법 제38조의3). 신청일은 관세청 전자통관시스템에 접수한 날짜 기준입니다."},
    {"field_key": "application_date", "guide_level": 2,
     "guide_text": "신청일(YYYY-MM-DD). 수정신고는 조속히, 경정청구는 수리일 후 5년 이내."},
    {"field_key": "application_date", "guide_level": 1,
     "guide_text": "신청일 입력"},

    # reason
    {"field_key": "reason", "guide_level": 3,
     "guide_text": "수정신고 또는 경정청구의 사유를 구체적으로 작성하세요. 어떤 항목이 왜 잘못되었는지, 수정 전후의 차이가 무엇인지를 명확히 기술해야 합니다. 예: 'HS코드 분류 오류 — 8471.30(포터블 컴퓨터) → 8471.49(기타 자동자료처리기계)로 수정. 관세율 8% → 10% 변경에 따른 세액 차이 발생.' 사유가 불분명하면 반려될 수 있습니다."},
    {"field_key": "reason", "guide_level": 2,
     "guide_text": "수정/경정 사유. 오류 항목, 수정 전후 차이, 세액 영향을 구체적으로 기술."},
    {"field_key": "reason", "guide_level": 1,
     "guide_text": "사유 작성"},

    # supporting_docs
    {"field_key": "supporting_docs", "guide_level": 3,
     "guide_text": "첨부 서류 목록을 작성하세요. 수정신고의 경우: 수입신고필증 사본, 수정 사유를 입증하는 서류(HS코드 분류 의견서, 물품 사양서 등). 경정청구의 경우: 수입신고필증 사본, 원산지증명서(C/O), FTA 협정세율 확인서, 인보이스 등 환급 근거 서류가 필요합니다. 서류가 부족하면 보정 요구 또는 반려될 수 있으므로 빠짐없이 기재하세요."},
    {"field_key": "supporting_docs", "guide_level": 2,
     "guide_text": "첨부 서류 목록. 수정신고: 신고필증+사유 입증 서류. 경정청구: 신고필증+C/O+협정세율 확인서."},
    {"field_key": "supporting_docs", "guide_level": 1,
     "guide_text": "첨부 서류 기재"},
]

# ============================================================
# 2. 필드 매핑: 없음
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 15개
# ============================================================

FIELDS = [
    # Section: 원본정보
    {
        "field_key": "original_dec_no", "field_label": "원 신고번호",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "원본정보", "placeholder": "12345-24-000123U",
        "help_text": "원래 수입신고 시 부여받은 신고번호",
    },
    {
        "field_key": "original_hs_code", "field_label": "원 HS코드",
        "field_type": "text", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "원본정보", "placeholder": "8471.30",
        "help_text": "원래 수입신고 시 적용한 HS코드",
    },
    {
        "field_key": "original_customs_value", "field_label": "원 과세가격",
        "field_type": "number", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "원본정보", "placeholder": "25000",
        "help_text": "원래 수입신고 시 적용한 과세가격 (USD)",
    },
    {
        "field_key": "original_tax_amount", "field_label": "원 세액",
        "field_type": "number", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "원본정보", "placeholder": "2000",
        "help_text": "원래 수입신고 시 납부한 관세액 (USD)",
    },

    # Section: 수정정보
    {
        "field_key": "corrected_hs_code", "field_label": "수정 HS코드",
        "field_type": "text", "field_order": 5, "is_required": False, "is_critical": True,
        "section": "수정정보", "placeholder": "8471.49",
        "help_text": "수정 후 적용할 올바른 HS코드",
    },
    {
        "field_key": "corrected_customs_value", "field_label": "수정 과세가격",
        "field_type": "number", "field_order": 6, "is_required": False, "is_critical": True,
        "section": "수정정보", "placeholder": "25000",
        "help_text": "수정 후 적용할 과세가격 (USD)",
    },
    {
        "field_key": "corrected_tax_amount", "field_label": "수정 세액",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": True,
        "section": "수정정보", "placeholder": "2500",
        "help_text": "수정 후 정확한 관세액 (USD)",
    },
    {
        "field_key": "difference", "field_label": "세액 차이",
        "field_type": "calculated", "field_order": 8, "is_required": False, "is_critical": True,
        "section": "수정정보",
        "calculation": "corrected_tax_amount - original_tax_amount",
        "help_text": "(+) 추가 납부, (-) 환급 대상",
    },

    # Section: 가산세_환급
    {
        "field_key": "amendment_type", "field_label": "신고 유형",
        "field_type": "select", "field_order": 9, "is_required": False, "is_critical": True,
        "section": "가산세_환급",
        "options": {"choices": ["수정신고", "경정청구"]},
        "help_text": "수정신고(과소납부 자진 수정) 또는 경정청구(과다납부 환급)",
    },
    {
        "field_key": "penalty_rate", "field_label": "가산세율(%)",
        "field_type": "number", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "가산세_환급", "placeholder": "10",
        "help_text": "자진 수정신고 10%, 통보 후 20%, 경정청구 0%",
    },
    {
        "field_key": "penalty_amount", "field_label": "가산세(또는 환급액)",
        "field_type": "calculated", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "가산세_환급",
        "calculation": "difference * penalty_rate / 100",
        "help_text": "세액 차이 × 가산세율. 경정청구면 0",
    },
    {
        "field_key": "additional_tax", "field_label": "추가납부(또는 환급) 세액",
        "field_type": "calculated", "field_order": 12, "is_required": False, "is_critical": True,
        "section": "가산세_환급",
        "calculation": "difference + penalty_amount",
        "help_text": "최종 추가 납부 또는 환급 세액",
    },

    # Section: 신청정보
    {
        "field_key": "application_date", "field_label": "신청일",
        "field_type": "date", "field_order": 13, "is_required": False, "is_critical": False,
        "section": "신청정보", "placeholder": "2026-03-10",
        "help_text": "수정신고 또는 경정청구 신청일",
    },
    {
        "field_key": "reason", "field_label": "수정/경정 사유",
        "field_type": "textarea", "field_order": 14, "is_required": False, "is_critical": True,
        "section": "신청정보",
        "help_text": "오류 항목, 수정 전후 차이, 세액 영향을 구체적으로 기술",
    },
    {
        "field_key": "supporting_docs", "field_label": "첨부 서류 목록",
        "field_type": "textarea", "field_order": 15, "is_required": False, "is_critical": False,
        "section": "신청정보",
        "help_text": "수정/경정 근거 서류 목록",
    },
]

# ============================================================
# 4. 레이아웃
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "left": {"panel": "DocViewerPanel", "width": "25%"},
    "center": {"panel": "FormPanel", "width": "50%"},
    "right": {"panel": "CalcPanel", "width": "25%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "참조", "panel": "DocViewerPanel"},
        {"name": "작성", "panel": "FormPanel"},
        {"name": "계산", "panel": "CalcPanel"},
    ],
    "default_tab": "작성",
}

PANEL_CONFIG = {
    "CalcPanel": {"calc_type": "customs_valuation"},
}

# ============================================================
# 5. 시나리오 2종
# ============================================================

# ── Scenario 1: NCS / senior — HS코드 오류 과소납부 수정신고 ──

_AMEND_ANSWER_KEYS = {
    "original_dec_no": "12345-24-000123U",
    "original_hs_code": "8471.30",
    "original_customs_value": 25000,
    "original_tax_amount": 2000,
    "corrected_hs_code": "8471.49",
    "corrected_customs_value": 25000,
    "corrected_tax_amount": 2500,
    "difference": 500,
    "amendment_type": "수정신고",
    "penalty_rate": 10,
    "penalty_amount": 50,
    "additional_tax": 550,
    "application_date": "2026-03-10",
    "reason": "HS코드 분류 오류 — 8471.30(포터블 컴퓨터) → 8471.49(기타 자동자료처리기계)로 수정. 관세율 8% → 10% 변경에 따른 세액 차이 발생.",
    "supporting_docs": "수입신고필증 사본, HS코드 분류 의견서, 물품 사양서",
}

_AMEND_TASK_DATA = {
    "original_declaration": {
        "dec_no": "12345-24-000123U",
        "hs_code": "8471.30",
        "hs_description": "포터블 자동자료처리기계 (중량 10kg 이하)",
        "customs_value_usd": 25000,
        "tariff_rate_pct": 8,
        "tax_amount_usd": 2000,
        "import_date": "2025-12-15",
    },
    "error_info": {
        "correct_hs_code": "8471.49",
        "correct_hs_description": "기타 자동자료처리기계",
        "correct_tariff_rate_pct": 10,
        "reason": "물품이 포터블 컴퓨터(8471.30)가 아닌 데스크톱형 자동자료처리기계(8471.49)에 해당",
    },
    "penalty_info": {
        "self_amendment_rate_pct": 10,
        "post_notice_rate_pct": 20,
    },
}

_AMEND_FEEDBACKS = {
    "normal": {
        "from": "이과장",
        "text": "수정신고가 정확하게 작성되었습니다. HS코드 수정과 가산세 계산이 맞으니 바로 접수하면 됩니다.",
    },
    "minor_error": {
        "from": "이과장",
        "text": "가산세 계산에 오류가 있습니다. 자진 수정신고 가산세율 10%를 세액 차이에 적용했는지 다시 확인해보세요.",
    },
    "major_error": {
        "from": "이과장",
        "text": "수정신고 사유가 불분명합니다. HS코드 변경 내역과 세액 차이를 구체적으로 기재해야 접수가 됩니다.",
    },
}

# ── Scenario 2: large_corp / manager — FTA 미적용 경정청구 ──

_ADJUST_ANSWER_KEYS = {
    "original_dec_no": "22345-24-000456U",
    "original_hs_code": "3304.99",
    "original_customs_value": 150000,
    "original_tax_amount": 12000,
    "corrected_hs_code": "3304.99",
    "corrected_customs_value": 150000,
    "corrected_tax_amount": 0,
    "difference": -12000,
    "amendment_type": "경정청구",
    "penalty_rate": 0,
    "penalty_amount": 0,
    "additional_tax": -12000,
    "application_date": "2026-03-10",
    "reason": "한-아세안 FTA 원산지증명서(C/O) 사후 적용. 수입 시 FTA 적용 누락으로 8% 관세 부과. C/O 발급 완료하여 0% 협정세율 적용 가능.",
    "supporting_docs": "원산지증명서(C/O), 수입신고필증 사본, FTA 협정세율 확인서, 인보이스",
}

_ADJUST_TASK_DATA = {
    "original_declaration": {
        "dec_no": "22345-24-000456U",
        "hs_code": "3304.99",
        "hs_description": "기타 미용이나 메이크업용 제품류",
        "customs_value_usd": 150000,
        "tariff_rate_pct": 8,
        "tax_amount_usd": 12000,
        "import_date": "2025-11-20",
    },
    "fta_info": {
        "agreement": "한-아세안 FTA (AKFTA)",
        "origin_country": "태국",
        "preferential_rate_pct": 0,
        "co_type": "Form AK",
        "co_issue_date": "2026-02-28",
        "refund_amount_usd": 12000,
    },
    "deadline_info": {
        "import_date": "2025-11-20",
        "adjustment_deadline": "2030-11-20",
        "remaining_years": 4,
    },
}

_ADJUST_FEEDBACKS = {
    "normal": {
        "from": "박부장",
        "text": "경정청구서가 적절하게 작성되었습니다. C/O와 협정세율 확인서까지 준비했으니 환급 처리될 겁니다.",
    },
    "minor_error": {
        "from": "박부장",
        "text": "환급 근거 서류 목록이 부족합니다. 원산지증명서(C/O)와 FTA 협정세율 확인서를 반드시 포함해주세요.",
    },
    "major_error": {
        "from": "박부장",
        "text": "경정청구 기한이 지났습니다. 수입신고 수리일로부터 5년 이내인지 다시 확인해보세요.",
    },
}

SCENARIOS = [
    # NCS / senior — HS코드 오류 과소납부 수정신고
    {
        "tier": "ncs",
        "career_level": "senior",
        "scenario_name": "수정신고 — NCS/대리 (HS코드 오류 과소납부)",
        "scenario_text": (
            "한양물산 통관팀에서 근무 중이다. 이과장이 "
            "'지난달 수입 건 HS코드가 잘못 분류된 게 발견됐어. "
            "8471.30(포터블 컴퓨터)으로 신고했는데, "
            "실제 물품은 8471.49(기타 자동자료처리기계)에 해당해. "
            "관세율이 8%에서 10%로 올라가니까 세액 차이가 발생하고, "
            "과소납부분에 대한 가산세도 계산해야 해. "
            "세관에서 발견하기 전에 자진 수정신고 하자. "
            "자진이면 가산세율 10%야. 수정신고서 작성해줘.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "전자",
        "task_specific_data": _AMEND_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _AMEND_ANSWER_KEYS,
        "events": [],
        "feedbacks": _AMEND_FEEDBACKS,
    },
    # large_corp / manager — FTA 미적용 경정청구
    {
        "tier": "large_corp",
        "career_level": "manager",
        "scenario_name": "경정청구 — 대기업/과장 (관세율 과다적용 환급)",
        "scenario_text": (
            "CJ글로벌 관세팀에서 근무 중이다. 박부장이 "
            "'지난해 11월 태국산 화장품 수입 건에서 FTA 적용을 "
            "누락한 게 확인됐어. 당시 원산지증명서(C/O)가 준비 안 돼서 "
            "일반 관세율 8%로 신고했는데, 이제 C/O를 확보했으니 "
            "한-아세안 FTA 협정세율 0%를 소급 적용해서 "
            "경정청구를 해야 해. 과세가격이 $150,000이니까 "
            "환급액이 $12,000이야. 경정청구서 작성하고 "
            "첨부 서류 목록도 정리해줘.'라고 지시했다."
        ),
        "situation_from": "director",
        "time_pressure": False,
        "difficulty": 3,
        "version": "1.0",
        "industry": "화장품",
        "task_specific_data": _ADJUST_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _ADJUST_ANSWER_KEYS,
        "events": [],
        "feedbacks": _ADJUST_FEEDBACKS,
    },
]

# ============================================================
# 6. 데이터 플로우 없음 (독립 문서)
# ============================================================


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 AMEND_DEC_001 관련 데이터 삭제 (idempotent) ──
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
            panel_config=PANEL_CONFIG,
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

        # ── 6. 필드 매핑 삽입 (없음) ──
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
              f"0플로우 (독립 문서)")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
