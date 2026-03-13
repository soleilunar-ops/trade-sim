"""T39: EXHIBIT_001 시드 — 3 시나리오 + 45 가이드텍스트 + 0 매핑 + 15 필드 + 1 레이아웃.

전시회 후속 업무: ScenarioBar + FormPanel(50%) + EmailEditorPanel(50%) + FeedbackPanel.
명함 정리, 유망도 평가, 팔로업 이메일, 출장 보고.
3종: NCS/사원, 대기업/대리, 중소/과장.
실행: docker-compose exec backend python -m scripts.seed_exhibition_scenarios
"""
import asyncio
from sqlalchemy import select, delete
from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_guide_text import TaskGuideText
from app.models.task_field_mapping import TaskFieldMapping
from app.models.task_field import TaskField
from app.models.task_layout import TaskLayout
from app.models.task_data_flow import TaskDataFlow
from app.models.task_result import TaskResult

TASK_ID = "EXHIBIT_001"

# ============================================================
# 1. 가이드 텍스트: 15 필드 × 3 레벨 = 45개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # ── section: card ──

    # company_name
    {"field_key": "company_name", "guide_level": 3,
     "guide_text": "명함에 적힌 회사명을 정확히 입력하세요. 영문 회사명이면 영문 그대로, 한글이면 한글로 기재합니다. 회사명은 추후 CRM 등록과 팔로업 이메일의 기본 정보가 되므로, 약어나 축약 없이 정식 명칭을 사용하세요. 예: Vietnam Food Import Co., Tokyo Electronics Trading 등."},
    {"field_key": "company_name", "guide_level": 2,
     "guide_text": "명함 상 정식 회사명. 영문이면 영문 그대로 입력. CRM 등록 기준."},
    {"field_key": "company_name", "guide_level": 1,
     "guide_text": "회사명 입력"},

    # contact_name
    {"field_key": "contact_name", "guide_level": 3,
     "guide_text": "명함에 적힌 담당자 이름을 입력하세요. 외국인 이름은 명함에 표기된 대로(영문/현지어) 기재합니다. 팔로업 이메일에서 수신자 이름으로 사용되므로 철자를 정확히 확인하세요. 성과 이름을 모두 입력합니다."},
    {"field_key": "contact_name", "guide_level": 2,
     "guide_text": "담당자 이름. 명함 표기 그대로. 팔로업 이메일 수신자로 사용."},
    {"field_key": "contact_name", "guide_level": 1,
     "guide_text": "담당자 이름 입력"},

    # position
    {"field_key": "position", "guide_level": 3,
     "guide_text": "담당자의 직위/직책을 입력하세요. 명함에 표기된 영문 직책(Purchasing Manager, Director, Senior Buyer 등)을 그대로 기재합니다. 직책에 따라 의사결정 권한이 다르므로 유망도 평가 시 참고 자료가 됩니다. 직책이 높을수록 거래 성사 가능성이 높습니다."},
    {"field_key": "position", "guide_level": 2,
     "guide_text": "직위/직책. 명함 표기 그대로. 의사결정 권한 파악에 참고."},
    {"field_key": "position", "guide_level": 1,
     "guide_text": "직책 입력"},

    # email
    {"field_key": "email", "guide_level": 3,
     "guide_text": "담당자의 이메일 주소를 정확히 입력하세요. 팔로업 이메일의 수신 주소로 직접 사용되므로 철자 하나라도 틀리면 메일이 반송됩니다. 명함에 이메일이 여러 개 있으면 업무용(회사 도메인) 이메일을 우선 입력하세요."},
    {"field_key": "email", "guide_level": 2,
     "guide_text": "이메일 주소. 팔로업 발송 주소. 회사 도메인 우선."},
    {"field_key": "email", "guide_level": 1,
     "guide_text": "이메일 입력"},

    # phone
    {"field_key": "phone", "guide_level": 3,
     "guide_text": "담당자의 전화번호를 입력하세요. 해외 바이어의 경우 국가 코드를 포함하여 입력합니다. 예: +84-28-1234-5678 (베트남), +81-3-1234-5678 (일본). 긴급 연락이나 이메일 미회신 시 전화 팔로업에 필요합니다."},
    {"field_key": "phone", "guide_level": 2,
     "guide_text": "전화번호. 국가코드 포함. 이메일 미회신 시 전화 팔로업용."},
    {"field_key": "phone", "guide_level": 1,
     "guide_text": "전화번호 입력"},

    # country
    {"field_key": "country", "guide_level": 3,
     "guide_text": "바이어의 소재 국가를 입력하세요. 한글로 기재합니다(예: 베트남, 일본, 미국). 국가별로 수출 규제, FTA 적용 여부, 물류 조건이 달라지므로 정확한 국가 정보는 후속 거래 검토의 기본입니다."},
    {"field_key": "country", "guide_level": 2,
     "guide_text": "소재 국가. 한글 기재. FTA/물류 조건 검토 기준."},
    {"field_key": "country", "guide_level": 1,
     "guide_text": "국가 입력"},

    # product_interest
    {"field_key": "product_interest", "guide_level": 3,
     "guide_text": "바이어가 관심을 보인 제품/품목을 입력하세요. 전시회 부스에서 논의한 내용을 기반으로 구체적인 품목명을 기재합니다. 예: 냉동새우, CNC 선반, 반도체 부품 등. 팔로업 이메일에서 제품별 견적/카탈로그를 첨부할 때 참고합니다."},
    {"field_key": "product_interest", "guide_level": 2,
     "guide_text": "관심 제품/품목. 부스 상담 내용 기반. 팔로업 시 견적 첨부 참고."},
    {"field_key": "product_interest", "guide_level": 1,
     "guide_text": "관심 품목 입력"},

    # meeting_note
    {"field_key": "meeting_note", "guide_level": 3,
     "guide_text": "전시회에서 나눈 대화의 핵심 내용을 메모하세요. 구체적인 수량, 가격, 납기 논의가 있었는지, 샘플 요청이 있었는지, 경쟁사 제품 사용 여부 등을 기록합니다. 이 내용이 유망도 등급 판단의 근거가 됩니다. 구체적 수량/가격 논의가 있으면 A등급, 관심만 표명했으면 B등급, 인사 교환만 했으면 C등급입니다."},
    {"field_key": "meeting_note", "guide_level": 2,
     "guide_text": "상담 핵심 메모. 수량/가격 논의 여부가 유망도 등급 판단 근거. A=구체적 논의, B=관심 표명, C=인사만."},
    {"field_key": "meeting_note", "guide_level": 1,
     "guide_text": "상담 메모"},

    # prospect_grade
    {"field_key": "prospect_grade", "guide_level": 3,
     "guide_text": "바이어 유망도 등급을 선택하세요. A등급: 구체적인 수량, 가격, 납기까지 논의한 바이어. 즉시 팔로업 대상입니다. B등급: 제품에 관심을 표명하고 카탈로그나 샘플을 요청한 바이어. 추후 팔로업 대상입니다. C등급: 인사 교환만 한 바이어. 뉴스레터 등록 정도로 관리합니다. A등급 바이어에게는 반드시 1주일 내 팔로업 이메일을 보내야 합니다."},
    {"field_key": "prospect_grade", "guide_level": 2,
     "guide_text": "유망도 등급. A=구체적 수량/가격 논의 → 즉시 팔로업, B=관심 표명 → 추후 팔로업, C=인사 교환만 → 뉴스레터."},
    {"field_key": "prospect_grade", "guide_level": 1,
     "guide_text": "유망도 등급 선택"},

    # ── section: followup ──

    # email_subject
    {"field_key": "email_subject", "guide_level": 3,
     "guide_text": "팔로업 이메일 제목을 작성하세요. 전시회명과 자사명을 포함하면 수신자가 어디서 만났는지 바로 기억할 수 있습니다. 예: 'Re: [호치민 식품박람회 2026] 한양식품 팔로업'. 제목이 명확해야 스팸 처리되지 않고 열람률이 높아집니다."},
    {"field_key": "email_subject", "guide_level": 2,
     "guide_text": "이메일 제목. 전시회명 + 자사명 포함 권장. 명확한 제목 = 높은 열람률."},
    {"field_key": "email_subject", "guide_level": 1,
     "guide_text": "이메일 제목 작성"},

    # email_body
    {"field_key": "email_body", "guide_level": 3,
     "guide_text": "팔로업 이메일 본문을 작성하세요. 구성: (1) 인사 + 전시회에서 만난 것 상기, (2) 논의했던 제품/관심사 언급, (3) 견적서/카탈로그 첨부 안내, (4) 미팅 제안 또는 다음 단계 제시. 전시회 종료 후 1주일 이내(골든타임)에 발송해야 효과적입니다. 비즈니스 영어로 작성하되, 간결하고 구체적으로 쓰세요."},
    {"field_key": "email_body", "guide_level": 2,
     "guide_text": "이메일 본문. 인사→제품 언급→견적 안내→다음 단계 제시 순서. 1주일 내 발송이 골든타임."},
    {"field_key": "email_body", "guide_level": 1,
     "guide_text": "이메일 본문 작성"},

    # follow_up_date
    {"field_key": "follow_up_date", "guide_level": 3,
     "guide_text": "팔로업 예정일을 입력하세요. 전시회 종료 후 1주일 이내가 이상적인 팔로업 시점입니다. 이 기간을 '골든타임'이라고 하며, 바이어가 전시회 기억이 생생할 때 연락해야 응답률이 높습니다. A등급 바이어는 3~5일 내, B등급은 1~2주 내가 적절합니다."},
    {"field_key": "follow_up_date", "guide_level": 2,
     "guide_text": "팔로업 예정일. 골든타임 = 전시회 후 1주일. A등급: 3~5일 내, B등급: 1~2주 내."},
    {"field_key": "follow_up_date", "guide_level": 1,
     "guide_text": "팔로업 날짜 입력"},

    # ── section: report ──

    # exhibition_name
    {"field_key": "exhibition_name", "guide_level": 3,
     "guide_text": "참가한 전시회의 정식 명칭을 입력하세요. 연도를 포함하여 정확히 기재합니다. 예: '호치민 식품박람회 2026'. 출장 보고서와 사내 CRM에 등록할 때 전시회명이 기준이 되므로 약어 없이 전체 이름을 사용하세요."},
    {"field_key": "exhibition_name", "guide_level": 2,
     "guide_text": "전시회 정식 명칭. 연도 포함. 출장 보고서 및 CRM 등록 기준."},
    {"field_key": "exhibition_name", "guide_level": 1,
     "guide_text": "전시회명 입력"},

    # exhibition_date
    {"field_key": "exhibition_date", "guide_level": 3,
     "guide_text": "전시회 개최일(또는 방문일)을 입력하세요. 여러 날에 걸친 전시회라면 본인이 방문한 날짜를 기재합니다. 출장 보고서 작성과 팔로업 시점 계산의 기준이 됩니다. 형식: YYYY-MM-DD."},
    {"field_key": "exhibition_date", "guide_level": 2,
     "guide_text": "전시회 개최일/방문일. 출장 보고 및 팔로업 시점 계산 기준."},
    {"field_key": "exhibition_date", "guide_level": 1,
     "guide_text": "전시회 날짜 입력"},

    # total_contacts
    {"field_key": "total_contacts", "guide_level": 3,
     "guide_text": "전시회에서 수집한 총 명함 수를 입력하세요. 출장 보고서에 기재할 전체 접촉 건수입니다. 실제 상담이 이루어진 건수를 기준으로 하며, 단순 명함 교환만 한 경우도 포함합니다. 이 수치는 전시회 참가 성과를 정량적으로 평가하는 기본 지표입니다."},
    {"field_key": "total_contacts", "guide_level": 2,
     "guide_text": "수집 명함 수. 전시회 참가 성과의 정량 지표."},
    {"field_key": "total_contacts", "guide_level": 1,
     "guide_text": "명함 수 입력"},
]

# ============================================================
# 2. 필드 매핑: 없음 (참조문서 없음)
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 15개
# ============================================================

FIELDS = [
    # ── Section: card (명함 정보) ──
    {
        "field_key": "company_name", "field_label": "회사명",
        "field_type": "text", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "card", "placeholder": "Vietnam Food Import Co.",
        "help_text": "명함에 적힌 정식 회사명",
    },
    {
        "field_key": "contact_name", "field_label": "담당자 이름",
        "field_type": "text", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "card", "placeholder": "Nguyen Van A",
        "help_text": "명함에 적힌 담당자 성명",
    },
    {
        "field_key": "position", "field_label": "직위/직책",
        "field_type": "text", "field_order": 3, "is_required": False, "is_critical": False,
        "section": "card", "placeholder": "Purchasing Manager",
        "help_text": "담당자 직위 또는 직책",
    },
    {
        "field_key": "email", "field_label": "이메일",
        "field_type": "text", "field_order": 4, "is_required": False, "is_critical": True,
        "section": "card", "placeholder": "nguyen@vfimport.com",
        "help_text": "팔로업 이메일 발송 주소",
    },
    {
        "field_key": "phone", "field_label": "전화번호",
        "field_type": "text", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "card", "placeholder": "+84-28-1234-5678",
        "help_text": "국가코드 포함 전화번호",
    },
    {
        "field_key": "country", "field_label": "국가",
        "field_type": "text", "field_order": 6, "is_required": False, "is_critical": True,
        "section": "card", "placeholder": "베트남",
        "help_text": "바이어 소재 국가",
    },
    {
        "field_key": "product_interest", "field_label": "관심 품목",
        "field_type": "text", "field_order": 7, "is_required": False, "is_critical": False,
        "section": "card", "placeholder": "냉동새우",
        "help_text": "바이어가 관심을 보인 제품/품목",
    },
    {
        "field_key": "meeting_note", "field_label": "상담 메모",
        "field_type": "textarea", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "card", "placeholder": "",
        "help_text": "전시회에서 나눈 대화 핵심 내용",
    },
    {
        "field_key": "prospect_grade", "field_label": "유망도 등급",
        "field_type": "select", "field_order": 9, "is_required": False, "is_critical": True,
        "section": "card",
        "options": {"choices": ["A", "B", "C"]},
        "help_text": "A=구체적 논의, B=관심 표명, C=인사 교환만",
    },

    # ── Section: followup (팔로업) ──
    {
        "field_key": "email_subject", "field_label": "이메일 제목",
        "field_type": "text", "field_order": 10, "is_required": False, "is_critical": False,
        "section": "followup", "placeholder": "",
        "help_text": "팔로업 이메일 제목",
    },
    {
        "field_key": "email_body", "field_label": "이메일 본문",
        "field_type": "textarea", "field_order": 11, "is_required": False, "is_critical": False,
        "section": "followup", "placeholder": "",
        "help_text": "팔로업 이메일 본문",
    },
    {
        "field_key": "follow_up_date", "field_label": "팔로업 예정일",
        "field_type": "date", "field_order": 12, "is_required": False, "is_critical": False,
        "section": "followup", "placeholder": "2026-03-20",
        "help_text": "팔로업 이메일 발송 예정일",
    },

    # ── Section: report (보고) ──
    {
        "field_key": "exhibition_name", "field_label": "전시회명",
        "field_type": "text", "field_order": 13, "is_required": False, "is_critical": False,
        "section": "report", "placeholder": "호치민 식품박람회 2026",
        "help_text": "참가한 전시회 정식 명칭",
    },
    {
        "field_key": "exhibition_date", "field_label": "전시회 날짜",
        "field_type": "date", "field_order": 14, "is_required": False, "is_critical": False,
        "section": "report", "placeholder": "2026-03-10",
        "help_text": "전시회 개최일 또는 방문일",
    },
    {
        "field_key": "total_contacts", "field_label": "총 명함 수",
        "field_type": "number", "field_order": 15, "is_required": False, "is_critical": False,
        "section": "report", "placeholder": "5",
        "help_text": "전시회에서 수집한 총 명함 수",
    },
]

# ============================================================
# 4. 레이아웃
# ============================================================

LAYOUT_DESKTOP = {
    "top": "ScenarioBar",
    "left": {"panel": "FormPanel", "width": "50%"},
    "center": {"panel": "EmailEditorPanel", "width": "50%"},
    "bottom": "FeedbackPanel",
}

LAYOUT_MOBILE = {
    "tabs": [
        {"name": "작성", "panel": "FormPanel"},
        {"name": "이메일", "panel": "EmailEditorPanel"},
    ],
    "default_tab": "작성",
}

# ============================================================
# 5. 시나리오 3종
# ============================================================

# ── Scenario 1: NCS / staff — 명함 정리 + A등급 바이어 이메일 팔로업 ──

_NCS_ANSWER_KEYS = {
    "company_name": "Vietnam Food Import Co.",
    "contact_name": "Nguyen Van A",
    "position": "Purchasing Manager",
    "email": "nguyen@vfimport.com",
    "phone": "+84-28-1234-5678",
    "country": "베트남",
    "product_interest": "냉동새우",
    "meeting_note": "",
    "prospect_grade": "A",
    "email_subject": "",
    "email_body": "",
    "follow_up_date": "2026-03-20",
    "exhibition_name": "호치민 식품박람회 2026",
    "exhibition_date": "2026-03-10",
    "total_contacts": "5",
}

_NCS_TASK_DATA = {
    "steps": ["card_input", "email_followup"],
    "exhibition": "호치민 식품박람회 2026",
    "card_count": 5,
}

_NCS_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "명함 정리 잘 했고, A등급 분류도 적절해요. 팔로업 이메일 빨리 보내는 게 좋아. 박람회 끝나고 1주일 내가 골든타임이야.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "유망도 등급이 좀 달라. 구체적인 수량/가격 논의가 있었으면 A, 관심만 표명했으면 B야.",
    },
    "major_error": {
        "from": "김과장",
        "text": "명함 기본 정보부터 정확히 입력해야 해. 회사명, 담당자, 이메일이 핵심이야.",
    },
}

# ── Scenario 2: large_corp / senior — 명함 10장 정리 + 3건 팔로업 + 간단 보고 ──

_LARGE_ANSWER_KEYS = {
    "company_name": "Hanoi Machine Tools JSC",
    "contact_name": "Tran Duc B",
    "position": "Technical Director",
    "email": "tran@hmt.vn",
    "phone": "+84-24-9876-5432",
    "country": "베트남",
    "product_interest": "CNC 선반",
    "meeting_note": "",
    "prospect_grade": "A",
    "email_subject": "",
    "email_body": "",
    "follow_up_date": "2026-03-22",
    "exhibition_name": "하노이 산업기계전 2026",
    "exhibition_date": "2026-03-12",
    "total_contacts": "10",
}

_LARGE_TASK_DATA = {
    "steps": ["card_input", "email_followup", "report"],
    "exhibition": "하노이 산업기계전 2026",
    "card_count": 10,
}

_LARGE_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "명함 정리 깔끔하고, A등급 분류 기준도 맞아. 팔로업 이메일 3건 빨리 보내고, 방문 결과 보고도 간결하게 잘 정리했어.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "유망도 등급 기준을 다시 한번 확인해봐. 구체적인 수량/가격 논의가 있었던 업체만 A등급이야. 관심만 보인 건 B로 분류해야 해.",
    },
    "major_error": {
        "from": "이차장",
        "text": "명함 기본 정보가 빠져 있어. 회사명, 담당자, 이메일, 국가는 반드시 입력해야 팔로업이 가능해. 기본부터 다시 정리해.",
    },
}

# ── Scenario 3: sme / manager — 명함 정리 + 팔로업 + 출장 보고서 작성 ──

_SME_ANSWER_KEYS = {
    "company_name": "Tokyo Electronics Trading",
    "contact_name": "Tanaka Yuki",
    "position": "Senior Buyer",
    "email": "tanaka@tet.co.jp",
    "phone": "+81-3-1234-5678",
    "country": "일본",
    "product_interest": "반도체 부품",
    "meeting_note": "",
    "prospect_grade": "A",
    "email_subject": "",
    "email_body": "",
    "follow_up_date": "2026-03-25",
    "exhibition_name": "도쿄 전자부품 전시회 2026",
    "exhibition_date": "2026-03-15",
    "total_contacts": "8",
}

_SME_TASK_DATA = {
    "steps": ["card_input", "email_followup", "report"],
    "exhibition": "도쿄 전자부품 전시회 2026",
    "card_count": 8,
}

_SME_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "명함 정리, 팔로업, 출장 보고까지 잘 정리했어. 핵심 소견이랑 후속 액션플랜도 명확하네. 이대로 진행하면 돼.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "유망도 등급 분류가 좀 다른 것 같아. 구체적인 거래 논의가 있었던 바이어만 A등급이야. 다시 확인해봐.",
    },
    "major_error": {
        "from": "박대표",
        "text": "기본 명함 정보부터 정확히 입력해야지. 회사명, 담당자, 이메일, 국가가 빠지면 팔로업 자체가 안 돼. 처음부터 다시 정리해.",
    },
}

SCENARIOS = [
    # NCS / staff — 명함 정리 + A등급 바이어 이메일 팔로업
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "전시회 후속 업무 — NCS/사원 (명함 정리 + 팔로업)",
        "scenario_text": (
            "한양식품 해외영업팀에서 근무 중이다. 김과장이 "
            "'지난주 호치민 식품박람회에서 받은 명함 5장 정리해줘. "
            "유망도 평가해서 A등급 바이어한테는 팔로업 이메일 보내야 해. "
            "구체적으로 수량이랑 가격 논의했던 업체가 A등급이야.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 1,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _NCS_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _NCS_ANSWER_KEYS,
        "events": [],
        "feedbacks": _NCS_FEEDBACKS,
    },
    # large_corp / senior — 명함 10장 정리 + 3건 팔로업 + 간단 보고
    {
        "tier": "large_corp",
        "career_level": "senior",
        "scenario_name": "전시회 후속 업무 — 대기업/대리 (명함 정리 + 팔로업 + 보고)",
        "scenario_text": (
            "대한무역 해외영업팀 대리로 근무 중이다. 이차장이 "
            "'하노이 산업기계전에서 명함 10장 받았어. "
            "정리하고 A등급 3개 업체한테 팔로업 이메일 보내줘. "
            "간단하게 방문 결과 보고도 해.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "산업기계",
        "task_specific_data": _LARGE_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _LARGE_ANSWER_KEYS,
        "events": [],
        "feedbacks": _LARGE_FEEDBACKS,
    },
    # sme / manager — 명함 정리 + 팔로업 + 출장 보고서 작성
    {
        "tier": "sme",
        "career_level": "manager",
        "scenario_name": "전시회 후속 업무 — 중소/과장 (명함 정리 + 팔로업 + 출장 보고)",
        "scenario_text": (
            "세진전자 무역팀 과장이다. 박대표가 "
            "'도쿄 전자부품 전시회 다녀왔으니까 결과 보고해줘. "
            "명함 정리하고, A등급 바이어 팔로업하고, 출장 보고서까지 만들어야 해. "
            "핵심 소견이랑 후속 액션플랜도 넣어.'라고 말했다."
        ),
        "situation_from": "ceo",
        "time_pressure": False,
        "difficulty": 3,
        "version": "1.0",
        "industry": "전자부품",
        "task_specific_data": _SME_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _SME_ANSWER_KEYS,
        "events": [],
        "feedbacks": _SME_FEEDBACKS,
    },
]

# ============================================================
# 6. 데이터 플로우 없음 (독립 태스크)
# ============================================================


# ============================================================
# 시드 실행
# ============================================================

async def seed():
    async with async_session() as db:
        # ── 1. 기존 EXHIBIT_001 관련 데이터 삭제 (idempotent) ──
        # task_results가 scenario_id를 참조하므로 먼저 삭제
        existing_scenario_ids = (await db.execute(
            select(Scenario.id).where(Scenario.task_id == TASK_ID)
        )).scalars().all()
        if existing_scenario_ids:
            await db.execute(
                delete(TaskResult).where(TaskResult.scenario_id.in_(existing_scenario_ids))
            )
        await db.execute(delete(Scenario).where(Scenario.task_id == TASK_ID))
        await db.execute(delete(TaskGuideText).where(TaskGuideText.task_id == TASK_ID))
        await db.execute(delete(TaskFieldMapping).where(TaskFieldMapping.task_id == TASK_ID))
        await db.execute(delete(TaskField).where(TaskField.task_id == TASK_ID))
        await db.execute(delete(TaskLayout).where(TaskLayout.task_id == TASK_ID))
        await db.execute(delete(TaskDataFlow).where(TaskDataFlow.from_task_id == TASK_ID))
        await db.flush()
        print(f"  기존 {TASK_ID} 관련 데이터 삭제 완료")

        # ── 2. task_fields 삽입 ──
        for f in FIELDS:
            db.add(TaskField(task_id=TASK_ID, **f))
        await db.flush()
        print(f"  TaskFields: {len(FIELDS)}개 추가")

        # ── 3. task_layout 삽입 ──
        db.add(TaskLayout(
            task_id=TASK_ID,
            layout_desktop=LAYOUT_DESKTOP,
            layout_mobile=LAYOUT_MOBILE,
        ))
        await db.flush()
        print(f"  TaskLayout: 1개 추가")

        # ── 4. 시나리오 삽입 ──
        for s in SCENARIOS:
            db.add(Scenario(task_id=TASK_ID, **s))
        await db.flush()
        print(f"  Scenarios: {len(SCENARIOS)}개 추가")

        # ── 5. 가이드 텍스트 삽입 ──
        for g in GUIDE_TEXTS:
            db.add(TaskGuideText(task_id=TASK_ID, **g))
        await db.flush()
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (15필드 x 3레벨)")

        # ── 6. 필드 매핑 삽입 (없음) ──
        for m in FIELD_MAPPINGS:
            db.add(TaskFieldMapping(task_id=TASK_ID, **m))
        await db.flush()
        print(f"  TaskFieldMappings: {len(FIELD_MAPPINGS)}개 추가")

        await db.commit()

        # ── 7. 요약 ──
        print(f"\n  {TASK_ID}: "
              f"{len(FIELDS)}필드, "
              f"{len(SCENARIOS)}시나리오, "
              f"{len(GUIDE_TEXTS)}가이드, "
              f"{len(FIELD_MAPPINGS)}매핑, "
              f"1레이아웃, "
              f"0플로우 (독립 태스크)")
        print(f"\n  시나리오 목록:")
        for s in SCENARIOS:
            print(f"   {s['tier']:12s} x {s['career_level']:8s} -> {s['scenario_name']}")


if __name__ == "__main__":
    asyncio.run(seed())
