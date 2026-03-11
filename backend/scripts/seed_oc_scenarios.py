"""OC_001 원산지확인서 수집 시드 — 3 시나리오 + 24 가이드텍스트 + 2 필드매핑.

원산지확인서 수집: 국내 공급업체로부터 원산지확인서를 이메일로 수집하는 업무.
EmailEditorPanel(50%) + ComparePanel(50%) 레이아웃.
PSR_001에서 hs_code, determination_result 필드를 참조.
3 Tier × staff = 3개 시나리오.

실행: docker-compose exec backend python -m scripts.seed_oc_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "OC_001"

# ============================================================
# 1. 가이드 텍스트: 8 필드 x 3 레벨 = 24개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

OC_GUIDE_TEXTS = [
    # supplier_name
    {"field_key": "supplier_name", "guide_level": 3,
     "guide_text": "원산지확인서를 발급하는 국내 공급업체의 정식 상호를 입력하세요. 사업자등록증에 기재된 상호와 정확히 일치해야 합니다. 원산지확인서의 법적 효력을 위해 정확한 상호 기재가 필수입니다."},
    {"field_key": "supplier_name", "guide_level": 2,
     "guide_text": "공급업체 정식 상호. 사업자등록증 기재 상호와 일치 필수."},
    {"field_key": "supplier_name", "guide_level": 1,
     "guide_text": "정식 상호 기재"},

    # product_name
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "공급받는 원자재 또는 부품의 정식 품명을 입력하세요. 원산지확인서에 기재되는 품명이므로, 실제 납품하는 물품과 일치해야 합니다. 수출 완제품의 품명이 아니라 공급업체가 납품하는 원재료/부품명입니다."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "공급 원자재/부품 정식 품명. 납품 물품과 일치 필요."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "납품 품명"},

    # hs_code
    {"field_key": "hs_code", "guide_level": 3,
     "guide_text": "공급 물품의 HS코드 10자리를 입력하세요. PSR(품목별 원산지기준) 판정 시 사용한 HS코드와 일치해야 합니다. 원산지확인서의 HS코드가 PSR 판정 HS코드와 다르면 원산지 인정이 불가합니다."},
    {"field_key": "hs_code", "guide_level": 2,
     "guide_text": "10자리. PSR 판정 HS코드와 일치 필수."},
    {"field_key": "hs_code", "guide_level": 1,
     "guide_text": "PSR 참조"},

    # origin_country
    {"field_key": "origin_country", "guide_level": 3,
     "guide_text": "공급 물품의 원산지 국가를 입력하세요. 국내 공급업체가 한국산 원재료를 납품하는 경우 'Korea'입니다. FTA 원산지 판정에서 역내산 여부를 결정하는 핵심 정보입니다."},
    {"field_key": "origin_country", "guide_level": 2,
     "guide_text": "원산지 국가. 국내산이면 Korea."},
    {"field_key": "origin_country", "guide_level": 1,
     "guide_text": "원산지"},

    # origin_criteria_met
    {"field_key": "origin_criteria_met", "guide_level": 3,
     "guide_text": "원산지기준 충족 여부를 선택하세요. PSR 판정 결과를 참조하여 '충족', '미충족', '확인필요' 중 선택합니다. 공급업체의 원산지확인서 내용과 PSR 판정 결과가 일치하는지 대조해야 합니다. 미충족이면 FTA 원산지증명서 발급이 불가합니다."},
    {"field_key": "origin_criteria_met", "guide_level": 2,
     "guide_text": "PSR 판정 결과 참조. 충족/미충족/확인필요 선택."},
    {"field_key": "origin_criteria_met", "guide_level": 1,
     "guide_text": "PSR 결과 확인"},

    # confirmation_date
    {"field_key": "confirmation_date", "guide_level": 3,
     "guide_text": "원산지확인서 발급일을 입력하세요. 공급업체가 원산지확인서를 발급한 날짜입니다. 수출신고일 이전에 발급되어야 하며, 유효기간(보통 발급일로부터 1년)도 확인하세요."},
    {"field_key": "confirmation_date", "guide_level": 2,
     "guide_text": "발급일. 수출신고일 이전, 유효기간 확인."},
    {"field_key": "confirmation_date", "guide_level": 1,
     "guide_text": "발급일"},

    # document_no
    {"field_key": "document_no", "guide_level": 3,
     "guide_text": "원산지확인서 문서 번호를 입력하세요. 공급업체가 부여한 원산지확인서 고유 번호입니다. 향후 관세청 검증 시 원본 대조에 사용되므로 정확하게 기재하세요."},
    {"field_key": "document_no", "guide_level": 2,
     "guide_text": "공급업체 부여 문서 번호. 관세청 검증용."},
    {"field_key": "document_no", "guide_level": 1,
     "guide_text": "문서 번호"},

    # bom_summary
    {"field_key": "bom_summary", "guide_level": 3,
     "guide_text": "BOM(Bill of Materials) 요약을 기재하세요. 원산지 판정에 영향을 줄 수 있는 원재료 구성(수입 비율, 공정 내용 등)이 있으면 기록합니다. 없으면 비워둬도 됩니다."},
    {"field_key": "bom_summary", "guide_level": 2,
     "guide_text": "원재료 구성 요약. 없으면 생략 가능."},
    {"field_key": "bom_summary", "guide_level": 1,
     "guide_text": "BOM 요약"},
]


# ============================================================
# 2. 필드 매핑: PSR_001 → OC_001 참조 (2개)
# ============================================================

OC_FIELD_MAPPINGS = [
    {"field_key": "hs_code",             "source_doc": "PSR_TABLE", "source_field": "hs_code",              "highlight_color": "blue"},
    {"field_key": "origin_criteria_met",  "source_doc": "PSR_TABLE", "source_field": "determination_result", "highlight_color": "green"},
]


# ============================================================
# 3. 시나리오: 3 Tier x staff = 3개
# ============================================================

def _make_scenario(tier, career, name, text, situation_from, time_pressure,
                   difficulty, industry, task_data, ref_docs, answer_keys, events, feedbacks):
    return {
        "task_id": TASK_ID,
        "tier": tier,
        "career_level": career,
        "scenario_name": name,
        "scenario_text": text,
        "situation_from": situation_from,
        "time_pressure": time_pressure,
        "difficulty": difficulty,
        "version": "1.0",
        "industry": industry,
        "task_specific_data": task_data,
        "reference_docs": ref_docs,
        "answer_keys": answer_keys,
        "events": events,
        "feedbacks": feedbacks,
    }


# ── NCS (베트남 주방용품) — 국내 스테인리스 원판 공급업체 ──

_NCS_REF_DOCS = [
    {
        "doc_type": "ORIGIN_CONFIRMATION_TEMPLATE",
        "doc_name": "원산지확인서 양식 (국내 공급업체용)",
        "data": {
            "template_type": "domestic_supplier",
            "description": "관세청 고시 원산지확인서 표준양식. 공급업체가 기재 후 날인하여 제출.",
            "required_fields": ["공급자 상호", "품명", "HS코드", "원산지", "원산지기준 충족 여부", "발급일", "문서번호"],
        },
    },
    {
        "doc_type": "SUPPLIER_LETTER",
        "doc_name": "공급업체 회신 이메일 — 대한스틸 원산지확인서",
        "data": {
            "from": "대한스틸(주) 영업팀 최민수 과장",
            "email": "ms.choi@daehansteel.co.kr",
            "subject": "RE: 원산지확인서 발급 요청 건",
            "body": "안녕하세요, 한성키친웨어 담당자님.\n요청하신 스테인리스 냉연강판(STS304, 18/10) 건 원산지확인서를 첨부해 드립니다.\n당사 포항 공장에서 제조한 한국산 원자재입니다.\n확인 부탁드립니다.",
            "attachment": {
                "supplier_name": "대한스틸(주)",
                "product_name": "스테인리스 냉연강판 (STS304, 18/10 Cr-Ni)",
                "hs_code": "7219.32.1000",
                "origin_country": "Korea",
                "origin_criteria_met": "충족",
                "confirmation_date": "2026-03-05",
                "document_no": "OC-DHS-2026-0042",
                "manufacturing_location": "포항시 남구 철강로 100",
                "remarks": "",
            },
        },
    },
    {
        "doc_type": "PSR_TABLE",
        "doc_name": "PSR 판정 결과표 (PSR_001 연계)",
        "data": {
            "hs_code": "7219.32.1000",
            "product_name": "스테인리스 냉연강판 (STS304)",
            "fta": "한-베트남 FTA",
            "determination_result": "충족",
            "criteria_type": "CTH (세번변경기준)",
            "remarks": "제7219호 → 제7323호 세번변경 충족",
        },
    },
]

_NCS_ANSWER_KEYS = {
    "supplier_name": "대한스틸(주)",
    "product_name": "스테인리스 냉연강판 (STS304, 18/10 Cr-Ni)",
    "hs_code": "7219.32.1000",
    "origin_country": "Korea",
    "origin_criteria_met": "충족",
    "confirmation_date": "2026-03-05",
    "document_no": "OC-DHS-2026-0042",
    "bom_summary": "",
}

_NCS_TASK_DATA = {
    "exporter_company": "한성키친웨어(주)",
    "supplier_company": "대한스틸(주)",
    "supplier_contact": "최민수 과장",
    "product_name": "스테인리스 냉연강판 (STS304, 18/10 Cr-Ni)",
    "export_product": "스테인리스 프라이팬 28cm (HK-FP28)",
    "destination_country": "베트남",
    "applicable_fta": "한-베트남 FTA",
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "원산지확인서 내용 확인했어요. 공급업체 정보랑 PSR 결과 다 맞네요. 이걸로 원산지증명서 발급 준비하면 돼요.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "대부분 괜찮은데, HS코드나 원산지기준 충족 여부를 PSR 결과표랑 한 번 더 대조해보세요.",
    },
    "major_error": {
        "from": "김과장",
        "text": "공급업체 정보가 누락됐거나 PSR 판정 결과와 맞지 않는 부분이 있어요. 이대로는 원산지증명서 발급이 안 돼요. 확인하고 수정해주세요.",
    },
}


# ── Large Corp (중국 반도체) — 반도체 부품 공급업체 ──

_LARGE_REF_DOCS = [
    {
        "doc_type": "ORIGIN_CONFIRMATION_TEMPLATE",
        "doc_name": "원산지확인서 양식 (국내 공급업체용)",
        "data": {
            "template_type": "domestic_supplier",
            "description": "관세청 고시 원산지확인서 표준양식. 공급업체가 기재 후 날인하여 제출.",
            "required_fields": ["공급자 상호", "품명", "HS코드", "원산지", "원산지기준 충족 여부", "발급일", "문서번호"],
        },
    },
    {
        "doc_type": "SUPPLIER_LETTER",
        "doc_name": "공급업체 회신 이메일 — 한양반도체 원산지확인서",
        "data": {
            "from": "한양반도체(주) 품질관리팀 정세현 차장",
            "email": "sh.jung@hanyangsc.co.kr",
            "subject": "RE: 원산지확인서 발급 요청 (DRAM용 웨이퍼 건)",
            "body": "안녕하세요, 코어세미 담당자님.\n요청하신 DRAM 제조용 실리콘 웨이퍼(300mm) 건 원산지확인서를 첨부합니다.\n당사 이천 공장에서 생산한 한국산 제품입니다.\n기타 문의사항 있으시면 연락 부탁드립니다.",
            "attachment": {
                "supplier_name": "한양반도체(주)",
                "product_name": "실리콘 웨이퍼 300mm (DRAM 제조용, Grade A)",
                "hs_code": "3818.00.1010",
                "origin_country": "Korea",
                "origin_criteria_met": "충족",
                "confirmation_date": "2026-03-08",
                "document_no": "OC-HYS-2026-0187",
                "manufacturing_location": "이천시 부발읍 반도체로 55",
                "remarks": "순도 99.9999% (6N급)",
            },
        },
    },
    {
        "doc_type": "PSR_TABLE",
        "doc_name": "PSR 판정 결과표 (PSR_001 연계)",
        "data": {
            "hs_code": "3818.00.1010",
            "product_name": "실리콘 웨이퍼 300mm",
            "fta": "한-중 FTA",
            "determination_result": "충족",
            "criteria_type": "RVC 40% (부가가치기준)",
            "remarks": "국내 부가가치율 68.5% — 기준(40%) 충족",
        },
    },
]

_LARGE_ANSWER_KEYS = {
    "supplier_name": "한양반도체(주)",
    "product_name": "실리콘 웨이퍼 300mm (DRAM 제조용, Grade A)",
    "hs_code": "3818.00.1010",
    "origin_country": "Korea",
    "origin_criteria_met": "충족",
    "confirmation_date": "2026-03-08",
    "document_no": "OC-HYS-2026-0187",
    "bom_summary": "순도 99.9999% (6N급)",
}

_LARGE_TASK_DATA = {
    "exporter_company": "코어세미(주)",
    "supplier_company": "한양반도체(주)",
    "supplier_contact": "정세현 차장",
    "product_name": "실리콘 웨이퍼 300mm (DRAM 제조용, Grade A)",
    "export_product": "DDR5 SDRAM 모듈 16GB (KS-D5-16G-4800)",
    "destination_country": "중국",
    "applicable_fta": "한-중 FTA",
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "원산지확인서 확인 완료. PSR 판정 결과와 일치합니다. 원산지관리 시스템에 등록하고 원산지증명서 발급 절차 진행하세요.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "일부 항목이 PSR 판정 결과와 차이가 있네요. 공급업체 회신 내용이랑 다시 대조해보세요.",
    },
    "major_error": {
        "from": "이차장",
        "text": "원산지확인서 핵심 항목에 오류가 있어요. 이대로는 원산지관리 시스템에 등록할 수 없습니다. HS코드, 원산지기준 충족 여부 재확인하세요.",
    },
}


# ── Small Corp (일본 화장품) — 화장품 원료 공급업체 ──

_SMALL_REF_DOCS = [
    {
        "doc_type": "ORIGIN_CONFIRMATION_TEMPLATE",
        "doc_name": "원산지확인서 양식 (국내 공급업체용)",
        "data": {
            "template_type": "domestic_supplier",
            "description": "관세청 고시 원산지확인서 표준양식. 공급업체가 기재 후 날인하여 제출.",
            "required_fields": ["공급자 상호", "품명", "HS코드", "원산지", "원산지기준 충족 여부", "발급일", "문서번호"],
        },
    },
    {
        "doc_type": "SUPPLIER_LETTER",
        "doc_name": "공급업체 회신 이메일 — 코스모바이오 원산지확인서",
        "data": {
            "from": "코스모바이오(주) 원료사업부 한지영 대리",
            "email": "jy.han@cosmobio.co.kr",
            "subject": "RE: 히알루론산 원료 원산지확인서 발급 요청",
            "body": "안녕하세요, K-뷰티랩 담당자님.\n요청하신 히알루론산 원액(HA, 화장품 등급) 건 원산지확인서를 보내드립니다.\n당사 춘천 공장에서 발효 공법으로 생산한 한국산 원료입니다.\n확인 후 회신 부탁드립니다.",
            "attachment": {
                "supplier_name": "코스모바이오(주)",
                "product_name": "히알루론산 원액 (HA, 화장품 등급, 1% Solution)",
                "hs_code": "3913.90.9000",
                "origin_country": "Korea",
                "origin_criteria_met": "충족",
                "confirmation_date": "2026-03-03",
                "document_no": "OC-CMB-2026-0091",
                "manufacturing_location": "춘천시 동면 바이오로 22",
                "remarks": "",
            },
        },
    },
    {
        "doc_type": "PSR_TABLE",
        "doc_name": "PSR 판정 결과표 (PSR_001 연계)",
        "data": {
            "hs_code": "3913.90.9000",
            "product_name": "히알루론산 원액 (HA)",
            "fta": "한-일 RCEP",
            "determination_result": "충족",
            "criteria_type": "CTSH (소호변경기준)",
            "remarks": "제3913호 → 제3304호 세번변경 충족",
        },
    },
]

_SMALL_ANSWER_KEYS = {
    "supplier_name": "코스모바이오(주)",
    "product_name": "히알루론산 원액 (HA, 화장품 등급, 1% Solution)",
    "hs_code": "3913.90.9000",
    "origin_country": "Korea",
    "origin_criteria_met": "충족",
    "confirmation_date": "2026-03-03",
    "document_no": "OC-CMB-2026-0091",
    "bom_summary": "",
}

_SMALL_TASK_DATA = {
    "exporter_company": "K-뷰티랩(주)",
    "supplier_company": "코스모바이오(주)",
    "supplier_contact": "한지영 대리",
    "product_name": "히알루론산 원액 (HA, 화장품 등급, 1% Solution)",
    "export_product": "프리미엄 시트 마스크 세트",
    "destination_country": "일본",
    "applicable_fta": "한-일 RCEP",
}

_SMALL_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "원산지확인서 잘 정리했네. 이걸로 원산지증명서 발급 준비해줘.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "몇 군데 확인이 필요해 보여. 공급업체가 보내준 내용이랑 다시 대조해봐.",
    },
    "major_error": {
        "from": "박대표",
        "text": "원산지확인서 내용이 PSR 결과랑 맞지 않아. 이대로는 원산지증명서 발급이 안 돼. 다시 확인해줘.",
    },
}


# ── 이벤트 ──

def _events_ncs():
    """NCS: 간단한 on_load 안내 이벤트."""
    return [
        {
            "trigger": "on_load",
            "type": "info",
            "text": "김과장: 대한스틸에서 원산지확인서 회신 왔어요. 확인하고 내용 정리해주세요.",
            "requires_response": False,
        }
    ]


def _events_large():
    """Large Corp: on_load 이벤트."""
    return [
        {
            "trigger": "on_load",
            "type": "info",
            "text": "이차장: 한양반도체에서 원산지확인서 이메일 왔으니까 PSR 결과랑 대조해서 확인해.",
            "requires_response": False,
        }
    ]


# ── 3개 시나리오 생성 (3 Tier x staff) ──

OC_SCENARIOS = [
    # === NCS (베트남 주방용품) ===
    _make_scenario(
        tier="ncs", career="staff",
        name="원산지확인서 수집 -- NCS/사원",
        text=(
            "한성키친웨어 수출팀 신입사원. 베트남 바이어에게 수출할 스테인리스 프라이팬의 "
            "FTA 원산지증명서 발급을 준비하고 있다. 김과장이 '원재료 공급업체인 대한스틸에 "
            "원산지확인서 발급을 요청했는데, 방금 이메일로 회신이 왔어요. 첨부된 원산지확인서 "
            "내용을 확인하고, PSR 판정 결과랑 대조해서 정리해주세요'라고 지시했다."
        ),
        situation_from="manager", time_pressure=False, difficulty=1, industry=None,
        task_data=_NCS_TASK_DATA, ref_docs=_NCS_REF_DOCS,
        answer_keys=_NCS_ANSWER_KEYS, events=_events_ncs(),
        feedbacks=_NCS_FEEDBACKS,
    ),

    # === Large Corp (중국 반도체) ===
    _make_scenario(
        tier="large_corp", career="staff",
        name="원산지확인서 수집 -- 대기업/사원",
        text=(
            "코어세미 해외영업팀 신입. 중국 상해 바이어에게 수출하는 DDR5 SDRAM 모듈의 "
            "원산지증명서 발급을 위해 부품 공급업체의 원산지확인서를 수집해야 한다. "
            "이차장이 '한양반도체에서 웨이퍼 건 원산지확인서가 메일로 왔으니까, "
            "PSR 판정 결과표랑 대조해서 내용 맞는지 확인하고 정리해줘'라고 지시했다."
        ),
        situation_from="manager", time_pressure=False, difficulty=2, industry="반도체",
        task_data=_LARGE_TASK_DATA, ref_docs=_LARGE_REF_DOCS,
        answer_keys=_LARGE_ANSWER_KEYS, events=_events_large(),
        feedbacks=_LARGE_FEEDBACKS,
    ),

    # === Small Corp (일본 화장품) ===
    _make_scenario(
        tier="small_corp", career="staff",
        name="원산지확인서 수집 -- 중소/사원",
        text=(
            "K-뷰티랩 수출팀 신입. 일본 도쿄 바이어에게 시트 마스크를 수출하기 위해 "
            "원산지증명서 발급을 준비 중이다. 박대표가 '코스모바이오에서 히알루론산 원료 "
            "원산지확인서를 보내줬어. 확인하고 PSR 판정 결과랑 맞는지 대조해봐'라고 말했다."
        ),
        situation_from="manager", time_pressure=False, difficulty=1, industry="화장품",
        task_data=_SMALL_TASK_DATA, ref_docs=_SMALL_REF_DOCS,
        answer_keys=_SMALL_ANSWER_KEYS, events=None,
        feedbacks=_SMALL_FEEDBACKS,
    ),
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 OC_001 관련 데이터 삭제 (task_results FK 먼저) ──
        oc_scenario_ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == TASK_ID)
        )).scalars().all()
        if oc_scenario_ids:
            await db.execute(
                delete(TaskResult).where(TaskResult.scenario_id.in_(oc_scenario_ids))
            )
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.flush()
        print("기존 OC_001 시나리오/가이드/매핑 삭제 완료")

        # ── 2. 가이드 텍스트 삽입 ──
        for gt in OC_GUIDE_TEXTS:
            obj = TaskGuideText(task_id=TASK_ID, **gt)
            db.add(obj)
        await db.flush()
        print(f"TaskGuideTexts: {len(OC_GUIDE_TEXTS)}개 추가 (8필드 x 3레벨)")

        # ── 3. 필드 매핑 삽입 ──
        for fm in OC_FIELD_MAPPINGS:
            obj = TaskFieldMapping(task_id=TASK_ID, **fm)
            db.add(obj)
        await db.flush()
        print(f"TaskFieldMappings: {len(OC_FIELD_MAPPINGS)}개 추가")

        # ── 4. 시나리오 삽입 ──
        for s_data in OC_SCENARIOS:
            scenario = Scenario(**s_data)
            db.add(scenario)
        await db.flush()
        print(f"Scenarios: {len(OC_SCENARIOS)}개 추가 (3 Tier x staff)")

        await db.commit()

        # ── 5. 요약 ──
        print(f"\nOC_001 원산지확인서 수집 시딩 완료!")
        print(f"   TaskGuideTexts: {len(OC_GUIDE_TEXTS)}개")
        print(f"   TaskFieldMappings: {len(OC_FIELD_MAPPINGS)}개")
        print(f"   Scenarios: {len(OC_SCENARIOS)}개")
        print(f"\n시나리오 목록:")
        for s in OC_SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
