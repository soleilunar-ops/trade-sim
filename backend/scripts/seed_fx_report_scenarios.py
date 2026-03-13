"""T36: FX_REPORT_001 시드 — 1 시나리오 + 30 가이드텍스트 + 0 매핑 + 10 필드 + 1 레이아웃.

외국환거래 신고: ScenarioBar + FormPanel(100%) + FeedbackPanel.
$50,000 이상 외국환 지급 신고서 작성.
1종: NCS(사원) — 수입대금 $50,000 지급 신고.
실행: docker-compose exec backend python -m scripts.seed_fx_report_scenarios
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

TASK_ID = "FX_REPORT_001"

# ============================================================
# 1. 가이드 텍스트: 10 필드 × 3 레벨 = 30개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # report_type
    {"field_key": "report_type", "guide_level": 3,
     "guide_text": "외국환거래 신고서의 유형을 선택하세요. '지급'은 국내에서 해외로 외화를 송금(지급)할 때 사용하고, '수령'은 해외로부터 외화를 수취할 때 사용합니다. 수입대금을 해외 수출자에게 송금하는 경우 '지급'을 선택합니다. 외국환거래법에 따라 일정 금액 이상의 외화 지급·수령 시 한국은행 또는 외국환은행에 신고해야 합니다."},
    {"field_key": "report_type", "guide_level": 2,
     "guide_text": "지급=해외 송금, 수령=해외 수취. 수입대금 송금이면 '지급'. 외국환거래법상 신고 의무."},
    {"field_key": "report_type", "guide_level": 1,
     "guide_text": "지급/수령 구분"},

    # transaction_type
    {"field_key": "transaction_type", "guide_level": 3,
     "guide_text": "거래 유형을 선택하세요. '수출대금'은 수출 후 대금을 수취하는 거래, '수입대금'은 수입 물품 대금을 지급하는 거래입니다. '서비스대금'은 용역·기술료 등 서비스 관련 지급/수취이고, '투자'는 해외직접투자·증권투자 등을 말합니다. 거래 유형에 따라 한국은행 목적코드가 달라지므로 정확하게 선택해야 합니다."},
    {"field_key": "transaction_type", "guide_level": 2,
     "guide_text": "수출대금/수입대금/서비스대금/투자 중 선택. 목적코드와 연동되므로 정확히 구분."},
    {"field_key": "transaction_type", "guide_level": 1,
     "guide_text": "거래 유형 선택"},

    # counterparty_name
    {"field_key": "counterparty_name", "guide_level": 3,
     "guide_text": "거래 상대방의 회사명(또는 개인명)을 정확하게 입력하세요. 영문 공식 명칭을 사용하며, 계약서나 인보이스에 기재된 이름과 일치해야 합니다. 예를 들어 'Vietnam Seafood Co., Ltd.'처럼 법인 유형(Co., Ltd. / Inc. / Corp.)까지 포함하여 기재합니다. 상대방 정보가 부정확하면 신고가 반려될 수 있습니다."},
    {"field_key": "counterparty_name", "guide_level": 2,
     "guide_text": "거래 상대방 공식 명칭. 계약서·인보이스와 일치하도록. 법인 유형까지 포함."},
    {"field_key": "counterparty_name", "guide_level": 1,
     "guide_text": "상대방 회사명"},

    # counterparty_country
    {"field_key": "counterparty_country", "guide_level": 3,
     "guide_text": "거래 상대방이 소재한 국가를 입력하세요. 한글로 작성합니다(예: 베트남, 미국, 일본). 외국환거래 신고 시 상대국 정보는 필수이며, 이를 통해 국가별 외환 규제 적용 여부를 확인합니다. UN 제재 대상국 등 특정 국가와의 거래는 추가 허가가 필요할 수 있습니다."},
    {"field_key": "counterparty_country", "guide_level": 2,
     "guide_text": "상대방 소재국. 한글 입력. 국가별 외환 규제·제재 확인용."},
    {"field_key": "counterparty_country", "guide_level": 1,
     "guide_text": "상대국 입력"},

    # amount
    {"field_key": "amount", "guide_level": 3,
     "guide_text": "거래 금액을 숫자로 입력하세요. 통화 단위 기호 없이 순수 숫자만 입력합니다(예: 50000). 외국환거래법상 건당 미화 $50,000 이상의 지급·수령은 외국환은행을 통해 신고해야 합니다. 분할 송금으로 신고 의무를 회피하는 것은 불법이므로, 계약 총액 기준으로 판단해야 합니다."},
    {"field_key": "amount", "guide_level": 2,
     "guide_text": "거래 금액 (숫자만). $50,000 이상 시 외국환 신고 의무. 분할 회피 불가."},
    {"field_key": "amount", "guide_level": 1,
     "guide_text": "금액 입력"},

    # currency
    {"field_key": "currency", "guide_level": 3,
     "guide_text": "거래에 사용되는 통화를 선택하세요. USD(미국 달러), EUR(유로), JPY(일본 엔), CNY(중국 위안) 중에서 선택합니다. 외국환 신고 시 통화 코드는 ISO 4217 국제 표준을 따르며, 신고 금액 기준은 미화(USD) 환산 기준입니다. 다른 통화로 거래하더라도 $50,000 상당액 이상이면 신고 대상입니다."},
    {"field_key": "currency", "guide_level": 2,
     "guide_text": "거래 통화 선택. ISO 4217 코드. 신고 기준은 USD 환산."},
    {"field_key": "currency", "guide_level": 1,
     "guide_text": "통화 선택"},

    # transaction_date
    {"field_key": "transaction_date", "guide_level": 3,
     "guide_text": "실제 외국환 거래(송금/수취)가 이루어지는 날짜를 입력하세요. 거래일은 외국환 신고 기한 산정의 기준이 됩니다. 외국환거래법상 지급의 경우 거래일로부터 5영업일 이내에 신고해야 합니다. 영업일은 은행 영업일 기준이며, 공휴일과 주말은 제외합니다. 날짜 형식은 YYYY-MM-DD입니다."},
    {"field_key": "transaction_date", "guide_level": 2,
     "guide_text": "거래(송금) 예정일. 신고기한(5영업일) 기산점. YYYY-MM-DD 형식."},
    {"field_key": "transaction_date", "guide_level": 1,
     "guide_text": "거래일 확인"},

    # purpose_code
    {"field_key": "purpose_code", "guide_level": 3,
     "guide_text": "한국은행 외환전산망에서 사용하는 목적코드를 입력하세요. 목적코드는 거래의 성격을 분류하는 3자리 숫자입니다. 주요 코드: 311(수출대금 수취), 331(수입대금 지급), 411(운임), 511(용역·기술료), 611(해외직접투자). 수입대금 지급의 경우 331을 입력합니다. 잘못된 목적코드는 외환 통계 오류의 원인이 되며 시정 요구를 받을 수 있습니다."},
    {"field_key": "purpose_code", "guide_level": 2,
     "guide_text": "한국은행 3자리 목적코드. 311=수출수취, 331=수입지급, 511=용역. 수입대금이면 331."},
    {"field_key": "purpose_code", "guide_level": 1,
     "guide_text": "목적코드 입력"},

    # bank_name
    {"field_key": "bank_name", "guide_level": 3,
     "guide_text": "외국환 거래를 중개하는 은행(외국환은행)의 이름을 입력하세요. 외국환거래법상 외국환 지급·수령은 외국환은행을 통해야 합니다. 주요 외국환은행으로는 KEB하나은행, 우리은행, 국민은행, 신한은행, 기업은행 등이 있습니다. 거래 은행이 정해져 있으면 해당 은행명을 입력합니다."},
    {"field_key": "bank_name", "guide_level": 2,
     "guide_text": "외국환은행명. 외환 거래는 반드시 외국환은행 경유. 거래 은행 입력."},
    {"field_key": "bank_name", "guide_level": 1,
     "guide_text": "은행명 입력"},

    # report_deadline
    {"field_key": "report_deadline", "guide_level": 3,
     "guide_text": "외국환거래 신고 기한을 입력하세요. 외국환거래법상 지급 신고는 거래일로부터 5영업일 이내에 완료해야 합니다. 영업일은 은행 영업일 기준(토·일·공휴일 제외)으로 산정합니다. 기한 내 미신고 시 과태료가 부과될 수 있으며, 고의적 미신고는 외국환거래법 위반으로 처벌 대상입니다. 날짜 형식은 YYYY-MM-DD입니다."},
    {"field_key": "report_deadline", "guide_level": 2,
     "guide_text": "신고기한. 거래일 + 5영업일(은행 영업일 기준). 미신고 시 과태료."},
    {"field_key": "report_deadline", "guide_level": 1,
     "guide_text": "신고기한 확인"},
]

# ============================================================
# 2. 필드 매핑: 없음 (참조문서 없음)
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 10개
# ============================================================

FIELDS = [
    # Section: report (신고 기본)
    {
        "field_key": "report_type", "field_label": "신고 유형",
        "field_type": "select", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "report",
        "options": {"choices": ["지급", "수령"]},
        "help_text": "외국환 지급 또는 수령 구분",
    },
    {
        "field_key": "transaction_type", "field_label": "거래 유형",
        "field_type": "select", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "report",
        "options": {"choices": ["수출대금", "수입대금", "서비스대금", "투자"]},
        "help_text": "거래의 성격에 따른 분류",
    },
    {
        "field_key": "counterparty_name", "field_label": "거래 상대방",
        "field_type": "text", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "report", "placeholder": "Vietnam Seafood Co., Ltd.",
        "help_text": "거래 상대방 회사명 (영문 공식 명칭)",
    },
    {
        "field_key": "counterparty_country", "field_label": "상대국",
        "field_type": "text", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "report", "placeholder": "베트남",
        "help_text": "거래 상대방 소재 국가",
    },

    # Section: amount (금액)
    {
        "field_key": "amount", "field_label": "거래 금액",
        "field_type": "number", "field_order": 5, "is_required": False, "is_critical": True,
        "section": "amount", "placeholder": "50000",
        "help_text": "외국환 거래 금액 (숫자만 입력)",
    },
    {
        "field_key": "currency", "field_label": "통화",
        "field_type": "select", "field_order": 6, "is_required": False, "is_critical": True,
        "section": "amount",
        "options": {"choices": ["USD", "EUR", "JPY", "CNY"]},
        "help_text": "거래 통화 (ISO 4217)",
    },
    {
        "field_key": "transaction_date", "field_label": "거래일",
        "field_type": "date", "field_order": 7, "is_required": False, "is_critical": True,
        "section": "amount", "placeholder": "2026-03-20",
        "help_text": "실제 송금/수취 예정일",
    },

    # Section: bank (은행·신고)
    {
        "field_key": "purpose_code", "field_label": "목적코드",
        "field_type": "text", "field_order": 8, "is_required": False, "is_critical": True,
        "section": "bank", "placeholder": "331",
        "help_text": "한국은행 외환전산망 3자리 목적코드",
    },
    {
        "field_key": "bank_name", "field_label": "거래 은행",
        "field_type": "text", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "bank", "placeholder": "KEB하나은행",
        "help_text": "외국환 거래를 중개하는 외국환은행",
    },
    {
        "field_key": "report_deadline", "field_label": "신고 기한",
        "field_type": "date", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "bank", "placeholder": "2026-03-25",
        "help_text": "거래일로부터 5영업일 이내",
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
# 5. 시나리오 1종
# ============================================================

# ── Scenario 1: NCS / staff — $50,000 이상 외국환 지급 신고서 작성 ──

_NCS_ANSWER_KEYS = {
    "report_type": "지급",
    "transaction_type": "수입대금",
    "counterparty_name": "Vietnam Seafood Co., Ltd.",
    "counterparty_country": "베트남",
    "amount": "50000",
    "currency": "USD",
    "transaction_date": "2026-03-20",
    "purpose_code": "331",
    "bank_name": "KEB하나은행",
    "report_deadline": "2026-03-25",
}

_NCS_TASK_DATA = {
    "threshold": "USD 50,000",
    "regulation": "외국환거래법",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "외환신고서 양식 정확하게 작성했어요. 목적코드 331(수입대금)도 맞고, 신고기한 내 제출하면 돼.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "목적코드를 다시 확인해봐. 수입대금 지급이면 331이야. 거래일로부터 5영업일 내 신고해야 해.",
    },
    "major_error": {
        "from": "김과장",
        "text": "외환신고서 기본 항목이 빠져 있어. 거래 유형, 상대방, 금액, 통화 전부 기재해야 해.",
    },
}

SCENARIOS = [
    # NCS / staff — $50,000 이상 외국환 지급 신고서 작성
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "외국환거래 신고 — NCS/사원 (수입대금 지급)",
        "scenario_text": (
            "한양식품 수입팀에서 근무 중이다. 김과장이 "
            "'베트남 수출자한테 수입대금 $50,000 송금해야 하는데, "
            "$50,000 이상이면 외국환거래 신고를 해야 해. "
            "지급 신고서 작성해줘. 거래일은 3월 20일이고 "
            "KEB하나은행 통해서 송금할 거야. "
            "목적코드는 수입대금 지급이니까 331 넣으면 돼. "
            "신고기한은 거래일로부터 5영업일이야.'라고 지시했다."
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
]

# ============================================================
# 6. 데이터 플로우 없음 (독립 문서)
# ============================================================


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 FX_REPORT_001 관련 데이터 삭제 (idempotent) ──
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
