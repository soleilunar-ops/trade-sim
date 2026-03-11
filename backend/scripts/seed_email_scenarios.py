"""EMAIL_001 무역 영문이메일 시드 — 20 상황 시나리오 + 15 가이드텍스트.

20가지 무역 실무 이메일 상황별 sub_task로 구분.
EmailEditorPanel(100%) 레이아웃, AI 첨삭 기반 채점 (ai_rubric_email.json).
각 시나리오에 모범답안(answer_keys)과 피드백 포함.

실행: docker-compose exec backend python -m scripts.seed_email_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "EMAIL_001"

# ============================================================
# 1. 가이드 텍스트: 5 필드 × 3 레벨 = 15개
# ============================================================

EMAIL_GUIDE_TEXTS = [
    # email_to
    {"field_key": "email_to", "guide_level": 3,
     "guide_text": "수신자 이메일 주소를 입력하세요. 바이어, 공급업체, 운송사 등 상황에 맞는 상대방의 이메일 주소입니다. 참조문서의 연락처 정보를 확인하세요."},
    {"field_key": "email_to", "guide_level": 2,
     "guide_text": "수신자 이메일. 참조문서 연락처 확인."},
    {"field_key": "email_to", "guide_level": 1,
     "guide_text": "수신자"},

    # email_cc
    {"field_key": "email_cc", "guide_level": 3,
     "guide_text": "참조(CC) 대상이 있으면 입력하세요. 상사, 관련 부서 담당자 등을 CC에 포함할 수 있습니다. 없으면 비워두세요."},
    {"field_key": "email_cc", "guide_level": 2,
     "guide_text": "참조 대상. 상사나 관련 담당자. 없으면 빈칸."},
    {"field_key": "email_cc", "guide_level": 1,
     "guide_text": "CC"},

    # email_subject
    {"field_key": "email_subject", "guide_level": 3,
     "guide_text": "이메일 제목을 영문으로 작성하세요. 무역 이메일 제목은 간결하고 핵심을 담아야 합니다. 예: 'RE: Price Inquiry for Stainless Steel Frying Pan', 'Shipping Advice - Order No. PO-2026-001'. 회신 시 RE:, 전달 시 FW: 접두어를 사용합니다."},
    {"field_key": "email_subject", "guide_level": 2,
     "guide_text": "영문 제목. 간결+핵심. RE:/FW: 접두어 필요시 사용."},
    {"field_key": "email_subject", "guide_level": 1,
     "guide_text": "영문 제목"},

    # email_body
    {"field_key": "email_body", "guide_level": 3,
     "guide_text": "이메일 본문을 영문으로 작성하세요. 비즈니스 이메일 구조: (1) 인사말 Dear Mr./Ms. + 이름, (2) 용건 핵심 문장, (3) 상세 내용 (무역 용어 활용), (4) 마무리 (기대/요청), (5) 서명 Best regards + 이름/직함/회사. Incoterms, 결제조건, 서류명 등 무역 전문 용어를 정확히 사용하세요."},
    {"field_key": "email_body", "guide_level": 2,
     "guide_text": "영문 본문. Dear~, 용건, 상세, 마무리, Best regards 구조. 무역 용어 활용."},
    {"field_key": "email_body", "guide_level": 1,
     "guide_text": "영문 본문 작성"},

    # email_attachment
    {"field_key": "email_attachment", "guide_level": 3,
     "guide_text": "첨부 파일명을 기재하세요. 이메일에 첨부할 서류가 있으면 파일명을 입력합니다. 예: 'PI_2026_001.pdf', 'Shipping_Documents.zip'. 첨부할 서류가 없으면 비워두세요."},
    {"field_key": "email_attachment", "guide_level": 2,
     "guide_text": "첨부 파일명. 없으면 빈칸."},
    {"field_key": "email_attachment", "guide_level": 1,
     "guide_text": "첨부파일"},
]


# ============================================================
# 2. 20가지 이메일 상황 시나리오
# ============================================================

def _fb(normal_text, minor_text, major_text, sender="김과장"):
    return {
        "normal": {"from": sender, "text": normal_text},
        "minor_error": {"from": sender, "text": minor_text},
        "major_error": {"from": sender, "text": major_text},
    }


def _sc(sub_id, name, text, to, cc, subject, body, attachment, feedbacks, ref_docs=None):
    """시나리오 dict 생성 헬퍼."""
    return {
        "task_id": TASK_ID,
        "sub_task_id": sub_id,
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": name,
        "scenario_text": text,
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": None,
        "task_specific_data": {"email_situation": sub_id, "email_situation_name": name},
        "reference_docs": ref_docs or [],
        "answer_keys": {
            "email_to": to,
            "email_cc": cc,
            "email_subject": subject,
            "email_body": body,
            "email_attachment": attachment,
        },
        "events": None,
        "feedbacks": feedbacks,
    }


# sub_task_id 매핑 (DB sub_tasks 테이블 기준)
# EMAIL_SUB_01~20 → 각 시나리오

EMAIL_SCENARIOS = [
    # ── 1. 첫 거래 제안 (Cold Email) ──
    _sc(
        "EMAIL_SUB_01", "첫 거래 제안 (Cold Email)",
        "김과장이 '베트남 바이어가 우리 프라이팬 제품에 대해 문의 이메일을 보냈어요. 영문으로 회신해주세요. 제품 정보랑 카탈로그 보내준다고 하면 돼요'라고 지시했다.",
        to="nguyen.trung@vnhome.com.vn",
        cc="",
        subject="RE: Inquiry about Stainless Steel Frying Pan",
        body=(
            "Dear Mr. Nguyen,\n\n"
            "Thank you for your interest in our products. We are pleased to introduce our stainless steel frying pan "
            "(Model HK-FP28, 28cm, Non-stick Coating).\n\n"
            "Please find attached our product catalog with detailed specifications and FOB Busan pricing.\n\n"
            "Should you have any questions or require samples, please do not hesitate to contact us.\n\n"
            "Best regards,\n"
            "[Your Name]\nExport Team\nHansung Kitchenware Co., Ltd."
        ),
        attachment="Product_Catalog_2026.pdf",
        feedbacks=_fb(
            "회신 잘 작성했어요. 비즈니스 톤도 좋고 제품 정보도 잘 담겼네요.",
            "대체로 괜찮은데, 인사말이나 마무리 부분을 좀 더 격식 있게 다듬어보세요.",
            "이메일 구조가 많이 부족해요. Dear로 시작하고 Best regards로 끝내는 기본 형식부터 맞춰주세요.",
        ),
    ),

    # ── 2. 가격 문의 답변 ──
    _sc(
        "EMAIL_SUB_02", "가격 문의 답변",
        "바이어가 제품 가격을 문의했다. FOB Busan 기준 단가, MOQ, 납기를 포함하여 영문으로 회신하라.",
        to="buyer@importco.com", cc="",
        subject="RE: Price Inquiry - Stainless Steel Cookware",
        body=(
            "Dear Sir/Madam,\n\nThank you for your inquiry regarding our stainless steel cookware.\n\n"
            "We are pleased to quote as follows:\n"
            "- Product: Stainless Steel Frying Pan 28cm (HK-FP28)\n"
            "- Unit Price: USD 8.50/PC, FOB Busan\n- MOQ: 1,000 PCS\n"
            "- Delivery: Within 30 days after order confirmation\n- Payment: T/T or L/C at sight\n\n"
            "This quotation is valid for 30 days. We look forward to your favorable reply.\n\n"
            "Best regards,\n[Your Name]\nExport Team"
        ),
        attachment="",
        feedbacks=_fb("가격 정보가 잘 정리됐어요. FOB, MOQ, 납기까지 빠짐없이 넣었네요.",
                      "가격 정보는 괜찮은데, 결제조건이나 유효기간을 추가하면 더 좋겠어요.",
                      "가격 이메일인데 핵심 정보(단가, 인코텀즈, MOQ)가 빠졌어요. 다시 작성해주세요."),
    ),

    # ── 3. 견적서(PI) 발송 ──
    _sc(
        "EMAIL_SUB_03", "견적서(PI) 발송",
        "네고 완료된 바이어에게 PI를 작성해서 보내야 한다. PI 번호, 주요 조건을 본문에 명시하고 첨부하라.",
        to="procurement@buyer.com", cc="",
        subject="Proforma Invoice No. PI-2026-015",
        body=(
            "Dear Mr. Kim,\n\nAs per our negotiation, we are pleased to send you the Proforma Invoice "
            "No. PI-2026-015 for the following order:\n\n"
            "- Product: Stainless Steel Frying Pan 28cm (HK-FP28)\n- Quantity: 2,000 PCS\n"
            "- Unit Price: USD 8.50/PC\n- Total Amount: USD 17,000.00\n"
            "- Terms: CIF Ho Chi Minh City\n- Payment: L/C at sight\n"
            "- Delivery: Within 45 days after L/C receipt\n\n"
            "Please review and confirm at your earliest convenience.\n\nBest regards,\n[Your Name]\nExport Team"
        ),
        attachment="PI-2026-015.pdf",
        feedbacks=_fb("PI 송부 이메일 잘 작성했어요. 주요 조건이 본문에도 잘 정리됐네요.",
                      "PI 내용은 괜찮은데, 결제조건이나 납기 관련 문구를 좀 더 명확하게 적어보세요.",
                      "PI 번호나 주요 거래조건이 누락됐어요. PI 송부 이메일이면 핵심 정보를 본문에 요약해야 해요."),
    ),

    # ── 4. 가격 네고 대응 ──
    _sc(
        "EMAIL_SUB_04", "가격 네고 대응",
        "바이어가 10% 할인을 요청했다. 5% 할인 역제안과 함께 대량 주문 시 추가 할인 가능성을 제시하라.",
        to="procurement@buyer.com", cc="",
        subject="RE: Price Negotiation - Stainless Steel Cookware",
        body=(
            "Dear Mr. Kim,\n\nThank you for your interest in placing a large order.\n\n"
            "While we are unable to offer a 10% discount due to the current raw material costs, "
            "we would like to propose the following:\n\n"
            "- 5% discount on your initial order of 2,000 PCS: USD 8.075/PC (from USD 8.50)\n"
            "- Additional 2% discount for orders exceeding 5,000 PCS in the next 12 months\n"
            "- Free sample provision for any new product development\n\n"
            "We believe this is a competitive offer that reflects our commitment to building "
            "a long-term partnership.\n\nBest regards,\n[Your Name]\nExport Team"
        ),
        attachment="",
        feedbacks=_fb("네고 대응이 잘 됐어요. 역제안 금액도 구체적이고 추가 혜택도 제시했네요.",
                      "역제안은 했는데, 구체적인 할인 금액이나 조건을 더 명확히 적어보세요.",
                      "가격 네고인데 역제안 없이 거절만 하면 거래가 끊겨요. 대안을 제시해주세요."),
    ),

    # ── 5. 발주(PO) 확인 회신 ──
    _sc(
        "EMAIL_SUB_05", "발주(PO) 확인 회신",
        "바이어로부터 PO를 받았다. 주문 접수 확인 이메일을 보내고, 생산 착수 예정임을 알려라.",
        to="order@buyer.com", cc="",
        subject="RE: Purchase Order No. PO-2026-088 - Order Confirmation",
        body=(
            "Dear Ms. Tanaka,\n\nWe acknowledge receipt of your Purchase Order No. PO-2026-088 "
            "and confirm the order as follows:\n\n"
            "- Product: Premium Sheet Mask Set (10 types x 100ea)\n- Quantity: 5,000 sets\n"
            "- Amount: USD 32,000.00\n- Shipment: FOB Busan, by April 30, 2026\n\n"
            "Production will commence immediately and we will keep you informed of the progress.\n\n"
            "Thank you for your order.\n\nBest regards,\n[Your Name]\nExport Team"
        ),
        attachment="Order_Confirmation_PO-2026-088.pdf",
        feedbacks=_fb("주문 확인 이메일 잘 작성했어요. PO 번호 언급하고 주요 내용 확인까지 완벽해요.",
                      "PO 번호는 넣었는데, 선적 예정일이나 생산 일정 안내가 빠졌어요. 추가해보세요.",
                      "주문 확인 이메일인데 PO 번호도, 주문 내용 확인도 없어요. 기본부터 다시 해주세요."),
    ),

    # ── 6. 선적 지연 통보 ──
    _sc(
        "EMAIL_SUB_06", "선적 지연 통보",
        "원자재 수급 문제로 선적이 2주 지연된다. 바이어에게 사과하고 변경된 일정을 안내하라.",
        to="order@buyer.com", cc="",
        subject="Shipment Delay Notice - Order No. PO-2026-088",
        body=(
            "Dear Ms. Tanaka,\n\nWe regret to inform you that the shipment of Order No. PO-2026-088 "
            "will be delayed by approximately 2 weeks due to a raw material supply issue.\n\n"
            "Revised schedule:\n- Original shipment date: April 15, 2026\n"
            "- Revised shipment date: April 30, 2026\n- Revised ETA: May 5, 2026\n\n"
            "We sincerely apologize for the inconvenience and are making every effort to minimize the delay.\n\n"
            "Best regards,\n[Your Name]\nExport Team"
        ),
        attachment="",
        feedbacks=_fb("납기 지연 통보가 잘 됐어요. 사유, 변경 일정, 사과까지 갖췄네요.",
                      "지연 사유는 있는데, 구체적인 변경 일정이 빠졌어요.",
                      "납기 지연을 알리면서 새로운 일정도 사유도 없으면 바이어가 답답해요. 다시 작성하세요."),
    ),

    # ── 7. 선적서류 송부 ──
    _sc(
        "EMAIL_SUB_07", "선적서류 송부",
        "네고 은행에 제출할 서류 사본을 바이어에게도 송부해야 한다. 서류 목록을 명시하라.",
        to="import@buyer.com", cc="",
        subject="Shipping Documents - L/C No. LC-VN-2026-0045",
        body=(
            "Dear Mr. Nguyen,\n\nPlease find attached the copies of shipping documents for "
            "L/C No. LC-VN-2026-0045:\n\n"
            "1. Commercial Invoice (CI-2026-018)\n2. Packing List (PL-2026-018)\n"
            "3. Bill of Lading (BSPUS260401) - 3/3 Full Set\n4. Certificate of Origin (AK Form)\n"
            "5. Insurance Certificate\n\n"
            "Original documents have been submitted to the negotiating bank for payment processing.\n\n"
            "Please confirm receipt of these documents.\n\nBest regards,\n[Your Name]\nExport Team"
        ),
        attachment="Shipping_Documents_LC-VN-2026-0045.zip",
        feedbacks=_fb("서류 송부 이메일 잘 작성했어요. 서류 목록도 명확하고 L/C 번호도 넣었네요.",
                      "서류 목록은 있는데, L/C 번호를 명시하고 원본은 은행에 제출했다는 안내를 추가하면 좋겠어요.",
                      "서류 송부 이메일인데 어떤 서류를 보내는지 목록이 없어요. 서류명을 전부 나열해주세요."),
    ),

    # ── 8. 대금 결제 요청 ──
    _sc(
        "EMAIL_SUB_08", "대금 결제 요청",
        "T/T 건으로 선적 후 30일이 지났는데 대금 입금이 안 됐다. 정중하게 대금 지급을 요청하라.",
        to="finance@buyer.com", cc="",
        subject="Payment Reminder - Invoice No. CI-2026-018",
        body=(
            "Dear Mr. Nguyen,\n\nWe hope this email finds you well.\n\n"
            "We would like to bring to your attention that the payment for Invoice No. CI-2026-018 "
            "(USD 17,000.00) is now 30 days past due.\n\n"
            "We kindly request that you arrange the remittance at your earliest convenience. "
            "Please find attached the invoice copy for your reference.\n\n"
            "If the payment has already been made, please disregard this notice and share the "
            "remittance confirmation.\n\nBest regards,\n[Your Name]\nExport Team"
        ),
        attachment="CI-2026-018.pdf",
        feedbacks=_fb("대금 독촉을 정중하면서도 명확하게 작성했어요. 금액, 기한, 송장번호 다 있네요.",
                      "독촉 톤은 괜찮은데, 인보이스 번호나 금액이 빠졌어요.",
                      "대금 독촉인데 얼마를 언제까지 내라는 내용이 없으면 효과가 없어요. 다시 작성하세요."),
    ),

    # ── 9. 클레임 접수 및 초기 대응 ──
    _sc(
        "EMAIL_SUB_09", "클레임 접수 및 초기 대응",
        "바이어가 품질 클레임을 제기했다. 접수 확인 이메일을 보내고, 조사 후 회신하겠다고 안내하라.",
        to="quality@buyer.com", cc="",
        subject="RE: Quality Claim - Order No. PO-2026-055",
        body=(
            "Dear Mr. Park,\n\nWe acknowledge receipt of your quality claim regarding Order No. PO-2026-055.\n\n"
            "We sincerely apologize for any inconvenience this may have caused. We have initiated "
            "an immediate investigation with our quality control team.\n\n"
            "We will provide you with a detailed response within 5 business days.\n\n"
            "In the meantime, please provide any additional photos or documentation that may help "
            "our investigation.\n\nBest regards,\n[Your Name]\nExport Team"
        ),
        attachment="",
        feedbacks=_fb("클레임 접수 확인이 잘 작성됐어요. 사과, 조사 진행, 회신 일정까지 갖췄네요.",
                      "접수 확인은 했는데, 구체적인 회신 일정이나 조사 진행 안내가 부족해요.",
                      "클레임 이메일에 사과도 없고 후속 조치 안내도 없으면 바이어 신뢰를 잃어요."),
    ),

    # ── 10. 품질 이슈 해결 제안 ──
    _sc(
        "EMAIL_SUB_10", "품질 이슈 해결 제안",
        "품질 클레임 조사가 완료되었다. 대체품 발송 또는 할인(Credit Note)으로 해결을 제안하라.",
        to="quality@buyer.com", cc="",
        subject="RE: Quality Claim Resolution - Order No. PO-2026-055",
        body=(
            "Dear Mr. Park,\n\nFollowing our investigation into the quality claim for Order No. PO-2026-055, "
            "we would like to propose the following resolution:\n\n"
            "Option 1: Replacement shipment of 200 PCS at our expense, delivery within 2 weeks.\n"
            "Option 2: Credit Note for USD 1,700.00 to be applied to your next order.\n\n"
            "We have implemented additional quality inspection measures to prevent recurrence.\n\n"
            "Please let us know which option you prefer.\n\nBest regards,\n[Your Name]\nExport Team"
        ),
        attachment="Quality_Inspection_Report_PO-2026-055.pdf",
        feedbacks=_fb("클레임 해결 제안이 훌륭해요. 두 가지 옵션 제시하고 재발 방지까지 언급했네요.",
                      "해결 제안은 있는데, 구체적인 금액이나 일정이 빠졌어요.",
                      "클레임 해결인데 구체적인 보상 방안이 없어요. 대체품이든 할인이든 명확하게 제시해야 해요."),
    ),

    # ── 11. 포워더에게 Booking 요청 ──
    _sc(
        "EMAIL_SUB_11", "포워더에게 Booking 요청",
        "선적을 위해 포워더(운송사)에게 선박 Booking을 요청하는 이메일을 작성하라.",
        to="booking@forwarder.co.kr", cc="",
        subject="Booking Request - Busan to Ho Chi Minh City, April 2026",
        body=(
            "Dear Sir/Madam,\n\nWe would like to request a booking for the following shipment:\n\n"
            "- Shipper: Hansung Kitchenware Co., Ltd.\n- POL: Busan, Korea\n"
            "- POD: Ho Chi Minh City, Vietnam\n- Cargo: Stainless Steel Cookware, 20 CTNS\n"
            "- Gross Weight: 2,000 KG / 3.50 CBM\n- Preferred ETD: April 1, 2026\n"
            "- Freight Terms: Prepaid\n\nPlease advise available vessel schedule and freight rate.\n\n"
            "Best regards,\n[Your Name]\nExport Team"
        ),
        attachment="",
        feedbacks=_fb("Booking 요청이 잘 됐어요. 출발항, 도착항, 화물 정보까지 빠짐없이 넣었네요.",
                      "요청은 했는데, 화물 중량이나 CBM 정보를 추가하면 포워더가 바로 견적 낼 수 있어요.",
                      "Booking 요청인데 화물 정보가 거의 없어요. POL, POD, 중량, 희망 ETD를 넣어주세요."),
    ),

    # ── 12. B/L Amendment 요청 ──
    _sc(
        "EMAIL_SUB_12", "B/L Amendment 요청",
        "발행된 B/L에 오류가 있다. 선사에 수정을 요청하는 이메일을 작성하라.",
        to="doc@shippingline.com", cc="",
        subject="B/L Amendment Request - B/L No. BSPUS260401",
        body=(
            "Dear Sir/Madam,\n\nWe would like to request the following amendment to B/L No. BSPUS260401:\n\n"
            "1. Consignee: 'VN Home Supplies' → 'VN Home Supplies Co., Ltd.'\n"
            "2. Description: Add 'Non-stick Coating' after 'Stainless Steel Frying Pan 28cm'\n\n"
            "All other details remain unchanged. Please issue the corrected B/L at your earliest convenience.\n\n"
            "We apologize for any inconvenience caused.\n\nBest regards,\n[Your Name]\nExport Team"
        ),
        attachment="",
        feedbacks=_fb("B/L 수정 요청이 명확해요. 수정 전후 내용이 잘 대비되어 있네요.",
                      "수정 요청은 했는데, B/L 번호와 수정 전후 내용을 더 명확히 적어보세요.",
                      "B/L 수정인데 어떤 항목을 어떻게 바꿔야 하는지 안 써있어요. 구체적으로 적어주세요."),
    ),

    # ── 13. 전시회 참관 후 팔로업 ──
    _sc(
        "EMAIL_SUB_13", "전시회 참관 후 팔로업",
        "전시회에서 만난 잠재 바이어에게 팔로업 이메일을 보내라. 만남 감사와 제품 정보를 전달하라.",
        to="visitor@potential-buyer.com", cc="",
        subject="Follow-up from Canton Fair 2026 - Hansung Kitchenware",
        body=(
            "Dear Mr. Wang,\n\nIt was a pleasure meeting you at the Canton Fair 2026 (Booth K15-K17).\n\n"
            "As discussed, we are a leading manufacturer of premium stainless steel cookware in Korea. "
            "Please find attached our product catalog and price list for your review.\n\n"
            "We are confident our products would be an excellent fit for your market. "
            "We would be happy to arrange sample shipment if you are interested.\n\n"
            "Looking forward to the opportunity to work together.\n\nBest regards,\n[Your Name]\nExport Team"
        ),
        attachment="Product_Catalog_Pricelist_2026.pdf",
        feedbacks=_fb("전시회 팔로업이 잘 됐어요. 만남 장소 언급하고 다음 단계도 제안했네요.",
                      "팔로업은 했는데, 어떤 전시회에서 만났는지 구체적으로 언급하면 더 좋겠어요.",
                      "팔로업인데 언제 어디서 만났는지도, 제품 정보도 없어요. 다시 작성하세요."),
    ),

    # ── 14. 신규 제품 소개 ──
    _sc(
        "EMAIL_SUB_14", "신규 제품 소개",
        "신제품이 출시되었다. 기존 바이어에게 신제품 정보를 소개하고 샘플 요청을 유도하라.",
        to="buyer@importco.com", cc="",
        subject="New Product Launch - Premium Non-stick Wok",
        body=(
            "Dear Valued Customer,\n\nWe are excited to announce the launch of our new product:\n\n"
            "Premium Non-stick Wok (Model HK-WK32)\n- Size: 32cm diameter\n"
            "- Material: 3-ply stainless steel with ceramic non-stick coating\n"
            "- Feature: Induction compatible, PFOA-free\n\n"
            "Free samples are available upon request. Please let us know if you are interested.\n\n"
            "Best regards,\n[Your Name]\nExport Team"
        ),
        attachment="HK-WK32_Product_Brochure.pdf",
        feedbacks=_fb("신제품 소개가 잘 됐어요. 제품 특징이 명확하고 샘플 요청도 유도했네요.",
                      "제품 소개는 괜찮은데, 기존 제품 대비 차별점을 추가하면 더 좋겠어요.",
                      "신제품 소개인데 제품 정보가 거의 없어요. 스펙, 특징을 넣어주세요."),
    ),

    # ── 15. 납기 확인 요청 ──
    _sc(
        "EMAIL_SUB_15", "납기 확인 요청",
        "바이어가 납기를 재확인해달라고 했다. 현재 생산 현황과 예상 선적일을 안내하라.",
        to="order@buyer.com", cc="",
        subject="RE: Delivery Schedule Confirmation - PO-2026-088",
        body=(
            "Dear Ms. Tanaka,\n\nThank you for your inquiry regarding the delivery schedule.\n\n"
            "Current production status for PO-2026-088:\n"
            "- Production progress: 80% completed\n- Estimated completion: April 10, 2026\n"
            "- Expected shipment date: April 15, 2026\n- Expected ETA: April 20, 2026\n\n"
            "We are on track to meet the agreed delivery schedule. "
            "We will send you the shipping advice once the shipment is made.\n\n"
            "Best regards,\n[Your Name]\nExport Team"
        ),
        attachment="",
        feedbacks=_fb("납기 확인이 잘 됐어요. 생산 현황, 예상 선적일, ETA까지 구체적이네요.",
                      "납기 정보는 있는데, 생산 현황이나 예상 일정을 좀 더 구체적으로 적어보세요.",
                      "납기 확인인데 언제 선적되는지 기본 정보가 없어요. 다시 작성하세요."),
    ),

    # ── 16. L/C 조건 수정 요청 ──
    _sc(
        "EMAIL_SUB_16", "L/C 조건 수정 요청",
        "바이어가 개설한 L/C에 오류가 있다. 최종선적일, 수익자명 등 수정을 요청하라.",
        to="trade@buyer.com", cc="",
        subject="L/C Amendment Request - L/C No. LC-VN-2026-0045",
        body=(
            "Dear Mr. Nguyen,\n\nWe have reviewed L/C No. LC-VN-2026-0045 and found the following "
            "discrepancies that require amendment:\n\n"
            "1. Beneficiary name: 'Hansung Kitchenware Co.' → 'Hansung Kitchenware Co., Ltd.'\n"
            "2. Latest shipment date: April 15, 2026 → April 30, 2026 (as per contract)\n"
            "3. Partial shipment: 'Not Allowed' → 'Allowed'\n\n"
            "We kindly request you to instruct your bank to amend the above items. "
            "We cannot proceed with shipment until the amendments are completed.\n\n"
            "Best regards,\n[Your Name]\nExport Team"
        ),
        attachment="",
        feedbacks=_fb("L/C 수정 요청이 정확해요. 수정 항목을 현재값→수정값으로 명시한 게 좋아요.",
                      "수정 요청은 했는데, 수정 전후 내용을 더 명확하게 대비해서 적어보세요.",
                      "L/C 수정인데 어떤 항목을 어떻게 바꿔야 하는지 안 써있어요. 구체적으로 적어주세요."),
    ),

    # ── 17. 원산지증명서 요청 ──
    _sc(
        "EMAIL_SUB_17", "원산지확인서 발급 요청",
        "FTA 원산지증명서 발급을 위해 국내 공급업체에게 원산지확인서를 요청하는 이메일을 작성하라.",
        to="trade@supplier.co.kr", cc="",
        subject="Request for Certificate of Origin Confirmation - HS 7219.32",
        body=(
            "Dear Mr. Kim,\n\nWe are preparing the FTA Certificate of Origin for our export shipment "
            "to Vietnam and need the Origin Confirmation Certificate for the raw materials.\n\n"
            "Details:\n- Product: Stainless Steel Cold-rolled Sheet (STS304)\n"
            "- HS Code: 7219.32.1000\n- Applicable FTA: Korea-Vietnam FTA\n"
            "- Required PSR: CTH (Change in Tariff Heading)\n\n"
            "Please issue the Origin Confirmation Certificate by March 15, 2026.\n\n"
            "Thank you for your prompt attention.\n\nBest regards,\n[Your Name]\nExport Team"
        ),
        attachment="",
        feedbacks=_fb("원산지확인서 요청이 정확해요. HS코드, FTA, PSR 기준까지 명시했네요.",
                      "요청은 했는데, HS코드나 적용 FTA를 명시하면 공급업체가 더 빨리 처리할 수 있어요.",
                      "원산지확인서 요청인데 어떤 제품의 어떤 FTA용인지 안 써있으면 공급업체가 대응할 수 없어요."),
    ),

    # ── 18. Demurrage 연장 요청 ──
    _sc(
        "EMAIL_SUB_18", "Demurrage 연장 요청",
        "도착항에서 컨테이너 반출이 지연되고 있다. 선사에 Free Time 연장을 요청하라.",
        to="operation@shippingline.com", cc="",
        subject="Request for Demurrage Free Time Extension - Container CSLU1234567",
        body=(
            "Dear Sir/Madam,\n\nWe are writing to request an extension of the demurrage free time "
            "for the following container:\n\n"
            "- Container No.: CSLU1234567\n- B/L No.: BSPUS260401\n"
            "- Port of Discharge: Ho Chi Minh City\n- Current Free Time Expiry: April 10, 2026\n\n"
            "Due to customs clearance delays at the destination port, we kindly request an extension "
            "of 5 additional days (until April 15, 2026).\n\n"
            "We would appreciate your favorable consideration.\n\nBest regards,\n[Your Name]\nExport Team"
        ),
        attachment="",
        feedbacks=_fb("Demurrage 연장 요청이 잘 됐어요. 컨테이너 번호, 사유, 연장 기간까지 구체적이네요.",
                      "연장 요청은 했는데, 컨테이너 번호나 현재 Free Time을 명시하면 더 좋겠어요.",
                      "Demurrage 연장인데 무슨 컨테이너인지, 얼마나 연장이 필요한지 없어요. 다시 작성하세요."),
    ),

    # ── 19. 거래 종료/일시 중단 통보 ──
    _sc(
        "EMAIL_SUB_19", "거래 일시 중단 통보",
        "바이어 사정으로 거래가 일시 중단된다. 정중하게 중단 사유를 전하고 향후 재개 의사를 남겨라.",
        to="director@buyer.com", cc="",
        subject="Temporary Suspension of Business - Mutual Agreement",
        body=(
            "Dear Mr. Nguyen,\n\nWe understand the current market conditions in Vietnam have made it "
            "difficult to continue with regular orders at this time.\n\n"
            "We respect your decision to temporarily suspend our business arrangement and "
            "appreciate your transparency in communicating this matter.\n\n"
            "We remain ready to resume business whenever the market conditions improve. "
            "Our product lines and pricing will be updated, and we will keep you informed.\n\n"
            "Thank you for the partnership we have built, and we look forward to working together again.\n\n"
            "Best regards,\n[Your Name]\nExport Team"
        ),
        attachment="",
        feedbacks=_fb("중단 통보가 정중하고 전문적이에요. 재개 의사도 잘 남겼네요.",
                      "중단 통보는 했는데, 향후 재개 의사를 좀 더 적극적으로 표현하면 좋겠어요.",
                      "거래 중단인데 너무 사무적이에요. 관계 유지 의사를 표현해야 향후 거래가 가능해요."),
    ),

    # ── 20. 감사 인사 + 차기 거래 제안 ──
    _sc(
        "EMAIL_SUB_20", "감사 인사 + 차기 거래 제안",
        "첫 거래가 성공적으로 완료되었다. 바이어에게 감사 이메일을 보내고 향후 거래를 기대한다고 전하라.",
        to="director@buyer.com", cc="",
        subject="Thank You for the Successful Transaction",
        body=(
            "Dear Mr. Nguyen,\n\nWe would like to express our sincere gratitude for the successful "
            "completion of our first transaction (Order No. PO-2026-001).\n\n"
            "It has been a pleasure working with your team. We hope the products have met your expectations.\n\n"
            "We are committed to providing the highest quality products and look forward to "
            "building a long-term business relationship with VN Home Supplies.\n\n"
            "Please do not hesitate to contact us for any future requirements.\n\n"
            "Best regards,\n[Your Name]\nExport Team\nHansung Kitchenware Co., Ltd."
        ),
        attachment="",
        feedbacks=_fb("감사 이메일이 정중하고 전문적이에요. 향후 거래 기대도 잘 표현했네요.",
                      "감사 표현은 좋은데, 좀 더 구체적으로 어떤 거래 건이었는지 언급하면 더 좋겠어요.",
                      "감사 이메일인데 너무 짧거나 형식이 갖춰지지 않았어요. 비즈니스 톤으로 다시 작성하세요."),
    ),
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # 1. 기존 EMAIL_001 관련 데이터 삭제
        scenario_ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == TASK_ID)
        )).scalars().all()
        if scenario_ids:
            await db.execute(
                delete(TaskResult).where(TaskResult.scenario_id.in_(scenario_ids))
            )
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()
        print("기존 EMAIL_001 시나리오/가이드/매핑 삭제 완료")

        # 2. 가이드 텍스트 삽입
        for gt in EMAIL_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        await db.flush()
        print(f"TaskGuideTexts: {len(EMAIL_GUIDE_TEXTS)}개 추가 (5필드 x 3레벨)")

        # 3. 시나리오 삽입
        for s_data in EMAIL_SCENARIOS:
            db.add(Scenario(**s_data))
        await db.flush()
        print(f"Scenarios: {len(EMAIL_SCENARIOS)}개 추가 (20 상황)")

        await db.commit()

        # 4. 요약
        print(f"\n{TASK_ID} 무역 영문이메일 시딩 완료!")
        print(f"   TaskGuideTexts: {len(EMAIL_GUIDE_TEXTS)}개")
        print(f"   Scenarios: {len(EMAIL_SCENARIOS)}개 (20 상황)")
        print(f"\n시나리오 목록:")
        for s in EMAIL_SCENARIOS:
            print(f"   {s['sub_task_id']:28s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
