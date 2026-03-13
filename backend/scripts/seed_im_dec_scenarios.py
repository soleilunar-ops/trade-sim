"""Step 5.5: IM_DEC_001 시드 — 9 시나리오(3Tier×3Career) + 90 가이드텍스트 + 8 매핑 + 45 필드 + 1 레이아웃 + 2 데이터플로우.

수입신고서 작성: DocViewerPanel(25%) + FormPanel(40%) + CalcPanel(35%).
관세청 수입신고서를 기반으로 45필드를 작성.
3Tier(NCS/대기업/중소) × 3Career(사원/대리/과장) = 9종 시나리오.
- 사원: 기본 30필드 (declaration~tax)
- 대리: +addition 3필드 (수수료/컨테이너비용/로열티)
- 과장: +deduction 2필드 + fta 4필드 + 돌발이벤트(세관 보완요구)

실행: docker-compose exec backend python -m scripts.seed_im_dec_scenarios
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

TASK_ID = "IM_DEC_001"

# ============================================================
# 1. 가이드 텍스트: 30 필드(공통) × 3 레벨 = 90개
# ============================================================
# Lv3 = 상세 (사원용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # ── section: declaration ──

    # dec_no
    {"field_key": "dec_no", "guide_level": 3,
     "guide_text": "신고번호를 입력하세요. 세관코드(5자리)-연도(2자리)-일련번호(6자리)+구분코드(1자리)로 구성됩니다. 예: 02311-26-000152X. 참조문서(수입신고서 양식)에서 확인할 수 있습니다. 이 번호는 통관 이후 모든 관세 관련 업무의 기준이 됩니다."},
    {"field_key": "dec_no", "guide_level": 2,
     "guide_text": "세관코드-연도-일련번호+구분. 참조문서에서 확인."},
    {"field_key": "dec_no", "guide_level": 1,
     "guide_text": "참조문서 확인"},

    # dec_date
    {"field_key": "dec_date", "guide_level": 3,
     "guide_text": "수입신고일을 입력하세요. 세관에 수입신고서를 제출하는 날짜입니다. YYYY-MM-DD 형식으로 기재합니다. 입항일 이후에 신고하는 것이 일반적이며, 수입신고일 기준으로 환율이 적용됩니다."},
    {"field_key": "dec_date", "guide_level": 2,
     "guide_text": "수입신고 제출일. 환율 적용 기준일."},
    {"field_key": "dec_date", "guide_level": 1,
     "guide_text": "신고일 확인"},

    # dec_type
    {"field_key": "dec_type", "guide_level": 3,
     "guide_text": "신고구분을 선택하세요. 일반 수입은 '수입'을 선택합니다. 보세구역에서 사용·소비하는 경우 '수입(사용소비)', 보세건설장에 반입하는 경우 '보세건설장 반입'을 선택합니다. 대부분의 일반 수입 건은 '수입'입니다."},
    {"field_key": "dec_type", "guide_level": 2,
     "guide_text": "일반 수입은 '수입' 선택. 보세 건은 별도 구분."},
    {"field_key": "dec_type", "guide_level": 1,
     "guide_text": "신고구분 선택"},

    # customs_office
    {"field_key": "customs_office", "guide_level": 3,
     "guide_text": "신고 접수 세관을 입력하세요. 물품이 도착한 항구의 관할 세관입니다. 부산항이면 '부산세관', 인천항이면 '인천세관 수입통관과'와 같이 기재합니다. 참조문서에서 확인할 수 있습니다."},
    {"field_key": "customs_office", "guide_level": 2,
     "guide_text": "도착항 관할 세관. 참조문서 확인."},
    {"field_key": "customs_office", "guide_level": 1,
     "guide_text": "관할 세관"},

    # ── section: importer ──

    # taxpayer_name
    {"field_key": "taxpayer_name", "guide_level": 3,
     "guide_text": "납세의무자(수입자)의 상호를 입력하세요. 우리 회사의 정식 한글 상호를 기재합니다. 사업자등록증에 기재된 상호와 정확히 일치해야 합니다. 이 상호가 관세 납부 주체가 됩니다."},
    {"field_key": "taxpayer_name", "guide_level": 2,
     "guide_text": "수입자 정식 상호. 사업자등록증 기준."},
    {"field_key": "taxpayer_name", "guide_level": 1,
     "guide_text": "수입자 상호"},

    # customs_code
    {"field_key": "customs_code", "guide_level": 3,
     "guide_text": "통관고유부호를 입력하세요. 관세청에서 수입자에게 부여한 고유번호입니다. 형식은 영문4자리-숫자3자리-숫자5자리(예: HYFK-023-45678)입니다. 세관 시스템에서 수입자를 식별하는 데 사용됩니다."},
    {"field_key": "customs_code", "guide_level": 2,
     "guide_text": "관세청 통관고유부호. 영문4-숫자3-숫자5."},
    {"field_key": "customs_code", "guide_level": 1,
     "guide_text": "통관부호"},

    # biz_reg_no
    {"field_key": "biz_reg_no", "guide_level": 3,
     "guide_text": "사업자등록번호를 입력하세요. 형식은 000-00-00000 (3자리-2자리-5자리)입니다. 세금계산서, 관세 납부 등에 사용됩니다. 사업자등록증에서 확인할 수 있습니다."},
    {"field_key": "biz_reg_no", "guide_level": 2,
     "guide_text": "사업자등록번호 (000-00-00000)."},
    {"field_key": "biz_reg_no", "guide_level": 1,
     "guide_text": "사업자번호"},

    # address
    {"field_key": "address", "guide_level": 3,
     "guide_text": "납세의무자의 사업장 주소를 입력하세요. 사업자등록증에 기재된 주소를 정확히 기재합니다. 세관에서 서류 발송이나 검사 시 이 주소를 사용합니다."},
    {"field_key": "address", "guide_level": 2,
     "guide_text": "사업자등록증 주소. 세관 서류 발송 기준."},
    {"field_key": "address", "guide_level": 1,
     "guide_text": "사업장 주소"},

    # ── section: overseas ──

    # overseas_code
    {"field_key": "overseas_code", "guide_level": 3,
     "guide_text": "해외거래처부호를 입력하세요. 관세청에 등록된 해외 매도인의 고유 식별번호입니다. 이전에 동일 거래처와 거래한 적이 있으면 기존 부호를 사용합니다. 신규 거래처는 세관 시스템에서 조회하거나 신규 등록합니다."},
    {"field_key": "overseas_code", "guide_level": 2,
     "guide_text": "관세청 등록 해외거래처 부호. 기존 건 참조."},
    {"field_key": "overseas_code", "guide_level": 1,
     "guide_text": "거래처부호"},

    # exporter_name
    {"field_key": "exporter_name", "guide_level": 3,
     "guide_text": "해외 매도인(Exporter/Seller)의 영문 상호를 입력하세요. 수입계약서 또는 B/L상의 Shipper 명칭과 일치해야 합니다. 법인 형태(Co., Ltd. / GmbH / Inc.)까지 정확히 기재하세요. 이전 태스크(수입계약서)에서 확인한 매도인 정보를 사용합니다."},
    {"field_key": "exporter_name", "guide_level": 2,
     "guide_text": "매도인 영문 상호. 계약서/B/L Shipper 일치."},
    {"field_key": "exporter_name", "guide_level": 1,
     "guide_text": "매도인 상호"},

    # origin_country
    {"field_key": "origin_country", "guide_level": 3,
     "guide_text": "원산지 국가코드를 입력하세요. 물품이 생산·제조된 국가의 ISO 2자리 코드입니다. 예: VN(베트남), DE(독일), CN(중국). 원산지는 관세율과 FTA 적용의 기준이 되므로 매우 중요합니다. 매도인 소재국과 원산지가 다를 수 있으니 주의하세요."},
    {"field_key": "origin_country", "guide_level": 2,
     "guide_text": "원산지 국가 ISO 2자리. 관세율/FTA 기준."},
    {"field_key": "origin_country", "guide_level": 1,
     "guide_text": "원산지 코드"},

    # loading_country
    {"field_key": "loading_country", "guide_level": 3,
     "guide_text": "적출국 코드를 입력하세요. 물품이 우리나라로 향하여 선적된 국가의 ISO 2자리 코드입니다. 통상 원산지 국가와 같지만, 환적이 있으면 다를 수 있습니다."},
    {"field_key": "loading_country", "guide_level": 2,
     "guide_text": "적출국 ISO 2자리. 보통 원산지와 동일."},
    {"field_key": "loading_country", "guide_level": 1,
     "guide_text": "적출국 코드"},

    # ── section: goods ──

    # hs_code
    {"field_key": "hs_code", "guide_level": 3,
     "guide_text": "세번부호(HSK 10자리)를 입력하세요. 관세·통계통합품목분류표에 의한 10자리 숫자입니다. 예: 0306171000. 이 코드로 관세율이 결정되고, 수입 요건과 FTA 적용 여부도 판단됩니다. 수입계약서에 기재된 HS코드를 확인하고, 관세율표에서 정확한 세번을 대조하세요."},
    {"field_key": "hs_code", "guide_level": 2,
     "guide_text": "HSK 10자리 숫자. 관세율/요건 결정 기준."},
    {"field_key": "hs_code", "guide_level": 1,
     "guide_text": "세번 10자리"},

    # product_name_kr
    {"field_key": "product_name_kr", "guide_level": 3,
     "guide_text": "품명(한글)을 입력하세요. 관세율표상 해당 세번에 대응하는 한글 품명입니다. 예: 냉동새우, CNC 선반, 면 티셔츠 등. 인보이스의 영문 품명을 한글로 변환하여 기재합니다."},
    {"field_key": "product_name_kr", "guide_level": 2,
     "guide_text": "관세율표 한글 품명. 세번 대응."},
    {"field_key": "product_name_kr", "guide_level": 1,
     "guide_text": "한글 품명"},

    # product_name_en
    {"field_key": "product_name_en", "guide_level": 3,
     "guide_text": "거래품명(영문)을 입력하세요. 인보이스 또는 수입계약서에 기재된 영문 품명을 그대로 옮깁니다. 모델번호, 규격, 재질 등이 포함되어 있으면 모두 기재하세요."},
    {"field_key": "product_name_en", "guide_level": 2,
     "guide_text": "인보이스 영문 품명 그대로. 모델/규격 포함."},
    {"field_key": "product_name_en", "guide_level": 1,
     "guide_text": "영문 품명"},

    # spec
    {"field_key": "spec", "guide_level": 3,
     "guide_text": "모델·규격을 입력하세요. 상품의 모델번호, 사이즈, 재질, 사양 등 규격 정보를 상세히 기재합니다. HS코드 분류에 영향을 줄 수 있으므로 정확히 기재해야 합니다."},
    {"field_key": "spec", "guide_level": 2,
     "guide_text": "모델/사이즈/재질/사양 상세 기재."},
    {"field_key": "spec", "guide_level": 1,
     "guide_text": "규격 기재"},

    # quantity
    {"field_key": "quantity", "guide_level": 3,
     "guide_text": "수량을 입력하세요. 수입계약서 또는 인보이스에 명시된 수량을 그대로 기재합니다. 단위(unit)와 함께 확인하세요. 실제 입항 수량과 일치해야 하며, 과부족이 있으면 정정 신고가 필요합니다."},
    {"field_key": "quantity", "guide_level": 2,
     "guide_text": "계약서/인보이스 수량. 입항 수량 일치 확인."},
    {"field_key": "quantity", "guide_level": 1,
     "guide_text": "수량 확인"},

    # unit
    {"field_key": "unit", "guide_level": 3,
     "guide_text": "수량 단위를 선택하세요. 관세율표에 정해진 단위를 사용합니다. KG(킬로그램), MT(메트릭톤), EA(개), SET(세트) 등이 있습니다. HS코드에 따라 결정됩니다."},
    {"field_key": "unit", "guide_level": 2,
     "guide_text": "관세율표 단위. KG/MT/EA/SET 등."},
    {"field_key": "unit", "guide_level": 1,
     "guide_text": "단위 선택"},

    # net_weight_kg
    {"field_key": "net_weight_kg", "guide_level": 3,
     "guide_text": "순중량(KG)을 입력하세요. 포장재를 제외한 물품 자체의 중량입니다. 패킹리스트(Packing List)의 Net Weight를 참조합니다. 소수점 3자리까지 기재할 수 있습니다."},
    {"field_key": "net_weight_kg", "guide_level": 2,
     "guide_text": "포장재 제외 순중량. P/L Net Weight 참조."},
    {"field_key": "net_weight_kg", "guide_level": 1,
     "guide_text": "순중량(KG)"},

    # ── section: price ──

    # settlement_amount
    {"field_key": "settlement_amount", "guide_level": 3,
     "guide_text": "결제금액을 입력하세요. 결제통화 기준으로 실제 지급하는 총 금액입니다. 인보이스 또는 수입계약서의 Total Amount와 일치해야 합니다. 소수점 2자리까지 기재합니다."},
    {"field_key": "settlement_amount", "guide_level": 2,
     "guide_text": "결제통화 기준 총 금액. 인보이스 금액 일치."},
    {"field_key": "settlement_amount", "guide_level": 1,
     "guide_text": "결제금액"},

    # settlement_currency
    {"field_key": "settlement_currency", "guide_level": 3,
     "guide_text": "결제통화를 선택하세요. 수입계약서에 명시된 통화입니다. USD(미국 달러), EUR(유로), JPY(일본 엔), CNY(중국 위안) 중 선택합니다. 환율 적용의 기준이 됩니다."},
    {"field_key": "settlement_currency", "guide_level": 2,
     "guide_text": "계약서 결제통화. 환율 적용 기준."},
    {"field_key": "settlement_currency", "guide_level": 1,
     "guide_text": "통화 선택"},

    # exchange_rate
    {"field_key": "exchange_rate", "guide_level": 3,
     "guide_text": "환율을 입력하세요. 관세청장이 고시한 주간 환율을 적용합니다. 결제통화 1단위당 원화(KRW) 금액입니다. 수입신고일 기준 해당 주의 고시 환율을 CalcPanel에서 확인할 수 있습니다. 환율 오류는 과세가격 전체에 영향을 주므로 반드시 정확히 입력하세요."},
    {"field_key": "exchange_rate", "guide_level": 2,
     "guide_text": "관세청 고시 주간 환율. CalcPanel 참조."},
    {"field_key": "exchange_rate", "guide_level": 1,
     "guide_text": "고시 환율"},

    # taxable_value_krw
    {"field_key": "taxable_value_krw", "guide_level": 3,
     "guide_text": "과세가격(원화)은 자동 계산됩니다. CIF 가격 × 환율로 산출됩니다. FOB 조건이면 운임과 보험료를 더한 CIF 가격이 기준입니다. CalcPanel에서 계산 결과를 확인하세요. 이 금액이 관세 산출의 기준이 됩니다."},
    {"field_key": "taxable_value_krw", "guide_level": 2,
     "guide_text": "CIF×환율 자동계산. 관세 산출 기준."},
    {"field_key": "taxable_value_krw", "guide_level": 1,
     "guide_text": "자동 계산"},

    # incoterms
    {"field_key": "incoterms", "guide_level": 3,
     "guide_text": "인코텀즈(인도조건)를 선택하세요. 수입계약서의 무역 조건과 일치해야 합니다. FOB(본선인도), CIF(운임보험료포함), CFR(운임포함) 등이 있습니다. 인코텀즈에 따라 과세가격 산출 방법이 달라집니다. CIF가 아닌 경우 운임/보험료를 별도로 가산해야 합니다."},
    {"field_key": "incoterms", "guide_level": 2,
     "guide_text": "계약서 무역조건. 과세가격 산출 방법 결정."},
    {"field_key": "incoterms", "guide_level": 1,
     "guide_text": "인도조건"},

    # ── section: transport ──

    # transport_mode
    {"field_key": "transport_mode", "guide_level": 3,
     "guide_text": "운송형태를 선택하세요. 해상운송이면 '해상', 항공운송이면 '항공'을 선택합니다. B/L(선하증권)이면 해상, AWB(항공화물운송장)이면 항공입니다. 대부분의 일반 수입화물은 '해상'입니다."},
    {"field_key": "transport_mode", "guide_level": 2,
     "guide_text": "B/L=해상, AWB=항공. 대부분 해상."},
    {"field_key": "transport_mode", "guide_level": 1,
     "guide_text": "운송형태"},

    # bl_no
    {"field_key": "bl_no", "guide_level": 3,
     "guide_text": "B/L(선하증권) 또는 AWB(항공화물운송장) 번호를 입력하세요. 참조문서에 기재된 번호를 정확히 옮깁니다. 이 번호로 화물 추적과 통관이 이루어지므로 한 자도 틀리면 안 됩니다."},
    {"field_key": "bl_no", "guide_level": 2,
     "guide_text": "B/L 또는 AWB 번호. 참조문서 일치 필수."},
    {"field_key": "bl_no", "guide_level": 1,
     "guide_text": "B/L 번호"},

    # loading_port
    {"field_key": "loading_port", "guide_level": 3,
     "guide_text": "선적항(Port of Loading)을 입력하세요. 물품이 선적된 해외 항구입니다. B/L에 기재된 Port of Loading을 확인합니다. 예: Ho Chi Minh, Vietnam / Hamburg, Germany."},
    {"field_key": "loading_port", "guide_level": 2,
     "guide_text": "B/L 선적항. 해외 항구."},
    {"field_key": "loading_port", "guide_level": 1,
     "guide_text": "선적항"},

    # discharge_port
    {"field_key": "discharge_port", "guide_level": 3,
     "guide_text": "양륙항(도착항)을 입력하세요. 물품이 도착한 국내 항만입니다. B/L에 기재된 Port of Discharge를 확인합니다. 예: Busan, Korea / Incheon, Korea. 이 항구의 관할 세관에서 수입통관이 이루어집니다."},
    {"field_key": "discharge_port", "guide_level": 2,
     "guide_text": "B/L 양륙항. 국내 도착 항구."},
    {"field_key": "discharge_port", "guide_level": 1,
     "guide_text": "양륙항"},

    # arrival_date
    {"field_key": "arrival_date", "guide_level": 3,
     "guide_text": "입항일을 입력하세요. 선박/항공기가 국내 항만에 도착한 날짜입니다. YYYY-MM-DD 형식으로 기재합니다. 수입신고는 입항 전후에 할 수 있으며, 입항일 기준으로 보세구역 반입 기한이 산정됩니다."},
    {"field_key": "arrival_date", "guide_level": 2,
     "guide_text": "선박 도착일. 보세구역 반입 기한 기준."},
    {"field_key": "arrival_date", "guide_level": 1,
     "guide_text": "입항일"},

    # unloading_date
    {"field_key": "unloading_date", "guide_level": 3,
     "guide_text": "반입일을 입력하세요. 물품이 보세구역에 반입(하역)된 날짜입니다. 입항일 이후 며칠 내로 반입됩니다. 반입일부터 30일 이내에 수입신고를 해야 합니다."},
    {"field_key": "unloading_date", "guide_level": 2,
     "guide_text": "보세구역 반입일. 신고기한 30일 산정 기준."},
    {"field_key": "unloading_date", "guide_level": 1,
     "guide_text": "반입일"},

]

# ============================================================
# 2. 필드 매핑: 참조문서 → FormPanel (DocViewerPanel 하이라이트)
# ============================================================

FIELD_MAPPINGS = [
    {"field_key": "hs_code",             "source_doc": "IMPORT_DEC", "source_field": "hs_code",            "highlight_color": "orange"},
    {"field_key": "exporter_name",       "source_doc": "IMPORT_DEC", "source_field": "exporter_name",      "highlight_color": "yellow"},
    {"field_key": "settlement_amount",   "source_doc": "IMPORT_DEC", "source_field": "settlement_amount",  "highlight_color": "green"},
    {"field_key": "settlement_currency", "source_doc": "IMPORT_DEC", "source_field": "settlement_currency","highlight_color": "green"},
    {"field_key": "exchange_rate",       "source_doc": "IMPORT_DEC", "source_field": "exchange_rate",      "highlight_color": "blue"},
    {"field_key": "duty_rate",           "source_doc": "IMPORT_DEC", "source_field": "duty_rate",          "highlight_color": "purple"},
    {"field_key": "bl_no",               "source_doc": "IMPORT_DEC", "source_field": "bl_no",              "highlight_color": "yellow"},
    {"field_key": "origin_country",      "source_doc": "IMPORT_DEC", "source_field": "origin_country",     "highlight_color": "blue"},
]

# ============================================================
# 3. 태스크 필드: 45개 (10 sections)
# ============================================================

FIELDS = [
    # ── Section: declaration (신고정보) ── 4 fields
    {
        "field_key": "dec_no", "field_label": "신고번호",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": False,
        "section": "declaration", "placeholder": "02311-26-000152X",
        "help_text": "세관코드(5)-연도(2)-일련번호(6)+구분(1)",
        "validation_rule": {"pattern": "^[0-9]{5}-[0-9]{2}-[0-9]{6}[A-Z]$"},
    },
    {
        "field_key": "dec_date", "field_label": "신고일",
        "field_type": "date", "field_order": 2, "is_required": False, "is_critical": False,
        "section": "declaration", "placeholder": "2026-04-25",
    },
    {
        "field_key": "dec_type", "field_label": "신고구분",
        "field_type": "select", "field_order": 3, "is_required": False, "is_critical": False,
        "section": "declaration",
        "options": {"choices": ["수입", "수입(사용소비)", "보세건설장 반입"]},
        "help_text": "일반 수입은 '수입' 선택",
    },
    {
        "field_key": "customs_office", "field_label": "세관·과",
        "field_type": "text", "field_order": 4, "is_required": False, "is_critical": False,
        "section": "declaration", "placeholder": "부산세관 수입통관1과",
        "help_text": "도착항 관할 세관",
    },

    # ── Section: importer (수입자/납세의무자) ── 4 fields
    {
        "field_key": "taxpayer_name", "field_label": "납세의무자 상호",
        "field_type": "text", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "importer", "placeholder": "한양식품 주식회사",
        "help_text": "수입자의 정식 상호",
    },
    {
        "field_key": "customs_code", "field_label": "통관고유부호",
        "field_type": "text", "field_order": 6, "is_required": False, "is_critical": False,
        "section": "importer", "placeholder": "HYFK-023-45678",
        "help_text": "관세청 부여 통관고유부호",
        "validation_rule": {"pattern": "^[A-Z]{4}-[0-9]{3}-[0-9]{5}$"},
    },
    {
        "field_key": "biz_reg_no", "field_label": "사업자등록번호",
        "field_type": "text", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "importer", "placeholder": "123-45-67890",
        "validation_rule": {"pattern": "^[0-9]{3}-[0-9]{2}-[0-9]{5}$"},
    },
    {
        "field_key": "address", "field_label": "주소",
        "field_type": "text", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "importer", "placeholder": "서울특별시 서초구 양재대로 15",
        "help_text": "사업장 소재지",
    },

    # ── Section: overseas (해외거래처) ── 4 fields
    {
        "field_key": "overseas_code", "field_label": "해외거래처부호",
        "field_type": "text", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "overseas", "placeholder": "SSP-VN-20260",
        "help_text": "관세청 등록 해외거래처 식별부호",
    },
    {
        "field_key": "exporter_name", "field_label": "해외거래처(매도인) 상호",
        "field_type": "text", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "overseas", "placeholder": "Saigon Seafood Processing Co., Ltd.",
        "help_text": "해외 매도인 영문 정식 상호",
    },
    {
        "field_key": "origin_country", "field_label": "원산지국",
        "field_type": "text", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "overseas", "placeholder": "VN",
        "help_text": "물품 생산/제조 국가 ISO 2자리",
        "validation_rule": {"pattern": "^[A-Z]{2}$"},
    },
    {
        "field_key": "loading_country", "field_label": "적출국",
        "field_type": "text", "field_order": 12, "is_required": False, "is_critical": False,
        "section": "overseas", "placeholder": "VN",
        "help_text": "물품이 선적된 국가 ISO 2자리",
        "validation_rule": {"pattern": "^[A-Z]{2}$"},
    },

    # ── Section: goods (물품정보) ── 7 fields
    {
        "field_key": "hs_code", "field_label": "세번부호(HSK 10자리)",
        "field_type": "text", "field_order": 13, "is_required": False, "is_critical": True,
        "section": "goods", "placeholder": "0306171000",
        "help_text": "관세·통계통합품목분류표 10자리. 관세율 결정 기준",
        "validation_rule": {"pattern": "^[0-9]{10}$"},
    },
    {
        "field_key": "product_name_kr", "field_label": "품명(한글)",
        "field_type": "text", "field_order": 14, "is_required": False, "is_critical": False,
        "section": "goods", "placeholder": "냉동새우",
        "help_text": "관세율표상 한글 품명",
    },
    {
        "field_key": "product_name_en", "field_label": "거래품명(영문)",
        "field_type": "text", "field_order": 15, "is_required": False, "is_critical": False,
        "section": "goods", "placeholder": "Frozen Shrimp (Black Tiger, P&D, IQF)",
        "help_text": "인보이스/계약서상 영문 품명",
    },
    {
        "field_key": "spec", "field_label": "모델·규격",
        "field_type": "text", "field_order": 16, "is_required": False, "is_critical": False,
        "section": "goods", "placeholder": "Size 26/30, IQF",
    },
    {
        "field_key": "quantity", "field_label": "수량",
        "field_type": "number", "field_order": 17, "is_required": False, "is_critical": False,
        "section": "goods", "placeholder": "10000",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "unit", "field_label": "수량단위",
        "field_type": "select", "field_order": 18, "is_required": False, "is_critical": False,
        "section": "goods",
        "options": {"choices": ["KG", "MT", "EA", "SET", "UNIT", "PCS", "DOZ", "L"]},
    },
    {
        "field_key": "net_weight_kg", "field_label": "순중량(KG)",
        "field_type": "number", "field_order": 19, "is_required": False, "is_critical": False,
        "section": "goods", "placeholder": "10000.000",
        "validation_rule": {"min": 0, "decimal_places": 3},
    },

    # ── Section: price (가격정보) ── 5 fields
    {
        "field_key": "settlement_amount", "field_label": "결제금액",
        "field_type": "number", "field_order": 20, "is_required": False, "is_critical": True,
        "section": "price", "placeholder": "50000.00",
        "help_text": "결제통화 기준 총 지급 금액",
        "validation_rule": {"min": 0, "decimal_places": 2},
    },
    {
        "field_key": "settlement_currency", "field_label": "결제통화",
        "field_type": "select", "field_order": 21, "is_required": False, "is_critical": False,
        "section": "price",
        "options": {"choices": ["USD", "EUR", "JPY", "CNY"]},
    },
    {
        "field_key": "exchange_rate", "field_label": "환율",
        "field_type": "number", "field_order": 22, "is_required": False, "is_critical": True,
        "section": "price", "placeholder": "1350.00",
        "help_text": "관세청 고시 주간 환율 (결제통화 1단위당 KRW)",
        "validation_rule": {"min": 0, "decimal_places": 2},
    },
    {
        "field_key": "taxable_value_krw", "field_label": "과세가격(원화)",
        "field_type": "calculated", "field_order": 23, "is_required": False, "is_critical": True,
        "section": "price",
        "calculation": "CIF_value * exchange_rate",
        "help_text": "CIF 기준 과세가격 × 환율. FOB면 운임+보험료 가산",
    },
    {
        "field_key": "incoterms", "field_label": "인도조건",
        "field_type": "select", "field_order": 24, "is_required": False, "is_critical": False,
        "section": "price",
        "options": {"choices": ["FOB", "CIF", "CFR", "EXW", "DAP", "FCA", "CPT", "CIP", "DPU", "DDP"]},
        "help_text": "계약서 인코텀즈. 과세가격 산출 기준",
    },

    # ── Section: transport (운송정보) ── 6 fields
    {
        "field_key": "transport_mode", "field_label": "운송형태",
        "field_type": "select", "field_order": 25, "is_required": False, "is_critical": False,
        "section": "transport",
        "options": {"choices": ["해상", "항공", "철도", "육상(도로)", "우편", "복합운송"]},
    },
    {
        "field_key": "bl_no", "field_label": "B/L(AWB)번호",
        "field_type": "text", "field_order": 26, "is_required": False, "is_critical": False,
        "section": "transport", "placeholder": "COSU6123456789",
        "help_text": "선하증권 또는 항공화물운송장 번호",
    },
    {
        "field_key": "loading_port", "field_label": "선적항",
        "field_type": "text", "field_order": 27, "is_required": False, "is_critical": False,
        "section": "transport", "placeholder": "Ho Chi Minh, Vietnam",
    },
    {
        "field_key": "discharge_port", "field_label": "양륙항(도착항)",
        "field_type": "text", "field_order": 28, "is_required": False, "is_critical": False,
        "section": "transport", "placeholder": "Busan, Korea",
        "help_text": "국내 도착 항구. 관할 세관 결정",
    },
    {
        "field_key": "arrival_date", "field_label": "입항일",
        "field_type": "date", "field_order": 29, "is_required": False, "is_critical": False,
        "section": "transport", "placeholder": "2026-04-22",
    },
    {
        "field_key": "unloading_date", "field_label": "반입일",
        "field_type": "date", "field_order": 30, "is_required": False, "is_critical": False,
        "section": "transport", "placeholder": "2026-04-23",
        "help_text": "보세구역 반입일. 신고기한 30일 산정 기준",
    },

    # ── Section: tax (세액) ── 6 fields
    {
        "field_key": "duty_rate", "field_label": "관세율(%)",
        "field_type": "number", "field_order": 31, "is_required": False, "is_critical": True,
        "section": "tax", "placeholder": "20.0",
        "help_text": "HS코드별 관세율. 기본/양허/FTA 중 최저 적용",
        "validation_rule": {"min": 0, "max": 100, "decimal_places": 1},
    },
    {
        "field_key": "duty_amount", "field_label": "관세액",
        "field_type": "calculated", "field_order": 32, "is_required": False, "is_critical": True,
        "section": "tax",
        "calculation": "floor(taxable_value_krw * duty_rate / 100, -1)",
        "help_text": "과세가격(원화) × 관세율. 10원 미만 절사",
    },
    {
        "field_key": "vat_amount", "field_label": "부가세액",
        "field_type": "calculated", "field_order": 33, "is_required": False, "is_critical": False,
        "section": "tax",
        "calculation": "floor((taxable_value_krw + duty_amount) * 0.10, -1)",
        "help_text": "(과세가격+관세액) × 10%. 10원 미만 절사",
    },
    {
        "field_key": "education_tax", "field_label": "교육세",
        "field_type": "number", "field_order": 34, "is_required": False, "is_critical": False,
        "section": "tax", "placeholder": "0",
        "help_text": "일부 품목(주류, 담배 등)에만 해당. 비해당 시 0",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "agriculture_tax", "field_label": "농어촌특별세",
        "field_type": "number", "field_order": 35, "is_required": False, "is_critical": False,
        "section": "tax", "placeholder": "0",
        "help_text": "FTA 감면 시 부과. 비해당 시 0",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "total_tax", "field_label": "총납부세액",
        "field_type": "calculated", "field_order": 36, "is_required": False, "is_critical": True,
        "section": "tax",
        "calculation": "duty_amount + vat_amount + education_tax + agriculture_tax",
        "help_text": "관세+부가세+교육세+농특세 합계",
    },

    # ── Section: addition (가산요소, 대리급 이상) ── 3 fields
    {
        "field_key": "commission", "field_label": "수수료(원화)",
        "field_type": "number", "field_order": 37, "is_required": False, "is_critical": False,
        "section": "addition", "placeholder": "0",
        "help_text": "구매수수료 외의 중개수수료. 과세가격 가산 대상",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "container_cost", "field_label": "용기비용(원화)",
        "field_type": "number", "field_order": 38, "is_required": False, "is_critical": False,
        "section": "addition", "placeholder": "0",
        "help_text": "물품과 함께 수입되는 용기/컨테이너 비용",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "royalty", "field_label": "로열티(원화)",
        "field_type": "number", "field_order": 39, "is_required": False, "is_critical": False,
        "section": "addition", "placeholder": "0",
        "help_text": "특허권/상표권 사용료. 과세가격 가산 대상",
        "validation_rule": {"min": 0},
    },

    # ── Section: deduction (공제요소, 과장급) ── 2 fields
    {
        "field_key": "installation_cost", "field_label": "설치비(원화)",
        "field_type": "number", "field_order": 40, "is_required": False, "is_critical": False,
        "section": "deduction", "placeholder": "0",
        "help_text": "수입 후 설치·조립 비용. 과세가격 공제 대상",
        "validation_rule": {"min": 0},
    },
    {
        "field_key": "inland_freight", "field_label": "국내운송비(원화)",
        "field_type": "number", "field_order": 41, "is_required": False, "is_critical": False,
        "section": "deduction", "placeholder": "0",
        "help_text": "수입항 이후 국내 운송비. 과세가격 공제 대상",
        "validation_rule": {"min": 0},
    },

    # ── Section: fta (FTA/원산지, 과장급) ── 4 fields
    {
        "field_key": "fta_agreement", "field_label": "FTA 협정",
        "field_type": "select", "field_order": 42, "is_required": False, "is_critical": False,
        "section": "fta",
        "options": {"choices": ["한-베트남 FTA", "한-EU FTA", "한-중 FTA", "한-아세안 FTA", "한-미 FTA", "RCEP", "해당없음"]},
        "help_text": "적용할 FTA 협정 선택",
    },
    {
        "field_key": "co_cert_no", "field_label": "원산지증명서 번호",
        "field_type": "text", "field_order": 43, "is_required": False, "is_critical": False,
        "section": "fta", "placeholder": "KV-CO-2026-001234",
        "help_text": "원산지증명서(C/O)에 기재된 고유번호",
    },
    {
        "field_key": "fta_duty_rate", "field_label": "FTA 관세율(%)",
        "field_type": "number", "field_order": 44, "is_required": False, "is_critical": False,
        "section": "fta", "placeholder": "0.0",
        "help_text": "FTA 협정에 따른 특혜관세율",
        "validation_rule": {"min": 0, "max": 100, "decimal_places": 1},
    },
    {
        "field_key": "fta_reduction_flag", "field_label": "FTA 감면 적용",
        "field_type": "select", "field_order": 45, "is_required": False, "is_critical": False,
        "section": "fta",
        "options": {"choices": ["Y", "N"]},
        "help_text": "FTA 특혜관세 감면 적용 여부",
    },
]

# ============================================================
# 4. 레이아웃: DocViewerPanel(25%) + FormPanel(40%) + CalcPanel(35%)
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "left": {"panel": "DocViewerPanel", "width": "25%"},
    "center": {"panel": "FormPanel", "width": "40%"},
    "right": {"panel": "CalcPanel", "width": "35%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "FormPanel"},
        {"name": "신고서", "panel": "DocViewerPanel"},
        {"name": "계산", "panel": "CalcPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 데이터: 3 Tier × 3 Career = 9종
# ============================================================

# ────────────────────────────────────────────────────────
# NCS (식품원료): HS 0306.17 냉동새우, FOB $50,000, 관세율 20%, 환율 1350
# ────────────────────────────────────────────────────────

_NCS_IMPORTER = {
    "name": "한양식품 주식회사",
    "customs_code": "HYFK-023-45678",
    "biz_reg_no": "214-86-12345",
    "address": "서울특별시 서초구 양재대로 15",
}

_NCS_BASE_ANSWER = {
    # declaration
    "dec_no": "02311-26-000438X",
    "dec_date": "2026-04-25",
    "dec_type": "수입",
    "customs_office": "부산세관 수입통관1과",
    # importer
    "taxpayer_name": "한양식품 주식회사",
    "customs_code": "HYFK-023-45678",
    "biz_reg_no": "214-86-12345",
    "address": "서울특별시 서초구 양재대로 15",
    # overseas
    "overseas_code": "SSP-VN-20260",
    "exporter_name": "Saigon Seafood Processing Co., Ltd.",
    "origin_country": "VN",
    "loading_country": "VN",
    # goods
    "hs_code": "0306171000",
    "product_name_kr": "냉동새우",
    "product_name_en": "Frozen Shrimp (Black Tiger, Peeled & Deveined, IQF), Size: 26/30",
    "spec": "Black Tiger, P&D, IQF, Size 26/30",
    "quantity": 10000,
    "unit": "KG",
    "net_weight_kg": 10000.000,
    # price — FOB $50,000, 운임 $3,000 + 보험료 $500 = CIF $53,500
    "settlement_amount": 50000.00,
    "settlement_currency": "USD",
    "exchange_rate": 1350.00,
    "taxable_value_krw": 72225000,   # CIF 53,500 × 1,350
    "incoterms": "FOB",
    # transport
    "transport_mode": "해상",
    "bl_no": "COSCO26BUS04381",
    "loading_port": "Ho Chi Minh, Vietnam",
    "discharge_port": "Busan, Korea",
    "arrival_date": "2026-04-22",
    "unloading_date": "2026-04-23",
    # tax — 관세율 20%
    "duty_rate": 20.0,
    "duty_amount": 14445000,         # 72,225,000 × 20% = 14,445,000
    "vat_amount": 8667000,           # (72,225,000 + 14,445,000) × 10% = 8,667,000
    "education_tax": 0,
    "agriculture_tax": 0,
    "total_tax": 23112000,           # 14,445,000 + 8,667,000
}

# NCS senior: +addition (수수료 500,000, 용기비용 200,000, 로열티 0)
_NCS_SENIOR_ANSWER = {
    **_NCS_BASE_ANSWER,
    "commission": 500000,
    "container_cost": 200000,
    "royalty": 0,
    # 과세가격 재계산: 72,225,000 + 500,000 + 200,000 = 72,925,000
    "taxable_value_krw": 72925000,
    "duty_amount": 14585000,         # 72,925,000 × 20% = 14,585,000
    "vat_amount": 8751000,           # (72,925,000 + 14,585,000) × 10% = 8,751,000
    "total_tax": 23336000,           # 14,585,000 + 8,751,000
}

# NCS manager: +addition + deduction + fta
# FTA: 한-베트남 FTA, 관세율 0%, C/O 있음
_NCS_MANAGER_ANSWER = {
    **_NCS_BASE_ANSWER,
    # addition
    "commission": 500000,
    "container_cost": 200000,
    "royalty": 0,
    # deduction
    "installation_cost": 0,
    "inland_freight": 350000,
    # fta
    "fta_agreement": "한-베트남 FTA",
    "co_cert_no": "KV-CO-2026-004381",
    "fta_duty_rate": 0.0,
    "fta_reduction_flag": "Y",
    # 과세가격: 72,225,000 + 500,000 + 200,000 - 350,000 = 72,575,000
    "taxable_value_krw": 72575000,
    # FTA 적용 관세율 0%
    "duty_rate": 0.0,
    "duty_amount": 0,
    "vat_amount": 7257500,           # (72,575,000 + 0) × 10% = 7,257,500
    "agriculture_tax": 0,
    "total_tax": 7257500,            # 0 + 7,257,500
}

_NCS_REF_DOCS_BASE = [
    {
        "doc_type": "IMPORT_DEC",
        "doc_name": "수입신고서 양식 — 냉동새우 (FOB)",
        "data": {
            "declaration": {
                "dec_no": "02311-26-000438X",
                "dec_date": "2026-04-25",
                "dec_type": "수입",
                "customs_office": "부산세관 수입통관1과",
            },
            "importer": {
                "name": "한양식품 주식회사",
                "customs_code": "HYFK-023-45678",
                "biz_reg_no": "214-86-12345",
                "address": "서울특별시 서초구 양재대로 15",
            },
            "overseas": {
                "exporter_name": "Saigon Seafood Processing Co., Ltd.",
                "exporter_country": "VN",
                "overseas_code": "SSP-VN-20260",
                "origin_country": "VN",
                "loading_country": "VN",
            },
            "goods": {
                "hs_code": "0306171000",
                "product_name_kr": "냉동새우",
                "product_name_en": "Frozen Shrimp (Black Tiger, Peeled & Deveined, IQF), Size: 26/30",
                "spec": "Black Tiger, P&D, IQF, Size 26/30",
                "quantity": 10000,
                "unit": "KG",
                "net_weight_kg": 10000.000,
            },
            "price": {
                "settlement_amount": 50000.00,
                "settlement_currency": "USD",
                "exchange_rate": 1350.00,
                "incoterms": "FOB",
                "freight_estimate_usd": 3000.00,
                "insurance_estimate_usd": 500.00,
                "cif_value_usd": 53500.00,
                "taxable_value_krw": 72225000,
            },
            "transport": {
                "transport_mode": "해상",
                "bl_no": "COSCO26BUS04381",
                "loading_port": "Ho Chi Minh, Vietnam",
                "discharge_port": "Busan, Korea",
                "arrival_date": "2026-04-22",
                "unloading_date": "2026-04-23",
            },
            "tax": {
                "duty_rate": 20.0,
                "duty_amount": 14445000,
                "vat_amount": 8667000,
                "education_tax": 0,
                "agriculture_tax": 0,
                "total_tax": 23112000,
            },
        },
    },
]

_NCS_TASK_DATA = {
    "buyer_company": "한양식품 주식회사",
    "seller_company": "Saigon Seafood Processing Co., Ltd.",
    "product_name": "냉동새우 (Black Tiger, IQF)",
    "product_name_en": "Frozen Shrimp (Black Tiger, P&D, IQF)",
    "origin_country": "VN",
    "incoterms": "FOB",
    "settlement_currency": "USD",
    "settlement_amount": 50000.00,
    "exchange_rate": 1350.00,
    "hs_code": "0306171000",
    "duty_rate": 20.0,
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김관세사",
        "text": "수입신고서 잘 작성했습니다. HS코드, 과세가격, 세액 모두 정확합니다. 세관에 전자신고 접수하겠습니다.",
    },
    "minor_error": {
        "from": "김관세사",
        "text": "일부 항목에 오류가 있습니다. 과세가격 산출이나 세액 계산을 다시 확인해주세요. 환율 적용이 맞는지도 점검해보세요.",
    },
    "major_error": {
        "from": "김관세사",
        "text": "수입신고서에 중대한 오류가 있습니다. HS코드가 다르면 관세율 자체가 바뀌고, 과세가격이 틀리면 세액 전체가 달라집니다. 처음부터 다시 확인해주세요.",
    },
}

# ────────────────────────────────────────────────────────
# 대기업 (산업기계): HS 8458.11 CNC 선반, CIF EUR200,000, 관세율 8%, 환율 1480
# ────────────────────────────────────────────────────────

_LARGE_IMPORTER = {
    "name": "대한정밀기계 주식회사",
    "customs_code": "DHPM-056-78901",
    "biz_reg_no": "131-81-56789",
    "address": "인천광역시 남동구 공단로 220",
}

_LARGE_BASE_ANSWER = {
    # declaration
    "dec_no": "02012-26-001205X",
    "dec_date": "2026-05-20",
    "dec_type": "수입",
    "customs_office": "부산세관 수입통관2과",
    # importer
    "taxpayer_name": "대한정밀기계 주식회사",
    "customs_code": "DHPM-056-78901",
    "biz_reg_no": "131-81-56789",
    "address": "인천광역시 남동구 공단로 220",
    # overseas
    "overseas_code": "MMB-DE-20260",
    "exporter_name": "Muller Maschinenbau GmbH",
    "origin_country": "DE",
    "loading_country": "DE",
    # goods
    "hs_code": "8458110000",
    "product_name_kr": "수치제어식 수평형 선반",
    "product_name_en": "CNC Lathe Machine, Model: ML-3200X, Spindle Speed 4500RPM, Chuck Size 300mm",
    "spec": "ML-3200X, Spindle 4500RPM, Chuck 300mm, 2-Axis CNC",
    "quantity": 2,
    "unit": "UNIT",
    "net_weight_kg": 8500.000,
    # price — CIF EUR200,000 (CIF이므로 그대로 과세가격)
    "settlement_amount": 200000.00,
    "settlement_currency": "EUR",
    "exchange_rate": 1480.00,
    "taxable_value_krw": 296000000,  # 200,000 × 1,480
    "incoterms": "CIF",
    # transport
    "transport_mode": "해상",
    "bl_no": "HLCU26HAM05123",
    "loading_port": "Hamburg, Germany",
    "discharge_port": "Busan, Korea",
    "arrival_date": "2026-05-17",
    "unloading_date": "2026-05-18",
    # tax — 관세율 8%
    "duty_rate": 8.0,
    "duty_amount": 23680000,         # 296,000,000 × 8% = 23,680,000
    "vat_amount": 31968000,          # (296,000,000 + 23,680,000) × 10% = 31,968,000
    "education_tax": 0,
    "agriculture_tax": 0,
    "total_tax": 55648000,           # 23,680,000 + 31,968,000
}

# large_corp senior: +addition (수수료 2,000,000, 용기비용 500,000, 로열티 3,000,000)
_LARGE_SENIOR_ANSWER = {
    **_LARGE_BASE_ANSWER,
    "commission": 2000000,
    "container_cost": 500000,
    "royalty": 3000000,
    # 과세가격: 296,000,000 + 2,000,000 + 500,000 + 3,000,000 = 301,500,000
    "taxable_value_krw": 301500000,
    "duty_amount": 24120000,         # 301,500,000 × 8% = 24,120,000
    "vat_amount": 32562000,          # (301,500,000 + 24,120,000) × 10% = 32,562,000
    "total_tax": 56682000,           # 24,120,000 + 32,562,000
}

# large_corp manager: +addition + deduction + fta
# FTA: 한-EU FTA, 관세율 0%, C/O 있음
_LARGE_MANAGER_ANSWER = {
    **_LARGE_BASE_ANSWER,
    # addition
    "commission": 2000000,
    "container_cost": 500000,
    "royalty": 3000000,
    # deduction — 설치비(독일 기술자 파견), 국내운송비
    "installation_cost": 15000000,
    "inland_freight": 2500000,
    # fta
    "fta_agreement": "한-EU FTA",
    "co_cert_no": "EU-CO-2026-ML3200X",
    "fta_duty_rate": 0.0,
    "fta_reduction_flag": "Y",
    # 과세가격: 296,000,000 + 2,000,000 + 500,000 + 3,000,000 - 15,000,000 - 2,500,000 = 284,000,000
    "taxable_value_krw": 284000000,
    "duty_rate": 0.0,
    "duty_amount": 0,
    "vat_amount": 28400000,          # (284,000,000 + 0) × 10% = 28,400,000
    "agriculture_tax": 0,
    "total_tax": 28400000,
}

_LARGE_REF_DOCS_BASE = [
    {
        "doc_type": "IMPORT_DEC",
        "doc_name": "수입신고서 양식 — CNC 선반 (CIF)",
        "data": {
            "declaration": {
                "dec_no": "02012-26-001205X",
                "dec_date": "2026-05-20",
                "dec_type": "수입",
                "customs_office": "부산세관 수입통관2과",
            },
            "importer": {
                "name": "대한정밀기계 주식회사",
                "customs_code": "DHPM-056-78901",
                "biz_reg_no": "131-81-56789",
                "address": "인천광역시 남동구 공단로 220",
            },
            "overseas": {
                "exporter_name": "Muller Maschinenbau GmbH",
                "exporter_country": "DE",
                "overseas_code": "MMB-DE-20260",
                "origin_country": "DE",
                "loading_country": "DE",
            },
            "goods": {
                "hs_code": "8458110000",
                "product_name_kr": "수치제어식 수평형 선반",
                "product_name_en": "CNC Lathe Machine, Model: ML-3200X, Spindle Speed 4500RPM, Chuck Size 300mm",
                "spec": "ML-3200X, Spindle 4500RPM, Chuck 300mm, 2-Axis CNC",
                "quantity": 2,
                "unit": "UNIT",
                "net_weight_kg": 8500.000,
            },
            "price": {
                "settlement_amount": 200000.00,
                "settlement_currency": "EUR",
                "exchange_rate": 1480.00,
                "incoterms": "CIF",
                "cif_value_eur": 200000.00,
                "taxable_value_krw": 296000000,
            },
            "transport": {
                "transport_mode": "해상",
                "bl_no": "HLCU26HAM05123",
                "loading_port": "Hamburg, Germany",
                "discharge_port": "Busan, Korea",
                "arrival_date": "2026-05-17",
                "unloading_date": "2026-05-18",
            },
            "tax": {
                "duty_rate": 8.0,
                "duty_amount": 23680000,
                "vat_amount": 31968000,
                "education_tax": 0,
                "agriculture_tax": 0,
                "total_tax": 55648000,
            },
        },
    },
]

_LARGE_TASK_DATA = {
    "buyer_company": "대한정밀기계 주식회사",
    "seller_company": "Muller Maschinenbau GmbH",
    "product_name": "CNC 선반 (ML-3200X)",
    "product_name_en": "CNC Lathe Machine, Model: ML-3200X",
    "origin_country": "DE",
    "incoterms": "CIF",
    "settlement_currency": "EUR",
    "settlement_amount": 200000.00,
    "exchange_rate": 1480.00,
    "hs_code": "8458110000",
    "duty_rate": 8.0,
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "박관세사",
        "text": "수입신고서 정확하게 작성했습니다. CIF 조건이라 과세가격 산출도 깔끔하네요. 세관 전자신고 진행하겠습니다.",
    },
    "minor_error": {
        "from": "박관세사",
        "text": "몇 가지 항목에서 오류가 보입니다. EUR 환율 적용이나 세액 계산을 다시 확인해주세요. 금액이 크니까 오차도 커집니다.",
    },
    "major_error": {
        "from": "박관세사",
        "text": "수입신고서에 심각한 오류가 있습니다. 이 규모의 설비 수입에서 HS코드나 과세가격이 틀리면 사후 추징 대상이 됩니다. 전면 재검토가 필요합니다.",
    },
}

# ────────────────────────────────────────────────────────
# 중소기업 (소비재): HS 6109.10 티셔츠, FOB $15,000, 관세율 13%, 환율 1350
# ────────────────────────────────────────────────────────

_SMALL_IMPORTER = {
    "name": "주식회사 모바일플러스",
    "customs_code": "MBPL-089-23456",
    "biz_reg_no": "119-87-34567",
    "address": "서울특별시 구로구 디지털로 42",
}

_SMALL_BASE_ANSWER = {
    # declaration
    "dec_no": "02512-26-000892X",
    "dec_date": "2026-04-10",
    "dec_type": "수입",
    "customs_office": "인천세관 수입통관과",
    # importer
    "taxpayer_name": "주식회사 모바일플러스",
    "customs_code": "MBPL-089-23456",
    "biz_reg_no": "119-87-34567",
    "address": "서울특별시 구로구 디지털로 42",
    # overseas
    "overseas_code": "SZT-CN-20260",
    "exporter_name": "Shenzhen Textile Trading Co., Ltd.",
    "origin_country": "CN",
    "loading_country": "CN",
    # goods
    "hs_code": "6109100000",
    "product_name_kr": "면 티셔츠",
    "product_name_en": "Cotton T-Shirt, Unisex, Round Neck, Short Sleeve, Various Colors",
    "spec": "Unisex, Round Neck, Short Sleeve, 100% Cotton, Sizes S-XL",
    "quantity": 5000,
    "unit": "EA",
    "net_weight_kg": 1250.000,
    # price — FOB $15,000, 운임 $1,200 + 보험료 $180 = CIF $16,380
    "settlement_amount": 15000.00,
    "settlement_currency": "USD",
    "exchange_rate": 1350.00,
    "taxable_value_krw": 22113000,   # CIF 16,380 × 1,350
    "incoterms": "FOB",
    # transport
    "transport_mode": "해상",
    "bl_no": "EGLV26SZN04012",
    "loading_port": "Shenzhen, China",
    "discharge_port": "Incheon, Korea",
    "arrival_date": "2026-04-07",
    "unloading_date": "2026-04-08",
    # tax — 관세율 13%
    "duty_rate": 13.0,
    "duty_amount": 2874690,          # 22,113,000 × 13% = 2,874,690 → 2,874,690 (10원 미만 절사)
    "vat_amount": 2498769,           # (22,113,000 + 2,874,690) × 10% = 2,498,769 → 2,498,760 절사... 계산 재확인
    "education_tax": 0,
    "agriculture_tax": 0,
    "total_tax": 5373450,
}

# 정밀 계산 재확인 (10원 미만 절사)
# duty_amount = floor(22,113,000 * 0.13 / 10) * 10 = floor(2,874,690 / 10) * 10 = 2,874,690 (이미 10의 배수)
# vat_amount = floor((22,113,000 + 2,874,690) * 0.10 / 10) * 10 = floor(24,987,690 * 0.10 / 10) * 10
#            = floor(2,498,769 / 10) * 10 = 2,498,760
# total_tax = 2,874,690 + 2,498,760 = 5,373,450

_SMALL_BASE_ANSWER["duty_amount"] = 2874690
_SMALL_BASE_ANSWER["vat_amount"] = 2498760
_SMALL_BASE_ANSWER["total_tax"] = 5373450

# small_corp senior: +addition (수수료 150,000, 용기비용 0, 로열티 0)
_SMALL_SENIOR_ANSWER = {
    **_SMALL_BASE_ANSWER,
    "commission": 150000,
    "container_cost": 0,
    "royalty": 0,
    # 과세가격: 22,113,000 + 150,000 = 22,263,000
    "taxable_value_krw": 22263000,
    # duty = floor(22,263,000 × 0.13 / 10) × 10 = floor(2,894,190 / 10) × 10 = 2,894,190
    "duty_amount": 2894190,
    # vat = floor((22,263,000 + 2,894,190) × 0.10 / 10) × 10 = floor(25,157,190 × 0.10 / 10) × 10
    #     = floor(2,515,719 / 10) × 10 = 2,515,710
    "vat_amount": 2515710,
    "total_tax": 5409900,            # 2,894,190 + 2,515,710
}

# small_corp manager: +addition + deduction + fta
# FTA: 한-중 FTA, 관세율 6.5%, C/O 있음
_SMALL_MANAGER_ANSWER = {
    **_SMALL_BASE_ANSWER,
    # addition
    "commission": 150000,
    "container_cost": 0,
    "royalty": 0,
    # deduction
    "installation_cost": 0,
    "inland_freight": 120000,
    # fta
    "fta_agreement": "한-중 FTA",
    "co_cert_no": "KC-CO-2026-008921",
    "fta_duty_rate": 6.5,
    "fta_reduction_flag": "Y",
    # 과세가격: 22,113,000 + 150,000 - 120,000 = 22,143,000
    "taxable_value_krw": 22143000,
    # FTA 관세율 6.5%
    "duty_rate": 6.5,
    # duty = floor(22,143,000 × 0.065 / 10) × 10 = floor(1,439,295 / 10) × 10 = 1,439,290
    "duty_amount": 1439290,
    # vat = floor((22,143,000 + 1,439,290) × 0.10 / 10) × 10 = floor(23,582,290 × 0.10 / 10) × 10
    #     = floor(2,358,229 / 10) × 10 = 2,358,220
    "vat_amount": 2358220,
    # 농특세: FTA 감면액의 20% = (기본관세 - FTA관세) × 20%
    # 기본관세 = 22,143,000 × 13% = floor(2,878,590/10)*10 = 2,878,590
    # FTA관세 = 1,439,290
    # 감면액 = 2,878,590 - 1,439,290 = 1,439,300
    # 농특세 = floor(1,439,300 × 0.20 / 10) × 10 = floor(287,860 / 10) × 10 = 287,860
    "agriculture_tax": 287860,
    "total_tax": 4085370,            # 1,439,290 + 2,358,220 + 287,860
}

_SMALL_REF_DOCS_BASE = [
    {
        "doc_type": "IMPORT_DEC",
        "doc_name": "수입신고서 양식 — 면 티셔츠 (FOB)",
        "data": {
            "declaration": {
                "dec_no": "02512-26-000892X",
                "dec_date": "2026-04-10",
                "dec_type": "수입",
                "customs_office": "인천세관 수입통관과",
            },
            "importer": {
                "name": "주식회사 모바일플러스",
                "customs_code": "MBPL-089-23456",
                "biz_reg_no": "119-87-34567",
                "address": "서울특별시 구로구 디지털로 42",
            },
            "overseas": {
                "exporter_name": "Shenzhen Textile Trading Co., Ltd.",
                "exporter_country": "CN",
                "overseas_code": "SZT-CN-20260",
                "origin_country": "CN",
                "loading_country": "CN",
            },
            "goods": {
                "hs_code": "6109100000",
                "product_name_kr": "면 티셔츠",
                "product_name_en": "Cotton T-Shirt, Unisex, Round Neck, Short Sleeve, Various Colors",
                "spec": "Unisex, Round Neck, Short Sleeve, 100% Cotton, Sizes S-XL",
                "quantity": 5000,
                "unit": "EA",
                "net_weight_kg": 1250.000,
            },
            "price": {
                "settlement_amount": 15000.00,
                "settlement_currency": "USD",
                "exchange_rate": 1350.00,
                "incoterms": "FOB",
                "freight_estimate_usd": 1200.00,
                "insurance_estimate_usd": 180.00,
                "cif_value_usd": 16380.00,
                "taxable_value_krw": 22113000,
            },
            "transport": {
                "transport_mode": "해상",
                "bl_no": "EGLV26SZN04012",
                "loading_port": "Shenzhen, China",
                "discharge_port": "Incheon, Korea",
                "arrival_date": "2026-04-07",
                "unloading_date": "2026-04-08",
            },
            "tax": {
                "duty_rate": 13.0,
                "duty_amount": 2874690,
                "vat_amount": 2498760,
                "education_tax": 0,
                "agriculture_tax": 0,
                "total_tax": 5373450,
            },
        },
    },
]

_SMALL_TASK_DATA = {
    "buyer_company": "주식회사 모바일플러스",
    "seller_company": "Shenzhen Textile Trading Co., Ltd.",
    "product_name": "면 티셔츠",
    "product_name_en": "Cotton T-Shirt, Unisex, Round Neck, Short Sleeve",
    "origin_country": "CN",
    "incoterms": "FOB",
    "settlement_currency": "USD",
    "settlement_amount": 15000.00,
    "exchange_rate": 1350.00,
    "hs_code": "6109100000",
    "duty_rate": 13.0,
}

_SMALL_FEEDBACKS = {
    "normal": {
        "from": "관세사사무소",
        "text": "수입신고서 정확히 작성됐습니다. FOB 조건에 운임·보험료 가산도 잘 됐네요. 인천세관 접수 진행하겠습니다.",
    },
    "minor_error": {
        "from": "관세사사무소",
        "text": "일부 오류가 있습니다. 과세가격에 운임·보험료 가산이 제대로 됐는지, 세액 계산이 맞는지 확인해주세요.",
    },
    "major_error": {
        "from": "관세사사무소",
        "text": "수입신고서에 큰 오류가 있습니다. HS코드나 과세가격이 틀리면 세관에서 반려됩니다. 다시 확인해주세요.",
    },
}


# ============================================================
# 시나리오 메타 정보 및 조합
# ============================================================

_TIER_META = {
    "ncs": {
        "label": "NCS",
        "who": "김관세사",
        "industry": "식품",
        "importer": _NCS_IMPORTER,
        "base_answer": _NCS_BASE_ANSWER,
        "senior_answer": _NCS_SENIOR_ANSWER,
        "manager_answer": _NCS_MANAGER_ANSWER,
        "ref_docs": _NCS_REF_DOCS_BASE,
        "task_data": _NCS_TASK_DATA,
        "feedbacks": _NCS_FEEDBACKS,
    },
    "large_corp": {
        "label": "대기업",
        "who": "박관세사",
        "industry": "기계",
        "importer": _LARGE_IMPORTER,
        "base_answer": _LARGE_BASE_ANSWER,
        "senior_answer": _LARGE_SENIOR_ANSWER,
        "manager_answer": _LARGE_MANAGER_ANSWER,
        "ref_docs": _LARGE_REF_DOCS_BASE,
        "task_data": _LARGE_TASK_DATA,
        "feedbacks": _LARGE_FEEDBACKS,
    },
    "small_corp": {
        "label": "중소",
        "who": "관세사사무소",
        "industry": "섬유",
        "importer": _SMALL_IMPORTER,
        "base_answer": _SMALL_BASE_ANSWER,
        "senior_answer": _SMALL_SENIOR_ANSWER,
        "manager_answer": _SMALL_MANAGER_ANSWER,
        "ref_docs": _SMALL_REF_DOCS_BASE,
        "task_data": _SMALL_TASK_DATA,
        "feedbacks": _SMALL_FEEDBACKS,
    },
}

_CAREER_META = {
    "staff":   {"cl": "사원", "difficulty": 1, "time_pressure": False},
    "senior":  {"cl": "대리", "difficulty": 2, "time_pressure": False},
    "manager": {"cl": "과장", "difficulty": 3, "time_pressure": True},
}

_SCENARIO_TEXTS = {
    # NCS
    ("ncs", "staff"): (
        "한양식품 수입팀. 김관세사가 '베트남산 냉동새우 10톤 수입 건 신고서 작성해야 합니다. "
        "참조문서 보고 수입신고서 각 항목을 정확히 작성해주세요. FOB 조건이니까 운임과 보험료를 "
        "가산한 CIF 기준 과세가격을 산출해야 합니다. HS코드, 환율, 세액 계산 정확히 해주세요.'라고 지시했다."
    ),
    ("ncs", "senior"): (
        "한양식품 수입팀. 김관세사가 '냉동새우 수입신고서 작성 부탁합니다. 이번 건은 중개수수료와 "
        "용기비용이 발생했으니 가산요소도 반영해주세요. 과세가격에 수수료 50만원, 용기비용 20만원을 "
        "가산해야 합니다. 기본 항목과 세액 계산도 정확히 해주세요.'라고 지시했다."
    ),
    ("ncs", "manager"): (
        "한양식품 수입팀 과장으로서 냉동새우 수입신고서를 작성해야 한다. 이번 건은 한-베트남 FTA 적용 대상이다. "
        "원산지증명서(C/O)가 확보되어 FTA 특혜관세율 0%를 적용할 수 있다. 가산요소(수수료, 용기비용)와 "
        "공제요소(국내운송비)를 모두 반영하여 정확한 과세가격을 산출하고, FTA 관세율로 세액을 계산하라. "
        "세관 제출 기한이 오늘까지다."
    ),
    # large_corp
    ("large_corp", "staff"): (
        "대한정밀기계 구매팀. 박관세사가 '독일에서 CNC 선반 2대 수입 건 신고서를 작성해주세요. "
        "CIF 부산 조건, EUR 결제입니다. CIF 조건이니 결제금액이 곧 과세가격 기준입니다. "
        "EUR 환율 정확히 적용하고, HS코드와 관세율 확인해서 세액 산출해주세요.'라고 지시했다."
    ),
    ("large_corp", "senior"): (
        "대한정밀기계 구매팀. 박관세사가 'CNC 선반 수입신고서 작성 부탁합니다. 이번 건은 구매대행 "
        "수수료, 특수포장 용기비용, 기술 라이선스 로열티가 발생했습니다. 수수료 200만원, 용기비용 "
        "50만원, 로열티 300만원을 과세가격에 가산해주세요. 금액이 크니 계산 정확히 해주세요.'라고 지시했다."
    ),
    ("large_corp", "manager"): (
        "대한정밀기계 구매팀 과장으로서 CNC 선반 수입신고서를 작성해야 한다. 한-EU FTA 적용으로 관세율 0%를 "
        "적용받을 수 있다. 원산지증명서가 확보되어 있다. 가산요소(수수료 200만, 용기비용 50만, 로열티 300만)와 "
        "공제요소(설치비 1,500만, 국내운송비 250만)를 모두 반영해야 한다. "
        "설비 금액이 크므로 과세가격 산출에 오류가 있으면 추징 대상이 된다."
    ),
    # small_corp
    ("small_corp", "staff"): (
        "모바일플러스. 관세사사무소에서 '중국산 면 티셔츠 5,000장 수입신고서 작성해주세요. FOB 조건이니 "
        "운임과 보험료 가산해서 과세가격 산출해야 합니다. HS코드 6109.10, 관세율 13% 확인하고, "
        "환율 적용해서 세액 정확히 계산해주세요.'라고 연락이 왔다."
    ),
    ("small_corp", "senior"): (
        "모바일플러스. 관세사사무소에서 '티셔츠 수입신고서 작성 부탁합니다. 이번 건은 구매대행 수수료 "
        "15만원이 발생했으니 과세가격에 가산해주세요. 나머지 기본 항목과 세액 계산도 정확히 해주시면 "
        "됩니다.'라고 연락이 왔다."
    ),
    ("small_corp", "manager"): (
        "모바일플러스 과장으로서 면 티셔츠 수입신고서를 작성해야 한다. 한-중 FTA를 적용하면 관세율이 "
        "기본 13%에서 6.5%로 낮아진다. 원산지증명서가 확보되어 있다. 가산요소(수수료 15만)와 "
        "공제요소(국내운송비 12만)를 반영하고, FTA 적용 시 농어촌특별세도 계산해야 한다. "
        "세관 접수 기한이 오늘까지다."
    ),
}


def _build_scenarios():
    """3 Tier × 3 Career = 9개 시나리오 생성."""
    scenarios = []
    for tier, tmeta in _TIER_META.items():
        for career, cmeta in _CAREER_META.items():
            # 정답 선택
            if career == "staff":
                answer = tmeta["base_answer"]
            elif career == "senior":
                answer = tmeta["senior_answer"]
            else:
                answer = tmeta["manager_answer"]

            # 이벤트 구성
            events = []
            if career == "senior":
                events.append({
                    "trigger": "submit",
                    "type": "supplement_request",
                    "title": "세관 보완요구: HS코드 확인 필요",
                    "description": (
                        "세관에서 HS코드 사전 확인 요청이 왔습니다. "
                        "제출한 세번부호가 품목 분류에 적합한지 재확인해주세요."
                    ),
                })
            if career == "manager":
                events.append({
                    "trigger": "submit",
                    "type": "supplement_request",
                    "title": "세관 보완요구: HS코드 확인 필요",
                    "description": (
                        "세관 심사관이 HS코드와 FTA 원산지증명서 적정성에 대해 보완요구를 했습니다. "
                        "세번부호 분류 근거와 원산지결정기준 충족 여부를 확인해주세요."
                    ),
                })

            scenarios.append({
                "tier": tier,
                "career_level": career,
                "scenario_name": f"수입신고서 작성 — {tmeta['label']}/{cmeta['cl']}",
                "scenario_text": _SCENARIO_TEXTS[(tier, career)],
                "situation_from": "manager" if career != "manager" else "system",
                "time_pressure": cmeta["time_pressure"],
                "difficulty": cmeta["difficulty"],
                "version": "1.0",
                "industry": tmeta["industry"],
                "task_specific_data": tmeta["task_data"],
                "reference_docs": tmeta["ref_docs"],
                "answer_keys": answer,
                "events": events,
                "feedbacks": tmeta["feedbacks"],
            })

    return scenarios


SCENARIOS = _build_scenarios()

# ============================================================
# 6. 데이터 플로우: 2개
# ============================================================

DATA_FLOWS = [
    {
        "from_task_id": "LC_001",
        "to_task_id": TASK_ID,
        "mapping_type": "reference",
        "description": "L/C 개설 정보를 수입신고서 작성 시 참조 (결제참조번호, 결제금액)",
        "field_mappings": {
            "lc_no": "settlement_ref",
            "amount": "settlement_amount",
        },
    },
    {
        "from_task_id": "IM_CONTRACT_001",
        "to_task_id": TASK_ID,
        "mapping_type": "reference",
        "description": "수입계약서 정보를 수입신고서 작성 시 참조 (매도인, 품명)",
        "field_mappings": {
            "seller_name": "exporter_name",
            "product_name": "product_name_kr",
        },
    },
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 IM_DEC_001 관련 데이터 삭제 (idempotent) ──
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (30필드 x 3레벨)")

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
        print(f"\n{'='*60}")
        print(f"  {TASK_ID} 시딩 완료!")
        print(f"{'='*60}")
        print(f"  필드:       {len(FIELDS)}개 (10 sections)")
        print(f"  시나리오:   {len(SCENARIOS)}개 (3 Tier x 3 Career)")
        print(f"  가이드:     {len(GUIDE_TEXTS)}개 (30 필드 x 3 레벨)")
        print(f"  매핑:       {len(FIELD_MAPPINGS)}개")
        print(f"  레이아웃:   1개 (Desktop + Mobile)")
        print(f"  데이터플로우: {len(DATA_FLOWS)}개")
        print(f"{'='*60}")

        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            events_count = len(s.get("events", []))
            answer_count = len(s.get("answer_keys", {}))
            print(
                f"    {s['tier']:12s} x {s['career_level']:8s} "
                f"-> {s['scenario_name']} "
                f"(난이도:{s['difficulty']}, 정답:{answer_count}필드, 이벤트:{events_count}개)"
            )

        print(f"\n  세액 요약:")
        for tier, tmeta in _TIER_META.items():
            base = tmeta["base_answer"]
            senior = tmeta["senior_answer"]
            manager = tmeta["manager_answer"]
            print(f"    {tmeta['label']}:")
            print(f"      사원 — 과세가격 {base['taxable_value_krw']:>15,}원, 총세액 {base['total_tax']:>12,}원 (관세율 {base['duty_rate']}%)")
            print(f"      대리 — 과세가격 {senior['taxable_value_krw']:>15,}원, 총세액 {senior['total_tax']:>12,}원 (가산요소 반영)")
            print(f"      과장 — 과세가격 {manager['taxable_value_krw']:>15,}원, 총세액 {manager['total_tax']:>12,}원 (FTA 관세율 {manager['duty_rate']}%)")


if __name__ == "__main__":
    asyncio.run(seed())
