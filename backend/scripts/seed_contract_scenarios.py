"""Step 4.4: CONTRACT_001 시드 — 6 시나리오 + 45 가이드텍스트 + 4 필드매핑.

수출계약 검토 — ComparePanel(60%) + EmailEditorPanel(40%).
바이어가 보낸 계약서 초안(Draft)에 불리한 조항이 삽입되어 있음.
수출자(사용자) 입장에서 불리한 조항을 찾아 수정 요청 이메일 작성.
6종: 3 Tier × 2 Career (staff + manager).
실행: docker-compose exec backend python -m scripts.seed_contract_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "CONTRACT_001"

# ============================================================
# 1. 가이드 텍스트: 15 필드 × 3 레벨 = 45개
# ============================================================

GUIDE_TEXTS = [
    # contract_no
    {"field_key": "contract_no", "guide_level": 3,
     "guide_text": "계약서 번호를 확인하세요. 바이어가 보낸 Draft에 기재된 번호가 PI와 일치하는지 대조합니다. 형식은 보통 SC-연도-일련번호입니다."},
    {"field_key": "contract_no", "guide_level": 2,
     "guide_text": "Draft 계약번호. PI와 대조 확인."},
    {"field_key": "contract_no", "guide_level": 1,
     "guide_text": "계약번호 확인"},

    # contract_date
    {"field_key": "contract_date", "guide_level": 3,
     "guide_text": "계약 체결일을 확인하세요. 바이어 Draft에 기재된 날짜가 합리적인지 확인합니다. 너무 과거 날짜이면 유효기간 문제가 발생할 수 있습니다."},
    {"field_key": "contract_date", "guide_level": 2,
     "guide_text": "체결일 확인. 유효기간 문제 여부 점검."},
    {"field_key": "contract_date", "guide_level": 1,
     "guide_text": "날짜 확인"},

    # seller_name
    {"field_key": "seller_name", "guide_level": 3,
     "guide_text": "매도인(Seller) 회사명을 확인하세요. PI에 기재한 수출자명과 정확히 일치하는지 대조합니다. 영문 철자 하나라도 다르면 서류 불일치(Discrepancy)가 됩니다."},
    {"field_key": "seller_name", "guide_level": 2,
     "guide_text": "PI의 Exporter명과 대조. 영문 철자 정확히 일치 필요."},
    {"field_key": "seller_name", "guide_level": 1,
     "guide_text": "PI 대조"},

    # buyer_name
    {"field_key": "buyer_name", "guide_level": 3,
     "guide_text": "매수인(Buyer) 회사명을 확인하세요. PI에 기재한 바이어명과 일치하는지 대조합니다. 바이어가 관계사나 페이퍼 컴퍼니로 바꿔 넣는 경우가 있으니 주의하세요."},
    {"field_key": "buyer_name", "guide_level": 2,
     "guide_text": "PI의 Buyer명과 대조. 관계사/대체업체 변경 여부 확인."},
    {"field_key": "buyer_name", "guide_level": 1,
     "guide_text": "PI 대조"},

    # product_name
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "품명을 확인하세요. PI에 기재한 품명, 모델번호, 규격과 정확히 일치하는지 대조합니다. 품명이 축약되거나 모델번호가 빠져있으면 분쟁 시 불리합니다."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "PI 품명/모델/규격 대조. 축약 또는 누락 주의."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "PI 대조"},

    # hs_code
    {"field_key": "hs_code", "guide_level": 3,
     "guide_text": "HS코드를 확인하세요. PI에 기재한 HS코드와 일치하는지 대조합니다. 계약서상 HS코드가 다르면 관세율, FTA 혜택, 수출입 규제에 영향을 줄 수 있습니다."},
    {"field_key": "hs_code", "guide_level": 2,
     "guide_text": "PI HS코드 대조. 관세/FTA 혜택 영향 유의."},
    {"field_key": "hs_code", "guide_level": 1,
     "guide_text": "PI 대조"},

    # quantity
    {"field_key": "quantity", "guide_level": 3,
     "guide_text": "수량을 확인하세요. PI와 동일한 수량인지 대조합니다. 바이어가 수량을 임의로 변경하는 경우가 있습니다. 단위(PCS, SET, KG 등)도 일치하는지 확인하세요."},
    {"field_key": "quantity", "guide_level": 2,
     "guide_text": "PI 수량 대조. 단위(PCS/SET/KG) 일치 확인."},
    {"field_key": "quantity", "guide_level": 1,
     "guide_text": "PI 대조"},

    # unit_price
    {"field_key": "unit_price", "guide_level": 3,
     "guide_text": "단가를 확인하세요. PI에 합의된 단가와 일치하는지 대조합니다. 네고 과정에서 합의되지 않은 할인이 반영되어 있는지 주의하세요."},
    {"field_key": "unit_price", "guide_level": 2,
     "guide_text": "PI 합의 단가 대조. 미합의 할인 반영 여부 확인."},
    {"field_key": "unit_price", "guide_level": 1,
     "guide_text": "PI 대조"},

    # total_amount
    {"field_key": "total_amount", "guide_level": 3,
     "guide_text": "총 금액은 수량 x 단가로 자동 계산됩니다. 계약서 Draft의 금액이 계산값과 일치하는지 확인하세요. 소수점 이하 처리 방식도 확인합니다."},
    {"field_key": "total_amount", "guide_level": 2,
     "guide_text": "수량 x 단가 자동 계산. Draft 금액과 대조."},
    {"field_key": "total_amount", "guide_level": 1,
     "guide_text": "금액 확인"},

    # shipment_date
    {"field_key": "shipment_date", "guide_level": 3,
     "guide_text": "선적일을 확인하세요. 생산 리드타임을 고려하여 실현 가능한 일정인지 검토합니다. 바이어가 일방적으로 앞당기는 경우가 있으니 PI 조건과 대조하세요."},
    {"field_key": "shipment_date", "guide_level": 2,
     "guide_text": "생산 리드타임 고려. PI 조건 대조. 일방 변경 주의."},
    {"field_key": "shipment_date", "guide_level": 1,
     "guide_text": "선적일 확인"},

    # port_of_shipment
    {"field_key": "port_of_shipment", "guide_level": 3,
     "guide_text": "선적항을 확인하세요. 자사의 통상 선적항(부산항 등)과 일치하는지 확인합니다. 물류 여건에 맞지 않는 항구가 지정되어 있으면 비용이 증가합니다."},
    {"field_key": "port_of_shipment", "guide_level": 2,
     "guide_text": "자사 통상 선적항 확인. 물류 비용 고려."},
    {"field_key": "port_of_shipment", "guide_level": 1,
     "guide_text": "선적항 확인"},

    # port_of_destination
    {"field_key": "port_of_destination", "guide_level": 3,
     "guide_text": "목적항을 확인하세요. 바이어 소재지와 부합하는 항구인지, 인코텀즈(FOB/CIF 등)에 따라 비용 분담이 달라지니 확인합니다."},
    {"field_key": "port_of_destination", "guide_level": 2,
     "guide_text": "바이어 소재지 부합 여부. 인코텀즈별 비용 분담 확인."},
    {"field_key": "port_of_destination", "guide_level": 1,
     "guide_text": "목적항 확인"},

    # payment_terms
    {"field_key": "payment_terms", "guide_level": 3,
     "guide_text": "결제 조건을 확인하세요. PI에서 합의한 결제 조건(T/T, L/C 등)과 일치하는지 대조합니다. 바이어가 결제 조건을 유리하게 변경하는 경우(예: T/T → D/A, L/C at sight → usance 90 days)가 있으니 주의하세요."},
    {"field_key": "payment_terms", "guide_level": 2,
     "guide_text": "PI 결제조건 대조. T/T→D/A, at sight→usance 등 변경 주의."},
    {"field_key": "payment_terms", "guide_level": 1,
     "guide_text": "결제조건 확인"},

    # insurance
    {"field_key": "insurance", "guide_level": 3,
     "guide_text": "보험 조건을 확인하세요. FOB 조건이면 보험은 Buyer 부담이 원칙입니다. 'Seller shall bear insurance costs'로 되어 있으면 불리한 조항이므로 수정 요청해야 합니다. CIF이면 Seller가 보험 부담합니다."},
    {"field_key": "insurance", "guide_level": 2,
     "guide_text": "FOB=Buyer 부담, CIF=Seller 부담. 인코텀즈와 일치하는지 확인."},
    {"field_key": "insurance", "guide_level": 1,
     "guide_text": "보험 조건 확인"},

    # special_conditions
    {"field_key": "special_conditions", "guide_level": 3,
     "guide_text": "특별 조건(Special Conditions)을 꼼꼼히 검토하세요. 분쟁 해결 준거법, 중재지, 지연 페널티, 품질 클레임 기한, 면책 조항 등이 수출자에게 불리하게 작성되어 있지 않은지 확인합니다. 준거법은 한국법 또는 중립국(싱가포르/영국) 법이 유리합니다."},
    {"field_key": "special_conditions", "guide_level": 2,
     "guide_text": "준거법, 지연 페널티, 클레임 기한, 면책 조항 검토. 수출자 불리 여부 확인."},
    {"field_key": "special_conditions", "guide_level": 1,
     "guide_text": "특별 조건 검토"},
]

# ============================================================
# 2. 필드 매핑: PI_001 → CONTRACT_001 (reference)
# ============================================================

FIELD_MAPPINGS = [
    {"field_key": "seller_name",   "source_doc": "PI", "source_field": "exporter_name",  "highlight_color": "yellow"},
    {"field_key": "buyer_name",    "source_doc": "PI", "source_field": "buyer_name",     "highlight_color": "blue"},
    {"field_key": "product_name",  "source_doc": "PI", "source_field": "product_name",   "highlight_color": "green"},
    {"field_key": "payment_terms", "source_doc": "PI", "source_field": "incoterms",      "highlight_color": "orange"},
]

# ============================================================
# 3. Tier별 기본 데이터
# ============================================================

TIER_DATA = {
    "ncs": {
        "label": "베트남 주방용품",
        "seller": "Hansung Kitchenware Co., Ltd.",
        "seller_addr": "27 Gasan Digital 1-ro, Geumcheon-gu, Seoul 08505, Korea",
        "buyer": "Saigon Cookware Trading",
        "buyer_contact": "Tran Thi Lan",
        "buyer_addr": "456 Nguyen Hue Blvd, District 1, Ho Chi Minh City, Vietnam",
        "product": "Stainless Steel Frying Pan 28cm (Model: HK-FP28)",
        "hs_code": "7323.93.0000",
        "qty": 5000, "price": 8.50, "inco": "FOB",
        "pay": "T/T in advance",
        "port_ship": "Busan, Korea",
        "port_dest": "Ho Chi Minh City, Vietnam",
        "shipment_date": "2026-05-15",
        "fb_from": "김과장",
        "buyer_law_country": "Vietnam",
        "industry": None,
    },
    "large_corp": {
        "label": "중국 반도체",
        "seller": "CoreSemi Inc.",
        "seller_addr": "88 Pangyo-ro, Bundang-gu, Seongnam-si, Gyeonggi-do 13494, Korea",
        "buyer": "Beijing CloudServer Technology Co., Ltd.",
        "buyer_contact": "Li Jun",
        "buyer_addr": "Building 12, Zhongguancun Science Park, Haidian, Beijing 100190, China",
        "product": "DDR5 SDRAM 16GB Module (Model: CS-DDR5-16G)",
        "hs_code": "8542.32.0000",
        "qty": 100000, "price": 25.00, "inco": "CIF",
        "pay": "L/C at sight",
        "port_ship": "Busan, Korea",
        "port_dest": "Shanghai, China",
        "shipment_date": "2026-05-30",
        "fb_from": "이차장",
        "buyer_law_country": "China",
        "industry": "반도체",
    },
    "small_corp": {
        "label": "일본 화장품",
        "seller": "K-Beauty Lab Co., Ltd.",
        "seller_addr": "15 Seongsu-ro, Seongdong-gu, Seoul 04780, Korea",
        "buyer": "Tokyo Cosme Partners Inc.",
        "buyer_contact": "Tanaka Yuki",
        "buyer_addr": "3-5-7 Nihonbashi, Chuo-ku, Tokyo 103-0027, Japan",
        "product": "Premium Sheet Mask Set 10pcs (Model: KB-SM10)",
        "hs_code": "3304.99.0000",
        "qty": 10000, "price": 3.20, "inco": "FOB",
        "pay": "T/T after shipment",
        "port_ship": "Busan, Korea",
        "port_dest": "Tokyo, Japan",
        "shipment_date": "2026-05-20",
        "fb_from": "박대표",
        "buyer_law_country": "Japan",
        "industry": "화장품",
    },
}

# ============================================================
# 4. 불리한 조항 삽입 함수
# ============================================================

def _make_contract_draft(td, career):
    """
    PI 기준 정답 데이터에 바이어 측 불리한 조항을 삽입한 계약서 Draft 생성.

    staff: 명백한 불리 조항 4건 (쉽게 식별 가능)
    manager: 교묘한 불리 조항 5건 (실무 경험 필요)
    """
    total = td["qty"] * td["price"]

    # 기본 계약서 Draft 구조
    draft = {
        "contract_no": f"SC-2026-{td['label'][:2]}001",
        "contract_date": "2026-03-20",
        "seller": {
            "name": td["seller"],
            "address": td["seller_addr"],
        },
        "buyer": {
            "name": td["buyer"],
            "address": td["buyer_addr"],
        },
        "goods": {
            "description": td["product"],
            "hs_code": td["hs_code"],
            "quantity": td["qty"],
            "unit_price_usd": td["price"],
            "total_amount_usd": total,
        },
        "shipment": {
            "date": td["shipment_date"],
            "port_of_shipment": td["port_ship"],
            "port_of_destination": td["port_dest"],
        },
        "payment_terms": td["pay"],
        "insurance": "To be covered by Buyer" if td["inco"] == "FOB" else "To be covered by Seller (CIF)",
    }

    if career == "staff":
        # ── 사원급: 명백한 불리 조항 4건 ──
        draft["special_conditions"] = {
            "governing_law": (
                f"All disputes arising from this contract shall be governed by "
                f"and construed in accordance with the laws of {td['buyer_law_country']}."
            ),
            "late_delivery_penalty": (
                "In case of late delivery, Seller shall pay a penalty of 5% of "
                "the contract value per day of delay."
            ),
            "quality_claim_period": (
                "Any quality claims must be filed within 7 calendar days "
                "from the date of arrival at the port of destination."
            ),
            "insurance_clause": (
                "Seller shall bear all shipping insurance costs regardless "
                "of the trade terms."
            ),
        }
    else:  # manager
        # ── 과장급: 교묘한 불리 조항 5건 ──
        draft["special_conditions"] = {
            "governing_law": (
                f"This contract shall be governed by the laws of {td['buyer_law_country']}. "
                f"Any disputes shall be settled by arbitration at the "
                f"{td['buyer_law_country']} International Arbitration Center."
            ),
            "late_delivery_penalty": (
                "Late delivery penalty: 2% of contract value per week, "
                "with no cap on total penalty amount."
            ),
            "quality_claim_period": (
                "Buyer may raise quality claims within 14 days of arrival. "
                "Seller shall bear all return shipping costs and provide "
                "full replacement at no additional charge."
            ),
            "force_majeure": (
                "Force majeure events include but are not limited to: natural disasters, "
                "government actions, and market fluctuations. "
                "This clause applies exclusively to the Buyer."
            ),
            "price_adjustment": (
                "If raw material costs decrease by more than 5% after contract signing, "
                "Seller shall adjust the unit price proportionally."
            ),
        }

    return draft


def _correct_answers(td):
    """PI 기준 정답 데이터."""
    total = td["qty"] * td["price"]
    insurance_correct = "To be covered by Buyer" if td["inco"] == "FOB" else "To be covered by Seller (CIF)"
    return {
        "contract_no": f"SC-2026-{td['label'][:2]}001",
        "contract_date": "2026-03-20",
        "seller_name": td["seller"],
        "buyer_name": td["buyer"],
        "product_name": td["product"],
        "hs_code": td["hs_code"],
        "quantity": str(td["qty"]),
        "unit_price": str(td["price"]),
        "total_amount": str(total),
        "shipment_date": td["shipment_date"],
        "port_of_shipment": td["port_ship"],
        "port_of_destination": td["port_dest"],
        "payment_terms": td["pay"],
        "insurance": insurance_correct,
        "special_conditions": _correct_special_conditions(td),
    }


def _correct_special_conditions(td):
    """수출자에게 유리하거나 공정한 특별 조건(정답)."""
    return (
        "1. Governing Law: The laws of the Republic of Korea, or by mutual agreement, "
        "the laws of Singapore.\n"
        "2. Arbitration: Korean Commercial Arbitration Board (KCAB) or "
        "Singapore International Arbitration Centre (SIAC).\n"
        "3. Late Delivery Penalty: 0.5% of contract value per week, "
        "capped at 5% of total contract value.\n"
        "4. Quality Claim: Within 30 days from arrival at destination port. "
        "Inspector's report required.\n"
        "5. Force Majeure: Applies equally to both Seller and Buyer.\n"
        "6. Price: Fixed at the contracted price for the duration of this contract."
    )


# ============================================================
# 5. 피드백 생성
# ============================================================

def _feedbacks(who):
    return {
        "normal": {
            "from": who,
            "text": "계약서 검토 꼼꼼하게 잘 했네요. 불리한 조항 다 잡았어요. 수정 요청 이메일 보내겠습니다.",
        },
        "minor_error": {
            "from": who,
            "text": "대체로 잘 봤는데, 놓친 조항이 있어요. 특별 조건 부분을 다시 한 번 살펴보세요. 준거법이나 페널티 부분이요.",
        },
        "major_error": {
            "from": who,
            "text": "이 상태로 계약하면 문제 생겨요. 불리한 조항이 여러 개 남아있는데, 특히 준거법과 페널티 조항은 반드시 수정해야 합니다. 다시 검토해주세요.",
        },
    }


# ============================================================
# 6. 시나리오 6종 = 3 Tier × 2 Career (staff, manager)
# ============================================================

def _build_scenario_text(td, career):
    """Tier와 career에 따른 시나리오 브리핑 텍스트."""
    career_label = {"staff": "사원", "manager": "과장"}[career]

    if td["fb_from"] == "김과장":
        if career == "staff":
            return (
                f"한성키친웨어 수출팀. 베트남 바이어 {td['buyer']}에서 계약서 초안(Draft)이 왔다. "
                f"김과장: \"바이어가 계약서 초안을 보내왔어요. PI 조건대로 왔는지 확인하고, "
                f"특별 조건도 꼼꼼히 봐주세요. 수출자한테 불리한 조항이 있으면 "
                f"수정 요청 이메일 작성해서 저한테 보여주세요.\""
            )
        else:
            return (
                f"한성키친웨어 수출팀. {td['buyer']}에서 계약서 수정본(2차 Draft)이 왔다. "
                f"김과장: \"바이어가 수정한 계약서인데, 이전보다 교묘하게 바꿔놨어요. "
                f"특별 조건을 꼼꼼히 비교해보세요. 법률 검토 수준으로 확인해야 합니다. "
                f"문제 있는 조항은 수정 근거와 함께 이메일 작성해주세요.\""
            )

    elif td["fb_from"] == "이차장":
        if career == "staff":
            return (
                f"코어세미 해외영업팀. {td['buyer']}의 Li Jun VP가 계약서 초안을 보내왔다. "
                f"이차장: \"바이어가 계약서 Draft를 보냈어. PI에서 합의한 조건대로 작성됐는지 "
                f"하나하나 대조해봐. 특별 조건 부분은 특히 주의해서 봐야 해. "
                f"수정 사항 있으면 이메일로 정리해.\""
            )
        else:
            return (
                f"코어세미 해외영업팀. {td['buyer']}의 Li Jun VP가 수정 계약서를 보내왔다. "
                f"이차장: \"대기업 바이어라 계약 조건이 세밀해. 준거법, 중재, 페널티, "
                f"가격 조정 조항까지 전부 확인해. 우리한테 불리한 조항은 "
                f"대안을 포함해서 수정 요청 이메일 작성해 줘.\""
            )

    else:  # 박대표
        if career == "staff":
            return (
                f"K-뷰티랩. 일본 바이어 {td['buyer']}의 Tanaka Yuki가 계약서 초안을 보냈다. "
                f"박대표: \"일본 바이어가 계약서를 보내왔는데, PI 조건이랑 맞는지 확인해줘. "
                f"우리한테 불리한 조항이 있을 수 있으니까 특별 조건 부분 잘 봐. "
                f"수정할 부분 있으면 이메일로 정리해서 줘.\""
            )
        else:
            return (
                f"K-뷰티랩. {td['buyer']}에서 수정 계약서(2차)를 보내왔다. "
                f"박대표: \"일본 바이어가 수정본을 보냈는데, 일본 쪽 법률팀이 관여한 것 같아. "
                f"준거법, 불가항력, 가격 조정 조항 등 세밀하게 봐야 해. "
                f"우리 입장에서 수용 불가한 조항은 대안 제시하면서 이메일 써줘.\""
            )


def _build_scenarios():
    scenarios = []
    for tier, td in TIER_DATA.items():
        for career in ["staff", "manager"]:
            diff = {"staff": 2, "manager": 4}[career]
            tp = career == "manager"
            draft = _make_contract_draft(td, career)
            total = td["qty"] * td["price"]

            # PI 참조 데이터
            pi_ref = {
                "pi_no": f"PI-2026-{td['label'][:2]}001",
                "pi_date": "2026-03-10",
                "exporter_name": td["seller"],
                "exporter_address": td["seller_addr"],
                "buyer_name": td["buyer"],
                "buyer_address": td["buyer_addr"],
                "product_name": td["product"],
                "hs_code": td["hs_code"],
                "quantity": td["qty"],
                "unit_price": td["price"],
                "total_amount": total,
                "incoterms": td["inco"],
                "payment_terms": td["pay"],
                "validity_date": "2026-04-10",
            }

            career_label = {"staff": "사원", "manager": "과장"}[career]

            events = None
            if tp:
                events = [
                    {"trigger": "on_load", "type": "time_pressure",
                     "text": f"{td['fb_from']}: \"바이어가 내일까지 계약서 확정하자고 합니다. 오늘 중으로 검토 마쳐주세요.\"",
                     "requires_response": False},
                ]

            scenarios.append({
                "task_id": TASK_ID,
                "tier": tier,
                "career_level": career,
                "scenario_name": f"수출계약 검토 — {td['label']} ({career_label})",
                "scenario_text": _build_scenario_text(td, career),
                "situation_from": "buyer",
                "time_pressure": tp,
                "difficulty": diff,
                "version": "1.0",
                "industry": td["industry"],
                "task_specific_data": {
                    "review_type": "contract_draft",
                    "draft_version": 1 if career == "staff" else 2,
                    "buyer_contact": td["buyer_contact"],
                    "incoterms": td["inco"],
                    "unfavorable_clauses_count": 4 if career == "staff" else 5,
                },
                "reference_docs": [
                    {"doc_type": "CONTRACT_DRAFT", "doc_name": f"Sales Contract Draft (from {td['buyer']})",
                     "data": draft},
                    {"doc_type": "PI", "doc_name": f"Proforma Invoice {pi_ref['pi_no']}",
                     "data": pi_ref},
                ],
                "answer_keys": _correct_answers(td),
                "events": events,
                "feedbacks": _feedbacks(td["fb_from"]),
            })
    return scenarios


SCENARIOS = _build_scenarios()

# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 삭제 ──
        ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == TASK_ID)
        )).scalars().all()
        if ids:
            await db.execute(delete(TaskResult).where(TaskResult.scenario_id.in_(ids)))
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()

        # ── 2. 가이드 텍스트 ──
        for gt in GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        await db.flush()

        # ── 3. 필드 매핑 ──
        for fm in FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        await db.flush()

        # ── 4. 시나리오 ──
        for s in SCENARIOS:
            db.add(Scenario(**s))
        await db.flush()

        await db.commit()
        print(f"[CONTRACT_001] 시딩 완료! "
              f"GuideTexts:{len(GUIDE_TEXTS)}, "
              f"FieldMappings:{len(FIELD_MAPPINGS)}, "
              f"Scenarios:{len(SCENARIOS)}")


if __name__ == "__main__":
    asyncio.run(seed())
