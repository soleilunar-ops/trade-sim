"""T34: FX_EXPOSURE_001 시드 — 3 시나리오 + 33 가이드텍스트 + 0 매핑 + 11 필드 + 1 레이아웃.

환노출 분석: ScenarioBar + FormPanel(100%) + FeedbackPanel.
환율 변동 시나리오별 노출 금액, 손익 계산, 헤지 전략 검토.
3종: NCS(사원) — $50,000 수출대금 ±5%,
     large_corp(대리) — €2,000,000 수입대금 ±10%,
     sme(사원) — $200,000 수출입 혼합 자연헤지.
실행: docker-compose exec backend python -m scripts.seed_fx_exposure_scenarios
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

TASK_ID = "FX_EXPOSURE_001"

# ============================================================
# 1. 가이드 텍스트: 11 필드 × 3 레벨 = 33개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # exposure_currency
    {"field_key": "exposure_currency", "guide_level": 3,
     "guide_text": "환노출이 발생하는 통화를 선택하세요. 수출대금을 외화로 수취하거나, 수입대금을 외화로 지급할 때 환위험이 발생합니다. USD(미국 달러)는 국제 무역의 기축통화이고, EUR(유로)는 유럽 거래, JPY(일본 엔)는 일본 거래, CNY(중국 위안)는 중국 거래에서 주로 사용됩니다. 거래 계약서나 인보이스에서 결제 통화를 확인하세요."},
    {"field_key": "exposure_currency", "guide_level": 2,
     "guide_text": "노출 통화 선택. USD/EUR/JPY/CNY 중 결제 통화 확인. 인보이스·계약서 기준."},
    {"field_key": "exposure_currency", "guide_level": 1,
     "guide_text": "결제 통화 확인"},

    # exposure_amount
    {"field_key": "exposure_amount", "guide_level": 3,
     "guide_text": "환노출 금액을 입력하세요. 환노출(FX Exposure)이란 환율 변동에 의해 원화 가치가 변동할 수 있는 외화 금액을 말합니다. 수출의 경우 수취 예정 외화 금액, 수입의 경우 지급 예정 외화 금액입니다. 수출입이 혼합된 경우 순 노출(Net Exposure = 수입 - 수출)을 계산하여 입력할 수도 있습니다. 숫자만 입력하세요."},
    {"field_key": "exposure_amount", "guide_level": 2,
     "guide_text": "환노출 금액(외화). 수출=수취 예정액, 수입=지급 예정액. 혼합 시 순 노출."},
    {"field_key": "exposure_amount", "guide_level": 1,
     "guide_text": "노출 금액 입력"},

    # current_rate
    {"field_key": "current_rate", "guide_level": 3,
     "guide_text": "현재 환율(원/외화)을 입력하세요. 한국은행 또는 시중은행의 매매기준율을 기준으로 합니다. 환노출 분석에서 현재 환율은 기준점이 되어, 이 환율이 변동했을 때 손익이 얼마나 발생하는지 계산하는 데 사용됩니다. 실시간 환율보다는 분석 시점의 고시 환율을 사용하는 것이 일반적입니다."},
    {"field_key": "current_rate", "guide_level": 2,
     "guide_text": "현재 환율(원/외화). 매매기준율 기준. 손익 분석의 기준점."},
    {"field_key": "current_rate", "guide_level": 1,
     "guide_text": "현재 환율"},

    # budget_rate
    {"field_key": "budget_rate", "guide_level": 3,
     "guide_text": "예산 환율을 입력하세요. 예산 환율이란 회사가 연초 사업계획이나 견적 작성 시 기준으로 설정한 환율입니다. 현재 환율과 예산 환율의 차이가 크면 당초 계획 대비 환차손(또는 환차익)이 발생할 수 있습니다. 수출 시 예산 환율보다 현재 환율이 높으면 유리하고, 수입 시에는 불리합니다."},
    {"field_key": "budget_rate", "guide_level": 2,
     "guide_text": "예산 환율. 사업계획·견적 시 기준 환율. 현재 환율과 차이가 손익에 영향."},
    {"field_key": "budget_rate", "guide_level": 1,
     "guide_text": "예산 환율"},

    # rate_change_scenario
    {"field_key": "rate_change_scenario", "guide_level": 3,
     "guide_text": "환율 변동 시나리오를 선택하세요. +5%는 현재 환율 대비 5% 상승(원화 약세), -5%는 5% 하락(원화 강세)을 의미합니다. 수출의 경우 환율 상승(+)이 유리하고 하락(-)이 불리합니다. 수입은 반대입니다. 시나리오 분석은 환위험 관리의 기본으로, 최악의 경우(Worst Case)를 파악하기 위해 수행합니다."},
    {"field_key": "rate_change_scenario", "guide_level": 2,
     "guide_text": "변동 시나리오. +는 원화 약세, -는 원화 강세. 수출은 +유리, 수입은 +불리."},
    {"field_key": "rate_change_scenario", "guide_level": 1,
     "guide_text": "변동률 선택"},

    # exposure_gain_loss
    {"field_key": "exposure_gain_loss", "guide_level": 3,
     "guide_text": "환율 변동 시 예상 손익(원화)을 입력하세요. 계산 방법: 노출 금액 × 현재 환율 × 변동률 = 손익. 예를 들어 $50,000 × 1,350원 × (-5%) = -3,375,000원입니다. 수출의 경우 환율 하락은 수취 원화 감소(손실), 수입의 경우 환율 상승은 지급 원화 증가(손실)입니다. 부호를 포함하여 입력하세요(손실은 음수 또는 양수로 방향에 따라 다름)."},
    {"field_key": "exposure_gain_loss", "guide_level": 2,
     "guide_text": "예상 손익 = 노출금액 × 환율 × 변동률. 수출: -면 손실, 수입: +면 손실(비용증가)."},
    {"field_key": "exposure_gain_loss", "guide_level": 1,
     "guide_text": "손익 계산"},

    # hedging_ratio
    {"field_key": "hedging_ratio", "guide_level": 3,
     "guide_text": "헤지 비율(%)을 입력하세요. 헤지(Hedge)란 환율 변동 위험을 줄이기 위해 선물환, 옵션 등 파생상품을 이용하여 미래 환율을 고정하는 것입니다. 100% 헤지면 전액 환위험이 제거되지만 비용이 발생하고, 0%면 완전히 노출됩니다. 일반적으로 50~80% 수준에서 헤지하며, 회사의 환위험 관리 정책에 따릅니다."},
    {"field_key": "hedging_ratio", "guide_level": 2,
     "guide_text": "헤지 비율(%). 0=완전노출, 100=전액 헤지. 통상 50~80% 수준."},
    {"field_key": "hedging_ratio", "guide_level": 1,
     "guide_text": "헤지 비율"},

    # hedged_amount
    {"field_key": "hedged_amount", "guide_level": 3,
     "guide_text": "헤지된 금액(외화)을 입력하세요. 계산: 노출 금액 × 헤지 비율(%) ÷ 100 = 헤지 금액. 예를 들어 $100,000의 50% 헤지면 $50,000이 헤지된 금액입니다. 헤지된 금액은 선물환 계약 등으로 환율이 고정되어 있으므로 환율 변동 영향을 받지 않습니다."},
    {"field_key": "hedged_amount", "guide_level": 2,
     "guide_text": "헤지 금액 = 노출 금액 × 헤지 비율 / 100. 환율 고정 금액."},
    {"field_key": "hedged_amount", "guide_level": 1,
     "guide_text": "헤지 금액"},

    # unhedged_amount
    {"field_key": "unhedged_amount", "guide_level": 3,
     "guide_text": "미헤지 금액(외화)을 입력하세요. 계산: 노출 금액 - 헤지 금액 = 미헤지 금액. 미헤지 금액은 환율 변동에 그대로 노출되어 있는 금액으로, 환율이 불리한 방향으로 변동하면 이 금액에 비례하여 손실이 발생합니다. 환위험 관리의 핵심은 이 미헤지 금액을 적정 수준으로 관리하는 것입니다."},
    {"field_key": "unhedged_amount", "guide_level": 2,
     "guide_text": "미헤지 금액 = 노출 금액 - 헤지 금액. 환율 변동에 노출된 금액."},
    {"field_key": "unhedged_amount", "guide_level": 1,
     "guide_text": "미헤지 금액"},

    # risk_assessment
    {"field_key": "risk_assessment", "guide_level": 3,
     "guide_text": "환위험 평가를 작성하세요. 현재 환노출 규모, 환율 변동 시나리오별 예상 손익, 회사에 미치는 영향을 종합적으로 평가합니다. 노출 금액이 매출 대비 어느 정도인지, 예산 환율 대비 현재 환율의 위치, 시장 전망 등을 고려하여 위험 수준(높음/보통/낮음)을 판단하세요."},
    {"field_key": "risk_assessment", "guide_level": 2,
     "guide_text": "환위험 평가. 노출 규모, 시나리오별 손익, 매출 대비 영향 등 종합 판단."},
    {"field_key": "risk_assessment", "guide_level": 1,
     "guide_text": "위험 평가"},

    # recommendation
    {"field_key": "recommendation", "guide_level": 3,
     "guide_text": "환위험 관리 방안을 작성하세요. 선물환 계약, 통화옵션, 자연헤지(수출입 상계), 결제 통화 다변화, 리딩&래깅(결제 시점 조절) 등의 방법 중 상황에 적합한 전략을 제안합니다. 헤지 비율 조정, 헤지 수단 선택, 비용 대비 효과를 고려하여 구체적인 실행 방안을 기술하세요."},
    {"field_key": "recommendation", "guide_level": 2,
     "guide_text": "관리 방안. 선물환, 옵션, 자연헤지, 결제시점 조절 등 전략 제안."},
    {"field_key": "recommendation", "guide_level": 1,
     "guide_text": "관리 방안"},
]

# ============================================================
# 2. 필드 매핑: 없음 (참조문서 없음)
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 11개
# ============================================================

FIELDS = [
    # Section: exposure (환노출 기본)
    {
        "field_key": "exposure_currency", "field_label": "노출 통화",
        "field_type": "select", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "exposure",
        "options": {"choices": ["USD", "EUR", "JPY", "CNY"]},
        "help_text": "환노출이 발생하는 결제 통화",
    },
    {
        "field_key": "exposure_amount", "field_label": "노출 금액 (외화)",
        "field_type": "number", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "exposure", "placeholder": "50000",
        "help_text": "환율 변동에 노출된 외화 금액",
    },
    {
        "field_key": "current_rate", "field_label": "현재 환율 (원/외화)",
        "field_type": "number", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "exposure", "placeholder": "1350",
        "help_text": "현재 시점 매매기준율",
    },
    {
        "field_key": "budget_rate", "field_label": "예산 환율 (원/외화)",
        "field_type": "number", "field_order": 4, "is_required": False, "is_critical": False,
        "section": "exposure", "placeholder": "1330",
        "help_text": "사업계획 수립 시 기준 환율",
    },

    # Section: scenario (시나리오 분석)
    {
        "field_key": "rate_change_scenario", "field_label": "환율 변동 시나리오",
        "field_type": "select", "field_order": 5, "is_required": False, "is_critical": True,
        "section": "scenario",
        "options": {"choices": ["+5%", "-5%", "+10%", "-10%"]},
        "help_text": "분석할 환율 변동 시나리오 선택",
    },
    {
        "field_key": "exposure_gain_loss", "field_label": "예상 손익 (원화)",
        "field_type": "number", "field_order": 6, "is_required": False, "is_critical": True,
        "section": "scenario", "placeholder": "-3375000",
        "help_text": "환율 변동 시 예상 손익 = 노출금액 × 환율 × 변동률",
    },

    # Section: hedge (헤지)
    {
        "field_key": "hedging_ratio", "field_label": "헤지 비율 (%)",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "hedge", "placeholder": "50",
        "help_text": "전체 노출 대비 헤지 비율",
    },
    {
        "field_key": "hedged_amount", "field_label": "헤지 금액 (외화)",
        "field_type": "number", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "hedge", "placeholder": "25000",
        "help_text": "선물환 등으로 환율이 고정된 금액",
    },
    {
        "field_key": "unhedged_amount", "field_label": "미헤지 금액 (외화)",
        "field_type": "number", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "hedge", "placeholder": "25000",
        "help_text": "환율 변동에 그대로 노출된 금액",
    },

    # Section: assessment (평가)
    {
        "field_key": "risk_assessment", "field_label": "환위험 평가",
        "field_type": "textarea", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "assessment", "placeholder": "",
        "help_text": "환노출 규모 및 시나리오별 손익에 대한 종합 평가",
    },
    {
        "field_key": "recommendation", "field_label": "관리 방안",
        "field_type": "textarea", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "assessment", "placeholder": "",
        "help_text": "환위험 관리 전략 및 실행 방안 제안",
    },
]

# ============================================================
# 4. 레이아웃
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "center": {"panel": "FormPanel", "width": "100%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "FormPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 3종
# ============================================================

# ── Scenario 1: NCS / staff — $50,000 수출대금 ±5% 시나리오 ──

_NCS_ANSWER_KEYS = {
    "exposure_currency": "USD",
    "exposure_amount": "50000",
    "current_rate": "1350",
    "budget_rate": "1330",
    "rate_change_scenario": "-5%",
    "exposure_gain_loss": "-3375000",
    "hedging_ratio": "0",
    "hedged_amount": "0",
    "unhedged_amount": "50000",
    "risk_assessment": "",
    "recommendation": "",
}

_NCS_TASK_DATA = {
    "transaction_type": "수출",
    "exposure_direction": "receivable",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "환노출 분석 잘 했어요. 수출대금이라 원화 약세(환율 상승)가 유리하고, 강세(-5%)면 337만원 손실이네. 헤지 비율 검토해봐.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "환율 변동 시나리오 계산이 좀 달라. 기준환율 × 변동률로 다시 계산해봐.",
    },
    "major_error": {
        "from": "김과장",
        "text": "어떤 통화에 얼마나 노출되어 있는지부터 정확히 파악해야 해.",
    },
}

# ── Scenario 2: large_corp / senior — €2,000,000 수입대금 ±10% ──

_LARGE_ANSWER_KEYS = {
    "exposure_currency": "EUR",
    "exposure_amount": "2000000",
    "current_rate": "1470",
    "budget_rate": "1450",
    "rate_change_scenario": "+10%",
    "exposure_gain_loss": "294000000",
    "hedging_ratio": "50",
    "hedged_amount": "1000000",
    "unhedged_amount": "1000000",
    "risk_assessment": "",
    "recommendation": "",
}

_LARGE_TASK_DATA = {
    "transaction_type": "수입",
    "exposure_direction": "payable",
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "대규모 유로화 노출 분석 정확해요. 환율 10% 상승 시 2.94억 추가 부담이니까 50% 이상 헤지가 필요해 보여.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "헤지 비율이랑 금액 계산을 다시 확인해봐. 전체 노출 대비 비율이 맞는지.",
    },
    "major_error": {
        "from": "이차장",
        "text": "노출 통화와 금액이 정확해야 시나리오 분석이 의미가 있어. 기본 데이터부터 확인해.",
    },
}

# ── Scenario 3: sme / staff — $200,000 수출입 혼합, 자연헤지 ──

_SME_ANSWER_KEYS = {
    "exposure_currency": "USD",
    "exposure_amount": "200000",
    "current_rate": "1350",
    "budget_rate": "1340",
    "rate_change_scenario": "+5%",
    "exposure_gain_loss": "13500000",
    "hedging_ratio": "0",
    "hedged_amount": "0",
    "unhedged_amount": "200000",
    "risk_assessment": "",
    "recommendation": "",
}

_SME_TASK_DATA = {
    "transaction_type": "수출입혼합",
    "exposure_direction": "net_payable",
    "export_amount": 120000,
    "import_amount": 200000,
}

_SME_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "수출입 혼합 환노출 분석 잘 했어요. 자연헤지 효과가 있으니까 순 노출만 관리하면 돼.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "수출/수입 각각의 노출을 분리해서 봐야 자연헤지 효과를 정확히 알 수 있어.",
    },
    "major_error": {
        "from": "박대표",
        "text": "환노출 금액이랑 방향(수출=수취, 수입=지급)을 정확히 구분해야 해.",
    },
}

SCENARIOS = [
    # NCS / staff — $50,000 수출대금 환노출 분석
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "환노출 분석 — NCS/사원 (수출 $50,000)",
        "scenario_text": (
            "한양식품 수입팀에서 근무 중이다. 김과장이 "
            "'이번 달 수출 대금 $50,000이 들어올 건데, "
            "환율이 1,350원인 상황에서 환율이 5% 떨어지면 "
            "우리 수취액이 얼마나 줄어드는지 계산해봐. "
            "예산 환율은 1,330원이었는데 지금 환율이 변동이 커서 "
            "환위험 분석이 필요해.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _NCS_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
    },
    # large_corp / senior — €2,000,000 수입대금 환노출 분석
    {
        "tier": "large_corp",
        "career_level": "senior",
        "scenario_name": "환노출 분석 — 대기업/대리 (수입 €2,000,000)",
        "scenario_text": (
            "대한무역 재무팀 대리로 근무 중이다. 이차장이 "
            "'독일에서 기계 수입 건으로 유로화 €2,000,000 지급 예정인데, "
            "환율이 1,470원이야. 만약 환율이 10% 오르면 추가 부담이 "
            "얼마인지 분석해줘. 현재 50% 정도 헤지하고 있는데 "
            "적절한지도 검토해.'라고 지시했다."
        ),
        "situation_from": "director",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "기계",
        "task_specific_data": _LARGE_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _LARGE_ANSWER_KEYS,
        "events": [],
        "feedbacks": _LARGE_FEEDBACKS,
    },
    # sme / staff — $200,000 수출입 혼합 자연헤지
    {
        "tier": "sme",
        "career_level": "staff",
        "scenario_name": "환노출 분석 — 중소/사원 (수출입 혼합 $200,000)",
        "scenario_text": (
            "세진전자 무역팀 신입사원이다. 박대표가 "
            "'우리 수출 $120,000, 수입 $200,000 있는데 "
            "순 환노출이 $80,000이야. 환율 1,350원 기준으로 "
            "5% 오르면 수입 쪽에서 얼마나 추가 비용이 나오는지 "
            "분석해줘. 수출입 상계하는 자연헤지 효과도 같이 봐.'라고 말했다."
        ),
        "situation_from": "ceo",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "전자",
        "task_specific_data": _SME_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _SME_ANSWER_KEYS,
        "events": [],
        "feedbacks": _SME_FEEDBACKS,
    },
]

# ============================================================
# 6. 데이터 플로우: 없음 (독립 태스크)
# ============================================================


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 FX_EXPOSURE_001 관련 데이터 삭제 (idempotent) ──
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (11필드 x 3레벨)")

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
              f"0플로우 (독립 태스크)")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
