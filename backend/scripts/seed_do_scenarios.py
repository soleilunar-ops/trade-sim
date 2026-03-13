"""T29: DO_001 시드 — 2 시나리오 + 36 가이드텍스트 + 2 매핑 + 12 필드 + 1 레이아웃 + 1 플로우.

D/O 교환 + 내륙운송: ScenarioBar + DocViewerPanel(ARRIVAL_NOTICE, 40%) + FormPanel(60%) + FeedbackPanel.
D/O 교환 비용 정리(THC, 부두사용료, 서류발급비 등) 및 내륙운송 수배.
2종: NCS(사원) — 부산항 D/O 교환, SME(사원) — 인천항 D/O + 내륙운송(트럭).
실행: docker-compose exec backend python -m scripts.seed_do_scenarios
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

TASK_ID = "DO_001"

# ============================================================
# 1. 가이드 텍스트: 12 필드 × 3 레벨 = 36개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # bl_no
    {"field_key": "bl_no", "guide_level": 3,
     "guide_text": "B/L(선하증권) 번호를 입력하세요. 도착통지서(Arrival Notice)에 기재된 B/L 번호를 정확히 옮겨 적어야 합니다. B/L 번호가 틀리면 D/O(화물인도지시서) 교환 자체가 불가능합니다. 선사별로 번호 체계가 다르니 알파벳과 숫자를 정확히 확인하세요. 예: HDMU1234567890"},
    {"field_key": "bl_no", "guide_level": 2,
     "guide_text": "도착통지서의 B/L 번호. D/O 교환 시 필수 확인 항목. 오기 시 교환 불가."},
    {"field_key": "bl_no", "guide_level": 1,
     "guide_text": "B/L 번호 확인"},

    # shipping_line
    {"field_key": "shipping_line", "guide_level": 3,
     "guide_text": "운송을 담당한 선사(해운회사)명을 입력하세요. 도착통지서에 기재된 선사명을 확인합니다. 선사에 따라 D/O Fee, THC 요율이 달라지므로 정확한 선사 확인이 중요합니다. 예: 현대상선, 에버그린, MSC 등"},
    {"field_key": "shipping_line", "guide_level": 2,
     "guide_text": "선사명. 도착통지서에서 확인. 선사별 THC·D/O Fee 요율 상이."},
    {"field_key": "shipping_line", "guide_level": 1,
     "guide_text": "선사 확인"},

    # do_fee
    {"field_key": "do_fee", "guide_level": 3,
     "guide_text": "D/O Fee(화물인도지시서 발급비)를 입력하세요. D/O Fee는 선사가 화물인도지시서를 발급할 때 부과하는 수수료입니다. 일반적으로 B/L 1건당 약 50,000원 수준이며, 선사와 화물 유형에 따라 다를 수 있습니다. 수입신고 수리 후 D/O를 교환할 때 납부합니다."},
    {"field_key": "do_fee", "guide_level": 2,
     "guide_text": "D/O 발급 수수료. B/L 1건당 약 50,000원. 선사별 상이."},
    {"field_key": "do_fee", "guide_level": 1,
     "guide_text": "D/O 발급비"},

    # thc
    {"field_key": "thc", "guide_level": 3,
     "guide_text": "THC(Terminal Handling Charge, 터미널 화물 처리비)를 입력하세요. THC는 항만 터미널에서 컨테이너를 하역·이동할 때 부과되는 비용입니다. 컨테이너 크기(20ft/40ft)와 선사에 따라 요율이 다릅니다. 20ft 기준 약 150,000~200,000원, 40ft 기준 약 250,000~350,000원 수준입니다. 시나리오에서 제시된 THC 요율을 확인하세요."},
    {"field_key": "thc", "guide_level": 2,
     "guide_text": "터미널 처리비. 컨테이너 크기·선사별 상이. 20ft 약 15~20만원."},
    {"field_key": "thc", "guide_level": 1,
     "guide_text": "THC 금액"},

    # wharfage
    {"field_key": "wharfage", "guide_level": 3,
     "guide_text": "부두사용료(Wharfage)를 입력하세요. 부두사용료는 항만 시설을 이용하는 대가로 부과되는 비용입니다. 화물의 중량이나 컨테이너 단위로 산정되며, 보통 수천 원 수준입니다. 항만공사에서 부과하는 법정 요금으로 항만별로 약간 차이가 있을 수 있습니다."},
    {"field_key": "wharfage", "guide_level": 2,
     "guide_text": "부두사용료. 항만시설 이용료. 화물 중량·컨테이너 단위 산정."},
    {"field_key": "wharfage", "guide_level": 1,
     "guide_text": "부두사용료"},

    # doc_fee
    {"field_key": "doc_fee", "guide_level": 3,
     "guide_text": "서류발급비(Documentation Fee)를 입력하세요. 서류발급비는 선사 또는 포워더가 수입 관련 서류(D/O, B/L 사본 등)를 발급·처리할 때 부과하는 행정 수수료입니다. 일반적으로 건당 약 30,000원 수준이며, 선사나 포워더에 따라 다를 수 있습니다."},
    {"field_key": "doc_fee", "guide_level": 2,
     "guide_text": "서류발급 행정 수수료. 건당 약 30,000원. 선사·포워더별 상이."},
    {"field_key": "doc_fee", "guide_level": 1,
     "guide_text": "서류발급비"},

    # total_charges
    {"field_key": "total_charges", "guide_level": 3,
     "guide_text": "D/O 교환 총 비용을 계산하여 입력하세요. 총 비용 = D/O Fee + THC + 부두사용료(Wharfage) + 서류발급비(Doc Fee)입니다. 각 항목을 정확히 합산해야 합니다. 이 금액이 D/O 교환 시 선사에 납부해야 하는 총액이며, 수입원가에 포함되는 부대비용입니다."},
    {"field_key": "total_charges", "guide_level": 2,
     "guide_text": "총 비용 = D/O Fee + THC + Wharfage + Doc Fee. 수입 부대비용."},
    {"field_key": "total_charges", "guide_level": 1,
     "guide_text": "총 비용 합산"},

    # inland_transport_type
    {"field_key": "inland_transport_type", "guide_level": 3,
     "guide_text": "내륙운송 방식을 선택하세요. D/O 교환 후 화물을 최종 목적지까지 운송하는 방법입니다. '트럭'은 가장 일반적인 내륙운송 수단으로 문전 배송(door-to-door)이 가능합니다. '철도'는 장거리·대량 운송 시 비용 효율적이나 별도 환적이 필요합니다. '자가운송'은 자사 차량으로 직접 운송하는 방식입니다. 비용이 해당되지 않으면 비워두세요."},
    {"field_key": "inland_transport_type", "guide_level": 2,
     "guide_text": "내륙운송 방식. 트럭=문전배송, 철도=장거리·대량, 자가운송=자사차량."},
    {"field_key": "inland_transport_type", "guide_level": 1,
     "guide_text": "운송 방식 선택"},

    # destination
    {"field_key": "destination", "guide_level": 3,
     "guide_text": "화물의 최종 도착지(목적지)를 입력하세요. 항만에서 D/O 교환 후 화물이 배송될 장소입니다. 회사 물류센터, 공장, 창고 등의 주소를 기재합니다. 내륙운송을 수배할 때 정확한 목적지 주소가 있어야 운송비 견적을 받을 수 있습니다. 해당 없으면 비워두세요."},
    {"field_key": "destination", "guide_level": 2,
     "guide_text": "최종 배송지. 물류센터/공장/창고 주소. 운송비 견적 산정 기준."},
    {"field_key": "destination", "guide_level": 1,
     "guide_text": "목적지 입력"},

    # transport_cost
    {"field_key": "transport_cost", "guide_level": 3,
     "guide_text": "내륙운송비를 입력하세요. 항만에서 최종 목적지까지의 운송 비용입니다. 트럭 운송의 경우 거리, 컨테이너 크기, 화물 중량에 따라 달라집니다. 포워더나 운송사에 견적을 요청하여 확인합니다. 내륙운송이 해당되지 않으면 비워두세요."},
    {"field_key": "transport_cost", "guide_level": 2,
     "guide_text": "내륙운송비. 거리·컨테이너 크기·중량에 따라 상이. 포워더 견적 확인."},
    {"field_key": "transport_cost", "guide_level": 1,
     "guide_text": "운송비 입력"},

    # delivery_date
    {"field_key": "delivery_date", "guide_level": 3,
     "guide_text": "화물 배송 예정일을 입력하세요. D/O 교환 후 내륙운송을 통해 최종 목적지에 도착하는 예정 날짜입니다. 거래처나 상사와 약속한 입고일을 고려하여 결정합니다. 트럭 운송의 경우 보통 당일~익일 배송이 가능하지만, 거리와 통관 상황에 따라 달라질 수 있습니다. 해당 없으면 비워두세요."},
    {"field_key": "delivery_date", "guide_level": 2,
     "guide_text": "배송 예정일. 입고일 고려. 트럭은 보통 당일~익일 가능."},
    {"field_key": "delivery_date", "guide_level": 1,
     "guide_text": "배송일 확인"},

    # remarks
    {"field_key": "remarks", "guide_level": 3,
     "guide_text": "D/O 교환 및 내륙운송과 관련하여 특이사항이 있으면 입력하세요. 예를 들어, 냉동 컨테이너(Reefer)인 경우 전원 연결 유지 필요, 위험물 화물인 경우 별도 운송 조건, 세관 검사 지정 여부, 배송 시 유의사항 등을 기재합니다. 특이사항이 없으면 비워두셔도 됩니다."},
    {"field_key": "remarks", "guide_level": 2,
     "guide_text": "특이사항. 냉동컨테이너, 위험물, 검사 지정 등 참고사항."},
    {"field_key": "remarks", "guide_level": 1,
     "guide_text": "비고"},
]

# ============================================================
# 2. 필드 매핑: 2개 (ARRIVAL_NOTICE → FormPanel)
# ============================================================

FIELD_MAPPINGS = [
    {
        "field_key": "bl_no",
        "source_doc": "ARRIVAL_NOTICE",
        "source_field": "bl_no",
        "highlight_color": "yellow",
    },
    {
        "field_key": "shipping_line",
        "source_doc": "ARRIVAL_NOTICE",
        "source_field": "shipping_line",
        "highlight_color": "blue",
    },
]

# ============================================================
# 3. 태스크 필드: 12개
# ============================================================

FIELDS = [
    # Section: do_info (D/O 교환 정보)
    {
        "field_key": "bl_no", "field_label": "B/L 번호",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "do_info", "placeholder": "HDMU1234567890",
        "help_text": "선하증권(B/L) 번호. 도착통지서에서 확인",
    },
    {
        "field_key": "shipping_line", "field_label": "선사",
        "field_type": "text", "field_order": 2, "is_required": False, "is_critical": False,
        "section": "do_info", "placeholder": "현대상선",
        "help_text": "운송 담당 선사(해운회사)명",
    },
    {
        "field_key": "do_fee", "field_label": "D/O Fee (원)",
        "field_type": "number", "field_order": 3, "is_required": False, "is_critical": False,
        "section": "do_info", "placeholder": "50000",
        "help_text": "화물인도지시서 발급 수수료",
    },
    {
        "field_key": "thc", "field_label": "THC (원)",
        "field_type": "number", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "do_info", "placeholder": "180000",
        "help_text": "Terminal Handling Charge. 컨테이너 크기·선사별 상이",
    },
    {
        "field_key": "wharfage", "field_label": "부두사용료 (원)",
        "field_type": "number", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "do_info", "placeholder": "5000",
        "help_text": "항만시설 이용 부두사용료",
    },
    {
        "field_key": "doc_fee", "field_label": "서류발급비 (원)",
        "field_type": "number", "field_order": 6, "is_required": False, "is_critical": False,
        "section": "do_info", "placeholder": "30000",
        "help_text": "서류 발급·처리 행정 수수료",
    },
    {
        "field_key": "total_charges", "field_label": "총 비용 (원)",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": True,
        "section": "do_info", "placeholder": "265000",
        "help_text": "D/O Fee + THC + 부두사용료 + 서류발급비 합계",
    },

    # Section: transport (내륙운송)
    {
        "field_key": "inland_transport_type", "field_label": "내륙운송 방식",
        "field_type": "select", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "transport",
        "options": {"choices": ["트럭", "철도", "자가운송"]},
        "help_text": "항만에서 최종 목적지까지 운송 방식",
    },
    {
        "field_key": "destination", "field_label": "목적지",
        "field_type": "text", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "transport", "placeholder": "경기도 안산시 세진전자 물류센터",
        "help_text": "화물 최종 도착지 주소",
    },
    {
        "field_key": "transport_cost", "field_label": "내륙운송비 (원)",
        "field_type": "number", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "transport", "placeholder": "350000",
        "help_text": "항만→목적지 운송 비용",
    },
    {
        "field_key": "delivery_date", "field_label": "배송 예정일",
        "field_type": "date", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "transport", "placeholder": "2026-03-17",
        "help_text": "목적지 도착 예정 날짜",
    },
    {
        "field_key": "remarks", "field_label": "비고",
        "field_type": "textarea", "field_order": 12, "is_required": False, "is_critical": False,
        "section": "transport", "placeholder": "",
        "help_text": "D/O 교환·내륙운송 관련 특이사항",
    },
]

# ============================================================
# 4. 레이아웃
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "left": {"panel": "DocViewerPanel", "doc_type": "ARRIVAL_NOTICE", "width": "40%"},
    "center": {"panel": "FormPanel", "width": "60%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "FormPanel"},
        {"name": "도착통지", "panel": "DocViewerPanel", "doc_type": "ARRIVAL_NOTICE"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 2종
# ============================================================

# ── Scenario 1: NCS / staff — 부산항 D/O 교환 (비용 명세 작성) ──

_NCS_ANSWER_KEYS = {
    "bl_no": "HDMU1234567890",
    "shipping_line": "현대상선",
    "do_fee": "50000",
    "thc": "180000",
    "wharfage": "5000",
    "doc_fee": "30000",
    "total_charges": "265000",
    "inland_transport_type": "",
    "destination": "",
    "transport_cost": "",
    "delivery_date": "",
    "remarks": "",
}

_NCS_TASK_DATA = {
    "port": "부산항",
    "container_size": "20ft",
    "shipping_line": "현대상선",
    "thc_rate": 180000,
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "D/O 비용 정리 잘 했어요. THC랑 부두사용료까지 빠짐없이 확인했네. 수입신고 수리되면 바로 D/O 교환하면 돼.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "비용 항목이 좀 빠진 것 같아. THC는 180,000원인데 확인해봐. 부두사용료도.",
    },
    "major_error": {
        "from": "김과장",
        "text": "B/L번호가 틀리면 D/O 교환 자체가 안 돼. 도착통지서 다시 확인해서 정확하게 써.",
    },
}

# ── Scenario 2: SME / staff — 인천항 D/O 교환 + 내륙운송(트럭) 수배 ──

_SME_ANSWER_KEYS = {
    "bl_no": "EGLV5678901234",
    "shipping_line": "에버그린",
    "do_fee": "50000",
    "thc": "200000",
    "wharfage": "5500",
    "doc_fee": "30000",
    "total_charges": "285500",
    "inland_transport_type": "트럭",
    "destination": "경기도 안산시 세진전자 물류센터",
    "transport_cost": "350000",
    "delivery_date": "2026-03-17",
    "remarks": "",
}

_SME_TASK_DATA = {
    "port": "인천항",
    "container_size": "20ft",
    "shipping_line": "에버그린",
    "thc_rate": 200000,
    "inland_destination": "경기도 안산시",
}

_SME_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "D/O 비용 정리하고 내륙운송까지 수배한 거 좋아요. 배송일 맞추려면 포워더한테 미리 트럭 예약해둬야 해.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "내륙운송비가 좀 다른 것 같은데? 인천에서 안산까지 트럭 비용 다시 견적 받아봐.",
    },
    "major_error": {
        "from": "박대표",
        "text": "D/O 교환 기본 비용도 확인 안 했으면 배송 자체가 안 돼. B/L번호부터 시작해서 하나씩 정리해.",
    },
}

SCENARIOS = [
    # NCS / staff — 부산항 D/O 교환
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "D/O 교환 + 내륙운송 — NCS/사원 (부산항)",
        "scenario_text": (
            "한양식품 수입팀에서 근무 중이다. 김과장이 "
            "'부산항에 도착한 냉동새우 건, 수입신고 수리 나왔으니까 D/O 교환 준비해줘. "
            "도착통지서 보고 B/L번호 확인하고, D/O Fee, THC, 부두사용료, 서류발급비 정리해서 "
            "총 비용 얼마인지 계산해봐. 현대상선이니까 THC는 20피트 기준 180,000원이야.'라고 지시했다."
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
                    "port_of_discharge": "부산",
                    "eta": "2026-03-10",
                    "container_no": "HDMU-1234567",
                    "cargo_desc": "냉동새우 20MT",
                    "shipping_line": "현대상선",
                    "notify_party": "한양식품",
                },
            }
        ],
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
    },

    # SME / staff — 인천항 D/O 교환 + 내륙운송(트럭)
    {
        "tier": "sme",
        "career_level": "staff",
        "scenario_name": "D/O 교환 + 내륙운송 — SME/사원 (인천항)",
        "scenario_text": (
            "세진전자 무역팀 신입사원이다. 박대표가 "
            "'인천항에 전자부품 도착했어. D/O 교환 준비하고, "
            "경기도 안산 물류센터까지 내륙운송도 수배해줘. "
            "에버그린이니까 THC 확인하고, 트럭 운송비도 견적 받아서 총 비용 정리해줘. "
            "17일까지는 입고시켜야 하거든.'이라고 말했다."
        ),
        "situation_from": "ceo",
        "time_pressure": False,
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
                    "port_of_discharge": "인천",
                    "eta": "2026-03-15",
                    "container_no": "EGLV-9876543",
                    "cargo_desc": "전자부품 500CTN",
                    "shipping_line": "에버그린",
                    "notify_party": "세진전자",
                },
            }
        ],
        "answer_keys": _SME_ANSWER_KEYS,
        "events": [],
        "feedbacks": _SME_FEEDBACKS,
    },
]

# ============================================================
# 6. 데이터 플로우: 1개 (CARGO_TRACK_001 → DO_001)
# ============================================================

DATA_FLOWS = [
    {
        "from_task_id": "CARGO_TRACK_001",
        "to_task_id": TASK_ID,
        "mapping_type": "reference",
        "description": "화물추적 B/L 정보를 D/O 교환 시 참조",
        "field_mappings": {
            "bl_no": "bl_no",
        },
    },
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 DO_001 관련 데이터 삭제 (idempotent) ──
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (12필드 x 3레벨)")

        # ── 6. 필드 매핑 삽입 ──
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
