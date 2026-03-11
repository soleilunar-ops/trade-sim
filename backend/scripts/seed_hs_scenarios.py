"""Step 3.8: HS_001 시드 — 6 시나리오 + 21 가이드텍스트.

HS코드 확인은 TreePanel 중심. 연차 차이 큼(사원=기본, 대리=유사품, 과장=복합물).
3 제품 × 2 난이도(staff, senior/manager) = 6종.
실행: docker-compose exec backend python -m scripts.seed_hs_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "HS_001"

HS_GUIDE_TEXTS = [
    {"field_key": "product_name", "guide_level": 3, "guide_text": "상품의 한글 정식 명칭을 입력하세요. 관세율표 검색 시 사용됩니다."},
    {"field_key": "product_name", "guide_level": 2, "guide_text": "한글 정식 명칭."},
    {"field_key": "product_name", "guide_level": 1, "guide_text": "품명"},

    {"field_key": "product_name_en", "guide_level": 3, "guide_text": "영문 품명을 입력하세요. CI/수출신고서에 기재되는 영문 품명입니다."},
    {"field_key": "product_name_en", "guide_level": 2, "guide_text": "CI/수출신고서 영문 품명."},
    {"field_key": "product_name_en", "guide_level": 1, "guide_text": "영문 품명"},

    {"field_key": "material", "guide_level": 3, "guide_text": "상품의 주요 재질을 입력하세요. HS코드 분류 시 재질이 중요한 기준입니다. 예: 스테인리스강, 플라스틱, 면직물 등."},
    {"field_key": "material", "guide_level": 2, "guide_text": "주요 재질. HS 분류 핵심 기준."},
    {"field_key": "material", "guide_level": 1, "guide_text": "재질"},

    {"field_key": "usage", "guide_level": 3, "guide_text": "상품의 주요 용도를 입력하세요. 같은 재질이라도 용도에 따라 HS코드가 달라집니다. 예: 조리용, 산업용, 의료용 등."},
    {"field_key": "usage", "guide_level": 2, "guide_text": "주요 용도. 용도별 HS코드 상이."},
    {"field_key": "usage", "guide_level": 1, "guide_text": "용도"},

    {"field_key": "hs_code_10", "guide_level": 3, "guide_text": "HS코드 10자리를 입력하세요. 관세율표에서 류(2자리)→호(4자리)→소호(6자리)→통계부호(10자리) 순으로 찾습니다. 6자리까지는 국제 공통, 7~10자리는 한국 고유입니다."},
    {"field_key": "hs_code_10", "guide_level": 2, "guide_text": "10자리. 류→호→소호→통계부호 순."},
    {"field_key": "hs_code_10", "guide_level": 1, "guide_text": "10자리 코드"},

    {"field_key": "tariff_rate", "guide_level": 3, "guide_text": "기본 관세율(%)을 입력하세요. 관세율표에서 해당 HS코드의 기본세율을 확인합니다. FTA 협정세율과 다를 수 있습니다."},
    {"field_key": "tariff_rate", "guide_level": 2, "guide_text": "기본 관세율. FTA 세율과 별도."},
    {"field_key": "tariff_rate", "guide_level": 1, "guide_text": "기본세율"},

    {"field_key": "unit", "guide_level": 3, "guide_text": "수출입 통계 단위를 입력하세요. 관세율표에 명시된 단위입니다. 예: KG, EA, SET, L 등."},
    {"field_key": "unit", "guide_level": 2, "guide_text": "관세율표 단위. KG/EA/SET 등."},
    {"field_key": "unit", "guide_level": 1, "guide_text": "단위"},
]

# HS는 자체 조사 기반이므로 참조 필드매핑 없음 (TreePanel 사용)

_HS_DATA = {
    "ncs": {"product_name": "스테인리스강 프라이팬 28cm", "product_name_en": "Stainless Steel Frying Pan 28cm", "material": "스테인리스강 (STS 304, 18/10)", "usage": "조리용", "hs_code_10": "7323931000", "tariff_rate": 8.0, "unit": "KG"},
    "large_corp": {"product_name": "DDR5 SDRAM 모듈 16GB", "product_name_en": "DDR5 SDRAM Module 16GB", "material": "반도체 집적회로", "usage": "데이터 저장 (컴퓨터 메모리)", "hs_code_10": "8542321010", "tariff_rate": 0.0, "unit": "EA"},
    "small_corp": {"product_name": "히알루론산 시트 마스크", "product_name_en": "Hyaluronic Acid Sheet Mask", "material": "부직포 + 화장품 원액", "usage": "미용/스킨케어", "hs_code_10": "3304991000", "tariff_rate": 6.5, "unit": "KG"},
}

def _hs_feedbacks(who):
    return {
        "normal": {"from": who, "text": "HS코드 분류가 정확합니다. 수출신고서 작성 시 이 코드를 사용하세요."},
        "minor_error": {"from": who, "text": "HS코드 앞 6자리는 맞는데 세부 분류가 다릅니다. 관세율표를 다시 확인하세요."},
        "major_error": {"from": who, "text": "HS코드 분류가 잘못되었습니다. 품목의 재질과 용도를 기준으로 다시 분류하세요."},
    }

HS_SCENARIOS = []
for tier, data in _HS_DATA.items():
    who = {"ncs": "김과장", "large_corp": "이차장", "small_corp": "박대표"}[tier]
    label = {"ncs": "NCS", "large_corp": "대기업", "small_corp": "중소"}[tier]
    for career in ["staff", "manager"]:
        cl = {"staff": "사원", "manager": "과장"}[career]
        d = 1 if career == "staff" else 4
        HS_SCENARIOS.append({
            "task_id": TASK_ID, "tier": tier, "career_level": career,
            "scenario_name": f"HS코드 확인 — {label}/{cl}",
            "scenario_text": f"수출 상품의 HS코드를 확인하세요. 관세율표에서 정확한 10자리 코드를 찾아 분류 근거를 작성하세요.",
            "situation_from": "manager", "time_pressure": career == "manager",
            "difficulty": d, "version": "1.0", "industry": None,
            "task_specific_data": {"product_info": data},
            "reference_docs": [{"doc_type": "CI", "doc_name": "Commercial Invoice", "data": {"description": data["product_name_en"], "hs_code": data["hs_code_10"][:4] + "." + data["hs_code_10"][4:6]}}],
            "answer_keys": data, "events": [], "feedbacks": _hs_feedbacks(who),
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
        for gt in HS_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        for s in HS_SCENARIOS:
            db.add(Scenario(**s))
        await db.commit()
        print(f"🎉 {TASK_ID} 시딩 완료! GuideTexts:{len(HS_GUIDE_TEXTS)}, Scenarios:{len(HS_SCENARIOS)}")

if __name__ == "__main__":
    asyncio.run(seed())
