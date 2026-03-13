"""T??: AEO_001 시드 — 1 시나리오 + 60 가이드텍스트 + 0 매핑 + 20 필드 + 1 레이아웃.

인증수출자 자체평가: ScenarioBar + FormPanel(100%) + FeedbackPanel.
20항목 체크리스트 (원산지관리_체계/서류관리/회계관리/법규준수).
1종: NCS(과장) — 인증수출자 갱신 자체평가.
실행: docker-compose exec backend python -m scripts.seed_aeo_scenarios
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

TASK_ID = "AEO_001"

# ============================================================
# 1. 가이드 텍스트: 20 필드 x 3 레벨 = 60개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # ── Section: 원산지관리_체계 ──

    # origin_manager
    {"field_key": "origin_manager", "guide_level": 3,
     "guide_text": "원산지관리 전담 담당자가 지정되어 있는지 평가합니다. 관세청 AEO 공인기준에 따르면 원산지 업무를 전담하는 인력이 지정되어야 하며, 해당 담당자의 업무 분장이 명확히 문서화되어 있어야 합니다. 담당자가 지정되어 있고 업무 분장이 명확하면 '적합', 담당자는 있으나 겸직이고 업무 분장이 불명확하면 '부분적합', 담당자가 미지정이면 '부적합'으로 판정합니다."},
    {"field_key": "origin_manager", "guide_level": 2,
     "guide_text": "원산지 전담 담당자 지정 여부. 담당자 유무와 업무 분장 명확성을 기준으로 판정."},
    {"field_key": "origin_manager", "guide_level": 1,
     "guide_text": "담당자 지정 여부"},

    # origin_training
    {"field_key": "origin_training", "guide_level": 3,
     "guide_text": "원산지관리 담당자의 전문교육 이수 여부를 평가합니다. 관세청 고시에 따라 인증수출자는 원산지관리 담당자에 대해 연 1회 이상 전문교육을 이수하도록 해야 합니다. 최근 1년 이내 교육 이수 기록이 있으면 '적합', 1년 초과 2년 이내이면 '부분적합', 교육 이수 기록이 없으면 '부적합'으로 판정합니다."},
    {"field_key": "origin_training", "guide_level": 2,
     "guide_text": "원산지 담당자 교육 이수 여부. 연 1회 이상 전문교육 이수 기록 확인."},
    {"field_key": "origin_training", "guide_level": 1,
     "guide_text": "교육 이수 확인"},

    # origin_manual
    {"field_key": "origin_manual", "guide_level": 3,
     "guide_text": "원산지관리 매뉴얼(사내 규정)이 구비되어 있는지 평가합니다. 매뉴얼에는 원산지 판정 절차, 증빙서류 관리, 원산지확인서 발급/수취 절차 등이 포함되어야 합니다. 매뉴얼이 있고 정기적으로 갱신되면 '적합', 매뉴얼은 있으나 오래되어 현행 규정과 다르면 '부분적합', 매뉴얼이 없으면 '부적합'으로 판정합니다."},
    {"field_key": "origin_manual", "guide_level": 2,
     "guide_text": "원산지관리 매뉴얼 구비 및 갱신 여부. 판정 절차·증빙 관리 포함 여부 확인."},
    {"field_key": "origin_manual", "guide_level": 1,
     "guide_text": "매뉴얼 구비 여부"},

    # origin_verification
    {"field_key": "origin_verification", "guide_level": 3,
     "guide_text": "원산지검증에 대비한 자료 준비 상태를 평가합니다. FTA 협정 상대국이나 관세청의 원산지검증 요청 시 5년간 보관한 증빙서류를 제출해야 합니다. 검증 대응 매뉴얼이 있고 증빙서류가 체계적으로 보관되어 있으면 '적합', 증빙은 있으나 정리되지 않으면 '부분적합', 검증 대응 체계가 없으면 '부적합'으로 판정합니다."},
    {"field_key": "origin_verification", "guide_level": 2,
     "guide_text": "원산지검증 대비 상태. 증빙서류 5년 보관 및 검증 대응 매뉴얼 유무 확인."},
    {"field_key": "origin_verification", "guide_level": 1,
     "guide_text": "검증 대비 상태"},

    # origin_cert_mgmt
    {"field_key": "origin_cert_mgmt", "guide_level": 3,
     "guide_text": "원산지확인서(국내 거래 시 원산지 소명용)의 수취·발급·보관 관리 체계를 평가합니다. 원자재 공급업체로부터 원산지확인서를 수취하고, 자사가 중간재를 공급할 때 원산지확인서를 발급하는 절차가 있어야 합니다. 체계적으로 관리되면 '적합', 일부 누락이 있으면 '부분적합', 관리 체계가 없으면 '부적합'으로 판정합니다."},
    {"field_key": "origin_cert_mgmt", "guide_level": 2,
     "guide_text": "원산지확인서 수취/발급/보관 체계. 공급업체 원산지확인서 관리 여부."},
    {"field_key": "origin_cert_mgmt", "guide_level": 1,
     "guide_text": "확인서 관리 여부"},

    # ── Section: 서류관리 ──

    # bom_management
    {"field_key": "bom_management", "guide_level": 3,
     "guide_text": "BOM(Bill of Materials, 자재명세서) 관리 상태를 평가합니다. BOM은 완제품의 원산지 판정에 필수적인 자료로, 원자재별 HS코드, 원산지, 투입량 등이 정확하게 기재되어야 합니다. BOM이 최신 상태로 유지되고 변경 이력이 관리되면 '적합', BOM은 있으나 일부 정보가 누락되면 '부분적합', BOM 관리가 안 되면 '부적합'으로 판정합니다."},
    {"field_key": "bom_management", "guide_level": 2,
     "guide_text": "BOM 관리 상태. 원자재별 HS코드·원산지·투입량 정확성 및 갱신 여부."},
    {"field_key": "bom_management", "guide_level": 1,
     "guide_text": "BOM 관리 상태"},

    # process_diagram
    {"field_key": "process_diagram", "guide_level": 3,
     "guide_text": "제조공정도(Manufacturing Process Flow Chart) 구비 여부를 평가합니다. 제조공정도는 원자재 투입부터 완제품 생산까지의 공정을 도식화한 자료로, 실질적 변환 여부를 소명하는 데 사용됩니다. 현행 공정을 반영한 최신 공정도가 있으면 '적합', 공정도는 있으나 현재 공정과 다르면 '부분적합', 공정도가 없으면 '부적합'으로 판정합니다."},
    {"field_key": "process_diagram", "guide_level": 2,
     "guide_text": "제조공정도 구비 여부. 현행 공정 반영 여부 확인."},
    {"field_key": "process_diagram", "guide_level": 1,
     "guide_text": "공정도 구비 여부"},

    # material_records
    {"field_key": "material_records", "guide_level": 3,
     "guide_text": "원자재 구매기록의 관리 상태를 평가합니다. 원산지 판정 시 원자재의 원산지를 확인하려면 구매 계약서, 인보이스, 수입신고필증 등이 체계적으로 보관되어야 합니다. 구매기록이 체계적으로 정리되어 있고 원산지 추적이 가능하면 '적합', 일부 기록이 누락되면 '부분적합', 구매기록 관리가 안 되면 '부적합'으로 판정합니다."},
    {"field_key": "material_records", "guide_level": 2,
     "guide_text": "원자재 구매기록 관리. 구매 계약서·인보이스·수입신고필증 보관 여부."},
    {"field_key": "material_records", "guide_level": 1,
     "guide_text": "구매기록 관리"},

    # export_cert_storage
    {"field_key": "export_cert_storage", "guide_level": 3,
     "guide_text": "수출신고필증의 보관 상태를 평가합니다. 관세법에 따라 수출신고필증은 5년간 보관해야 하며, 원산지검증 시 수출 실적 확인용으로 제출할 수 있어야 합니다. 전산 및 서류 형태로 체계적으로 보관되면 '적합', 보관은 하나 일부 누락이 있으면 '부분적합', 보관 체계가 없으면 '부적합'으로 판정합니다."},
    {"field_key": "export_cert_storage", "guide_level": 2,
     "guide_text": "수출신고필증 보관 상태. 5년 보관 의무. 전산·서류 보관 여부 확인."},
    {"field_key": "export_cert_storage", "guide_level": 1,
     "guide_text": "필증 보관 여부"},

    # co_issuance_history
    {"field_key": "co_issuance_history", "guide_level": 3,
     "guide_text": "C/O(Certificate of Origin, 원산지증명서) 발급 이력의 관리 상태를 평가합니다. FTA 특혜세율 적용을 위해 발급한 원산지증명서 이력이 체계적으로 관리되어야 합니다. 발급 대장이 있고 건별 추적이 가능하면 '적합', 이력은 있으나 정리가 안 되면 '부분적합', 발급 이력 관리가 안 되면 '부적합'으로 판정합니다."},
    {"field_key": "co_issuance_history", "guide_level": 2,
     "guide_text": "C/O 발급 이력 관리. 발급 대장 유무 및 건별 추적 가능 여부."},
    {"field_key": "co_issuance_history", "guide_level": 1,
     "guide_text": "발급이력 관리"},

    # ── Section: 회계관리 ──

    # cost_calc_system
    {"field_key": "cost_calc_system", "guide_level": 3,
     "guide_text": "원가계산 체계를 평가합니다. 부가가치기준(RVC) 원산지 판정 시 원가 정보가 필요합니다. 제품별 원가 구성(원자재비, 노무비, 제조경비)이 체계적으로 산출되고 회계장부와 일치해야 합니다. 원가계산이 체계적이고 검증 가능하면 '적합', 원가 산출은 하나 일부 항목이 불명확하면 '부분적합', 원가계산 체계가 없으면 '부적합'으로 판정합니다."},
    {"field_key": "cost_calc_system", "guide_level": 2,
     "guide_text": "원가계산 체계. RVC 판정 시 필요. 원자재비·노무비·제조경비 체계적 산출 여부."},
    {"field_key": "cost_calc_system", "guide_level": 1,
     "guide_text": "원가계산 체계"},

    # inventory_mgmt
    {"field_key": "inventory_mgmt", "guide_level": 3,
     "guide_text": "재고관리 체계를 평가합니다. 원산지가 다른 동일 품목의 원자재를 구분 관리하는지 확인합니다. 원산지별 재고가 분리 관리되고 입출고 기록이 정확하면 '적합', 재고 관리는 하나 원산지별 구분이 불완전하면 '부분적합', 재고관리 체계가 없으면 '부적합'으로 판정합니다."},
    {"field_key": "inventory_mgmt", "guide_level": 2,
     "guide_text": "재고관리. 원산지별 원자재 구분 관리 및 입출고 기록 정확성 확인."},
    {"field_key": "inventory_mgmt", "guide_level": 1,
     "guide_text": "재고관리 상태"},

    # accounting_consistency
    {"field_key": "accounting_consistency", "guide_level": 3,
     "guide_text": "회계장부의 정합성을 평가합니다. 원산지 판정에 사용되는 원가 데이터가 공인 회계 기록과 일치해야 합니다. 재무제표, 원가명세서, BOM상의 금액이 상호 일치하면 '적합', 경미한 차이가 있으면 '부분적합', 불일치가 크면 '부적합'으로 판정합니다."},
    {"field_key": "accounting_consistency", "guide_level": 2,
     "guide_text": "회계장부 정합성. 재무제표·원가명세서·BOM 금액 상호 일치 여부."},
    {"field_key": "accounting_consistency", "guide_level": 1,
     "guide_text": "장부 정합성"},

    # customs_audit_prep
    {"field_key": "customs_audit_prep", "guide_level": 3,
     "guide_text": "세관감사(관세조사) 대비 상태를 평가합니다. 관세청 종합심사나 원산지검증 시 회계 자료 제출 요구에 대비하여, 세관 제출용 자료가 신속하게 준비될 수 있는 체계가 있어야 합니다. 감사 대응 매뉴얼이 있고 자료 준비 체계가 갖춰지면 '적합', 대응은 가능하나 매뉴얼이 없으면 '부분적합', 대비 체계가 없으면 '부적합'으로 판정합니다."},
    {"field_key": "customs_audit_prep", "guide_level": 2,
     "guide_text": "세관감사 대비 상태. 감사 대응 매뉴얼 및 자료 준비 체계 확인."},
    {"field_key": "customs_audit_prep", "guide_level": 1,
     "guide_text": "감사 대비 상태"},

    # internal_control
    {"field_key": "internal_control", "guide_level": 3,
     "guide_text": "내부통제 체계를 평가합니다. 원산지관리와 관련된 업무 프로세스에 대한 내부 점검·감사 체계가 있는지 확인합니다. 정기적 자체점검이 실시되고 개선조치가 이루어지면 '적합', 점검은 하나 비정기적이면 '부분적합', 내부통제 체계가 없으면 '부적합'으로 판정합니다."},
    {"field_key": "internal_control", "guide_level": 2,
     "guide_text": "내부통제 체계. 원산지관리 관련 정기 자체점검 및 개선조치 유무."},
    {"field_key": "internal_control", "guide_level": 1,
     "guide_text": "내부통제 여부"},

    # ── Section: 법규준수 ──

    # customs_violation
    {"field_key": "customs_violation", "guide_level": 3,
     "guide_text": "관세법 위반이력 유무를 평가합니다. 최근 5년간 관세법 위반으로 통고처분, 과태료, 벌금 등을 받은 이력이 있는지 확인합니다. 위반이력이 없으면 '적합', 경미한 위반(과태료)이 있으면 '부분적합', 중대 위반(벌금 이상)이 있으면 '부적합', 해당 이력 자체가 없으면 '해당없음'으로 판정합니다."},
    {"field_key": "customs_violation", "guide_level": 2,
     "guide_text": "관세법 위반이력. 최근 5년간 통고처분·과태료·벌금 유무 확인."},
    {"field_key": "customs_violation", "guide_level": 1,
     "guide_text": "위반이력 유무"},

    # fta_preference
    {"field_key": "fta_preference", "guide_level": 3,
     "guide_text": "FTA 특혜적용 이력의 적정성을 평가합니다. 수출입 시 FTA 특혜세율을 적용한 건에 대해 원산지 요건 충족 여부가 적정한지 확인합니다. 모든 특혜적용 건이 원산지 요건을 충족하면 '적합', 일부 건에서 소명자료가 미비하면 '부분적합', 요건 미충족 건이 발견되면 '부적합'으로 판정합니다."},
    {"field_key": "fta_preference", "guide_level": 2,
     "guide_text": "FTA 특혜적용 적정성. 원산지 요건 충족 여부 및 소명자료 구비 확인."},
    {"field_key": "fta_preference", "guide_level": 1,
     "guide_text": "특혜적용 적정성"},

    # correction_history
    {"field_key": "correction_history", "guide_level": 3,
     "guide_text": "보정신고 이력을 평가합니다. 수출입 신고 후 오류를 발견하여 보정신고(수정신고)를 한 이력이 있는지 확인합니다. 보정신고 이력이 없으면 신고 정확성이 높은 것으로 '적합', 경미한 보정이 있으면 '부분적합', 빈번하거나 중대한 보정이 있으면 '부적합', 해당 이력 자체가 없으면 '해당없음'으로 판정합니다."},
    {"field_key": "correction_history", "guide_level": 2,
     "guide_text": "보정신고 이력. 수출입 신고 후 수정신고 빈도 및 중대성 확인."},
    {"field_key": "correction_history", "guide_level": 1,
     "guide_text": "보정신고 이력"},

    # trade_safety
    {"field_key": "trade_safety", "guide_level": 3,
     "guide_text": "수출입 안전관리 체계를 평가합니다. 수출입 화물의 안전관리(보안, 운송, 보관)에 대한 사내 기준이 있는지 확인합니다. AEO 공인기준의 안전관리 요건을 충족하는 체계가 있으면 '적합', 부분적으로 갖춰져 있으면 '부분적합', 안전관리 체계가 없으면 '부적합'으로 판정합니다."},
    {"field_key": "trade_safety", "guide_level": 2,
     "guide_text": "수출입 안전관리. 화물 보안·운송·보관 사내 기준 유무 확인."},
    {"field_key": "trade_safety", "guide_level": 1,
     "guide_text": "안전관리 체계"},

    # compliance_training
    {"field_key": "compliance_training", "guide_level": 3,
     "guide_text": "법규교육 이수 상태를 평가합니다. 수출입 관련 법규(관세법, FTA 관련법, 대외무역법 등)에 대한 임직원 교육이 정기적으로 실시되는지 확인합니다. 연 1회 이상 법규교육이 실시되고 이수 기록이 있으면 '적합', 교육은 하나 비정기적이면 '부분적합', 법규교육이 없으면 '부적합'으로 판정합니다."},
    {"field_key": "compliance_training", "guide_level": 2,
     "guide_text": "법규교육 이수. 관세법·FTA법 등 임직원 정기 교육 실시 여부."},
    {"field_key": "compliance_training", "guide_level": 1,
     "guide_text": "법규교육 이수"},
]

# ============================================================
# 2. 필드 매핑: 없음 (참조문서 없음)
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 20개
# ============================================================

_SELECT_OPTIONS = {
    "choices": [
        {"label": "적합", "value": "적합"},
        {"label": "부분적합", "value": "부분적합"},
        {"label": "부적합", "value": "부적합"},
        {"label": "해당없음", "value": "해당없음"},
    ]
}

FIELDS = [
    # ── Section: 원산지관리_체계 (5) ──
    {
        "field_key": "origin_manager", "field_label": "담당자 지정",
        "field_type": "select", "field_order": 1, "is_required": False, "is_critical": False,
        "section": "원산지관리_체계",
        "options": _SELECT_OPTIONS,
        "help_text": "원산지관리 전담 담당자 지정 여부",
    },
    {
        "field_key": "origin_training", "field_label": "교육 이수",
        "field_type": "select", "field_order": 2, "is_required": False, "is_critical": False,
        "section": "원산지관리_체계",
        "options": _SELECT_OPTIONS,
        "help_text": "원산지관리 담당자 전문교육 이수 여부",
    },
    {
        "field_key": "origin_manual", "field_label": "원산지관리 매뉴얼",
        "field_type": "select", "field_order": 3, "is_required": False, "is_critical": False,
        "section": "원산지관리_체계",
        "options": _SELECT_OPTIONS,
        "help_text": "원산지관리 매뉴얼(사내 규정) 구비 여부",
    },
    {
        "field_key": "origin_verification", "field_label": "원산지검증 대비",
        "field_type": "select", "field_order": 4, "is_required": False, "is_critical": False,
        "section": "원산지관리_체계",
        "options": _SELECT_OPTIONS,
        "help_text": "원산지검증 대비 자료 준비 상태",
    },
    {
        "field_key": "origin_cert_mgmt", "field_label": "원산지확인서 관리",
        "field_type": "select", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "원산지관리_체계",
        "options": _SELECT_OPTIONS,
        "help_text": "원산지확인서 수취/발급/보관 관리 체계",
    },

    # ── Section: 서류관리 (5) ──
    {
        "field_key": "bom_management", "field_label": "BOM 관리",
        "field_type": "select", "field_order": 6, "is_required": False, "is_critical": False,
        "section": "서류관리",
        "options": _SELECT_OPTIONS,
        "help_text": "BOM(자재명세서) 관리 상태",
    },
    {
        "field_key": "process_diagram", "field_label": "제조공정도",
        "field_type": "select", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "서류관리",
        "options": _SELECT_OPTIONS,
        "help_text": "제조공정도 구비 및 현행화 여부",
    },
    {
        "field_key": "material_records", "field_label": "원자재 구매기록",
        "field_type": "select", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "서류관리",
        "options": _SELECT_OPTIONS,
        "help_text": "원자재 구매 계약서/인보이스/수입신고필증 보관",
    },
    {
        "field_key": "export_cert_storage", "field_label": "수출신고필증 보관",
        "field_type": "select", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "서류관리",
        "options": _SELECT_OPTIONS,
        "help_text": "수출신고필증 5년 보관 여부",
    },
    {
        "field_key": "co_issuance_history", "field_label": "C/O 발급이력",
        "field_type": "select", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "서류관리",
        "options": _SELECT_OPTIONS,
        "help_text": "원산지증명서(C/O) 발급 이력 관리",
    },

    # ── Section: 회계관리 (5) ──
    {
        "field_key": "cost_calc_system", "field_label": "원가계산 체계",
        "field_type": "select", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "회계관리",
        "options": _SELECT_OPTIONS,
        "help_text": "제품별 원가 구성 체계적 산출 여부",
    },
    {
        "field_key": "inventory_mgmt", "field_label": "재고관리",
        "field_type": "select", "field_order": 12, "is_required": False, "is_critical": False,
        "section": "회계관리",
        "options": _SELECT_OPTIONS,
        "help_text": "원산지별 원자재 구분 관리 여부",
    },
    {
        "field_key": "accounting_consistency", "field_label": "회계장부 정합성",
        "field_type": "select", "field_order": 13, "is_required": False, "is_critical": False,
        "section": "회계관리",
        "options": _SELECT_OPTIONS,
        "help_text": "재무제표/원가명세서/BOM 금액 일치 여부",
    },
    {
        "field_key": "customs_audit_prep", "field_label": "세관감사 대비",
        "field_type": "select", "field_order": 14, "is_required": False, "is_critical": False,
        "section": "회계관리",
        "options": _SELECT_OPTIONS,
        "help_text": "세관감사 대응 매뉴얼 및 자료 준비 체계",
    },
    {
        "field_key": "internal_control", "field_label": "내부통제",
        "field_type": "select", "field_order": 15, "is_required": False, "is_critical": False,
        "section": "회계관리",
        "options": _SELECT_OPTIONS,
        "help_text": "원산지관리 정기 자체점검 및 개선조치",
    },

    # ── Section: 법규준수 (5) ──
    {
        "field_key": "customs_violation", "field_label": "관세법 위반이력",
        "field_type": "select", "field_order": 16, "is_required": False, "is_critical": False,
        "section": "법규준수",
        "options": _SELECT_OPTIONS,
        "help_text": "최근 5년간 관세법 위반(통고처분/과태료/벌금) 유무",
    },
    {
        "field_key": "fta_preference", "field_label": "FTA 특혜적용 이력",
        "field_type": "select", "field_order": 17, "is_required": False, "is_critical": False,
        "section": "법규준수",
        "options": _SELECT_OPTIONS,
        "help_text": "FTA 특혜세율 적용 건의 원산지 요건 충족 여부",
    },
    {
        "field_key": "correction_history", "field_label": "보정신고 이력",
        "field_type": "select", "field_order": 18, "is_required": False, "is_critical": False,
        "section": "법규준수",
        "options": _SELECT_OPTIONS,
        "help_text": "수출입 신고 후 보정(수정)신고 이력",
    },
    {
        "field_key": "trade_safety", "field_label": "수출입 안전관리",
        "field_type": "select", "field_order": 19, "is_required": False, "is_critical": False,
        "section": "법규준수",
        "options": _SELECT_OPTIONS,
        "help_text": "수출입 화물 보안/운송/보관 사내 기준",
    },
    {
        "field_key": "compliance_training", "field_label": "법규교육 이수",
        "field_type": "select", "field_order": 20, "is_required": False, "is_critical": False,
        "section": "법규준수",
        "options": _SELECT_OPTIONS,
        "help_text": "관세법/FTA법 등 임직원 정기 교육 이수",
    },
]

# ============================================================
# 4. 레이아웃
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "center": {"panel": "FormPanel", "width": "100%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "FormPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 1종
# ============================================================

# ── Scenario 1: NCS / manager — 인증수출자 갱신 자체평가 ──

_NCS_ANSWER_KEYS = {
    "origin_manager": "적합",
    "origin_training": "적합",
    "origin_manual": "적합",
    "origin_verification": "적합",
    "origin_cert_mgmt": "적합",
    "bom_management": "적합",
    "process_diagram": "적합",
    "material_records": "적합",
    "export_cert_storage": "적합",
    "co_issuance_history": "적합",
    "cost_calc_system": "적합",
    "inventory_mgmt": "적합",
    "accounting_consistency": "적합",
    "customs_audit_prep": "적합",
    "internal_control": "적합",
    "customs_violation": "해당없음",
    "fta_preference": "적합",
    "correction_history": "해당없음",
    "trade_safety": "적합",
    "compliance_training": "적합",
}

_NCS_TASK_DATA = {
    "company_name": "한양전자 주식회사",
    "aeo_cert_number": "AEO-2021-0345",
    "cert_type": "수출자",
    "initial_cert_date": "2021-06-15",
    "renewal_due_date": "2026-06-15",
    "main_export_item": "전자부품 (커넥터, PCB)",
    "main_fta": "한-아세안 FTA, 한-EU FTA",
    "employee_count": 250,
    "annual_export": "USD 15,000,000",
    "context": "인증수출자 갱신(5년 주기) 대비 자체평가 실시",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "이부장",
        "text": "자체평가 결과 양호합니다. 20개 항목 전체적으로 적합 판정이고, 갱신 심사에 문제없을 것 같아요. 세관에 제출할 자체평가표 정리해서 보고해주세요.",
    },
    "minor_error": {
        "from": "이부장",
        "text": "일부 항목 보완이 필요합니다. 자체평가는 실제 현황을 정확히 반영해야 해요. 관세법 위반이력이나 보정신고 이력 같은 항목은 '해당없음'과 '적합'을 구분해서 판정해야 합니다.",
    },
    "major_error": {
        "from": "이부장",
        "text": "미흡 항목이 많아 개선계획 수립이 필요합니다. 자체평가 결과 부적합 항목이 있으면 갱신 심사 전에 개선조치를 완료해야 해요. 각 항목별로 현황을 다시 확인해주세요.",
    },
}

SCENARIOS = [
    # NCS / manager — 인증수출자 갱신 자체평가
    {
        "tier": "ncs",
        "career_level": "manager",
        "scenario_name": "인증수출자 자체평가 — NCS/과장 (갱신 자체평가)",
        "scenario_text": (
            "한양전자 무역팀 과장으로 근무 중이다. 이부장이 "
            "'우리 회사 AEO 인증수출자 갱신이 6월에 있어. "
            "갱신 심사 전에 자체평가를 실시해야 하는데, "
            "20개 항목 체크리스트 작성해줘. "
            "원산지관리 체계, 서류관리, 회계관리, 법규준수 "
            "4개 영역으로 나눠서 각 항목별로 "
            "적합/부분적합/부적합/해당없음으로 판정하면 돼. "
            "우리 회사는 관세법 위반이력이나 보정신고 이력은 없으니까 "
            "해당 항목은 참고해서 작성해.'라고 지시했다."
        ),
        "situation_from": "director",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "전자부품",
        "task_specific_data": _NCS_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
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
        # ── 1. 기존 AEO_001 관련 데이터 삭제 (idempotent) ──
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
            career_level=None,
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (20필드 x 3레벨)")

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
