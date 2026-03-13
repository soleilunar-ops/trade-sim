"""T28: CARGO_TRACK_001 시드 — 2 시나리오 + 30 가이드텍스트 + 3 매핑 + 10 필드 + 1 레이아웃.

화물 추적 + 이슈: ScenarioBar + DocViewerPanel(ARRIVAL_NOTICE) + FormPanel + EmailEditorPanel + FeedbackPanel.
화물 추적 현황 정리 및 지연/사고 대응.
2종: NCS(사원) — 정상 도착 / SME(사원) — 태풍 지연+포워더 이메일.
실행: docker-compose exec backend python -m scripts.seed_cargo_track_scenarios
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

TASK_ID = "CARGO_TRACK_001"

# ============================================================
# 1. 가이드 텍스트: 10 필드 × 3 레벨 = 30개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # bl_no
    {"field_key": "bl_no", "guide_level": 3,
     "guide_text": "선하증권(B/L) 번호를 입력하세요. B/L 번호는 화물 추적의 핵심 식별자입니다. 도착통지서(Arrival Notice)에 기재된 B/L No.를 정확히 확인하세요. 선사 홈페이지에서 이 번호로 실시간 추적이 가능합니다. 알파벳 4자리(선사코드) + 숫자 10자리 형식이 일반적입니다."},
    {"field_key": "bl_no", "guide_level": 2,
     "guide_text": "B/L 번호. 도착통지서에서 확인. 선사코드 4자리 + 숫자 10자리."},
    {"field_key": "bl_no", "guide_level": 1,
     "guide_text": "B/L 번호 확인"},

    # vessel_name
    {"field_key": "vessel_name", "guide_level": 3,
     "guide_text": "화물을 운송하는 선박명을 입력하세요. 도착통지서에 기재된 선명(Vessel Name)을 영문 대문자로 정확히 입력합니다. 선명이 정확해야 입항 일정 조회와 화물 추적이 가능합니다. 피더선(feeder vessel)으로 환적된 경우 최종 운송 선박명을 기재합니다."},
    {"field_key": "vessel_name", "guide_level": 2,
     "guide_text": "선박명. 도착통지서의 Vessel Name 참조. 영문 대문자로 입력."},
    {"field_key": "vessel_name", "guide_level": 1,
     "guide_text": "선명 확인"},

    # etd
    {"field_key": "etd", "guide_level": 3,
     "guide_text": "출항예정일(ETD: Estimated Time of Departure)을 입력하세요. 적출항에서 선박이 출발한 날짜입니다. 선적 완료 후 실제 출항일을 기준으로 입력합니다. ETD와 ETA의 차이가 항해 소요 기간이 됩니다. 도착통지서나 선사 추적 시스템에서 확인할 수 있습니다."},
    {"field_key": "etd", "guide_level": 2,
     "guide_text": "출항예정일. 적출항 출발일. 항해 기간 = ETA - ETD."},
    {"field_key": "etd", "guide_level": 1,
     "guide_text": "출항일 확인"},

    # eta
    {"field_key": "eta", "guide_level": 3,
     "guide_text": "도착예정일(ETA: Estimated Time of Arrival)을 입력하세요. 양륙항에 선박이 도착하는 예정 날짜입니다. 도착통지서에 기재된 ETA를 확인하세요. 기상 상황이나 항만 사정에 따라 변동될 수 있으므로, 입항 전 선사에 최신 ETA를 재확인하는 것이 좋습니다."},
    {"field_key": "eta", "guide_level": 2,
     "guide_text": "도착예정일. 도착통지서 ETA 확인. 기상에 따라 변동 가능."},
    {"field_key": "eta", "guide_level": 1,
     "guide_text": "도착일 확인"},

    # current_status
    {"field_key": "current_status", "guide_level": 3,
     "guide_text": "현재 화물의 운송 상태를 선택하세요. '선적완료'는 적출항에서 컨테이너가 본선에 적재된 상태, '항해중'은 목적항으로 운항 중인 상태, '중간기항'은 환적항에 기항 중인 상태, '입항'은 양륙항에 도착한 상태, '하역중'은 본선에서 컨테이너를 내리는 중인 상태, '하역완료'는 CY에 장치된 상태입니다."},
    {"field_key": "current_status", "guide_level": 2,
     "guide_text": "화물 상태. 선적완료→항해중→중간기항→입항→하역중→하역완료 순서."},
    {"field_key": "current_status", "guide_level": 1,
     "guide_text": "현재 상태 선택"},

    # delay_reason
    {"field_key": "delay_reason", "guide_level": 3,
     "guide_text": "화물 운송 지연 사유를 입력하세요. 기상악화(태풍, 안개), 항만 혼잡(체선), 선박 기관 고장, 환적항 지연, 노동쟁의(파업) 등 구체적인 사유를 기재합니다. 지연이 없으면 비워두세요. 지연 사유는 D/O 교환 및 Demurrage 협상 시 근거 자료로 활용됩니다."},
    {"field_key": "delay_reason", "guide_level": 2,
     "guide_text": "지연 사유. 기상악화/항만혼잡/기관고장 등 구체적으로. 없으면 공란."},
    {"field_key": "delay_reason", "guide_level": 1,
     "guide_text": "지연 사유"},

    # delay_days
    {"field_key": "delay_days", "guide_level": 3,
     "guide_text": "지연 일수를 숫자로 입력하세요. 원래 ETA 대비 실제 지연된 일수를 기재합니다. 지연이 없으면 0을 입력합니다. 지연 일수에 따라 Demurrage(체선료) 발생 여부가 결정되므로 정확한 기록이 중요합니다. 포워더나 선사 추적 시스템에서 확인할 수 있습니다."},
    {"field_key": "delay_days", "guide_level": 2,
     "guide_text": "지연 일수. 원래 ETA 대비 지연일. 없으면 0."},
    {"field_key": "delay_days", "guide_level": 1,
     "guide_text": "지연일 입력"},

    # cargo_condition
    {"field_key": "cargo_condition", "guide_level": 3,
     "guide_text": "화물의 현재 상태를 선택하세요. '양호'는 외관상 이상이 없는 정상 상태, '경미손상'은 포장 약간 파손이나 경미한 습기 등 소규모 손상, '심각손상'은 컨테이너 파손, 침수, 화물 변형 등 보험 청구가 필요한 수준의 손상입니다. 하역 시 CLP(컨테이너 내품 목록)와 대조하여 확인합니다."},
    {"field_key": "cargo_condition", "guide_level": 2,
     "guide_text": "화물 상태. 양호/경미손상/심각손상. 하역 시 CLP 대조 확인."},
    {"field_key": "cargo_condition", "guide_level": 1,
     "guide_text": "화물 상태 확인"},

    # action_taken
    {"field_key": "action_taken", "guide_level": 3,
     "guide_text": "화물 추적 결과에 따라 취한 조치를 입력하세요. 정상 도착이면 'D/O 교환 준비' 등 다음 단계를 기재하고, 지연이나 손상이 있으면 포워더 연락, 보험사 통보, 바이어/셀러 통지 등 취한 조치를 구체적으로 기재합니다. 특별한 조치가 없으면 비워두세요."},
    {"field_key": "action_taken", "guide_level": 2,
     "guide_text": "취한 조치. 정상이면 다음 단계, 이상 시 연락/통보 사항 기재."},
    {"field_key": "action_taken", "guide_level": 1,
     "guide_text": "조치 사항"},

    # email_to_forwarder
    {"field_key": "email_to_forwarder", "guide_level": 3,
     "guide_text": "포워더(운송주선업자)에게 보낼 이메일을 작성하세요. 지연이나 이상 발생 시 포워더에게 현황 확인 및 대응을 요청하는 이메일입니다. B/L 번호, 선명, 현재 상황, 요청 사항(새 ETA 확인, 화물 상태 확인 등)을 포함해서 작성합니다. 정상 도착이면 비워두세요."},
    {"field_key": "email_to_forwarder", "guide_level": 2,
     "guide_text": "포워더 이메일. B/L번호, 선명, 상황, 요청사항 포함. 정상이면 공란."},
    {"field_key": "email_to_forwarder", "guide_level": 1,
     "guide_text": "포워더 이메일"},
]

# ============================================================
# 2. 필드 매핑: DocViewerPanel(ARRIVAL_NOTICE) → FormPanel 하이라이트
# ============================================================

FIELD_MAPPINGS = [
    {
        "field_key": "bl_no",
        "source_doc": "ARRIVAL_NOTICE",
        "source_field": "bl_no",
        "highlight_color": "yellow",
    },
    {
        "field_key": "vessel_name",
        "source_doc": "ARRIVAL_NOTICE",
        "source_field": "vessel_name",
        "highlight_color": "blue",
    },
    {
        "field_key": "eta",
        "source_doc": "ARRIVAL_NOTICE",
        "source_field": "eta",
        "highlight_color": "green",
    },
]

# ============================================================
# 3. 태스크 필드: 10개
# ============================================================

FIELDS = [
    # Section: tracking (화물 추적)
    {
        "field_key": "bl_no", "field_label": "B/L 번호",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "tracking", "placeholder": "HDMU1234567890",
        "help_text": "선하증권 번호. 화물 추적의 핵심 식별자",
    },
    {
        "field_key": "vessel_name", "field_label": "선명 (Vessel Name)",
        "field_type": "text", "field_order": 2, "is_required": False, "is_critical": False,
        "section": "tracking", "placeholder": "HYUNDAI BRAVE",
        "help_text": "화물 운송 선박명",
    },
    {
        "field_key": "etd", "field_label": "출항예정일 (ETD)",
        "field_type": "date", "field_order": 3, "is_required": False, "is_critical": False,
        "section": "tracking", "placeholder": "2026-02-25",
        "help_text": "적출항 출발 날짜",
    },
    {
        "field_key": "eta", "field_label": "도착예정일 (ETA)",
        "field_type": "date", "field_order": 4, "is_required": False, "is_critical": False,
        "section": "tracking", "placeholder": "2026-03-10",
        "help_text": "양륙항 도착 예정 날짜",
    },
    {
        "field_key": "current_status", "field_label": "현재 상태",
        "field_type": "select", "field_order": 5, "is_required": False, "is_critical": True,
        "section": "tracking",
        "options": {"choices": ["선적완료", "항해중", "중간기항", "입항", "하역중", "하역완료"]},
        "help_text": "화물의 현재 운송 상태",
    },

    # Section: issue (이슈)
    {
        "field_key": "delay_reason", "field_label": "지연 사유",
        "field_type": "text", "field_order": 6, "is_required": False, "is_critical": False,
        "section": "issue", "placeholder": "",
        "help_text": "운송 지연 사유. 없으면 공란",
    },
    {
        "field_key": "delay_days", "field_label": "지연 일수",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "issue", "placeholder": "0",
        "help_text": "원래 ETA 대비 지연된 일수",
    },
    {
        "field_key": "cargo_condition", "field_label": "화물 상태",
        "field_type": "select", "field_order": 8, "is_required": False, "is_critical": True,
        "section": "issue",
        "options": {"choices": ["양호", "경미손상", "심각손상"]},
        "help_text": "화물의 현재 물리적 상태",
    },

    # Section: action (조치)
    {
        "field_key": "action_taken", "field_label": "조치 사항",
        "field_type": "textarea", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "action", "placeholder": "",
        "help_text": "추적 결과에 따라 취한 조치 내용",
    },
    {
        "field_key": "email_to_forwarder", "field_label": "포워더 이메일",
        "field_type": "textarea", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "action", "placeholder": "",
        "help_text": "포워더에게 보내는 상황 확인 이메일. 정상 도착 시 공란",
    },
]

# ============================================================
# 4. 레이아웃
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "left": {"panel": "DocViewerPanel", "width": "30%"},
    "center": {"panel": "FormPanel", "width": "40%"},
    "right": {"panel": "EmailEditorPanel", "width": "30%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "FormPanel"},
        {"name": "도착통지", "panel": "DocViewerPanel"},
        {"name": "이메일", "panel": "EmailEditorPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 2종
# ============================================================

# ── Scenario 1: NCS / staff — 정상 도착 (부산항) ──

_NCS_ANSWER_KEYS = {
    "bl_no": "HDMU1234567890",
    "vessel_name": "HYUNDAI BRAVE",
    "etd": "2026-02-25",
    "eta": "2026-03-10",
    "current_status": "하역완료",
    "delay_reason": "",
    "delay_days": "0",
    "cargo_condition": "양호",
    "action_taken": "",
    "email_to_forwarder": "",
}

_NCS_TASK_DATA = {
    "port_of_discharge": "부산항",
    "port_of_loading": "Ho Chi Minh",
    "cargo_description": "냉동새우 20MT",
    "container_no": "HDMU-1234567",
    "tracking_events": [
        {
            "seq": 1, "type": "loading", "status": "선적완료",
            "date": "2026-02-25", "location": "Ho Chi Minh",
            "description": "FCL 컨테이너 본선 적재 완료",
        },
        {
            "seq": 2, "type": "departure", "status": "항해중",
            "date": "2026-02-25", "location": "Ho Chi Minh",
            "description": "HYUNDAI BRAVE호 출항",
        },
        {
            "seq": 3, "type": "transshipment", "status": "중간기항",
            "date": "2026-03-02", "location": "Singapore",
            "description": "싱가포르항 기항 (환적 없음, 연료 보급)",
        },
        {
            "seq": 4, "type": "arrival", "status": "입항",
            "date": "2026-03-10", "location": "부산항",
            "description": "부산항 입항 완료. 접안 대기",
        },
        {
            "seq": 5, "type": "discharge", "status": "하역완료",
            "date": "2026-03-10", "location": "부산항 CY",
            "description": "하역 완료. 신선대 CY 장치",
        },
    ],
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "타임라인 정리 잘 했어요. 하역까지 확인되었으니 D/O 교환 준비하면 돼.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "도착일이 좀 다른 것 같은데? 도착통지서 한 번 더 확인해봐.",
    },
    "major_error": {
        "from": "김과장",
        "text": "B/L번호부터 선명까지 기본 정보가 정확해야 해. 도착통지서 꼼꼼히 확인해봐.",
    },
}

# ── Scenario 2: SME / staff — 태풍 지연 + 포워더 이메일 ──

_SME_ANSWER_KEYS = {
    "bl_no": "EGLV5678901234",
    "vessel_name": "EVER GIVEN",
    "etd": "2026-03-05",
    "eta": "2026-03-15",
    "current_status": "항해중",
    "delay_reason": "기상악화(태풍)",
    "delay_days": "3",
    "cargo_condition": "양호",
    "action_taken": "포워더 연락하여 상황 확인 및 예상 도착일 업데이트 요청",
    "email_to_forwarder": "",
}

_SME_TASK_DATA = {
    "port_of_discharge": "인천항",
    "port_of_loading": "Shanghai",
    "cargo_description": "전자부품 500CTN",
    "container_no": "EGLV-9876543",
    "tracking_events": [
        {
            "seq": 1, "type": "loading", "status": "선적완료",
            "date": "2026-03-05", "location": "Shanghai",
            "description": "FCL 컨테이너 본선 적재 완료",
        },
        {
            "seq": 2, "type": "departure", "status": "항해중",
            "date": "2026-03-05", "location": "Shanghai",
            "description": "EVER GIVEN호 출항",
        },
        {
            "seq": 3, "type": "delay", "status": "항해중",
            "date": "2026-03-08", "location": "동중국해",
            "description": "태풍 '란' 영향으로 감속 운항. 예상 지연 3일",
            "reason": "기상악화(태풍)",
            "delay_days": 3,
        },
        {
            "seq": 4, "type": "status_update", "status": "항해중",
            "date": "2026-03-10", "location": "황해",
            "description": "태풍 통과. 정상 운항 재개. 수정 ETA: 3월 15일",
        },
    ],
}

_SME_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "태풍 지연 상황 정리 잘 했고, 포워더한테 바로 연락한 것도 좋아. 도착 예정일 업데이트되면 다시 알려줘.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "지연 사유는 확인했는데 포워더 이메일 내용이 좀 부족해. 새 ETA 확인 요청도 꼭 넣어야 해.",
    },
    "major_error": {
        "from": "박대표",
        "text": "B/L번호부터 정확히 확인해야 추적이 되지. 선명이랑 지연 사유도 다시 확인해봐.",
    },
}

SCENARIOS = [
    # NCS / staff — 정상 도착 (부산항)
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "화물 추적 — NCS/사원 (정상 도착)",
        "scenario_text": (
            "한양식품 수입팀에서 근무 중이다. 김과장이 "
            "'베트남에서 냉동새우 선적된 거 알지? HYUNDAI BRAVE호로 부산항 오는 건데, "
            "도착통지서 왔으니까 화물 추적 현황 정리해줘. "
            "선적부터 하역까지 타임라인 정리하고, "
            "현재 상태 확인해서 보고해.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _NCS_TASK_DATA,
        "reference_docs": [
            {
                "doc_type": "ARRIVAL_NOTICE",
                "doc_name": "화물도착통지서",
                "fields": {
                    "vessel_name": "HYUNDAI BRAVE",
                    "bl_no": "HDMU1234567890",
                    "port_of_loading": "Ho Chi Minh",
                    "port_of_discharge": "부산",
                    "eta": "2026-03-10",
                    "container_no": "HDMU-1234567",
                    "cargo_desc": "냉동새우 20MT",
                    "notify_party": "한양식품",
                },
            },
        ],
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
    },
    # SME / staff — 태풍 지연 + 포워더 이메일
    {
        "tier": "sme",
        "career_level": "staff",
        "scenario_name": "화물 추적 — SME/사원 (태풍 지연)",
        "scenario_text": (
            "세진전자 무역팀 신입사원이다. 박대표가 "
            "'상해에서 전자부품 오는 건 EVER GIVEN호인데, "
            "태풍 때문에 3일 지연되고 있대. "
            "도착통지서 보고 현재 상황 정리해주고, "
            "포워더한테 이메일 보내서 정확한 도착 예정일 확인해줘. "
            "화물 상태도 괜찮은지 물어봐.'라고 말했다."
        ),
        "situation_from": "ceo",
        "time_pressure": True,
        "difficulty": 2,
        "version": "1.0",
        "industry": "전자",
        "task_specific_data": _SME_TASK_DATA,
        "reference_docs": [
            {
                "doc_type": "ARRIVAL_NOTICE",
                "doc_name": "화물도착통지서",
                "fields": {
                    "vessel_name": "EVER GIVEN",
                    "bl_no": "EGLV5678901234",
                    "port_of_loading": "Shanghai",
                    "port_of_discharge": "인천",
                    "eta": "2026-03-15",
                    "container_no": "EGLV-9876543",
                    "cargo_desc": "전자부품 500CTN",
                    "notify_party": "세진전자",
                },
            },
        ],
        "answer_keys": _SME_ANSWER_KEYS,
        "events": [],
        "feedbacks": _SME_FEEDBACKS,
    },
]

# ============================================================
# 6. 데이터 플로우 없음 (Step 5.8 DO_001에서 CARGO_TRACK_001→DO_001 flow 추가 예정)
# ============================================================


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 CARGO_TRACK_001 관련 데이터 삭제 (idempotent) ──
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
              f"0플로우 (Step 5.8에서 추가)")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
