"""PERF_001 시드 — 6 시나리오 + 90 가이드텍스트 + 0 매핑 + 30 필드 + 3 레이아웃.

실적분석/보고: 3연차별 서로 다른 패널과 필드 세트를 사용하는 복합 태스크.
- 사원(staff): FormPanel — 수출입 실적 데이터 정리 (Excel 형식)
- 대리(senior): EmailEditorPanel — 실적 보고 이메일 작성
- 과장(manager): ReportPanel + ChartPanel — 전략 실적분석 보고서 + 차트

6시나리오 = 3연차 × 2티어:
  1. staff/ncs    — 월간 수출입 실적 데이터 정리
  2. staff/sme    — 분기 실적 데이터 정리
  3. senior/ncs   — 팀장에게 월간 실적 보고 이메일
  4. senior/large_corp — 본부장에게 분기 실적 요약 이메일
  5. manager/ncs  — 반기 전략 실적분석 보고서 + 시장별 차트
  6. manager/large_corp — 연간 종합 실적분석 보고서 + 전략 제안

실행: docker-compose exec backend python -m scripts.seed_perf_scenarios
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

TASK_ID = "PERF_001"

# ============================================================
# 1. 가이드 텍스트: 30 필드 × 3 레벨 = 90개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # ────────────────────────────────────────────────────────────
    # 사원(Staff) 필드 가이드 — 10 필드 × 3 레벨 = 30개
    # ────────────────────────────────────────────────────────────

    # month
    {"field_key": "month", "guide_level": 3,
     "guide_text": "실적 데이터의 해당 월을 입력하세요. 형식은 'YYYY-MM'입니다. 예를 들어 2026년 3월이면 '2026-03'으로 입력합니다. 월간 실적은 매월 말일 기준으로 집계하며, 수출입 신고 기준일이 아닌 통관(선적) 기준으로 산정합니다. 분기 실적 정리 시에는 해당 분기의 마지막 월을 기재합니다."},
    {"field_key": "month", "guide_level": 2,
     "guide_text": "실적 해당 월. YYYY-MM 형식. 통관(선적) 기준 집계."},
    {"field_key": "month", "guide_level": 1,
     "guide_text": "해당 월 입력"},

    # product_name
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "수출입 실적의 대상 품목명을 입력하세요. 사내 품목 코드나 관세청 등록 품목명과 일치하도록 작성합니다. 예를 들어 '냉동새우', '스테인리스 프라이팬', '전자부품(커패시터)' 등 구체적인 품목명을 기재합니다. 복수 품목을 합산하여 기재하는 경우 '종합(5개 품목)' 식으로 표기합니다."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "실적 대상 품목명. 관세청 등록 품목명과 일치 권장."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "품목명"},

    # destination
    {"field_key": "destination", "guide_level": 3,
     "guide_text": "수출 목적지 또는 수입 원산지 국가를 입력하세요. 한글 국가명을 사용합니다. 예: 베트남, 미국, 일본, 중국, 독일. 여러 국가를 포함하는 종합 실적이면 '종합' 또는 주요 국가를 쉼표로 구분하여 기재합니다. 국가별 실적 분석이 필요한 경우 국가별로 행을 분리하여 작성합니다."},
    {"field_key": "destination", "guide_level": 2,
     "guide_text": "수출 목적지/수입 원산지. 한글 국가명. 종합 시 '종합' 표기."},
    {"field_key": "destination", "guide_level": 1,
     "guide_text": "목적지/원산지"},

    # quantity_export
    {"field_key": "quantity_export", "guide_level": 3,
     "guide_text": "해당 기간 수출 수량을 숫자로 입력하세요. 단위는 품목에 따라 다르며(CTN, PCS, SET, KG, MT 등), 통관 기준으로 집계합니다. 선적 완료되었으나 통관이 아직 안 된 건은 포함하지 않습니다. 예를 들어 냉동새우 500CTN 수출이면 500을 입력합니다."},
    {"field_key": "quantity_export", "guide_level": 2,
     "guide_text": "수출 수량 (숫자). 통관 기준 집계. 단위는 품목별 상이."},
    {"field_key": "quantity_export", "guide_level": 1,
     "guide_text": "수출 수량"},

    # amount_export_usd
    {"field_key": "amount_export_usd", "guide_level": 3,
     "guide_text": "해당 기간 수출 금액을 USD 단위로 입력하세요. 숫자만 입력합니다. FOB 기준 금액을 사용하는 것이 일반적이며, 관세청 수출통관 실적 기준입니다. 원화 수출의 경우 신고일 환율로 USD 환산하여 기재합니다. 예: 50,000달러이면 50000으로 입력합니다."},
    {"field_key": "amount_export_usd", "guide_level": 2,
     "guide_text": "수출 금액(USD, 숫자만). FOB 기준. 원화 수출은 USD 환산."},
    {"field_key": "amount_export_usd", "guide_level": 1,
     "guide_text": "수출액(USD)"},

    # quantity_import
    {"field_key": "quantity_import", "guide_level": 3,
     "guide_text": "해당 기간 수입 수량을 숫자로 입력하세요. 수출 수량과 동일한 단위 기준으로 기재합니다. 수입 통관 기준으로 집계하며, 보세구역 반입 후 수입신고가 완료된 건만 포함합니다. 해당 기간에 수입이 없으면 0을 입력합니다."},
    {"field_key": "quantity_import", "guide_level": 2,
     "guide_text": "수입 수량 (숫자). 수입 통관 기준. 없으면 0."},
    {"field_key": "quantity_import", "guide_level": 1,
     "guide_text": "수입 수량"},

    # amount_import_usd
    {"field_key": "amount_import_usd", "guide_level": 3,
     "guide_text": "해당 기간 수입 금액을 USD 단위로 입력하세요. CIF 기준 금액을 사용하는 것이 일반적이며, 관세청 수입통관 실적 기준입니다. 관세·부가세 납부 전 물품 가격 기준입니다. 원화 수입은 신고일 환율로 USD 환산하여 기재합니다."},
    {"field_key": "amount_import_usd", "guide_level": 2,
     "guide_text": "수입 금액(USD, 숫자만). CIF 기준. 관세 미포함 물품가."},
    {"field_key": "amount_import_usd", "guide_level": 1,
     "guide_text": "수입액(USD)"},

    # balance
    {"field_key": "balance", "guide_level": 3,
     "guide_text": "무역수지(수출액 - 수입액)가 자동 계산됩니다. 양수(+)이면 무역 흑자, 음수(-)이면 무역 적자입니다. 이 필드는 수출액과 수입액을 입력하면 시스템이 자동 산출하므로 직접 입력하지 않아도 됩니다. 무역수지는 회사의 외화 수급 상황을 파악하는 핵심 지표입니다."},
    {"field_key": "balance", "guide_level": 2,
     "guide_text": "무역수지 = 수출액 - 수입액. 자동 계산. 양수=흑자, 음수=적자."},
    {"field_key": "balance", "guide_level": 1,
     "guide_text": "무역수지 (자동)"},

    # yoy_growth
    {"field_key": "yoy_growth", "guide_level": 3,
     "guide_text": "전년 동기 대비 증감률을 입력하세요. 예를 들어 전년 동월 수출액 대비 올해 수출액의 증감 비율입니다. 형식은 '+15%' 또는 '-8%'와 같이 부호를 포함하여 기재합니다. 전년 실적이 없는 경우 'N/A' 또는 '신규'로 표기합니다. YoY(Year-over-Year) 증감률은 계절성 영향을 배제하고 순수 성장세를 파악하는 데 유용합니다."},
    {"field_key": "yoy_growth", "guide_level": 2,
     "guide_text": "전년 동기 대비 증감률. '+15%', '-8%' 형식. 없으면 'N/A'."},
    {"field_key": "yoy_growth", "guide_level": 1,
     "guide_text": "YoY 증감률"},

    # remarks
    {"field_key": "remarks", "guide_level": 3,
     "guide_text": "실적 데이터에 대한 비고사항을 기재하세요. 실적 변동의 주요 원인(신규 바이어 확보, 환율 변동, 계절 수요, 원자재 가격 등), 특이사항(클레임, 선적 지연, 신규 시장 진출 등), 그 외 상사에게 보고할 때 참고가 되는 정보를 간결하게 작성합니다."},
    {"field_key": "remarks", "guide_level": 2,
     "guide_text": "비고. 실적 변동 원인, 특이사항 등. 보고 시 참고 정보."},
    {"field_key": "remarks", "guide_level": 1,
     "guide_text": "비고사항"},

    # ────────────────────────────────────────────────────────────
    # 대리(Senior) 필드 가이드 — 8 필드 × 3 레벨 = 24개
    # ────────────────────────────────────────────────────────────

    # email_to
    {"field_key": "email_to", "guide_level": 3,
     "guide_text": "실적 보고 이메일의 수신자를 입력하세요. 팀장 또는 본부장 등 보고 대상의 이름과 직급을 기재합니다. 예: '김과장님', '이본부장님'. 사내 이메일은 직급 호칭을 사용하며, 필요 시 CC에 관련 담당자를 추가합니다. 보고 라인에 맞는 수신자를 정확히 지정하세요."},
    {"field_key": "email_to", "guide_level": 2,
     "guide_text": "수신자. 보고 대상 이름+직급. 사내 보고 라인 확인."},
    {"field_key": "email_to", "guide_level": 1,
     "guide_text": "수신자"},

    # email_subject
    {"field_key": "email_subject", "guide_level": 3,
     "guide_text": "실적 보고 이메일의 제목을 작성하세요. 한국어로, 보고서임을 알 수 있도록 명확하게 작성합니다. 형식 예시: '[보고] 2026년 3월 수출입 실적 현황', '[분기보고] 2026년 1분기 실적 요약'. 제목만으로 내용이 파악되도록 기간, 보고 유형을 포함합니다."},
    {"field_key": "email_subject", "guide_level": 2,
     "guide_text": "이메일 제목. 한국어. [보고] + 기간 + 내용 형식."},
    {"field_key": "email_subject", "guide_level": 1,
     "guide_text": "제목"},

    # period
    {"field_key": "period", "guide_level": 3,
     "guide_text": "실적 보고 대상 기간을 입력하세요. 월간이면 '2026년 3월', 분기이면 '2026년 1분기(1~3월)', 반기이면 '2026년 상반기(1~6월)' 형식으로 기재합니다. 기간 표기는 보고서의 범위를 명확히 하기 위해 중요합니다."},
    {"field_key": "period", "guide_level": 2,
     "guide_text": "보고 기간. '2026년 3월', '2026년 1분기' 형식."},
    {"field_key": "period", "guide_level": 1,
     "guide_text": "보고 기간"},

    # summary
    {"field_key": "summary", "guide_level": 3,
     "guide_text": "실적 요약을 작성하세요. 핵심 수치(총 수출액, 수입액, 무역수지)를 포함하고, 전기 대비 증감과 주요 변동 요인을 간략히 기술합니다. 3~5줄 분량으로, 상사가 이 요약만 읽어도 전체 상황을 파악할 수 있도록 합니다. 한국어 보고체로 작성합니다."},
    {"field_key": "summary", "guide_level": 2,
     "guide_text": "실적 요약. 핵심 수치 + 전기 대비 증감 + 변동 요인. 3~5줄."},
    {"field_key": "summary", "guide_level": 1,
     "guide_text": "실적 요약"},

    # key_achievements
    {"field_key": "key_achievements", "guide_level": 3,
     "guide_text": "주요 성과를 기재하세요. 해당 기간 중 달성한 주요 실적을 항목별로 정리합니다. 예: 신규 바이어 3건 확보, 베트남 시장 수출액 전년 대비 20% 증가, 수입 원가 절감 5% 달성 등. 구체적인 수치와 함께 성과를 명시하면 보고서의 설득력이 높아집니다."},
    {"field_key": "key_achievements", "guide_level": 2,
     "guide_text": "주요 성과. 항목별 정리. 구체적 수치 포함."},
    {"field_key": "key_achievements", "guide_level": 1,
     "guide_text": "주요 성과"},

    # issues
    {"field_key": "issues", "guide_level": 3,
     "guide_text": "현안 및 이슈를 기재하세요. 해당 기간 중 발생한 문제점이나 리스크를 항목별로 정리합니다. 예: 환율 급등으로 수입 원가 상승, 베트남 바이어 대금 지급 지연, 원자재 수급 불안 등. 각 이슈에 대한 현재 상태와 대응 방안을 간략히 포함합니다."},
    {"field_key": "issues", "guide_level": 2,
     "guide_text": "현안/이슈. 항목별 문제점 + 현재 상태 + 대응 방안."},
    {"field_key": "issues", "guide_level": 1,
     "guide_text": "현안/이슈"},

    # next_steps
    {"field_key": "next_steps", "guide_level": 3,
     "guide_text": "차기 계획을 기재하세요. 다음 기간에 추진할 주요 업무 계획을 항목별로 정리합니다. 예: 신규 시장(인도) 개척 추진, 기존 바이어 재발주 협의, 수입 대체 공급처 발굴 등. 실적 개선을 위한 구체적인 액션 플랜을 포함합니다."},
    {"field_key": "next_steps", "guide_level": 2,
     "guide_text": "차기 계획. 주요 추진 업무. 구체적 액션 플랜."},
    {"field_key": "next_steps", "guide_level": 1,
     "guide_text": "차기 계획"},

    # attachment_list
    {"field_key": "attachment_list", "guide_level": 3,
     "guide_text": "이메일에 첨부할 파일 목록을 기재하세요. 실적 보고 시 근거 자료로 첨부하는 파일명을 나열합니다. 예: '월간실적_2026-03.xlsx, 수출입현황_차트.pdf'. 실적 원본 데이터(엑셀), 차트, 상세 분석 자료 등을 첨부합니다."},
    {"field_key": "attachment_list", "guide_level": 2,
     "guide_text": "첨부 파일 목록. 실적 원본, 차트 등. 쉼표 구분."},
    {"field_key": "attachment_list", "guide_level": 1,
     "guide_text": "첨부파일"},

    # ────────────────────────────────────────────────────────────
    # 과장(Manager) 필드 가이드 — 12 필드 × 3 레벨 = 36개
    # ────────────────────────────────────────────────────────────

    # report_title
    {"field_key": "report_title", "guide_level": 3,
     "guide_text": "실적분석 보고서의 제목을 작성하세요. 보고서 표지에 들어갈 공식 제목입니다. 형식 예시: '2026년 상반기 수출입 실적분석 보고서', '2026년 연간 종합 실적분석 및 전략 보고서'. 보고 대상(경영진, 본부장)에 맞는 격식 있는 제목을 작성합니다."},
    {"field_key": "report_title", "guide_level": 2,
     "guide_text": "보고서 제목. 공식 형식. 기간 + '실적분석 보고서'."},
    {"field_key": "report_title", "guide_level": 1,
     "guide_text": "보고서 제목"},

    # mgr_period (manager용 period — field_key는 period로 통일하되, 가이드는 과장 맥락)
    # Note: 과장 필드는 별도 field_key "mgr_period"로 구분
    {"field_key": "mgr_period", "guide_level": 3,
     "guide_text": "보고서 분석 대상 기간을 입력하세요. 과장급 보고서는 반기 또는 연간 단위로 작성합니다. '2026년 상반기(1~6월)', '2026년 연간(1~12월)' 형식으로 기재합니다. 전략 보고서이므로 비교 기간(전년 동기)도 함께 명시하면 좋습니다."},
    {"field_key": "mgr_period", "guide_level": 2,
     "guide_text": "분석 기간. 반기/연간. '2026년 상반기' 형식. 전년 비교 기간 병기."},
    {"field_key": "mgr_period", "guide_level": 1,
     "guide_text": "분석 기간"},

    # total_export
    {"field_key": "total_export", "guide_level": 3,
     "guide_text": "분석 기간 총 수출액을 USD 단위로 입력하세요. 숫자만 입력합니다. 모든 품목, 모든 시장의 수출을 합산한 총액입니다. FOB 기준이며, 관세청 수출통관 실적과 대조하여 정확성을 검증합니다. 전년 동기 대비 증감액과 증감률도 보고서 본문에 기술합니다."},
    {"field_key": "total_export", "guide_level": 2,
     "guide_text": "총 수출액(USD). 전 품목·전 시장 합산. FOB 기준."},
    {"field_key": "total_export", "guide_level": 1,
     "guide_text": "총 수출액"},

    # total_import
    {"field_key": "total_import", "guide_level": 3,
     "guide_text": "분석 기간 총 수입액을 USD 단위로 입력하세요. 숫자만 입력합니다. 모든 품목의 수입을 합산한 총액이며, CIF 기준입니다. 수입 원자재 비용이 제품 원가에 미치는 영향을 분석할 때 핵심 수치입니다."},
    {"field_key": "total_import", "guide_level": 2,
     "guide_text": "총 수입액(USD). 전 품목 합산. CIF 기준."},
    {"field_key": "total_import", "guide_level": 1,
     "guide_text": "총 수입액"},

    # trade_balance
    {"field_key": "trade_balance", "guide_level": 3,
     "guide_text": "무역수지(총 수출액 - 총 수입액)가 자동 계산됩니다. 양수이면 무역 흑자, 음수이면 무역 적자를 의미합니다. 전략 보고서에서는 무역수지의 추이(전년 대비, 분기별 변화)와 그 원인을 분석하는 것이 중요합니다."},
    {"field_key": "trade_balance", "guide_level": 2,
     "guide_text": "무역수지 = 총수출 - 총수입. 자동 계산. 추이 분석 중요."},
    {"field_key": "trade_balance", "guide_level": 1,
     "guide_text": "무역수지 (자동)"},

    # top_products
    {"field_key": "top_products", "guide_level": 3,
     "guide_text": "주요 수출입 품목 분석을 작성하세요. 수출액·수입액 기준 상위 3~5개 품목을 나열하고, 각 품목별 금액, 비중(%), 전년 대비 증감률을 기재합니다. 품목별 성과와 부진 원인을 분석하고, 향후 전망을 포함합니다."},
    {"field_key": "top_products", "guide_level": 2,
     "guide_text": "주요 품목 분석. 상위 3~5개. 금액, 비중, YoY 증감률 포함."},
    {"field_key": "top_products", "guide_level": 1,
     "guide_text": "주요 품목 분석"},

    # top_markets
    {"field_key": "top_markets", "guide_level": 3,
     "guide_text": "주요 시장(국가) 분석을 작성하세요. 수출입 실적 기준 상위 3~5개 시장을 나열하고, 각 시장별 수출액, 비중(%), 전년 대비 증감률을 기재합니다. 신규 진출 시장, 성장 시장, 부진 시장을 구분하여 분석합니다. 시장별 리스크(정치, 환율, 규제)도 포함합니다."},
    {"field_key": "top_markets", "guide_level": 2,
     "guide_text": "주요 시장 분석. 상위 3~5개 국가. 금액, 비중, YoY. 시장별 리스크 포함."},
    {"field_key": "top_markets", "guide_level": 1,
     "guide_text": "주요 시장 분석"},

    # growth_analysis
    {"field_key": "growth_analysis", "guide_level": 3,
     "guide_text": "성장 분석을 작성하세요. 전년 대비, 전기 대비 실적 증감 요인을 심층 분석합니다. 외부 요인(환율, 원자재 가격, 글로벌 경기, 무역 규제)과 내부 요인(영업력, 제품 경쟁력, 가격 전략)을 구분하여 기술합니다. 품목별·시장별 교차 분석도 포함하면 보고서 품질이 높아집니다."},
    {"field_key": "growth_analysis", "guide_level": 2,
     "guide_text": "성장 분석. 외부(환율, 경기)·내부(영업, 제품) 요인 구분. 교차 분석 포함."},
    {"field_key": "growth_analysis", "guide_level": 1,
     "guide_text": "성장 분석"},

    # risk_factors
    {"field_key": "risk_factors", "guide_level": 3,
     "guide_text": "리스크 요인을 작성하세요. 향후 실적에 영향을 미칠 수 있는 리스크를 항목별로 정리합니다. 환율 리스크(원/달러 변동), 공급망 리스크(원자재 수급), 규제 리스크(관세 인상, 무역 제재), 시장 리스크(수요 감소, 경쟁 심화) 등을 구분하고, 각 리스크의 영향 정도와 대응 방안을 기술합니다."},
    {"field_key": "risk_factors", "guide_level": 2,
     "guide_text": "리스크 요인. 환율/공급망/규제/시장 리스크 구분. 영향도 + 대응 방안."},
    {"field_key": "risk_factors", "guide_level": 1,
     "guide_text": "리스크 분석"},

    # strategic_recommendations
    {"field_key": "strategic_recommendations", "guide_level": 3,
     "guide_text": "전략적 제안을 작성하세요. 실적 분석 결과를 바탕으로 경영진에게 제안하는 전략 방향입니다. 시장 다변화, 제품 포트폴리오 조정, 가격 전략, 신규 바이어 개발, 환 리스크 관리 강화 등 구체적이고 실행 가능한 제안을 합니다. 각 제안에 예상 효과(금액, 비율)를 수치로 제시하면 설득력이 높아집니다."},
    {"field_key": "strategic_recommendations", "guide_level": 2,
     "guide_text": "전략 제안. 시장·제품·가격 전략. 예상 효과 수치 포함."},
    {"field_key": "strategic_recommendations", "guide_level": 1,
     "guide_text": "전략 제안"},

    # chart_data
    {"field_key": "chart_data", "guide_level": 3,
     "guide_text": "차트에 표시할 데이터를 작성하세요. 보고서에 포함될 차트(시장별 수출액, 품목별 비중, 월별 추이 등)의 원본 데이터를 정리합니다. JSON 형식 또는 '항목: 값' 형식으로 작성합니다. 예: '베트남: 150,000 / 일본: 120,000 / 미국: 80,000'. 차트 유형(막대, 원형, 선)도 지정할 수 있습니다."},
    {"field_key": "chart_data", "guide_level": 2,
     "guide_text": "차트 데이터. '항목: 값' 형식. 시장별/품목별/월별 구분."},
    {"field_key": "chart_data", "guide_level": 1,
     "guide_text": "차트 데이터"},

    # conclusion
    {"field_key": "conclusion", "guide_level": 3,
     "guide_text": "결론을 작성하세요. 보고서 전체 내용을 요약하고, 핵심 메시지를 전달합니다. 현재 실적 평가(목표 대비 달성률), 주요 성과와 과제, 향후 전망, 경영진에 대한 요청사항(예산, 인력, 의사결정) 등을 간결하게 정리합니다. 보고서의 마지막 인상을 결정하는 중요한 섹션입니다."},
    {"field_key": "conclusion", "guide_level": 2,
     "guide_text": "결론. 실적 평가 + 성과/과제 + 향후 전망 + 요청사항."},
    {"field_key": "conclusion", "guide_level": 1,
     "guide_text": "결론"},
]

# ============================================================
# 2. 필드 매핑: 없음 (참조문서 없음)
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 30개 (사원 10 + 대리 8 + 과장 12)
# ============================================================

FIELDS = [
    # ── Section: 사원_실적데이터 (Staff — 10 필드) ──
    {
        "field_key": "month", "field_label": "해당 월",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": False,
        "section": "사원_실적데이터", "placeholder": "2026-03",
        "help_text": "실적 데이터의 해당 월 (YYYY-MM)",
    },
    {
        "field_key": "product_name", "field_label": "품목명",
        "field_type": "text", "field_order": 2, "is_required": False, "is_critical": False,
        "section": "사원_실적데이터", "placeholder": "냉동새우",
        "help_text": "수출입 실적 대상 품목명",
    },
    {
        "field_key": "destination", "field_label": "목적지/원산지",
        "field_type": "text", "field_order": 3, "is_required": False, "is_critical": False,
        "section": "사원_실적데이터", "placeholder": "베트남",
        "help_text": "수출 목적지 또는 수입 원산지 국가",
    },
    {
        "field_key": "quantity_export", "field_label": "수출 수량",
        "field_type": "number", "field_order": 4, "is_required": False, "is_critical": False,
        "section": "사원_실적데이터", "placeholder": "500",
        "help_text": "해당 기간 수출 수량",
    },
    {
        "field_key": "amount_export_usd", "field_label": "수출액 (USD)",
        "field_type": "number", "field_order": 5, "is_required": False, "is_critical": True,
        "section": "사원_실적데이터", "placeholder": "50000",
        "help_text": "해당 기간 수출 금액 (USD)",
    },
    {
        "field_key": "quantity_import", "field_label": "수입 수량",
        "field_type": "number", "field_order": 6, "is_required": False, "is_critical": False,
        "section": "사원_실적데이터", "placeholder": "300",
        "help_text": "해당 기간 수입 수량",
    },
    {
        "field_key": "amount_import_usd", "field_label": "수입액 (USD)",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": True,
        "section": "사원_실적데이터", "placeholder": "30000",
        "help_text": "해당 기간 수입 금액 (USD)",
    },
    {
        "field_key": "balance", "field_label": "무역수지 (USD)",
        "field_type": "calculated", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "사원_실적데이터",
        "calculation": "amount_export_usd - amount_import_usd",
        "help_text": "수출액 - 수입액 (자동 계산)",
    },
    {
        "field_key": "yoy_growth", "field_label": "전년 대비 증감률",
        "field_type": "text", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "사원_실적데이터", "placeholder": "+15%",
        "help_text": "전년 동기 대비 증감률",
    },
    {
        "field_key": "remarks", "field_label": "비고",
        "field_type": "textarea", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "사원_실적데이터", "placeholder": "",
        "help_text": "실적 변동 원인, 특이사항 등",
    },

    # ── Section: 대리_보고이메일 (Senior — 8 필드) ──
    {
        "field_key": "email_to", "field_label": "수신자",
        "field_type": "text", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "대리_보고이메일", "placeholder": "김과장님",
        "help_text": "보고 이메일 수신자 (이름+직급)",
    },
    {
        "field_key": "email_subject", "field_label": "이메일 제목",
        "field_type": "text", "field_order": 12, "is_required": False, "is_critical": True,
        "section": "대리_보고이메일", "placeholder": "[보고] 2026년 3월 수출입 실적 현황",
        "help_text": "실적 보고 이메일 제목",
    },
    {
        "field_key": "period", "field_label": "보고 기간",
        "field_type": "text", "field_order": 13, "is_required": False, "is_critical": True,
        "section": "대리_보고이메일", "placeholder": "2026년 3월",
        "help_text": "실적 보고 대상 기간",
    },
    {
        "field_key": "summary", "field_label": "실적 요약",
        "field_type": "textarea", "field_order": 14, "is_required": False, "is_critical": True,
        "section": "대리_보고이메일", "placeholder": "",
        "help_text": "핵심 수치 포함 실적 요약 (3~5줄)",
    },
    {
        "field_key": "key_achievements", "field_label": "주요 성과",
        "field_type": "textarea", "field_order": 15, "is_required": False, "is_critical": False,
        "section": "대리_보고이메일", "placeholder": "",
        "help_text": "해당 기간 주요 성과 항목별 정리",
    },
    {
        "field_key": "issues", "field_label": "현안/이슈",
        "field_type": "textarea", "field_order": 16, "is_required": False, "is_critical": False,
        "section": "대리_보고이메일", "placeholder": "",
        "help_text": "현안 및 이슈 항목별 정리",
    },
    {
        "field_key": "next_steps", "field_label": "차기 계획",
        "field_type": "textarea", "field_order": 17, "is_required": False, "is_critical": False,
        "section": "대리_보고이메일", "placeholder": "",
        "help_text": "다음 기간 추진 계획",
    },
    {
        "field_key": "attachment_list", "field_label": "첨부파일 목록",
        "field_type": "text", "field_order": 18, "is_required": False, "is_critical": False,
        "section": "대리_보고이메일", "placeholder": "월간실적_2026-03.xlsx",
        "help_text": "첨부할 파일명 목록 (쉼표 구분)",
    },

    # ── Section: 과장_보고서 (Manager — 12 필드) ──
    {
        "field_key": "report_title", "field_label": "보고서 제목",
        "field_type": "text", "field_order": 19, "is_required": False, "is_critical": True,
        "section": "과장_보고서", "placeholder": "2026년 상반기 수출입 실적분석 보고서",
        "help_text": "공식 보고서 제목",
    },
    {
        "field_key": "mgr_period", "field_label": "분석 기간",
        "field_type": "text", "field_order": 20, "is_required": False, "is_critical": True,
        "section": "과장_보고서", "placeholder": "2026년 상반기(1~6월)",
        "help_text": "보고서 분석 대상 기간",
    },
    {
        "field_key": "total_export", "field_label": "총 수출액 (USD)",
        "field_type": "number", "field_order": 21, "is_required": False, "is_critical": True,
        "section": "과장_보고서", "placeholder": "2500000",
        "help_text": "분석 기간 총 수출액 (USD)",
    },
    {
        "field_key": "total_import", "field_label": "총 수입액 (USD)",
        "field_type": "number", "field_order": 22, "is_required": False, "is_critical": True,
        "section": "과장_보고서", "placeholder": "1800000",
        "help_text": "분석 기간 총 수입액 (USD)",
    },
    {
        "field_key": "trade_balance", "field_label": "무역수지 (USD)",
        "field_type": "calculated", "field_order": 23, "is_required": False, "is_critical": False,
        "section": "과장_보고서",
        "calculation": "total_export - total_import",
        "help_text": "총수출 - 총수입 (자동 계산)",
    },
    {
        "field_key": "top_products", "field_label": "주요 품목 분석",
        "field_type": "textarea", "field_order": 24, "is_required": False, "is_critical": False,
        "section": "과장_보고서", "placeholder": "",
        "help_text": "상위 3~5개 품목별 실적 분석",
    },
    {
        "field_key": "top_markets", "field_label": "주요 시장 분석",
        "field_type": "textarea", "field_order": 25, "is_required": False, "is_critical": False,
        "section": "과장_보고서", "placeholder": "",
        "help_text": "상위 3~5개 시장별 실적 분석",
    },
    {
        "field_key": "growth_analysis", "field_label": "성장 분석",
        "field_type": "textarea", "field_order": 26, "is_required": False, "is_critical": False,
        "section": "과장_보고서", "placeholder": "",
        "help_text": "전년 대비 증감 요인 심층 분석",
    },
    {
        "field_key": "risk_factors", "field_label": "리스크 요인",
        "field_type": "textarea", "field_order": 27, "is_required": False, "is_critical": False,
        "section": "과장_보고서", "placeholder": "",
        "help_text": "환율/공급망/규제/시장 리스크 분석",
    },
    {
        "field_key": "strategic_recommendations", "field_label": "전략적 제안",
        "field_type": "textarea", "field_order": 28, "is_required": False, "is_critical": False,
        "section": "과장_보고서", "placeholder": "",
        "help_text": "실적 기반 전략 방향 제안",
    },
    {
        "field_key": "chart_data", "field_label": "차트 데이터",
        "field_type": "textarea", "field_order": 29, "is_required": False, "is_critical": False,
        "section": "과장_보고서", "placeholder": "베트남: 150000 / 일본: 120000 / 미국: 80000",
        "help_text": "차트에 표시할 원본 데이터",
    },
    {
        "field_key": "conclusion", "field_label": "결론",
        "field_type": "textarea", "field_order": 30, "is_required": False, "is_critical": True,
        "section": "과장_보고서", "placeholder": "",
        "help_text": "보고서 결론 (실적 평가 + 향후 전망)",
    },
]

# ============================================================
# 4. 레이아웃 — 3개 (연차별)
# ============================================================

# Staff: FormPanel 100%
LAYOUT_STAFF_DESKTOP = {
    "top": "ScenarioBar",
    "center": {"panel": "FormPanel", "width": "100%"},
    "bottom": "FeedbackPanel",
}
LAYOUT_STAFF_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "FormPanel"},
    ],
    "default_tab": "작성",
}

# Senior: EmailEditorPanel 100%
LAYOUT_SENIOR_DESKTOP = {
    "top": "ScenarioBar",
    "center": {"panel": "EmailEditorPanel", "width": "100%"},
    "bottom": "FeedbackPanel",
}
LAYOUT_SENIOR_MOBILE = {
    "tabs": [
        {"name": "이메일", "panel": "EmailEditorPanel"},
    ],
    "default_tab": "이메일",
}

# Manager: ChartPanel 40% + ReportPanel 60%
LAYOUT_MANAGER_DESKTOP = {
    "top": "ScenarioBar",
    "left": {"panel": "ChartPanel", "width": "40%"},
    "center": {"panel": "ReportPanel", "width": "60%"},
    "bottom": "FeedbackPanel",
}
LAYOUT_MANAGER_MOBILE = {
    "tabs": [
        {"name": "보고서", "panel": "ReportPanel"},
        {"name": "차트", "panel": "ChartPanel"},
    ],
    "default_tab": "보고서",
}

# ============================================================
# 5. 시나리오 6종 (3연차 × 2티어)
# ============================================================

# ── Scenario 1: NCS/staff — 월간 수출입 실적 데이터 정리 ──

_S1_ANSWER_KEYS = {
    "month": "2026-03",
    "product_name": "냉동새우",
    "destination": "베트남",
    "quantity_export": "500",
    "amount_export_usd": "50000",
    "quantity_import": "300",
    "amount_import_usd": "25000",
    "balance": "25000",
    "yoy_growth": "+12%",
    "remarks": "베트남 바이어 A사 신규 계약 체결로 수출 증가",
}

_S1_TASK_DATA = {
    "report_type": "월간 실적",
    "period": "2026년 3월",
    "company": "한양식품",
    "department": "수출팀",
    "main_products": ["냉동새우", "냉동오징어"],
    "main_markets": ["베트남", "일본"],
    "prev_year_export": "44,600",
    "prev_year_import": "22,300",
}

_S1_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "실적 데이터 정리 잘 했어요. 수출입 금액이랑 수량 맞고, 전년 대비 증감률도 정확하네. 비고란에 변동 원인도 적어줘서 보고할 때 편하겠다.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "대체로 괜찮은데, 전년 대비 증감률 계산이 좀 다른 것 같아. 전년 동월 수출액이 $44,600이었으니까 다시 계산해봐. 비고란도 좀 더 구체적으로 적어줘.",
    },
    "major_error": {
        "from": "김과장",
        "text": "실적 데이터 기본 항목이 많이 빠져 있어. 수출액, 수입액, 수량은 반드시 기재해야 해. 해당 월이랑 품목명도 정확히 넣어줘. 처음부터 다시 정리해봐.",
    },
}

# ── Scenario 2: sme/staff — 분기 실적 데이터 정리 ──

_S2_ANSWER_KEYS = {
    "month": "2026-03",
    "product_name": "전자부품(커패시터)",
    "destination": "종합",
    "quantity_export": "15000",
    "amount_export_usd": "180000",
    "quantity_import": "8000",
    "amount_import_usd": "95000",
    "balance": "85000",
    "yoy_growth": "+8%",
    "remarks": "1분기 미국 수출 호조, 중국 원자재 가격 안정",
}

_S2_TASK_DATA = {
    "report_type": "분기 실적",
    "period": "2026년 1분기(1~3월)",
    "company": "세진전자",
    "department": "무역팀",
    "main_products": ["커패시터", "저항기", "IC칩"],
    "main_markets": ["미국", "중국", "일본"],
    "prev_year_q1_export": "166,667",
    "prev_year_q1_import": "88,000",
}

_S2_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "1분기 실적 정리 잘 했어요. 수출입 금액 맞고, 전년 대비 증감도 정확하네. 다음 분기 보고 때도 이렇게 정리해줘.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "수출입 금액은 맞는 것 같은데, 분기 합산이 좀 다른 것 같아. 1월~3월 데이터 다시 확인해봐. 전년 대비 증감률도 재계산해줘.",
    },
    "major_error": {
        "from": "박대표",
        "text": "분기 실적 정리인데 기본 항목이 많이 빠져 있어. 수출액, 수입액은 필수야. 품목명이랑 기간도 정확히 적어줘.",
    },
}

# ── Scenario 3: NCS/senior — 팀장에게 월간 실적 보고 이메일 ──

_S3_ANSWER_KEYS = {
    "email_to": "김과장님",
    "email_subject": "[보고] 2026년 3월 수출입 실적 현황",
    "period": "2026년 3월",
    "summary": "3월 수출 $50,000(전월 대비 +5%), 수입 $25,000으로 무역흑자 $25,000 달성. 베트남 바이어 A사 신규 계약 효과.",
    "key_achievements": "1. 베트남 바이어 A사 신규 계약 체결 ($15,000)\n2. 일본 수출 전월 대비 10% 증가\n3. 수입 원자재 단가 3% 절감 협의 완료",
    "issues": "1. 원/달러 환율 상승으로 수입 원가 부담 증가\n2. 일본 바이어 B사 품질 클레임 접수 (대응 중)",
    "next_steps": "1. 베트남 바이어 A사 2차 발주 협의\n2. 일본 클레임 해결 후 재발주 유도\n3. 신규 시장(인도네시아) 바이어 발굴",
    "attachment_list": "월간실적_2026-03.xlsx, 수출입현황_차트.pdf",
}

_S3_TASK_DATA = {
    "report_type": "월간 보고 이메일",
    "period": "2026년 3월",
    "company": "한양식품",
    "department": "수출팀",
    "report_to": "김과장",
    "export_total": "$50,000",
    "import_total": "$25,000",
    "trade_balance": "+$25,000",
    "key_events": ["베트남 바이어 신규 계약", "일본 품질 클레임"],
}

_S3_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "보고 이메일 잘 작성했어요. 실적 요약이 핵심만 담겨 있고, 성과랑 이슈 구분도 명확하네. 차기 계획까지 잘 정리했어. 그대로 보고하면 돼.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "대체로 괜찮은데, 실적 요약에 전월 대비 수치를 좀 더 정확하게 넣어봐. 이슈에 대한 대응 현황도 추가하면 더 좋겠어.",
    },
    "major_error": {
        "from": "김과장",
        "text": "보고 이메일인데 핵심 수치가 빠져 있어. 수출액, 수입액, 무역수지는 반드시 포함해야 해. 보고 기간도 명확하게 적어줘. 다시 작성해.",
    },
}

# ── Scenario 4: large_corp/senior — 본부장에게 분기 실적 요약 이메일 ──

_S4_ANSWER_KEYS = {
    "email_to": "이본부장님",
    "email_subject": "[분기보고] 2026년 1분기 수출입 실적 요약",
    "period": "2026년 1분기(1~3월)",
    "summary": "1분기 수출 $850,000(전년 동기 대비 +15%), 수입 $620,000으로 무역흑자 $230,000 달성. 전사 수출 목표 대비 달성률 105%.",
    "key_achievements": "1. 전사 수출 목표 $810,000 대비 105% 달성\n2. 동남아 시장 수출 전년 대비 25% 성장\n3. 신규 바이어 5건 확보 (베트남 2, 인도네시아 2, 태국 1)\n4. FTA 활용 관세 절감액 $12,000",
    "issues": "1. 원/달러 환율 변동성 확대 (1,350~1,380원)\n2. 중국산 원자재 납기 지연 2건 발생\n3. 유럽 시장 수출 전년 대비 -8% 감소",
    "next_steps": "1. 2분기 수출 목표 $900,000 달성 전략 수립\n2. 유럽 시장 부진 원인 분석 및 대응책 마련\n3. 인도 시장 진출 타당성 조사 착수\n4. 환 리스크 헷지 강화 (선물환 계약 확대)",
    "attachment_list": "1분기실적_2026.xlsx, 시장별분석_차트.pdf, 바이어현황_업데이트.xlsx",
}

_S4_TASK_DATA = {
    "report_type": "분기 보고 이메일",
    "period": "2026년 1분기(1~3월)",
    "company": "대한무역",
    "department": "해외영업본부",
    "report_to": "이본부장",
    "export_total": "$850,000",
    "import_total": "$620,000",
    "trade_balance": "+$230,000",
    "target_achievement": "105%",
    "key_events": ["동남아 시장 성장", "유럽 시장 부진", "신규 바이어 5건"],
}

_S4_FEEDBACKS = {
    "normal": {
        "from": "이본부장",
        "text": "분기 보고 잘 정리했어. 목표 대비 달성률까지 넣은 게 좋아. 이슈별 대응 방안도 명확하고, 차기 계획도 구체적이네. 경영회의 자료로 쓸게.",
    },
    "minor_error": {
        "from": "이본부장",
        "text": "실적 수치는 맞는 것 같은데, 유럽 시장 부진 원인을 좀 더 구체적으로 분석해줘. 전년 동기 대비 비교 수치도 주요 항목에 넣어주면 좋겠어.",
    },
    "major_error": {
        "from": "이본부장",
        "text": "본부장 보고인데 핵심 수치가 부족해. 수출 목표 대비 달성률, 전년 동기 대비 증감, 시장별 현황이 반드시 들어가야 해. 다시 정리해서 보내.",
    },
}

# ── Scenario 5: NCS/manager — 반기 전략 실적분석 보고서 + 시장별 차트 ──

_S5_ANSWER_KEYS = {
    "report_title": "2026년 상반기 수출입 실적분석 보고서",
    "mgr_period": "2026년 상반기(1~6월)",
    "total_export": "1650000",
    "total_import": "1180000",
    "trade_balance": "470000",
    "top_products": "1. 냉동새우: $820,000 (50%, YoY +18%)\n2. 냉동오징어: $480,000 (29%, YoY +5%)\n3. 김스낵: $220,000 (13%, YoY +35%)\n4. 참치캔: $130,000 (8%, YoY -3%)",
    "top_markets": "1. 베트남: $580,000 (35%, YoY +22%)\n2. 일본: $420,000 (25%, YoY +3%)\n3. 미국: $310,000 (19%, YoY +15%)\n4. 중국: $200,000 (12%, YoY -5%)\n5. 태국: $140,000 (9%, YoY +40% — 신규 시장)",
    "growth_analysis": "■ 외부 요인: 원/달러 환율 상승(평균 1,370원)으로 수출 가격 경쟁력 강화. 글로벌 수산물 수요 증가.\n■ 내부 요인: 베트남 바이어 3건 신규 확보. 김스낵 신제품 출시 효과. 일본 시장 품질 관리 강화.\n■ 부진 요인: 중국 시장 현지 경쟁 심화. 참치캔 원가 상승으로 마진 축소.",
    "risk_factors": "1. 환율 리스크: 원/달러 1,400원 돌파 시 수입 원가 급등 우려\n2. 공급망 리스크: 원양어업 감소로 원재료 확보 불안\n3. 규제 리스크: 일본 수산물 수입 규제 강화 가능성\n4. 시장 리스크: 중국 현지 업체와의 가격 경쟁 심화",
    "strategic_recommendations": "1. 시장 다변화: 태국·인도네시아 시장 확대 (목표 비중 15%→20%)\n2. 제품 포트폴리오: 김스낵 라인업 확대 (성장률 35%로 최고)\n3. 가격 전략: 중국 시장 가격 경쟁 대신 프리미엄 포지셔닝\n4. 환 리스크: 분기별 선물환 계약 체결 (수출액의 50% 커버)\n5. 원가 절감: 수입 원자재 대체 공급처 발굴 (3개사 추가)",
    "chart_data": "시장별 수출액: 베트남=580000, 일본=420000, 미국=310000, 중국=200000, 태국=140000",
    "conclusion": "상반기 수출 목표 $1,600,000 대비 103% 달성. 무역흑자 $470,000으로 전년 동기 대비 +25% 확대. 베트남·미국 시장 성장이 견인. 하반기 수출 목표 $1,800,000 달성을 위해 시장 다변화와 제품 포트폴리오 확대가 핵심 과제.",
}

_S5_TASK_DATA = {
    "report_type": "반기 전략 실적분석 보고서",
    "period": "2026년 상반기(1~6월)",
    "company": "한양식품",
    "department": "수출팀",
    "report_to": "대표이사",
    "export_target_h1": "$1,600,000",
    "main_products": ["냉동새우", "냉동오징어", "김스낵", "참치캔"],
    "main_markets": ["베트남", "일본", "미국", "중국", "태국"],
    "exchange_rate_avg": "1,370원/USD",
}

_S5_FEEDBACKS = {
    "normal": {
        "from": "대표이사",
        "text": "상반기 실적분석 보고서 잘 작성했어. 시장별·품목별 분석이 체계적이고, 전략 제안도 구체적이야. 특히 김스낵 성장세와 태국 시장 분석이 좋았어. 하반기 전략회의 자료로 쓸게.",
    },
    "minor_error": {
        "from": "대표이사",
        "text": "분석은 괜찮은데, 리스크 대응 방안이 좀 더 구체적이면 좋겠어. 환 리스크 헷지 규모를 수치로 제시해주고, 중국 시장 대응 전략도 보완해봐.",
    },
    "major_error": {
        "from": "대표이사",
        "text": "전략 보고서인데 분석이 피상적이야. 시장별 실적, 성장 요인, 리스크, 전략 제안이 전부 포함되어야 해. 차트 데이터도 없고, 결론도 부실해. 처음부터 다시 작성해.",
    },
}

# ── Scenario 6: large_corp/manager — 연간 종합 실적분석 보고서 + 전략 제안 ──

_S6_ANSWER_KEYS = {
    "report_title": "2026년 연간 종합 수출입 실적분석 및 전략 보고서",
    "mgr_period": "2026년 연간(1~12월)",
    "total_export": "5200000",
    "total_import": "3800000",
    "trade_balance": "1400000",
    "top_products": "1. 산업기계: $1,800,000 (35%, YoY +12%)\n2. 자동차부품: $1,300,000 (25%, YoY +8%)\n3. 전자부품: $950,000 (18%, YoY +20%)\n4. 화학소재: $650,000 (12%, YoY -2%)\n5. 기타: $500,000 (10%, YoY +5%)",
    "top_markets": "1. 미국: $1,560,000 (30%, YoY +15%)\n2. EU: $1,040,000 (20%, YoY +5%)\n3. 중국: $780,000 (15%, YoY -8%)\n4. 동남아: $940,000 (18%, YoY +25%)\n5. 일본: $520,000 (10%, YoY +3%)\n6. 기타: $360,000 (7%, YoY +10%)",
    "growth_analysis": "■ 총 수출 $5,200,000으로 전년 대비 +10% 성장. 연간 목표 $5,000,000 대비 104% 달성.\n■ 외부 요인: 글로벌 인프라 투자 확대(미국 IRA, EU 그린딜)로 산업기계·전자부품 수요 증가. 원/달러 환율 연평균 1,360원으로 수출 가격 경쟁력 유지.\n■ 내부 요인: 미국·동남아 시장 집중 영업으로 신규 바이어 12건 확보. 전자부품 신제품 라인업 확대. 품질 관리 시스템 ISO 인증 갱신.\n■ 부진 요인: 중국 시장 경기 둔화 및 로컬 업체 경쟁으로 -8% 역성장. 화학소재 원가 상승으로 마진 축소.",
    "risk_factors": "1. 환율 리스크: 미 연준 금리 정책 불확실성. 원/달러 1,300~1,400원 변동폭 확대 예상\n2. 지정학 리스크: 미중 무역갈등 심화 시 중국향 수출 타격 가능\n3. 공급망 리스크: 핵심 원자재(희토류, 반도체 소재) 수급 불안\n4. 규제 리스크: EU CBAM(탄소국경조정메커니즘) 시행에 따른 비용 증가\n5. 경쟁 리스크: 인도·베트남 제조업 성장으로 글로벌 경쟁 심화",
    "strategic_recommendations": "1. 시장 전략: 미국·동남아 비중 확대 (현 48%→55%), 중국 의존도 축소 (15%→12%)\n2. 제품 전략: 전자부품·그린에너지 관련 제품군 확대 (성장률 최고)\n3. M&A/제휴: 동남아 현지 유통 파트너 확보 (인도네시아, 베트남 JV 검토)\n4. ESG 대응: EU CBAM 대비 탄소배출량 관리 체계 구축\n5. 환 리스크: 연간 선물환 계약 규모 확대 (수출액의 60% 커버)\n6. 디지털 전환: 수출입 프로세스 자동화 투자 (연 $50,000 절감 효과 예상)",
    "chart_data": "시장별 수출액: 미국=1560000, EU=1040000, 동남아=940000, 중국=780000, 일본=520000, 기타=360000",
    "conclusion": "2026년 연간 수출 $5,200,000으로 목표 대비 104% 달성, 무역흑자 $1,400,000 기록. 미국·동남아 시장이 성장을 견인했으며, 전자부품 분야가 최고 성장률(+20%) 달성. 2027년 수출 목표 $5,700,000(+10%) 달성을 위해 시장 다변화, ESG 대응, 디지털 전환이 핵심 과제. 전략 실행을 위한 추가 인력 2명 및 예산 $200,000 배정을 요청드립니다.",
}

_S6_TASK_DATA = {
    "report_type": "연간 종합 실적분석 보고서",
    "period": "2026년 연간(1~12월)",
    "company": "대한무역",
    "department": "해외영업본부",
    "report_to": "CEO/이사회",
    "export_target_annual": "$5,000,000",
    "main_products": ["산업기계", "자동차부품", "전자부품", "화학소재"],
    "main_markets": ["미국", "EU", "중국", "동남아", "일본"],
    "exchange_rate_avg": "1,360원/USD",
    "new_buyers_count": 12,
}

_S6_FEEDBACKS = {
    "normal": {
        "from": "CEO",
        "text": "연간 종합 보고서 훌륭하게 작성했어. 시장별·품목별 분석이 깊이 있고, 전략 제안도 실행 가능한 수준이야. 특히 ESG 대응과 디지털 전환 제안이 시의적절해. 이사회 보고 자료로 쓸게.",
    },
    "minor_error": {
        "from": "CEO",
        "text": "전반적으로 잘 됐는데, 2027년 목표 달성 로드맵이 좀 더 구체적이면 좋겠어. 시장별 목표 금액 배분이랑 분기별 마일스톤을 추가해봐.",
    },
    "major_error": {
        "from": "CEO",
        "text": "CEO 보고 수준의 보고서가 아니야. 연간 실적 총괄, 시장 분석, 전략 제안이 체계적으로 들어가야 해. 차트 데이터도 없고, 경쟁사 대비 분석도 빠져있어. 전면 재작성 필요해.",
    },
}

SCENARIOS = [
    # 1. NCS/staff — 월간 수출입 실적 데이터 정리
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "실적분석 — NCS/사원 (월간 수출입 실적 데이터 정리)",
        "scenario_text": (
            "한양식품 수출팀에서 근무 중이다. 김과장이 "
            "'이번 달 수출입 실적 데이터 정리해줘. "
            "냉동새우 품목으로 베트남 수출 건 중심으로 "
            "수출 수량, 수출액, 수입 수량, 수입액 정리하고, "
            "전년 동월 대비 증감률도 계산해. "
            "비고란에 주요 변동 사유도 적어줘.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _S1_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S1_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S1_FEEDBACKS,
    },
    # 2. sme/staff — 분기 실적 데이터 정리
    {
        "tier": "sme",
        "career_level": "staff",
        "scenario_name": "실적분석 — 중소/사원 (분기 실적 데이터 정리)",
        "scenario_text": (
            "세진전자 무역팀 신입사원이다. 박대표가 "
            "'1분기 끝났으니까 분기 실적 정리해줘. "
            "전자부품(커패시터) 기준으로 수출입 수량이랑 금액 "
            "다 합산해서 정리하고, 전년 동기 대비 얼마나 늘었는지 "
            "증감률 계산해. 비고에 변동 사유도 간단히 적어.'라고 말했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "전자",
        "task_specific_data": _S2_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S2_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S2_FEEDBACKS,
    },
    # 3. NCS/senior — 팀장에게 월간 실적 보고 이메일
    {
        "tier": "ncs",
        "career_level": "senior",
        "scenario_name": "실적분석 — NCS/대리 (월간 실적 보고 이메일)",
        "scenario_text": (
            "한양식품 수출팀 대리로 근무 중이다. 김과장이 "
            "'3월 수출입 실적 정리해서 보고 이메일 보내줘. "
            "수출 $50,000, 수입 $25,000이었고, "
            "주요 성과(베트남 바이어 신규 계약)랑 "
            "이슈(일본 품질 클레임)도 정리해서. "
            "차기 계획까지 넣어서 깔끔하게 보내.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _S3_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S3_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S3_FEEDBACKS,
    },
    # 4. large_corp/senior — 본부장에게 분기 실적 요약 이메일
    {
        "tier": "large_corp",
        "career_level": "senior",
        "scenario_name": "실적분석 — 대기업/대리 (분기 실적 보고 이메일)",
        "scenario_text": (
            "대한무역 해외영업본부 대리로 근무 중이다. 이본부장이 "
            "'1분기 실적 요약 이메일 보내줘. "
            "수출 $850,000, 수입 $620,000이었고 "
            "목표 대비 달성률 105%야. "
            "동남아 시장 성장세랑 유럽 부진 원인, "
            "신규 바이어 현황, 2분기 계획까지 넣어서 보내.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 3,
        "version": "1.0",
        "industry": "종합무역",
        "task_specific_data": _S4_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S4_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S4_FEEDBACKS,
    },
    # 5. NCS/manager — 반기 전략 실적분석 보고서 + 시장별 차트
    {
        "tier": "ncs",
        "career_level": "manager",
        "scenario_name": "실적분석 — NCS/과장 (반기 전략 실적분석 보고서)",
        "scenario_text": (
            "한양식품 수출팀 과장이다. 대표이사가 "
            "'상반기 실적분석 보고서 작성해줘. "
            "시장별·품목별 실적, 성장 요인 분석, "
            "리스크 요인, 하반기 전략 제안까지 포함해서. "
            "시장별 수출액 차트도 같이 만들어줘. "
            "경영회의 자료로 쓸 거니까 꼼꼼하게 해.'라고 지시했다."
        ),
        "situation_from": "executive",
        "time_pressure": False,
        "difficulty": 4,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _S5_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S5_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S5_FEEDBACKS,
    },
    # 6. large_corp/manager — 연간 종합 실적분석 보고서 + 전략 제안
    {
        "tier": "large_corp",
        "career_level": "manager",
        "scenario_name": "실적분석 — 대기업/과장 (연간 종합 실적분석 보고서)",
        "scenario_text": (
            "대한무역 해외영업본부 과장이다. CEO가 "
            "'연간 종합 실적분석 보고서 작성해. "
            "연 수출 $5,200,000, 수입 $3,800,000 기준으로 "
            "시장별·품목별 심층 분석, 경쟁 환경, "
            "리스크 분석, 2027년 전략 제안까지 포함해. "
            "시장별 차트 데이터도 넣고, "
            "이사회 보고 수준으로 작성해.'라고 지시했다."
        ),
        "situation_from": "executive",
        "time_pressure": False,
        "difficulty": 5,
        "version": "1.0",
        "industry": "종합무역",
        "task_specific_data": _S6_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S6_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S6_FEEDBACKS,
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
        # ── 1. 기존 PERF_001 관련 데이터 삭제 (idempotent) ──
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

        # ── 2. task_fields 삽입 (30개: 사원10 + 대리8 + 과장12) ──
        for f in FIELDS:
            db.add(TaskField(task_id=TASK_ID, **f))
        await db.flush()
        print(f"  TaskFields: {len(FIELDS)}개 추가 (사원10 + 대리8 + 과장12)")

        # ── 3. task_layouts 삽입 (3개: 연차별) ──
        db.add(TaskLayout(
            task_id=TASK_ID,
            career_level="staff",
            layout_desktop=LAYOUT_STAFF_DESKTOP,
            layout_mobile=LAYOUT_STAFF_MOBILE,
        ))
        db.add(TaskLayout(
            task_id=TASK_ID,
            career_level="senior",
            layout_desktop=LAYOUT_SENIOR_DESKTOP,
            layout_mobile=LAYOUT_SENIOR_MOBILE,
        ))
        db.add(TaskLayout(
            task_id=TASK_ID,
            career_level="manager",
            layout_desktop=LAYOUT_MANAGER_DESKTOP,
            layout_mobile=LAYOUT_MANAGER_MOBILE,
        ))
        await db.flush()
        print(f"  TaskLayouts: 3개 추가 (staff/senior/manager)")

        # ── 4. 시나리오 삽입 (6개: 3연차 × 2티어) ──
        for s in SCENARIOS:
            db.add(Scenario(task_id=TASK_ID, **s))
        await db.flush()
        print(f"  Scenarios: {len(SCENARIOS)}개 추가 (3연차 × 2티어)")

        # ── 5. 가이드 텍스트 삽입 (90개: 30필드 × 3레벨) ──
        for g in GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **g))
        await db.flush()
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (30필드 × 3레벨)")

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
              f"3레이아웃, "
              f"0플로우 (독립 태스크)")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")
        print(f"\n  레이아웃:")
        print(f"   staff   -> FormPanel(100%)")
        print(f"   senior  -> EmailEditorPanel(100%)")
        print(f"   manager -> ChartPanel(40%) + ReportPanel(60%)")


if __name__ == "__main__":
    asyncio.run(seed())
