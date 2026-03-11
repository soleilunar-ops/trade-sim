"""Step 4.3: PI_001 시드 — 9 시나리오 + 42 가이드텍스트.

PI 작성 + 가격 네고 — FormPanel + ChatPanel.
9종: 3 Tier × 3 Career. ChatPanel 대화 트리 (가격 네고).
실행: docker-compose exec backend python -m scripts.seed_pi_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "PI_001"

# ============================================================
# 1. 가이드 텍스트: 14 필드 × 3 레벨 = 42개
# ============================================================
GUIDE_TEXTS = [
    {"field_key": "pi_no", "guide_level": 3, "guide_text": "PI 번호를 입력하세요. 회사 내부 채번 규칙에 따릅니다. 예: PI-2026-001. 연도-일련번호 형식이 일반적입니다."},
    {"field_key": "pi_no", "guide_level": 2, "guide_text": "회사 채번 규칙에 따른 PI 번호. 예: PI-2026-001."},
    {"field_key": "pi_no", "guide_level": 1, "guide_text": "PI 번호"},

    {"field_key": "pi_date", "guide_level": 3, "guide_text": "PI 발행일을 입력하세요. 바이어와 합의된 날짜 기준. YYYY-MM-DD 형식으로 기재합니다."},
    {"field_key": "pi_date", "guide_level": 2, "guide_text": "PI 발행일. YYYY-MM-DD 형식."},
    {"field_key": "pi_date", "guide_level": 1, "guide_text": "발행일"},

    {"field_key": "exporter_name", "guide_level": 3, "guide_text": "수출자(Seller) 회사명을 영문 정식명칭으로 입력하세요. 사업자등록증상 영문명 또는 대외 공식명을 사용합니다."},
    {"field_key": "exporter_name", "guide_level": 2, "guide_text": "수출자 영문 정식명칭. 사업자등록증 기준."},
    {"field_key": "exporter_name", "guide_level": 1, "guide_text": "수출자명"},

    {"field_key": "exporter_address", "guide_level": 3, "guide_text": "수출자 주소를 영문으로 입력하세요. 도로명주소 영문 표기 기준. L/C 거래 시 L/C상 beneficiary 주소와 일치해야 합니다."},
    {"field_key": "exporter_address", "guide_level": 2, "guide_text": "수출자 영문 주소. L/C 시 beneficiary 주소 일치 필요."},
    {"field_key": "exporter_address", "guide_level": 1, "guide_text": "수출자 주소"},

    {"field_key": "buyer_name", "guide_level": 3, "guide_text": "바이어(Buyer) 회사명을 입력하세요. 명함 또는 바이어 정보에서 확인한 정식 영문명을 사용합니다. 오타에 주의하세요."},
    {"field_key": "buyer_name", "guide_level": 2, "guide_text": "바이어 정식 영문명. 명함/거래 정보 기준."},
    {"field_key": "buyer_name", "guide_level": 1, "guide_text": "바이어명"},

    {"field_key": "buyer_address", "guide_level": 3, "guide_text": "바이어 주소를 영문으로 입력하세요. L/C 거래 시 applicant 주소와 일치해야 합니다. 명함이나 거래처 정보에서 확인합니다."},
    {"field_key": "buyer_address", "guide_level": 2, "guide_text": "바이어 영문 주소. L/C 시 applicant 주소 일치 필요."},
    {"field_key": "buyer_address", "guide_level": 1, "guide_text": "바이어 주소"},

    {"field_key": "product_name", "guide_level": 3, "guide_text": "품명을 영문으로 입력하세요. 모델번호, 규격, 재질 등을 포함합니다. L/C 거래 시 신용장상 description과 일치해야 합니다."},
    {"field_key": "product_name", "guide_level": 2, "guide_text": "품명 영문. 모델/규격/재질 포함. L/C description 일치 필요."},
    {"field_key": "product_name", "guide_level": 1, "guide_text": "품명"},

    {"field_key": "hs_code", "guide_level": 3, "guide_text": "HS코드 10자리를 입력하세요. 관세청 관세법령정보포털에서 확인 가능합니다. 형식: XXXX.XX.XXXX. 올바른 분류가 관세율과 FTA 혜택에 직접 영향합니다."},
    {"field_key": "hs_code", "guide_level": 2, "guide_text": "HS코드 10자리. 관세청 확인. FTA 혜택에 영향."},
    {"field_key": "hs_code", "guide_level": 1, "guide_text": "HS코드"},

    {"field_key": "quantity", "guide_level": 3, "guide_text": "수량을 입력하세요. 바이어와 협상한 수량입니다. 단위(PCS, SET, KG, MT 등)는 품목에 맞게 선택합니다."},
    {"field_key": "quantity", "guide_level": 2, "guide_text": "협상 수량. 단위(PCS/SET/KG/MT) 확인."},
    {"field_key": "quantity", "guide_level": 1, "guide_text": "수량"},

    {"field_key": "unit_price", "guide_level": 3, "guide_text": "단가를 USD 기준으로 입력하세요. 네고 결과 확정된 가격입니다. FOB/CIF 등 인코텀즈에 따라 포함 비용이 다르므로 주의하세요."},
    {"field_key": "unit_price", "guide_level": 2, "guide_text": "네고 확정 단가 (USD). 인코텀즈별 포함 비용 유의."},
    {"field_key": "unit_price", "guide_level": 1, "guide_text": "단가 (USD)"},

    {"field_key": "total_amount", "guide_level": 3, "guide_text": "총 금액은 수량 × 단가로 자동 계산됩니다. 금액이 맞는지 확인하세요. 통화는 USD 기준입니다."},
    {"field_key": "total_amount", "guide_level": 2, "guide_text": "수량 × 단가 자동 계산. 금액 확인."},
    {"field_key": "total_amount", "guide_level": 1, "guide_text": "총 금액"},

    {"field_key": "incoterms", "guide_level": 3, "guide_text": "인코텀즈를 선택하세요. FOB(본선인도)는 수출자가 선적항까지, CIF(운임보험료포함)는 목적항까지 비용 부담. 바이어와 합의한 조건을 선택합니다."},
    {"field_key": "incoterms", "guide_level": 2, "guide_text": "FOB=선적항까지, CIF=목적항까지. 합의 조건 선택."},
    {"field_key": "incoterms", "guide_level": 1, "guide_text": "인코텀즈"},

    {"field_key": "payment_terms", "guide_level": 3, "guide_text": "결제 조건을 선택하세요. T/T(송금)는 간편, L/C(신용장)는 은행 보증. L/C at sight는 서류 제시 즉시 결제, usance는 기한부입니다."},
    {"field_key": "payment_terms", "guide_level": 2, "guide_text": "T/T=송금, L/C=신용장. at sight=즉시, usance=기한부."},
    {"field_key": "payment_terms", "guide_level": 1, "guide_text": "결제 조건"},

    {"field_key": "validity_date", "guide_level": 3, "guide_text": "PI 유효기간 만료일을 입력하세요. 보통 발행일로부터 15~30일. 환율 변동, 원자재 가격 변동이 클 때는 짧게 설정합니다."},
    {"field_key": "validity_date", "guide_level": 2, "guide_text": "PI 유효기간. 보통 발행일+15~30일. 환율 변동 시 짧게."},
    {"field_key": "validity_date", "guide_level": 1, "guide_text": "유효기간"},
]

# ============================================================
# 2. 네고 이벤트 생성 함수
# ============================================================
def _nego(buyer, career):
    """career별 네고 이벤트 딕트 생성."""
    if career == "staff":
        return {
            "nego_start": {
                "trigger": "nego_start", "type": "negotiation",
                "text": f"Thank you for introducing your products. We're interested. Could you offer a discount for the initial order?",
                "options": [
                    {"id": "A", "text": "초도 거래 감안하여 5% 할인을 제안드립니다.", "next_event": "nego_accept"},
                    {"id": "B", "text": "저희 가격이 이미 경쟁력 있는 수준입니다. 원가로 진행하겠습니다.", "next_event": "nego_firm"},
                ],
            },
            "nego_accept": {
                "trigger": "nego_accept", "type": "negotiation",
                "text": "5% discount sounds good. Please prepare the PI with the discounted price.",
                "options": [],
            },
            "nego_firm": {
                "trigger": "nego_firm", "type": "negotiation",
                "text": "I understand. Your quality seems excellent, so we'll proceed at the original price. Please send the PI.",
                "options": [],
            },
        }
    elif career == "senior":
        return {
            "nego_start": {
                "trigger": "nego_start", "type": "negotiation",
                "text": f"Your price is about 10% higher than our current supplier. We need a more competitive offer.",
                "options": [
                    {"id": "A", "text": "7% 할인을 제안합니다. 품질 대비 합리적인 가격입니다.", "next_event": "nego_counter"},
                    {"id": "B", "text": "5%까지 가능합니다. 대신 물량을 늘려주시면 추가 검토하겠습니다.", "next_event": "nego_volume"},
                ],
            },
            "nego_counter": {
                "trigger": "nego_counter", "type": "negotiation",
                "text": "7% is close. How about 8%? We can commit to a repeat order within 6 months.",
                "options": [
                    {"id": "A", "text": "재주문 약속 감안하여 8% 수용합니다.", "next_event": "nego_done"},
                    {"id": "B", "text": "7%가 최선입니다. 재주문 시 추가 할인을 검토하겠습니다.", "next_event": "nego_done"},
                ],
            },
            "nego_volume": {
                "trigger": "nego_volume", "type": "negotiation",
                "text": "If we double the quantity, can you offer 8%?",
                "options": [
                    {"id": "A", "text": "물량 두 배 시 8% 가능합니다.", "next_event": "nego_done"},
                    {"id": "B", "text": "물량 두 배 시 7%, 기존 물량은 5%입니다.", "next_event": "nego_done"},
                ],
            },
            "nego_done": {
                "trigger": "nego_done", "type": "negotiation",
                "text": "Agreed. Please prepare the PI with the negotiated terms.",
                "options": [],
            },
        }
    else:  # manager
        return {
            "nego_start": {
                "trigger": "nego_start", "type": "negotiation",
                "text": f"We've received competitive quotes from other suppliers — 15% below your offer. Also, we prefer L/C 90 days. Can you match?",
                "options": [
                    {"id": "A", "text": "가격 10% 할인 + L/C 60일로 제안합니다.", "next_event": "nego_round2"},
                    {"id": "B", "text": "가격 5% 할인 + 기존 결제조건 유지를 제안합니다.", "next_event": "nego_tough"},
                ],
            },
            "nego_round2": {
                "trigger": "nego_round2", "type": "negotiation",
                "text": "10% and L/C 60 days works for the price part. But we also need a 2-year warranty and free samples.",
                "options": [
                    {"id": "A", "text": "1년 보증 + 샘플 50개 무상 제공은 가능합니다.", "next_event": "nego_final"},
                    {"id": "B", "text": "샘플은 유상이나, 첫 주문 시 보증 1년 + MOQ 유연하게 하겠습니다.", "next_event": "nego_final"},
                ],
            },
            "nego_tough": {
                "trigger": "nego_tough", "type": "negotiation",
                "text": "5% is not competitive. Our Chinese supplier offers similar quality at 20% less. We need you to reconsider.",
                "options": [
                    {"id": "A", "text": "품질/인증 차이를 강조하며 7% + 기술지원 패키지를 재제안합니다.", "next_event": "nego_final"},
                    {"id": "B", "text": "10% + L/C 30일 절충안을 제시합니다.", "next_event": "nego_final"},
                ],
            },
            "nego_final": {
                "trigger": "nego_final", "type": "negotiation",
                "text": "That's acceptable. Let's finalize. Please send the PI with the agreed terms by tomorrow.",
                "options": [],
            },
        }

# ============================================================
# 3. 시나리오 9종 = 3 Tier × 3 Career
# ============================================================
TIER_DATA = {
    "ncs": {
        "label": "베트남 주방용품",
        "exporter": "Hansung Kitchenware Co., Ltd.",
        "exporter_addr": "27 Gasan Digital 1-ro, Geumcheon-gu, Seoul, Korea",
        "buyer": "Saigon Cookware Trading",
        "buyer_contact": "Tran Thi Lan",
        "buyer_addr": "456 Nguyen Hue Blvd, District 1, Ho Chi Minh City, Vietnam",
        "product": "Stainless Steel Frying Pan 28cm (Model: HK-FP28)",
        "hs_code": "7323.93.0000",
        "qty": 5000, "price": 8.50, "inco": "FOB", "pay": "T/T in advance",
        "fb_from": "김과장",
        "scenario_text": (
            "한성키친웨어 수출팀. 베트남 Saigon Cookware Trading의 Tran Thi Lan이 "
            "전시회 이후 정식 주문 의향을 밝혔다. "
            "김과장: \"PI 작성해서 보내줘. 가격은 네고 결과에 따라 조정하고.{extra}\""
        ),
        "industry": None,
    },
    "large_corp": {
        "label": "중국 반도체",
        "exporter": "CoreSemi Inc.",
        "exporter_addr": "88 Pangyo-ro, Bundang-gu, Seongnam-si, Gyeonggi-do, Korea",
        "buyer": "Beijing CloudServer Technology Co., Ltd.",
        "buyer_contact": "Li Jun",
        "buyer_addr": "Building 12, Zhongguancun Science Park, Haidian, Beijing, China",
        "product": "DDR5 SDRAM 16GB Module (Model: CS-DDR5-16G)",
        "hs_code": "8542.32.0000",
        "qty": 100000, "price": 25.00, "inco": "CIF", "pay": "L/C at sight",
        "fb_from": "이차장",
        "scenario_text": (
            "코어세미 해외영업팀. Beijing CloudServer의 Li Jun VP가 DDR5 모듈 "
            "대량 구매 의향서를 보내왔다. "
            "이차장: \"PI 작성해. 가격 네고가 핵심이야. 경쟁사 대비 가격 방어하면서 물량 확보해.{extra}\""
        ),
        "industry": "반도체",
    },
    "small_corp": {
        "label": "일본 화장품",
        "exporter": "K-Beauty Lab Co., Ltd.",
        "exporter_addr": "15 Seongsu-ro, Seongdong-gu, Seoul, Korea",
        "buyer": "Tokyo Cosme Partners Inc.",
        "buyer_contact": "Tanaka Yuki",
        "buyer_addr": "3-5-7 Nihonbashi, Chuo-ku, Tokyo 103-0027, Japan",
        "product": "Premium Sheet Mask Set 10pcs (Model: KB-SM10)",
        "hs_code": "3304.99.0000",
        "qty": 10000, "price": 3.20, "inco": "FOB", "pay": "T/T after shipment",
        "fb_from": "박대표",
        "scenario_text": (
            "K-뷰티랩. 일본 Tokyo Cosme Partners의 Tanaka Yuki가 시트마스크 "
            "독점 유통 관심을 표명했다. "
            "박대표: \"PI 보내줘. 가격 잘 잡아야 해. 일본 시장 첫 거래니까 전략적으로 접근해.{extra}\""
        ),
        "industry": "화장품",
    },
}

CAREER_EXTRA = {
    "staff": ("", 2, False),
    "senior": (" 네고 좀 세게 나올 수 있으니 준비해.", 3, False),
    "manager": (" 오늘 중으로 마무리해야 해. 바이어가 내일 다른 미팅 잡혀 있대.", 4, True),
}


def _build_scenarios():
    scenarios = []
    for tier, td in TIER_DATA.items():
        for career, (extra, diff, tp) in CAREER_EXTRA.items():
            total = td["qty"] * td["price"]
            scenarios.append({
                "task_id": TASK_ID, "tier": tier, "career_level": career,
                "scenario_name": f"PI 작성+네고 — {td['label']} ({career})",
                "scenario_text": td["scenario_text"].format(extra=extra),
                "situation_from": "manager", "time_pressure": tp,
                "difficulty": diff, "version": "1.0", "industry": td["industry"],
                "task_specific_data": {
                    "buyer_contact": td["buyer_contact"],
                    "negotiation_type": "price",
                    "target_product": td["product"],
                },
                "reference_docs": [
                    {"doc_type": "BUYER_INQUIRY", "doc_name": f"Inquiry from {td['buyer']}",
                     "data": {
                         "from": td["buyer_contact"],
                         "company": td["buyer"],
                         "product_interest": td["product"],
                         "quantity_requested": td["qty"],
                         "target_price": round(td["price"] * 0.85, 2),
                         "preferred_terms": td["pay"],
                         "delivery": "Within 45 days after order confirmation",
                     }},
                ],
                "answer_keys": {
                    "pi_no": "PI-2026-001",
                    "pi_date": "2026-03-15",
                    "exporter_name": td["exporter"],
                    "exporter_address": td["exporter_addr"],
                    "buyer_name": td["buyer"],
                    "buyer_address": td["buyer_addr"],
                    "product_name": td["product"],
                    "hs_code": td["hs_code"],
                    "quantity": str(td["qty"]),
                    "unit_price": str(td["price"]),
                    "total_amount": str(total),
                    "incoterms": td["inco"],
                    "payment_terms": td["pay"],
                    "validity_date": "2026-04-15",
                },
                "events": _nego(td["buyer_contact"], career),
                "feedbacks": {
                    "normal": {"from": td["fb_from"], "text": "PI 잘 작성했네. 바이어한테 바로 보내자."},
                    "minor_error": {"from": td["fb_from"], "text": "대체로 괜찮은데, 금액이나 조건 한 번 더 확인해봐. 오타 있으면 곤란하거든."},
                    "major_error": {"from": td["fb_from"], "text": "이건 좀 문제가 있어. 바이어 정보나 금액이 맞는지 다시 확인해줘."},
                },
            })
    return scenarios


SCENARIOS = _build_scenarios()

# ============================================================
# 시드 실행
# ============================================================
async def seed():
    async with async_session() as db:
        ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == TASK_ID)
        )).scalars().all()
        if ids:
            await db.execute(delete(TaskResult).where(TaskResult.scenario_id.in_(ids)))
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()

        for gt in GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        await db.flush()

        for s in SCENARIOS:
            db.add(Scenario(**s))
        await db.flush()

        await db.commit()
        print(f"🎉 {TASK_ID} 시딩 완료! GuideTexts:{len(GUIDE_TEXTS)}, Scenarios:{len(SCENARIOS)}")


if __name__ == "__main__":
    asyncio.run(seed())
