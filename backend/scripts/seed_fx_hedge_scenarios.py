"""T35: FX_HEDGE_001 시드 — 3 시나리오 + 30 가이드텍스트 + 0 매핑 + 10 필드 + 1 레이아웃.

선물환 헤지: ScenarioBar + FormPanel(100%) + FeedbackPanel.
선물환매도/매입 계약 체결. 스왑포인트 적용, 결제금액 및 헤지비용 산출.
3종: NCS(사원), 대기업(대리), 중소(사원).
실행: docker-compose exec backend python -m scripts.seed_fx_hedge_scenarios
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

TASK_ID = "FX_HEDGE_001"

# ============================================================
# 1. 가이드 텍스트: 10 필드 × 3 레벨 = 30개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # hedge_type
    {"field_key": "hedge_type", "guide_level": 3,
     "guide_text": "선물환 계약 유형을 선택하세요. '선물환매도'는 미래에 외화를 은행에 매도(=원화 수취)하는 계약으로, 수출대금을 받을 때 환율 하락 위험을 방지합니다. '선물환매입'은 미래에 외화를 은행에서 매입(=원화 지급)하는 계약으로, 수입대금을 지급할 때 환율 상승 위험을 방지합니다. 수출=매도, 수입=매입으로 기억하면 됩니다."},
    {"field_key": "hedge_type", "guide_level": 2,
     "guide_text": "선물환 유형. 매도=수출(환율하락 헤지), 매입=수입(환율상승 헤지). 거래 방향에 맞춰 선택."},
    {"field_key": "hedge_type", "guide_level": 1,
     "guide_text": "매도/매입 구분"},

    # contract_amount
    {"field_key": "contract_amount", "guide_level": 3,
     "guide_text": "선물환 계약 금액을 외화 단위로 입력하세요. 수출대금 수취 예정액 또는 수입대금 지급 예정액이 계약 금액이 됩니다. 전액 헤지가 일반적이지만, 부분 헤지도 가능합니다. 금액이 클수록 은행에서 더 유리한 스왑포인트를 제시하는 경우가 많습니다."},
    {"field_key": "contract_amount", "guide_level": 2,
     "guide_text": "외화 계약금액. 전액 또는 부분 헤지 가능. 대금액일수록 스왑포인트 유리."},
    {"field_key": "contract_amount", "guide_level": 1,
     "guide_text": "계약 금액 입력"},

    # spot_rate
    {"field_key": "spot_rate", "guide_level": 3,
     "guide_text": "현재 외환시장의 현물환율(spot rate)을 입력하세요. 현물환율은 즉시 결제 시 적용되는 환율로, 선물환율 계산의 기준이 됩니다. 은행 고시 매매기준율이나 로이터, 블룸버그 등에서 확인할 수 있습니다. 선물환율 = 현물환율 + 스왑포인트 공식의 출발점입니다."},
    {"field_key": "spot_rate", "guide_level": 2,
     "guide_text": "현물환율. 선물환율 산정 기준. 은행 매매기준율 확인."},
    {"field_key": "spot_rate", "guide_level": 1,
     "guide_text": "현물환율 확인"},

    # forward_rate
    {"field_key": "forward_rate", "guide_level": 3,
     "guide_text": "선물환율(forward rate)을 계산하여 입력하세요. 선물환율 = 현물환율 + 스왑포인트입니다. 예를 들어 현물 1,350원에 스왑포인트 -15원이면 선물환율은 1,335원입니다. 스왑포인트가 마이너스이면 선물환율이 현물보다 낮고(디스카운트), 플러스이면 높습니다(프리미엄). 이 환율이 만기일에 실제 적용됩니다."},
    {"field_key": "forward_rate", "guide_level": 2,
     "guide_text": "선물환율 = 현물환율 + 스왑포인트. 마이너스면 디스카운트, 플러스면 프리미엄."},
    {"field_key": "forward_rate", "guide_level": 1,
     "guide_text": "선물환율 계산"},

    # swap_point
    {"field_key": "swap_point", "guide_level": 3,
     "guide_text": "스왑포인트를 입력하세요. 스왑포인트는 현물환율과 선물환율의 차이로, 두 통화 간 금리 차이에 의해 결정됩니다. 한국 금리가 미국 금리보다 높으면 스왑포인트는 마이너스(원화 디스카운트)가 됩니다. 은행마다 만기별로 다른 스왑포인트를 제시하며, 만기가 길수록 절댓값이 커집니다."},
    {"field_key": "swap_point", "guide_level": 2,
     "guide_text": "스왑포인트 = 금리차 기반. 한국 금리 > 미국 금리이면 마이너스. 은행·만기별 상이."},
    {"field_key": "swap_point", "guide_level": 1,
     "guide_text": "스왑포인트 입력"},

    # maturity_date
    {"field_key": "maturity_date", "guide_level": 3,
     "guide_text": "선물환 계약 만기일을 입력하세요. 만기일은 실제 외화 수취 또는 지급 예정일에 맞춰 설정합니다. 보통 1개월, 3개월, 6개월 단위로 설정하며, 만기일에 약정된 선물환율로 외화를 매도 또는 매입합니다. 만기일 변경이 필요하면 은행과 협의하여 연장(rollover) 또는 조기결제가 가능합니다."},
    {"field_key": "maturity_date", "guide_level": 2,
     "guide_text": "계약 만기일. 외화 수취/지급 예정일에 맞춰 설정. 연장·조기결제 가능."},
    {"field_key": "maturity_date", "guide_level": 1,
     "guide_text": "만기일 설정"},

    # settlement_amount_krw
    {"field_key": "settlement_amount_krw", "guide_level": 3,
     "guide_text": "만기일 원화 결제금액을 계산하여 입력하세요. 결제금액 = 계약금액(외화) × 선물환율입니다. 예를 들어 $50,000 × 1,335원 = 66,750,000원입니다. 이 금액이 만기일에 확정적으로 수취(매도) 또는 지급(매입)할 원화 금액입니다. 환율 변동과 관계없이 이 금액이 확정된다는 것이 선물환 헤지의 핵심입니다."},
    {"field_key": "settlement_amount_krw", "guide_level": 2,
     "guide_text": "결제금액 = 계약금액 × 선물환율. 만기일 확정 수취/지급 원화 금액."},
    {"field_key": "settlement_amount_krw", "guide_level": 1,
     "guide_text": "결제금액 산출"},

    # hedge_cost
    {"field_key": "hedge_cost", "guide_level": 3,
     "guide_text": "헤지 비용을 계산하여 입력하세요. 헤지 비용 = 계약금액 × |스왑포인트|입니다. 예를 들어 $50,000 × 15원 = 750,000원입니다. 이 비용은 환율 변동 위험을 제거하는 대가이며, 보험료와 같은 성격입니다. 현물환율 대비 선물환율이 불리한 만큼이 헤지 비용이 됩니다. 비용 대비 환율 변동 위험 크기를 비교하여 헤지 여부를 결정합니다."},
    {"field_key": "hedge_cost", "guide_level": 2,
     "guide_text": "헤지 비용 = 계약금액 × |스왑포인트|. 환위험 제거 대가. 비용 대비 효과 판단."},
    {"field_key": "hedge_cost", "guide_level": 1,
     "guide_text": "헤지 비용 계산"},

    # bank_name
    {"field_key": "bank_name", "guide_level": 3,
     "guide_text": "선물환 계약을 체결할 거래은행을 입력하세요. 은행마다 스왑포인트와 수수료가 다르므로 2~3개 은행을 비교하는 것이 좋습니다. 주거래은행이면 우대 스왑포인트를 받을 수 있고, 외환 전문은행(예: KEB하나은행)이 경쟁력 있는 조건을 제시하는 경우가 많습니다."},
    {"field_key": "bank_name", "guide_level": 2,
     "guide_text": "거래은행. 은행별 스왑포인트 비교. 주거래은행 우대 가능."},
    {"field_key": "bank_name", "guide_level": 1,
     "guide_text": "은행명 입력"},

    # remarks
    {"field_key": "remarks", "guide_level": 3,
     "guide_text": "선물환 계약과 관련한 특이사항이 있으면 입력하세요. 계약 체결 경위, 은행 비교 결과, 만기 연장 가능성, 환율 전망 근거 등을 기재합니다. 상사 보고 시 참고자료가 됩니다. 특이사항이 없으면 비워두셔도 됩니다."},
    {"field_key": "remarks", "guide_level": 2,
     "guide_text": "특이사항 메모. 은행 비교, 환율 전망, 연장 가능성 등."},
    {"field_key": "remarks", "guide_level": 1,
     "guide_text": "비고"},
]

# ============================================================
# 2. 필드 매핑: 없음 (참조문서 없음)
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 10개
# ============================================================

FIELDS = [
    # Section: contract (계약 정보)
    {
        "field_key": "hedge_type", "field_label": "헤지 유형",
        "field_type": "select", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "contract",
        "options": {"choices": ["선물환매도", "선물환매입"]},
        "help_text": "선물환매도(수출-환율하락 헤지) / 선물환매입(수입-환율상승 헤지)",
    },
    {
        "field_key": "contract_amount", "field_label": "계약금액 (외화)",
        "field_type": "number", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "contract", "placeholder": "50000",
        "help_text": "헤지 대상 외화 금액",
    },
    {
        "field_key": "spot_rate", "field_label": "현물환율",
        "field_type": "number", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "contract", "placeholder": "1350",
        "help_text": "현재 외환시장 현물환율 (원/외화)",
    },
    {
        "field_key": "forward_rate", "field_label": "선물환율",
        "field_type": "number", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "contract", "placeholder": "1335",
        "help_text": "선물환율 = 현물환율 + 스왑포인트",
        "calculation": "spot_rate + swap_point",
    },
    {
        "field_key": "swap_point", "field_label": "스왑포인트",
        "field_type": "number", "field_order": 5, "is_required": False, "is_critical": True,
        "section": "contract", "placeholder": "-15",
        "help_text": "은행 제시 스왑포인트 (금리차 기반, 마이너스 가능)",
    },

    # Section: settlement (결제 정보)
    {
        "field_key": "maturity_date", "field_label": "만기일",
        "field_type": "date", "field_order": 6, "is_required": False, "is_critical": True,
        "section": "settlement", "placeholder": "2026-06-13",
        "help_text": "선물환 계약 만기일 (외화 수취/지급 예정일)",
    },
    {
        "field_key": "settlement_amount_krw", "field_label": "결제금액 (원화)",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "settlement", "placeholder": "66750000",
        "help_text": "만기일 원화 수취/지급 금액 = 계약금액 × 선물환율",
        "calculation": "contract_amount * forward_rate",
    },
    {
        "field_key": "hedge_cost", "field_label": "헤지 비용 (원화)",
        "field_type": "number", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "settlement", "placeholder": "750000",
        "help_text": "헤지 비용 = 계약금액 × |스왑포인트|",
        "calculation": "contract_amount * abs(swap_point)",
    },

    # Section: bank (은행 정보)
    {
        "field_key": "bank_name", "field_label": "거래은행",
        "field_type": "text", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "bank", "placeholder": "KEB하나은행",
        "help_text": "선물환 계약 체결 은행",
    },
    {
        "field_key": "remarks", "field_label": "비고",
        "field_type": "textarea", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "bank", "placeholder": "",
        "help_text": "특이사항 메모",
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

# ── Scenario 1: NCS / staff — 수출대금 선물환매도 ($50,000, 3개월) ──

_NCS_ANSWER_KEYS = {
    "hedge_type": "선물환매도",
    "contract_amount": "50000",
    "spot_rate": "1350",
    "forward_rate": "1335",
    "swap_point": "-15",
    "maturity_date": "2026-06-13",
    "settlement_amount_krw": "66750000",
    "hedge_cost": "750000",
    "bank_name": "KEB하나은행",
    "remarks": "",
}

_NCS_TASK_DATA = {
    "transaction_type": "수출",
    "term_months": 3,
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "선물환매도 계약 잘 정리했어요. 스왑포인트 -15원이면 3개월 선물환 비용으로 적절해. 만기일에 환율이 1,335원보다 낮으면 이득이야.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "스왑포인트 적용이 좀 달라. 현물환율에 스왑포인트를 더해서 선물환율을 계산해.",
    },
    "major_error": {
        "from": "김과장",
        "text": "선물환매도인지 매입인지부터 정확히 구분해야 해. 수출대금 수취는 매도야.",
    },
}

# ── Scenario 2: large_corp / senior — 수입대금 선물환매입 (EUR 1M, 6개월) ──

_LARGE_ANSWER_KEYS = {
    "hedge_type": "선물환매입",
    "contract_amount": "1000000",
    "spot_rate": "1470",
    "forward_rate": "1445",
    "swap_point": "-25",
    "maturity_date": "2026-09-13",
    "settlement_amount_krw": "1445000000",
    "hedge_cost": "25000000",
    "bank_name": "우리은행",
    "remarks": "",
}

_LARGE_TASK_DATA = {
    "transaction_type": "수입",
    "term_months": 6,
    "currency": "EUR",
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "선물환매입 계약 정확해요. \u20ac1M 규모 헤지에 스왑포인트 -25원이면 비용 2,500만원. 환율 상승 위험 대비로 적절해.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "6개월 스왑포인트가 맞는지 은행 확인해봐. 금리차에 따라 달라질 수 있어.",
    },
    "major_error": {
        "from": "이차장",
        "text": "선물환매입은 수입대금 지급용이야. 매도/매입 방향을 잘 구분해야 해.",
    },
}

# ── Scenario 3: sme / staff — 소금액 선물환매도 ($30,000, 3개월) ──

_SME_ANSWER_KEYS = {
    "hedge_type": "선물환매도",
    "contract_amount": "30000",
    "spot_rate": "1350",
    "forward_rate": "1340",
    "swap_point": "-10",
    "maturity_date": "2026-06-13",
    "settlement_amount_krw": "40200000",
    "hedge_cost": "300000",
    "bank_name": "신한은행",
    "remarks": "",
}

_SME_TASK_DATA = {
    "transaction_type": "수출",
    "term_months": 3,
}

_SME_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "소금액 선물환 정리 잘 했어요. $30,000이면 수수료 부담이 좀 있을 수 있는데, 환율 변동 대비로 필요하면 체결해.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "은행별 스왑포인트가 다를 수 있으니까 2~3군데 비교해봐.",
    },
    "major_error": {
        "from": "박대표",
        "text": "선물환 기본 구조부터 확인해. 현물환율+스왑포인트=선물환율이야.",
    },
}

SCENARIOS = [
    # NCS / staff — 수출대금 선물환매도 ($50,000, 3개월)
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "선물환 헤지 — NCS/사원 (수출 선물환매도)",
        "scenario_text": (
            "한양식품 수입팀에서 근무 중이다. 김과장이 "
            "'3개월 후에 수출대금 $50,000 들어올 건데, 환율 하락 위험이 있으니까 "
            "선물환매도 계약 체결하자. 현물환율 1,350원이고 KEB하나은행 스왑포인트가 "
            "-15원이야. 선물환율이랑 만기 시 수취 원화금액, 헤지 비용 계산해줘.'라고 지시했다."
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
    # large_corp / senior — 수입대금 선물환매입 (EUR 1M, 6개월)
    {
        "tier": "large_corp",
        "career_level": "senior",
        "scenario_name": "선물환 헤지 — 대기업/대리 (수입 선물환매입)",
        "scenario_text": (
            "대한무역 재무팀 대리로 근무 중이다. 이차장이 "
            "'독일 기계 수입 건 \u20ac1,000,000을 6개월 후에 지급해야 하는데 "
            "환율 상승 위험이 크니까 선물환매입으로 헤지해줘. 현물 1,470원, "
            "우리은행 6개월 스왑포인트 -25원이야. 선물환율이랑 원화 결제금액, "
            "헤지 비용 산출해서 보고해.'라고 지시했다."
        ),
        "situation_from": "manager",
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
    # sme / staff — 소금액 선물환매도 ($30,000, 3개월)
    {
        "tier": "sme",
        "career_level": "staff",
        "scenario_name": "선물환 헤지 — 중소/사원 (소금액 선물환매도)",
        "scenario_text": (
            "세진전자 무역팀 신입사원이다. 박대표가 "
            "'수출대금 $30,000이 3개월 후에 들어오는데, 금액이 작지만 환율 변동이 "
            "심해서 선물환매도 걸어두자. 신한은행 스왑포인트 -10원이야. "
            "선물환율이랑 수취금액, 비용 계산해봐.'라고 말했다."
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
# 6. 데이터 플로우 없음 (독립 문서)
# ============================================================


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 FX_HEDGE_001 관련 데이터 삭제 (idempotent) ──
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (10필드 x 3레벨)")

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
