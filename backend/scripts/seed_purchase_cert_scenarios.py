"""T24: PURCHASE_CERT_001 시드 — 1 시나리오 + 33 가이드텍스트 + 5 매핑 + 11 필드 + 1 레이아웃.

구매확인서 작성: DocViewerPanel(40%) + FormPanel(60%).
구매확인서(별지 제13-1호)를 참조하여 양식에 정확히 기입.
수출용 원재료의 내국신용장 기반 부가세 영세율 적용.
1종: NCS(사원) — 내국신용장 기반 영세율.
실행: docker-compose exec backend python -m scripts.seed_purchase_cert_scenarios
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

TASK_ID = "PURCHASE_CERT_001"

# ============================================================
# 1. 가이드 텍스트: 11 필드 × 3 레벨 = 33개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # cert_no
    {"field_key": "cert_no", "guide_level": 3,
     "guide_text": "구매확인서 발급 번호를 입력하세요. 참조문서 상단의 번호를 그대로 옮기면 됩니다. 형식은 PC-연도-일련번호(예: PC-2026-001)입니다. 이 번호로 세무서 영세율 적용 확인이 이루어지므로 정확히 기재해야 합니다."},
    {"field_key": "cert_no", "guide_level": 2,
     "guide_text": "참조문서 상단의 구매확인서 번호. 영세율 적용 확인 기준."},
    {"field_key": "cert_no", "guide_level": 1,
     "guide_text": "발급 번호 확인"},

    # issue_date
    {"field_key": "issue_date", "guide_level": 3,
     "guide_text": "구매확인서 발급일을 입력하세요. 참조문서에 기재된 날짜를 그대로 옮깁니다. 발급일 기준으로 유효기간이 산정되며, 세금계산서 발행일과의 관계도 중요합니다."},
    {"field_key": "issue_date", "guide_level": 2,
     "guide_text": "참조문서 발급일. 유효기간 산정 기준."},
    {"field_key": "issue_date", "guide_level": 1,
     "guide_text": "발급일 확인"},

    # exporter_name
    {"field_key": "exporter_name", "guide_level": 3,
     "guide_text": "수출자(구매자)의 상호를 입력하세요. 구매확인서에서 '수출자'란 내국신용장 개설을 의뢰한 자, 즉 원재료를 구매하여 수출하는 업체입니다. 공급자(납품업체)와 혼동하지 않도록 주의하세요. 이 회사가 영세율을 적용받는 주체입니다."},
    {"field_key": "exporter_name", "guide_level": 2,
     "guide_text": "수출자 = 내국신용장 개설 의뢰인 = 구매자. 공급자와 혼동 주의."},
    {"field_key": "exporter_name", "guide_level": 1,
     "guide_text": "수출자 상호"},

    # supplier_name
    {"field_key": "supplier_name", "guide_level": 3,
     "guide_text": "공급자(납품업체)의 상호를 입력하세요. 공급자란 수출용 원재료를 납품하는 국내 업체입니다. 내국신용장의 수익자(Beneficiary)에 해당하며, 이 업체가 영세율로 세금계산서를 발행합니다. 수출자(구매자)와 반대 개념이니 헷갈리지 않도록 하세요."},
    {"field_key": "supplier_name", "guide_level": 2,
     "guide_text": "공급자 = 원재료 납품 업체 = 내국신용장 수익자."},
    {"field_key": "supplier_name", "guide_level": 1,
     "guide_text": "공급자 상호"},

    # product_name
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "구매 물품의 품명을 입력하세요. 참조문서의 물품명세 항목에 기재된 내용을 정확히 옮깁니다. 영문명, 규격, 가공 상태 등이 포함되어 있으면 모두 기재하세요. 수출 완제품이 아닌 '원재료' 품명임에 유의하세요."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "참조문서 물품명세. 원재료 품명 그대로 기재."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "물품 품명"},

    # hs_code
    {"field_key": "hs_code", "guide_level": 3,
     "guide_text": "HS코드를 입력하세요. 참조문서에 기재된 HS코드를 확인합니다. 형식은 0000.00-0000 (4자리.2자리-4자리)입니다. 이 코드로 수출용 원재료의 분류가 결정되며, 영세율 적용 대상 여부 확인에도 사용됩니다."},
    {"field_key": "hs_code", "guide_level": 2,
     "guide_text": "참조문서 HS코드. 수출용 원재료 분류 기준."},
    {"field_key": "hs_code", "guide_level": 1,
     "guide_text": "HS코드 확인"},

    # quantity
    {"field_key": "quantity", "guide_level": 3,
     "guide_text": "수량을 입력하세요. 참조문서에 명시된 수량을 정확히 옮깁니다. 단위(KG, MT 등)도 확인하세요. 이 수량이 내국신용장 금액 산정과 영세율 적용 범위의 기준이 됩니다."},
    {"field_key": "quantity", "guide_level": 2,
     "guide_text": "참조문서 수량. 내국신용장 금액 산정 기준."},
    {"field_key": "quantity", "guide_level": 1,
     "guide_text": "수량 확인"},

    # amount
    {"field_key": "amount", "guide_level": 3,
     "guide_text": "공급가액(원화)을 입력하세요. 참조문서에 기재된 금액을 그대로 옮깁니다. 국내 거래이므로 원화(KRW) 금액이며, 부가가치세가 영세율(0%)로 적용되는 금액입니다. 단가 × 수량과 일치하는지 확인하세요."},
    {"field_key": "amount", "guide_level": 2,
     "guide_text": "공급가액(원화). 영세율 적용 대상 금액."},
    {"field_key": "amount", "guide_level": 1,
     "guide_text": "공급가액"},

    # local_lc_no
    {"field_key": "local_lc_no", "guide_level": 3,
     "guide_text": "내국신용장 번호를 입력하세요. 참조문서에 기재된 내국신용장 번호를 확인합니다. 형식은 LCA-연도-은행코드-일련번호(예: LCA-2026-KB-001)입니다. 이 번호가 구매확인서와 영세율 적용의 근거가 되며, 은행에서 발급한 내국신용장과 대조됩니다."},
    {"field_key": "local_lc_no", "guide_level": 2,
     "guide_text": "내국신용장 번호. 영세율 적용 근거 서류."},
    {"field_key": "local_lc_no", "guide_level": 1,
     "guide_text": "내국신용장 번호"},

    # zero_rate_basis
    {"field_key": "zero_rate_basis", "guide_level": 3,
     "guide_text": "영세율 적용 근거를 선택하세요. '내국신용장'은 은행이 개설한 국내 신용장에 의한 공급, '구매확인서'는 한국무역협회 등이 발급한 구매확인서에 의한 공급, '기타'는 그 외 영세율 적용 사유입니다. 참조문서에 내국신용장 번호가 있으면 '내국신용장'을 선택합니다."},
    {"field_key": "zero_rate_basis", "guide_level": 2,
     "guide_text": "영세율 근거. 내국신용장 기반이면 '내국신용장' 선택."},
    {"field_key": "zero_rate_basis", "guide_level": 1,
     "guide_text": "영세율 근거"},

    # validity_date
    {"field_key": "validity_date", "guide_level": 3,
     "guide_text": "유효기간 만료일을 입력하세요. 참조문서에 기재된 유효기간을 확인합니다. 구매확인서의 유효기간은 보통 발급일로부터 1~2개월이며, 이 기간 내에 물품 인도가 완료되어야 영세율이 적용됩니다. 기한을 넘기면 영세율 적용이 불가합니다."},
    {"field_key": "validity_date", "guide_level": 2,
     "guide_text": "유효기간 만료일. 이 기한 내 물품 인도 필요."},
    {"field_key": "validity_date", "guide_level": 1,
     "guide_text": "유효기간"},
]

# ============================================================
# 2. 필드 매핑: PURCHASE_CERT → FormPanel (DocViewerPanel 하이라이트)
# ============================================================

FIELD_MAPPINGS = [
    {"field_key": "exporter_name", "source_doc": "PURCHASE_CERT", "source_field": "exporter_name", "highlight_color": "yellow"},
    {"field_key": "supplier_name", "source_doc": "PURCHASE_CERT", "source_field": "supplier_name", "highlight_color": "orange"},
    {"field_key": "product_name",  "source_doc": "PURCHASE_CERT", "source_field": "product_name",  "highlight_color": "green"},
    {"field_key": "amount",        "source_doc": "PURCHASE_CERT", "source_field": "amount",        "highlight_color": "blue"},
    {"field_key": "local_lc_no",   "source_doc": "PURCHASE_CERT", "source_field": "local_lc_no",   "highlight_color": "purple"},
]

# ============================================================
# 3. 태스크 필드: 11개
# ============================================================

FIELDS = [
    # Section: basic (기본 정보)
    {
        "field_key": "cert_no", "field_label": "구매확인서 번호",
        "field_type": "text", "field_order": 1, "is_required": True, "is_critical": False,
        "section": "basic", "placeholder": "PC-2026-001",
        "help_text": "구매확인서에 기재된 발급 번호",
    },
    {
        "field_key": "issue_date", "field_label": "발급일",
        "field_type": "date", "field_order": 2, "is_required": True, "is_critical": False,
        "section": "basic", "placeholder": "2026-03-15",
    },
    {
        "field_key": "exporter_name", "field_label": "수출자 (구매자)",
        "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True,
        "section": "basic", "placeholder": "한양식품 주식회사",
        "help_text": "내국신용장 개설 의뢰인. 수출용 원재료를 구매하는 업체",
    },
    {
        "field_key": "supplier_name", "field_label": "공급자 (납품업체)",
        "field_type": "text", "field_order": 4, "is_required": True, "is_critical": False,
        "section": "basic", "placeholder": "부산수산가공 주식회사",
        "help_text": "원재료를 납품하는 국내 업체. 내국신용장의 수익자",
    },

    # Section: goods (물품 정보)
    {
        "field_key": "product_name", "field_label": "물품명",
        "field_type": "text", "field_order": 5, "is_required": True, "is_critical": False,
        "section": "goods", "placeholder": "냉동 흑새우 (Black Tiger Shrimp)",
        "help_text": "구매 원재료의 품명 및 규격",
    },
    {
        "field_key": "hs_code", "field_label": "HS Code",
        "field_type": "text", "field_order": 6, "is_required": True, "is_critical": False,
        "section": "goods", "placeholder": "0306.17-0000",
        "help_text": "10자리 HS코드. 수출용 원재료 분류 기준",
        "validation_rule": {"pattern": "^\\d{4}\\.\\d{2}-\\d{4}$"},
    },
    {
        "field_key": "quantity", "field_label": "수량 (KG)",
        "field_type": "number", "field_order": 7, "is_required": True, "is_critical": False,
        "section": "goods", "placeholder": "5000",
        "validation_rule": {"min": 1},
    },
    {
        "field_key": "amount", "field_label": "공급가액 (원)",
        "field_type": "number", "field_order": 8, "is_required": True, "is_critical": False,
        "section": "goods", "placeholder": "45000000",
        "help_text": "원화(KRW) 공급가액. 영세율 적용 대상 금액",
        "validation_rule": {"min": 1},
    },

    # Section: lc (내국신용장 정보)
    {
        "field_key": "local_lc_no", "field_label": "내국신용장 번호",
        "field_type": "text", "field_order": 9, "is_required": True, "is_critical": False,
        "section": "lc", "placeholder": "LCA-2026-KB-001",
        "help_text": "영세율 적용 근거가 되는 내국신용장 번호",
    },
    {
        "field_key": "zero_rate_basis", "field_label": "영세율 적용 근거",
        "field_type": "select", "field_order": 10, "is_required": True, "is_critical": False,
        "section": "lc",
        "options": {"choices": ["내국신용장", "구매확인서", "기타"]},
        "help_text": "부가가치세 영세율 적용 사유",
    },

    # Section: validity (유효기간)
    {
        "field_key": "validity_date", "field_label": "유효기간 만료일",
        "field_type": "date", "field_order": 11, "is_required": True, "is_critical": False,
        "section": "validity", "placeholder": "2026-04-30",
        "help_text": "이 기한 내에 물품 인도가 완료되어야 영세율 적용 가능",
    },
]

# ============================================================
# 4. 레이아웃
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "left": {"panel": "DocViewerPanel", "width": "40%"},
    "center": {"panel": "FormPanel", "width": "60%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "FormPanel"},
        {"name": "구매확인서", "panel": "DocViewerPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 1종
# ============================================================

# ── Scenario 1: NCS / staff — 수출용 원재료 구매 (내국신용장 기반 영세율) ──

_NCS_REF_DOCS = [
    {
        "doc_type": "PURCHASE_CERT",
        "doc_name": "구매확인서 (별지 제13-1호)",
        "data": {
            "cert_no": "PC-2026-001",
            "issue_date": "2026-03-15",
            "exporter": {
                "name": "한양식품 주식회사",
                "representative": "최영호",
                "business_no": "107-86-45231",
                "address": "서울특별시 서초구 양재대로 15, 8층",
                "tel": "02-3456-7890",
            },
            "supplier": {
                "name": "부산수산가공 주식회사",
                "representative": "박해준",
                "business_no": "602-81-33210",
                "address": "부산광역시 사하구 다대로 220",
                "tel": "051-234-5678",
            },
            "goods": {
                "description": "냉동 흑새우 (Black Tiger Shrimp, Raw, Shell-on)",
                "hs_code": "0306.17-0000",
                "specification": "규격: 16/20 (1파운드당 16~20마리), IQF 개별급속냉동",
                "quantity": 5000,
                "unit": "KG",
                "unit_price": 9000,
                "amount": 45000000,
                "currency": "KRW",
            },
            "local_lc": {
                "lc_no": "LCA-2026-KB-001",
                "issuing_bank": "국민은행 서초기업금융센터",
                "issue_date": "2026-03-12",
                "expiry_date": "2026-04-30",
            },
            "zero_rate": {
                "basis": "내국신용장",
                "legal_basis": "부가가치세법 제11조 제1항 제2호",
                "note": "수출용 원재료 공급에 따른 영세율 적용",
            },
            "validity": {
                "from_date": "2026-03-15",
                "to_date": "2026-04-30",
                "delivery_place": "부산항 냉동창고 (부산 감천항로 38)",
            },
            "purpose": "수출용 냉동새우 가공품 제조를 위한 원재료 구매",
            "export_destination": "일본 (J-Mart Co., Ltd.)",
        },
    },
]

_NCS_ANSWER_KEYS = {
    "cert_no": "PC-2026-001",
    "issue_date": "2026-03-15",
    "exporter_name": "한양식품 주식회사",
    "supplier_name": "부산수산가공 주식회사",
    "product_name": "냉동 흑새우 (Black Tiger Shrimp, Raw, Shell-on)",
    "hs_code": "0306.17-0000",
    "quantity": 5000,
    "amount": 45000000,
    "local_lc_no": "LCA-2026-KB-001",
    "zero_rate_basis": "내국신용장",
    "validity_date": "2026-04-30",
}

_NCS_TASK_DATA = {
    "exporter_company": "한양식품 주식회사",
    "supplier_company": "부산수산가공 주식회사",
    "product_name": "냉동 흑새우 (Black Tiger Shrimp, Raw, Shell-on)",
    "transaction_type": "내국신용장 기반 국내 구매",
    "zero_rate_basis": "내국신용장",
    "currency": "KRW",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "구매확인서 잘 작성했어요. 영세율 근거도 맞고, 금액도 정확하네요. 이거 세무서 제출하면 되겠어요.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "영세율 근거가 좀 다른 것 같은데? 내국신용장 기반이면 '내국신용장'으로 선택해야 해. 다시 한번 확인해봐.",
    },
    "major_error": {
        "from": "김과장",
        "text": "구매확인서 기본 정보가 많이 틀려있어. 공급자와 수출자를 혼동한 것 같은데? 구매확인서를 다시 꼼꼼히 읽어봐.",
    },
}

# ── 시나리오 1종 ──

SCENARIOS = [
    # NCS / staff — 내국신용장 기반 영세율, 수출용 냉동새우 원재료
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "구매확인서 작성 — NCS/사원 (내국신용장)",
        "scenario_text": (
            "한양식품 수출팀에서 근무 중이다. 김과장이 '우리가 일본에 수출하는 냉동새우 가공품 있잖아. "
            "그 원재료로 쓸 냉동새우를 부산수산가공에서 구매하기로 했는데, "
            "내국신용장 기반으로 영세율 적용받으려면 구매확인서를 작성해야 해요. "
            "참조문서 보고 구매확인서 양식 작성해주세요. 수출자랑 공급자 헷갈리지 말고, "
            "내국신용장 번호랑 유효기간도 정확하게 넣어야 해요.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _NCS_TASK_DATA,
        "reference_docs": _NCS_REF_DOCS,
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
    },
]

# ============================================================
# 6. 데이터 플로우 없음 (구매확인서는 단독 문서)
# ============================================================


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 PURCHASE_CERT_001 관련 데이터 삭제 (idempotent) ──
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
              f"0플로우 (단독 문서)")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
