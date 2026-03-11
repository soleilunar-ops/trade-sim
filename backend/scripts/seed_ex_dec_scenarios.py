"""Step 3.10: EX_DEC_001 시드 — 9 시나리오 + 63 가이드텍스트 + 8 필드매핑.

수출신고서는 FormPanel + CalcPanel(exchange) 중심. 21필드, 3Tier×3Career = 9종.
실행: docker-compose exec backend python -m scripts.seed_ex_dec_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "EX_DEC_001"

EX_DEC_GUIDE_TEXTS = [
    {"field_key": "declaration_no", "guide_level": 3, "guide_text": "신고번호는 세관에서 수리 후 자동 부여됩니다. 작성 시에는 비워두세요."},
    {"field_key": "declaration_no", "guide_level": 2, "guide_text": "세관 자동 부여. 빈칸."},
    {"field_key": "declaration_no", "guide_level": 1, "guide_text": "자동 부여"},

    {"field_key": "exporter_name", "guide_level": 3, "guide_text": "수출자 상호를 입력하세요. 사업자등록증상의 정식 상호입니다. CI의 Exporter와 일치해야 합니다."},
    {"field_key": "exporter_name", "guide_level": 2, "guide_text": "사업자등록증 상호. CI Exporter 일치."},
    {"field_key": "exporter_name", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "exporter_customs_no", "guide_level": 3, "guide_text": "통관고유부호(15자리)를 입력하세요. 관세청에서 부여한 고유 식별번호입니다. 형식: 영문+숫자 15자리. 예: ABC1234567890KR."},
    {"field_key": "exporter_customs_no", "guide_level": 2, "guide_text": "관세청 15자리 부호. 영문+숫자."},
    {"field_key": "exporter_customs_no", "guide_level": 1, "guide_text": "15자리"},

    {"field_key": "exporter_address", "guide_level": 3, "guide_text": "수출자 주소를 입력하세요. 사업자등록증상의 주소입니다. CI의 수출자 주소와 일치해야 합니다."},
    {"field_key": "exporter_address", "guide_level": 2, "guide_text": "사업자등록증 주소. CI 일치."},
    {"field_key": "exporter_address", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "consignee_name", "guide_level": 3, "guide_text": "해외거래처(수입자) 상호를 입력하세요. CI의 Consignee와 일치해야 합니다. L/C 건이라도 수출신고서에는 실제 수입자를 기재합니다."},
    {"field_key": "consignee_name", "guide_level": 2, "guide_text": "CI Consignee 일치. L/C도 실수입자 기재."},
    {"field_key": "consignee_name", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "destination_country", "guide_level": 3, "guide_text": "목적국 코드를 입력하세요. ISO 국가코드 2자리입니다. 예: VN(베트남), CN(중국), JP(일본), US(미국). CI의 목적지 국가와 일치합니다."},
    {"field_key": "destination_country", "guide_level": 2, "guide_text": "ISO 2자리. VN/CN/JP 등."},
    {"field_key": "destination_country", "guide_level": 1, "guide_text": "국가코드"},

    {"field_key": "loading_port", "guide_level": 3, "guide_text": "선적항 코드를 입력하세요. 관세청 항구 코드입니다. 부산항=KRPUS, 인천항=KRINC. CI/S/I의 Port of Loading과 일치합니다."},
    {"field_key": "loading_port", "guide_level": 2, "guide_text": "KRPUS(부산)/KRINC(인천). CI 일치."},
    {"field_key": "loading_port", "guide_level": 1, "guide_text": "항구코드"},

    {"field_key": "discharge_port", "guide_level": 3, "guide_text": "양륙항 코드를 입력하세요. CI/S/I의 Port of Discharge와 일치합니다. 예: VNSGN(호치민), CNSHA(상해), JPTYO(도쿄)."},
    {"field_key": "discharge_port", "guide_level": 2, "guide_text": "VNSGN/CNSHA/JPTYO. CI 일치."},
    {"field_key": "discharge_port", "guide_level": 1, "guide_text": "항구코드"},

    {"field_key": "hs_code", "guide_level": 3, "guide_text": "HS부호 10자리를 입력하세요. HS코드 확인(HS_001)에서 결정한 코드입니다. 숫자만 10자리로 기재합니다(점 없이)."},
    {"field_key": "hs_code", "guide_level": 2, "guide_text": "HS코드 10자리. 점 없이 숫자만."},
    {"field_key": "hs_code", "guide_level": 1, "guide_text": "10자리"},

    {"field_key": "item_name", "guide_level": 3, "guide_text": "품명을 입력하세요. 관세율표상의 품명입니다. CI의 Description 참조하되, 한글 품명을 기재합니다."},
    {"field_key": "item_name", "guide_level": 2, "guide_text": "관세율표 품명. 한글 기재."},
    {"field_key": "item_name", "guide_level": 1, "guide_text": "한글 품명"},

    {"field_key": "item_spec", "guide_level": 3, "guide_text": "규격을 입력하세요. 상품의 모델명, 사이즈, 재질 등 규격 정보입니다. CI의 상세 Description을 참조하세요."},
    {"field_key": "item_spec", "guide_level": 2, "guide_text": "모델명/사이즈/재질. CI 참조."},
    {"field_key": "item_spec", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "quantity", "guide_level": 3, "guide_text": "수량을 입력하세요. CI의 수량과 반드시 일치해야 합니다. 단위(unit)와 함께 확인하세요."},
    {"field_key": "quantity", "guide_level": 2, "guide_text": "CI 수량 일치 필수."},
    {"field_key": "quantity", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "unit", "guide_level": 3, "guide_text": "단위를 입력하세요. 관세율표에 명시된 단위입니다. 예: EA(개), KG(킬로그램), SET(세트). HS코드에 따라 결정됩니다."},
    {"field_key": "unit", "guide_level": 2, "guide_text": "관세율표 단위. EA/KG/SET."},
    {"field_key": "unit", "guide_level": 1, "guide_text": "HS 단위"},

    {"field_key": "unit_price_usd", "guide_level": 3, "guide_text": "단가(USD)를 입력하세요. CI의 Unit Price입니다. FOB 기준 단가를 기재합니다."},
    {"field_key": "unit_price_usd", "guide_level": 2, "guide_text": "CI Unit Price. FOB 기준."},
    {"field_key": "unit_price_usd", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "total_fob_usd", "guide_level": 3, "guide_text": "FOB 금액(USD)을 입력하세요. 수량 × 단가입니다. CIF 조건이면 운임/보험료를 차감한 FOB 기준 금액을 산출합니다."},
    {"field_key": "total_fob_usd", "guide_level": 2, "guide_text": "수량×단가. CIF면 운임 차감."},
    {"field_key": "total_fob_usd", "guide_level": 1, "guide_text": "FOB 금액"},

    {"field_key": "exchange_rate", "guide_level": 3, "guide_text": "환율을 입력하세요. 관세청 고시 환율(주간 적용)입니다. 수출신고일 기준 주간 환율을 적용합니다. CalcPanel에서 확인할 수 있습니다."},
    {"field_key": "exchange_rate", "guide_level": 2, "guide_text": "관세청 고시 주간 환율."},
    {"field_key": "exchange_rate", "guide_level": 1, "guide_text": "고시 환율"},

    {"field_key": "total_fob_krw", "guide_level": 3, "guide_text": "FOB 원화 금액입니다. FOB(USD) × 환율로 계산합니다. 원 단위 절사(소수점 이하 버림)합니다. CalcPanel 자동 계산 결과를 참조하세요."},
    {"field_key": "total_fob_krw", "guide_level": 2, "guide_text": "FOB×환율. 원 단위 절사."},
    {"field_key": "total_fob_krw", "guide_level": 1, "guide_text": "자동 계산"},

    {"field_key": "incoterms", "guide_level": 3, "guide_text": "인코텀즈 조건을 선택하세요. CI/계약서의 거래 조건과 일치해야 합니다. FOB, CIF, CFR, EXW 등. 수출신고서의 인코텀즈는 실제 거래 조건을 반영합니다."},
    {"field_key": "incoterms", "guide_level": 2, "guide_text": "CI 거래 조건 일치."},
    {"field_key": "incoterms", "guide_level": 1, "guide_text": "CI 참조"},

    {"field_key": "payment_method", "guide_level": 3, "guide_text": "결제방법을 선택하세요. T/T(전신환), L/C(신용장), D/P(지급인도), D/A(인수인도) 등. 계약서/CI의 결제 조건과 일치합니다."},
    {"field_key": "payment_method", "guide_level": 2, "guide_text": "T/T, L/C 등. 계약 조건 일치."},
    {"field_key": "payment_method", "guide_level": 1, "guide_text": "결제 조건"},

    {"field_key": "gross_weight_kg", "guide_level": 3, "guide_text": "총중량(KG)을 입력하세요. PL의 Gross Weight와 일치합니다. 포장재 포함 중량입니다."},
    {"field_key": "gross_weight_kg", "guide_level": 2, "guide_text": "PL Gross Weight 일치."},
    {"field_key": "gross_weight_kg", "guide_level": 1, "guide_text": "PL 참조"},

    {"field_key": "packing_type", "guide_level": 3, "guide_text": "포장종류를 선택하세요. PL의 Package Type과 일치합니다. CT(Carton), PL(Pallet), CR(Crate) 등."},
    {"field_key": "packing_type", "guide_level": 2, "guide_text": "PL 포장종류 일치."},
    {"field_key": "packing_type", "guide_level": 1, "guide_text": "PL 참조"},
]

EX_DEC_FIELD_MAPPINGS = [
    {"field_key": "exporter_name",    "source_doc": "CI", "source_field": "exporter_name",    "highlight_color": "yellow"},
    {"field_key": "consignee_name",   "source_doc": "CI", "source_field": "consignee_name",   "highlight_color": "blue"},
    {"field_key": "hs_code",          "source_doc": "HS", "source_field": "hs_code_10",       "highlight_color": "orange"},
    {"field_key": "quantity",         "source_doc": "CI", "source_field": "quantity",          "highlight_color": "orange"},
    {"field_key": "unit_price_usd",   "source_doc": "CI", "source_field": "unit_price",       "highlight_color": "orange"},
    {"field_key": "total_fob_usd",    "source_doc": "CI", "source_field": "total_amount",     "highlight_color": "orange"},
    {"field_key": "gross_weight_kg",  "source_doc": "PL", "source_field": "gross_weight_kg",  "highlight_color": "orange"},
    {"field_key": "loading_port",     "source_doc": "CI", "source_field": "port_of_loading",  "highlight_color": "green"},
]

# 3 Tier 정답 데이터
_NCS_EX_DEC_ANSWER = {
    "declaration_no": "",
    "exporter_name": "Hansung Kitchenware Co., Ltd.",
    "exporter_customs_no": "HKW1234567890KR",
    "exporter_address": "27 Gasan Digital 1-ro, Geumcheon-gu, Seoul 08505, Korea",
    "consignee_name": "VN Home Supplies Co., Ltd.",
    "destination_country": "VN",
    "loading_port": "KRPUS",
    "discharge_port": "VNSGN",
    "hs_code": "7323931000",
    "item_name": "스테인리스강 프라이팬",
    "item_spec": "28cm, Model HK-FP28, Non-stick Coating",
    "quantity": 2000,
    "unit": "KG",
    "unit_price_usd": 8.50,
    "total_fob_usd": 17000.00,
    "exchange_rate": 1350.0,
    "total_fob_krw": 22950000,
    "incoterms": "FOB",
    "payment_method": "T/T",
    "gross_weight_kg": 2000.0,
    "packing_type": "CT (Carton)",
}

_LARGE_EX_DEC_ANSWER = {
    "declaration_no": "",
    "exporter_name": "KoreSemi Inc.",
    "exporter_customs_no": "KSI9876543210KR",
    "exporter_address": "150 Pangyo-ro, Bundang-gu, Seongnam-si, Gyeonggi-do 13494, Korea",
    "consignee_name": "Shanghai Digital Technology Co., Ltd.",
    "destination_country": "CN",
    "loading_port": "KRPUS",
    "discharge_port": "CNSHA",
    "hs_code": "8542321010",
    "item_name": "DDR5 SDRAM 모듈",
    "item_spec": "16GB, Model KS-D5-16G-4800, RoHS Compliant",
    "quantity": 10000,
    "unit": "EA",
    "unit_price_usd": 45.00,
    "total_fob_usd": 450000.00,
    "exchange_rate": 1350.0,
    "total_fob_krw": 607500000,
    "incoterms": "CIF",
    "payment_method": "L/C",
    "gross_weight_kg": 500.0,
    "packing_type": "CT (Carton)",
}

_SMALL_EX_DEC_ANSWER = {
    "declaration_no": "",
    "exporter_name": "K-Beauty Lab Co., Ltd.",
    "exporter_customs_no": "KBL5678901234KR",
    "exporter_address": "12 Seongsu-ro, Seongdong-gu, Seoul 04780, Korea",
    "consignee_name": "Tokyo Beauty Import Inc.",
    "destination_country": "JP",
    "loading_port": "KRPUS",
    "discharge_port": "JPTYO",
    "hs_code": "3304991000",
    "item_name": "히알루론산 시트 마스크",
    "item_spec": "Premium Set (10종 x 100매), Hyaluronic Acid Formula",
    "quantity": 5000,
    "unit": "KG",
    "unit_price_usd": 3.20,
    "total_fob_usd": 16000.00,
    "exchange_rate": 1350.0,
    "total_fob_krw": 21600000,
    "incoterms": "FOB",
    "payment_method": "T/T",
    "gross_weight_kg": 350.0,
    "packing_type": "CT (Carton)",
}

_ANSWERS = {"ncs": _NCS_EX_DEC_ANSWER, "large_corp": _LARGE_EX_DEC_ANSWER, "small_corp": _SMALL_EX_DEC_ANSWER}

def _ref_docs(tier):
    a = _ANSWERS[tier]
    return [
        {"doc_type": "CI", "doc_name": "Commercial Invoice", "data": {
            "exporter_name": a["exporter_name"], "consignee_name": a["consignee_name"],
            "description": a["item_spec"], "quantity": a["quantity"],
            "unit_price": a["unit_price_usd"], "total_amount": a["total_fob_usd"],
            "incoterms": a["incoterms"], "port_of_loading": a["loading_port"],
        }},
        {"doc_type": "HS", "doc_name": "HS코드 확인 결과", "data": {
            "hs_code_10": a["hs_code"], "product_name": a["item_name"],
        }},
        {"doc_type": "PL", "doc_name": "Packing List", "data": {
            "gross_weight_kg": a["gross_weight_kg"], "packing_type": a["packing_type"],
        }},
    ]

def _feedbacks(who):
    return {
        "normal": {"from": who, "text": "수출신고서 작성 정확합니다. 관세사에게 전달하겠습니다."},
        "minor_error": {"from": who, "text": "일부 항목이 CI/PL과 다릅니다. 금액과 환율 계산을 다시 확인하세요."},
        "major_error": {"from": who, "text": "수출신고서에 중요한 오류가 있습니다. HS코드, 금액, 목적국 등 핵심 항목을 확인하세요."},
    }

_TIER_META = {
    "ncs":       {"who": "김과장", "label": "NCS",  "industry": None},
    "large_corp": {"who": "이차장", "label": "대기업", "industry": "반도체"},
    "small_corp": {"who": "박대표", "label": "중소",  "industry": "화장품"},
}

_CAREER_META = {
    "staff":   {"cl": "사원", "difficulty": 1, "time_pressure": False},
    "senior":  {"cl": "대리", "difficulty": 3, "time_pressure": False},
    "manager": {"cl": "과장", "difficulty": 5, "time_pressure": True},
}

_SCENARIO_TEXTS = {
    ("ncs", "staff"): "김과장: \"수출신고서 작성해야 해요. CI, PL, HS코드 확인 결과 참고해서 작성해주세요. FOB 금액이랑 환율 계산 꼼꼼히 하고요.\"",
    ("ncs", "senior"): "김과장: \"수출신고서 작성 부탁해요. 통관고유부호랑 항구코드 정확히 넣어주세요. 원화 환산은 고시 환율 적용이에요.\"",
    ("ncs", "manager"): "수출신고서를 작성하라. CI/PL/HS코드 데이터 기반으로 모든 항목을 정확히 기재할 것. 관세청 제출 기한이 오늘까지다.",
    ("large_corp", "staff"): "이차장: \"상해 건 수출신고서 작성해줘. CIF 조건이니까 FOB 금액 산출 주의해. L/C 건이라 금액 정확해야 해.\"",
    ("large_corp", "senior"): "이차장: \"반도체 수출신고서 작성해. 전략물자라 HS코드 정확해야 하고, 환율 계산도 꼼꼼히. 신고 누락 없게 해줘.\"",
    ("large_corp", "manager"): "반도체(DDR5 DRAM) 수출신고서를 작성하라. 전략물자 해당 품목이므로 HS코드와 금액이 정확해야 한다. CIF→FOB 환산 필요.",
    ("small_corp", "staff"): "박대표: \"도쿄 건 수출신고서 작성해줘. CI랑 PL 보고 작성하면 돼. 환율은 관세청 고시 환율 적용하고.\"",
    ("small_corp", "senior"): "박대표: \"수출신고서 빨리 넣어야 해. 화장품이라 HS코드 정확하게 넣어줘. 금액 계산 틀리면 안 돼.\"",
    ("small_corp", "manager"): "화장품(시트 마스크) 수출신고서를 작성하라. 모든 항목을 CI/PL/HS 데이터 기반으로 정확히 기재할 것.",
}

EX_DEC_SCENARIOS = []
for tier, tmeta in _TIER_META.items():
    for career, cmeta in _CAREER_META.items():
        events = []
        if cmeta["time_pressure"]:
            events.append({"trigger": "on_load", "type": "time_pressure", "text": "관세사로부터 오늘 중 수출신고서 제출 요청이 왔습니다.", "requires_response": False})
        if tier == "large_corp" and career == "manager":
            events.append({"trigger": "on_load", "type": "info", "text": "세관에서 전략물자 관련 보완요구가 있을 수 있습니다. HS코드와 전략물자 판정 결과를 정확히 기재하세요.", "requires_response": False})

        EX_DEC_SCENARIOS.append({
            "task_id": TASK_ID, "tier": tier, "career_level": career,
            "scenario_name": f"수출신고서 작성 — {tmeta['label']}/{cmeta['cl']}",
            "scenario_text": _SCENARIO_TEXTS[(tier, career)],
            "situation_from": "manager" if career != "manager" else "system",
            "time_pressure": cmeta["time_pressure"], "difficulty": cmeta["difficulty"],
            "version": "1.0", "industry": tmeta["industry"],
            "task_specific_data": {"product_name": _ANSWERS[tier]["item_name"], "exchange_rate": 1350.0},
            "reference_docs": _ref_docs(tier),
            "answer_keys": _ANSWERS[tier], "events": events,
            "feedbacks": _feedbacks(tmeta["who"]),
        })


async def seed():
    async with async_session() as db:
        ids = (await db.execute(select(Scenario.id).where(Scenario.task_id == TASK_ID))).scalars().all()
        if ids:
            await db.execute(delete(TaskResult).where(TaskResult.scenario_id.in_(ids)))
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()
        for gt in EX_DEC_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        for fm in EX_DEC_FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        for s in EX_DEC_SCENARIOS:
            db.add(Scenario(**s))
        await db.commit()
        print(f"🎉 {TASK_ID} 시딩 완료! GuideTexts:{len(EX_DEC_GUIDE_TEXTS)}, Mappings:{len(EX_DEC_FIELD_MAPPINGS)}, Scenarios:{len(EX_DEC_SCENARIOS)}")

if __name__ == "__main__":
    asyncio.run(seed())
