"""Step 4.1: MARKET_001 시드 — 3 시나리오 + 30 가이드텍스트.

해외시장조사 — ReportPanel 중심. 리디자인: "내일 미팅 자료 준비" 시간 압박.
3종: NCS(베트남 주방용품), 대기업(중국 반도체), 중소(일본 화장품).
실행: docker-compose exec backend python -m scripts.seed_market_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "MARKET_001"

# ============================================================
# 1. 가이드 텍스트: 10 필드 × 3 레벨 = 30개
# ============================================================

GUIDE_TEXTS = [
    # target_country
    {"field_key": "target_country", "guide_level": 3,
     "guide_text": "조사 대상 국가명을 입력하세요. 시나리오에서 지정된 국가입니다. 정식 국가명(예: Vietnam, China)을 영문 또는 국문으로 기재합니다."},
    {"field_key": "target_country", "guide_level": 2,
     "guide_text": "시나리오 지정 국가. 정식 명칭 기재."},
    {"field_key": "target_country", "guide_level": 1,
     "guide_text": "대상 국가"},

    # target_product
    {"field_key": "target_product", "guide_level": 3,
     "guide_text": "조사 대상 품목을 입력하세요. 구체적인 품목명과 HS코드 분류를 포함하면 좋습니다. 예: '스테인리스 주방용품 (HS 7323)'."},
    {"field_key": "target_product", "guide_level": 2,
     "guide_text": "품목명 + HS코드 분류 포함 권장."},
    {"field_key": "target_product", "guide_level": 1,
     "guide_text": "대상 품목"},

    # market_size
    {"field_key": "market_size", "guide_level": 3,
     "guide_text": "해당 시장의 규모를 USD 기준으로 작성하세요. KOTRA 해외시장뉴스, 무역협회 통계, 현지 정부 통계 등을 참조합니다. 예: '약 5억 달러 (2025년 기준)'."},
    {"field_key": "market_size", "guide_level": 2,
     "guide_text": "USD 기준 시장 규모. KOTRA/무역협회 통계 참조."},
    {"field_key": "market_size", "guide_level": 1,
     "guide_text": "시장 규모 (USD)"},

    # growth_rate
    {"field_key": "growth_rate", "guide_level": 3,
     "guide_text": "연간 성장률을 기재하세요. 최근 3~5년 평균 성장률이 좋습니다. 출처도 함께 기재하면 보고서 신뢰도가 올라갑니다. 예: '연평균 8.5% (2021~2025)'."},
    {"field_key": "growth_rate", "guide_level": 2,
     "guide_text": "최근 3~5년 평균 성장률. 출처 포함 권장."},
    {"field_key": "growth_rate", "guide_level": 1,
     "guide_text": "연간 성장률"},

    # major_competitors
    {"field_key": "major_competitors", "guide_level": 3,
     "guide_text": "현지 시장의 주요 경쟁사와 경쟁국을 정리하세요. 한국 제품과 경쟁하는 국가(중국, 일본, 현지 등)와 주요 브랜드를 나열합니다. 시장점유율이 있으면 포함하세요."},
    {"field_key": "major_competitors", "guide_level": 2,
     "guide_text": "경쟁국(중국/일본/현지) + 주요 브랜드. 시장점유율 포함."},
    {"field_key": "major_competitors", "guide_level": 1,
     "guide_text": "경쟁사/경쟁국 정리"},

    # entry_barriers
    {"field_key": "entry_barriers", "guide_level": 3,
     "guide_text": "시장 진입 시 장벽을 분석하세요. 관세율, 비관세 장벽(인증/라벨링/위생검역), 유통 구조, 언어/문화 장벽, 현지 규제 등을 항목별로 정리합니다."},
    {"field_key": "entry_barriers", "guide_level": 2,
     "guide_text": "관세/비관세 장벽, 인증, 유통구조, 규제 등 항목별 정리."},
    {"field_key": "entry_barriers", "guide_level": 1,
     "guide_text": "진입 장벽 분석"},

    # tariff_info
    {"field_key": "tariff_info", "guide_level": 3,
     "guide_text": "해당 품목의 관세율과 FTA 혜택을 정리하세요. 기본 관세율, 한-아세안/한-중/한-일 등 FTA 적용 시 관세율, C/O 발급 필요 여부를 포함합니다."},
    {"field_key": "tariff_info", "guide_level": 2,
     "guide_text": "기본 관세율 + FTA 적용 관세율 + C/O 필요 여부."},
    {"field_key": "tariff_info", "guide_level": 1,
     "guide_text": "관세/FTA 정보"},

    # logistics_info
    {"field_key": "logistics_info", "guide_level": 3,
     "guide_text": "물류/운송 관련 정보를 정리하세요. 주요 항구, 운송 소요일, 운임 수준, 내륙 운송 여건 등을 포함합니다. 컨테이너 타입(20ft/40ft)과 FCL/LCL 여부도 참고하세요."},
    {"field_key": "logistics_info", "guide_level": 2,
     "guide_text": "주요 항구, 운송 소요일, 운임 수준 정리."},
    {"field_key": "logistics_info", "guide_level": 1,
     "guide_text": "물류 정보"},

    # recommendation
    {"field_key": "recommendation", "guide_level": 3,
     "guide_text": "시장조사 결과를 바탕으로 진출 전략을 제안하세요. 타겟 고객층, 가격 전략, 유통 채널, 마케팅 방안, 리스크 대응 등을 구체적으로 작성합니다. 상사가 의사결정에 활용할 수 있도록 명확하게 쓰세요."},
    {"field_key": "recommendation", "guide_level": 2,
     "guide_text": "진출 전략: 타겟/가격/유통/마케팅/리스크. 의사결정에 활용 가능하게."},
    {"field_key": "recommendation", "guide_level": 1,
     "guide_text": "진출 전략 제안"},

    # summary
    {"field_key": "summary", "guide_level": 3,
     "guide_text": "보고서 전체 내용을 1~2문단으로 요약하세요. 핵심 수치(시장 규모, 성장률)와 주요 결론(진출 가능성, 권고사항)을 포함합니다. 상사가 이 요약만 읽고도 판단할 수 있어야 합니다."},
    {"field_key": "summary", "guide_level": 2,
     "guide_text": "핵심 수치 + 주요 결론 포함. 요약만으로 판단 가능하게."},
    {"field_key": "summary", "guide_level": 1,
     "guide_text": "보고서 요약"},
]

# ============================================================
# 2. 시나리오 3종 (NCS / 대기업 / 중소)
# ============================================================

# ── NCS: 베트남 주방용품 시장 ──
_NCS_SCENARIO = {
    "task_id": TASK_ID, "tier": "ncs", "career_level": "staff",
    "scenario_name": "해외시장조사 — 베트남 주방용품",
    "scenario_text": (
        "한성키친웨어 수출팀 신입사원. 김과장이 다가와서 말했다. "
        "\"내일 오전에 베트남 시장 진출 관련 팀 미팅이 있어요. "
        "베트남 주방용품 시장 현황 — 시장 규모, 성장률, 경쟁 현황, 관세/FTA 혜택, 진입 장벽 — "
        "을 A4 1~2장 분량으로 정리해서 오늘 퇴근 전까지 보내주세요. "
        "KOTRA 해외시장뉴스 참고하면 돼요.\""
    ),
    "situation_from": "manager", "time_pressure": True, "difficulty": 2,
    "version": "1.0", "industry": None,
    "task_specific_data": {
        "report_recipient": "김과장",
        "meeting_purpose": "베트남 시장 진출 검토 미팅",
        "deadline": "오늘 퇴근 전",
        "product_category": "스테인리스 주방용품",
        "target_market": "베트남",
    },
    "reference_docs": [
        {"doc_type": "MARKET_DATA", "doc_name": "KOTRA 베트남 주방용품 시장 동향 (2025)",
         "data": {
             "country": "Vietnam", "year": 2025,
             "market_size_usd": "4.8억 달러",
             "growth_rate": "연평균 8.5% (2021~2025)",
             "top_importers": "중국 (45%), 태국 (15%), 한국 (12%), 일본 (10%)",
             "tariff_rate": "기본 20%, 한-아세안 FTA 적용 시 0~5%",
             "fta_note": "AK Form C/O 발급 시 특혜 관세 적용",
             "key_trends": "중산층 확대로 프리미엄 주방용품 수요 증가. 한국 브랜드 인지도 상승 중.",
             "barriers": "위생안전 인증(QCVN) 필요, 라벨링 베트남어 의무, 현지 유통망 확보 어려움",
             "logistics": "부산→호치민 해상 7~10일, 20ft 컨테이너 약 $800~1,000",
         }},
    ],
    "answer_keys": {
        "target_country": "베트남 (Vietnam)",
        "target_product": "스테인리스 주방용품 (HS 7323)",
        "market_size": "약 4.8억 달러 (2025년 기준)",
        "growth_rate": "연평균 8.5% (2021~2025)",
        "major_competitors": "중국 (45%), 태국 (15%), 한국 (12%), 일본 (10%). 중국산 저가 제품이 시장 지배적이나 한국 브랜드 인지도 상승 중.",
        "entry_barriers": "1. 위생안전 인증(QCVN) 필수\n2. 라벨링 베트남어 의무 표기\n3. 현지 유통망 확보 어려움\n4. 중국산 저가 제품과의 가격 경쟁",
        "tariff_info": "기본 관세율 20%. 한-아세안 FTA 적용 시 0~5%. AK Form C/O 발급 필요.",
        "logistics_info": "부산→호치민 해상 7~10일. 20ft 컨테이너 약 $800~1,000.",
        "recommendation": "중산층 확대에 따른 프리미엄 제품 수요 증가를 공략. 한류 효과를 활용한 브랜드 마케팅 + 현지 유통 파트너 확보가 핵심. FTA 활용으로 가격 경쟁력 확보 가능.",
        "summary": "베트남 주방용품 시장은 약 4.8억 달러 규모로 연 8.5% 성장 중. 한-아세안 FTA 활용 시 관세 0~5%로 가격 경쟁력 확보 가능. 중산층 확대에 따른 프리미엄 수요 증가를 타겟으로 진출 권장.",
    },
    "events": [
        {"trigger": "on_load", "type": "time_pressure",
         "text": "김과장: \"내일 오전 미팅 자료니까 오늘 안에 꼭 보내줘요.\"",
         "requires_response": False},
    ],
    "feedbacks": {
        "normal": {"from": "김과장", "text": "보고서 잘 정리했네요. 내일 미팅에서 이 자료 기반으로 논의할게요. 수고했어요."},
        "minor_error": {"from": "김과장", "text": "전체적으로 괜찮은데, 관세율이나 시장 규모 수치를 한 번 더 확인해주세요. 내일 미팅 전에 수정해서 보내줘요."},
        "major_error": {"from": "김과장", "text": "핵심 정보가 빠져있어요. 시장 규모나 경쟁 현황, 관세 정보 중 누락된 게 있으면 미팅에서 질문 받을 때 답하기 어려워요. 보완해주세요."},
    },
}

# ── Large Corp: 중국 반도체 시장 ──
_LARGE_SCENARIO = {
    "task_id": TASK_ID, "tier": "large_corp", "career_level": "staff",
    "scenario_name": "해외시장조사 — 중국 반도체",
    "scenario_text": (
        "코어세미 해외영업팀 신입. 이차장이 급하게 호출했다. "
        "\"내일 상무님 주재로 중국 시장 전략 회의가 있어. "
        "중국 메모리 반도체 시장 현황 보고서를 오늘 중으로 작성해서 올려줘. "
        "시장 규모, 미중 무역갈등 영향, 경쟁사 동향, 관세/수출규제 이슈를 포함해야 해. "
        "영업전략팀에서 공유한 시장 데이터 참고해.\""
    ),
    "situation_from": "manager", "time_pressure": True, "difficulty": 3,
    "version": "1.0", "industry": "반도체",
    "task_specific_data": {
        "report_recipient": "이차장 → 상무님 보고",
        "meeting_purpose": "중국 시장 전략 회의",
        "deadline": "오늘 중",
        "product_category": "DDR5 SDRAM 메모리 모듈",
        "target_market": "중국",
    },
    "reference_docs": [
        {"doc_type": "MARKET_DATA", "doc_name": "중국 메모리 반도체 시장 분석 (2025 Q4)",
         "data": {
             "country": "China", "year": 2025,
             "market_size_usd": "380억 달러",
             "growth_rate": "연평균 12.3% (2021~2025)",
             "top_players": "삼성전자 (38%), SK하이닉스 (28%), 마이크론 (22%), CXMT (8%), 기타 (4%)",
             "tariff_rate": "기본 0% (ITA 협정), 한-중 FTA 별도 혜택 없음 (이미 0%)",
             "regulation": "미국 수출통제(EAR) 영향으로 첨단 장비/기술 수출 제한. 중국 자급률 목표 70% (2025→실제 20%대). CHIPS법 보조금 수혜 기업 중국 투자 제한.",
             "key_trends": "중국 로컬 업체 CXMT 급성장. 서버/AI 수요 폭증으로 DDR5 전환 가속. 미중 갈등에도 한국산 수요 견조.",
             "barriers": "미국 수출규제 리스크, 중국 로컬 업체 추격, 기술유출 우려",
             "logistics": "부산→상해 해상 3~5일. 반도체는 항공운송(인천→푸둥) 1일 일반적.",
         }},
    ],
    "answer_keys": {
        "target_country": "중국 (China)",
        "target_product": "DDR5 SDRAM 메모리 모듈 (HS 8542)",
        "market_size": "약 380억 달러 (2025년 기준)",
        "growth_rate": "연평균 12.3% (2021~2025)",
        "major_competitors": "삼성전자 (38%), SK하이닉스 (28%), 마이크론 (22%), CXMT (8%). 중국 로컬 업체 CXMT 급성장 중.",
        "entry_barriers": "1. 미국 수출규제(EAR) 영향 — 첨단 장비/기술 수출 제한\n2. 중국 로컬 업체(CXMT) 추격\n3. 기술유출 우려\n4. CHIPS법에 따른 중국 투자 제한",
        "tariff_info": "ITA 협정에 따라 기본 관세 0%. 한-중 FTA 별도 혜택 없음 (이미 무관세).",
        "logistics_info": "반도체는 항공운송 일반적: 인천→푸둥 1일. 해상: 부산→상해 3~5일.",
        "recommendation": "서버/AI 수요 증가에 따른 DDR5 전환 수요 공략. 미국 수출규제 대응 전략 수립 필수. 중국 로컬 업체 대비 기술 우위 유지가 핵심.",
        "summary": "중국 메모리 반도체 시장은 약 380억 달러 규모로 연 12.3% 성장 중. 미중 갈등에도 한국산 수요 견조하나 수출규제 리스크 상존. DDR5 전환 가속화에 따른 수요 확대 기회.",
    },
    "events": [
        {"trigger": "on_load", "type": "time_pressure",
         "text": "이차장: \"상무님이 내일 아침에 보고서 보겠다고 하셔. 오늘 저녁까지 반드시 올려줘.\"",
         "requires_response": False},
    ],
    "feedbacks": {
        "normal": {"from": "이차장", "text": "보고서 잘 정리했어. 상무님 보고 자료로 올릴게. 수고했어."},
        "minor_error": {"from": "이차장", "text": "시장 데이터는 괜찮은데, 수출규제 관련 분석이 좀 더 필요해. 보완해서 다시 올려줘."},
        "major_error": {"from": "이차장", "text": "핵심 이슈가 빠져있어. 시장 규모, 경쟁사, 수출규제 이슈는 반드시 포함해야 해. 이걸로 상무님한테 올릴 수가 없어."},
    },
}

# ── Small Corp: 일본 화장품 시장 ──
_SMALL_SCENARIO = {
    "task_id": TASK_ID, "tier": "small_corp", "career_level": "staff",
    "scenario_name": "해외시장조사 — 일본 화장품",
    "scenario_text": (
        "K-뷰티랩 수출팀 신입. 박대표가 부르더니 이렇게 말했다. "
        "\"내일 일본 바이어가 온다고 했지? 미팅 전에 일본 시트마스크 시장 현황 좀 정리해줘. "
        "시장 규모, K-뷰티 인지도, 경쟁 상황, 관세 정보 위주로. "
        "간결하게 A4 한 장이면 돼. 내일 아침까지 줘.\""
    ),
    "situation_from": "manager", "time_pressure": True, "difficulty": 1,
    "version": "1.0", "industry": "화장품",
    "task_specific_data": {
        "report_recipient": "박대표",
        "meeting_purpose": "일본 바이어 미팅 사전 준비",
        "deadline": "내일 아침",
        "product_category": "시트마스크 (Sheet Mask)",
        "target_market": "일본",
    },
    "reference_docs": [
        {"doc_type": "MARKET_DATA", "doc_name": "일본 화장품(시트마스크) 시장 동향 (2025)",
         "data": {
             "country": "Japan", "year": 2025,
             "market_size_usd": "2.1억 달러 (시트마스크 부문)",
             "growth_rate": "연평균 6.2% (2021~2025)",
             "top_brands": "일본 로컬: LuLuLun, 사변(Saborino). 한국: 메디힐, 이니스프리. 중국산 저가 진입 확대.",
             "tariff_rate": "기본 관세 0% (EPA 미적용 시 5.8%). 한-일 EPA는 미체결이나 RCEP 적용 가능.",
             "fta_note": "RCEP 적용 시 관세 단계적 인하. C/O 필요.",
             "key_trends": "K-뷰티 인지도 높음. 드럭스토어(마츠키요, 돈키호테) 유통 확대. SNS 마케팅 효과적.",
             "barriers": "의약부외품 신고 필요(PMDA), 일본어 라벨링 의무, 유통 수수료 높음 (40~50%)",
             "logistics": "부산→도쿄 해상 3~4일. 소량은 항공(인천→나리타 1일) 활용.",
         }},
    ],
    "answer_keys": {
        "target_country": "일본 (Japan)",
        "target_product": "시트마스크 (HS 3304)",
        "market_size": "약 2.1억 달러 (시트마스크 부문, 2025년)",
        "growth_rate": "연평균 6.2% (2021~2025)",
        "major_competitors": "일본 로컬: LuLuLun, Saborino. 한국: 메디힐, 이니스프리. 중국산 저가 제품 진입 확대.",
        "entry_barriers": "1. 의약부외품 신고(PMDA) 필요\n2. 일본어 라벨링 의무\n3. 유통 수수료 높음 (40~50%)\n4. 일본 로컬 브랜드와의 경쟁",
        "tariff_info": "기본 관세 5.8%. RCEP 적용 시 단계적 인하 가능. C/O 필요.",
        "logistics_info": "부산→도쿄 해상 3~4일. 소량은 항공 인천→나리타 1일.",
        "recommendation": "K-뷰티 인지도를 활용한 드럭스토어(마츠키요/돈키호테) 입점 전략. SNS 마케팅으로 인지도 확보 후 오프라인 유통 확대. PMDA 신고 사전 준비 필수.",
        "summary": "일본 시트마스크 시장은 약 2.1억 달러 규모로 연 6.2% 성장 중. K-뷰티 인지도 높아 진출 유리하나 PMDA 인증과 높은 유통 수수료가 장벽. 드럭스토어 채널 공략 권장.",
    },
    "events": [
        {"trigger": "on_load", "type": "time_pressure",
         "text": "박대표: \"내일 바이어 올 때 이 자료 보여줄 거니까 깔끔하게 정리해.\"",
         "requires_response": False},
    ],
    "feedbacks": {
        "normal": {"from": "박대표", "text": "잘 정리했네. 내일 미팅 때 유용하겠어. 고생했어."},
        "minor_error": {"from": "박대표", "text": "대체로 괜찮은데 수치가 좀 다른 것 같아. 확인하고 수정해줘."},
        "major_error": {"from": "박대표", "text": "이건 좀 부족해. 바이어한테 보여주기에 핵심 정보가 빠져있어. 다시 정리해줘."},
    },
}

SCENARIOS = [_NCS_SCENARIO, _LARGE_SCENARIO, _SMALL_SCENARIO]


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

        # ── 3. 시나리오 ──
        for s in SCENARIOS:
            db.add(Scenario(**s))
        await db.flush()

        await db.commit()
        print(f"🎉 {TASK_ID} 시딩 완료! GuideTexts:{len(GUIDE_TEXTS)}, Scenarios:{len(SCENARIOS)}")


if __name__ == "__main__":
    asyncio.run(seed())
