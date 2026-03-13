"""T??: DORMANT_001 시드 — 1 시나리오 + 24 가이드텍스트 + 0 매핑 + 8 필드 + 1 레이아웃.

휴면 바이어 재활성화: ScenarioBar + EmailEditorPanel(100%) + FeedbackPanel.
6개월 미거래 바이어에게 재활성화 이메일 작성. 신제품/할인 오퍼 포함.
1종: NCS(사원) — 6개월 미거래 바이어 재활성화.
실행: docker-compose exec backend python -m scripts.seed_dormant_scenarios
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

TASK_ID = "DORMANT_001"

# ============================================================
# 1. 가이드 텍스트: 8 필드 × 3 레벨 = 24개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # buyer_name
    {"field_key": "buyer_name", "guide_level": 3,
     "guide_text": "휴면 바이어의 정확한 회사명을 입력하세요. CRM이나 과거 거래 기록에서 공식 영문 명칭을 확인합니다. 법인 유형(Co., Ltd. / Inc. / Corp.)까지 포함하여 기재해야 하며, 이전 계약서나 인보이스에 표기된 이름과 동일해야 합니다. 바이어명이 정확하지 않으면 상대방이 스팸 메일로 오인할 수 있습니다."},
    {"field_key": "buyer_name", "guide_level": 2,
     "guide_text": "바이어 공식 영문 명칭. CRM/과거 인보이스 확인. 법인 유형 포함."},
    {"field_key": "buyer_name", "guide_level": 1,
     "guide_text": "바이어 회사명 입력"},

    # last_order_date
    {"field_key": "last_order_date", "guide_level": 3,
     "guide_text": "해당 바이어와의 마지막 거래(주문) 일자를 입력하세요. ERP 시스템이나 수출 실적 대장에서 가장 최근 선적일 또는 주문일을 확인합니다. 이 날짜를 기준으로 미거래 기간을 산정하며, 재활성화 이메일에서 '지난번 거래 이후 N개월이 지났다'는 식으로 언급할 때 근거가 됩니다. 날짜 형식은 YYYY-MM-DD입니다."},
    {"field_key": "last_order_date", "guide_level": 2,
     "guide_text": "마지막 주문/선적일. ERP 기록 확인. YYYY-MM-DD 형식. 미거래 기간 산정 기준."},
    {"field_key": "last_order_date", "guide_level": 1,
     "guide_text": "마지막 거래일 입력"},

    # dormant_period
    {"field_key": "dormant_period", "guide_level": 3,
     "guide_text": "마지막 거래일로부터 현재까지의 미거래 기간을 입력하세요. 예: '6개월', '1년' 등으로 기재합니다. 일반적으로 무역업계에서는 3개월 이상 미거래 시 휴면 바이어로 분류하며, 6개월 이상이면 적극적인 재활성화 조치가 필요합니다. 미거래 기간에 따라 접근 방식이 달라지므로 정확하게 파악하는 것이 중요합니다."},
    {"field_key": "dormant_period", "guide_level": 2,
     "guide_text": "미거래 기간 기재 (예: 6개월). 3개월 이상이면 휴면, 6개월 이상이면 적극 재활성화 필요."},
    {"field_key": "dormant_period", "guide_level": 1,
     "guide_text": "미거래 기간 입력"},

    # contact_email
    {"field_key": "contact_email", "guide_level": 3,
     "guide_text": "바이어 담당자의 이메일 주소를 입력하세요. CRM에 등록된 연락처를 우선 확인하되, 담당자가 변경되었을 수 있으므로 LinkedIn이나 회사 웹사이트에서 현재 담당자 정보를 교차 확인하는 것이 좋습니다. 잘못된 이메일로 발송하면 재활성화 기회를 놓칠 수 있으며, 반송(bounce) 메일이 발생하면 발신 도메인 신뢰도에도 영향을 줍니다."},
    {"field_key": "contact_email", "guide_level": 2,
     "guide_text": "바이어 담당자 이메일. CRM 확인 후 현재 담당자 여부 교차 검증. 반송 주의."},
    {"field_key": "contact_email", "guide_level": 1,
     "guide_text": "연락처 이메일 입력"},

    # reactivation_reason
    {"field_key": "reactivation_reason", "guide_level": 3,
     "guide_text": "바이어에게 다시 연락하는 구체적인 사유를 작성하세요. 단순히 '오래 안 해서'가 아니라, 바이어에게 실질적 가치를 줄 수 있는 이유를 제시해야 합니다. 예를 들어 '신제품 출시', '가격 인하/특별 할인', '품질 인증 획득', '시장 트렌드 변화에 따른 수요 예상' 등 구체적으로 기재합니다. 재활성화 사유가 명확할수록 이메일의 설득력이 높아집니다."},
    {"field_key": "reactivation_reason", "guide_level": 2,
     "guide_text": "재연락 사유. 신제품/할인/인증 획득 등 바이어에게 실질 가치 제공 이유. 구체적 기재."},
    {"field_key": "reactivation_reason", "guide_level": 1,
     "guide_text": "재활성화 사유 작성"},

    # email_subject
    {"field_key": "email_subject", "guide_level": 3,
     "guide_text": "재활성화 이메일의 제목을 작성하세요. 제목은 바이어가 메일을 열어볼지 결정하는 가장 중요한 요소입니다. 효과적인 제목 작성 팁: (1) 바이어 회사명이나 담당자명을 포함하여 개인화, (2) 신제품/특별 오퍼 등 핵심 가치를 명시, (3) 너무 길지 않게 50자 이내로, (4) 스팸 필터에 걸리지 않도록 과도한 대문자나 느낌표 자제. 영문으로 작성하되 전문적이고 친근한 톤을 유지합니다."},
    {"field_key": "email_subject", "guide_level": 2,
     "guide_text": "이메일 제목. 바이어명/핵심 가치 포함. 50자 이내. 스팸 필터 회피. 영문 작성."},
    {"field_key": "email_subject", "guide_level": 1,
     "guide_text": "이메일 제목 작성"},

    # email_body
    {"field_key": "email_body", "guide_level": 3,
     "guide_text": "재활성화 이메일 본문을 작성하세요. 구성 요소: (1) 인사 및 과거 거래 언급으로 관계 상기, (2) 미거래 기간 동안의 변화/발전 사항 공유, (3) 신제품 소개 또는 특별 할인 오퍼 제시, (4) 구체적인 행동 유도(CTA) — 미팅 요청, 샘플 발송, 카탈로그 첨부 등, (5) 정중한 마무리. 영문 비즈니스 이메일 형식을 따르되, 기존 거래 관계를 활용한 친근하면서도 전문적인 톤을 유지합니다. 너무 공격적인 세일즈 톤은 피하세요."},
    {"field_key": "email_body", "guide_level": 2,
     "guide_text": "이메일 본문. 과거 거래 언급 → 신제품/할인 오퍼 → CTA(미팅/샘플). 영문 비즈니스 형식. 전문적+친근한 톤."},
    {"field_key": "email_body", "guide_level": 1,
     "guide_text": "이메일 본문 작성"},

    # follow_up_plan
    {"field_key": "follow_up_plan", "guide_level": 3,
     "guide_text": "이메일 발송 후 후속 조치 계획을 작성하세요. 재활성화 이메일은 1회 발송으로 끝나지 않습니다. 구체적인 후속 계획이 필요합니다: (1) 회신 대기 기간 설정 (보통 5~7영업일), (2) 미회신 시 전화 팔로업 또는 2차 이메일 발송, (3) 관심 표명 시 샘플 발송/화상 미팅 일정 조율, (4) CRM에 팔로업 일정 등록. 체계적인 후속 조치가 재활성화 성공률을 높입니다."},
    {"field_key": "follow_up_plan", "guide_level": 2,
     "guide_text": "후속 계획. 회신 대기(5~7일) → 미회신 시 전화/2차 메일 → 관심 시 샘플/미팅. CRM 등록."},
    {"field_key": "follow_up_plan", "guide_level": 1,
     "guide_text": "후속 조치 계획 작성"},
]

# ============================================================
# 2. 필드 매핑: 없음
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 8개
# ============================================================

FIELDS = [
    # Section: buyer_info (바이어 정보)
    {
        "field_key": "buyer_name", "field_label": "바이어명",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "buyer_info", "placeholder": "ABC Trading Co., Ltd.",
        "help_text": "휴면 바이어의 공식 회사명 (영문)",
    },
    {
        "field_key": "last_order_date", "field_label": "마지막 거래일",
        "field_type": "date", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "buyer_info", "placeholder": "2025-09-15",
        "help_text": "해당 바이어와의 마지막 주문/선적일",
    },
    {
        "field_key": "dormant_period", "field_label": "미거래 기간",
        "field_type": "text", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "buyer_info", "placeholder": "6개월",
        "help_text": "마지막 거래일로부터 현재까지의 미거래 기간",
    },
    {
        "field_key": "contact_email", "field_label": "연락처 이메일",
        "field_type": "text", "field_order": 4, "is_required": False, "is_critical": False,
        "section": "buyer_info", "placeholder": "buyer@abctrading.vn",
        "help_text": "바이어 담당자 이메일 주소",
    },

    # Section: email (이메일 작성)
    {
        "field_key": "reactivation_reason", "field_label": "재활성화 사유",
        "field_type": "textarea", "field_order": 5, "is_required": False, "is_critical": True,
        "section": "email",
        "help_text": "바이어에게 다시 연락하는 구체적인 사유",
    },
    {
        "field_key": "email_subject", "field_label": "이메일 제목",
        "field_type": "text", "field_order": 6, "is_required": False, "is_critical": True,
        "section": "email", "placeholder": "Re: Partnership Update – New Product Launch & Special Offer",
        "help_text": "재활성화 이메일 제목 (영문)",
    },
    {
        "field_key": "email_body", "field_label": "이메일 본문",
        "field_type": "textarea", "field_order": 7, "is_required": False, "is_critical": True,
        "section": "email",
        "help_text": "재활성화 이메일 본문 (영문 비즈니스 형식)",
    },

    # Section: follow_up (후속 조치)
    {
        "field_key": "follow_up_plan", "field_label": "후속 조치 계획",
        "field_type": "textarea", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "follow_up",
        "help_text": "이메일 발송 후 후속 조치 계획",
    },
]

# ============================================================
# 4. 레이아웃
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "center": {"panel": "EmailEditorPanel", "width": "100%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "EmailEditorPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 1종
# ============================================================

# ── Scenario 1: NCS / staff — 6개월 미거래 바이어 재활성화 ──

_NCS_ANSWER_KEYS = {
    "buyer_name": "ABC Trading Co., Ltd.",
    "last_order_date": "2025-09-15",
    "dormant_period": "6개월",
    "contact_email": "buyer@abctrading.vn",
    "reactivation_reason": "신제품 출시 안내 및 기존 거래선 유지를 위한 재연락",
    "email_subject": "Re: Partnership Update – New Product Launch & Special Offer",
    "email_body": (
        "Dear Mr. Nguyen,\n\n"
        "I hope this email finds you well. It has been about six months since our last "
        "transaction, and I wanted to personally reach out to reconnect with you and "
        "ABC Trading Co.\n\n"
        "During this time, we have been actively developing new product lines that I believe "
        "would be of great interest to your market. In particular, we are excited to introduce "
        "our new premium frozen seafood range, which has received excellent feedback from "
        "buyers across Southeast Asia.\n\n"
        "As a valued long-term partner, we would like to offer you:\n"
        "- Exclusive 10% discount on initial orders of our new product line\n"
        "- Free sample shipment for product evaluation\n"
        "- Flexible payment terms for the first re-order\n\n"
        "I would love to schedule a brief call or video meeting to walk you through our "
        "updated catalog and discuss how we can resume our partnership.\n\n"
        "Please let me know your availability, and I will be happy to arrange a convenient time.\n\n"
        "Best regards,\n"
        "Park Jihoon\n"
        "Export Team, Hanyang Foods Co., Ltd.\n"
        "Tel: +82-2-1234-5678\n"
        "Email: jihoon.park@hanyangfoods.co.kr"
    ),
    "follow_up_plan": "1주 내 회신 없을 시 전화 팔로업, 샘플 발송 준비",
}

_NCS_TASK_DATA = {
    "buyer": {
        "company_name": "ABC Trading Co., Ltd.",
        "country": "Vietnam",
        "contact_person": "Mr. Nguyen Van Minh",
        "email": "buyer@abctrading.vn",
        "phone": "+84-28-1234-5678",
    },
    "trade_history": {
        "last_order_date": "2025-09-15",
        "last_order_items": "Frozen shrimp 20MT, Dried squid 5MT",
        "last_order_value": "USD 85,000",
        "total_orders": 8,
        "relationship_since": "2023-03-01",
    },
    "products": {
        "category": "Seafood (수산물)",
        "new_product": "Premium frozen seafood range (프리미엄 냉동 수산물 라인)",
        "special_offer": "신규 라인 초도 주문 10% 할인, 무료 샘플 제공",
    },
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "바이어(Mr. Nguyen)",
        "text": "관심 있습니다. 샘플 보내주세요. 신제품 카탈로그도 함께 부탁드립니다.",
    },
    "minor_error": {
        "from": "바이어(Mr. Nguyen)",
        "text": "내용이 좀 부족해요. 구체적인 제품 정보와 가격 조건이 있으면 다시 보내주세요.",
    },
    "major_error": {
        "from": "바이어(Mr. Nguyen)",
        "text": "이건 관심이 없네요. 너무 일반적인 내용이라 우리 회사와 맞지 않는 것 같습니다.",
    },
}

SCENARIOS = [
    # NCS / staff — 6개월 미거래 바이어 재활성화 이메일 작성
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "휴면 바이어 재활성화 — NCS/사원 (6개월 미거래 바이어)",
        "scenario_text": (
            "한양식품 수출팀에서 근무 중이다. 김과장이 "
            "'베트남 ABC Trading이랑 마지막 거래가 6개월 전이야. "
            "최근 신제품 라인 출시했으니까 이걸 계기로 다시 연락해봐. "
            "Mr. Nguyen한테 재활성화 이메일 보내는데, "
            "신제품 소개하고 초도 주문 할인 오퍼도 넣어. "
            "샘플 보내줄 수 있다고도 하고. "
            "이전 거래 이력 참고해서 정성스럽게 써봐.'라고 지시했다."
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
# 6. 데이터 플로우 없음 (독립 태스크)
# ============================================================


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 DORMANT_001 관련 데이터 삭제 (idempotent) ──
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
              f"0플로우 (독립 태스크)")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
