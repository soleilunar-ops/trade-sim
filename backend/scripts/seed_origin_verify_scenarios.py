"""T38: OV_001 시드 — 2 시나리오 + 36 가이드텍스트 + 4 매핑 + 12 필드 + 1 레이아웃.

원산지 검증 대응: ScenarioBar + DocViewerPanel(40%) + FormPanel(60%) + FeedbackPanel.
직접검증(한-아세안 FTA RVC) + 간접검증(한-EU FTA CTH) 대응 소명서 작성.
2종: NCS/senior(직접검증) + large_corp/manager(간접검증).
실행: docker-compose exec backend python -m scripts.seed_origin_verify_scenarios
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

TASK_ID = "OV_001"

# ============================================================
# 1. 가이드 텍스트: 12 필드 x 3 레벨 = 36개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # verification_type
    {"field_key": "verification_type", "guide_level": 3,
     "guide_text": "원산지 검증 유형을 선택하세요. '직접검증'은 수입국 세관이 수출자에게 직접 소명을 요청하는 방식이고, '간접검증'은 수입국 세관이 수출국 관세청을 통해 간접적으로 검증을 요청하는 방식입니다. 요청 경로를 보면 구분할 수 있습니다. 상대국 세관에서 직접 우리 회사로 서한이 왔으면 직접검증, 우리나라 관세청을 통해 요청이 왔으면 간접검증입니다."},
    {"field_key": "verification_type", "guide_level": 2,
     "guide_text": "직접검증=상대국 세관이 직접 요청, 간접검증=관세청 경유 요청. 요청 경로로 구분."},
    {"field_key": "verification_type", "guide_level": 1,
     "guide_text": "검증 유형 확인"},

    # requesting_country
    {"field_key": "requesting_country", "guide_level": 3,
     "guide_text": "원산지 검증을 요청한 국가를 입력하세요. 수입국의 세관 또는 관세당국이 검증을 요청합니다. 검증 요청 서한에서 요청국(상대국)을 확인할 수 있습니다. 예: 베트남, 독일, 미국 등. 요청국에 따라 적용되는 FTA 협정이 달라지므로 정확히 기재해야 합니다."},
    {"field_key": "requesting_country", "guide_level": 2,
     "guide_text": "검증 요청국. 요청 서한에서 확인. 적용 FTA 협정과 연결."},
    {"field_key": "requesting_country", "guide_level": 1,
     "guide_text": "요청국 확인"},

    # fta_agreement
    {"field_key": "fta_agreement", "guide_level": 3,
     "guide_text": "해당 거래에 적용된 FTA 협정을 선택하세요. 원산지증명서(C/O) 발급 당시 적용한 협정과 동일해야 합니다. 한-아세안(AKFTA), 한-EU, 한-미(KORUS), 한-중, 한-호주(KAFTA) 중 해당 협정을 선택하세요. 검증 요청 서한이나 기존 C/O에서 확인할 수 있습니다."},
    {"field_key": "fta_agreement", "guide_level": 2,
     "guide_text": "C/O 발급 시 적용한 FTA 협정. 검증 서한 또는 C/O 참조."},
    {"field_key": "fta_agreement", "guide_level": 1,
     "guide_text": "협정 선택"},

    # hs_code
    {"field_key": "hs_code", "guide_level": 3,
     "guide_text": "검증 대상 물품의 HS코드를 입력하세요. 원산지증명서(C/O)에 기재된 HS코드와 동일해야 합니다. HS코드가 잘못 기재되어 있으면 원산지 결정기준 자체가 달라질 수 있으므로, C/O와 수출신고서의 HS코드를 대조하여 정확히 확인하세요."},
    {"field_key": "hs_code", "guide_level": 2,
     "guide_text": "C/O 기재 HS코드와 일치 필수. 수출신고서 대조 확인."},
    {"field_key": "hs_code", "guide_level": 1,
     "guide_text": "C/O HS코드 참조"},

    # product_name
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "검증 대상 물품의 품명을 입력하세요. C/O에 기재된 물품 설명(Description of Goods)과 일치해야 합니다. 모델명, 규격 등을 포함하여 구체적으로 기재하세요. 소명서에서 어떤 물품에 대한 검증인지 명확히 식별할 수 있어야 합니다."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "C/O 품명과 일치. 모델명·규격 포함하여 구체적 기재."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "C/O 품명 참조"},

    # origin_criteria
    {"field_key": "origin_criteria", "guide_level": 3,
     "guide_text": "원산지 결정기준을 선택하세요. RVC(Regional Value Content)는 부가가치기준으로, 역내 부가가치 비율이 일정 이상이면 원산지를 인정합니다. CTH(Change in Tariff Heading)는 세번변경기준으로, 원재료의 HS코드와 완제품의 HS코드가 4단위 이상 변경되면 원산지를 인정합니다. CTC(Change in Tariff Classification)는 세번변경 상위 개념이고, PSR(Product Specific Rules)은 품목별로 지정된 특정 기준입니다. C/O 발급 당시 적용한 기준을 선택하세요."},
    {"field_key": "origin_criteria", "guide_level": 2,
     "guide_text": "RVC=부가가치, CTH=세번변경(4단위), CTC=세번변경(상위), PSR=품목별. C/O 기준 참조."},
    {"field_key": "origin_criteria", "guide_level": 1,
     "guide_text": "C/O 결정기준 참조"},

    # rvc_value
    {"field_key": "rvc_value", "guide_level": 3,
     "guide_text": "RVC(역내 부가가치 비율) 값을 %로 입력하세요. RVC 기준 적용 시 원가계산서를 기반으로 산출합니다. 계산식: RVC = (FOB - 역외산 원재료비) / FOB x 100. 한-아세안은 40% 이상, 한-중은 품목별 상이합니다. CTH/CTC 기준 적용 시에는 비워두세요."},
    {"field_key": "rvc_value", "guide_level": 2,
     "guide_text": "RVC = (FOB - 역외산 원재료비) / FOB x 100. RVC 기준 적용 시 기재."},
    {"field_key": "rvc_value", "guide_level": 1,
     "guide_text": "RVC 비율 (%) 입력"},

    # ctc_satisfied
    {"field_key": "ctc_satisfied", "guide_level": 3,
     "guide_text": "세번변경(CTC/CTH) 기준 충족 여부를 선택하세요. 원재료의 HS코드와 완제품의 HS코드를 비교하여 세번이 변경되었는지 확인합니다. 모든 역외산 원재료에 대해 세번변경이 이루어져야 충족입니다. BOM(자재명세서)을 기반으로 각 원재료의 HS코드를 대조하여 판단하세요."},
    {"field_key": "ctc_satisfied", "guide_level": 2,
     "guide_text": "역외산 원재료 전체 세번변경 여부. BOM 기반 HS코드 대조."},
    {"field_key": "ctc_satisfied", "guide_level": 1,
     "guide_text": "세번변경 충족 여부"},

    # bom_available
    {"field_key": "bom_available", "guide_level": 3,
     "guide_text": "BOM(Bill of Materials, 자재명세서) 확보 여부를 선택하세요. 원산지 검증 시 BOM은 핵심 증빙 서류입니다. 각 원재료의 품명, HS코드, 원산지, 사용량, 단가를 확인할 수 있어야 합니다. BOM이 없으면 RVC 계산이나 세번변경 검증이 불가능하므로, 생산 부서나 공급자에게 요청하여 반드시 확보해야 합니다."},
    {"field_key": "bom_available", "guide_level": 2,
     "guide_text": "BOM=원재료 목록+HS코드+원산지. 검증 핵심 증빙. 미확보 시 즉시 수집."},
    {"field_key": "bom_available", "guide_level": 1,
     "guide_text": "BOM 확보 여부"},

    # response_deadline
    {"field_key": "response_deadline", "guide_level": 3,
     "guide_text": "검증 회신 기한을 입력하세요. FTA 협정별로 소명 기한이 다릅니다. 직접검증의 경우 요청일로부터 보통 90일~150일이며, 간접검증은 관세청이 지정한 기한을 따릅니다. 기한 내 회신하지 않으면 원산지를 부인하는 것으로 간주되어 FTA 특혜 관세가 취소될 수 있습니다. 검증 요청 서한에 명시된 기한을 정확히 확인하세요."},
    {"field_key": "response_deadline", "guide_level": 2,
     "guide_text": "요청 서한의 회신 기한. 미회신 시 특혜 취소. 직접검증 90~150일, 간접검증은 관세청 지정."},
    {"field_key": "response_deadline", "guide_level": 1,
     "guide_text": "회신 기한 확인"},

    # explanation_letter
    {"field_key": "explanation_letter", "guide_level": 3,
     "guide_text": "원산지 소명서 내용을 작성하세요. 소명서에는 물품 개요, 적용 원산지 결정기준, 기준 충족 근거(RVC 계산 결과 또는 세번변경 내역), 증빙서류 목록을 포함해야 합니다. 검증 요청 사항에 대해 구체적으로 답변하고, 첨부 서류와의 연관성을 명확히 기술하세요."},
    {"field_key": "explanation_letter", "guide_level": 2,
     "guide_text": "물품 개요 + 결정기준 + 충족 근거 + 증빙 목록. 요청 사항별 구체 답변."},
    {"field_key": "explanation_letter", "guide_level": 1,
     "guide_text": "소명서 작성"},

    # supporting_docs
    {"field_key": "supporting_docs", "guide_level": 3,
     "guide_text": "소명서에 첨부할 증빙서류 목록을 입력하세요. 일반적으로 원산지증명서(C/O) 사본, BOM(자재명세서), 제조공정도, 원가계산서(RVC 기준 시), 수출신고필증, 공급자 원산지확인서(간접검증 시) 등이 필요합니다. 검증 유형과 결정기준에 따라 필요한 서류가 달라지므로, 쉼표로 구분하여 모두 기재하세요."},
    {"field_key": "supporting_docs", "guide_level": 2,
     "guide_text": "C/O, BOM, 제조공정도, 원가계산서, 수출신고필증, 공급자확인서 등. 쉼표 구분."},
    {"field_key": "supporting_docs", "guide_level": 1,
     "guide_text": "증빙서류 목록 기재"},
]

# ============================================================
# 2. 필드 매핑: C/O 참조문서에서 하이라이트
# ============================================================

FIELD_MAPPINGS = [
    {"field_key": "hs_code",         "source_doc": "CO", "source_field": "hs_code",         "highlight_color": "yellow"},
    {"field_key": "fta_agreement",   "source_doc": "CO", "source_field": "fta",             "highlight_color": "blue"},
    {"field_key": "origin_criteria", "source_doc": "CO", "source_field": "origin_criteria", "highlight_color": "green"},
    {"field_key": "product_name",    "source_doc": "CO", "source_field": "product",         "highlight_color": "orange"},
]

# ============================================================
# 3. 태스크 필드: 12개
# ============================================================

FIELDS = [
    # Section: verification (검증 정보)
    {
        "field_key": "verification_type", "field_label": "검증 유형",
        "field_type": "select", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "verification",
        "options": {"choices": ["직접검증", "간접검증"]},
        "help_text": "직접검증=상대국 세관 직접 요청, 간접검증=관세청 경유",
    },
    {
        "field_key": "requesting_country", "field_label": "요청국",
        "field_type": "text", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "verification", "placeholder": "베트남",
        "help_text": "원산지 검증을 요청한 국가",
    },
    {
        "field_key": "fta_agreement", "field_label": "FTA 협정",
        "field_type": "select", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "verification",
        "options": {"choices": ["한-아세안", "한-EU", "한-미", "한-중", "한-호주"]},
        "help_text": "해당 거래에 적용된 FTA 협정",
    },
    {
        "field_key": "hs_code", "field_label": "HS코드",
        "field_type": "text", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "verification", "placeholder": "0306.17",
        "help_text": "검증 대상 물품의 HS코드 (C/O 기재 코드)",
    },
    {
        "field_key": "product_name", "field_label": "품명",
        "field_type": "text", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "verification", "placeholder": "냉동새우 (가공)",
        "help_text": "검증 대상 물품명",
    },

    # Section: criteria (결정기준)
    {
        "field_key": "origin_criteria", "field_label": "원산지 결정기준",
        "field_type": "select", "field_order": 6, "is_required": False, "is_critical": True,
        "section": "criteria",
        "options": {"choices": ["RVC", "CTH", "CTC", "PSR"]},
        "help_text": "RVC=부가가치, CTH=세번변경, CTC=세번변경상위, PSR=품목별",
    },
    {
        "field_key": "rvc_value", "field_label": "RVC 비율 (%)",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "criteria", "placeholder": "52.3",
        "help_text": "부가가치 비율. RVC 기준 적용 시 기재",
    },
    {
        "field_key": "ctc_satisfied", "field_label": "세번변경 충족",
        "field_type": "select", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "criteria",
        "options": {"choices": ["충족", "미충족"]},
        "help_text": "세번변경(CTC/CTH) 기준 충족 여부",
    },
    {
        "field_key": "bom_available", "field_label": "BOM 확보 여부",
        "field_type": "select", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "criteria",
        "options": {"choices": ["있음", "없음"]},
        "help_text": "자재명세서(BOM) 확보 여부",
    },

    # Section: response (대응)
    {
        "field_key": "response_deadline", "field_label": "회신 기한",
        "field_type": "date", "field_order": 10, "is_required": False, "is_critical": True,
        "section": "response", "placeholder": "2026-04-15",
        "help_text": "검증 소명서 회신 기한",
    },
    {
        "field_key": "explanation_letter", "field_label": "소명서 내용",
        "field_type": "textarea", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "response", "placeholder": "",
        "help_text": "원산지 소명서 본문",
    },
    {
        "field_key": "supporting_docs", "field_label": "첨부 증빙서류",
        "field_type": "text", "field_order": 12, "is_required": False, "is_critical": False,
        "section": "response", "placeholder": "C/O, BOM, 제조공정도, 원가계산서",
        "help_text": "소명서에 첨부할 증빙서류 목록 (쉼표 구분)",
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
        {"name": "서류", "panel": "DocViewerPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 2종
# ============================================================

# ── Scenario 1: NCS / senior — 한-아세안 FTA 직접검증 대응 ──

_NCS_ANSWER_KEYS = {
    "verification_type": "직접검증",
    "requesting_country": "베트남",
    "fta_agreement": "한-아세안",
    "hs_code": "0306.17",
    "product_name": "냉동새우 (가공)",
    "origin_criteria": "RVC",
    "rvc_value": "52.3",
    "ctc_satisfied": "충족",
    "bom_available": "있음",
    "response_deadline": "2026-04-15",
    "explanation_letter": "",
    "supporting_docs": "C/O, BOM, 제조공정도, 원가계산서",
}

_NCS_TASK_DATA = {
    "verification_source": "베트남 세관",
    "fta": "한-아세안 FTA",
    "rvc_threshold": 40,
}

_NCS_REF_DOCS = [
    {
        "doc_type": "CO",
        "doc_name": "원산지증명서 (C/O)",
        "fields": {
            "co_no": "KR-AS-2026-00123",
            "fta": "한-아세안 FTA",
            "hs_code": "0306.17",
            "product": "냉동새우 (가공)",
            "origin_criteria": "RVC 40%",
            "rvc_calculated": "52.3%",
            "exporter": "한양식품",
            "issue_date": "2026-01-15",
        },
    },
]

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "원산지 소명서 잘 작성했어요. RVC 52.3%면 40% 기준 충족이니까 직접검증 대응 충분해. 기한 내 제출하면 돼.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "RVC 값을 다시 계산해봐. 원가계산서 기준으로 정확한 부가가치 비율을 산출해야 해.",
    },
    "major_error": {
        "from": "김과장",
        "text": "직접검증인지 간접검증인지 구분부터 해야 해. 상대국 세관에서 직접 우리한테 요청한 건 직접검증이야.",
    },
}

# ── Scenario 2: large_corp / manager — 한-EU FTA 간접검증 대응 ──

_LARGE_ANSWER_KEYS = {
    "verification_type": "간접검증",
    "requesting_country": "독일",
    "fta_agreement": "한-EU",
    "hs_code": "8458.11",
    "product_name": "CNC 선반",
    "origin_criteria": "CTH",
    "rvc_value": "",
    "ctc_satisfied": "충족",
    "bom_available": "있음",
    "response_deadline": "2026-04-30",
    "explanation_letter": "",
    "supporting_docs": "C/O, 공급자 원산지확인서, BOM, 수출신고필증",
}

_LARGE_TASK_DATA = {
    "verification_source": "관세청 (독일 세관 요청)",
    "fta": "한-EU FTA",
    "origin_method": "CTH",
}

_LARGE_REF_DOCS = [
    {
        "doc_type": "CO",
        "doc_name": "원산지증명서 (인증수출자)",
        "fields": {
            "co_no": "KR-EU-2026-00456",
            "fta": "한-EU FTA",
            "hs_code": "8458.11",
            "product": "CNC 선반",
            "origin_criteria": "CTH (세번변경)",
            "exporter": "대한무역",
            "issue_date": "2026-02-01",
        },
    },
]

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "간접검증 대응 정확해요. CTH 기준 충족이고 공급자 확인서까지 수집했으니 소명서 잘 정리됐네.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "공급자 원산지확인서가 누락된 업체가 있는지 확인해봐. 전 공급자 분이 있어야 해.",
    },
    "major_error": {
        "from": "이차장",
        "text": "간접검증은 세관이 아니라 관세청을 통해서 요청이 오는 거야. 검증 유형부터 정확히 구분해.",
    },
}

SCENARIOS = [
    # NCS / senior — 한-아세안 FTA 직접검증 대응
    {
        "tier": "ncs",
        "career_level": "senior",
        "scenario_name": "원산지 검증 대응 — NCS/대리 (직접검증)",
        "scenario_text": (
            "한양식품 수출팀 대리로 근무 중이다. 김과장이 "
            "'베트남 세관에서 한-아세안 FTA 원산지 직접검증 요청이 왔어. "
            "냉동새우(가공) 건인데, C/O 발급 당시 RVC 52.3%로 계산해서 "
            "40% 기준 충족했거든. 검증 소명서 작성해줘. BOM이랑 제조공정도, "
            "원가계산서 첨부해서 기한 내 회신해야 해.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _NCS_TASK_DATA,
        "reference_docs": _NCS_REF_DOCS,
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
    },
    # large_corp / manager — 한-EU FTA 간접검증 대응
    {
        "tier": "large_corp",
        "career_level": "manager",
        "scenario_name": "원산지 검증 대응 — 대기업/과장 (간접검증)",
        "scenario_text": (
            "대한무역 무역지원팀 과장으로 근무 중이다. 이차장이 "
            "'한-EU FTA 건으로 독일 관세당국이 간접검증 요청을 보냈어. "
            "CNC 선반 수출 건인데, 관세청을 통해 온 거야. CTH(세번변경) 기준으로 "
            "원산지 충족 소명서 작성하고, 각 부품 공급자한테 원산지확인서도 수집해. "
            "기한이 4월 30일이니까 서둘러.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 3,
        "version": "1.0",
        "industry": "기계",
        "task_specific_data": _LARGE_TASK_DATA,
        "reference_docs": _LARGE_REF_DOCS,
        "answer_keys": _LARGE_ANSWER_KEYS,
        "events": [],
        "feedbacks": _LARGE_FEEDBACKS,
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
        # ── 1. 기존 OV_001 관련 데이터 삭제 (idempotent) ──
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (12필드 x 3레벨)")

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
              f"0플로우 (독립 태스크)")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
