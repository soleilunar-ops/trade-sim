"""Phase 3 시드 스크립트: 수출 체인2+3 task_fields + task_data_flows + task_layouts.

실행: docker-compose exec backend python -m scripts.seed_phase3
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.task_field import TaskField
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_guide_text import TaskGuideText
from app.models.task_data_flow import TaskDataFlow
from app.models.task_layout import TaskLayout


# ============================================================
# CI_001: Commercial Invoice — 15 필드
# ============================================================
CI_FIELDS = [
    # Section: header (서류 정보)
    {
        "task_id": "CI_001", "field_key": "invoice_no", "field_label": "Invoice No.",
        "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True,
        "section": "header", "placeholder": "CI-2026-001",
        "help_text": "회사 인보이스 채번 규칙에 따라 작성",
        "validation_rule": {"pattern": "^[A-Z]{2,3}-\\d{4}-\\d{3,4}$"},
    },
    {
        "task_id": "CI_001", "field_key": "invoice_date", "field_label": "Invoice Date",
        "field_type": "date", "field_order": 2, "is_required": True, "is_critical": False,
        "section": "header", "placeholder": "2026-03-15",
    },
    # Section: parties (당사자 정보)
    {
        "task_id": "CI_001", "field_key": "exporter_name", "field_label": "Seller/Exporter",
        "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True,
        "section": "parties", "placeholder": "Korea Trading Co., Ltd.",
        "help_text": "수출자의 정식 영문 상호 (사업자등록증 기준)",
    },
    {
        "task_id": "CI_001", "field_key": "exporter_address", "field_label": "Exporter Address",
        "field_type": "textarea", "field_order": 4, "is_required": True, "is_critical": False,
        "section": "parties", "placeholder": "123 Gangnam-daero, Seocho-gu, Seoul 06621, Korea",
    },
    {
        "task_id": "CI_001", "field_key": "consignee_name", "field_label": "Buyer/Consignee",
        "field_type": "text", "field_order": 5, "is_required": True, "is_critical": True,
        "section": "parties", "placeholder": "ABC Trading Co., Ltd.",
        "help_text": "수입자(수하인)의 정식 영문 상호. L/C 건은 L/C 기재 상호와 정확히 일치",
    },
    {
        "task_id": "CI_001", "field_key": "consignee_address", "field_label": "Consignee Address",
        "field_type": "textarea", "field_order": 6, "is_required": True, "is_critical": False,
        "section": "parties", "placeholder": "456 Main Street, Ho Chi Minh City, Vietnam",
    },
    # Section: terms (거래 조건)
    {
        "task_id": "CI_001", "field_key": "lc_no", "field_label": "L/C or Contract No.",
        "field_type": "text", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "terms", "placeholder": "LC-2026-VN-001 or PO-2026-001",
        "help_text": "L/C 건은 L/C 번호, T/T 건은 계약서/PO 번호",
    },
    {
        "task_id": "CI_001", "field_key": "payment_terms", "field_label": "Terms of Payment",
        "field_type": "select", "field_order": 8, "is_required": True, "is_critical": False,
        "section": "terms",
        "options": {"choices": ["T/T in advance", "T/T after shipment", "L/C at sight", "L/C usance 30 days", "L/C usance 60 days", "L/C usance 90 days", "D/P at sight", "D/A 30 days", "D/A 60 days"]},
    },
    {
        "task_id": "CI_001", "field_key": "incoterms", "field_label": "Incoterms",
        "field_type": "select", "field_order": 9, "is_required": True, "is_critical": True,
        "section": "terms",
        "options": {"choices": ["FOB", "CIF", "CFR", "EXW", "FCA", "CIP", "CPT", "DAP", "DPU", "DDP"]},
        "help_text": "매매계약서/PI에 명시된 인코텀즈와 일치해야 함",
    },
    {
        "task_id": "CI_001", "field_key": "country_of_origin", "field_label": "Country of Origin",
        "field_type": "text", "field_order": 10, "is_required": True, "is_critical": False,
        "section": "terms", "placeholder": "Republic of Korea",
    },
    # Section: goods (상품 명세)
    {
        "task_id": "CI_001", "field_key": "description", "field_label": "Description of Goods",
        "field_type": "text", "field_order": 11, "is_required": True, "is_critical": False,
        "section": "goods", "placeholder": "Laptop Computer (Model: ABC-1500)",
        "help_text": "품명, 모델번호, 규격 등을 영문으로 구체적 기재",
    },
    {
        "task_id": "CI_001", "field_key": "hs_code", "field_label": "HS Code",
        "field_type": "text", "field_order": 12, "is_required": True, "is_critical": True,
        "section": "goods", "placeholder": "8471.30.1000",
        "help_text": "10자리 HS코드. 관세청 품목분류표 확인 필수",
        "validation_rule": {"pattern": "^\\d{4}\\.?\\d{2}\\.?\\d{4}$"},
    },
    {
        "task_id": "CI_001", "field_key": "quantity", "field_label": "Quantity",
        "field_type": "number", "field_order": 13, "is_required": True, "is_critical": True,
        "section": "goods", "placeholder": "500",
        "validation_rule": {"min": 1},
    },
    {
        "task_id": "CI_001", "field_key": "unit_price", "field_label": "Unit Price (USD)",
        "field_type": "number", "field_order": 14, "is_required": True, "is_critical": True,
        "section": "goods", "placeholder": "100.00",
        "validation_rule": {"min": 0.01},
    },
    {
        "task_id": "CI_001", "field_key": "total_amount", "field_label": "Total Amount (USD)",
        "field_type": "calculated", "field_order": 15, "is_required": True, "is_critical": True,
        "section": "goods",
        "calculation": "quantity * unit_price",
        "help_text": "Quantity × Unit Price 자동 계산",
    },
]

# ============================================================
# PL_001: Packing List — 12 필드
# ============================================================
PL_FIELDS = [
    {"task_id": "PL_001", "field_key": "pl_no", "field_label": "Packing List No.", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": False, "section": "header", "placeholder": "PL-2026-001"},
    {"task_id": "PL_001", "field_key": "pl_date", "field_label": "Date", "field_type": "date", "field_order": 2, "is_required": True, "is_critical": False, "section": "header"},
    {"task_id": "PL_001", "field_key": "exporter_name", "field_label": "Seller/Exporter", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "PL_001", "field_key": "consignee_name", "field_label": "Buyer/Consignee", "field_type": "text", "field_order": 4, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "PL_001", "field_key": "invoice_no", "field_label": "Invoice No. (참조)", "field_type": "text", "field_order": 5, "is_required": True, "is_critical": False, "section": "header", "help_text": "대응하는 CI의 Invoice No.와 일치"},
    {"task_id": "PL_001", "field_key": "description", "field_label": "Description of Goods", "field_type": "text", "field_order": 6, "is_required": True, "is_critical": False, "section": "goods"},
    {"task_id": "PL_001", "field_key": "quantity", "field_label": "Quantity", "field_type": "number", "field_order": 7, "is_required": True, "is_critical": True, "section": "goods", "validation_rule": {"min": 1}},
    {"task_id": "PL_001", "field_key": "package_type", "field_label": "Packing Type", "field_type": "select", "field_order": 8, "is_required": True, "is_critical": False, "section": "goods", "options": {"choices": ["Carton", "Pallet", "Crate", "Drum", "Bag", "Bundle"]}},
    {"task_id": "PL_001", "field_key": "total_packages", "field_label": "Total Packages", "field_type": "number", "field_order": 9, "is_required": True, "is_critical": False, "section": "goods", "validation_rule": {"min": 1}},
    {"task_id": "PL_001", "field_key": "net_weight_kg", "field_label": "Net Weight (KG)", "field_type": "number", "field_order": 10, "is_required": True, "is_critical": True, "section": "weight", "validation_rule": {"min": 0.01}},
    {"task_id": "PL_001", "field_key": "gross_weight_kg", "field_label": "Gross Weight (KG)", "field_type": "number", "field_order": 11, "is_required": True, "is_critical": True, "section": "weight", "validation_rule": {"min": 0.01}, "help_text": "Net Weight + 포장재 중량"},
    {"task_id": "PL_001", "field_key": "shipping_marks", "field_label": "Shipping Marks (화인)", "field_type": "text", "field_order": 12, "is_required": False, "is_critical": False, "section": "goods", "placeholder": "N/M or as per contract", "help_text": "포장 외부 식별 마크. CI·BL과 일치해야 함"},
    {"task_id": "PL_001", "field_key": "measurement_cbm", "field_label": "Measurement (CBM)", "field_type": "number", "field_order": 13, "is_required": True, "is_critical": False, "section": "weight", "validation_rule": {"min": 0.001}},
]

# ============================================================
# SI_001: Shipping Instruction — 14 필드
# ============================================================
SI_FIELDS = [
    {"task_id": "SI_001", "field_key": "shipper_name", "field_label": "Shipper", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "SI_001", "field_key": "shipper_address", "field_label": "Shipper Address", "field_type": "textarea", "field_order": 2, "is_required": True, "is_critical": False, "section": "parties"},
    {"task_id": "SI_001", "field_key": "consignee_name", "field_label": "Consignee", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "SI_001", "field_key": "consignee_address", "field_label": "Consignee Address", "field_type": "textarea", "field_order": 4, "is_required": True, "is_critical": False, "section": "parties"},
    {"task_id": "SI_001", "field_key": "notify_party", "field_label": "Notify Party", "field_type": "text", "field_order": 5, "is_required": True, "is_critical": False, "section": "parties", "help_text": "도착지에서 화물 인수 통보 받을 당사자"},
    {"task_id": "SI_001", "field_key": "port_of_loading", "field_label": "Port of Loading", "field_type": "text", "field_order": 6, "is_required": True, "is_critical": True, "section": "shipping", "placeholder": "Busan, Korea"},
    {"task_id": "SI_001", "field_key": "port_of_discharge", "field_label": "Port of Discharge", "field_type": "text", "field_order": 7, "is_required": True, "is_critical": True, "section": "shipping", "placeholder": "Ho Chi Minh City, Vietnam"},
    {"task_id": "SI_001", "field_key": "vessel_name", "field_label": "Vessel / Voyage", "field_type": "text", "field_order": 8, "is_required": False, "is_critical": False, "section": "shipping", "placeholder": "TBN (To Be Nominated)"},
    {"task_id": "SI_001", "field_key": "sailing_date", "field_label": "Sailing Date", "field_type": "date", "field_order": 9, "is_required": True, "is_critical": False, "section": "shipping"},
    {"task_id": "SI_001", "field_key": "cargo_description", "field_label": "Cargo Description", "field_type": "text", "field_order": 10, "is_required": True, "is_critical": False, "section": "cargo"},
    {"task_id": "SI_001", "field_key": "gross_weight_kg", "field_label": "Gross Weight (KG)", "field_type": "number", "field_order": 11, "is_required": True, "is_critical": False, "section": "cargo"},
    {"task_id": "SI_001", "field_key": "measurement_cbm", "field_label": "Measurement (CBM)", "field_type": "number", "field_order": 12, "is_required": True, "is_critical": False, "section": "cargo"},
    {"task_id": "SI_001", "field_key": "freight_terms", "field_label": "Freight Terms", "field_type": "select", "field_order": 13, "is_required": True, "is_critical": True, "section": "shipping", "options": {"choices": ["Freight Prepaid", "Freight Collect"]}, "help_text": "CIF/CFR = Prepaid, FOB = Collect가 일반적"},
    {"task_id": "SI_001", "field_key": "special_instruction", "field_label": "Special Instruction", "field_type": "textarea", "field_order": 14, "is_required": False, "is_critical": False, "section": "cargo"},
]

# ============================================================
# CLP_001: Container Load Plan — 11 필드
# ============================================================
CLP_FIELDS = [
    {"task_id": "CLP_001", "field_key": "container_no", "field_label": "Container No.", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "container", "placeholder": "ABCU1234567", "validation_rule": {"pattern": "^[A-Z]{4}\\d{7}$"}, "help_text": "알파벳4자+숫자7자 (ISO 6346)"},
    {"task_id": "CLP_001", "field_key": "container_type", "field_label": "Container Type", "field_type": "select", "field_order": 2, "is_required": True, "is_critical": False, "section": "container", "options": {"choices": ["20ft Dry", "40ft Dry", "40ft HC", "20ft Reefer", "40ft Reefer"]}},
    {"task_id": "CLP_001", "field_key": "seal_no", "field_label": "Seal No.", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": False, "section": "container"},
    {"task_id": "CLP_001", "field_key": "description", "field_label": "Description of Goods", "field_type": "text", "field_order": 4, "is_required": True, "is_critical": False, "section": "cargo"},
    {"task_id": "CLP_001", "field_key": "quantity", "field_label": "Quantity", "field_type": "number", "field_order": 5, "is_required": True, "is_critical": False, "section": "cargo"},
    {"task_id": "CLP_001", "field_key": "gross_weight_kg", "field_label": "Gross Weight (KG)", "field_type": "number", "field_order": 6, "is_required": True, "is_critical": True, "section": "cargo"},
    {"task_id": "CLP_001", "field_key": "measurement_cbm", "field_label": "Measurement (CBM)", "field_type": "number", "field_order": 7, "is_required": True, "is_critical": False, "section": "cargo"},
    {"task_id": "CLP_001", "field_key": "max_payload_kg", "field_label": "Max Payload (KG)", "field_type": "number", "field_order": 8, "is_required": True, "is_critical": False, "section": "calc", "help_text": "컨테이너 최대 적재중량"},
    {"task_id": "CLP_001", "field_key": "max_cbm", "field_label": "Max Volume (CBM)", "field_type": "number", "field_order": 9, "is_required": True, "is_critical": False, "section": "calc"},
    {"task_id": "CLP_001", "field_key": "loading_rate_weight", "field_label": "적재율 (중량%)", "field_type": "calculated", "field_order": 10, "is_required": True, "is_critical": False, "section": "calc", "calculation": "gross_weight_kg / max_payload_kg * 100"},
    {"task_id": "CLP_001", "field_key": "loading_rate_volume", "field_label": "적재율 (용적%)", "field_type": "calculated", "field_order": 11, "is_required": True, "is_critical": False, "section": "calc", "calculation": "measurement_cbm / max_cbm * 100"},
]

# ============================================================
# BL_001: B/L Draft 확인 — ComparePanel용 15 필드
# ============================================================
BL_FIELDS = [
    {"task_id": "BL_001", "field_key": "bl_no", "field_label": "B/L No.", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": False, "section": "header"},
    {"task_id": "BL_001", "field_key": "shipper", "field_label": "Shipper", "field_type": "text", "field_order": 2, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "BL_001", "field_key": "consignee", "field_label": "Consignee", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "BL_001", "field_key": "notify_party", "field_label": "Notify Party", "field_type": "text", "field_order": 4, "is_required": True, "is_critical": False, "section": "parties"},
    {"task_id": "BL_001", "field_key": "vessel_name", "field_label": "Ocean Vessel", "field_type": "text", "field_order": 5, "is_required": True, "is_critical": False, "section": "shipping"},
    {"task_id": "BL_001", "field_key": "voyage_no", "field_label": "Voyage No.", "field_type": "text", "field_order": 6, "is_required": True, "is_critical": False, "section": "shipping"},
    {"task_id": "BL_001", "field_key": "port_of_loading", "field_label": "Port of Loading", "field_type": "text", "field_order": 7, "is_required": True, "is_critical": True, "section": "shipping"},
    {"task_id": "BL_001", "field_key": "port_of_discharge", "field_label": "Port of Discharge", "field_type": "text", "field_order": 8, "is_required": True, "is_critical": True, "section": "shipping"},
    {"task_id": "BL_001", "field_key": "description", "field_label": "Description of Goods", "field_type": "text", "field_order": 9, "is_required": True, "is_critical": False, "section": "cargo"},
    {"task_id": "BL_001", "field_key": "hs_code", "field_label": "HS Code", "field_type": "text", "field_order": 10, "is_required": True, "is_critical": True, "section": "cargo"},
    {"task_id": "BL_001", "field_key": "quantity", "field_label": "Quantity", "field_type": "number", "field_order": 11, "is_required": True, "is_critical": True, "section": "cargo"},
    {"task_id": "BL_001", "field_key": "gross_weight_kg", "field_label": "Gross Weight (KG)", "field_type": "number", "field_order": 12, "is_required": True, "is_critical": False, "section": "cargo"},
    {"task_id": "BL_001", "field_key": "measurement_cbm", "field_label": "Measurement (CBM)", "field_type": "number", "field_order": 13, "is_required": True, "is_critical": False, "section": "cargo"},
    {"task_id": "BL_001", "field_key": "freight_terms", "field_label": "Freight (Prepaid/Collect)", "field_type": "select", "field_order": 14, "is_required": True, "is_critical": True, "section": "shipping", "options": {"choices": ["Freight Prepaid", "Freight Collect"]}},
    {"task_id": "BL_001", "field_key": "date_of_issue", "field_label": "Date of Issue", "field_type": "date", "field_order": 15, "is_required": True, "is_critical": False, "section": "header"},
]

# ============================================================
# SHIP_NOTICE_001: 선적통지 — EmailEditorPanel용 7 필드
# ============================================================
SHIP_NOTICE_FIELDS = [
    {"task_id": "SHIP_NOTICE_001", "field_key": "bl_no", "field_label": "B/L No.", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": False, "section": "shipping"},
    {"task_id": "SHIP_NOTICE_001", "field_key": "vessel_name", "field_label": "Vessel", "field_type": "text", "field_order": 2, "is_required": True, "is_critical": False, "section": "shipping"},
    {"task_id": "SHIP_NOTICE_001", "field_key": "sailing_date", "field_label": "Sailing Date", "field_type": "date", "field_order": 3, "is_required": True, "is_critical": False, "section": "shipping"},
    {"task_id": "SHIP_NOTICE_001", "field_key": "eta", "field_label": "ETA", "field_type": "date", "field_order": 4, "is_required": True, "is_critical": False, "section": "shipping"},
    {"task_id": "SHIP_NOTICE_001", "field_key": "description", "field_label": "Goods Description", "field_type": "text", "field_order": 5, "is_required": True, "is_critical": False, "section": "cargo"},
    {"task_id": "SHIP_NOTICE_001", "field_key": "quantity", "field_label": "Quantity", "field_type": "number", "field_order": 6, "is_required": True, "is_critical": False, "section": "cargo"},
    {"task_id": "SHIP_NOTICE_001", "field_key": "total_amount", "field_label": "Invoice Amount (USD)", "field_type": "number", "field_order": 7, "is_required": True, "is_critical": False, "section": "cargo"},
]

# ============================================================
# HS_001: HS코드 확인 — 7 필드
# ============================================================
HS_FIELDS = [
    {"task_id": "HS_001", "field_key": "product_name", "field_label": "품명 (국문)", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": False, "section": "product", "placeholder": "노트북 컴퓨터"},
    {"task_id": "HS_001", "field_key": "product_name_en", "field_label": "품명 (영문)", "field_type": "text", "field_order": 2, "is_required": True, "is_critical": False, "section": "product", "placeholder": "Laptop Computer"},
    {"task_id": "HS_001", "field_key": "material", "field_label": "재질/성분", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": False, "section": "product"},
    {"task_id": "HS_001", "field_key": "usage", "field_label": "용도", "field_type": "text", "field_order": 4, "is_required": True, "is_critical": False, "section": "product"},
    {"task_id": "HS_001", "field_key": "hs_code_10", "field_label": "HS코드 (10자리)", "field_type": "text", "field_order": 5, "is_required": True, "is_critical": True, "section": "classification", "validation_rule": {"pattern": "^\\d{4}\\.?\\d{2}\\.?\\d{4}$"}},
    {"task_id": "HS_001", "field_key": "tariff_rate", "field_label": "관세율 (%)", "field_type": "number", "field_order": 6, "is_required": True, "is_critical": False, "section": "classification"},
    {"task_id": "HS_001", "field_key": "unit", "field_label": "단위", "field_type": "text", "field_order": 7, "is_required": True, "is_critical": False, "section": "classification", "placeholder": "EA, KG, SET"},
]

# ============================================================
# EX_REQ_001: 수출요건 확인 — 6 필드
# ============================================================
EX_REQ_FIELDS = [
    {"task_id": "EX_REQ_001", "field_key": "hs_code", "field_label": "HS코드", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "basic"},
    {"task_id": "EX_REQ_001", "field_key": "requirement_type", "field_label": "요건 유형", "field_type": "select", "field_order": 2, "is_required": True, "is_critical": False, "section": "requirement", "options": {"choices": ["해당없음", "전략물자", "식품위생", "약사법", "화학물질", "동식물검역", "방사능", "기타"]}},
    {"task_id": "EX_REQ_001", "field_key": "requirement_agency", "field_label": "관할 기관", "field_type": "text", "field_order": 3, "is_required": False, "is_critical": False, "section": "requirement", "placeholder": "산업통상자원부, 식약처 등"},
    {"task_id": "EX_REQ_001", "field_key": "approval_status", "field_label": "승인 상태", "field_type": "select", "field_order": 4, "is_required": True, "is_critical": False, "section": "requirement", "options": {"choices": ["해당없음", "승인필요", "승인완료", "면제"]}},
    {"task_id": "EX_REQ_001", "field_key": "strategic_goods", "field_label": "전략물자 해당 여부", "field_type": "select", "field_order": 5, "is_required": True, "is_critical": True, "section": "strategic", "options": {"choices": ["비해당", "해당 (허가필요)", "자가판정 완료"]}, "help_text": "전략물자는 산업통상자원부 수출허가 필요"},
    {"task_id": "EX_REQ_001", "field_key": "approval_doc_no", "field_label": "승인서 번호", "field_type": "text", "field_order": 6, "is_required": False, "is_critical": False, "section": "requirement"},
]

# ============================================================
# EX_DEC_001: 수출신고서 — 21 필드
# ============================================================
EX_DEC_FIELDS = [
    {"task_id": "EX_DEC_001", "field_key": "declaration_no", "field_label": "신고번호", "field_type": "text", "field_order": 1, "is_required": False, "is_critical": False, "section": "header", "help_text": "세관에서 자동 부여 (작성 시 빈칸)"},
    {"task_id": "EX_DEC_001", "field_key": "exporter_name", "field_label": "수출자 상호", "field_type": "text", "field_order": 2, "is_required": True, "is_critical": True, "section": "exporter"},
    {"task_id": "EX_DEC_001", "field_key": "exporter_customs_no", "field_label": "통관고유부호", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True, "section": "exporter", "validation_rule": {"pattern": "^[A-Z0-9]{15}$"}, "help_text": "관세청 15자리 통관고유부호"},
    {"task_id": "EX_DEC_001", "field_key": "exporter_address", "field_label": "수출자 주소", "field_type": "textarea", "field_order": 4, "is_required": True, "is_critical": False, "section": "exporter"},
    {"task_id": "EX_DEC_001", "field_key": "consignee_name", "field_label": "해외거래처 상호", "field_type": "text", "field_order": 5, "is_required": True, "is_critical": True, "section": "consignee"},
    {"task_id": "EX_DEC_001", "field_key": "destination_country", "field_label": "목적국", "field_type": "text", "field_order": 6, "is_required": True, "is_critical": True, "section": "consignee", "placeholder": "VN (베트남)"},
    {"task_id": "EX_DEC_001", "field_key": "loading_port", "field_label": "선(기)적항", "field_type": "text", "field_order": 7, "is_required": True, "is_critical": False, "section": "shipping", "placeholder": "KRPUS (부산항)"},
    {"task_id": "EX_DEC_001", "field_key": "discharge_port", "field_label": "양륙항", "field_type": "text", "field_order": 8, "is_required": True, "is_critical": False, "section": "shipping", "placeholder": "VNSGN (호치민)"},
    {"task_id": "EX_DEC_001", "field_key": "hs_code", "field_label": "HS부호 (10자리)", "field_type": "text", "field_order": 9, "is_required": True, "is_critical": True, "section": "goods", "validation_rule": {"pattern": "^\\d{10}$"}},
    {"task_id": "EX_DEC_001", "field_key": "item_name", "field_label": "품명", "field_type": "text", "field_order": 10, "is_required": True, "is_critical": False, "section": "goods"},
    {"task_id": "EX_DEC_001", "field_key": "item_spec", "field_label": "규격", "field_type": "text", "field_order": 11, "is_required": True, "is_critical": False, "section": "goods"},
    {"task_id": "EX_DEC_001", "field_key": "quantity", "field_label": "수량", "field_type": "number", "field_order": 12, "is_required": True, "is_critical": True, "section": "goods", "validation_rule": {"min": 1}},
    {"task_id": "EX_DEC_001", "field_key": "unit", "field_label": "단위", "field_type": "text", "field_order": 13, "is_required": True, "is_critical": False, "section": "goods", "placeholder": "EA, KG, SET"},
    {"task_id": "EX_DEC_001", "field_key": "unit_price_usd", "field_label": "단가 (USD)", "field_type": "number", "field_order": 14, "is_required": True, "is_critical": False, "section": "price"},
    {"task_id": "EX_DEC_001", "field_key": "total_fob_usd", "field_label": "FOB 금액 (USD)", "field_type": "number", "field_order": 15, "is_required": True, "is_critical": True, "section": "price"},
    {"task_id": "EX_DEC_001", "field_key": "exchange_rate", "field_label": "환율", "field_type": "number", "field_order": 16, "is_required": True, "is_critical": True, "section": "price", "help_text": "관세청 고시 환율 (주간 적용)"},
    {"task_id": "EX_DEC_001", "field_key": "total_fob_krw", "field_label": "FOB 금액 (원화)", "field_type": "calculated", "field_order": 17, "is_required": True, "is_critical": True, "section": "price", "calculation": "Math.floor(total_fob_usd * exchange_rate)", "help_text": "원 단위 절사"},
    {"task_id": "EX_DEC_001", "field_key": "incoterms", "field_label": "인코텀즈", "field_type": "select", "field_order": 18, "is_required": True, "is_critical": False, "section": "terms", "options": {"choices": ["FOB", "CIF", "CFR", "EXW", "FCA", "CIP", "CPT", "DAP", "DPU", "DDP"]}},
    {"task_id": "EX_DEC_001", "field_key": "payment_method", "field_label": "결제방법", "field_type": "select", "field_order": 19, "is_required": True, "is_critical": False, "section": "terms", "options": {"choices": ["T/T", "L/C", "D/P", "D/A", "기타"]}},
    {"task_id": "EX_DEC_001", "field_key": "gross_weight_kg", "field_label": "총중량 (KG)", "field_type": "number", "field_order": 20, "is_required": True, "is_critical": False, "section": "goods"},
    {"task_id": "EX_DEC_001", "field_key": "packing_type", "field_label": "포장종류", "field_type": "select", "field_order": 21, "is_required": True, "is_critical": False, "section": "goods", "options": {"choices": ["CT (Carton)", "PL (Pallet)", "CR (Crate)", "DR (Drum)", "BG (Bag)", "BL (Bale)"]}},
]

ALL_FIELDS = CI_FIELDS + PL_FIELDS + SI_FIELDS + CLP_FIELDS + BL_FIELDS + SHIP_NOTICE_FIELDS + HS_FIELDS + EX_REQ_FIELDS + EX_DEC_FIELDS

# ============================================================
# task_data_flows: 수출 체인2+3 데이터 흐름
# ============================================================
DATA_FLOWS = [
    # 수출 체인2 내부
    {"from_task_id": "CI_001", "to_task_id": "PL_001", "mapping_type": "reference", "description": "CI 기본 정보를 PL 작성 시 참조",
     "field_mappings": {"ci.exporter_name": "pl.exporter_name", "ci.consignee_name": "pl.consignee_name", "ci.invoice_no": "pl.invoice_no", "ci.description": "pl.description", "ci.quantity": "pl.quantity"}},

    {"from_task_id": "CI_001", "to_task_id": "SI_001", "mapping_type": "reference", "description": "CI 당사자/상품 정보를 SI 작성 시 참조",
     "field_mappings": {"ci.exporter_name": "si.shipper_name", "ci.exporter_address": "si.shipper_address", "ci.consignee_name": "si.consignee_name", "ci.consignee_address": "si.consignee_address", "ci.description": "si.cargo_description"}},

    {"from_task_id": "SI_001", "to_task_id": "CLP_001", "mapping_type": "reference", "description": "SI 화물 정보를 CLP 작성 시 참조",
     "field_mappings": {"si.cargo_description": "clp.description", "si.gross_weight_kg": "clp.gross_weight_kg", "si.measurement_cbm": "clp.measurement_cbm"}},

    {"from_task_id": "CI_001", "to_task_id": "BL_001", "mapping_type": "compare", "description": "CI 내용과 B/L Draft 대조 (오류 찾기)",
     "field_mappings": {"ci.exporter_name": "bl.shipper", "ci.consignee_name": "bl.consignee", "ci.description": "bl.description", "ci.hs_code": "bl.hs_code", "ci.quantity": "bl.quantity", "ci.incoterms": "bl.freight_terms"}},

    {"from_task_id": "PL_001", "to_task_id": "BL_001", "mapping_type": "compare", "description": "PL 중량/용적과 B/L Draft 대조",
     "field_mappings": {"pl.gross_weight_kg": "bl.gross_weight_kg", "pl.measurement_cbm": "bl.measurement_cbm", "pl.quantity": "bl.quantity"}},

    {"from_task_id": "BL_001", "to_task_id": "SHIP_NOTICE_001", "mapping_type": "reference", "description": "B/L 확정 정보로 선적통지 작성",
     "field_mappings": {"bl.bl_no": "ship_notice.bl_no", "bl.vessel_name": "ship_notice.vessel_name", "bl.description": "ship_notice.description", "bl.quantity": "ship_notice.quantity"}},

    # 수출 체인2 → 체인3 (크로스체인)
    {"from_task_id": "CI_001", "to_task_id": "EX_DEC_001", "mapping_type": "auto_fill", "description": "CI 정보를 수출신고서에 자동 입력",
     "field_mappings": {"ci.exporter_name": "export_declaration.exporter_name", "ci.consignee_name": "export_declaration.consignee_name", "ci.hs_code": "export_declaration.hs_code", "ci.description": "export_declaration.item_name", "ci.quantity": "export_declaration.quantity", "ci.unit_price": "export_declaration.unit_price_usd", "ci.total_amount": "export_declaration.total_fob_usd", "ci.incoterms": "export_declaration.incoterms"}},

    {"from_task_id": "HS_001", "to_task_id": "EX_DEC_001", "mapping_type": "auto_fill", "description": "확정된 HS코드를 수출신고서에 반영",
     "field_mappings": {"hs.hs_code_10": "export_declaration.hs_code", "hs.unit": "export_declaration.unit"}},

    {"from_task_id": "PL_001", "to_task_id": "EX_DEC_001", "mapping_type": "reference", "description": "PL 중량 정보를 수출신고서 작성 시 참조",
     "field_mappings": {"pl.gross_weight_kg": "export_declaration.gross_weight_kg"}},

    # 수출 체인3 내부
    {"from_task_id": "HS_001", "to_task_id": "EX_REQ_001", "mapping_type": "context", "description": "HS코드 확인 결과가 수출요건 판단의 기초",
     "field_mappings": {"hs.hs_code_10": "ex_req.hs_code"}},

    # 체인1 → 체인2 (PI → CI 참조)
    {"from_task_id": "PI_001", "to_task_id": "CI_001", "mapping_type": "reference", "description": "PI/계약 정보를 CI 작성 시 참조 문서로 제공"},
]

# ============================================================
# task_layouts: 수출 체인2+3 레이아웃 정의
# ============================================================
LAYOUTS = [
    {
        "task_id": "CI_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "DocViewerPanel", "width": "50%"}, "right": {"panel": "FormPanel", "width": "50%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "작성", "panel": "FormPanel"}, {"name": "참조문서", "panel": "DocViewerPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "작성"},
        "panel_config": {},
    },
    {
        "task_id": "PL_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "DocViewerPanel", "width": "50%"}, "right": {"panel": "FormPanel", "width": "50%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "작성", "panel": "FormPanel"}, {"name": "참조문서", "panel": "DocViewerPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "작성"},
        "panel_config": {},
    },
    {
        "task_id": "SI_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "FormPanel", "width": "50%"}, "right": {"panel": "EmailEditorPanel", "width": "50%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "S/I 작성", "panel": "FormPanel"}, {"name": "이메일", "panel": "EmailEditorPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "S/I 작성"},
        "panel_config": {},
    },
    {
        "task_id": "CLP_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "FormPanel", "width": "50%"}, "right": {"panel": "CalcPanel", "width": "50%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "작성", "panel": "FormPanel"}, {"name": "계산", "panel": "CalcPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "작성"},
        "panel_config": {"CalcPanel": {"calc_type": "custom"}},
    },
    {
        "task_id": "BL_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "ComparePanel", "width": "60%"}, "right": {"panel": "EmailEditorPanel", "width": "40%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "대조", "panel": "ComparePanel"}, {"name": "Amendment", "panel": "EmailEditorPanel"}], "default_tab": "대조"},
        "panel_config": {},
    },
    {
        "task_id": "SHIP_NOTICE_001",
        "layout_desktop": {"top": "ScenarioBar", "center": {"panel": "EmailEditorPanel", "width": "100%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "이메일", "panel": "EmailEditorPanel"}], "default_tab": "이메일"},
        "panel_config": {},
    },
    {
        "task_id": "HS_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "TreePanel", "width": "50%"}, "right": {"panel": "FormPanel", "width": "50%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "HS코드", "panel": "TreePanel"}, {"name": "확인", "panel": "FormPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "HS코드"},
        "panel_config": {"TreePanel": {"targetField": "hs_code_10"}},
    },
    {
        "task_id": "EX_REQ_001",
        "layout_desktop": {"top": "ScenarioBar", "center": {"panel": "FormPanel", "width": "100%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "확인", "panel": "FormPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "확인"},
        "panel_config": {},
    },
    {
        "task_id": "EX_DEC_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "DocViewerPanel", "width": "45%"}, "center": {"panel": "FormPanel", "width": "55%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "신고서", "panel": "FormPanel"}, {"name": "참조", "panel": "DocViewerPanel"}, {"name": "계산", "panel": "CalcPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "신고서"},
        "panel_config": {"CalcPanel": {"calc_type": "exchange"}},
    },
]


# ============================================================
# B/L 의도적 오류 설계 (경력별 3단계)
# ============================================================
BL_ERROR_DESIGN = {
    "description": "B/L Draft에 삽입할 의도적 오류. ComparePanel에서 CI/PL과 대조하여 찾아야 함.",
    "levels": {
        "staff": {
            "level": "사원급",
            "error_count": 5,
            "difficulty": "명확한 오류 — 눈에 바로 보임",
            "errors": [
                {"field": "consignee", "type": "typo", "correct": "ABC Trading Co., Ltd.", "wrong": "ABC Tradig Co., Ltd.", "description": "Consignee 이름 오타 (Trading → Tradig)"},
                {"field": "hs_code", "type": "mismatch", "correct": "8471.30.1000", "wrong": "8471.30.2000", "description": "HS코드 끝 4자리 불일치"},
                {"field": "quantity", "type": "number_mismatch", "correct": 500, "wrong": 520, "description": "수량 불일치 (CI 500 vs B/L 520)"},
                {"field": "port_of_loading", "type": "wrong_value", "correct": "Busan, Korea", "wrong": "Incheon, Korea", "description": "선적항 오류 (부산→인천)"},
                {"field": "date_of_issue", "type": "date_error", "correct": "2026-03-15", "wrong": "2026-03-20", "description": "발행일 불일치 (5일 차이)"},
            ],
        },
        "senior": {
            "level": "대리급",
            "error_count": 3,
            "difficulty": "중간 난이도 — 주의 깊게 봐야 발견",
            "errors": [
                {"field": "consignee", "type": "address_error", "correct": "456 Main Street, 15F", "wrong": "456 Main Street, 16F", "description": "Consignee 주소 층수 오류 (15F→16F)"},
                {"field": "gross_weight_kg", "type": "rounding_error", "correct": 1200.0, "wrong": 1200.5, "description": "총중량 소수점 차이 (0.5kg)"},
                {"field": "description", "type": "abbreviation", "correct": "Laptop Computer (Model: ABC-1500)", "wrong": "Laptop Comp. (Model: ABC-1500)", "description": "품명 약어 사용 (Computer→Comp.)"},
            ],
        },
        "manager": {
            "level": "과장급",
            "error_count": 2,
            "difficulty": "고난이도 — 실무 지식 필요",
            "errors": [
                {"field": "freight_terms", "type": "inconsistency", "correct": "Freight Collect", "wrong": "Freight Prepaid", "description": "FOB 조건인데 Freight Prepaid (FOB는 Collect가 정상)"},
                {"field": "vessel_name", "type": "incomplete", "correct": "EVER GIVEN V.001E", "wrong": "EVER GIVEN", "description": "선명에 Voyage No. 누락"},
            ],
        },
    },
}


async def seed():
    async with async_session() as db:
        # ── 1. 기존 CI_001 task_fields 삭제 (placeholder 교체) ──
        target_task_ids = [
            "CI_001", "PL_001", "SI_001", "CLP_001", "BL_001",
            "SHIP_NOTICE_001", "HS_001", "EX_REQ_001", "EX_DEC_001",
        ]
        for tid in target_task_ids:
            await db.execute(delete(TaskField).where(TaskField.task_id == tid))
            await db.execute(delete(TaskLayout).where(TaskLayout.task_id == tid))
        # task_data_flows 전체 삭제 (아직 빈 상태이지만 안전을 위해)
        await db.execute(delete(TaskDataFlow))
        await db.flush()
        print(f"🗑️  기존 task_fields/layouts/data_flows 삭제 완료")

        # ── 2. task_fields 삽입 ──
        for f_data in ALL_FIELDS:
            field = TaskField(**f_data)
            db.add(field)
        await db.flush()
        print(f"✅ TaskFields: {len(ALL_FIELDS)}개 추가")
        for tid in target_task_ids:
            count = len([f for f in ALL_FIELDS if f["task_id"] == tid])
            print(f"   {tid}: {count}개 필드")

        # ── 3. task_data_flows 삽입 ──
        for flow_data in DATA_FLOWS:
            flow = TaskDataFlow(**flow_data)
            db.add(flow)
        await db.flush()
        print(f"✅ TaskDataFlows: {len(DATA_FLOWS)}개 추가")

        # ── 4. task_layouts 삽입 ──
        for layout_data in LAYOUTS:
            layout = TaskLayout(**layout_data)
            db.add(layout)
        await db.flush()
        print(f"✅ TaskLayouts: {len(LAYOUTS)}개 추가")

        await db.commit()

        # ── 5. 요약 ──
        print(f"\n🎉 Phase 3 시딩 완료!")
        print(f"   TaskFields: {len(ALL_FIELDS)}개 (9개 태스크)")
        print(f"   TaskDataFlows: {len(DATA_FLOWS)}개")
        print(f"   TaskLayouts: {len(LAYOUTS)}개")
        print(f"\n📋 B/L 오류 설계:")
        for level, data in BL_ERROR_DESIGN["levels"].items():
            print(f"   {data['level']}: {data['error_count']}개 오류 ({data['difficulty']})")

        # B/L 오류 설계를 JSON으로 저장
        import json
        import os
        design_path = os.path.join(os.path.dirname(__file__), "..", "data", "scenarios", "bl_error_design.json")
        os.makedirs(os.path.dirname(design_path), exist_ok=True)
        with open(design_path, "w", encoding="utf-8") as f:
            json.dump(BL_ERROR_DESIGN, f, ensure_ascii=False, indent=2)
        print(f"\n💾 B/L 오류 설계 저장: data/scenarios/bl_error_design.json")


if __name__ == "__main__":
    asyncio.run(seed())
