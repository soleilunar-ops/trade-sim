"""T30: DEMURRAGE_001 시드 — 2 시나리오 + 24 가이드텍스트 + 0 매핑 + 8 필드 + 1 레이아웃.

Demurrage 관리: ScenarioBar + CalcPanel(40%) + FormPanel(60%) + FeedbackPanel.
Free Time 초과 시 Demurrage 계산 및 선사 감면 요청.
2종: NCS(사원) — Free Time 내 반출 성공, SME(사원) — 7일 초과 Demurrage 계산 + 감면 이메일.
실행: docker-compose exec backend python -m scripts.seed_demurrage_scenarios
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

TASK_ID = "DEMURRAGE_001"

# ============================================================
# 1. 가이드 텍스트: 8 필드 x 3 레벨 = 24개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # container_no
    {"field_key": "container_no", "guide_level": 3,
     "guide_text": "컨테이너 번호를 입력하세요. 컨테이너 번호는 알파벳 4자리(소유자 코드 3자리 + 장비구분 1자리) + 숫자 7자리로 구성됩니다. 예: HDMU-1234567. 선하증권(B/L)이나 입항 통지서에서 확인할 수 있으며, 선사별로 고유한 접두어를 사용합니다. 정확한 번호를 입력해야 Demurrage 청구서와 대조가 가능합니다."},
    {"field_key": "container_no", "guide_level": 2,
     "guide_text": "컨테이너 번호. 알파벳 4자리 + 숫자 7자리. B/L 또는 입항 통지서에서 확인."},
    {"field_key": "container_no", "guide_level": 1,
     "guide_text": "컨테이너 번호 확인"},

    # free_time_days
    {"field_key": "free_time_days", "guide_level": 3,
     "guide_text": "Free Time(무료 장치기간)을 일수로 입력하세요. Free Time이란 컨테이너가 CY에 도착한 후 추가 비용 없이 장치할 수 있는 기간입니다. 보통 선사마다 3~7일 정도이며, 선사 계약 조건이나 Tariff에 명시되어 있습니다. Free Time을 초과하면 초과일수만큼 Demurrage(체화료)가 부과됩니다."},
    {"field_key": "free_time_days", "guide_level": 2,
     "guide_text": "무료 장치기간(Free Time). 선사 Tariff에 명시. 보통 3~7일. 초과 시 Demurrage 발생."},
    {"field_key": "free_time_days", "guide_level": 1,
     "guide_text": "Free Time 일수"},

    # arrival_date
    {"field_key": "arrival_date", "guide_level": 3,
     "guide_text": "컨테이너가 항구 CY에 도착(입항)한 날짜를 입력하세요. 입항일은 Demurrage 계산의 기준일이 됩니다. 입항일부터 Free Time이 시작되며, Free Time 종료 후부터 Demurrage가 일별로 발생합니다. B/L이나 선사의 입항 통지서에서 확인할 수 있습니다."},
    {"field_key": "arrival_date", "guide_level": 2,
     "guide_text": "컨테이너 입항일. Demurrage 계산 기준일. Free Time이 이 날부터 시작됨."},
    {"field_key": "arrival_date", "guide_level": 1,
     "guide_text": "입항일 확인"},

    # pickup_date
    {"field_key": "pickup_date", "guide_level": 3,
     "guide_text": "컨테이너를 CY에서 반출(픽업)한 날짜 또는 반출 예정일을 입력하세요. 반출일은 Demurrage 계산의 종료일이 됩니다. 실제 장치일수는 반출일에서 입항일을 빼서 계산합니다. 반출이 늦어질수록 Demurrage가 증가하므로, 가능한 빨리 통관과 반출을 완료하는 것이 비용 절감의 핵심입니다."},
    {"field_key": "pickup_date", "guide_level": 2,
     "guide_text": "반출(예정)일. 장치일수 = 반출일 - 입항일. 반출이 늦을수록 Demurrage 증가."},
    {"field_key": "pickup_date", "guide_level": 1,
     "guide_text": "반출일 확인"},

    # actual_days
    {"field_key": "actual_days", "guide_level": 3,
     "guide_text": "실제 장치일수를 계산하여 입력하세요. 반출일에서 입항일을 빼면 됩니다. 예를 들어 3월 5일 입항, 3월 17일 반출이면 17-5=12일입니다. 이 일수가 Free Time보다 크면 초과일수가 발생하여 Demurrage가 부과됩니다. 날짜 계산 시 입항일 당일은 포함하지 않고 익일부터 카운트합니다."},
    {"field_key": "actual_days", "guide_level": 2,
     "guide_text": "실제 장치일수 = 반출일 - 입항일. Free Time 초과 여부 판단 기준."},
    {"field_key": "actual_days", "guide_level": 1,
     "guide_text": "장치일수 계산"},

    # over_days
    {"field_key": "over_days", "guide_level": 3,
     "guide_text": "Free Time 초과일수를 계산하여 입력하세요. 실제 장치일수에서 Free Time을 빼면 됩니다. 결과가 0 이하이면 Free Time 내에 반출한 것이므로 초과일수는 0입니다. 초과일수가 양수이면 해당 일수만큼 Demurrage가 발생합니다. 예: 실제 12일 - Free Time 5일 = 초과 7일."},
    {"field_key": "over_days", "guide_level": 2,
     "guide_text": "초과일수 = 실제 장치일수 - Free Time. 0 이하면 Demurrage 없음."},
    {"field_key": "over_days", "guide_level": 1,
     "guide_text": "초과일수 계산"},

    # demurrage_amount
    {"field_key": "demurrage_amount", "guide_level": 3,
     "guide_text": "Demurrage 금액을 계산하여 입력하세요. 선사마다 요율표(Tariff)가 있으며 초과일수 구간별로 다른 요율이 적용됩니다. 예를 들어 1~3일은 $50/일, 4~7일은 $100/일, 8일 이상은 $150/일인 경우, 초과 7일이면 3일x$50 + 4일x$100 = $150 + $400 = $550입니다. 초과일수가 0이면 Demurrage도 $0입니다."},
    {"field_key": "demurrage_amount", "guide_level": 2,
     "guide_text": "요율표 구간별 계산. 초과일수를 구간별로 나눠 각 요율을 곱한 후 합산. 초과 0일이면 $0."},
    {"field_key": "demurrage_amount", "guide_level": 1,
     "guide_text": "Demurrage 금액 계산"},

    # email_to_carrier
    {"field_key": "email_to_carrier", "guide_level": 3,
     "guide_text": "선사에 Demurrage 감면을 요청하는 이메일을 작성하세요. 감면 요청 시에는 불가항력 사유(태풍, 항만 파업, 세관 검사 지연 등)를 구체적으로 설명하고, 관련 증빙 자료를 첨부하겠다는 내용을 포함합니다. 요청 대상 컨테이너 번호, 입항일, 초과일수, 발생 금액을 명시하고, 감면 또는 면제를 정중하게 요청합니다."},
    {"field_key": "email_to_carrier", "guide_level": 2,
     "guide_text": "감면 요청 이메일. 불가항력 사유 + 컨테이너 정보 + 초과 내역 명시. 증빙 첨부 언급."},
    {"field_key": "email_to_carrier", "guide_level": 1,
     "guide_text": "감면 요청 이메일 작성"},
]

# ============================================================
# 2. 필드 매핑: 없음 (참조문서 없음)
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 8개
# ============================================================

FIELDS = [
    # Section: container (컨테이너 정보)
    {
        "field_key": "container_no", "field_label": "컨테이너 번호",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "container", "placeholder": "HDMU-1234567",
        "help_text": "컨테이너 번호 (알파벳 4자리 + 숫자 7자리)",
    },
    {
        "field_key": "free_time_days", "field_label": "Free Time (일)",
        "field_type": "number", "field_order": 2, "is_required": False, "is_critical": False,
        "section": "container", "placeholder": "5",
        "help_text": "선사가 허용하는 무료 장치기간 (일)",
    },
    {
        "field_key": "arrival_date", "field_label": "입항일",
        "field_type": "date", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "container", "placeholder": "2026-03-10",
        "help_text": "컨테이너 CY 도착(입항) 날짜",
    },

    # Section: period (기간 계산)
    {
        "field_key": "pickup_date", "field_label": "반출일",
        "field_type": "date", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "period", "placeholder": "2026-03-14",
        "help_text": "컨테이너 반출(예정) 날짜",
    },
    {
        "field_key": "actual_days", "field_label": "실제 장치일수 (일)",
        "field_type": "number", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "period", "placeholder": "4",
        "help_text": "반출일 - 입항일 (일수)",
    },
    {
        "field_key": "over_days", "field_label": "Free Time 초과일수 (일)",
        "field_type": "number", "field_order": 6, "is_required": False, "is_critical": False,
        "section": "period", "placeholder": "0",
        "help_text": "실제 장치일수 - Free Time. 0 이하이면 0",
    },

    # Section: cost (비용)
    {
        "field_key": "demurrage_amount", "field_label": "Demurrage 금액 ($)",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": True,
        "section": "cost", "placeholder": "0",
        "help_text": "초과일수 x 구간별 요율로 계산한 Demurrage 총액",
    },
    {
        "field_key": "email_to_carrier", "field_label": "선사 감면 요청 이메일",
        "field_type": "textarea", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "cost", "placeholder": "",
        "help_text": "Demurrage 감면 요청 이메일 (해당 시 작성)",
    },
]

# ============================================================
# 4. 레이아웃
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "left": {"panel": "CalcPanel", "width": "40%"},
    "center": {"panel": "FormPanel", "width": "60%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "FormPanel"},
        {"name": "계산", "panel": "CalcPanel"},
    ],
    "default_tab": "작성",
}

PANEL_CONFIG = {
    "calc_type": "demurrage",
}

# ============================================================
# 5. 시나리오 2종
# ============================================================

# ── Scenario 1: NCS / staff — Free Time 내 반출 성공 (Demurrage $0) ──

_NCS_ANSWER_KEYS = {
    "container_no": "HDMU-1234567",
    "free_time_days": "5",
    "arrival_date": "2026-03-10",
    "pickup_date": "2026-03-14",
    "actual_days": "4",
    "over_days": "0",
    "demurrage_amount": "0",
    "email_to_carrier": "",
}

_NCS_TASK_DATA = {
    "calc_type": "demurrage",
    "calc_config": {
        "free_days": 5,
        "rates": [
            {"from": 1, "to": 3, "rate": 50},
            {"from": 4, "to": 7, "rate": 100},
            {"from": 8, "to": 999, "rate": 150},
        ],
    },
    "port": "부산항",
    "shipping_line": "현대상선",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "Free Time 내에 반출했으니 Demurrage 없어요. 타이밍 잘 맞췄네. 다음에도 이렇게 빨리 처리하면 돼.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "실제 장치일수를 다시 계산해봐. 도착일부터 반출일까지 맞는지 확인해.",
    },
    "major_error": {
        "from": "김과장",
        "text": "Free Time이 며칠인지, 반출일이 맞는지 기본부터 확인해야 해.",
    },
}

# ── Scenario 2: SME / staff — 7일 초과, Demurrage $550 + 감면 요청 이메일 ──

_SME_ANSWER_KEYS = {
    "container_no": "EGLV-9876543",
    "free_time_days": "5",
    "arrival_date": "2026-03-05",
    "pickup_date": "2026-03-17",
    "actual_days": "12",
    "over_days": "7",
    "demurrage_amount": "550",
    "email_to_carrier": "",
}

_SME_TASK_DATA = {
    "calc_type": "demurrage",
    "calc_config": {
        "free_days": 5,
        "rates": [
            {"from": 1, "to": 3, "rate": 50},
            {"from": 4, "to": 7, "rate": 100},
            {"from": 8, "to": 999, "rate": 150},
        ],
    },
    "port": "인천항",
    "shipping_line": "에버그린",
}

_SME_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "Demurrage 계산 정확하고, 선사한테 감면 요청도 잘 쓰셨네요. 태풍 같은 불가항력이면 감면 받을 수 있으니 꼭 시도해봐.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "계산이 좀 틀린 것 같아. 3일까지는 $50, 4~7일은 $100이니까 다시 계산해봐.",
    },
    "major_error": {
        "from": "박대표",
        "text": "Free Time이랑 초과일수 계산부터 틀리면 Demurrage가 완전히 달라져. 기본 요율 확인하고 다시 해봐.",
    },
}

SCENARIOS = [
    # NCS / staff — Free Time 내 반출 성공 (Demurrage $0)
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "Demurrage 관리 — NCS/사원 (Free Time 내 반출)",
        "scenario_text": (
            "한양식품 수입팀에서 근무 중이다. 김과장이 "
            "'부산항 CY에 있는 컨테이너 HDMU-1234567 건, "
            "3월 10일에 입항했는데 Free Time이 5일이야. "
            "14일에 반출하면 Demurrage가 나오는지 확인해봐. "
            "Free Time 내면 비용 없고, 초과하면 일별 요율대로 계산해야 하거든."
            "'이라고 지시했다."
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
    # SME / staff — 7일 초과, Demurrage $550 + 감면 요청 이메일
    {
        "tier": "sme",
        "career_level": "staff",
        "scenario_name": "Demurrage 관리 — SME/사원 (초과 + 감면 요청)",
        "scenario_text": (
            "세진전자 무역팀 신입사원이다. 박대표가 "
            "'인천항 컨테이너 EGLV-9876543 건이 좀 늦어지고 있어. "
            "3월 5일에 입항했는데 17일에나 반출할 수 있을 것 같아. "
            "Free Time 5일 초과분에 대해 Demurrage 얼마나 나오는지 계산해줘. "
            "그리고 에버그린 선사한테 감면 요청 이메일도 작성해봐. "
            "태풍 때문에 통관이 늦어진 거니까 사유를 잘 설명해서."
            "'라고 말했다."
        ),
        "situation_from": "ceo",
        "time_pressure": False,
        "difficulty": 2,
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
        # ── 1. 기존 DEMURRAGE_001 관련 데이터 삭제 (idempotent) ──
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (8필드 x 3레벨)")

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
