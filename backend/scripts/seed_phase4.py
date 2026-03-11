"""Phase 4 시드 스크립트: 수출 체인1+4+5 task_fields + task_data_flows + task_layouts.

12개 태스크(T10~T21): MARKET_001, BUYER_001, PI_001, CONTRACT_001, ORDER_001,
PSR_001, OC_001, CO_001, DOC_SET_001, PAYMENT_001, DRAWBACK_001, EMAIL_001.

실행: docker-compose exec backend python -m scripts.seed_phase4
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.task_field import TaskField
from app.models.task_data_flow import TaskDataFlow
from app.models.task_layout import TaskLayout


# ============================================================
# MARKET_001: 해외시장조사 — ReportPanel용 10 필드
# ============================================================
MARKET_FIELDS = [
    {"task_id": "MARKET_001", "field_key": "target_country", "field_label": "대상 국가", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "basic", "placeholder": "베트남"},
    {"task_id": "MARKET_001", "field_key": "target_product", "field_label": "대상 품목", "field_type": "text", "field_order": 2, "is_required": True, "is_critical": True, "section": "basic", "placeholder": "스테인리스 주방용품"},
    {"task_id": "MARKET_001", "field_key": "market_size", "field_label": "시장 규모 (USD)", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": False, "section": "analysis", "placeholder": "약 5억 달러"},
    {"task_id": "MARKET_001", "field_key": "growth_rate", "field_label": "연간 성장률 (%)", "field_type": "text", "field_order": 4, "is_required": True, "is_critical": False, "section": "analysis", "placeholder": "8.5%"},
    {"task_id": "MARKET_001", "field_key": "major_competitors", "field_label": "주요 경쟁사/경쟁국", "field_type": "textarea", "field_order": 5, "is_required": True, "is_critical": False, "section": "analysis"},
    {"task_id": "MARKET_001", "field_key": "entry_barriers", "field_label": "진입 장벽", "field_type": "textarea", "field_order": 6, "is_required": True, "is_critical": False, "section": "analysis"},
    {"task_id": "MARKET_001", "field_key": "tariff_info", "field_label": "관세/비관세 정보", "field_type": "textarea", "field_order": 7, "is_required": True, "is_critical": False, "section": "analysis"},
    {"task_id": "MARKET_001", "field_key": "logistics_info", "field_label": "물류/운송 여건", "field_type": "textarea", "field_order": 8, "is_required": False, "is_critical": False, "section": "analysis"},
    {"task_id": "MARKET_001", "field_key": "recommendation", "field_label": "권고사항/진출 전략", "field_type": "textarea", "field_order": 9, "is_required": True, "is_critical": True, "section": "conclusion"},
    {"task_id": "MARKET_001", "field_key": "summary", "field_label": "보고서 요약", "field_type": "textarea", "field_order": 10, "is_required": True, "is_critical": True, "section": "conclusion"},
]

# ============================================================
# BUYER_001: 바이어 선별+팔로업 — EmailEditorPanel용 8 필드
# ============================================================
BUYER_FIELDS = [
    {"task_id": "BUYER_001", "field_key": "company_name", "field_label": "회사명", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "buyer"},
    {"task_id": "BUYER_001", "field_key": "contact_name", "field_label": "담당자명", "field_type": "text", "field_order": 2, "is_required": True, "is_critical": False, "section": "buyer"},
    {"task_id": "BUYER_001", "field_key": "country", "field_label": "국가", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": False, "section": "buyer"},
    {"task_id": "BUYER_001", "field_key": "product_interest", "field_label": "관심 품목", "field_type": "text", "field_order": 4, "is_required": True, "is_critical": False, "section": "buyer"},
    {"task_id": "BUYER_001", "field_key": "annual_volume", "field_label": "예상 연간 거래량", "field_type": "text", "field_order": 5, "is_required": False, "is_critical": False, "section": "buyer"},
    {"task_id": "BUYER_001", "field_key": "credit_rating", "field_label": "신용 등급", "field_type": "select", "field_order": 6, "is_required": True, "is_critical": True, "section": "evaluation", "options": {"choices": ["A (우량)", "B (양호)", "C (보통)", "D (주의)"]}},
    {"task_id": "BUYER_001", "field_key": "follow_up_status", "field_label": "팔로업 상태", "field_type": "select", "field_order": 7, "is_required": True, "is_critical": False, "section": "evaluation", "options": {"choices": ["이메일 발송 대기", "이메일 발송 완료", "회신 수신", "미팅 예정", "보류"]}},
    {"task_id": "BUYER_001", "field_key": "selection_reason", "field_label": "선별 사유", "field_type": "textarea", "field_order": 8, "is_required": True, "is_critical": False, "section": "evaluation"},
]

# ============================================================
# PI_001: Proforma Invoice — FormPanel+ChatPanel용 14 필드
# ============================================================
PI_FIELDS = [
    {"task_id": "PI_001", "field_key": "pi_no", "field_label": "PI No.", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "header", "placeholder": "PI-2026-001"},
    {"task_id": "PI_001", "field_key": "pi_date", "field_label": "Date", "field_type": "date", "field_order": 2, "is_required": True, "is_critical": False, "section": "header"},
    {"task_id": "PI_001", "field_key": "exporter_name", "field_label": "Seller/Exporter", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "PI_001", "field_key": "exporter_address", "field_label": "Exporter Address", "field_type": "textarea", "field_order": 4, "is_required": True, "is_critical": False, "section": "parties"},
    {"task_id": "PI_001", "field_key": "buyer_name", "field_label": "Buyer", "field_type": "text", "field_order": 5, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "PI_001", "field_key": "buyer_address", "field_label": "Buyer Address", "field_type": "textarea", "field_order": 6, "is_required": True, "is_critical": False, "section": "parties"},
    {"task_id": "PI_001", "field_key": "product_name", "field_label": "Description of Goods", "field_type": "text", "field_order": 7, "is_required": True, "is_critical": True, "section": "goods", "help_text": "품명, 모델번호, 규격 등을 영문으로 기재"},
    {"task_id": "PI_001", "field_key": "hs_code", "field_label": "HS Code", "field_type": "text", "field_order": 8, "is_required": True, "is_critical": True, "section": "goods", "validation_rule": {"pattern": "^\\d{4}\\.?\\d{2}\\.?\\d{4}$"}},
    {"task_id": "PI_001", "field_key": "quantity", "field_label": "Quantity", "field_type": "number", "field_order": 9, "is_required": True, "is_critical": True, "section": "goods", "validation_rule": {"min": 1}},
    {"task_id": "PI_001", "field_key": "unit_price", "field_label": "Unit Price (USD)", "field_type": "number", "field_order": 10, "is_required": True, "is_critical": True, "section": "goods", "validation_rule": {"min": 0.01}},
    {"task_id": "PI_001", "field_key": "total_amount", "field_label": "Total Amount (USD)", "field_type": "calculated", "field_order": 11, "is_required": True, "is_critical": True, "section": "goods", "calculation": "quantity * unit_price"},
    {"task_id": "PI_001", "field_key": "incoterms", "field_label": "Incoterms", "field_type": "select", "field_order": 12, "is_required": True, "is_critical": True, "section": "terms", "options": {"choices": ["FOB", "CIF", "CFR", "EXW", "FCA", "CIP", "CPT", "DAP", "DPU", "DDP"]}},
    {"task_id": "PI_001", "field_key": "payment_terms", "field_label": "Terms of Payment", "field_type": "select", "field_order": 13, "is_required": True, "is_critical": True, "section": "terms", "options": {"choices": ["T/T in advance", "T/T after shipment", "L/C at sight", "L/C usance 30 days", "L/C usance 60 days", "L/C usance 90 days", "D/P at sight", "D/A 30 days"]}},
    {"task_id": "PI_001", "field_key": "validity_date", "field_label": "Validity", "field_type": "date", "field_order": 14, "is_required": True, "is_critical": False, "section": "terms", "help_text": "PI 유효기간. 보통 발행일로부터 15~30일"},
]

# ============================================================
# CONTRACT_001: 수출계약 검토 — ComparePanel용 15 필드
# ============================================================
CONTRACT_FIELDS = [
    {"task_id": "CONTRACT_001", "field_key": "contract_no", "field_label": "Contract No.", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "header"},
    {"task_id": "CONTRACT_001", "field_key": "contract_date", "field_label": "Date", "field_type": "date", "field_order": 2, "is_required": True, "is_critical": False, "section": "header"},
    {"task_id": "CONTRACT_001", "field_key": "seller_name", "field_label": "Seller", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "CONTRACT_001", "field_key": "buyer_name", "field_label": "Buyer", "field_type": "text", "field_order": 4, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "CONTRACT_001", "field_key": "product_name", "field_label": "Description of Goods", "field_type": "text", "field_order": 5, "is_required": True, "is_critical": False, "section": "goods"},
    {"task_id": "CONTRACT_001", "field_key": "hs_code", "field_label": "HS Code", "field_type": "text", "field_order": 6, "is_required": True, "is_critical": True, "section": "goods"},
    {"task_id": "CONTRACT_001", "field_key": "quantity", "field_label": "Quantity", "field_type": "number", "field_order": 7, "is_required": True, "is_critical": True, "section": "goods", "validation_rule": {"min": 1}},
    {"task_id": "CONTRACT_001", "field_key": "unit_price", "field_label": "Unit Price (USD)", "field_type": "number", "field_order": 8, "is_required": True, "is_critical": True, "section": "goods", "validation_rule": {"min": 0.01}},
    {"task_id": "CONTRACT_001", "field_key": "total_amount", "field_label": "Total Amount (USD)", "field_type": "calculated", "field_order": 9, "is_required": True, "is_critical": True, "section": "goods", "calculation": "quantity * unit_price"},
    {"task_id": "CONTRACT_001", "field_key": "shipment_date", "field_label": "Shipment Date", "field_type": "date", "field_order": 10, "is_required": True, "is_critical": True, "section": "terms"},
    {"task_id": "CONTRACT_001", "field_key": "port_of_shipment", "field_label": "Port of Shipment", "field_type": "text", "field_order": 11, "is_required": True, "is_critical": False, "section": "terms"},
    {"task_id": "CONTRACT_001", "field_key": "port_of_destination", "field_label": "Port of Destination", "field_type": "text", "field_order": 12, "is_required": True, "is_critical": False, "section": "terms"},
    {"task_id": "CONTRACT_001", "field_key": "payment_terms", "field_label": "Payment Terms", "field_type": "select", "field_order": 13, "is_required": True, "is_critical": True, "section": "terms", "options": {"choices": ["T/T in advance", "T/T after shipment", "L/C at sight", "L/C usance 30 days", "L/C usance 60 days", "L/C usance 90 days"]}},
    {"task_id": "CONTRACT_001", "field_key": "insurance", "field_label": "Insurance", "field_type": "text", "field_order": 14, "is_required": False, "is_critical": False, "section": "terms", "placeholder": "To be covered by Buyer"},
    {"task_id": "CONTRACT_001", "field_key": "special_conditions", "field_label": "Special Conditions", "field_type": "textarea", "field_order": 15, "is_required": False, "is_critical": False, "section": "terms"},
]

# ============================================================
# ORDER_001: 오더 관리 — FormPanel용 10 필드
# ============================================================
ORDER_FIELDS = [
    {"task_id": "ORDER_001", "field_key": "order_no", "field_label": "Order No.", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "header", "placeholder": "ORD-2026-001"},
    {"task_id": "ORDER_001", "field_key": "order_date", "field_label": "Order Date", "field_type": "date", "field_order": 2, "is_required": True, "is_critical": False, "section": "header"},
    {"task_id": "ORDER_001", "field_key": "buyer_name", "field_label": "Buyer", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True, "section": "details"},
    {"task_id": "ORDER_001", "field_key": "product_name", "field_label": "Product", "field_type": "text", "field_order": 4, "is_required": True, "is_critical": False, "section": "details"},
    {"task_id": "ORDER_001", "field_key": "quantity", "field_label": "Quantity", "field_type": "number", "field_order": 5, "is_required": True, "is_critical": True, "section": "details", "validation_rule": {"min": 1}},
    {"task_id": "ORDER_001", "field_key": "unit_price", "field_label": "Unit Price (USD)", "field_type": "number", "field_order": 6, "is_required": True, "is_critical": False, "section": "details", "validation_rule": {"min": 0.01}},
    {"task_id": "ORDER_001", "field_key": "total_amount", "field_label": "Total Amount (USD)", "field_type": "calculated", "field_order": 7, "is_required": True, "is_critical": True, "section": "details", "calculation": "quantity * unit_price"},
    {"task_id": "ORDER_001", "field_key": "delivery_date", "field_label": "Delivery Date", "field_type": "date", "field_order": 8, "is_required": True, "is_critical": True, "section": "details", "help_text": "바이어 요청 납기. 계약서 shipment_date 참조"},
    {"task_id": "ORDER_001", "field_key": "status", "field_label": "Status", "field_type": "select", "field_order": 9, "is_required": True, "is_critical": False, "section": "tracking", "options": {"choices": ["접수", "생산중", "생산완료", "선적준비", "선적완료", "납기지연"]}},
    {"task_id": "ORDER_001", "field_key": "remarks", "field_label": "Remarks", "field_type": "textarea", "field_order": 10, "is_required": False, "is_critical": False, "section": "tracking"},
]

# ============================================================
# PSR_001: PSR 판정 — CalcPanel용 10 필드
# ============================================================
PSR_FIELDS = [
    {"task_id": "PSR_001", "field_key": "hs_code", "field_label": "HS Code (6자리)", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "product", "validation_rule": {"pattern": "^\\d{4}\\.?\\d{2}$"}},
    {"task_id": "PSR_001", "field_key": "product_name", "field_label": "품명", "field_type": "text", "field_order": 2, "is_required": True, "is_critical": False, "section": "product"},
    {"task_id": "PSR_001", "field_key": "fta_agreement", "field_label": "FTA 협정", "field_type": "select", "field_order": 3, "is_required": True, "is_critical": True, "section": "criteria", "options": {"choices": ["한-아세안 FTA", "한-중 FTA", "한-EU FTA", "한-미 FTA", "한-일 EPA (검토중)", "RCEP"]}},
    {"task_id": "PSR_001", "field_key": "origin_criteria", "field_label": "원산지 기준", "field_type": "select", "field_order": 4, "is_required": True, "is_critical": True, "section": "criteria", "options": {"choices": ["CTC (세번변경)", "RVC (부가가치)", "CTC+RVC (결합)", "완전생산"]}},
    {"task_id": "PSR_001", "field_key": "ctc_rule", "field_label": "CTC 규칙", "field_type": "select", "field_order": 5, "is_required": False, "is_critical": False, "section": "criteria", "options": {"choices": ["CC (2단위)", "CTH (4단위)", "CTSH (6단위)", "해당없음"]}},
    {"task_id": "PSR_001", "field_key": "rvc_threshold", "field_label": "RVC 기준치 (%)", "field_type": "number", "field_order": 6, "is_required": False, "is_critical": False, "section": "calculation", "placeholder": "45"},
    {"task_id": "PSR_001", "field_key": "rvc_calculated", "field_label": "RVC 계산값 (%)", "field_type": "calculated", "field_order": 7, "is_required": False, "is_critical": False, "section": "calculation", "calculation": "(total_value - non_originating_value) / total_value * 100"},
    {"task_id": "PSR_001", "field_key": "total_value", "field_label": "제품 총가치 (USD)", "field_type": "number", "field_order": 8, "is_required": False, "is_critical": False, "section": "calculation"},
    {"task_id": "PSR_001", "field_key": "non_originating_value", "field_label": "비원산지 재료비 (USD)", "field_type": "number", "field_order": 9, "is_required": False, "is_critical": False, "section": "calculation"},
    {"task_id": "PSR_001", "field_key": "determination_result", "field_label": "판정 결과", "field_type": "select", "field_order": 10, "is_required": True, "is_critical": True, "section": "result", "options": {"choices": ["원산지 충족", "원산지 불충족", "추가 검토 필요"]}},
]

# ============================================================
# OC_001: 원산지확인서 수집 — EmailEditorPanel+ComparePanel용 8 필드
# ============================================================
OC_FIELDS = [
    {"task_id": "OC_001", "field_key": "supplier_name", "field_label": "공급자명", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "supplier"},
    {"task_id": "OC_001", "field_key": "product_name", "field_label": "품명", "field_type": "text", "field_order": 2, "is_required": True, "is_critical": False, "section": "supplier"},
    {"task_id": "OC_001", "field_key": "hs_code", "field_label": "HS Code", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True, "section": "supplier"},
    {"task_id": "OC_001", "field_key": "origin_country", "field_label": "원산지", "field_type": "text", "field_order": 4, "is_required": True, "is_critical": True, "section": "confirmation", "placeholder": "Republic of Korea"},
    {"task_id": "OC_001", "field_key": "origin_criteria_met", "field_label": "원산지 기준 충족", "field_type": "select", "field_order": 5, "is_required": True, "is_critical": True, "section": "confirmation", "options": {"choices": ["충족", "미충족", "확인중"]}},
    {"task_id": "OC_001", "field_key": "confirmation_date", "field_label": "확인일", "field_type": "date", "field_order": 6, "is_required": True, "is_critical": False, "section": "confirmation"},
    {"task_id": "OC_001", "field_key": "document_no", "field_label": "확인서 번호", "field_type": "text", "field_order": 7, "is_required": True, "is_critical": False, "section": "confirmation"},
    {"task_id": "OC_001", "field_key": "bom_summary", "field_label": "BOM 요약", "field_type": "textarea", "field_order": 8, "is_required": False, "is_critical": False, "section": "confirmation", "help_text": "원재료 구성 요약 (PSR 판정 근거)"},
]

# ============================================================
# CO_001: C/O 발급 — FormPanel용 10 필드
# ============================================================
CO_FIELDS = [
    {"task_id": "CO_001", "field_key": "certificate_no", "field_label": "Certificate No.", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "header"},
    {"task_id": "CO_001", "field_key": "agreement_type", "field_label": "협정 유형", "field_type": "select", "field_order": 2, "is_required": True, "is_critical": True, "section": "header", "options": {"choices": ["한-아세안 FTA (AK Form)", "한-중 FTA", "한-EU FTA (EUR.1)", "한-미 FTA (자율증명)", "RCEP"]}},
    {"task_id": "CO_001", "field_key": "exporter_name", "field_label": "Exporter", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "CO_001", "field_key": "consignee_name", "field_label": "Consignee", "field_type": "text", "field_order": 4, "is_required": True, "is_critical": True, "section": "parties"},
    {"task_id": "CO_001", "field_key": "producer", "field_label": "Producer", "field_type": "text", "field_order": 5, "is_required": False, "is_critical": False, "section": "parties"},
    {"task_id": "CO_001", "field_key": "product_name", "field_label": "Description of Goods", "field_type": "text", "field_order": 6, "is_required": True, "is_critical": False, "section": "goods"},
    {"task_id": "CO_001", "field_key": "hs_code", "field_label": "HS Code", "field_type": "text", "field_order": 7, "is_required": True, "is_critical": True, "section": "goods"},
    {"task_id": "CO_001", "field_key": "origin_criteria", "field_label": "Origin Criteria", "field_type": "select", "field_order": 8, "is_required": True, "is_critical": True, "section": "goods", "options": {"choices": ["WO (완전생산)", "PE (실질변형)", "RVC", "CTC", "CTC+RVC", "PSR"]}},
    {"task_id": "CO_001", "field_key": "fob_value", "field_label": "FOB Value (USD)", "field_type": "number", "field_order": 9, "is_required": True, "is_critical": False, "section": "goods"},
    {"task_id": "CO_001", "field_key": "issue_date", "field_label": "Date of Issue", "field_type": "date", "field_order": 10, "is_required": True, "is_critical": False, "section": "header"},
]

# ============================================================
# DOC_SET_001: 서류세트 구성 — ComparePanel용 10 필드
# ============================================================
DOC_SET_FIELDS = [
    {"task_id": "DOC_SET_001", "field_key": "lc_no", "field_label": "L/C No.", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "lc_ref"},
    {"task_id": "DOC_SET_001", "field_key": "ci_attached", "field_label": "Commercial Invoice", "field_type": "select", "field_order": 2, "is_required": True, "is_critical": True, "section": "checklist", "options": {"choices": ["첨부완료", "미첨부", "수정필요"]}},
    {"task_id": "DOC_SET_001", "field_key": "pl_attached", "field_label": "Packing List", "field_type": "select", "field_order": 3, "is_required": True, "is_critical": True, "section": "checklist", "options": {"choices": ["첨부완료", "미첨부", "수정필요"]}},
    {"task_id": "DOC_SET_001", "field_key": "bl_attached", "field_label": "Bill of Lading", "field_type": "select", "field_order": 4, "is_required": True, "is_critical": True, "section": "checklist", "options": {"choices": ["첨부완료", "미첨부", "수정필요"]}},
    {"task_id": "DOC_SET_001", "field_key": "co_attached", "field_label": "Certificate of Origin", "field_type": "select", "field_order": 5, "is_required": False, "is_critical": False, "section": "checklist", "options": {"choices": ["첨부완료", "미첨부", "해당없음"]}},
    {"task_id": "DOC_SET_001", "field_key": "insurance_attached", "field_label": "Insurance Policy", "field_type": "select", "field_order": 6, "is_required": False, "is_critical": False, "section": "checklist", "options": {"choices": ["첨부완료", "미첨부", "해당없음"]}, "help_text": "CIF 조건일 때 필수"},
    {"task_id": "DOC_SET_001", "field_key": "other_docs", "field_label": "기타 서류", "field_type": "textarea", "field_order": 7, "is_required": False, "is_critical": False, "section": "checklist"},
    {"task_id": "DOC_SET_001", "field_key": "discrepancy_count", "field_label": "Discrepancy 수", "field_type": "number", "field_order": 8, "is_required": True, "is_critical": True, "section": "review"},
    {"task_id": "DOC_SET_001", "field_key": "discrepancy_details", "field_label": "Discrepancy 내용", "field_type": "textarea", "field_order": 9, "is_required": False, "is_critical": False, "section": "review"},
    {"task_id": "DOC_SET_001", "field_key": "checklist_items", "field_label": "L/C 요구서류 체크", "field_type": "textarea", "field_order": 10, "is_required": True, "is_critical": False, "section": "lc_ref", "help_text": "L/C 46A Documents Required 항목별 확인"},
]

# ============================================================
# PAYMENT_001: 대금수령/은행네고 — FormPanel용 12 필드
# ============================================================
PAYMENT_FIELDS = [
    {"task_id": "PAYMENT_001", "field_key": "payment_method", "field_label": "결제 방법", "field_type": "select", "field_order": 1, "is_required": True, "is_critical": True, "section": "method", "options": {"choices": ["T/T (전신환)", "L/C 매입 (at sight)", "L/C 매입 (usance)", "D/P", "D/A"]}},
    {"task_id": "PAYMENT_001", "field_key": "lc_no", "field_label": "L/C No.", "field_type": "text", "field_order": 2, "is_required": False, "is_critical": False, "section": "method", "help_text": "L/C 건일 때만 입력"},
    {"task_id": "PAYMENT_001", "field_key": "amount", "field_label": "금액", "field_type": "number", "field_order": 3, "is_required": True, "is_critical": True, "section": "bank", "validation_rule": {"min": 0.01}},
    {"task_id": "PAYMENT_001", "field_key": "currency", "field_label": "통화", "field_type": "select", "field_order": 4, "is_required": True, "is_critical": False, "section": "bank", "options": {"choices": ["USD", "EUR", "JPY", "CNY"]}},
    {"task_id": "PAYMENT_001", "field_key": "bank_name", "field_label": "거래은행", "field_type": "text", "field_order": 5, "is_required": True, "is_critical": False, "section": "bank"},
    {"task_id": "PAYMENT_001", "field_key": "negotiation_date", "field_label": "네고/매입 일자", "field_type": "date", "field_order": 6, "is_required": True, "is_critical": False, "section": "bank"},
    {"task_id": "PAYMENT_001", "field_key": "maturity_date", "field_label": "만기일", "field_type": "date", "field_order": 7, "is_required": False, "is_critical": False, "section": "bank", "help_text": "Usance L/C일 때 환어음 만기일"},
    {"task_id": "PAYMENT_001", "field_key": "discrepancy_status", "field_label": "Discrepancy 처리", "field_type": "select", "field_order": 8, "is_required": False, "is_critical": False, "section": "status", "options": {"choices": ["해당없음", "미발견", "발견-수정완료", "발견-L/G 제출", "Cable Nego 진행"]}},
    {"task_id": "PAYMENT_001", "field_key": "acceptance_date", "field_label": "인수일", "field_type": "date", "field_order": 9, "is_required": False, "is_critical": False, "section": "status"},
    {"task_id": "PAYMENT_001", "field_key": "remittance_no", "field_label": "송금 번호", "field_type": "text", "field_order": 10, "is_required": False, "is_critical": False, "section": "status"},
    {"task_id": "PAYMENT_001", "field_key": "status", "field_label": "상태", "field_type": "select", "field_order": 11, "is_required": True, "is_critical": True, "section": "status", "options": {"choices": ["서류 제출 전", "서류 제출 완료", "매입 완료", "입금 완료", "만기 대기중"]}},
    {"task_id": "PAYMENT_001", "field_key": "remarks", "field_label": "비고", "field_type": "textarea", "field_order": 12, "is_required": False, "is_critical": False, "section": "status"},
]

# ============================================================
# DRAWBACK_001: 관세환급 — CalcPanel용 8 필드
# ============================================================
DRAWBACK_FIELDS = [
    {"task_id": "DRAWBACK_001", "field_key": "declaration_no", "field_label": "수출신고번호", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "export"},
    {"task_id": "DRAWBACK_001", "field_key": "export_date", "field_label": "수출일", "field_type": "date", "field_order": 2, "is_required": True, "is_critical": False, "section": "export"},
    {"task_id": "DRAWBACK_001", "field_key": "hs_code", "field_label": "HS Code", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True, "section": "export"},
    {"task_id": "DRAWBACK_001", "field_key": "export_amount_krw", "field_label": "수출금액 (KRW)", "field_type": "number", "field_order": 4, "is_required": True, "is_critical": True, "section": "calculation"},
    {"task_id": "DRAWBACK_001", "field_key": "drawback_rate", "field_label": "간이정액환급률 (원/KG)", "field_type": "number", "field_order": 5, "is_required": True, "is_critical": True, "section": "calculation", "help_text": "간이정액환급률표에서 HS코드별 조회"},
    {"task_id": "DRAWBACK_001", "field_key": "export_weight_kg", "field_label": "수출 중량 (KG)", "field_type": "number", "field_order": 6, "is_required": True, "is_critical": False, "section": "calculation"},
    {"task_id": "DRAWBACK_001", "field_key": "drawback_amount", "field_label": "환급액 (KRW)", "field_type": "calculated", "field_order": 7, "is_required": True, "is_critical": True, "section": "calculation", "calculation": "drawback_rate * export_weight_kg"},
    {"task_id": "DRAWBACK_001", "field_key": "application_date", "field_label": "신청일", "field_type": "date", "field_order": 8, "is_required": True, "is_critical": False, "section": "status"},
]

# ============================================================
# EMAIL_001: 무역 영문이메일 — EmailEditorPanel용 5 필드
# ============================================================
EMAIL_FIELDS = [
    {"task_id": "EMAIL_001", "field_key": "email_to", "field_label": "To", "field_type": "text", "field_order": 1, "is_required": True, "is_critical": True, "section": "email"},
    {"task_id": "EMAIL_001", "field_key": "email_cc", "field_label": "CC", "field_type": "text", "field_order": 2, "is_required": False, "is_critical": False, "section": "email"},
    {"task_id": "EMAIL_001", "field_key": "email_subject", "field_label": "Subject", "field_type": "text", "field_order": 3, "is_required": True, "is_critical": True, "section": "email"},
    {"task_id": "EMAIL_001", "field_key": "email_body", "field_label": "Body", "field_type": "textarea", "field_order": 4, "is_required": True, "is_critical": True, "section": "email"},
    {"task_id": "EMAIL_001", "field_key": "email_attachment", "field_label": "Attachment", "field_type": "text", "field_order": 5, "is_required": False, "is_critical": False, "section": "email"},
]

ALL_FIELDS = (
    MARKET_FIELDS + BUYER_FIELDS + PI_FIELDS + CONTRACT_FIELDS + ORDER_FIELDS
    + PSR_FIELDS + OC_FIELDS + CO_FIELDS + DOC_SET_FIELDS + PAYMENT_FIELDS
    + DRAWBACK_FIELDS + EMAIL_FIELDS
)

# ============================================================
# task_data_flows: 체인1+4+5 데이터 흐름
# ============================================================
DATA_FLOWS = [
    # ── 체인1 내부 ──
    {"from_task_id": "MARKET_001", "to_task_id": "BUYER_001", "mapping_type": "context",
     "description": "시장조사 결과를 바이어 선별 시 참조",
     "field_mappings": {"market_research.target_country": "buyer.country", "market_research.target_product": "buyer.product_interest"}},

    {"from_task_id": "BUYER_001", "to_task_id": "PI_001", "mapping_type": "context",
     "description": "선별된 바이어 정보로 PI 작성",
     "field_mappings": {"buyer.company_name": "pi.buyer_name", "buyer.country": "pi.buyer_address"}},

    {"from_task_id": "PI_001", "to_task_id": "CONTRACT_001", "mapping_type": "reference",
     "description": "PI 조건을 계약서에 반영",
     "field_mappings": {"pi.exporter_name": "contract.seller_name", "pi.buyer_name": "contract.buyer_name", "pi.product_name": "contract.product_name", "pi.quantity": "contract.quantity", "pi.unit_price": "contract.unit_price", "pi.incoterms": "contract.payment_terms"}},

    {"from_task_id": "CONTRACT_001", "to_task_id": "ORDER_001", "mapping_type": "reference",
     "description": "확정 계약 기준으로 오더 생성",
     "field_mappings": {"contract.buyer_name": "order.buyer_name", "contract.product_name": "order.product_name", "contract.quantity": "order.quantity", "contract.unit_price": "order.unit_price", "contract.shipment_date": "order.delivery_date"}},

    # ── 체인4 (FTA) ──
    {"from_task_id": "HS_001", "to_task_id": "PSR_001", "mapping_type": "context",
     "description": "HS코드로 PSR 판정 기준 결정",
     "field_mappings": {"hs.hs_code_10": "psr.hs_code"}},

    {"from_task_id": "PSR_001", "to_task_id": "OC_001", "mapping_type": "context",
     "description": "PSR 판정 결과로 원산지확인서 수집 대상 결정",
     "field_mappings": {"psr.hs_code": "oc.hs_code", "psr.determination_result": "oc.origin_criteria_met"}},

    {"from_task_id": "OC_001", "to_task_id": "CO_001", "mapping_type": "reference",
     "description": "수집된 확인서 기반 C/O 발급",
     "field_mappings": {"oc.hs_code": "co.hs_code", "oc.origin_country": "co.origin_criteria", "oc.product_name": "co.product_name"}},

    # ── 체인5 (서류+대금+환급) ──
    {"from_task_id": "CI_001", "to_task_id": "DOC_SET_001", "mapping_type": "reference",
     "description": "CI를 L/C 서류세트에 포함"},

    {"from_task_id": "BL_001", "to_task_id": "DOC_SET_001", "mapping_type": "reference",
     "description": "BL을 L/C 서류세트에 포함"},

    {"from_task_id": "PL_001", "to_task_id": "DOC_SET_001", "mapping_type": "reference",
     "description": "PL을 L/C 서류세트에 포함"},

    {"from_task_id": "CO_001", "to_task_id": "DOC_SET_001", "mapping_type": "reference",
     "description": "C/O를 L/C 서류세트에 포함"},

    {"from_task_id": "DOC_SET_001", "to_task_id": "PAYMENT_001", "mapping_type": "context",
     "description": "서류 제출 후 대금 수령",
     "field_mappings": {"doc_set.lc_no": "payment.lc_no"}},

    {"from_task_id": "CI_001", "to_task_id": "DRAWBACK_001", "mapping_type": "reference",
     "description": "환급 신청 시 CI 참조",
     "field_mappings": {"ci.hs_code": "drawback.hs_code", "ci.total_amount": "drawback.export_amount_krw"}},
]

# ============================================================
# task_layouts: 체인1+4+5 레이아웃 정의
# ============================================================
LAYOUTS = [
    # ── 체인1 ──
    {
        "task_id": "MARKET_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "ChartPanel", "width": "40%"}, "right": {"panel": "ReportPanel", "width": "60%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "보고서", "panel": "ReportPanel"}, {"name": "차트", "panel": "ChartPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "보고서"},
        "panel_config": {},
    },
    {
        "task_id": "BUYER_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "DocViewerPanel", "width": "50%"}, "right": {"panel": "EmailEditorPanel", "width": "50%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "이메일", "panel": "EmailEditorPanel"}, {"name": "명함", "panel": "DocViewerPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "이메일"},
        "panel_config": {},
    },
    {
        "task_id": "PI_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "FormPanel", "width": "50%"}, "right": {"panel": "ChatPanel", "width": "50%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "PI 작성", "panel": "FormPanel"}, {"name": "네고", "panel": "ChatPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "PI 작성"},
        "panel_config": {},
    },
    {
        "task_id": "CONTRACT_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "ComparePanel", "width": "60%"}, "right": {"panel": "EmailEditorPanel", "width": "40%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "계약검토", "panel": "ComparePanel"}, {"name": "이메일", "panel": "EmailEditorPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "계약검토"},
        "panel_config": {},
    },
    {
        "task_id": "ORDER_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "FormPanel", "width": "50%"}, "right": {"panel": "EmailEditorPanel", "width": "50%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "오더", "panel": "FormPanel"}, {"name": "이메일", "panel": "EmailEditorPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "오더"},
        "panel_config": {},
    },
    # ── 체인4 (FTA) ──
    {
        "task_id": "PSR_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "DocViewerPanel", "width": "40%"}, "right": {"panel": "CalcPanel", "width": "60%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "PSR 판정", "panel": "CalcPanel"}, {"name": "참조", "panel": "DocViewerPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "PSR 판정"},
        "panel_config": {"CalcPanel": {"calc_type": "psr"}},
    },
    {
        "task_id": "OC_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "ComparePanel", "width": "50%"}, "right": {"panel": "EmailEditorPanel", "width": "50%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "확인서", "panel": "ComparePanel"}, {"name": "요청메일", "panel": "EmailEditorPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "확인서"},
        "panel_config": {},
    },
    {
        "task_id": "CO_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "DocViewerPanel", "width": "50%"}, "right": {"panel": "FormPanel", "width": "50%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "C/O 작성", "panel": "FormPanel"}, {"name": "참조", "panel": "DocViewerPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "C/O 작성"},
        "panel_config": {},
    },
    # ── 체인5 (서류+대금+환급) ──
    {
        "task_id": "DOC_SET_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "ComparePanel", "width": "60%"}, "right": {"panel": "FormPanel", "width": "40%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "L/C 대조", "panel": "ComparePanel"}, {"name": "체크리스트", "panel": "FormPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "L/C 대조"},
        "panel_config": {},
    },
    {
        "task_id": "PAYMENT_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "DocViewerPanel", "width": "40%"}, "right": {"panel": "FormPanel", "width": "60%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "대금", "panel": "FormPanel"}, {"name": "서류", "panel": "DocViewerPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "대금"},
        "panel_config": {},
    },
    {
        "task_id": "DRAWBACK_001",
        "layout_desktop": {"top": "ScenarioBar", "left": {"panel": "DocViewerPanel", "width": "40%"}, "right": {"panel": "CalcPanel", "width": "60%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "환급계산", "panel": "CalcPanel"}, {"name": "참조", "panel": "DocViewerPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "환급계산"},
        "panel_config": {"CalcPanel": {"calc_type": "drawback"}},
    },
    {
        "task_id": "EMAIL_001",
        "layout_desktop": {"top": "ScenarioBar", "center": {"panel": "EmailEditorPanel", "width": "100%"}, "bottom": "FeedbackPanel"},
        "layout_mobile": {"tabs": [{"name": "이메일", "panel": "EmailEditorPanel"}, {"name": "가이드", "panel": "GuidePanel"}], "default_tab": "이메일"},
        "panel_config": {},
    },
]


async def seed():
    async with async_session() as db:
        # ── 1. 기존 Phase 4 태스크 데이터 삭제 ──
        target_task_ids = [
            "MARKET_001", "BUYER_001", "PI_001", "CONTRACT_001", "ORDER_001",
            "PSR_001", "OC_001", "CO_001", "DOC_SET_001", "PAYMENT_001",
            "DRAWBACK_001", "EMAIL_001",
        ]
        for tid in target_task_ids:
            await db.execute(delete(TaskField).where(TaskField.task_id == tid))
            await db.execute(delete(TaskLayout).where(TaskLayout.task_id == tid))
        # Phase 4 data_flows만 삭제 (기존 Phase 3 flows 유지)
        phase4_from_ids = {"MARKET_001", "BUYER_001", "PI_001", "CONTRACT_001",
                           "HS_001", "PSR_001", "OC_001", "CO_001",
                           "CI_001", "BL_001", "PL_001", "DOC_SET_001"}
        phase4_to_ids = {"BUYER_001", "PI_001", "CONTRACT_001", "ORDER_001",
                         "PSR_001", "OC_001", "CO_001", "DOC_SET_001",
                         "PAYMENT_001", "DRAWBACK_001"}
        for flow in DATA_FLOWS:
            await db.execute(
                delete(TaskDataFlow).where(
                    TaskDataFlow.from_task_id == flow["from_task_id"],
                    TaskDataFlow.to_task_id == flow["to_task_id"],
                )
            )
        await db.flush()
        print(f"🗑️  기존 Phase 4 task_fields/layouts/flows 삭제 완료")

        # ── 2. task_fields 삽입 ──
        for f_data in ALL_FIELDS:
            db.add(TaskField(**f_data))
        await db.flush()
        print(f"✅ TaskFields: {len(ALL_FIELDS)}개 추가")
        for tid in target_task_ids:
            count = len([f for f in ALL_FIELDS if f["task_id"] == tid])
            print(f"   {tid}: {count}개 필드")

        # ── 3. task_data_flows 삽입 ──
        for flow_data in DATA_FLOWS:
            db.add(TaskDataFlow(**flow_data))
        await db.flush()
        print(f"✅ TaskDataFlows: {len(DATA_FLOWS)}개 추가")

        # ── 4. task_layouts 삽입 ──
        for layout_data in LAYOUTS:
            db.add(TaskLayout(**layout_data))
        await db.flush()
        print(f"✅ TaskLayouts: {len(LAYOUTS)}개 추가")

        await db.commit()

        # ── 5. 요약 ──
        print(f"\n🎉 Phase 4 시딩 완료!")
        print(f"   TaskFields: {len(ALL_FIELDS)}개 (12개 태스크)")
        print(f"   TaskDataFlows: {len(DATA_FLOWS)}개")
        print(f"   TaskLayouts: {len(LAYOUTS)}개")


if __name__ == "__main__":
    asyncio.run(seed())
