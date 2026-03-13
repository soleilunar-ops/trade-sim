"""Step 5.4: IM_REQ_001 시드 — 3 시나리오 + 36 가이드텍스트 + 5 매핑 + 12 필드 + 1 레이아웃 + 1 데이터플로우.

수입요건 확인: DocViewerPanel(40%) + FormPanel(60%).
업종별(식품/화학/전자) 수입요건을 확인하고 관할기관·인허가 항목을 양식에 기입.
3종: NCS(사원/식품) + 대기업(사원/화학) + 중소(사원/전자).
실행: docker-compose exec backend python -m scripts.seed_im_req_scenarios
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

TASK_ID = "IM_REQ_001"

# ============================================================
# 1. 가이드 텍스트: 12 필드 × 3 레벨 = 36개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # hs_code
    {"field_key": "hs_code", "guide_level": 3,
     "guide_text": "수입 물품의 HS코드를 입력하세요. 수입계약서 또는 인보이스에 기재된 HS코드를 확인합니다. HS코드에 따라 수입요건이 달라지므로 정확한 코드를 입력해야 합니다. 예: 0306.17-1010. 관세청 품목분류 시스템에서 확인할 수 있습니다."},
    {"field_key": "hs_code", "guide_level": 2,
     "guide_text": "계약서/인보이스 기재 HS코드. 수입요건 판단 기준."},
    {"field_key": "hs_code", "guide_level": 1,
     "guide_text": "HS코드 확인"},

    # product_name
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "수입 물품의 품명을 입력하세요. 계약서에 기재된 상품명을 정확히 옮깁니다. 품명에 따라 관할 기관과 필요 인허가가 달라집니다. 식품이면 식약처, 화학물질이면 환경부/화학물질안전원, 전자제품이면 국립전파연구원이 관할합니다."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "계약서 품명. 관할기관 판단 기준."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "품명 확인"},

    # industry_type
    {"field_key": "industry_type", "guide_level": 3,
     "guide_text": "수입 물품이 해당하는 업종을 선택하세요. 식품(식약처 관할), 화학(환경부/화학물질안전원 관할), 전자(국립전파연구원 관할) 중 선택합니다. 업종에 따라 필요한 수입요건과 제출 서류가 완전히 달라지므로 정확히 선택해야 합니다."},
    {"field_key": "industry_type", "guide_level": 2,
     "guide_text": "식품/화학/전자 중 선택. 관할기관 결정 기준."},
    {"field_key": "industry_type", "guide_level": 1,
     "guide_text": "업종 선택"},

    # requirement_agency
    {"field_key": "requirement_agency", "guide_level": 3,
     "guide_text": "수입요건 관할기관을 입력하세요. 업종에 따라 다릅니다. 식품: 식품의약품안전처(식약처), 화학: 환경부(화학물질안전원), 전자: 국립전파연구원. 해당 기관에 사전 확인 또는 인허가 신청을 해야 통관이 가능합니다."},
    {"field_key": "requirement_agency", "guide_level": 2,
     "guide_text": "관할기관명. 식품→식약처, 화학→환경부, 전자→국립전파연구원."},
    {"field_key": "requirement_agency", "guide_level": 1,
     "guide_text": "관할기관"},

    # requirement_type
    {"field_key": "requirement_type", "guide_level": 3,
     "guide_text": "필요한 수입요건의 유형을 입력하세요. 식품: 수입식품 등 신고 + 검역, 화학: 화관법 사전확인 + MSDS 제출, 전자: KC인증 + 전자파적합성 확인 등이 있습니다. 해당 물품에 적용되는 요건을 모두 기재합니다."},
    {"field_key": "requirement_type", "guide_level": 2,
     "guide_text": "수입요건 유형. 신고/인증/검역/MSDS 등."},
    {"field_key": "requirement_type", "guide_level": 1,
     "guide_text": "요건 유형"},

    # approval_status
    {"field_key": "approval_status", "guide_level": 3,
     "guide_text": "현재 인허가 진행 상태를 선택하세요. 미신청(아직 신청 전), 신청중(접수 후 심사 대기), 승인완료(통관 가능), 반려(보완 필요) 중 해당하는 상태를 선택합니다. 승인완료 상태여야 수입신고 시 요건확인서를 첨부할 수 있습니다."},
    {"field_key": "approval_status", "guide_level": 2,
     "guide_text": "인허가 상태. 승인완료여야 통관 가능."},
    {"field_key": "approval_status", "guide_level": 1,
     "guide_text": "승인 상태"},

    # approval_doc_no
    {"field_key": "approval_doc_no", "guide_level": 3,
     "guide_text": "인허가 승인 문서번호를 입력하세요. 승인완료 상태인 경우 관할기관에서 발급한 승인번호를 기재합니다. 수입신고서에 요건확인서 번호로 기재되며, 세관에서 이 번호로 승인 여부를 확인합니다. 미신청/신청중이면 비워둡니다."},
    {"field_key": "approval_doc_no", "guide_level": 2,
     "guide_text": "승인 문서번호. 수입신고서에 기재됨."},
    {"field_key": "approval_doc_no", "guide_level": 1,
     "guide_text": "승인번호"},

    # expiry_date
    {"field_key": "expiry_date", "guide_level": 3,
     "guide_text": "인허가 유효기간 만료일을 입력하세요. 승인완료된 인허가의 유효기간 종료일입니다. 만료일이 지나면 재신청이 필요합니다. 수입신고일 기준으로 유효기간 내에 있어야 통관이 가능합니다. 미신청 상태면 비워둡니다."},
    {"field_key": "expiry_date", "guide_level": 2,
     "guide_text": "인허가 만료일. 수입신고일 기준 유효해야 함."},
    {"field_key": "expiry_date", "guide_level": 1,
     "guide_text": "만료일"},

    # labeling_required
    {"field_key": "labeling_required", "guide_level": 3,
     "guide_text": "한글표시사항 부착이 필요한지 선택하세요. 식품류는 식품위생법에 따라 한글 성분표시, 유통기한, 원산지 등을 포장에 표기해야 합니다. 식품이면 '필요', 식품이 아니면 '불필요'를 선택합니다."},
    {"field_key": "labeling_required", "guide_level": 2,
     "guide_text": "한글표시 필요 여부. 식품류는 필요."},
    {"field_key": "labeling_required", "guide_level": 1,
     "guide_text": "한글표시"},

    # msds_required
    {"field_key": "msds_required", "guide_level": 3,
     "guide_text": "MSDS(물질안전보건자료) 제출이 필요한지 선택하세요. 화학물질을 수입하는 경우 화관법에 따라 MSDS를 작성·제출해야 합니다. 화학 업종이면 '필요', 해당 없으면 '불필요'를 선택합니다. MSDS는 한글로 작성해야 합니다."},
    {"field_key": "msds_required", "guide_level": 2,
     "guide_text": "MSDS 제출 여부. 화학물질은 필요."},
    {"field_key": "msds_required", "guide_level": 1,
     "guide_text": "MSDS"},

    # kc_cert_required
    {"field_key": "kc_cert_required", "guide_level": 3,
     "guide_text": "KC인증이 필요한지 선택하세요. 전자제품, 전기용품 등은 전기용품 및 생활용품 안전관리법에 따라 KC인증을 받아야 합니다. 전자 업종이면 '필요', 해당 없으면 '불필요'를 선택합니다. KC인증 없이는 통관이 불가합니다."},
    {"field_key": "kc_cert_required", "guide_level": 2,
     "guide_text": "KC인증 여부. 전자제품은 필요."},
    {"field_key": "kc_cert_required", "guide_level": 1,
     "guide_text": "KC인증"},

    # quarantine_required
    {"field_key": "quarantine_required", "guide_level": 3,
     "guide_text": "검역이 필요한지 선택하세요. 식품, 동물성·식물성 제품은 검역 대상입니다. 수산물·축산물은 농림축산검역본부, 식물성 제품은 식물검역을 받아야 합니다. 식품 업종이면 '필요', 해당 없으면 '불필요'를 선택합니다."},
    {"field_key": "quarantine_required", "guide_level": 2,
     "guide_text": "검역 여부. 식품·동식물 제품은 필요."},
    {"field_key": "quarantine_required", "guide_level": 1,
     "guide_text": "검역"},
]

# ============================================================
# 2. 필드 매핑: IMPORT_REQ_GUIDE → FormPanel (DocViewerPanel 하이라이트)
# ============================================================

FIELD_MAPPINGS = [
    {"field_key": "hs_code",             "source_doc": "IMPORT_REQ_GUIDE", "source_field": "hs_code",             "highlight_color": "yellow"},
    {"field_key": "requirement_agency",  "source_doc": "IMPORT_REQ_GUIDE", "source_field": "requirement_agency",  "highlight_color": "orange"},
    {"field_key": "requirement_type",    "source_doc": "IMPORT_REQ_GUIDE", "source_field": "requirement_type",    "highlight_color": "green"},
    {"field_key": "approval_status",     "source_doc": "IMPORT_REQ_GUIDE", "source_field": "approval_status",     "highlight_color": "blue"},
    {"field_key": "approval_doc_no",     "source_doc": "IMPORT_REQ_GUIDE", "source_field": "approval_doc_no",     "highlight_color": "purple"},
]

# ============================================================
# 3. 태스크 필드: 12개
# ============================================================

FIELDS = [
    # Section: basic (기본 정보)
    {
        "field_key": "hs_code", "field_label": "HS Code",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "basic", "placeholder": "0306.17-1010",
        "help_text": "수입 물품의 HS코드. 수입요건 판단 기준",
    },
    {
        "field_key": "product_name", "field_label": "품명 (Product Name)",
        "field_type": "text", "field_order": 2, "is_required": False, "is_critical": False,
        "section": "basic", "placeholder": "냉동새우, 이소프로필알코올 등",
        "help_text": "수입 물품의 품명",
    },
    {
        "field_key": "industry_type", "field_label": "업종 (Industry Type)",
        "field_type": "select", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "basic",
        "options": {"choices": ["식품", "화학", "전자"]},
        "help_text": "수입 물품이 해당하는 업종. 관할기관 결정 기준",
    },

    # Section: requirement (수입요건 정보)
    {
        "field_key": "requirement_agency", "field_label": "관할기관 (Requirement Agency)",
        "field_type": "text", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "requirement", "placeholder": "식품의약품안전처",
        "help_text": "수입요건 관할기관명",
    },
    {
        "field_key": "requirement_type", "field_label": "요건 유형 (Requirement Type)",
        "field_type": "text", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "requirement", "placeholder": "수입식품 등 신고, 검역",
        "help_text": "해당 물품에 적용되는 수입요건 유형",
    },

    # Section: approval (인허가 상태)
    {
        "field_key": "approval_status", "field_label": "인허가 상태 (Approval Status)",
        "field_type": "select", "field_order": 6, "is_required": False, "is_critical": True,
        "section": "approval",
        "options": {"choices": ["미신청", "신청중", "승인완료", "반려"]},
        "help_text": "현재 인허가 진행 상태",
    },
    {
        "field_key": "approval_doc_no", "field_label": "승인 문서번호 (Approval Doc No.)",
        "field_type": "text", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "approval", "placeholder": "MFDS-2026-IM-00123",
        "help_text": "관할기관 발급 승인번호. 수입신고서에 기재",
    },
    {
        "field_key": "expiry_date", "field_label": "유효기간 만료일 (Expiry Date)",
        "field_type": "date", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "approval", "placeholder": "2027-03-10",
    },

    # Section: industry_specific (업종별 추가 요건)
    {
        "field_key": "labeling_required", "field_label": "한글표시 필요 여부",
        "field_type": "select", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "industry_specific",
        "options": {"choices": ["필요", "불필요"]},
        "help_text": "식품류 한글표시사항 부착 필요 여부",
    },
    {
        "field_key": "msds_required", "field_label": "MSDS 제출 필요 여부",
        "field_type": "select", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "industry_specific",
        "options": {"choices": ["필요", "불필요"]},
        "help_text": "물질안전보건자료(MSDS) 제출 필요 여부",
    },
    {
        "field_key": "kc_cert_required", "field_label": "KC인증 필요 여부",
        "field_type": "select", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "industry_specific",
        "options": {"choices": ["필요", "불필요"]},
        "help_text": "KC인증 필요 여부 (전자제품 등)",
    },
    {
        "field_key": "quarantine_required", "field_label": "검역 필요 여부",
        "field_type": "select", "field_order": 12, "is_required": False, "is_critical": False,
        "section": "industry_specific",
        "options": {"choices": ["필요", "불필요"]},
        "help_text": "검역 필요 여부 (식품·동식물 제품)",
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
        {"name": "요건안내", "panel": "DocViewerPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 3종
# ============================================================

# ── Scenario 1: NCS / staff — 식품 (베트남산 냉동새우) ──

_NCS_REF_DOCS = [
    {
        "doc_type": "IMPORT_REQ_GUIDE",
        "doc_name": "수입요건 안내서 — 냉동새우 (HS 0306.17)",
        "data": {
            "product_info": {
                "product_name": "냉동새우 (Frozen Shrimp, Black Tiger)",
                "hs_code": "0306.17-1010",
                "origin_country": "Vietnam",
                "supplier": "Saigon Seafood Processing Co., Ltd.",
            },
            "requirement_summary": {
                "industry_type": "식품",
                "requirement_agency": "식품의약품안전처",
                "requirement_type": "수입식품 등 신고 + 검역",
                "legal_basis": "식품위생법 제20조, 축산물위생관리법",
                "description": (
                    "냉동수산물은 수입식품안전관리특별법에 따라 식품의약품안전처에 "
                    "수입식품 등 신고를 해야 합니다. 동물성 수산물이므로 "
                    "농림축산검역본부의 검역도 필요합니다. 한글표시사항(성분, "
                    "유통기한, 원산지 등)을 포장에 부착해야 합니다."
                ),
            },
            "approval_info": {
                "approval_status": "승인완료",
                "approval_doc_no": "MFDS-2026-IM-00847",
                "approval_date": "2026-02-20",
                "expiry_date": "2027-02-20",
            },
            "industry_specific": {
                "labeling_required": "필요",
                "labeling_detail": "한글표시: 제품명, 원재료명, 내용량, 유통기한, 원산지, 보관방법 등",
                "quarantine_required": "필요",
                "quarantine_detail": "농림축산검역본부 수산물 검역. 위생증명서(Health Certificate) 필요",
                "msds_required": "불필요",
                "kc_cert_required": "불필요",
            },
            "required_documents": [
                "수입식품 등 신고서",
                "위생증명서 (Health Certificate)",
                "검역증명서 (Phytosanitary Certificate)",
                "원산지증명서",
                "한글표시 시안",
            ],
        },
    },
]

_NCS_ANSWER_KEYS = {
    "hs_code": "0306.17-1010",
    "product_name": "냉동새우 (Frozen Shrimp, Black Tiger)",
    "industry_type": "식품",
    "requirement_agency": "식품의약품안전처",
    "requirement_type": "수입식품 등 신고 + 검역",
    "approval_status": "승인완료",
    "approval_doc_no": "MFDS-2026-IM-00847",
    "expiry_date": "2027-02-20",
    "labeling_required": "필요",
    "msds_required": "불필요",
    "kc_cert_required": "불필요",
    "quarantine_required": "필요",
}

_NCS_TASK_DATA = {
    "buyer_company": "한양식품 주식회사",
    "origin_country": "Vietnam",
    "supplier": "Saigon Seafood Processing Co., Ltd.",
    "product_name": "냉동새우 (Black Tiger)",
    "product_name_en": "Frozen Shrimp (Black Tiger)",
    "industry_type": "식품",
    "hs_code": "0306.17-1010",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "식약처 담당자",
        "text": "네, 수입요건 확인 내용 정확합니다. HS코드 맞고, 수입식품 신고서와 검역 서류 준비하면 됩니다. 한글표시사항도 빠짐없이 확인했네요. 이 내용대로 수입신고 준비 진행하세요.",
    },
    "minor_error": {
        "from": "식약처 담당자",
        "text": "대체로 맞는데, 요건 유형이나 업종별 필요 서류 부분을 다시 확인해보세요. 한글표시나 검역 여부가 정확해야 통관 시 문제가 없습니다.",
    },
    "major_error": {
        "from": "식약처 담당자",
        "text": "수입요건 확인이 부족합니다. 관할기관이나 인허가 상태가 맞지 않으면 통관이 거부될 수 있어요. 안내서를 다시 읽고 처음부터 확인해주세요.",
    },
}

# ── Scenario 2: large_corp / staff — 화학 (독일산 이소프로필알코올) ──

_LARGE_REF_DOCS = [
    {
        "doc_type": "IMPORT_REQ_GUIDE",
        "doc_name": "수입요건 안내서 — 이소프로필알코올 (HS 2905.12)",
        "data": {
            "product_info": {
                "product_name": "이소프로필알코올 (Isopropyl Alcohol, IPA 99.5%)",
                "hs_code": "2905.12-0000",
                "origin_country": "Germany",
                "supplier": "BASF Chemicals GmbH",
            },
            "requirement_summary": {
                "industry_type": "화학",
                "requirement_agency": "환경부 (화학물질안전원)",
                "requirement_type": "화관법 사전확인 + MSDS 제출",
                "legal_basis": "화학물질관리법 제29조, 산업안전보건법 제110조",
                "description": (
                    "이소프로필알코올은 화학물질관리법(화관법)상 유독물질에 해당하여 "
                    "환경부(화학물질안전원)에 사전확인 신청이 필요합니다. "
                    "또한 산업안전보건법에 따라 한글 MSDS(물질안전보건자료)를 "
                    "작성·제출해야 합니다. 위험물 운송 관련 UN번호도 확인이 필요합니다."
                ),
            },
            "approval_info": {
                "approval_status": "승인완료",
                "approval_doc_no": "ME-CHEM-2026-05621",
                "approval_date": "2026-01-15",
                "expiry_date": "2027-01-15",
            },
            "industry_specific": {
                "msds_required": "필요",
                "msds_detail": "한글 MSDS 작성 필수. 16개 항목 포함 (물질 특성, 위험성, 응급조치 등)",
                "labeling_required": "불필요",
                "kc_cert_required": "불필요",
                "quarantine_required": "불필요",
                "additional_info": {
                    "un_number": "UN1219",
                    "hazard_class": "인화성 액체 (Class 3)",
                    "cas_number": "67-63-0",
                },
            },
            "required_documents": [
                "화학물질 사전확인 신청서",
                "MSDS (물질안전보건자료, 한글)",
                "시험성적서 (성분분석)",
                "수출국 제조업체 등록증",
                "위험물 운송 서류 (UN1219)",
            ],
        },
    },
]

_LARGE_ANSWER_KEYS = {
    "hs_code": "2905.12-0000",
    "product_name": "이소프로필알코올 (Isopropyl Alcohol, IPA 99.5%)",
    "industry_type": "화학",
    "requirement_agency": "환경부 (화학물질안전원)",
    "requirement_type": "화관법 사전확인 + MSDS 제출",
    "approval_status": "승인완료",
    "approval_doc_no": "ME-CHEM-2026-05621",
    "expiry_date": "2027-01-15",
    "labeling_required": "불필요",
    "msds_required": "필요",
    "kc_cert_required": "불필요",
    "quarantine_required": "불필요",
}

_LARGE_TASK_DATA = {
    "buyer_company": "대한화학 주식회사",
    "origin_country": "Germany",
    "supplier": "BASF Chemicals GmbH",
    "product_name": "이소프로필알코올 (IPA 99.5%)",
    "product_name_en": "Isopropyl Alcohol (IPA 99.5%)",
    "industry_type": "화학",
    "hs_code": "2905.12-0000",
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "환경부 담당자",
        "text": "화관법 사전확인 사항 정확하게 확인했습니다. MSDS 제출 필요하고 유독물질 해당이니까 이 내용대로 수입신고 준비하세요. 승인번호도 맞습니다.",
    },
    "minor_error": {
        "from": "환경부 담당자",
        "text": "대체로 맞지만 요건 유형이나 업종별 필수 서류 부분을 다시 한번 확인해보세요. MSDS 제출 여부가 정확해야 통관이 원활합니다.",
    },
    "major_error": {
        "from": "환경부 담당자",
        "text": "화학물질 수입요건 확인이 많이 부족합니다. 관할기관, 인허가 상태, MSDS 요건이 정확하지 않으면 통관 보류됩니다. 안내서를 다시 확인해주세요.",
    },
}

# ── Scenario 3: small_corp / staff — 전자 (중국산 블루투스 이어폰) ──

_SME_REF_DOCS = [
    {
        "doc_type": "IMPORT_REQ_GUIDE",
        "doc_name": "수입요건 안내서 — 블루투스 이어폰 (HS 8518.30)",
        "data": {
            "product_info": {
                "product_name": "블루투스 이어폰 (Bluetooth Wireless Earbuds, Model: BT-500Pro)",
                "hs_code": "8518.30-0000",
                "origin_country": "China",
                "supplier": "Shenzhen AudioTech Co., Ltd.",
            },
            "requirement_summary": {
                "industry_type": "전자",
                "requirement_agency": "국립전파연구원",
                "requirement_type": "KC인증 + 전자파적합성 확인",
                "legal_basis": "전파법 제58조의2, 전기용품 및 생활용품 안전관리법",
                "description": (
                    "블루투스 이어폰은 무선기기에 해당하여 국립전파연구원의 "
                    "KC인증(적합인증)을 받아야 합니다. 전자파적합성(EMC) 확인도 "
                    "필요합니다. KC인증 없이는 판매·유통이 불가하며, "
                    "수입통관 시 인증번호를 제시해야 합니다."
                ),
            },
            "approval_info": {
                "approval_status": "승인완료",
                "approval_doc_no": "RRA-KC-2026-E-03291",
                "approval_date": "2026-02-01",
                "expiry_date": "2031-02-01",
            },
            "industry_specific": {
                "kc_cert_required": "필요",
                "kc_cert_detail": "KC적합인증. 인증번호: R-R-BT5-BT500Pro. 전자파적합성(EMC) + 무선(RF) 시험 포함",
                "labeling_required": "불필요",
                "msds_required": "불필요",
                "quarantine_required": "불필요",
                "additional_info": {
                    "cert_type": "적합인증 (Certification)",
                    "frequency_band": "2.4GHz (Bluetooth 5.3)",
                    "output_power": "10mW 이하",
                },
            },
            "required_documents": [
                "KC적합인증서 사본",
                "전자파적합성(EMC) 시험성적서",
                "무선(RF) 시험성적서",
                "제품 사양서 (Specification)",
                "외관 사진 (정면, 후면, 측면)",
            ],
        },
    },
]

_SME_ANSWER_KEYS = {
    "hs_code": "8518.30-0000",
    "product_name": "블루투스 이어폰 (Bluetooth Wireless Earbuds, Model: BT-500Pro)",
    "industry_type": "전자",
    "requirement_agency": "국립전파연구원",
    "requirement_type": "KC인증 + 전자파적합성 확인",
    "approval_status": "승인완료",
    "approval_doc_no": "RRA-KC-2026-E-03291",
    "expiry_date": "2031-02-01",
    "labeling_required": "불필요",
    "msds_required": "불필요",
    "kc_cert_required": "필요",
    "quarantine_required": "불필요",
}

_SME_TASK_DATA = {
    "buyer_company": "주식회사 사운드코리아",
    "origin_country": "China",
    "supplier": "Shenzhen AudioTech Co., Ltd.",
    "product_name": "블루투스 이어폰 (BT-500Pro)",
    "product_name_en": "Bluetooth Wireless Earbuds (Model: BT-500Pro)",
    "industry_type": "전자",
    "hs_code": "8518.30-0000",
}

_SME_FEEDBACKS = {
    "normal": {
        "from": "국립전파연구원 담당자",
        "text": "KC인증 확인 내용 정확합니다. 인증번호 맞고, 전자파적합성도 잘 확인했어요. 이 내용대로 수입신고 시 인증번호 기재하면 됩니다.",
    },
    "minor_error": {
        "from": "국립전파연구원 담당자",
        "text": "대체로 맞지만 인증 유형이나 업종별 요건 부분을 다시 확인해보세요. KC인증 여부가 정확해야 통관에 문제가 없습니다.",
    },
    "major_error": {
        "from": "국립전파연구원 담당자",
        "text": "수입요건 확인이 많이 부족합니다. KC인증 없이는 통관 자체가 안 되니까 안내서를 다시 꼼꼼히 읽고 처음부터 확인해주세요.",
    },
}

# ── 시나리오 3종 ──

SCENARIOS = [
    # NCS / staff — 식품, 베트남산 냉동새우
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "수입요건 확인 — NCS/사원 (식품)",
        "scenario_text": (
            "한양식품 수입팀에서 근무 중인 사원. 김과장이 베트남산 냉동새우 수입건의 "
            "수입요건을 확인하라며 안내서를 건네주고 "
            "'이 물품은 식품이라서 식약처 신고랑 검역이 필요해요. HS코드 확인하고, "
            "관할기관이 어디인지, 인허가 상태가 어떤지 정리해줘요. "
            "한글표시 필요한지도 확인해야 해요.'라고 지시했다."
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

    # large_corp / staff — 화학, 독일산 이소프로필알코올
    {
        "tier": "large_corp",
        "career_level": "staff",
        "scenario_name": "수입요건 확인 — 대기업/사원 (화학)",
        "scenario_text": (
            "대한화학 수입관리팀 사원. 이차장이 '독일 BASF에서 이소프로필알코올 수입하는 건 "
            "수입요건 확인해줘. 화관법 대상 물질이라 환경부 사전확인이 필요하고, "
            "MSDS도 한글로 준비해야 해. 관할기관, 승인 상태, 필요 서류를 "
            "정리해서 보고해줘. 유독물질이니까 꼼꼼하게 확인해야 해.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "화학",
        "task_specific_data": _LARGE_TASK_DATA,
        "reference_docs": _LARGE_REF_DOCS,
        "answer_keys": _LARGE_ANSWER_KEYS,
        "events": [],
        "feedbacks": _LARGE_FEEDBACKS,
    },

    # small_corp / staff — 전자, 중국산 블루투스 이어폰
    {
        "tier": "small_corp",
        "career_level": "staff",
        "scenario_name": "수입요건 확인 — 중소/사원 (전자)",
        "scenario_text": (
            "사운드코리아에 입사한 사원. 박대표가 '중국 Shenzhen AudioTech에서 "
            "블루투스 이어폰 수입하려고 하는데, KC인증이 필요한 제품이야. "
            "국립전파연구원에서 인증 받았는지 확인하고, HS코드, 관할기관, "
            "인증 상태를 정리해봐. 인증 없으면 통관 자체가 안 되니까 "
            "정확하게 확인해야 해.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "전자",
        "task_specific_data": _SME_TASK_DATA,
        "reference_docs": _SME_REF_DOCS,
        "answer_keys": _SME_ANSWER_KEYS,
        "events": [],
        "feedbacks": _SME_FEEDBACKS,
    },
]

# ============================================================
# 6. 데이터 플로우: IM_REQ_001 → IM_DEC_001
# ============================================================

DATA_FLOW = {
    "from_task_id": TASK_ID,
    "to_task_id": "IM_DEC_001",
    "mapping_type": "reference",
    "description": "수입요건 확인 결과를 수입신고서 작성 시 참조",
    "field_mappings": {
        "hs_code": "hs_code",
        "approval_doc_no": "requirement_approval_no",
    },
}


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 IM_REQ_001 관련 데이터 삭제 (idempotent) ──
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

        # ── 7. 데이터 플로우 삽입 ──
        db.add(TaskDataFlow(**DATA_FLOW))
        await db.flush()
        print(f"  TaskDataFlow: 1개 추가 ({TASK_ID} -> IM_DEC_001)")

        await db.commit()

        # ── 8. 요약 ──
        print(f"\n  {TASK_ID}: "
              f"{len(FIELDS)}필드, "
              f"{len(SCENARIOS)}시나리오, "
              f"{len(GUIDE_TEXTS)}가이드, "
              f"{len(FIELD_MAPPINGS)}매핑, "
              f"1레이아웃, "
              f"1플로우")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
