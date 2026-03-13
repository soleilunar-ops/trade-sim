"""T27: BONDED_001 시드 — 1 시나리오 + 24 가이드텍스트 + 0 매핑 + 8 필드 + 1 레이아웃.

보세화물 관리: ScenarioBar + FormPanel(100%) + FeedbackPanel.
보세구역 장치화물 현황 정리. 장치기간 관리 및 만료일 확인.
1종: NCS(사원) — CY 장치 후 통관 대기.
실행: docker-compose exec backend python -m scripts.seed_bonded_scenarios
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

TASK_ID = "BONDED_001"

# ============================================================
# 1. 가이드 텍스트: 8 필드 × 3 레벨 = 24개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # storage_location
    {"field_key": "storage_location", "guide_level": 3,
     "guide_text": "화물이 장치되어 있는 보세구역 유형을 선택하세요. CY(Container Yard)는 컨테이너 화물을 장치하는 야적장이고, CFS(Container Freight Station)는 소량 화물을 혼재·분류하는 창고입니다. '보세창고'는 별도 허가를 받은 민간 보세 장치 시설입니다. 수입신고 전 화물이 어디에 있는지 정확히 확인해야 반출 절차를 진행할 수 있습니다."},
    {"field_key": "storage_location", "guide_level": 2,
     "guide_text": "보세구역 유형. CY=컨테이너 야적장, CFS=혼재창고, 보세창고=민간시설. 반출 절차와 관련."},
    {"field_key": "storage_location", "guide_level": 1,
     "guide_text": "장치 장소 확인"},

    # arrival_date
    {"field_key": "arrival_date", "guide_level": 3,
     "guide_text": "화물이 보세구역에 반입된 날짜를 입력하세요. 반입일은 장치기간 계산의 기준이 됩니다. 관세법상 보세구역 장치기간은 반입일로부터 6개월이며, 이 기간을 초과하면 세관장이 매각할 수 있습니다. 선하증권(B/L)이나 입항 보고서 등에서 확인할 수 있습니다."},
    {"field_key": "arrival_date", "guide_level": 2,
     "guide_text": "보세구역 반입일. 장치기간(6개월) 산정 기준. 초과 시 매각 대상."},
    {"field_key": "arrival_date", "guide_level": 1,
     "guide_text": "반입일 확인"},

    # storage_period_days
    {"field_key": "storage_period_days", "guide_level": 3,
     "guide_text": "반입일부터 현재까지의 장치일수를 계산하여 입력하세요. 오늘 날짜에서 반입일을 빼면 됩니다. 장치기간이 길어질수록 체화료(demurrage) 발생 가능성이 높아지고, 6개월(약 180일)을 초과하면 매각 대상이 됩니다. 주기적으로 확인하여 초과되지 않도록 관리해야 합니다."},
    {"field_key": "storage_period_days", "guide_level": 2,
     "guide_text": "현재 장치일수 = 오늘 - 반입일. 6개월(180일) 초과 시 매각 가능."},
    {"field_key": "storage_period_days", "guide_level": 1,
     "guide_text": "장치일수 계산"},

    # expiry_date
    {"field_key": "expiry_date", "guide_level": 3,
     "guide_text": "장치기간 만료일을 입력하세요. 관세법 제157조에 따라 보세구역 장치기간은 반입일로부터 6개월입니다. 반입일에 6개월을 더한 날짜를 입력하면 됩니다. 만료일 전에 수입신고를 완료하고 반출해야 하며, 부득이한 경우 세관장에게 장치기간 연장 승인을 받아야 합니다."},
    {"field_key": "expiry_date", "guide_level": 2,
     "guide_text": "반입일 + 6개월. 만료 전 수입신고·반출 필요. 연장 시 세관장 승인."},
    {"field_key": "expiry_date", "guide_level": 1,
     "guide_text": "만료일 확인"},

    # demurrage_status
    {"field_key": "demurrage_status", "guide_level": 3,
     "guide_text": "체화료(demurrage) 발생 상태를 선택하세요. 체화료란 컨테이너 무료 장치기간(free time)을 초과하여 CY에 장치할 때 발생하는 추가 비용입니다. 보통 입항 후 며칠간은 무료이나, 이후부터 일별로 비용이 부과됩니다. '해당없음'은 무료기간 내, '발생'은 비용이 누적 중, '정산완료'는 이미 지급한 상태입니다."},
    {"field_key": "demurrage_status", "guide_level": 2,
     "guide_text": "체화료. 해당없음=무료기간 내, 발생=초과비용 누적 중, 정산완료=지급 완료."},
    {"field_key": "demurrage_status", "guide_level": 1,
     "guide_text": "체화료 상태"},

    # release_applied
    {"field_key": "release_applied", "guide_level": 3,
     "guide_text": "반출 신청 상태를 선택하세요. 수입신고 수리 후 보세구역에서 화물을 반출하려면 반출 신청이 필요합니다. '미신청'은 아직 수입신고 전이거나 반출 신청을 하지 않은 상태, '신청완료'는 신청은 했으나 아직 반출되지 않은 상태, '반출완료'는 이미 화물이 보세구역을 떠난 상태입니다. 장치기간 내에 반출을 완료해야 합니다."},
    {"field_key": "release_applied", "guide_level": 2,
     "guide_text": "반출 진행 상태. 미신청→신청완료→반출완료 순서. 장치기간 내 완료 필요."},
    {"field_key": "release_applied", "guide_level": 1,
     "guide_text": "반출 상태 확인"},

    # bonded_transport_no
    {"field_key": "bonded_transport_no", "guide_level": 3,
     "guide_text": "보세운송 신고번호를 입력하세요. 보세운송이란 수입신고 수리 전 화물을 다른 보세구역으로 이동하는 것입니다. 보세운송이 이루어진 경우 해당 신고번호를 입력하고, 보세운송 없이 현 보세구역에서 통관 예정이면 비워두세요. 보세운송 신고번호는 세관 시스템에서 확인할 수 있습니다."},
    {"field_key": "bonded_transport_no", "guide_level": 2,
     "guide_text": "보세운송 신고번호. 다른 보세구역 이동 시 필요. 미이동이면 공란."},
    {"field_key": "bonded_transport_no", "guide_level": 1,
     "guide_text": "보세운송 번호"},

    # remarks
    {"field_key": "remarks", "guide_level": 3,
     "guide_text": "보세화물 관리와 관련하여 특이사항이 있으면 입력하세요. 장치기간 연장 신청 여부, 검사 지정 여부, 손상 화물 여부, 선사 연락 사항 등을 기재합니다. 특이사항이 없으면 비워두셔도 됩니다."},
    {"field_key": "remarks", "guide_level": 2,
     "guide_text": "특이사항 메모. 연장 신청, 검사, 손상 등 참고사항."},
    {"field_key": "remarks", "guide_level": 1,
     "guide_text": "비고"},
]

# ============================================================
# 2. 필드 매핑: 없음 (참조문서 없음 — 내부 시스템 확인)
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 8개
# ============================================================

FIELDS = [
    # Section: location (장치 정보)
    {
        "field_key": "storage_location", "field_label": "장치 장소",
        "field_type": "select", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "location",
        "options": {"choices": ["CY", "CFS", "보세창고"]},
        "help_text": "화물이 장치되어 있는 보세구역 유형",
    },
    {
        "field_key": "arrival_date", "field_label": "반입일",
        "field_type": "date", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "location", "placeholder": "2026-02-28",
        "help_text": "화물이 보세구역에 반입된 날짜",
    },

    # Section: period (장치기간)
    {
        "field_key": "storage_period_days", "field_label": "장치일수 (일)",
        "field_type": "text", "field_order": 3, "is_required": False, "is_critical": False,
        "section": "period", "placeholder": "13",
        "help_text": "반입일부터 현재까지 경과 일수",
    },
    {
        "field_key": "expiry_date", "field_label": "장치기간 만료일",
        "field_type": "date", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "period", "placeholder": "2026-08-28",
        "help_text": "반입일로부터 6개월. 초과 시 매각 대상",
    },

    # Section: status (현황)
    {
        "field_key": "demurrage_status", "field_label": "체화료 상태",
        "field_type": "select", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "status",
        "options": {"choices": ["해당없음", "발생", "정산완료"]},
        "help_text": "체화료 발생 여부",
    },
    {
        "field_key": "release_applied", "field_label": "반출 신청 상태",
        "field_type": "select", "field_order": 6, "is_required": False, "is_critical": True,
        "section": "status",
        "options": {"choices": ["미신청", "신청완료", "반출완료"]},
        "help_text": "보세구역 반출 진행 상태",
    },

    # Section: transport (보세운송)
    {
        "field_key": "bonded_transport_no", "field_label": "보세운송 신고번호",
        "field_type": "text", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "transport", "placeholder": "",
        "help_text": "보세운송이 있는 경우 신고번호. 없으면 공란",
    },

    # Section: etc (기타)
    {
        "field_key": "remarks", "field_label": "비고",
        "field_type": "textarea", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "etc", "placeholder": "",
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
# 5. 시나리오 1종
# ============================================================

# ── Scenario 1: NCS / staff — 보세구역(CY) 장치 후 통관 대기 ──

_NCS_ANSWER_KEYS = {
    "storage_location": "CY",
    "arrival_date": "2026-02-28",
    "storage_period_days": "13",
    "expiry_date": "2026-08-28",
    "demurrage_status": "해당없음",
    "release_applied": "미신청",
    "bonded_transport_no": "",
    "remarks": "",
}

_NCS_TASK_DATA = {
    "port": "부산항",
    "storage_area": "CY (Container Yard)",
    "cargo_description": "수입 화물 (통관 대기)",
    "arrival_date": "2026-02-28",
    "storage_period_limit": "6개월",
    "current_status": "장치 중 (통관 대기)",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "장치기간 관리 잘 정리했어요. 만료일이랑 반출 상태까지 꼼꼼하게 확인해뒀네. 이대로 관리대장에 반영하면 되겠어.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "장치기간이 좀 다른 것 같은데? 6개월 초과되면 매각 대상이에요. 반입일 기준으로 다시 계산해봐.",
    },
    "major_error": {
        "from": "김과장",
        "text": "보세구역이 어딘지도 정확하게 확인해야 해요. CY인지 CFS인지에 따라 비용 구조도 다르고, 장치기간 만료일도 중요하니까 기본부터 다시 정리해봐.",
    },
}

SCENARIOS = [
    # NCS / staff — 보세구역(CY) 장치 후 통관 대기
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "보세화물 관리 — NCS/사원 (CY 장치)",
        "scenario_text": (
            "한양식품 수입팀에서 근무 중이다. 김과장이 "
            "'부산항 CY에 장치된 수입 화물 현황을 정리해줘. "
            "반입일이 2월 28일인데, 지금 장치기간이 며칠째인지, "
            "만료일은 언제인지 확인하고 기록해야 해. "
            "장치기간 관리가 중요한 게, 6개월 초과되면 세관에서 매각 대상으로 "
            "잡으니까 꼭 확인해. 반출 신청 상태도 같이 정리해두고.'라고 지시했다."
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
        # ── 1. 기존 BONDED_001 관련 데이터 삭제 (idempotent) ──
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
