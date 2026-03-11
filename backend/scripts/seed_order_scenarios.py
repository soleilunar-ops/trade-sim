"""ORDER_001 시드 — 9 시나리오 + 30 가이드텍스트 + 4 필드매핑.

오더 관리 — FormPanel + EmailEditorPanel.
계약 체결 후 구매 주문서를 작성하고, 바이어에게 오더 확인 이메일을 발송.
9종: 3 Tier × 3 Career. 과장급은 납기 지연 돌발 이벤트(time_pressure) 포함.
실행: docker-compose exec backend python -m scripts.seed_order_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "ORDER_001"

# ============================================================
# 1. 가이드 텍스트: 10 필드 × 3 레벨 = 30개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # order_no
    {"field_key": "order_no", "guide_level": 3,
     "guide_text": "주문번호를 입력하세요. 회사 내부 채번 규칙에 따릅니다. 예: ORD-2026-001. 계약서 번호와 연결되도록 채번하면 추후 추적이 편리합니다."},
    {"field_key": "order_no", "guide_level": 2,
     "guide_text": "회사 채번 규칙에 따른 주문번호. 예: ORD-2026-001."},
    {"field_key": "order_no", "guide_level": 1,
     "guide_text": "주문번호"},

    # order_date
    {"field_key": "order_date", "guide_level": 3,
     "guide_text": "주문일을 입력하세요. 계약 체결 직후 발행하는 것이 일반적입니다. YYYY-MM-DD 형식으로 기재합니다."},
    {"field_key": "order_date", "guide_level": 2,
     "guide_text": "주문 발행일. YYYY-MM-DD 형식."},
    {"field_key": "order_date", "guide_level": 1,
     "guide_text": "주문일"},

    # buyer_name
    {"field_key": "buyer_name", "guide_level": 3,
     "guide_text": "바이어(Buyer) 회사명을 입력하세요. 계약서상 Buyer와 정확히 일치해야 합니다. 영문 정식명칭을 사용하고, 오타에 주의하세요."},
    {"field_key": "buyer_name", "guide_level": 2,
     "guide_text": "계약서상 바이어 정식 영문명. 오타 주의."},
    {"field_key": "buyer_name", "guide_level": 1,
     "guide_text": "바이어명 (계약서 참조)"},

    # product_name
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "품명을 영문으로 입력하세요. 계약서의 Description of Goods와 일치해야 합니다. 모델번호, 규격 등을 포함하세요."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "계약서 품명과 일치. 모델/규격 포함."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "품명 (계약서 참조)"},

    # quantity
    {"field_key": "quantity", "guide_level": 3,
     "guide_text": "주문 수량을 입력하세요. 계약서상 수량과 일치해야 합니다. 분할 선적 시에는 이번 선적분 수량만 기재할 수도 있습니다."},
    {"field_key": "quantity", "guide_level": 2,
     "guide_text": "계약서 수량 확인. 분할 선적 시 해당 분량."},
    {"field_key": "quantity", "guide_level": 1,
     "guide_text": "수량"},

    # unit_price
    {"field_key": "unit_price", "guide_level": 3,
     "guide_text": "단가를 USD 기준으로 입력하세요. 계약서에 확정된 단가입니다. 네고 결과가 반영된 최종 가격인지 확인하세요."},
    {"field_key": "unit_price", "guide_level": 2,
     "guide_text": "계약 확정 단가 (USD). 네고 반영 여부 확인."},
    {"field_key": "unit_price", "guide_level": 1,
     "guide_text": "단가 (USD)"},

    # total_amount
    {"field_key": "total_amount", "guide_level": 3,
     "guide_text": "총 금액은 수량 x 단가로 자동 계산됩니다. 계약서상 Total Amount와 일치하는지 확인하세요. 통화는 USD 기준입니다."},
    {"field_key": "total_amount", "guide_level": 2,
     "guide_text": "수량 x 단가 자동 계산. 계약서 금액과 대조."},
    {"field_key": "total_amount", "guide_level": 1,
     "guide_text": "총 금액 (자동 계산)"},

    # delivery_date
    {"field_key": "delivery_date", "guide_level": 3,
     "guide_text": "납기일을 입력하세요. 계약서의 Shipment Date를 기준으로 합니다. 바이어 요청 납기와 생산 일정을 고려하여 설정하세요. YYYY-MM-DD 형식입니다."},
    {"field_key": "delivery_date", "guide_level": 2,
     "guide_text": "계약서 Shipment Date 참조. 생산 일정 감안."},
    {"field_key": "delivery_date", "guide_level": 1,
     "guide_text": "납기일"},

    # status
    {"field_key": "status", "guide_level": 3,
     "guide_text": "현재 주문 상태를 선택하세요. 신규 주문 등록 시에는 '접수'를 선택합니다. 이후 생산 진행에 따라 상태를 업데이트합니다."},
    {"field_key": "status", "guide_level": 2,
     "guide_text": "신규 오더는 '접수'. 진행 상황에 따라 변경."},
    {"field_key": "status", "guide_level": 1,
     "guide_text": "주문 상태"},

    # remarks
    {"field_key": "remarks", "guide_level": 3,
     "guide_text": "특이사항이 있으면 기재하세요. 바이어 특별 요청, 포장 조건, 라벨링 지시 등을 기록합니다. 없으면 비워두셔도 됩니다."},
    {"field_key": "remarks", "guide_level": 2,
     "guide_text": "바이어 특별 요청, 포장/라벨링 조건 등 기록."},
    {"field_key": "remarks", "guide_level": 1,
     "guide_text": "비고"},
]

# ============================================================
# 2. 필드 매핑: CONTRACT_001에서 4개 필드 참조
# ============================================================
FIELD_MAPPINGS = [
    {"field_key": "buyer_name",   "source_doc": "CONTRACT", "source_field": "buyer_name",   "highlight_color": "blue"},
    {"field_key": "product_name", "source_doc": "CONTRACT", "source_field": "product_name", "highlight_color": "green"},
    {"field_key": "quantity",     "source_doc": "CONTRACT", "source_field": "quantity",     "highlight_color": "orange"},
    {"field_key": "unit_price",   "source_doc": "CONTRACT", "source_field": "unit_price",   "highlight_color": "orange"},
]

# ============================================================
# 3. 납기 지연 돌발 이벤트 (과장급 전용)
# ============================================================
def _delay_event():
    """과장급 시나리오용 납기 지연 이벤트 딕트."""
    return {
        "delay_alert": {
            "trigger": "delay_alert",
            "type": "time_pressure",
            "from": "생산팀",
            "text": "원자재 수급 문제로 납기가 1주일 지연될 수 있습니다.",
            "options": [
                {"id": "A", "text": "바이어에게 사전 통보하고 대안 일정 제시", "next_event": "delay_resolved"},
                {"id": "B", "text": "생산팀에 야근/특급 투입 요청", "next_event": "delay_resolved"},
            ],
        },
        "delay_resolved": {
            "trigger": "delay_resolved",
            "type": "info",
            "text": "상황이 정리되었습니다.",
            "options": [],
        },
    }


# ============================================================
# 4. 시나리오 9종 = 3 Tier × 3 Career
# ============================================================
TIER_DATA = {
    "ncs": {
        "label": "베트남 주방용품",
        "buyer": "Saigon Cookware Trading",
        "buyer_contact": "Tran Thi Lan",
        "product": "Stainless Steel Frying Pan 28cm (Model: HK-FP28)",
        "qty": 5000,
        "price": 8.50,
        "delivery": "2026-05-30",
        "fb_from": "김과장",
        "scenario_text": (
            "한성키친웨어 수출팀. Saigon Cookware Trading과의 계약이 체결되었다. "
            "김과장: \"계약서 기준으로 오더 등록하고, 바이어한테 주문 확인 이메일도 보내줘.{extra}\""
        ),
        "industry": None,
        "contract_ref": {
            "doc_type": "CONTRACT",
            "doc_name": "Sales Contract SC-2026-VN-001",
            "data": {
                "contract_no": "SC-2026-VN-001",
                "contract_date": "2026-03-10",
                "seller_name": "Hansung Kitchenware Co., Ltd.",
                "buyer_name": "Saigon Cookware Trading",
                "product_name": "Stainless Steel Frying Pan 28cm (Model: HK-FP28)",
                "quantity": 5000,
                "unit_price": 8.50,
                "total_amount": 42500.00,
                "incoterms": "FOB Busan",
                "payment_terms": "T/T in advance",
                "shipment_date": "2026-05-30",
                "port_of_shipment": "Busan, Korea",
                "port_of_destination": "Ho Chi Minh City, Vietnam",
            },
        },
    },
    "large_corp": {
        "label": "중국 반도체",
        "buyer": "Beijing CloudServer Technology Co., Ltd.",
        "buyer_contact": "Li Jun",
        "product": "DDR5 SDRAM 16GB Module (Model: CS-DDR5-16G)",
        "qty": 100000,
        "price": 25.00,
        "delivery": "2026-06-15",
        "fb_from": "이차장",
        "scenario_text": (
            "코어세미 해외영업팀. Beijing CloudServer와의 DDR5 모듈 공급 계약이 체결되었다. "
            "이차장: \"계약 조건대로 오더 등록해. 물량이 크니까 납기 관리 잘하고, 바이어한테 확인 메일 보내.{extra}\""
        ),
        "industry": "반도체",
        "contract_ref": {
            "doc_type": "CONTRACT",
            "doc_name": "Sales Contract SC-2026-CN-010",
            "data": {
                "contract_no": "SC-2026-CN-010",
                "contract_date": "2026-03-08",
                "seller_name": "CoreSemi Inc.",
                "buyer_name": "Beijing CloudServer Technology Co., Ltd.",
                "product_name": "DDR5 SDRAM 16GB Module (Model: CS-DDR5-16G)",
                "quantity": 100000,
                "unit_price": 25.00,
                "total_amount": 2500000.00,
                "incoterms": "CIF Shanghai",
                "payment_terms": "L/C at sight",
                "shipment_date": "2026-06-15",
                "port_of_shipment": "Busan, Korea",
                "port_of_destination": "Shanghai, China",
            },
        },
    },
    "small_corp": {
        "label": "일본 화장품",
        "buyer": "Tokyo Cosme Partners Inc.",
        "buyer_contact": "Tanaka Yuki",
        "product": "Premium Sheet Mask Set 10pcs (Model: KB-SM10)",
        "qty": 10000,
        "price": 3.20,
        "delivery": "2026-05-20",
        "fb_from": "박대표",
        "scenario_text": (
            "K-뷰티랩. Tokyo Cosme Partners와의 시트마스크 공급 계약이 확정되었다. "
            "박대표: \"계약서대로 오더 등록해 줘. 일본 바이어니까 납기 정확히 지켜야 해. 확인 메일도 보내고.{extra}\""
        ),
        "industry": "화장품",
        "contract_ref": {
            "doc_type": "CONTRACT",
            "doc_name": "Sales Contract SC-2026-JP-005",
            "data": {
                "contract_no": "SC-2026-JP-005",
                "contract_date": "2026-03-12",
                "seller_name": "K-Beauty Lab Co., Ltd.",
                "buyer_name": "Tokyo Cosme Partners Inc.",
                "product_name": "Premium Sheet Mask Set 10pcs (Model: KB-SM10)",
                "quantity": 10000,
                "unit_price": 3.20,
                "total_amount": 32000.00,
                "incoterms": "FOB Busan",
                "payment_terms": "T/T after shipment",
                "shipment_date": "2026-05-20",
                "port_of_shipment": "Busan, Korea",
                "port_of_destination": "Tokyo, Japan",
            },
        },
    },
}

CAREER_EXTRA = {
    "staff":   ("", 2, False),
    "senior":  (" 납기 앞당길 수 있는지 생산팀이랑도 확인해봐.", 3, False),
    "manager": (" 오늘 중으로 처리해야 해. 생산팀에서 원자재 이슈 있다고 했으니 주의하고.", 4, True),
}


def _build_scenarios():
    scenarios = []
    for tier, td in TIER_DATA.items():
        for career, (extra, diff, tp) in CAREER_EXTRA.items():
            total = td["qty"] * td["price"]
            order_no_suffix = {"ncs": "001", "large_corp": "010", "small_corp": "005"}[tier]

            scenario = {
                "task_id": TASK_ID,
                "tier": tier,
                "career_level": career,
                "scenario_name": f"오더 관리 — {td['label']} ({career})",
                "scenario_text": td["scenario_text"].format(extra=extra),
                "situation_from": "manager",
                "time_pressure": tp,
                "difficulty": diff,
                "version": "1.0",
                "industry": td["industry"],
                "task_specific_data": {
                    "buyer_contact": td["buyer_contact"],
                    "contract_no": td["contract_ref"]["data"]["contract_no"],
                    "target_product": td["product"],
                    "email_to": f"{td['buyer_contact'].lower().replace(' ', '.')}@example.com",
                },
                "reference_docs": [td["contract_ref"]],
                "answer_keys": {
                    "order_no": f"ORD-2026-{order_no_suffix}",
                    "order_date": "2026-03-15",
                    "buyer_name": td["buyer"],
                    "product_name": td["product"],
                    "quantity": str(td["qty"]),
                    "unit_price": str(td["price"]),
                    "total_amount": str(total),
                    "delivery_date": td["delivery"],
                    "status": "접수",
                    "remarks": "",
                },
                "events": _delay_event() if tp else {},
                "feedbacks": _feedbacks(td["fb_from"], career),
            }
            scenarios.append(scenario)
    return scenarios


def _feedbacks(fb_from, career):
    """career별 피드백 생성. 한국어 직장 대화체."""
    if career == "staff":
        return {
            "normal": {
                "from": fb_from,
                "text": "오더 잘 정리했네. 바이어한테 확인 메일 보내고, 생산팀에도 공유해줘.",
            },
            "minor_error": {
                "from": fb_from,
                "text": "대체로 괜찮은데, 수량이나 단가 한 번 더 확인해봐. 계약서랑 다르면 안 되거든.",
            },
            "major_error": {
                "from": fb_from,
                "text": "이건 문제가 있어. 계약서 내용이랑 맞는지 처음부터 다시 확인해줘.",
            },
        }
    elif career == "senior":
        return {
            "normal": {
                "from": fb_from,
                "text": "오더 깔끔하게 처리했네. 납기 관리도 신경 써서 진행해줘.",
            },
            "minor_error": {
                "from": fb_from,
                "text": "납기 날짜나 금액 부분 한 번 더 봐. 사소한 차이도 나중에 문제 될 수 있어.",
            },
            "major_error": {
                "from": fb_from,
                "text": "계약서 조건이 제대로 반영 안 됐어. 바이어명, 수량, 단가 다시 맞춰봐.",
            },
        }
    else:  # manager
        return {
            "normal": {
                "from": fb_from,
                "text": "긴급 상황에서도 오더 처리 잘했어. 납기 지연 건도 적절하게 대응했고.",
            },
            "minor_error": {
                "from": fb_from,
                "text": "급하더라도 기본 확인은 해야지. 금액이나 납기 한 번 더 확인하고 수정해.",
            },
            "major_error": {
                "from": fb_from,
                "text": "이러면 바이어한테 보낼 수가 없어. 계약서 다시 펴놓고 하나씩 맞춰봐.",
            },
        }


SCENARIOS = _build_scenarios()

# ============================================================
# 시드 실행
# ============================================================
async def seed():
    async with async_session() as db:
        # 기존 데이터 삭제
        ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == TASK_ID)
        )).scalars().all()
        if ids:
            await db.execute(delete(TaskResult).where(TaskResult.scenario_id.in_(ids)))
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()

        # 가이드 텍스트 삽입
        for gt in GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        await db.flush()

        # 필드 매핑 삽입
        for fm in FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        await db.flush()

        # 시나리오 삽입
        for s in SCENARIOS:
            db.add(Scenario(**s))
        await db.flush()

        await db.commit()
        print(f"[OK] {TASK_ID} 시딩 완료! "
              f"GuideTexts:{len(GUIDE_TEXTS)}, "
              f"FieldMappings:{len(FIELD_MAPPINGS)}, "
              f"Scenarios:{len(SCENARIOS)}")


if __name__ == "__main__":
    asyncio.run(seed())
