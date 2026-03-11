"""DOC_SET_001 시드 — 서류세트 구성 (L/C 요구 서류 대조).

2 시나리오 (NCS/사원 + 대기업/사원) + 30 가이드텍스트 (10필드 x 3레벨) + 4 필드매핑.
ComparePanel(60%) + FormPanel(40%) 레이아웃.
사용자가 L/C의 Documents Required 조항과 실제 준비된 서류를 대조하여 확인하는 업무.

실행: docker-compose exec backend python -m scripts.seed_docset_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "DOC_SET_001"


# ============================================================
# 1. 가이드 텍스트: 10 필드 x 3 레벨 = 30개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

DOCSET_GUIDE_TEXTS = [
    # lc_no
    {"field_key": "lc_no", "guide_level": 3,
     "guide_text": "L/C 번호를 입력하세요. 은행 SWIFT 메시지의 20번 필드 또는 L/C 원본 상단에 표기된 번호입니다. 서류세트 전체의 기준 번호이므로 정확하게 기재해야 합니다."},
    {"field_key": "lc_no", "guide_level": 2,
     "guide_text": "L/C 원본의 L/C No. 확인. 서류세트 기준 번호."},
    {"field_key": "lc_no", "guide_level": 1,
     "guide_text": "L/C No. 기재"},

    # checklist_items
    {"field_key": "checklist_items", "guide_level": 3,
     "guide_text": "L/C 46A(Documents Required) 조항에 명시된 필요 서류 목록을 작성하세요. 서류명, 부수(원본/사본 수량), 특기사항을 줄 단위로 기재합니다. 예: 'Commercial Invoice 3 originals'. L/C 원문을 그대로 확인하여 빠짐없이 기재하세요."},
    {"field_key": "checklist_items", "guide_level": 2,
     "guide_text": "L/C 46A 조항의 서류 목록 작성. 서류명+부수+특기사항."},
    {"field_key": "checklist_items", "guide_level": 1,
     "guide_text": "46A 서류 목록 기재"},

    # ci_attached
    {"field_key": "ci_attached", "guide_level": 3,
     "guide_text": "Commercial Invoice(상업송장)의 첨부 여부를 확인하세요. L/C가 요구하는 부수(originals/copies)와 실제 준비된 CI를 대조합니다. 수출자명, 금액, 품명이 L/C 조건과 일치하는지 확인 후 상태를 선택하세요."},
    {"field_key": "ci_attached", "guide_level": 2,
     "guide_text": "CI 부수 및 내용이 L/C 요구와 일치하는지 확인."},
    {"field_key": "ci_attached", "guide_level": 1,
     "guide_text": "CI 첨부 확인"},

    # pl_attached
    {"field_key": "pl_attached", "guide_level": 3,
     "guide_text": "Packing List(포장명세서)의 첨부 여부를 확인하세요. L/C에서 요구하는 부수(copies)와 실제 PL을 대조합니다. 수량, 중량, 포장 방법이 CI 및 B/L과 일치하는지도 점검하세요."},
    {"field_key": "pl_attached", "guide_level": 2,
     "guide_text": "PL 부수 및 내용 L/C 대조. CI, B/L과 수량 일치 확인."},
    {"field_key": "pl_attached", "guide_level": 1,
     "guide_text": "PL 첨부 확인"},

    # bl_attached
    {"field_key": "bl_attached", "guide_level": 3,
     "guide_text": "Bill of Lading(선하증권)의 첨부 여부를 확인하세요. L/C는 보통 'Full set of clean on board B/L(3/3)'을 요구합니다. 선적일, 선적항, 도착항이 L/C 조건과 일치하는지, 'Clean'(무사고) 상태인지, 'On Board' 표기가 있는지 꼼꼼히 확인하세요. B/L의 불일치는 은행 네고 거절의 가장 흔한 사유입니다."},
    {"field_key": "bl_attached", "guide_level": 2,
     "guide_text": "B/L 3/3 Full Set, Clean On Board 확인. 선적일, 항구 L/C와 일치."},
    {"field_key": "bl_attached", "guide_level": 1,
     "guide_text": "B/L 첨부 확인"},

    # co_attached
    {"field_key": "co_attached", "guide_level": 3,
     "guide_text": "Certificate of Origin(원산지증명서)의 첨부 여부를 확인하세요. L/C가 요구하는 C/O 종류(일반 C/O, FTA Form 등)와 실제 발급된 C/O가 일치하는지 확인합니다. 베트남 건은 AK Form(한-아세안 FTA), 중국 건은 일반 C/O 또는 한-중 FTA C/O일 수 있습니다."},
    {"field_key": "co_attached", "guide_level": 2,
     "guide_text": "C/O 종류(AK Form, 일반 등) L/C 요구와 일치 확인."},
    {"field_key": "co_attached", "guide_level": 1,
     "guide_text": "C/O 첨부 확인"},

    # insurance_attached
    {"field_key": "insurance_attached", "guide_level": 3,
     "guide_text": "Insurance Certificate/Policy(보험증권)의 첨부 여부를 확인하세요. CIF 조건이면 수출자가 부보하므로 L/C에서 보험서류를 요구합니다. 부보 금액은 보통 CIF 가격의 110% 이상이어야 합니다. FOB 조건이면 수입자가 부보하므로 L/C에서 보험서류를 요구하지 않을 수 있습니다."},
    {"field_key": "insurance_attached", "guide_level": 2,
     "guide_text": "보험증권 부보 금액 CIF 110% 이상. 인코텀즈에 따라 필요 여부 다름."},
    {"field_key": "insurance_attached", "guide_level": 1,
     "guide_text": "보험서류 확인"},

    # other_docs
    {"field_key": "other_docs", "guide_level": 3,
     "guide_text": "L/C에서 요구하는 기타 서류가 있다면 기재하세요. 검사증명서(Inspection Certificate), 수익자증명서(Beneficiary's Certificate), 선적통지 사본 등이 있을 수 있습니다. L/C 46A를 끝까지 확인하여 누락된 서류가 없는지 점검하세요."},
    {"field_key": "other_docs", "guide_level": 2,
     "guide_text": "기타 요구 서류 확인. 검사증명서, 수익자증명서 등."},
    {"field_key": "other_docs", "guide_level": 1,
     "guide_text": "기타 서류 확인"},

    # discrepancy_count
    {"field_key": "discrepancy_count", "guide_level": 3,
     "guide_text": "L/C 조건과 실제 서류 사이에 발견된 불일치(Discrepancy) 건수를 입력하세요. 서류 누락, 부수 부족, 내용 불일치 등을 모두 포함합니다. 하자가 없으면 0을 입력하세요. 은행은 하자 1건만으로도 네고를 거절할 수 있으므로 정확하게 파악해야 합니다."},
    {"field_key": "discrepancy_count", "guide_level": 2,
     "guide_text": "서류 불일치 건수 입력. 없으면 0."},
    {"field_key": "discrepancy_count", "guide_level": 1,
     "guide_text": "Discrepancy 건수"},

    # discrepancy_details
    {"field_key": "discrepancy_details", "guide_level": 3,
     "guide_text": "발견된 불일치(Discrepancy) 내용을 구체적으로 기재하세요. 예: 'B/L 선적일이 L/C 최종선적일 이후', 'CI 금액이 L/C 금액 초과'. 불일치가 없으면 비워두세요. 하자 내용에 따라 서류 재발급, Amendment 요청 등 후속 조치가 달라집니다."},
    {"field_key": "discrepancy_details", "guide_level": 2,
     "guide_text": "불일치 내용 기재. 없으면 비워두기."},
    {"field_key": "discrepancy_details", "guide_level": 1,
     "guide_text": "하자 내용 기재"},
]


# ============================================================
# 2. 필드 매핑: 4개 (CI, BL, PL, CO → FormPanel 필드)
# ============================================================

DOCSET_FIELD_MAPPINGS = [
    {"field_key": "ci_attached",        "source_doc": "CI", "source_field": "ci_no",            "highlight_color": "yellow"},
    {"field_key": "bl_attached",        "source_doc": "BL", "source_field": "bl_no",            "highlight_color": "blue"},
    {"field_key": "pl_attached",        "source_doc": "PL", "source_field": "packing_list_no",  "highlight_color": "green"},
    {"field_key": "co_attached",        "source_doc": "CO", "source_field": "certificate_no",   "highlight_color": "orange"},
]


# ============================================================
# 3. 시나리오: 2개 (NCS/사원, 대기업/사원)
# ============================================================

# ── NCS 시나리오: 베트남 은행 L/C, 스테인리스 팬 ──

_NCS_REF_DOCS = [
    {
        "doc_type": "LC",
        "doc_name": "L/C No. LC-VN-2026-0045 (Vietcombank)",
        "data": {
            "lc_no": "LC-VN-2026-0045",
            "issuing_bank": "Vietcombank, Ho Chi Minh City",
            "beneficiary": "Hansung Kitchenware Co., Ltd.",
            "applicant": "VN Home Supplies Co., Ltd.",
            "amount": "USD 17,000.00",
            "latest_shipment_date": "2026-04-15",
            "expiry_date": "2026-05-15",
            "port_of_loading": "Busan, Korea",
            "port_of_discharge": "Ho Chi Minh City, Vietnam",
            "incoterms": "CIF Ho Chi Minh City",
            "documents_required": (
                "1. Signed Commercial Invoice in 3 originals\n"
                "2. Packing List in 3 copies\n"
                "3. Full set of clean on board ocean Bill of Lading (3/3) made out to order of Vietcombank, "
                "marked 'Freight Prepaid', notify applicant\n"
                "4. Certificate of Origin (AK Form) issued by Korea Chamber of Commerce and Industry\n"
                "5. Insurance Certificate/Policy for 110% of CIF value covering Institute Cargo Clauses (A), "
                "Institute War Clauses, Institute Strikes Clauses"
            ),
            "goods_description": "Stainless Steel Frying Pan 28cm, Model HK-FP28, Non-stick Coating, 2,000 PCS",
        },
    },
    {
        "doc_type": "CI",
        "doc_name": "Commercial Invoice CI-2026-018",
        "data": {
            "ci_no": "CI-2026-018",
            "date": "2026-03-20",
            "exporter": "Hansung Kitchenware Co., Ltd.",
            "consignee": "VN Home Supplies Co., Ltd.",
            "description": "Stainless Steel Frying Pan 28cm, Model HK-FP28, Non-stick Coating",
            "quantity": "2,000 PCS",
            "unit_price": "USD 8.50/PC",
            "total_amount": "USD 17,000.00",
            "prepared_copies": "3 originals",
            "status_note": "L/C 번호 기재 완료, 수출자/수입자 정보 일치",
        },
    },
    {
        "doc_type": "PL",
        "doc_name": "Packing List PL-2026-018",
        "data": {
            "packing_list_no": "PL-2026-018",
            "date": "2026-03-20",
            "description": "Stainless Steel Frying Pan 28cm, Model HK-FP28",
            "quantity": "2,000 PCS",
            "gross_weight": "2,000 KG",
            "net_weight": "1,800 KG",
            "measurement": "3.50 CBM",
            "packing": "100 PCS/CTN x 20 CTNS",
            "prepared_copies": "3 copies",
            "status_note": "수량, 중량 CI와 일치",
        },
    },
    {
        "doc_type": "BL",
        "doc_name": "Bill of Lading BSPUS260401",
        "data": {
            "bl_no": "BSPUS260401",
            "shipper": "Hansung Kitchenware Co., Ltd.",
            "consignee": "To order of Vietcombank",
            "notify_party": "VN Home Supplies Co., Ltd.",
            "port_of_loading": "Busan, Korea",
            "port_of_discharge": "Ho Chi Minh City, Vietnam",
            "on_board_date": "2026-04-01",
            "description": "Stainless Steel Frying Pan 28cm, 20 CTNS",
            "gross_weight": "2,000 KG",
            "measurement": "3.50 CBM",
            "freight": "Freight Prepaid",
            "bl_type": "Clean On Board",
            "originals": "3/3 Full Set",
            "status_note": "Clean On Board, Freight Prepaid, 3/3 Full Set 발행 완료",
        },
    },
    {
        "doc_type": "CO",
        "doc_name": "Certificate of Origin (AK Form) AK-2026-0312",
        "data": {
            "certificate_no": "AK-2026-0312",
            "form_type": "AK Form (한-아세안 FTA)",
            "issuing_body": "Korea Chamber of Commerce and Industry",
            "exporter": "Hansung Kitchenware Co., Ltd.",
            "consignee": "VN Home Supplies Co., Ltd.",
            "origin": "Republic of Korea",
            "description": "Stainless Steel Frying Pan 28cm, HS 7323.93",
            "status_note": "대한상공회의소 발급, AK Form 확인",
        },
    },
    {
        "doc_type": "INSURANCE",
        "doc_name": "Insurance Certificate INS-2026-0045",
        "data": {
            "policy_no": "INS-2026-0045",
            "insured": "Hansung Kitchenware Co., Ltd.",
            "coverage": "Institute Cargo Clauses (A), War Clauses, Strikes Clauses",
            "insured_amount": "USD 18,700.00 (CIF 110%)",
            "voyage": "Busan, Korea to Ho Chi Minh City, Vietnam",
            "status_note": "CIF 가격의 110% 부보, ICC(A) + 전쟁 + 파업 약관 포함",
        },
    },
]

_NCS_ANSWER_KEYS = {
    "lc_no": "LC-VN-2026-0045",
    "checklist_items": (
        "1. Commercial Invoice 3 originals\n"
        "2. Packing List 3 copies\n"
        "3. Bill of Lading 3/3 full set\n"
        "4. Certificate of Origin (AK Form)\n"
        "5. Insurance Certificate"
    ),
    "ci_attached": "확인완료",
    "pl_attached": "확인완료",
    "bl_attached": "확인완료",
    "co_attached": "확인완료",
    "insurance_attached": "확인완료",
    "other_docs": "",
    "discrepancy_count": "0",
    "discrepancy_details": "",
}

_NCS_TASK_DATA = {
    "buyer_company": "VN Home Supplies Co., Ltd.",
    "buyer_country": "Vietnam",
    "seller_company": "Hansung Kitchenware Co., Ltd.",
    "product_name": "스테인리스 프라이팬 28cm (HK-FP28)",
    "product_name_en": "Stainless Steel Frying Pan 28cm, Model HK-FP28",
    "payment_terms": "L/C at sight",
    "incoterms": "CIF",
    "lc_issuing_bank": "Vietcombank",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "서류세트 확인 잘 했어요. 전부 L/C 조건에 맞네요. 이대로 네고 은행에 제출하면 돼요.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "대부분 괜찮은데, 서류 상태 확인이 좀 부정확한 부분이 있어요. L/C 46A 조항이랑 한 번 더 대조해보세요.",
    },
    "major_error": {
        "from": "김과장",
        "text": "서류 확인에 문제가 있어요. 이대로 은행에 제출하면 Discrepancy로 네고 거절당해요. L/C 요구 서류를 처음부터 다시 확인해주세요.",
    },
}


# ── 대기업 시나리오: 중국 은행 L/C, 반도체 / 더 엄격한 서류 요건 ──

_LARGE_REF_DOCS = [
    {
        "doc_type": "LC",
        "doc_name": "L/C No. BOCHK/2026/LC/001589 (Bank of China HK)",
        "data": {
            "lc_no": "BOCHK/2026/LC/001589",
            "issuing_bank": "Bank of China (Hong Kong) Limited",
            "advising_bank": "KEB Hana Bank, Seoul",
            "beneficiary": "KoreSemi Inc.",
            "applicant": "Shanghai Digital Technology Co., Ltd.",
            "amount": "USD 450,000.00",
            "latest_shipment_date": "2026-04-30",
            "expiry_date": "2026-05-30",
            "port_of_loading": "Busan, Korea",
            "port_of_discharge": "Shanghai, China",
            "incoterms": "CIF Shanghai",
            "documents_required": (
                "1. Signed Commercial Invoice in 3 originals and 2 copies, indicating L/C number and contract number\n"
                "2. Packing List in 3 copies showing net weight, gross weight and measurement\n"
                "3. Full set of clean on board ocean Bill of Lading (3/3) made out to order of Bank of China "
                "(Hong Kong) Limited, marked 'Freight Prepaid', notify applicant\n"
                "4. Certificate of Origin issued by competent authority\n"
                "5. Insurance Certificate/Policy in duplicate for 110% of CIF value covering Institute Cargo "
                "Clauses (A), Institute War Clauses, Institute Strikes Clauses\n"
                "6. Beneficiary's Certificate certifying that one set of non-negotiable documents has been "
                "sent to applicant within 3 days after shipment\n"
                "7. Inspection Certificate issued by SGS or equivalent independent inspection agency"
            ),
            "goods_description": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800, RoHS Compliant, 10,000 PCS",
            "additional_conditions": (
                "All documents must indicate L/C number and contract number FA-2026-CN-005. "
                "Late shipment and late presentation acceptable."
            ),
        },
    },
    {
        "doc_type": "CI",
        "doc_name": "Commercial Invoice CI-2026-042",
        "data": {
            "ci_no": "CI-2026-042",
            "date": "2026-04-10",
            "exporter": "KoreSemi Inc.",
            "consignee": "Shanghai Digital Technology Co., Ltd.",
            "lc_no": "BOCHK/2026/LC/001589",
            "contract_no": "FA-2026-CN-005",
            "description": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800, RoHS Compliant",
            "quantity": "10,000 PCS",
            "unit_price": "USD 45.00/PC",
            "total_amount": "USD 450,000.00",
            "prepared_copies": "3 originals + 2 copies",
            "status_note": "L/C 번호, 계약 번호 기재 완료",
        },
    },
    {
        "doc_type": "PL",
        "doc_name": "Packing List PL-2026-042",
        "data": {
            "packing_list_no": "PL-2026-042",
            "date": "2026-04-10",
            "description": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800",
            "quantity": "10,000 PCS",
            "net_weight": "400 KG",
            "gross_weight": "500 KG",
            "measurement": "2.00 CBM",
            "packing": "100 PCS/BOX x 100 BOXES",
            "prepared_copies": "3 copies",
            "status_note": "Net/Gross Weight, Measurement 기재 완료",
        },
    },
    {
        "doc_type": "BL",
        "doc_name": "Bill of Lading BSSHG260415",
        "data": {
            "bl_no": "BSSHG260415",
            "shipper": "KoreSemi Inc.",
            "consignee": "To order of Bank of China (Hong Kong) Limited",
            "notify_party": "Shanghai Digital Technology Co., Ltd.",
            "port_of_loading": "Busan, Korea",
            "port_of_discharge": "Shanghai, China",
            "on_board_date": "2026-04-15",
            "description": "DDR5 SDRAM Module 16GB, 100 BOXES",
            "gross_weight": "500 KG",
            "measurement": "2.00 CBM",
            "freight": "Freight Prepaid",
            "bl_type": "Clean On Board",
            "originals": "3/3 Full Set",
            "status_note": "Clean On Board, Freight Prepaid, 3/3 Full Set",
        },
    },
    {
        "doc_type": "CO",
        "doc_name": "Certificate of Origin CO-2026-0589",
        "data": {
            "certificate_no": "CO-2026-0589",
            "form_type": "일반 C/O (Non-Preferential)",
            "issuing_body": "Korea Chamber of Commerce and Industry",
            "exporter": "KoreSemi Inc.",
            "consignee": "Shanghai Digital Technology Co., Ltd.",
            "origin": "Republic of Korea",
            "description": "DDR5 SDRAM Module 16GB, HS 8542.32",
            "status_note": "대한상공회의소 발급, 일반 C/O",
        },
    },
    {
        "doc_type": "INSURANCE",
        "doc_name": "Insurance Certificate INS-2026-1589",
        "data": {
            "policy_no": "INS-2026-1589",
            "insured": "KoreSemi Inc.",
            "coverage": "Institute Cargo Clauses (A), War Clauses, Strikes Clauses",
            "insured_amount": "USD 495,000.00 (CIF 110%)",
            "voyage": "Busan, Korea to Shanghai, China",
            "copies": "In duplicate",
            "status_note": "CIF 110% 부보, ICC(A)+전쟁+파업, 2통 발행",
        },
    },
    {
        "doc_type": "INSPECTION",
        "doc_name": "SGS Inspection Certificate SGS-KR-2026-04521",
        "data": {
            "certificate_no": "SGS-KR-2026-04521",
            "inspection_agency": "SGS Korea Co., Ltd.",
            "inspection_date": "2026-04-08",
            "result": "PASSED — All items conform to specifications",
            "status_note": "SGS 검사 통과, 선적 전 검사 완료",
        },
    },
]

_LARGE_ANSWER_KEYS = {
    "lc_no": "BOCHK/2026/LC/001589",
    "checklist_items": (
        "1. Commercial Invoice 3 originals + 2 copies\n"
        "2. Packing List 3 copies\n"
        "3. Bill of Lading 3/3 full set\n"
        "4. Certificate of Origin\n"
        "5. Insurance Certificate in duplicate\n"
        "6. Beneficiary's Certificate\n"
        "7. Inspection Certificate (SGS)"
    ),
    "ci_attached": "확인완료",
    "pl_attached": "확인완료",
    "bl_attached": "확인완료",
    "co_attached": "확인완료",
    "insurance_attached": "확인완료",
    "other_docs": "Beneficiary's Certificate, Inspection Certificate (SGS)",
    "discrepancy_count": "0",
    "discrepancy_details": "",
}

_LARGE_TASK_DATA = {
    "buyer_company": "Shanghai Digital Technology Co., Ltd.",
    "buyer_country": "China",
    "seller_company": "KoreSemi Inc.",
    "product_name": "DDR5 SDRAM 모듈 16GB (KS-D5-16G-4800)",
    "product_name_en": "DDR5 SDRAM Module 16GB, Model KS-D5-16G-4800",
    "payment_terms": "L/C at sight",
    "incoterms": "CIF",
    "lc_issuing_bank": "Bank of China (Hong Kong) Limited",
    "advising_bank": "KEB Hana Bank",
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "서류세트 검토 결과 이상 없네요. L/C 조건 모두 충족합니다. 네고 서류로 제출 진행하세요.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "서류 상태 일부 확인이 덜 된 것 같아요. L/C 46A 조항 다시 한번 꼼꼼히 대조해보세요. 은행 제출 전에 정확해야 합니다.",
    },
    "major_error": {
        "from": "이차장",
        "text": "서류세트에 누락이나 불일치가 있어요. 이 상태로 은행에 제출하면 Discrepancy 발생합니다. 대금 회수가 지연될 수 있으니 반드시 수정하세요.",
    },
}


# ── 시나리오 정의 ──

DOCSET_SCENARIOS = [
    # NCS / 사원
    {
        "task_id": TASK_ID,
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "서류세트 구성 확인 - NCS/사원",
        "scenario_text": (
            "한성키친웨어 수출팀 신입사원. 김과장이 "
            "'베트남 바이어 건 선적 끝났고 서류도 다 준비됐어요. "
            "은행 네고 전에 L/C에서 요구하는 서류가 전부 맞는지 확인해줄래요? "
            "L/C 46A 조항이랑 실제 서류를 하나씩 대조해보세요. "
            "하자 있으면 은행에서 돈 못 받으니까 꼼꼼하게요.' 라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": None,
        "task_specific_data": _NCS_TASK_DATA,
        "reference_docs": _NCS_REF_DOCS,
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
    },
    # 대기업 / 사원
    {
        "task_id": TASK_ID,
        "tier": "large_corp",
        "career_level": "staff",
        "scenario_name": "서류세트 구성 확인 - 대기업/사원",
        "scenario_text": (
            "코어세미(반도체 제조사) 해외영업팀 신입. 이차장이 "
            "'상해 Digital Technology 건 L/C 네고 서류 준비해야 해. "
            "이번 건 서류 요구사항이 좀 많아. L/C 46A에 7종류 서류가 명시되어 있으니까 "
            "하나씩 다 대조해봐. Beneficiary's Certificate랑 SGS 검사 성적서도 있는지 확인하고. "
            "Bank of China L/C라 하자 처리가 까다롭거든. 빠짐없이 체크해줘.' 라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "반도체",
        "task_specific_data": _LARGE_TASK_DATA,
        "reference_docs": _LARGE_REF_DOCS,
        "answer_keys": _LARGE_ANSWER_KEYS,
        "events": [],
        "feedbacks": _LARGE_FEEDBACKS,
    },
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 DOC_SET_001 관련 데이터 삭제 (task_results FK 먼저) ──
        existing_ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == TASK_ID)
        )).scalars().all()
        if existing_ids:
            await db.execute(
                delete(TaskResult).where(TaskResult.scenario_id.in_(existing_ids))
            )
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()
        print("기존 DOC_SET_001 시나리오/가이드/매핑 삭제 완료")

        # ── 2. 가이드 텍스트 삽입 ──
        for gt in DOCSET_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        await db.flush()
        print(f"TaskGuideTexts: {len(DOCSET_GUIDE_TEXTS)}개 추가 (10필드 x 3레벨)")

        # ── 3. 필드 매핑 삽입 ──
        for fm in DOCSET_FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        await db.flush()
        print(f"TaskFieldMappings: {len(DOCSET_FIELD_MAPPINGS)}개 추가")

        # ── 4. 시나리오 삽입 ──
        for s_data in DOCSET_SCENARIOS:
            db.add(Scenario(**s_data))
        await db.flush()
        print(f"Scenarios: {len(DOCSET_SCENARIOS)}개 추가 (NCS/사원, 대기업/사원)")

        await db.commit()

        # ── 5. 요약 ──
        print(f"\nDOC_SET_001 서류세트 구성 시딩 완료!")
        print(f"   TaskGuideTexts: {len(DOCSET_GUIDE_TEXTS)}개")
        print(f"   TaskFieldMappings: {len(DOCSET_FIELD_MAPPINGS)}개")
        print(f"   Scenarios: {len(DOCSET_SCENARIOS)}개")
        print(f"\n시나리오 목록:")
        for s in DOCSET_SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
