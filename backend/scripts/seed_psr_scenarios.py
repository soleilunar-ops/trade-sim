"""PSR_001 시드 — 6 시나리오 + 30 가이드텍스트 + 1 필드매핑.

PSR_001: FTA 품목별 원산지 기준(PSR) 판정. CalcPanel에서 RVC 계산,
FormPanel에서 판정 결과를 기입. HS_001에서 확인한 HS코드를 기반으로
FTA 협정별 PSR 기준 충족 여부를 판정한다.

3 Tier × 2 Career(staff, senior) = 6 시나리오.
- NCS: 베트남 주방용품 (HS 7323.93, 한-아세안 FTA)
- 대기업: 중국 반도체 (HS 8542.32, 한-중 FTA)
- 중소: 일본 화장품 (HS 3304.99, RCEP)

실행: docker-compose exec backend python -m scripts.seed_psr_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_result import TaskResult

TASK_ID = "PSR_001"

# ============================================================
# 1. 가이드 텍스트: 10 필드 × 3 레벨 = 30개
# ============================================================
# Lv3 = 상세 (신입 사원용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

PSR_GUIDE_TEXTS = [
    # ── hs_code ──
    {"field_key": "hs_code", "guide_level": 3,
     "guide_text": "PSR 판정 대상 품목의 HS코드(6자리)를 입력하세요. HS_001에서 확인한 코드를 참조합니다. FTA 협정별 PSR은 HS 6자리(소호) 기준으로 규정되어 있으므로, 10자리 중 앞 6자리만 입력합니다."},
    {"field_key": "hs_code", "guide_level": 2,
     "guide_text": "HS 6자리. HS_001 결과 참조. FTA PSR은 소호(6자리) 기준."},
    {"field_key": "hs_code", "guide_level": 1,
     "guide_text": "HS 6자리 코드"},

    # ── product_name ──
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "PSR 판정 대상 품목의 한글 품명을 입력하세요. 원산지증명서(C/O)에 기재될 품명과 동일하게 작성합니다. 예: 스테인리스강 프라이팬 28cm."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "한글 품명. C/O 기재 품명과 일치."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "품명"},

    # ── fta_agreement ──
    {"field_key": "fta_agreement", "guide_level": 3,
     "guide_text": "적용할 FTA 협정을 선택하세요. 수출 대상국과 체결된 FTA를 확인해야 합니다. 예: 베트남→한-아세안 FTA, 중국→한-중 FTA, 일본→RCEP 등. 같은 국가라도 협정에 따라 PSR 기준이 다를 수 있으니, 관세 혜택이 큰 협정을 선택하는 것이 유리합니다."},
    {"field_key": "fta_agreement", "guide_level": 2,
     "guide_text": "수출국별 FTA 선택. 협정마다 PSR 기준 상이."},
    {"field_key": "fta_agreement", "guide_level": 1,
     "guide_text": "FTA 선택"},

    # ── origin_criteria ──
    {"field_key": "origin_criteria", "guide_level": 3,
     "guide_text": "해당 HS코드에 적용되는 원산지 결정기준을 선택하세요. CTC(세번변경): 비원산지 재료의 HS코드가 완제품과 다른 세번으로 변경되어야 함. RVC(부가가치): 역내산 재료 비율이 일정 비율 이상이어야 함. CTC+RVC(결합): 두 기준 모두 충족 필요. 완전생산: 역내에서 완전히 생산된 물품."},
    {"field_key": "origin_criteria", "guide_level": 2,
     "guide_text": "CTC=세번변경, RVC=부가가치, 결합=둘 다. PSR표 확인."},
    {"field_key": "origin_criteria", "guide_level": 1,
     "guide_text": "PSR표 기준 선택"},

    # ── ctc_rule ──
    {"field_key": "ctc_rule", "guide_level": 3,
     "guide_text": "CTC(세번변경) 기준의 변경 단위를 선택하세요. CC(2단위): 류 변경 — 가장 엄격. CTH(4단위): 호 변경 — 일반적 기준. CTSH(6단위): 소호 변경 — 가장 완화된 기준. PSR 테이블에서 해당 HS코드의 CTC 규칙을 확인하세요. RVC 단독 기준이면 '해당없음'을 선택합니다."},
    {"field_key": "ctc_rule", "guide_level": 2,
     "guide_text": "CC(2단위)=류, CTH(4단위)=호, CTSH(6단위)=소호 변경."},
    {"field_key": "ctc_rule", "guide_level": 1,
     "guide_text": "변경 단위 선택"},

    # ── rvc_threshold ──
    {"field_key": "rvc_threshold", "guide_level": 3,
     "guide_text": "FTA 협정에서 요구하는 RVC(역내부가가치) 최소 비율(%)을 입력하세요. PSR 테이블에서 해당 HS코드의 RVC 기준치를 확인합니다. 예: 한-아세안 FTA는 FOB 기준 40%, 한-중 FTA는 45% 등. CTC 단독 기준이면 빈칸으로 둡니다."},
    {"field_key": "rvc_threshold", "guide_level": 2,
     "guide_text": "PSR표의 RVC 최소 비율. 한-아세안=40%, 한-중=45% 등."},
    {"field_key": "rvc_threshold", "guide_level": 1,
     "guide_text": "RVC 기준(%)"},

    # ── rvc_calculated ──
    {"field_key": "rvc_calculated", "guide_level": 3,
     "guide_text": "실제 RVC 계산값(%)입니다. 공식: (제품 총가치 - 비원산지 재료비) / 제품 총가치 × 100. CalcPanel에서 제품 총가치와 비원산지 재료비를 입력하면 자동 계산됩니다. 이 값이 RVC 기준치 이상이면 원산지 충족입니다."},
    {"field_key": "rvc_calculated", "guide_level": 2,
     "guide_text": "자동 계산. (총가치-비원산지비)/총가치×100."},
    {"field_key": "rvc_calculated", "guide_level": 1,
     "guide_text": "자동 계산"},

    # ── total_value ──
    {"field_key": "total_value", "guide_level": 3,
     "guide_text": "제품의 총가치(USD)를 입력하세요. FOB 가격 기준으로 산정합니다. BOM(원재료 명세)의 국산 재료비 + 수입 재료비 + 가공비 + 이윤 등을 포함한 총 제조원가 또는 FOB 판매가를 기준으로 합니다."},
    {"field_key": "total_value", "guide_level": 2,
     "guide_text": "FOB 기준 총가치. 재료비+가공비+이윤 포함."},
    {"field_key": "total_value", "guide_level": 1,
     "guide_text": "총가치 (USD)"},

    # ── non_originating_value ──
    {"field_key": "non_originating_value", "guide_level": 3,
     "guide_text": "비원산지(수입) 재료의 가치(USD)를 입력하세요. BOM에서 수입 원재료 비용의 합계입니다. 원산지가 불분명한 재료도 비원산지로 분류합니다. 이 금액이 클수록 RVC가 낮아져 원산지 충족이 어려워집니다."},
    {"field_key": "non_originating_value", "guide_level": 2,
     "guide_text": "수입 재료비 합계. 원산지 불분명 시 비원산지 처리."},
    {"field_key": "non_originating_value", "guide_level": 1,
     "guide_text": "비원산지 재료비"},

    # ── determination_result ──
    {"field_key": "determination_result", "guide_level": 3,
     "guide_text": "PSR 판정 결과를 선택하세요. RVC 계산값이 기준치 이상이고 CTC 기준도 충족하면 '원산지 충족'입니다. 하나라도 미달이면 '원산지 불충족'을 선택합니다. BOM 자료가 불충분하거나 경계값(±2% 이내)이면 '추가 검토 필요'를 선택하세요."},
    {"field_key": "determination_result", "guide_level": 2,
     "guide_text": "RVC≥기준치이면 충족. 경계값(±2%)이면 추가 검토."},
    {"field_key": "determination_result", "guide_level": 1,
     "guide_text": "판정 결과"},
]

# ============================================================
# 2. 필드 매핑: PSR_001 ← HS_001 참조
# ============================================================

PSR_FIELD_MAPPINGS = [
    {
        "field_key": "hs_code",
        "source_doc": "HS",
        "source_field": "hs_code_10",
        "highlight_color": "blue",
    },
]


# ============================================================
# 3. 시나리오 데이터: 3 Tier × 2 Career = 6개
# ============================================================

# ── PSR 참조 테이블 (reference_docs) 팩토리 ──

def _psr_table_doc(hs_code, agreement, criteria_text, rvc_threshold, ctc_rule, notes):
    """PSR_TABLE 타입 참조문서를 생성한다."""
    return {
        "doc_type": "PSR_TABLE",
        "doc_name": f"{agreement} PSR (HS {hs_code})",
        "data": {
            "hs_code": hs_code,
            "agreement": agreement,
            "origin_criteria": criteria_text,
            "rvc_threshold": rvc_threshold,
            "ctc_rule": ctc_rule,
            "notes": notes,
        },
    }


def _bom_doc(product_name, items):
    """BOM(원재료 명세) 참조문서를 생성한다."""
    return {
        "doc_type": "BOM",
        "doc_name": f"BOM — {product_name}",
        "data": {
            "product": product_name,
            "items": items,
        },
    }


# ── 피드백 생성 ──

def _psr_feedbacks(who, career):
    """PSR 판정 결과에 대한 피드백을 생성한다."""
    if career == "staff":
        return {
            "normal": {
                "from": who,
                "text": "PSR 판정이 정확하네요. RVC 계산도 맞고, 판정 근거도 명확해요. 이 결과로 원산지확인서 수집 진행하면 됩니다.",
            },
            "minor_error": {
                "from": who,
                "text": "RVC 계산은 맞는데, 판정 기준 선택이 좀 다른 것 같아요. PSR 테이블을 다시 확인해보세요.",
            },
            "major_error": {
                "from": who,
                "text": "RVC 계산이 잘못됐어요. 비원산지 재료비를 다시 확인하고, BOM 자료 기준으로 재계산해주세요.",
            },
        }
    else:  # senior
        return {
            "normal": {
                "from": who,
                "text": "PSR 판정 확인했어요. 판정 근거 타당합니다. C/O 발급 절차 진행하세요.",
            },
            "minor_error": {
                "from": who,
                "text": "판정 기준이 좀 애매한 부분이 있어요. PSR 테이블 재확인 후 수정해주세요.",
            },
            "major_error": {
                "from": who,
                "text": "이 판정 결과로는 C/O 발급이 안 돼요. RVC 계산부터 다시 해야 합니다.",
            },
        }


# ── 시나리오 팩토리 ──

def _make_scenario(tier, career, name, text, difficulty, industry,
                   task_data, ref_docs, answer_keys, feedbacks):
    """PSR_001 시나리오를 생성한다."""
    return {
        "task_id": TASK_ID,
        "tier": tier,
        "career_level": career,
        "scenario_name": name,
        "scenario_text": text,
        "situation_from": "manager",
        "time_pressure": career == "senior",
        "difficulty": difficulty,
        "version": "1.0",
        "industry": industry,
        "task_specific_data": task_data,
        "reference_docs": ref_docs,
        "answer_keys": answer_keys,
        "events": [],
        "feedbacks": feedbacks,
    }


# ══════════════════════════════════════════════════════════════
# NCS — 베트남 스테인리스 주방용품 (한-아세안 FTA)
# ══════════════════════════════════════════════════════════════

_NCS_PSR_REF_DOCS = [
    _psr_table_doc(
        hs_code="7323.93",
        agreement="한-아세안 FTA",
        criteria_text="RVC 40% 또는 CTC 4단위 변경",
        rvc_threshold=40,
        ctc_rule="HS 4단위(소호) 변경",
        notes="역내산 재료 비율이 FOB 기준 40% 이상이면 원산지 인정",
    ),
    _bom_doc("스테인리스 프라이팬 28cm", [
        {"material": "스테인리스 원판 (STS 304)", "origin": "국산", "cost_usd": 30000, "ratio": "60%"},
        {"material": "베이크라이트 손잡이", "origin": "국산", "cost_usd": 7500, "ratio": "15%"},
        {"material": "테프론 코팅재", "origin": "수입 (일본)", "cost_usd": 5000, "ratio": "10%"},
        {"material": "포장재 (박스+완충재)", "origin": "국산", "cost_usd": 7500, "ratio": "15%"},
    ]),
]

_NCS_TASK_DATA = {
    "product_name": "스테인리스 프라이팬 28cm (HK-FP28)",
    "product_name_en": "Stainless Steel Frying Pan 28cm",
    "target_country": "Vietnam",
    "target_fta": "한-아세안 FTA",
    "hs_code_from_prev": "7323.93.1000",
}

# staff: 명확한 충족 케이스 — RVC 62%, 기준 40%
_NCS_ANSWER_STAFF = {
    "hs_code": "7323.93",
    "product_name": "스테인리스강 프라이팬 28cm",
    "fta_agreement": "한-아세안 FTA",
    "origin_criteria": "RVC (부가가치)",
    "ctc_rule": "CTH (4단위)",
    "rvc_threshold": 40,
    "rvc_calculated": 90.0,  # (50000 - 5000) / 50000 * 100
    "total_value": 50000,
    "non_originating_value": 5000,
    "determination_result": "원산지 충족",
}

# senior: 경계값 케이스 — RVC 42%, 기준 40% → 충족이지만 면밀한 분석 필요
_NCS_ANSWER_SENIOR = {
    "hs_code": "7323.93",
    "product_name": "스테인리스강 프라이팬 28cm",
    "fta_agreement": "한-아세안 FTA",
    "origin_criteria": "RVC (부가가치)",
    "ctc_rule": "CTH (4단위)",
    "rvc_threshold": 40,
    "rvc_calculated": 42.0,  # (50000 - 29000) / 50000 * 100
    "total_value": 50000,
    "non_originating_value": 29000,
    "determination_result": "원산지 충족",
}

_NCS_REF_DOCS_SENIOR = [
    _psr_table_doc(
        hs_code="7323.93",
        agreement="한-아세안 FTA",
        criteria_text="RVC 40% 또는 CTC 4단위 변경",
        rvc_threshold=40,
        ctc_rule="HS 4단위(소호) 변경",
        notes="역내산 재료 비율이 FOB 기준 40% 이상이면 원산지 인정. 경계값 주의.",
    ),
    _bom_doc("스테인리스 프라이팬 28cm (원가 변동 건)", [
        {"material": "스테인리스 원판 (STS 304)", "origin": "국산", "cost_usd": 12000, "ratio": "24%"},
        {"material": "베이크라이트 손잡이", "origin": "국산", "cost_usd": 4500, "ratio": "9%"},
        {"material": "테프론 코팅재", "origin": "수입 (일본)", "cost_usd": 14000, "ratio": "28%"},
        {"material": "니켈 도금 부품", "origin": "수입 (중국)", "cost_usd": 15000, "ratio": "30%"},
        {"material": "포장재 (박스+완충재)", "origin": "국산", "cost_usd": 4500, "ratio": "9%"},
    ]),
]


# ══════════════════════════════════════════════════════════════
# 대기업 — 중국 반도체 메모리 (한-중 FTA)
# ══════════════════════════════════════════════════════════════

_LARGE_PSR_REF_DOCS = [
    _psr_table_doc(
        hs_code="8542.32",
        agreement="한-중 FTA",
        criteria_text="RVC 45% 또는 CTC 6단위 변경",
        rvc_threshold=45,
        ctc_rule="HS 6단위(소호) 변경",
        notes="전자집적회로(IC)의 경우 CTC 6단위 변경 또는 RVC 45% 이상. 웨이퍼 공정이 역내에서 수행되면 실질적 변형으로 인정.",
    ),
    _bom_doc("DDR5 SDRAM 모듈 16GB", [
        {"material": "실리콘 웨이퍼 (가공)", "origin": "국산", "cost_usd": 200000, "ratio": "44.4%"},
        {"material": "패키징 기판(PCB)", "origin": "국산", "cost_usd": 80000, "ratio": "17.8%"},
        {"material": "본딩 와이어 (금)", "origin": "수입 (일본)", "cost_usd": 50000, "ratio": "11.1%"},
        {"material": "에폭시 몰딩 컴파운드", "origin": "수입 (미국)", "cost_usd": 30000, "ratio": "6.7%"},
        {"material": "테스트+번인 공정", "origin": "국산", "cost_usd": 60000, "ratio": "13.3%"},
        {"material": "포장·물류비", "origin": "국산", "cost_usd": 30000, "ratio": "6.7%"},
    ]),
]

_LARGE_TASK_DATA = {
    "product_name": "DDR5 SDRAM 모듈 16GB (KS-D5-16G-4800)",
    "product_name_en": "DDR5 SDRAM Module 16GB",
    "target_country": "China",
    "target_fta": "한-중 FTA",
    "hs_code_from_prev": "8542.32.1010",
}

# staff: 명확한 충족 — RVC 82.2%, 기준 45%
_LARGE_ANSWER_STAFF = {
    "hs_code": "8542.32",
    "product_name": "DDR5 SDRAM 모듈 16GB",
    "fta_agreement": "한-중 FTA",
    "origin_criteria": "RVC (부가가치)",
    "ctc_rule": "CTSH (6단위)",
    "rvc_threshold": 45,
    "rvc_calculated": 82.2,  # (450000 - 80000) / 450000 * 100
    "total_value": 450000,
    "non_originating_value": 80000,
    "determination_result": "원산지 충족",
}

# senior: 경계값 — RVC 46.7%, 기준 45% → 충족이나 환율/원가 변동에 취약
_LARGE_ANSWER_SENIOR = {
    "hs_code": "8542.32",
    "product_name": "DDR5 SDRAM 모듈 16GB",
    "fta_agreement": "한-중 FTA",
    "origin_criteria": "RVC (부가가치)",
    "ctc_rule": "CTSH (6단위)",
    "rvc_threshold": 45,
    "rvc_calculated": 46.7,  # (450000 - 240000) / 450000 * 100
    "total_value": 450000,
    "non_originating_value": 240000,
    "determination_result": "원산지 충족",
}

_LARGE_REF_DOCS_SENIOR = [
    _psr_table_doc(
        hs_code="8542.32",
        agreement="한-중 FTA",
        criteria_text="RVC 45% 또는 CTC 6단위 변경",
        rvc_threshold=45,
        ctc_rule="HS 6단위(소호) 변경",
        notes="전자집적회로(IC)의 경우 CTC 6단위 변경 또는 RVC 45% 이상. 수입 원재료 비중이 높아 RVC 경계값 주의.",
    ),
    _bom_doc("DDR5 SDRAM 모듈 16GB (원가 재산정 건)", [
        {"material": "실리콘 웨이퍼 (가공)", "origin": "국산", "cost_usd": 120000, "ratio": "26.7%"},
        {"material": "패키징 기판(PCB)", "origin": "국산", "cost_usd": 50000, "ratio": "11.1%"},
        {"material": "본딩 와이어 (금)", "origin": "수입 (일본)", "cost_usd": 90000, "ratio": "20.0%"},
        {"material": "에폭시 몰딩 컴파운드", "origin": "수입 (미국)", "cost_usd": 60000, "ratio": "13.3%"},
        {"material": "EDA 라이선스 비용", "origin": "수입 (미국)", "cost_usd": 90000, "ratio": "20.0%"},
        {"material": "테스트+번인 공정", "origin": "국산", "cost_usd": 25000, "ratio": "5.6%"},
        {"material": "포장·물류비", "origin": "국산", "cost_usd": 15000, "ratio": "3.3%"},
    ]),
]


# ══════════════════════════════════════════════════════════════
# 중소기업 — 일본 화장품 (RCEP)
# ══════════════════════════════════════════════════════════════

_SMALL_PSR_REF_DOCS = [
    _psr_table_doc(
        hs_code="3304.99",
        agreement="RCEP",
        criteria_text="RVC 40% 또는 CTC 4단위 변경",
        rvc_threshold=40,
        ctc_rule="HS 4단위(소호) 변경",
        notes="화장품류(33류)는 RCEP에서 RVC 40% 또는 CTH 기준 적용. 원액 성분의 원산지가 핵심.",
    ),
    _bom_doc("히알루론산 시트 마스크", [
        {"material": "부직포 시트", "origin": "국산", "cost_usd": 3200, "ratio": "20%"},
        {"material": "히알루론산 원액", "origin": "국산", "cost_usd": 6400, "ratio": "40%"},
        {"material": "정제수+보존제", "origin": "국산", "cost_usd": 1600, "ratio": "10%"},
        {"material": "향료·색소", "origin": "수입 (프랑스)", "cost_usd": 1600, "ratio": "10%"},
        {"material": "알루미늄 파우치 포장", "origin": "국산", "cost_usd": 1600, "ratio": "10%"},
        {"material": "외부 박스", "origin": "국산", "cost_usd": 1600, "ratio": "10%"},
    ]),
]

_SMALL_TASK_DATA = {
    "product_name": "히알루론산 시트 마스크",
    "product_name_en": "Hyaluronic Acid Sheet Mask",
    "target_country": "Japan",
    "target_fta": "RCEP",
    "hs_code_from_prev": "3304.99.1000",
}

# staff: 명확한 충족 — RVC 90%, 기준 40%
_SMALL_ANSWER_STAFF = {
    "hs_code": "3304.99",
    "product_name": "히알루론산 시트 마스크",
    "fta_agreement": "RCEP",
    "origin_criteria": "RVC (부가가치)",
    "ctc_rule": "CTH (4단위)",
    "rvc_threshold": 40,
    "rvc_calculated": 90.0,  # (16000 - 1600) / 16000 * 100
    "total_value": 16000,
    "non_originating_value": 1600,
    "determination_result": "원산지 충족",
}

# senior: 경계값 — RVC 41.25%, 기준 40% → 충족이나 향료 원가 변동 시 미충족 위험
_SMALL_ANSWER_SENIOR = {
    "hs_code": "3304.99",
    "product_name": "히알루론산 시트 마스크",
    "fta_agreement": "RCEP",
    "origin_criteria": "RVC (부가가치)",
    "ctc_rule": "CTH (4단위)",
    "rvc_threshold": 40,
    "rvc_calculated": 41.25,  # (16000 - 9400) / 16000 * 100
    "total_value": 16000,
    "non_originating_value": 9400,
    "determination_result": "원산지 충족",
}

_SMALL_REF_DOCS_SENIOR = [
    _psr_table_doc(
        hs_code="3304.99",
        agreement="RCEP",
        criteria_text="RVC 40% 또는 CTC 4단위 변경",
        rvc_threshold=40,
        ctc_rule="HS 4단위(소호) 변경",
        notes="화장품류(33류) RCEP 기준. 수입 원료 비중이 높아 RVC 경계값 주의 필요.",
    ),
    _bom_doc("히알루론산 시트 마스크 (원가 변동 건)", [
        {"material": "부직포 시트", "origin": "국산", "cost_usd": 1600, "ratio": "10%"},
        {"material": "히알루론산 원액", "origin": "국산", "cost_usd": 3200, "ratio": "20%"},
        {"material": "정제수+보존제", "origin": "국산", "cost_usd": 800, "ratio": "5%"},
        {"material": "프리미엄 향료·색소", "origin": "수입 (프랑스)", "cost_usd": 6400, "ratio": "40%"},
        {"material": "나이아신아마이드 원료", "origin": "수입 (독일)", "cost_usd": 3000, "ratio": "18.75%"},
        {"material": "알루미늄 파우치+박스", "origin": "국산", "cost_usd": 1000, "ratio": "6.25%"},
    ]),
]


# ============================================================
# 4. 6개 시나리오 조립
# ============================================================

PSR_SCENARIOS = [
    # ── NCS / staff ──
    _make_scenario(
        tier="ncs", career="staff",
        name="PSR 판정 — NCS/사원",
        text=(
            "한성키친웨어 수출팀 사원. 김과장이 '베트남 바이어한테 관세 혜택 받으려면 "
            "FTA 원산지증명서가 필요한데, 먼저 우리 프라이팬이 한-아세안 FTA 원산지 기준을 "
            "충족하는지 판정해줘. PSR 테이블이랑 BOM 자료 줄 테니까, RVC 계산해서 "
            "결과 보고해줘'라고 지시했다."
        ),
        difficulty=2, industry=None,
        task_data=_NCS_TASK_DATA, ref_docs=_NCS_PSR_REF_DOCS,
        answer_keys=_NCS_ANSWER_STAFF,
        feedbacks=_psr_feedbacks("김과장", "staff"),
    ),
    # ── NCS / senior ──
    _make_scenario(
        tier="ncs", career="senior",
        name="PSR 판정 — NCS/대리",
        text=(
            "한성키친웨어 수출팀 대리. 베트남 수출 건의 원산지 판정을 진행해야 한다. "
            "최근 수입 원재료 비중이 높아져 RVC가 기준치에 근접하고 있다는 보고가 있었다. "
            "변동된 원가 기준으로 PSR 판정을 재수행하고, 충족 여부를 정확히 판단하라. "
            "경계값이면 추가 검토가 필요할 수 있다."
        ),
        difficulty=3, industry=None,
        task_data=_NCS_TASK_DATA, ref_docs=_NCS_REF_DOCS_SENIOR,
        answer_keys=_NCS_ANSWER_SENIOR,
        feedbacks=_psr_feedbacks("김과장", "senior"),
    ),

    # ── 대기업 / staff ──
    _make_scenario(
        tier="large_corp", career="staff",
        name="PSR 판정 — 대기업/사원",
        text=(
            "코어세미 FTA 관리팀 사원. 이차장이 '상해 Digital Technology 수출 건 "
            "한-중 FTA 적용 검토해봐. DDR5 메모리 모듈 HS 8542.32에 대한 PSR 기준 확인하고, "
            "우리 공정의 RVC 계산해줘. BOM 자료는 생산관리팀에서 받아놨어'라고 지시했다."
        ),
        difficulty=2, industry="반도체",
        task_data=_LARGE_TASK_DATA, ref_docs=_LARGE_PSR_REF_DOCS,
        answer_keys=_LARGE_ANSWER_STAFF,
        feedbacks=_psr_feedbacks("이차장", "staff"),
    ),
    # ── 대기업 / senior ──
    _make_scenario(
        tier="large_corp", career="senior",
        name="PSR 판정 — 대기업/대리",
        text=(
            "코어세미 FTA 관리팀 대리. 상해 건 한-중 FTA 적용을 위한 PSR 재판정이 필요하다. "
            "최근 EDA 라이선스 비용 증가와 원재료 가격 변동으로 RVC가 기준치에 근접한다는 "
            "경고가 생산관리팀에서 올라왔다. 변동 원가 기반으로 RVC를 재계산하고, "
            "원산지 충족 여부를 판정하라."
        ),
        difficulty=3, industry="반도체",
        task_data=_LARGE_TASK_DATA, ref_docs=_LARGE_REF_DOCS_SENIOR,
        answer_keys=_LARGE_ANSWER_SENIOR,
        feedbacks=_psr_feedbacks("이차장", "senior"),
    ),

    # ── 중소 / staff ──
    _make_scenario(
        tier="small_corp", career="staff",
        name="PSR 판정 — 중소/사원",
        text=(
            "K-뷰티랩 수출팀 사원. 박대표가 '도쿄 바이어가 RCEP 원산지증명서 요청했어. "
            "우리 시트 마스크가 RCEP 원산지 기준에 맞는지 먼저 확인해봐. "
            "PSR 테이블에서 HS 3304.99 기준 찾고, BOM 보고 RVC 계산해줘'라고 말했다."
        ),
        difficulty=2, industry="화장품",
        task_data=_SMALL_TASK_DATA, ref_docs=_SMALL_PSR_REF_DOCS,
        answer_keys=_SMALL_ANSWER_STAFF,
        feedbacks=_psr_feedbacks("박대표", "staff"),
    ),
    # ── 중소 / senior ──
    _make_scenario(
        tier="small_corp", career="senior",
        name="PSR 판정 — 중소/대리",
        text=(
            "K-뷰티랩 수출팀 대리. 도쿄 바이어 건 RCEP 원산지 판정을 재검토해야 한다. "
            "최근 프리미엄 라인으로 제품을 업그레이드하면서 프랑스산 향료와 독일산 원료 "
            "비중이 크게 늘었다. 변경된 BOM 기준으로 RVC를 재계산하고, "
            "RCEP 원산지 충족 여부를 정확히 판정하라."
        ),
        difficulty=3, industry="화장품",
        task_data=_SMALL_TASK_DATA, ref_docs=_SMALL_REF_DOCS_SENIOR,
        answer_keys=_SMALL_ANSWER_SENIOR,
        feedbacks=_psr_feedbacks("박대표", "senior"),
    ),
]


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 PSR_001 관련 데이터 삭제 (task_results FK 먼저) ──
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
        print("기존 PSR_001 시나리오/가이드/매핑 삭제 완료")

        # ── 2. 가이드 텍스트 삽입 ──
        for gt in PSR_GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **gt))
        await db.flush()
        print(f"TaskGuideTexts: {len(PSR_GUIDE_TEXTS)}개 추가 (10필드 x 3레벨)")

        # ── 3. 필드 매핑 삽입 ──
        for fm in PSR_FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **fm))
        await db.flush()
        print(f"TaskFieldMappings: {len(PSR_FIELD_MAPPINGS)}개 추가")

        # ── 4. 시나리오 삽입 ──
        for s_data in PSR_SCENARIOS:
            db.add(Scenario(**s_data))
        await db.flush()
        print(f"Scenarios: {len(PSR_SCENARIOS)}개 추가 (3 Tier x 2 Career)")

        await db.commit()

        # ── 5. 요약 ──
        print(f"\nPSR_001 시딩 완료!")
        print(f"   TaskGuideTexts: {len(PSR_GUIDE_TEXTS)}개")
        print(f"   TaskFieldMappings: {len(PSR_FIELD_MAPPINGS)}개")
        print(f"   Scenarios: {len(PSR_SCENARIOS)}개")
        print(f"\n시나리오 목록:")
        for s in PSR_SCENARIOS:
            d = s["difficulty"]
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']} (난이도 {d})")
        print(f"\nPSR_TABLE doc_type 사용 (참조문서 타입)")


if __name__ == "__main__":
    asyncio.run(seed())
