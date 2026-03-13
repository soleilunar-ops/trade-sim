"""BIZ_PLAN_001 시드 — 2 시나리오 + 45 가이드텍스트 + 0 매핑 + 15 필드 + 1 레이아웃.

사업계획서: ScenarioBar + ReportPanel(100%) + FeedbackPanel.
과장급 전용 — 신시장 진출 / 기존시장 확대.
2종: NCS/과장(인도네시아 화장품), 대기업/과장(베트남 자동차부품).
실행: docker-compose exec backend python -m scripts.seed_biz_plan_scenarios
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

TASK_ID = "BIZ_PLAN_001"

# ============================================================
# 1. 가이드 텍스트: 15 필드 × 3 레벨 = 45개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # ── Section: 개요 ──

    # plan_title
    {"field_key": "plan_title", "guide_level": 3,
     "guide_text": "사업계획서의 제목을 입력하세요. 목표 시장과 품목이 명확히 드러나도록 작성합니다. 예: '인도네시아 K-뷰티 화장품 시장 진출 사업계획서'. 사내 보고 시 제목만으로 계획의 핵심을 파악할 수 있어야 하며, '진출'·'확대' 등 방향성 키워드를 포함하는 것이 좋습니다."},
    {"field_key": "plan_title", "guide_level": 2,
     "guide_text": "목표 시장 + 품목 + 방향성(진출/확대)이 드러나는 제목. 사내 보고용으로 핵심이 한눈에 보여야 합니다."},
    {"field_key": "plan_title", "guide_level": 1,
     "guide_text": "계획서 제목"},

    # plan_period
    {"field_key": "plan_period", "guide_level": 3,
     "guide_text": "사업 추진 기간을 입력하세요. 시작 시점과 종료 시점, 총 기간을 명시합니다. 예: '2026년 하반기 ~ 2027년 상반기 (12개월)'. 해외 시장 진출은 통상 6~18개월 단위로 계획하며, 인허가 소요 기간을 반드시 고려해야 합니다. 기간이 너무 짧으면 비현실적, 너무 길면 실행력이 의심됩니다."},
    {"field_key": "plan_period", "guide_level": 2,
     "guide_text": "시작~종료 + 총 기간 명시. 인허가 소요 기간 포함. 6~18개월 단위가 일반적."},
    {"field_key": "plan_period", "guide_level": 1,
     "guide_text": "추진 기간"},

    # target_market
    {"field_key": "target_market", "guide_level": 3,
     "guide_text": "목표 시장(국가/지역)을 입력하세요. 국가명만 쓰기보다 시장 특성을 함께 기재하면 좋습니다. 예: '인도네시아 (동남아 최대 화장품 시장, 인구 2.7억)'. KOTRA 국가정보, 무역협회 시장동향 자료를 참고하여 해당 시장을 선택한 근거가 뒷받침되어야 합니다."},
    {"field_key": "target_market", "guide_level": 2,
     "guide_text": "국가명 + 시장 특성. 해당 시장 선택 근거가 드러나도록."},
    {"field_key": "target_market", "guide_level": 1,
     "guide_text": "목표 시장"},

    # target_product
    {"field_key": "target_product", "guide_level": 3,
     "guide_text": "대상 품목을 구체적으로 입력하세요. 품목 대분류와 세부 품목을 함께 기재합니다. 예: '스킨케어 화장품 (마스크팩, 세럼, 선크림)'. HS코드 분류까지 포함하면 수출 실무에서 관세율·인증 요건 확인이 용이합니다. 품목 선정 이유(시장 수요, 자사 경쟁력 등)도 고려하세요."},
    {"field_key": "target_product", "guide_level": 2,
     "guide_text": "대분류 + 세부 품목. HS코드 포함 권장. 품목 선정 근거 고려."},
    {"field_key": "target_product", "guide_level": 1,
     "guide_text": "대상 품목"},

    # ── Section: 시장분석 ──

    # market_size
    {"field_key": "market_size", "guide_level": 3,
     "guide_text": "해당 시장의 규모를 USD 기준으로 작성하세요. KOTRA 해외시장뉴스, 무역협회 통계, Euromonitor, Statista 등 공신력 있는 출처를 참조합니다. 예: '약 80억 달러 (2025년 기준), 동남아 최대 화장품 시장'. 기준 연도와 출처를 명시하면 보고서의 신뢰도가 높아집니다. 가능하면 전체 시장과 타겟 세그먼트를 구분하세요."},
    {"field_key": "market_size", "guide_level": 2,
     "guide_text": "USD 기준 시장 규모 + 기준 연도. KOTRA/무역협회/Euromonitor 출처 참조."},
    {"field_key": "market_size", "guide_level": 1,
     "guide_text": "시장 규모 (USD)"},

    # market_growth
    {"field_key": "market_growth", "guide_level": 3,
     "guide_text": "시장 성장률을 기재하세요. 연평균 성장률(CAGR)을 사용하며, 최근 3~5년 데이터와 향후 전망을 포함합니다. 예: '연평균 8~10% 성장, K-뷰티 카테고리는 15% 이상'. 전체 시장 성장률과 자사 타겟 세그먼트의 성장률을 구분하면 투자 논거가 강화됩니다."},
    {"field_key": "market_growth", "guide_level": 2,
     "guide_text": "CAGR 기준 성장률. 전체 시장 + 타겟 세그먼트 구분 권장."},
    {"field_key": "market_growth", "guide_level": 1,
     "guide_text": "시장 성장률"},

    # competitors
    {"field_key": "competitors", "guide_level": 3,
     "guide_text": "현지 시장의 경쟁 현황을 작성하세요. 주요 경쟁사를 현지 브랜드, 글로벌 브랜드, 한국 브랜드로 구분하여 기재합니다. 각 경쟁사의 시장점유율, 가격대, 강점을 분석하면 자사의 포지셔닝 전략 수립에 도움이 됩니다. 경쟁 강도를 상/중/하로 평가해 보세요."},
    {"field_key": "competitors", "guide_level": 2,
     "guide_text": "현지/글로벌/한국 브랜드 구분. 주요 경쟁사 시장점유율·가격대·강점 분석."},
    {"field_key": "competitors", "guide_level": 1,
     "guide_text": "경쟁 현황 분석"},

    # swot_strengths
    {"field_key": "swot_strengths", "guide_level": 3,
     "guide_text": "SWOT 분석 중 '강점(Strengths)'을 작성하세요. 자사가 해당 시장에서 보유한 내부 강점을 기재합니다. 브랜드 인지도, 기술력, 품질, 가격 경쟁력, 기존 거래 관계 등을 고려하세요. 경쟁사 대비 차별화 포인트가 명확히 드러나야 합니다. 2~4개 항목을 구체적으로 서술합니다."},
    {"field_key": "swot_strengths", "guide_level": 2,
     "guide_text": "내부 강점 2~4개. 경쟁사 대비 차별화 포인트 중심."},
    {"field_key": "swot_strengths", "guide_level": 1,
     "guide_text": "강점 (Strengths)"},

    # swot_weaknesses
    {"field_key": "swot_weaknesses", "guide_level": 3,
     "guide_text": "SWOT 분석 중 '약점(Weaknesses)'을 작성하세요. 해당 시장 진출/확대에 있어 자사의 내부 약점을 솔직하게 분석합니다. 현지 유통망 부재, 인허가 경험 부족, 가격 경쟁력 한계, 인력·자금 제약 등을 고려하세요. 약점을 인식해야 리스크 대응 전략을 수립할 수 있습니다."},
    {"field_key": "swot_weaknesses", "guide_level": 2,
     "guide_text": "내부 약점 2~4개. 유통망, 인허가, 가격, 인력 등 제약사항 분석."},
    {"field_key": "swot_weaknesses", "guide_level": 1,
     "guide_text": "약점 (Weaknesses)"},

    # swot_opportunities
    {"field_key": "swot_opportunities", "guide_level": 3,
     "guide_text": "SWOT 분석 중 '기회(Opportunities)'를 작성하세요. 외부 환경에서 자사에 유리한 요인을 분석합니다. 한류 확산, 현지 중산층 성장, FTA 관세 혜택, 이커머스 성장, 정부 수출 지원 정책 등을 고려하세요. 기회 요인은 진출 타이밍의 근거가 됩니다."},
    {"field_key": "swot_opportunities", "guide_level": 2,
     "guide_text": "외부 기회 2~4개. 한류, FTA, 이커머스, 정부 지원 등."},
    {"field_key": "swot_opportunities", "guide_level": 1,
     "guide_text": "기회 (Opportunities)"},

    # swot_threats
    {"field_key": "swot_threats", "guide_level": 3,
     "guide_text": "SWOT 분석 중 '위협(Threats)'을 작성하세요. 외부 환경에서 자사에 불리한 요인을 분석합니다. 현지 규제 강화, 인증·인허가 장벽, 환율 변동, 현지 브랜드 가격 공세, 정치·경제 불안정 등을 고려하세요. 위협 요인은 리스크 대응 전략의 기초가 됩니다."},
    {"field_key": "swot_threats", "guide_level": 2,
     "guide_text": "외부 위협 2~4개. 규제, 인증, 환율, 경쟁 심화 등."},
    {"field_key": "swot_threats", "guide_level": 1,
     "guide_text": "위협 (Threats)"},

    # ── Section: 전략 ──

    # entry_strategy
    {"field_key": "entry_strategy", "guide_level": 3,
     "guide_text": "시장 진입 또는 확대 전략을 단계별로 작성하세요. 1단계(초기 진입), 2단계(시장 확보), 3단계(본격 확대) 등으로 구분하면 실행 계획이 명확해집니다. 각 단계별 구체적인 액션 아이템과 예상 기간을 포함하세요. 유통 채널(이커머스, 디스트리뷰터, 직접 영업), 파트너십, 현지법인 설립 등을 고려합니다."},
    {"field_key": "entry_strategy", "guide_level": 2,
     "guide_text": "단계별 전략 (1/2/3단계). 유통 채널, 파트너십, 액션 아이템 포함."},
    {"field_key": "entry_strategy", "guide_level": 1,
     "guide_text": "진입/확대 전략"},

    # pricing_strategy
    {"field_key": "pricing_strategy", "guide_level": 3,
     "guide_text": "가격 전략을 작성하세요. 현지 시장의 가격대를 조사하고, 경쟁사 대비 자사 제품의 포지셔닝(프리미엄/중가/저가)을 설정합니다. 원가(제조원가 + 물류비 + 관세 + 마진)를 기반으로 현지 소비자 가격을 산출하고, 경쟁사 가격과 비교 분석합니다. 가격 결정은 브랜드 포지셔닝과 직결됩니다."},
    {"field_key": "pricing_strategy", "guide_level": 2,
     "guide_text": "포지셔닝(프리미엄/중가/저가) + 경쟁사 대비 가격 비교. 원가 구조 고려."},
    {"field_key": "pricing_strategy", "guide_level": 1,
     "guide_text": "가격 전략"},

    # marketing_plan
    {"field_key": "marketing_plan", "guide_level": 3,
     "guide_text": "마케팅 계획을 작성하세요. 온라인(SNS, 인플루언서, 이커머스 광고)과 오프라인(전시회, 팝업, 현지 매체) 채널을 구분하여 기재합니다. 타겟 고객층, 핵심 메시지, 예산 배분, KPI(목표 매출, 인지도 등)를 포함하면 실행 가능한 계획이 됩니다. 현지 문화·소비 트렌드를 반영하는 것이 중요합니다."},
    {"field_key": "marketing_plan", "guide_level": 2,
     "guide_text": "온라인/오프라인 채널 구분. 타겟 고객, 핵심 메시지, 예산, KPI 포함."},
    {"field_key": "marketing_plan", "guide_level": 1,
     "guide_text": "마케팅 계획"},

    # risk_mitigation
    {"field_key": "risk_mitigation", "guide_level": 3,
     "guide_text": "리스크 대응 방안을 작성하세요. SWOT 위협 분석에서 도출된 리스크별로 구체적인 대응책을 기재합니다. 인허가 리스크(사전 준비 일정), 환율 리스크(헤지 전략), 경쟁 리스크(차별화), 정치·규제 리스크(대안 시장) 등을 포함합니다. 리스크별 발생 가능성과 영향도를 평가하고, 우선순위를 설정하면 좋습니다."},
    {"field_key": "risk_mitigation", "guide_level": 2,
     "guide_text": "위협별 구체적 대응책. 인허가, 환율, 경쟁, 규제 리스크 커버."},
    {"field_key": "risk_mitigation", "guide_level": 1,
     "guide_text": "리스크 대응"},
]

# ============================================================
# 2. 필드 매핑: 없음 (참조문서 없음)
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 15개
# ============================================================

FIELDS = [
    # Section: 개요 (4)
    {
        "field_key": "plan_title", "field_label": "계획서 제목",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "개요", "placeholder": "인도네시아 K-뷰티 화장품 시장 진출 사업계획서",
        "help_text": "목표 시장과 품목, 방향성이 드러나는 제목",
    },
    {
        "field_key": "plan_period", "field_label": "계획 기간",
        "field_type": "text", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "개요", "placeholder": "2026년 하반기 ~ 2027년 상반기 (12개월)",
        "help_text": "시작~종료 시점 및 총 기간",
    },
    {
        "field_key": "target_market", "field_label": "목표 시장",
        "field_type": "text", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "개요", "placeholder": "인도네시아",
        "help_text": "진출/확대 대상 국가 또는 지역",
    },
    {
        "field_key": "target_product", "field_label": "대상 품목",
        "field_type": "text", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "개요", "placeholder": "스킨케어 화장품 (마스크팩, 세럼, 선크림)",
        "help_text": "대분류 및 세부 품목",
    },

    # Section: 시장분석 (7)
    {
        "field_key": "market_size", "field_label": "시장 규모",
        "field_type": "text", "field_order": 5, "is_required": False, "is_critical": True,
        "section": "시장분석", "placeholder": "약 80억 달러 (2025년 기준)",
        "help_text": "USD 기준 시장 규모 및 기준 연도",
    },
    {
        "field_key": "market_growth", "field_label": "시장 성장률",
        "field_type": "text", "field_order": 6, "is_required": False, "is_critical": False,
        "section": "시장분석", "placeholder": "연평균 8~10%",
        "help_text": "CAGR 기준 연간 성장률",
    },
    {
        "field_key": "competitors", "field_label": "경쟁 현황",
        "field_type": "textarea", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "시장분석",
        "help_text": "현지/글로벌/한국 브랜드별 주요 경쟁사 분석",
    },
    {
        "field_key": "swot_strengths", "field_label": "SWOT: 강점",
        "field_type": "textarea", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "시장분석",
        "help_text": "경쟁사 대비 자사 내부 강점",
    },
    {
        "field_key": "swot_weaknesses", "field_label": "SWOT: 약점",
        "field_type": "textarea", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "시장분석",
        "help_text": "시장 진출/확대 시 자사 내부 약점",
    },
    {
        "field_key": "swot_opportunities", "field_label": "SWOT: 기회",
        "field_type": "textarea", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "시장분석",
        "help_text": "외부 환경의 유리한 기회 요인",
    },
    {
        "field_key": "swot_threats", "field_label": "SWOT: 위협",
        "field_type": "textarea", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "시장분석",
        "help_text": "외부 환경의 위협 요인",
    },

    # Section: 전략 (4)
    {
        "field_key": "entry_strategy", "field_label": "진입/확대 전략",
        "field_type": "textarea", "field_order": 12, "is_required": False, "is_critical": True,
        "section": "전략",
        "help_text": "단계별 시장 진입 또는 확대 전략",
    },
    {
        "field_key": "pricing_strategy", "field_label": "가격 전략",
        "field_type": "textarea", "field_order": 13, "is_required": False, "is_critical": False,
        "section": "전략",
        "help_text": "포지셔닝 및 경쟁사 대비 가격 전략",
    },
    {
        "field_key": "marketing_plan", "field_label": "마케팅 계획",
        "field_type": "textarea", "field_order": 14, "is_required": False, "is_critical": False,
        "section": "전략",
        "help_text": "온라인/오프라인 마케팅 채널 및 실행 계획",
    },
    {
        "field_key": "risk_mitigation", "field_label": "리스크 대응",
        "field_type": "textarea", "field_order": 15, "is_required": False, "is_critical": True,
        "section": "전략",
        "help_text": "주요 리스크별 대응 방안",
    },
]

# ============================================================
# 4. 레이아웃
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "center": {"panel": "ReportPanel", "width": "100%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "ReportPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 2종
# ============================================================

# ── Scenario 1: NCS / manager — 인도네시아 화장품 진출 ──

_NCS_ANSWER_KEYS = {
    "plan_title": "인도네시아 K-뷰티 화장품 시장 진출 사업계획서",
    "plan_period": "2026년 하반기 ~ 2027년 상반기 (12개월)",
    "target_market": "인도네시아",
    "target_product": "스킨케어 화장품 (마스크팩, 세럼, 선크림)",
    "market_size": "약 80억 달러 (2025년 기준), 동남아 최대 화장품 시장",
    "market_growth": "연평균 8~10% 성장, K-뷰티 카테고리는 15% 이상",
    "competitors": "현지 브랜드(Wardah, Emina), 글로벌(L'Oreal, Unilever), 한국(이니스프리, 라네즈)",
    "swot_strengths": "K-뷰티 브랜드 인지도, 품질 경쟁력, 혁신적 제형 기술",
    "swot_weaknesses": "현지 유통망 부재, BPOM 인허가 경험 부족, 가격 경쟁력 한계",
    "swot_opportunities": "한류 콘텐츠 확산, 인도네시아 중산층 확대, 이커머스 성장",
    "swot_threats": "BPOM 인허가 지연, 할랄 인증 요구, 현지 브랜드 가격 경쟁",
    "entry_strategy": "1단계: Shopee/Tokopedia 이커머스 입점, 2단계: 현지 디스트리뷰터 계약, 3단계: 드럭스토어 오프라인 진출",
    "pricing_strategy": "중가 포지셔닝 ($5~15), 현지 브랜드 대비 프리미엄 + 글로벌 브랜드 대비 가성비",
    "marketing_plan": "인도네시아 뷰티 인플루언서 협업, SNS(Instagram/TikTok) 마케팅, K-뷰티 팝업 이벤트",
    "risk_mitigation": "BPOM 인허가 사전 준비(6개월), 할랄 인증 별도 추진, 환율 헤지(USD/IDR)",
}

_NCS_TASK_DATA = {
    "market": "Indonesia",
    "industry": "cosmetics",
    "market_size_usd": "8 billion",
    "key_trend": "K-beauty trend growing 15%+ annually",
    "regulation": "BPOM registration required for all cosmetics",
    "halal_requirement": "Halal certification mandatory from 2024",
    "population": "270 million",
    "median_age": 30,
    "e_commerce_penetration": "60%+",
    "major_platforms": ["Shopee", "Tokopedia", "Lazada"],
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "이상무 부장",
        "text": "계획서가 잘 작성되었습니다. 실행 단계로 넘어가겠습니다.",
    },
    "minor_error": {
        "from": "이상무 부장",
        "text": "시장분석은 좋은데 리스크 대응이 부족해요. BPOM 인허가 일정이랑 할랄 인증 계획을 보강해주세요.",
    },
    "major_error": {
        "from": "이상무 부장",
        "text": "수익성 분석과 시장 근거가 부족합니다. 시장 규모, 경쟁 현황, 진입 전략을 다시 작성해주세요.",
    },
}

# ── Scenario 2: large_corp / manager — 베트남 자동차부품 거래 확대 ──

_LARGE_ANSWER_KEYS = {
    "plan_title": "베트남 자동차부품 거래 확대 사업계획서",
    "plan_period": "2026년 2분기 ~ 2027년 1분기 (12개월)",
    "target_market": "베트남",
    "target_product": "자동차 부품 (브레이크 패드, 필터류, 엔진 부품)",
    "market_size": "약 45억 달러 (2025년 기준), 연간 자동차 판매 50만대 규모",
    "market_growth": "연평균 12~15% 성장, 현지 조립 생산 확대로 부품 수요 급증",
    "competitors": "일본(Denso, Aisin), 중국(저가 부품), 현지(Thaco 계열), 한국(현대모비스, 만도)",
    "swot_strengths": "기존 3개 바이어와 3년 거래 실적, OEM 인증 보유, 품질 경쟁력",
    "swot_weaknesses": "현지 A/S 체계 미비, 중국산 대비 가격 열위, 현지 기술인력 부족",
    "swot_opportunities": "베트남 자동차 시장 급성장, 한-베 FTA 관세 혜택, 현지 조립공장 확대",
    "swot_threats": "중국산 저가 부품 공세, 환율 변동(VND), 현지 품질 인증 강화 추세",
    "entry_strategy": "1단계: 기존 3개 바이어 물량 30% 확대, 2단계: Thaco·VinFast 등 신규 바이어 발굴, 3단계: 현지 물류창고 설치로 납기 단축",
    "pricing_strategy": "일본산 대비 10~15% 저가, 중국산 대비 프리미엄(품질+보증), FOB 기준 견적",
    "marketing_plan": "베트남 Auto Expo 참가, 현지 자동차 부품 협회 네트워킹, 기존 바이어 레퍼런스 활용",
    "risk_mitigation": "환율 헤지(USD/VND), 복수 물류 채널 확보, 현지 A/S 파트너 계약, 품질 인증 선제 대응(VR 인증)",
}

_LARGE_TASK_DATA = {
    "market": "Vietnam",
    "industry": "auto_parts",
    "market_size_usd": "4.5 billion",
    "annual_vehicle_sales": "500,000 units",
    "key_trend": "Local assembly expansion driving parts demand",
    "existing_buyers": 3,
    "trade_history_years": 3,
    "annual_trade_volume": "USD 2.5 million",
    "fta": "Korea-Vietnam FTA (tariff reduction on auto parts)",
    "major_oems": ["Thaco", "VinFast", "Hyundai Vietnam", "Toyota Vietnam"],
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "박상무",
        "text": "확대 전략이 구체적입니다. 승인하겠습니다.",
    },
    "minor_error": {
        "from": "박상무",
        "text": "기존 바이어 분석은 좋으나 신규 바이어 발굴 전략이 빠져 있어요. Thaco, VinFast 쪽 접근 방안을 추가해주세요.",
    },
    "major_error": {
        "from": "박상무",
        "text": "투자 대비 수익률이 불명확합니다. 물량 확대 목표와 예상 매출을 구체적으로 제시해주세요.",
    },
}

SCENARIOS = [
    # NCS / manager — 인도네시아 화장품 시장 진출
    {
        "tier": "ncs",
        "career_level": "manager",
        "scenario_name": "사업계획서 — NCS/과장 (인도네시아 화장품 진출)",
        "scenario_text": (
            "한양코스메틱 해외사업팀에서 과장으로 근무 중이다. "
            "이상무 부장이 '인도네시아 화장품 시장 진출을 검토하라'고 지시했다. "
            "'K-뷰티 수요가 높다는데, 우리 스킨케어 라인으로 "
            "인도네시아 시장에 들어갈 수 있는지 사업계획서를 작성해. "
            "BPOM 인허가가 필요하다고 하니까 그것도 반영하고, "
            "시장 규모, SWOT 분석, 단계별 진입 전략까지 포함해서 "
            "다음 주 경영회의에 보고할 수 있게 만들어줘.'"
        ),
        "situation_from": "executive",
        "time_pressure": False,
        "difficulty": 3,
        "version": "1.0",
        "industry": "화장품",
        "task_specific_data": _NCS_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
    },
    # large_corp / manager — 베트남 자동차부품 거래 확대
    {
        "tier": "large_corp",
        "career_level": "manager",
        "scenario_name": "사업계획서 — 대기업/과장 (베트남 거래 확대)",
        "scenario_text": (
            "한양자동차부품 해외영업팀에서 과장으로 근무 중이다. "
            "박상무가 '베트남 자동차부품 거래를 확대하라'고 지시했다. "
            "'기존 바이어 3곳과 3년째 거래하고 있는데, 물량을 늘리고 "
            "신규 바이어도 발굴해야 해. 베트남 자동차 시장이 "
            "빠르게 성장하고 있으니까 지금이 기회야. "
            "기존 거래 실적을 기반으로 확대 전략 세워서 "
            "사업계획서를 작성해줘. 다음 달 이사회 보고 자료로 쓸 거야.'"
        ),
        "situation_from": "executive",
        "time_pressure": False,
        "difficulty": 3,
        "version": "1.0",
        "industry": "자동차부품",
        "task_specific_data": _LARGE_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _LARGE_ANSWER_KEYS,
        "events": [],
        "feedbacks": _LARGE_FEEDBACKS,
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
        # ── 1. 기존 BIZ_PLAN_001 관련 데이터 삭제 (idempotent) ──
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (15필드 x 3레벨)")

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
