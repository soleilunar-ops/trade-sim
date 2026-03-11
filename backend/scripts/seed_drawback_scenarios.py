"""DRAWBACK_001 완전체 시드 — 3 시나리오 + 24 가이드텍스트 + 2 필드매핑.

관세환급(간이정액환급) 태스크.
레이아웃: CalcPanel(60%) + DocViewerPanel(40%) — seed_phase4.py에서 이미 등록됨.

실행: docker-compose exec backend python -m scripts.seed_drawback_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult


# ============================================================
# 1. 가이드 텍스트: 8 필드 x 3 레벨 = 24개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

DRAWBACK_GUIDE_TEXTS = [
    # declaration_no
    {"field_key": "declaration_no", "guide_level": 3,
     "guide_text": "수출신고필증의 신고번호를 입력하세요. 'E-연도-일련번호-00' 형식입니다 (예: E-2026-123456-00). 수출신고필증 상단에 있으며, 관세환급 신청 시 반드시 필요합니다. 신고번호가 틀리면 환급이 반려됩니다."},
    {"field_key": "declaration_no", "guide_level": 2,
     "guide_text": "수출신고필증 상단 신고번호. E-연도-번호-00 형식."},
    {"field_key": "declaration_no", "guide_level": 1,
     "guide_text": "신고필증 참조"},

    # export_date
    {"field_key": "export_date", "guide_level": 3,
     "guide_text": "수출신고필증에 기재된 수출일자를 입력하세요. 선적일(B/L 일자)과 동일하거나 가까운 날짜입니다. 환급 신청은 수출일로부터 2년 이내에 해야 합니다. 날짜 형식에 맞게 정확히 기재하세요."},
    {"field_key": "export_date", "guide_level": 2,
     "guide_text": "수출신고필증 수출일. 환급 신청 기한 2년."},
    {"field_key": "export_date", "guide_level": 1,
     "guide_text": "신고필증 수출일"},

    # hs_code
    {"field_key": "hs_code", "guide_level": 3,
     "guide_text": "수출 물품의 HS코드를 입력하세요 (예: 7323.93.0000). 간이정액환급률표에서 해당 HS코드의 환급률을 조회해야 합니다. HS코드 4자리(호) 기준으로 환급률이 결정되며, 수출신고필증의 HS코드와 반드시 일치해야 합니다."},
    {"field_key": "hs_code", "guide_level": 2,
     "guide_text": "수출신고필증 HS코드. 간이정액환급률표 4자리 기준."},
    {"field_key": "hs_code", "guide_level": 1,
     "guide_text": "환급률표 HS코드 확인"},

    # export_amount_krw
    {"field_key": "export_amount_krw", "guide_level": 3,
     "guide_text": "수출금액을 원화(KRW)로 입력하세요. CI의 수출 총액을 수출일 기준 환율로 환산한 금액입니다. 수출신고필증의 원화 환산 금액을 참조하세요. 간이정액환급 한도 계산의 기준이 됩니다."},
    {"field_key": "export_amount_krw", "guide_level": 2,
     "guide_text": "수출신고필증 원화 금액. CI 금액의 원화 환산."},
    {"field_key": "export_amount_krw", "guide_level": 1,
     "guide_text": "원화 수출액"},

    # drawback_rate
    {"field_key": "drawback_rate", "guide_level": 3,
     "guide_text": "간이정액환급률표에서 해당 HS코드의 환급률(원/KG)을 조회하여 입력하세요. 관세청 홈페이지 또는 관세환급 시스템에서 확인 가능합니다. HS코드 4자리(호)별로 정해진 단위당 환급률이며, 환급액 계산의 핵심 항목입니다."},
    {"field_key": "drawback_rate", "guide_level": 2,
     "guide_text": "간이정액환급률표 조회. HS코드 4자리 기준 원/KG."},
    {"field_key": "drawback_rate", "guide_level": 1,
     "guide_text": "환급률표 참조"},

    # export_weight_kg
    {"field_key": "export_weight_kg", "guide_level": 3,
     "guide_text": "수출 물품의 총 중량(KG)을 입력하세요. 수출신고필증 또는 Packing List에 기재된 순중량(Net Weight)을 기준으로 합니다. 간이정액환급은 '환급률(원/KG) x 중량(KG)'으로 환급액을 계산하므로 정확한 중량 입력이 중요합니다."},
    {"field_key": "export_weight_kg", "guide_level": 2,
     "guide_text": "수출신고필증/PL 순중량. 환급액 = 환급률 x 중량."},
    {"field_key": "export_weight_kg", "guide_level": 1,
     "guide_text": "순중량(KG)"},

    # drawback_amount
    {"field_key": "drawback_amount", "guide_level": 3,
     "guide_text": "환급액은 '간이정액환급률(원/KG) x 수출 중량(KG)'으로 자동 계산됩니다. 단, 환급 한도(수출금액의 일정 비율)를 초과할 수 없으므로 한도 확인이 필요합니다. 계산 결과가 맞는지 환급률과 중량을 다시 확인하세요."},
    {"field_key": "drawback_amount", "guide_level": 2,
     "guide_text": "자동 계산 (환급률 x 중량). 환급 한도 확인."},
    {"field_key": "drawback_amount", "guide_level": 1,
     "guide_text": "자동 계산"},

    # application_date
    {"field_key": "application_date", "guide_level": 3,
     "guide_text": "환급 신청일을 입력하세요. 수출일로부터 2년 이내여야 하며, 가급적 수출 후 빠른 시일 내에 신청하는 것이 좋습니다. 월별 또는 분기별로 일괄 신청하는 회사도 있으므로 사내 환급 신청 주기를 확인하세요."},
    {"field_key": "application_date", "guide_level": 2,
     "guide_text": "수출일 2년 이내. 사내 신청 주기 확인."},
    {"field_key": "application_date", "guide_level": 1,
     "guide_text": "신청일"},
]


# ============================================================
# 2. 필드 매핑: DRAWBACK_001 필드 <- CI_001 참조 출처
# ============================================================

DRAWBACK_FIELD_MAPPINGS = [
    {"field_key": "export_amount_krw", "source_doc": "CI", "source_field": "total_amount", "highlight_color": "orange"},
    {"field_key": "hs_code",           "source_doc": "CI", "source_field": "hs_code",      "highlight_color": "blue"},
]


# ============================================================
# 3. 시나리오: 3 Tier x 1 Career Level (staff) = 3개
# ============================================================

def _make_scenario(tier, career, name, text, situation_from, time_pressure,
                   difficulty, industry, task_data, ref_docs, answer_keys, events, feedbacks):
    return {
        "task_id": "DRAWBACK_001",
        "tier": tier,
        "career_level": career,
        "scenario_name": name,
        "scenario_text": text,
        "situation_from": situation_from,
        "time_pressure": time_pressure,
        "difficulty": difficulty,
        "version": "1.0",
        "industry": industry,
        "task_specific_data": task_data,
        "reference_docs": ref_docs,
        "answer_keys": answer_keys,
        "events": events,
        "feedbacks": feedbacks,
    }


# ── NCS (베트남 주방용품) — 한성키친웨어 ──

_NCS_REF_DOCS = [
    {
        "doc_type": "EXPORT_DECLARATION",
        "doc_name": "수출신고필증 E-2026-123456-00",
        "data": {
            "declaration_no": "E-2026-123456-00",
            "export_date": "2026-04-05",
            "exporter": "한성키친웨어 주식회사",
            "buyer": "VN Home Supplies Co., Ltd.",
            "product_name": "Stainless Steel Frying Pan 28cm",
            "hs_code": "7323.93.0000",
            "quantity": 5000,
            "net_weight_kg": 5750,
            "export_amount_usd": 42500.00,
            "exchange_rate": 1350.00,
            "export_amount_krw": 57375000,
        },
    },
    {
        "doc_type": "DRAWBACK_RATE_TABLE",
        "doc_name": "간이정액환급률표 (발췌)",
        "data": {
            "description": "관세청 고시 간이정액환급률표",
            "effective_date": "2026-01-01",
            "entries": [
                {"hs_code": "7323.93", "product": "스테인리스강제 식탁·주방용품", "rate_per_kg": 180, "unit": "원/KG"},
                {"hs_code": "7323.94", "product": "철강제 식탁·주방용품 (에나멜)", "rate_per_kg": 150, "unit": "원/KG"},
                {"hs_code": "7323.99", "product": "기타 철강제 식탁·주방용품", "rate_per_kg": 120, "unit": "원/KG"},
            ],
        },
    },
    {
        "doc_type": "CI",
        "doc_name": "Commercial Invoice CI-2026-018",
        "data": {
            "invoice_no": "CI-2026-018",
            "exporter_name": "Hansung Kitchenware Co., Ltd.",
            "buyer_name": "VN Home Supplies Co., Ltd.",
            "product_name": "Stainless Steel Frying Pan 28cm, Model HK-FP28",
            "hs_code": "7323.93.0000",
            "quantity": 5000,
            "unit_price": 8.50,
            "total_amount": 42500.00,
            "currency": "USD",
        },
    },
]

_NCS_ANSWER_KEYS = {
    "declaration_no": "E-2026-123456-00",
    "export_date": "2026-04-05",
    "hs_code": "7323.93.0000",
    "export_amount_krw": 57375000,
    "drawback_rate": 180,
    "export_weight_kg": 5750,
    "drawback_amount": 1035000,
    "application_date": "2026-04-15",
}

_NCS_TASK_DATA = {
    "seller_company": "한성키친웨어 주식회사",
    "seller_company_en": "Hansung Kitchenware Co., Ltd.",
    "buyer_company": "VN Home Supplies Co., Ltd.",
    "buyer_country": "Vietnam",
    "product_name": "스테인리스 프라이팬 28cm (HK-FP28)",
    "product_name_en": "Stainless Steel Frying Pan 28cm",
    "drawback_type": "간이정액환급",
    "calculation_note": "환급액 = 간이정액환급률(180원/KG) x 수출중량(5,750KG) = 1,035,000원",
}


# ── Large Corp (중국 반도체) — 코어세미 ──

_LARGE_REF_DOCS = [
    {
        "doc_type": "EXPORT_DECLARATION",
        "doc_name": "수출신고필증 E-2026-789012-00",
        "data": {
            "declaration_no": "E-2026-789012-00",
            "export_date": "2026-04-20",
            "exporter": "코어세미 주식회사",
            "buyer": "Shanghai Digital Technology Co., Ltd.",
            "product_name": "DDR5 SDRAM Module 16GB",
            "hs_code": "8542.32.0000",
            "quantity": 10000,
            "net_weight_kg": 750,
            "export_amount_usd": 450000.00,
            "exchange_rate": 1350.00,
            "export_amount_krw": 607500000,
        },
    },
    {
        "doc_type": "DRAWBACK_RATE_TABLE",
        "doc_name": "간이정액환급률표 (발췌)",
        "data": {
            "description": "관세청 고시 간이정액환급률표",
            "effective_date": "2026-01-01",
            "entries": [
                {"hs_code": "8542.31", "product": "프로세서 및 컨트롤러", "rate_per_kg": 22500, "unit": "원/KG"},
                {"hs_code": "8542.32", "product": "메모리 (DRAM/SRAM/Flash)", "rate_per_kg": 22500, "unit": "원/KG"},
                {"hs_code": "8542.33", "product": "증폭기", "rate_per_kg": 18000, "unit": "원/KG"},
                {"hs_code": "8542.39", "product": "기타 전자집적회로", "rate_per_kg": 15000, "unit": "원/KG"},
            ],
        },
    },
    {
        "doc_type": "CI",
        "doc_name": "Commercial Invoice CI-2026-042",
        "data": {
            "invoice_no": "CI-2026-042",
            "exporter_name": "KoreSemi Inc.",
            "buyer_name": "Shanghai Digital Technology Co., Ltd.",
            "product_name": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800",
            "hs_code": "8542.32.0000",
            "quantity": 10000,
            "unit_price": 45.00,
            "total_amount": 450000.00,
            "currency": "USD",
        },
    },
]

_LARGE_ANSWER_KEYS = {
    "declaration_no": "E-2026-789012-00",
    "export_date": "2026-04-20",
    "hs_code": "8542.32.0000",
    "export_amount_krw": 607500000,
    "drawback_rate": 22500,
    "export_weight_kg": 750,
    "drawback_amount": 16875000,
    "application_date": "2026-04-30",
}

_LARGE_TASK_DATA = {
    "seller_company": "코어세미 주식회사",
    "seller_company_en": "KoreSemi Inc.",
    "buyer_company": "Shanghai Digital Technology Co., Ltd.",
    "buyer_country": "China",
    "product_name": "DDR5 SDRAM 모듈 16GB (KS-D5-16G-4800)",
    "product_name_en": "DDR5 SDRAM Module 16GB",
    "drawback_type": "간이정액환급",
    "calculation_note": "환급액 = 간이정액환급률(22,500원/KG) x 수출중량(750KG) = 16,875,000원",
}


# ── Small Corp (일본 화장품) — K-뷰티랩 ──

_SMALL_REF_DOCS = [
    {
        "doc_type": "EXPORT_DECLARATION",
        "doc_name": "수출신고필증 E-2026-345678-00",
        "data": {
            "declaration_no": "E-2026-345678-00",
            "export_date": "2026-04-10",
            "exporter": "케이뷰티랩 주식회사",
            "buyer": "Tokyo Beauty Import Inc.",
            "product_name": "Premium Sheet Mask Set",
            "hs_code": "3304.99.0000",
            "quantity": 10000,
            "net_weight_kg": 1200,
            "export_amount_usd": 32000.00,
            "exchange_rate": 1350.00,
            "export_amount_krw": 43200000,
        },
    },
    {
        "doc_type": "DRAWBACK_RATE_TABLE",
        "doc_name": "간이정액환급률표 (발췌)",
        "data": {
            "description": "관세청 고시 간이정액환급률표",
            "effective_date": "2026-01-01",
            "entries": [
                {"hs_code": "3304.10", "product": "입술 화장용 제품류", "rate_per_kg": 680, "unit": "원/KG"},
                {"hs_code": "3304.20", "product": "눈 화장용 제품류", "rate_per_kg": 720, "unit": "원/KG"},
                {"hs_code": "3304.91", "product": "파우더류 (압축형 포함)", "rate_per_kg": 650, "unit": "원/KG"},
                {"hs_code": "3304.99", "product": "기타 미용/메이크업 제품류", "rate_per_kg": 828, "unit": "원/KG"},
            ],
        },
    },
    {
        "doc_type": "CI",
        "doc_name": "Commercial Invoice CI-2026-007",
        "data": {
            "invoice_no": "CI-2026-007",
            "exporter_name": "K-Beauty Lab Co., Ltd.",
            "buyer_name": "Tokyo Beauty Import Inc.",
            "product_name": "Premium Sheet Mask Set (10 types x 100ea), Hyaluronic Acid Formula",
            "hs_code": "3304.99.0000",
            "quantity": 10000,
            "unit_price": 3.20,
            "total_amount": 32000.00,
            "currency": "USD",
        },
    },
]

_SMALL_ANSWER_KEYS = {
    "declaration_no": "E-2026-345678-00",
    "export_date": "2026-04-10",
    "hs_code": "3304.99.0000",
    "export_amount_krw": 43200000,
    "drawback_rate": 828,
    "export_weight_kg": 1200,
    "drawback_amount": 993600,
    "application_date": "2026-04-20",
}

_SMALL_TASK_DATA = {
    "seller_company": "케이뷰티랩 주식회사",
    "seller_company_en": "K-Beauty Lab Co., Ltd.",
    "buyer_company": "Tokyo Beauty Import Inc.",
    "buyer_country": "Japan",
    "product_name": "프리미엄 시트 마스크 세트",
    "product_name_en": "Premium Sheet Mask Set (10 types x 100ea)",
    "drawback_type": "간이정액환급",
    "calculation_note": "환급액 = 간이정액환급률(828원/KG) x 수출중량(1,200KG) = 993,600원",
}


# ── 시나리오별 피드백 ──

def _feedbacks_ncs():
    return {
        "normal": {
            "from": "김과장",
            "text": "환급 신청서 확인했어요. 환급률이랑 중량 계산 정확하네요. 이대로 세관에 제출하면 됩니다.",
        },
        "minor_error": {
            "from": "김과장",
            "text": "대부분 맞는데, 수치 확인이 필요한 부분이 있어요. 수출신고필증이랑 환급률표를 한 번 더 대조해보세요.",
        },
        "major_error": {
            "from": "김과장",
            "text": "신고번호가 틀렸거나 환급액 계산이 안 맞아요. 수출신고필증 다시 확인하고, 환급률표에서 HS코드별 단가를 정확히 조회해주세요.",
        },
    }


def _feedbacks_large():
    return {
        "normal": {
            "from": "이차장",
            "text": "환급 신청 데이터 확인 완료. 환급률 적용이 정확합니다. 관세팀에 전달해서 일괄 신청 넣겠습니다.",
        },
        "minor_error": {
            "from": "이차장",
            "text": "수출금액이나 중량 쪽에 확인이 필요해 보여요. ERP 데이터랑 수출신고필증 한 번 더 대조해주세요.",
        },
        "major_error": {
            "from": "이차장",
            "text": "HS코드가 맞지 않거나 환급률 적용이 잘못됐어요. 이대로 제출하면 환급이 반려됩니다. 환급률표 다시 확인하세요.",
        },
    }


def _feedbacks_small():
    return {
        "normal": {
            "from": "박대표",
            "text": "환급 계산 잘 했네. 이거 빨리 신청해서 현금 흐름 좀 맞추자.",
        },
        "minor_error": {
            "from": "박대표",
            "text": "계산은 된 것 같은데, 숫자 좀 다시 확인해봐. 환급금이 생각보다 적은 것 같기도 하고.",
        },
        "major_error": {
            "from": "박대표",
            "text": "이거 환급률이 맞아? HS코드 확인 좀 다시 해봐. 잘못 신청하면 나중에 추징당할 수도 있어.",
        },
    }


# ── 3개 시나리오 생성 (Tier별 staff) ──

DRAWBACK_SCENARIOS = [
    # === NCS (베트남 주방용품) ===
    _make_scenario(
        tier="ncs", career="staff",
        name="관세환급 신청 — NCS/사원",
        text="한성키친웨어 수출팀 신입사원. 지난달 베트남 VN Home Supplies에 스테인리스 프라이팬 5,000개를 수출하고 수출신고필증이 발급되었다. 김과장이 '이번 건 간이정액환급 대상이니까, 수출신고필증이랑 환급률표 보고 환급 신청서 작성해줄래요? CalcPanel에서 환급액 계산하고, 신청서 양식 채워주세요.'라고 지시했다.",
        situation_from="manager", time_pressure=False, difficulty=1, industry=None,
        task_data=_NCS_TASK_DATA, ref_docs=_NCS_REF_DOCS,
        answer_keys=_NCS_ANSWER_KEYS, events=[],
        feedbacks=_feedbacks_ncs(),
    ),

    # === Large Corp (중국 반도체) ===
    _make_scenario(
        tier="large_corp", career="staff",
        name="관세환급 신청 — 대기업/사원",
        text="코어세미 해외영업팀 신입. 상해 Digital Technology에 DDR5 메모리 모듈 10,000개를 수출한 건의 관세환급 처리를 맡았다. 이차장이 '수출신고필증 나왔으니 간이정액환급 신청 준비해. 반도체는 환급률이 높으니까 금액 정확하게 계산해야 해. 환급률표에서 HS코드 확인하고 진행해줘.'라고 말했다.",
        situation_from="manager", time_pressure=False, difficulty=2, industry="반도체",
        task_data=_LARGE_TASK_DATA, ref_docs=_LARGE_REF_DOCS,
        answer_keys=_LARGE_ANSWER_KEYS, events=[],
        feedbacks=_feedbacks_large(),
    ),

    # === Small Corp (일본 화장품) ===
    _make_scenario(
        tier="small_corp", career="staff",
        name="관세환급 신청 — 중소/사원",
        text="K-뷰티랩 수출 담당. 도쿄 Beauty Import에 시트 마스크 세트 10,000개를 수출한 건의 환급 처리를 해야 한다. 박대표가 '수출신고필증 나왔으니 환급 신청 좀 해줘. 간이정액으로 하면 되고, 환급률표 보고 우리 제품 HS코드에 해당하는 단가 찾아서 계산해봐.'라고 말했다.",
        situation_from="manager", time_pressure=False, difficulty=1, industry="화장품",
        task_data=_SMALL_TASK_DATA, ref_docs=_SMALL_REF_DOCS,
        answer_keys=_SMALL_ANSWER_KEYS, events=[],
        feedbacks=_feedbacks_small(),
    ),
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # -- 1. 기존 DRAWBACK_001 관련 데이터 삭제 (task_results FK 먼저) --
        drawback_scenario_ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == "DRAWBACK_001")
        )).scalars().all()
        if drawback_scenario_ids:
            await db.execute(
                delete(TaskResult).where(TaskResult.scenario_id.in_(drawback_scenario_ids))
            )
        await db.execute(delete(Scenario).where(Scenario.task_id == "DRAWBACK_001"))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == "DRAWBACK_001"))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == "DRAWBACK_001"))
        await db.flush()
        print("기존 DRAWBACK_001 시나리오/가이드/매핑 삭제 완료")

        # -- 2. 가이드 텍스트 삽입 --
        for gt in DRAWBACK_GUIDE_TEXTS:
            obj = TaskGuideText(task_id="DRAWBACK_001", **gt)
            db.add(obj)
        await db.flush()
        print(f"TaskGuideTexts: {len(DRAWBACK_GUIDE_TEXTS)}개 추가 (8필드 x 3레벨)")

        # -- 3. 필드 매핑 삽입 --
        for fm in DRAWBACK_FIELD_MAPPINGS:
            obj = TaskFieldMapping(task_id="DRAWBACK_001", **fm)
            db.add(obj)
        await db.flush()
        print(f"TaskFieldMappings: {len(DRAWBACK_FIELD_MAPPINGS)}개 추가")

        # -- 4. 시나리오 삽입 --
        for s_data in DRAWBACK_SCENARIOS:
            scenario = Scenario(**s_data)
            db.add(scenario)
        await db.flush()
        print(f"Scenarios: {len(DRAWBACK_SCENARIOS)}개 추가 (3 Tier x staff)")

        await db.commit()

        # -- 5. 요약 --
        print(f"\nDRAWBACK_001 완전체 시딩 완료!")
        print(f"   TaskGuideTexts: {len(DRAWBACK_GUIDE_TEXTS)}개")
        print(f"   TaskFieldMappings: {len(DRAWBACK_FIELD_MAPPINGS)}개")
        print(f"   Scenarios: {len(DRAWBACK_SCENARIOS)}개")
        print(f"\n시나리오 목록:")
        for s in DRAWBACK_SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")

        # -- 6. 환급액 검증 --
        print(f"\n환급액 계산 검증:")
        for s in DRAWBACK_SCENARIOS:
            ak = s["answer_keys"]
            rate = ak["drawback_rate"]
            weight = ak["export_weight_kg"]
            expected = rate * weight
            actual = ak["drawback_amount"]
            status = "OK" if expected == actual else "MISMATCH"
            print(f"   {s['tier']:12s}: {rate:,}원/KG x {weight:,}KG = {expected:,}원 (기록: {actual:,}원) [{status}]")


if __name__ == "__main__":
    asyncio.run(seed())
