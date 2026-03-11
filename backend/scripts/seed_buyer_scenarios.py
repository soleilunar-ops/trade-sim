"""Step 4.2: BUYER_001 시드 — 2 시나리오 + 24 가이드텍스트 + 2 필드매핑.

바이어 선별+팔로업 — EmailEditorPanel + DocViewerPanel(명함).
리디자인: 명함 5장 중 적합한 바이어를 선별하고 팔로업 이메일 작성.
2종: NCS(베트남 주방용품 바이어 5장), 대기업(중국 반도체 바이어 5장).
실행: docker-compose exec backend python -m scripts.seed_buyer_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "BUYER_001"

# ============================================================
# 1. 가이드 텍스트: 8 필드 × 3 레벨 = 24개
# ============================================================

GUIDE_TEXTS = [
    # company_name
    {"field_key": "company_name", "guide_level": 3,
     "guide_text": "선별한 바이어의 회사명을 입력하세요. 명함에 있는 정식 영문 회사명을 기재합니다. 시장조사 결과(대상 국가, 품목)에 부합하는 바이어를 선택하세요."},
    {"field_key": "company_name", "guide_level": 2,
     "guide_text": "명함의 정식 영문 회사명. 시장조사 대상 국가/품목 부합 바이어 선택."},
    {"field_key": "company_name", "guide_level": 1,
     "guide_text": "바이어 회사명"},

    # contact_name
    {"field_key": "contact_name", "guide_level": 3,
     "guide_text": "바이어 담당자 이름을 입력하세요. 명함에 기재된 이름을 그대로 입력합니다. Purchasing/Import 담당자가 우선입니다."},
    {"field_key": "contact_name", "guide_level": 2,
     "guide_text": "명함의 담당자 이름. Purchasing/Import 담당 우선."},
    {"field_key": "contact_name", "guide_level": 1,
     "guide_text": "담당자명"},

    # country
    {"field_key": "country", "guide_level": 3,
     "guide_text": "바이어 소재 국가를 입력하세요. 시장조사에서 분석한 대상 국가의 바이어인지 확인합니다. 명함 주소에서 국가를 확인할 수 있습니다."},
    {"field_key": "country", "guide_level": 2,
     "guide_text": "명함 주소에서 확인. 시장조사 대상 국가 일치 여부 확인."},
    {"field_key": "country", "guide_level": 1,
     "guide_text": "소재 국가"},

    # product_interest
    {"field_key": "product_interest", "guide_level": 3,
     "guide_text": "바이어가 관심 있는 품목을 입력하세요. 명함의 회사 업종, 전시회에서 나눈 대화 내용 등에서 파악합니다. 자사 제품과의 매칭도를 고려하세요."},
    {"field_key": "product_interest", "guide_level": 2,
     "guide_text": "명함 업종/전시회 대화에서 파악. 자사 제품 매칭도 고려."},
    {"field_key": "product_interest", "guide_level": 1,
     "guide_text": "관심 품목"},

    # annual_volume
    {"field_key": "annual_volume", "guide_level": 3,
     "guide_text": "바이어의 예상 연간 거래량을 입력하세요. 전시회 상담 시 언급된 수량이나 명함 뒷면 메모를 참고합니다. 모르면 업체 규모에서 추정합니다."},
    {"field_key": "annual_volume", "guide_level": 2,
     "guide_text": "상담 시 언급 수량 또는 업체 규모 추정."},
    {"field_key": "annual_volume", "guide_level": 1,
     "guide_text": "예상 연간 거래량"},

    # credit_rating
    {"field_key": "credit_rating", "guide_level": 3,
     "guide_text": "바이어의 신용 등급을 평가하세요. 회사 규모, 업력, 거래 이력, 대금 결제 조건 선호 등을 종합적으로 판단합니다. A(우량)~D(주의) 중 선택합니다."},
    {"field_key": "credit_rating", "guide_level": 2,
     "guide_text": "회사 규모/업력/결제조건으로 종합 판단. A~D 선택."},
    {"field_key": "credit_rating", "guide_level": 1,
     "guide_text": "신용 등급 평가"},

    # follow_up_status
    {"field_key": "follow_up_status", "guide_level": 3,
     "guide_text": "팔로업 상태를 선택하세요. 바이어 선별 후 이메일을 작성하면 '이메일 발송 대기'를 선택합니다. 이미 발송했으면 해당 상태를 선택하세요."},
    {"field_key": "follow_up_status", "guide_level": 2,
     "guide_text": "팔로업 진행 상태 선택. 이메일 작성 후 '이메일 발송 대기'."},
    {"field_key": "follow_up_status", "guide_level": 1,
     "guide_text": "팔로업 상태"},

    # selection_reason
    {"field_key": "selection_reason", "guide_level": 3,
     "guide_text": "이 바이어를 선별한 사유를 작성하세요. 왜 5장의 명함 중 이 바이어가 적합한지 구체적으로 설명합니다. 국가, 품목 매칭, 거래 규모, 신용도, 성장 가능성 등을 근거로 제시하세요."},
    {"field_key": "selection_reason", "guide_level": 2,
     "guide_text": "5장 중 선택 근거: 국가/품목 매칭, 거래 규모, 신용도, 성장 가능성."},
    {"field_key": "selection_reason", "guide_level": 1,
     "guide_text": "선별 사유 작성"},
]

# ============================================================
# 2. 필드 매핑: MARKET_001 → BUYER_001 (context)
# ============================================================

FIELD_MAPPINGS = [
    {"task_id": TASK_ID, "field_key": "country",
     "source_doc": "MARKET_DATA", "source_field": "country",
     "highlight_color": "blue"},
    {"task_id": TASK_ID, "field_key": "product_interest",
     "source_doc": "MARKET_DATA", "source_field": "target_product",
     "highlight_color": "green"},
]

# ============================================================
# 3. 시나리오 2종 (NCS / 대기업)
# ============================================================

# ── NCS: 베트남 주방용품 바이어 선별 ──
_NCS_SCENARIO = {
    "task_id": TASK_ID, "tier": "ncs", "career_level": "staff",
    "scenario_name": "바이어 선별 — 베트남 주방용품",
    "scenario_text": (
        "한성키친웨어 수출팀. 지난주 호치민 소비재 전시회에 다녀왔다. "
        "김과장이 명함 5장을 건네며 말했다. "
        "\"전시회에서 받은 명함인데, 이 중에서 우리 제품에 맞는 바이어를 골라서 "
        "팔로업 이메일 보내줘. 왜 그 바이어를 선택했는지 사유도 정리해줘. "
        "이메일은 간단한 회사 소개와 제품 카탈로그 송부 내용으로 쓰면 돼.\""
    ),
    "situation_from": "manager", "time_pressure": False, "difficulty": 2,
    "version": "1.0", "industry": None,
    "task_specific_data": {
        "exhibition": "호치민 소비재 전시회 2026",
        "cards_count": 5,
        "product_category": "스테인리스 주방용품",
        "target_market": "베트남",
        "email_purpose": "전시회 후 팔로업 — 회사 소개 + 카탈로그 송부",
    },
    "reference_docs": [
        {"doc_type": "BUSINESS_CARD", "doc_name": "명함 1 — VN Home Supplies Co., Ltd.",
         "data": {
             "company": "VN Home Supplies Co., Ltd.",
             "name": "Nguyen Van Minh",
             "title": "Purchasing Manager",
             "country": "Vietnam",
             "city": "Ho Chi Minh City",
             "email": "minh@vnhomesupplies.vn",
             "phone": "+84-28-3821-XXXX",
             "industry": "Home & Kitchenware Distribution",
             "note": "전시회 부스 방문, 스테인리스 프라이팬에 관심. 연간 수입량 약 5만 개.",
         }},
        {"doc_type": "BUSINESS_CARD", "doc_name": "명함 2 — Saigon Cookware Trading",
         "data": {
             "company": "Saigon Cookware Trading",
             "name": "Tran Thi Lan",
             "title": "Import Director",
             "country": "Vietnam",
             "city": "Ho Chi Minh City",
             "email": "lan.tran@saigoncookware.com",
             "phone": "+84-28-3822-XXXX",
             "industry": "Kitchenware Import & Wholesale",
             "note": "프리미엄 주방용품 전문. 한국 브랜드 선호. 연간 매출 약 200만 달러.",
         }},
        {"doc_type": "BUSINESS_CARD", "doc_name": "명함 3 — Bangkok Home Center",
         "data": {
             "company": "Bangkok Home Center Co., Ltd.",
             "name": "Somchai Pattana",
             "title": "General Manager",
             "country": "Thailand",
             "city": "Bangkok",
             "email": "somchai@bangkokhome.co.th",
             "phone": "+66-2-123-XXXX",
             "industry": "Home Appliances Retail Chain",
             "note": "태국 전국 50개 매장. 주방용품 취급하나 대형 가전 위주.",
         }},
        {"doc_type": "BUSINESS_CARD", "doc_name": "명함 4 — Manila Kitchen World",
         "data": {
             "company": "Manila Kitchen World Inc.",
             "name": "Maria Santos",
             "title": "Procurement Staff",
             "country": "Philippines",
             "city": "Manila",
             "email": "maria@manilakitchen.ph",
             "phone": "+63-2-8234-XXXX",
             "industry": "Kitchen Equipment Import",
             "note": "업소용 주방기기 위주. 가정용 관심 낮음.",
         }},
        {"doc_type": "BUSINESS_CARD", "doc_name": "명함 5 — Hanoi Housewares JSC",
         "data": {
             "company": "Hanoi Housewares JSC",
             "name": "Le Duc Anh",
             "title": "Business Development",
             "country": "Vietnam",
             "city": "Hanoi",
             "email": "ducanh@hanoihousewares.vn",
             "phone": "+84-24-3756-XXXX",
             "industry": "Housewares Distribution (North Vietnam)",
             "note": "북부 베트남 유통망 보유. 최근 한국 주방용품 수입 시작. 소량 시작 희망.",
         }},
    ],
    "answer_keys": {
        "company_name": "Saigon Cookware Trading",
        "contact_name": "Tran Thi Lan",
        "country": "Vietnam",
        "product_interest": "프리미엄 스테인리스 주방용품",
        "annual_volume": "약 200만 달러 규모 (프리미엄 주방용품 전문)",
        "credit_rating": "A (우량)",
        "follow_up_status": "이메일 발송 대기",
        "selection_reason": "1. 대상 국가(베트남) 소재 바이어\n2. 주방용품 수입 전문 (Kitchenware Import & Wholesale)\n3. 한국 브랜드 선호 언급 — 자사 제품과 높은 매칭도\n4. 연간 매출 약 200만 달러로 안정적 거래 규모\n5. Import Director 직책 — 의사결정권자 직접 접촉 가능",
    },
    "events": [
        {"trigger": "on_load", "type": "info",
         "text": "김과장: \"전시회 명함 5장이야. 잘 살펴보고 적합한 바이어 골라서 팔로업해줘.\"",
         "requires_response": False},
    ],
    "feedbacks": {
        "normal": {"from": "김과장", "text": "좋은 선택이야. 사이공 쿡웨어는 한국 브랜드를 좋아하니까 잘 맞을 거야. 이메일도 깔끔하네. 보내자."},
        "minor_error": {"from": "김과장", "text": "바이어 선택은 괜찮은데, 선별 사유를 좀 더 구체적으로 써줘. 왜 이 업체인지 윗선에 설명할 수 있어야 해."},
        "major_error": {"from": "김과장", "text": "이 바이어가 맞아? 우리 타겟 시장이랑 안 맞는 것 같은데. 명함을 다시 살펴보고 적합한 바이어를 골라줘."},
    },
}

# ── Large Corp: 중국 반도체 바이어 선별 ──
_LARGE_SCENARIO = {
    "task_id": TASK_ID, "tier": "large_corp", "career_level": "staff",
    "scenario_name": "바이어 선별 — 중국 반도체",
    "scenario_text": (
        "코어세미 해외영업팀. 지난달 심천 전자전에 참가했다. "
        "이차장이 명함 5장을 내밀며 말했다. "
        "\"심천에서 받은 건데, DDR5 모듈 관심 있는 업체 골라서 "
        "정식 거래 제안 이메일 보내. 왜 선택했는지도 보고서에 넣어야 하니까 "
        "사유도 꼼꼼히 정리해줘. 이메일은 영문으로.\""
    ),
    "situation_from": "manager", "time_pressure": False, "difficulty": 3,
    "version": "1.0", "industry": "반도체",
    "task_specific_data": {
        "exhibition": "심천 전자전 (China Electronics Fair) 2026",
        "cards_count": 5,
        "product_category": "DDR5 SDRAM 메모리 모듈",
        "target_market": "중국",
        "email_purpose": "거래 제안 — 제품 소개 + 샘플 제공 제안",
    },
    "reference_docs": [
        {"doc_type": "BUSINESS_CARD", "doc_name": "명함 1 — Shenzhen TechParts Co., Ltd.",
         "data": {
             "company": "Shenzhen TechParts Co., Ltd.",
             "name": "Zhang Wei",
             "title": "Procurement Director",
             "country": "China",
             "city": "Shenzhen",
             "email": "zhangwei@sztechparts.cn",
             "phone": "+86-755-8321-XXXX",
             "industry": "Electronic Components Distribution",
             "note": "반도체 부품 유통 전문. DDR5 모듈 대량 구매 관심. 연간 구매 500만 달러 이상.",
         }},
        {"doc_type": "BUSINESS_CARD", "doc_name": "명함 2 — Guangzhou Electronics Mall",
         "data": {
             "company": "Guangzhou Electronics Mall",
             "name": "Chen Xiao Ming",
             "title": "Store Manager",
             "country": "China",
             "city": "Guangzhou",
             "email": "chenxm@gzelectronics.cn",
             "phone": "+86-20-8765-XXXX",
             "industry": "Consumer Electronics Retail",
             "note": "소매 전자제품 매장. 부품 거래보다는 완제품 위주.",
         }},
        {"doc_type": "BUSINESS_CARD", "doc_name": "명함 3 — Beijing CloudServer Tech",
         "data": {
             "company": "Beijing CloudServer Technology Co., Ltd.",
             "name": "Li Jun",
             "title": "VP of Supply Chain",
             "country": "China",
             "city": "Beijing",
             "email": "lijun@cloudservertech.cn",
             "phone": "+86-10-6543-XXXX",
             "industry": "Server & Cloud Computing",
             "note": "서버 제조사. DDR5 수요 급증 중. 미국산 대체 공급처 물색 중. 연간 메모리 구매 2,000만 달러.",
         }},
        {"doc_type": "BUSINESS_CARD", "doc_name": "명함 4 — Taiwan Semiconductor Supply",
         "data": {
             "company": "Taiwan Semiconductor Supply Corp.",
             "name": "Wang Chih-Ming",
             "title": "Sales Manager",
             "country": "Taiwan",
             "city": "Taipei",
             "email": "wangcm@twsemiconductor.tw",
             "phone": "+886-2-2712-XXXX",
             "industry": "Semiconductor Trading",
             "note": "경쟁사 (반도체 트레이딩). 바이어가 아닌 셀러.",
         }},
        {"doc_type": "BUSINESS_CARD", "doc_name": "명함 5 — Chengdu Digital Systems",
         "data": {
             "company": "Chengdu Digital Systems Co., Ltd.",
             "name": "Zhao Rui",
             "title": "Technical Manager",
             "country": "China",
             "city": "Chengdu",
             "email": "zhaorui@cddigital.cn",
             "phone": "+86-28-8532-XXXX",
             "industry": "Industrial Automation Equipment",
             "note": "산업용 자동화 장비. 메모리 사용량 적음. 관심 낮음.",
         }},
    ],
    "answer_keys": {
        "company_name": "Beijing CloudServer Technology Co., Ltd.",
        "contact_name": "Li Jun",
        "country": "China",
        "product_interest": "DDR5 SDRAM 메모리 모듈 (서버용)",
        "annual_volume": "연간 메모리 구매 약 2,000만 달러",
        "credit_rating": "A (우량)",
        "follow_up_status": "이메일 발송 대기",
        "selection_reason": "1. 대상 국가(중국) 소재 바이어\n2. 서버 제조사로 DDR5 수요 급증 중 — 자사 핵심 제품과 완벽 매칭\n3. 미국산 대체 공급처 물색 중 — 한국산 수요 확대 기회\n4. 연간 메모리 구매 2,000만 달러로 대규모 거래 가능\n5. VP of Supply Chain 직책 — 구매 의사결정권자 직접 접촉",
    },
    "events": [
        {"trigger": "on_load", "type": "info",
         "text": "이차장: \"심천 전자전 명함 5장이야. DDR5 수요가 있는 업체를 잘 골라봐.\"",
         "requires_response": False},
    ],
    "feedbacks": {
        "normal": {"from": "이차장", "text": "베이징 클라우드서버, 좋은 선택이야. 서버 DDR5 수요가 엄청나거든. 이메일 보내고 반응 보자."},
        "minor_error": {"from": "이차장", "text": "바이어 방향은 괜찮은데, 선별 사유에 거래 규모나 시장 맥락을 더 넣어야 해. 상무님 보고서에 들어가는 거니까."},
        "major_error": {"from": "이차장", "text": "이 업체는 우리 제품이랑 안 맞아. 명함을 다시 보고 DDR5 수요가 실제로 있는 바이어를 골라줘."},
    },
}

SCENARIOS = [_NCS_SCENARIO, _LARGE_SCENARIO]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 삭제 ──
        ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == TASK_ID)
        )).scalars().all()
        if ids:
            await db.execute(delete(TaskResult).where(TaskResult.scenario_id.in_(ids)))
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()

        # ── 2. 가이드 텍스트 ──
        for gt in GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        await db.flush()

        # ── 3. 필드 매핑 ──
        for fm in FIELD_MAPPINGS:
            db.add(TaskFieldMapping(**fm))
        await db.flush()

        # ── 4. 시나리오 ──
        for s in SCENARIOS:
            db.add(Scenario(**s))
        await db.flush()

        await db.commit()
        print(f"🎉 {TASK_ID} 시딩 완료! GuideTexts:{len(GUIDE_TEXTS)}, FieldMappings:{len(FIELD_MAPPINGS)}, Scenarios:{len(SCENARIOS)}")


if __name__ == "__main__":
    asyncio.run(seed())
