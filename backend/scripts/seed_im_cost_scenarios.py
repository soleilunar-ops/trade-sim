"""T33: IM_COST_001 시드 — 2 시나리오 + 33 가이드텍스트 + 0 매핑 + 11 필드 + 1 레이아웃 + 1 플로우.

수입원가 분석 보고: ScenarioBar + FormPanel(100%) + FeedbackPanel.
물품대금, 관세, 운임, 보험, 기타비용 포함 총 수입원가 계산 및 마진 분석.
2종: NCS(대리) — 단일 품목 원가분석, large_corp(과장) — 복수 품목 비교 원가분석.
실행: docker-compose exec backend python -m scripts.seed_im_cost_scenarios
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

TASK_ID = "IM_COST_001"

# ============================================================
# 1. 가이드 텍스트: 11 필드 × 3 레벨 = 33개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # product_name
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "원가분석 대상 품목의 이름을 입력하세요. 수입 품목의 정확한 명칭을 기재해야 합니다. 예를 들어 '냉동새우', 'CNC 선반' 등 사내에서 통용되는 품목명을 사용하되, 관세청 품목분류와 일치하는 것이 좋습니다. 복수 품목인 경우 대표 품목명을 기재하고 부제로 세부 내역을 구분하세요."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "원가분석 대상 품목명. 관세청 품목분류와 일치하는 명칭 권장."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "품목명 입력"},

    # purchase_price_usd
    {"field_key": "purchase_price_usd", "guide_level": 3,
     "guide_text": "해외 공급업체에 지급하는 물품대금(USD)을 입력하세요. 인보이스(Invoice) 상의 총 금액입니다. FOB 조건이면 물품 가격만, CIF 조건이면 운임·보험료가 포함된 금액입니다. 거래 조건(Incoterms)을 확인하고 그에 맞는 금액을 기재해야 합니다. 숫자만 입력하세요."},
    {"field_key": "purchase_price_usd", "guide_level": 2,
     "guide_text": "물품대금(USD). 인보이스 상 총 금액. Incoterms 조건에 따라 포함 범위 상이."},
    {"field_key": "purchase_price_usd", "guide_level": 1,
     "guide_text": "USD 매입가"},

    # exchange_rate
    {"field_key": "exchange_rate", "guide_level": 3,
     "guide_text": "원화 환산 시 적용할 환율을 입력하세요. 관세 신고 시에는 관세청이 고시하는 '과세환율'을 사용하며, 매주 금요일에 다음 주 적용 환율이 고시됩니다. 회계 처리 시에는 통관일 기준 매매기준율을 적용합니다. 실무에서는 두 환율이 다를 수 있으므로 어떤 환율을 적용하는지 확인이 필요합니다."},
    {"field_key": "exchange_rate", "guide_level": 2,
     "guide_text": "적용 환율(원/USD). 관세 신고는 과세환율, 회계는 매매기준율 사용."},
    {"field_key": "exchange_rate", "guide_level": 1,
     "guide_text": "환율 입력"},

    # purchase_price_krw
    {"field_key": "purchase_price_krw", "guide_level": 3,
     "guide_text": "물품대금을 원화로 환산한 금액을 입력하세요. 계산 방법: 물품대금(USD) × 환율 = 원화 금액. 예를 들어 $50,000 × 1,350원 = 67,500,000원입니다. 이 금액이 수입원가의 기초가 되며, 관세·부가세 과세표준 산정에도 사용됩니다."},
    {"field_key": "purchase_price_krw", "guide_level": 2,
     "guide_text": "원화 환산 금액 = USD × 환율. 관세 과세표준의 기초."},
    {"field_key": "purchase_price_krw", "guide_level": 1,
     "guide_text": "KRW 환산액"},

    # duty_amount
    {"field_key": "duty_amount", "guide_level": 3,
     "guide_text": "수입 관세 금액을 입력하세요. 관세는 과세가격(CIF 가격의 원화 환산액)에 해당 HS코드의 관세율을 곱하여 계산합니다. FTA 협정세율이 적용되면 기본세율보다 낮거나 0%가 될 수 있습니다. 관세율은 품목에 따라 다르므로 관세율표를 확인하세요. 숫자만 입력합니다."},
    {"field_key": "duty_amount", "guide_level": 2,
     "guide_text": "관세 = 과세가격 × 관세율. FTA 적용 시 세율 변동 가능."},
    {"field_key": "duty_amount", "guide_level": 1,
     "guide_text": "관세액"},

    # logistics_cost
    {"field_key": "logistics_cost", "guide_level": 3,
     "guide_text": "물류비(운임 등)를 입력하세요. 해상운임(Ocean Freight), 내륙운송비, THC(Terminal Handling Charge), CFS Charge, 하역료 등 물류 관련 비용을 합산합니다. FOB 조건이면 운임이 별도 발생하고, CIF 조건이면 인보이스에 포함되어 있을 수 있습니다. 포워더 견적서를 참고하세요."},
    {"field_key": "logistics_cost", "guide_level": 2,
     "guide_text": "물류비 합계. 해상운임, THC, 내륙운송 등. Incoterms에 따라 포함 범위 상이."},
    {"field_key": "logistics_cost", "guide_level": 1,
     "guide_text": "물류비"},

    # insurance_cost
    {"field_key": "insurance_cost", "guide_level": 3,
     "guide_text": "적하보험료를 입력하세요. 수입 화물에 대한 보험료로, 보통 CIF 가격의 110%를 보험가액으로 하여 보험요율을 곱해 산출합니다. CIF 조건이면 수출자가 부보하지만, FOB·CFR 조건이면 수입자가 별도로 보험에 가입해야 합니다. 보험증권이나 보험료 청구서에서 확인할 수 있습니다."},
    {"field_key": "insurance_cost", "guide_level": 2,
     "guide_text": "적하보험료. 통상 CIF 가격 110% 기준 산출. Incoterms에 따라 부보 주체 상이."},
    {"field_key": "insurance_cost", "guide_level": 1,
     "guide_text": "보험료"},

    # other_costs
    {"field_key": "other_costs", "guide_level": 3,
     "guide_text": "기타 비용을 입력하세요. 통관수수료, 검역비, 수입부대비용 등 위 항목에 포함되지 않는 비용을 합산합니다. 관세사 수수료, 보세창고 사용료, 라벨링 비용, 검사비 등이 포함될 수 있습니다. 해당 비용이 없으면 0을 입력하세요."},
    {"field_key": "other_costs", "guide_level": 2,
     "guide_text": "기타비용. 통관수수료, 검역비, 보세창고 사용료 등 부대비용 합계."},
    {"field_key": "other_costs", "guide_level": 1,
     "guide_text": "기타비용"},

    # total_cost
    {"field_key": "total_cost", "guide_level": 3,
     "guide_text": "총 수입원가(Landed Cost)를 입력하세요. 계산: 원화 물품대금 + 관세 + 물류비 + 보험료 + 기타비용 = 총 수입원가. 모든 비용 항목을 빠짐없이 합산해야 합니다. Landed Cost는 수입 물품이 국내에 도착하여 사용 가능한 상태가 되기까지의 모든 비용 합계입니다."},
    {"field_key": "total_cost", "guide_level": 2,
     "guide_text": "총 원가 = KRW + 관세 + 물류비 + 보험료 + 기타. Landed Cost 개념."},
    {"field_key": "total_cost", "guide_level": 1,
     "guide_text": "총 원가 합계"},

    # cost_per_unit
    {"field_key": "cost_per_unit", "guide_level": 3,
     "guide_text": "단위당 원가를 입력하세요. 계산: 총 수입원가 ÷ 수량 = 단위당 원가. 단위당 원가는 판매가격 결정, 마진율 계산, 재고 평가 등에 사용되는 핵심 지표입니다. 수량 단위(MT, 대, 개 등)에 맞게 정확히 나누어 계산하세요."},
    {"field_key": "cost_per_unit", "guide_level": 2,
     "guide_text": "단위당 원가 = 총 원가 ÷ 수량. 판매가·마진 산정의 기초."},
    {"field_key": "cost_per_unit", "guide_level": 1,
     "guide_text": "단가 산출"},

    # margin_analysis
    {"field_key": "margin_analysis", "guide_level": 3,
     "guide_text": "마진 분석 내용을 작성하세요. 총 원가 대비 각 비용 항목의 비중을 분석하고, 예상 판매가격 대비 마진율을 산출합니다. 원가 절감 가능 항목(예: FTA 활용, 물류 최적화, 보험료 재협상)이 있는지 검토하고 제안 사항을 기재하세요. 자유 서술 형식으로 간결하게 작성합니다."},
    {"field_key": "margin_analysis", "guide_level": 2,
     "guide_text": "비용 항목별 비중 분석 + 마진율 산출 + 원가 절감 제안."},
    {"field_key": "margin_analysis", "guide_level": 1,
     "guide_text": "마진 분석"},
]

# ============================================================
# 2. 필드 매핑: 없음 (참조문서 없음)
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 11개
# ============================================================

FIELDS = [
    # Section: product (품목 정보)
    {
        "field_key": "product_name", "field_label": "품목명",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "product", "placeholder": "냉동새우",
        "help_text": "원가분석 대상 수입 품목명",
    },
    {
        "field_key": "purchase_price_usd", "field_label": "물품대금 (USD)",
        "field_type": "number", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "product", "placeholder": "50000",
        "help_text": "인보이스 상 물품대금 (USD)",
    },
    {
        "field_key": "exchange_rate", "field_label": "적용 환율 (원/USD)",
        "field_type": "number", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "product", "placeholder": "1350",
        "help_text": "원화 환산 시 적용할 환율",
    },
    {
        "field_key": "purchase_price_krw", "field_label": "물품대금 (KRW)",
        "field_type": "number", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "product", "placeholder": "67500000",
        "help_text": "물품대금 원화 환산액 (USD × 환율)",
    },

    # Section: costs (비용 항목)
    {
        "field_key": "duty_amount", "field_label": "관세",
        "field_type": "number", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "costs", "placeholder": "6750000",
        "help_text": "수입 관세 금액",
    },
    {
        "field_key": "logistics_cost", "field_label": "물류비",
        "field_type": "number", "field_order": 6, "is_required": False, "is_critical": False,
        "section": "costs", "placeholder": "3500000",
        "help_text": "해상운임, THC, 내륙운송 등 물류비 합계",
    },
    {
        "field_key": "insurance_cost", "field_label": "보험료",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "costs", "placeholder": "500000",
        "help_text": "적하보험료",
    },
    {
        "field_key": "other_costs", "field_label": "기타비용",
        "field_type": "number", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "costs", "placeholder": "180000",
        "help_text": "통관수수료, 검역비 등 기타 부대비용",
    },

    # Section: analysis (분석)
    {
        "field_key": "total_cost", "field_label": "총 수입원가",
        "field_type": "number", "field_order": 9, "is_required": False, "is_critical": True,
        "section": "analysis", "placeholder": "78430000",
        "help_text": "KRW + 관세 + 물류비 + 보험료 + 기타비용",
    },
    {
        "field_key": "cost_per_unit", "field_label": "단위당 원가",
        "field_type": "number", "field_order": 10, "is_required": False, "is_critical": True,
        "section": "analysis", "placeholder": "3921500",
        "help_text": "총 수입원가 ÷ 수량",
    },
    {
        "field_key": "margin_analysis", "field_label": "마진 분석",
        "field_type": "textarea", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "analysis", "placeholder": "",
        "help_text": "비용 항목별 비중 분석 및 원가 절감 제안",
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
# 5. 시나리오 2종
# ============================================================

# ── Scenario 1: NCS / senior — 단일 품목 원가분석 보고서 ──

_NCS_ANSWER_KEYS = {
    "product_name": "냉동새우",
    "purchase_price_usd": "50000",
    "exchange_rate": "1350",
    "purchase_price_krw": "67500000",
    "duty_amount": "6750000",
    "logistics_cost": "3500000",
    "insurance_cost": "500000",
    "other_costs": "180000",
    "total_cost": "78430000",
    "cost_per_unit": "3921500",
    "margin_analysis": "",
}

_NCS_TASK_DATA = {
    "quantity": 20,
    "unit": "MT",
    "currency": "USD",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "원가분석 잘 정리했어요. 총 원가 대비 관세 비중이 8.6%로 높은 편이니까 FTA 적용 가능한지 확인해보면 좋겠네.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "환율 적용이 좀 다른 것 같은데? 통관 시점 환율로 계산해야 해.",
    },
    "major_error": {
        "from": "김과장",
        "text": "수입원가 구성 항목이 빠져 있어. 물품대금, 관세, 운임, 보험까지 전부 포함해야 해.",
    },
}

# ── Scenario 2: large_corp / manager — 복수 품목 비교 원가분석 + 개선 제안 ──

_LARGE_ANSWER_KEYS = {
    "product_name": "산업기계 (CNC 선반)",
    "purchase_price_usd": "200000",
    "exchange_rate": "1350",
    "purchase_price_krw": "270000000",
    "duty_amount": "21600000",
    "logistics_cost": "15000000",
    "insurance_cost": "2700000",
    "other_costs": "350000",
    "total_cost": "309650000",
    "cost_per_unit": "309650000",
    "margin_analysis": "",
}

_LARGE_TASK_DATA = {
    "quantity": 1,
    "unit": "대",
    "currency": "USD",
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "원가분석 보고서 잘 작성했어요. 물류비 비중이 높으니까 포워더 경쟁입찰도 검토해보면 좋겠네.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "보험료 산출이 좀 달라. CIF 가격의 110% 기준으로 다시 계산해봐.",
    },
    "major_error": {
        "from": "이차장",
        "text": "총 원가 계산이 맞지 않아. 항목별로 하나씩 다시 확인해봐.",
    },
}

SCENARIOS = [
    # NCS / senior — 단일 품목 원가분석 보고서
    {
        "tier": "ncs",
        "career_level": "senior",
        "scenario_name": "수입원가 분석 — NCS/대리 (냉동새우)",
        "scenario_text": (
            "한양식품 수입팀 대리로 근무 중이다. 김과장이 "
            "'냉동새우 수입 건 원가분석 보고서 작성해줘. "
            "물품대금 $50,000에 환율 1,350원 적용하고, "
            "관세, 운임, 보험, 기타비용 다 포함해서 "
            "총 수입원가 계산해. 단위당 원가도 산출하고, "
            "마진 분석도 간단히 써줘.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _NCS_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
    },
    # large_corp / manager — 복수 품목 비교 원가분석 + 개선 제안
    {
        "tier": "large_corp",
        "career_level": "manager",
        "scenario_name": "수입원가 분석 — 대기업/과장 (CNC 선반)",
        "scenario_text": (
            "대한무역 경영기획팀 과장으로 근무 중이다. 이차장이 "
            "'독일에서 수입한 CNC 선반 건 원가분석 보고서 만들어줘. "
            "물품대금 $200,000 기준으로 관세, 운임, 보험, THC 등 "
            "전체 Landed Cost를 계산하고. 총 원가 대비 각 항목 비중도 "
            "분석해서 원가 절감 포인트가 있는지 제안까지 해줘.'라고 지시했다."
        ),
        "situation_from": "director",
        "time_pressure": False,
        "difficulty": 3,
        "version": "1.0",
        "industry": "기계",
        "task_specific_data": _LARGE_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _LARGE_ANSWER_KEYS,
        "events": [],
        "feedbacks": _LARGE_FEEDBACKS,
    },
]

# ============================================================
# 6. 데이터 플로우: 1개 (IM_ACCT_001 → IM_COST_001)
# ============================================================

DATA_FLOWS = [
    {
        "from_task_id": "IM_ACCT_001",
        "to_task_id": TASK_ID,
        "mapping_type": "reference",
        "field_mappings": {"total_landed_cost": "total_cost"},
        "description": "수입회계 Landed Cost를 원가분석 시 참조",
    },
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 IM_COST_001 관련 데이터 삭제 (idempotent) ──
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (11필드 x 3레벨)")

        # ── 6. 필드 매핑 삽입 (없음) ──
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
        print(f"\n  {TASK_ID}: "
              f"{len(FIELDS)}필드, "
              f"{len(SCENARIOS)}시나리오, "
              f"{len(GUIDE_TEXTS)}가이드, "
              f"{len(FIELD_MAPPINGS)}매핑, "
              f"1레이아웃, "
              f"{len(DATA_FLOWS)}플로우")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
