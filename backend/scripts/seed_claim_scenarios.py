"""Step 5.16: CLAIM_001 시드 — 6 시나리오 + 42 가이드텍스트 + 0 매핑 + 14 필드 + 1 레이아웃.

T37 클레임 대응: ScenarioBar + FormPanel(50%) + EmailEditorPanel(50%) + FeedbackPanel.
3유형(수량/품질/지연) × 2역할(수출자/수입자) = 6종 시나리오.
실행: docker-compose exec backend python -m scripts.seed_claim_scenarios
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

TASK_ID = "CLAIM_001"

# ============================================================
# 1. 가이드 텍스트: 14 필드 × 3 레벨 = 42개
# ============================================================
# Lv3 = 상세 (신입용), Lv2 = 간략 (대리용), Lv1 = 최소 (과장용)

GUIDE_TEXTS = [
    # ── claim_type ──
    {"field_key": "claim_type", "guide_level": 3,
     "guide_text": "클레임 유형을 선택하세요. '수량클레임'은 계약 수량과 실제 인도 수량이 다른 경우(과부족), '품질클레임'은 제품 품질이 계약 조건이나 샘플 기준에 미달하는 경우(변색, 불량, 규격 불일치 등), '지연클레임'은 약정 선적일 또는 납기를 초과하여 손해가 발생한 경우입니다. 클레임 유형에 따라 증빙 서류와 대응 방법이 달라지므로 정확히 구분해야 합니다."},
    {"field_key": "claim_type", "guide_level": 2,
     "guide_text": "수량클레임=과부족, 품질클레임=불량·변색·규격불일치, 지연클레임=납기 초과. 유형에 따라 증빙·대응 상이."},
    {"field_key": "claim_type", "guide_level": 1,
     "guide_text": "클레임 유형 선택"},

    # ── claim_role ──
    {"field_key": "claim_role", "guide_level": 3,
     "guide_text": "클레임에서 우리 회사의 입장을 선택하세요. '수출자'인 경우 바이어로부터 클레임을 접수하여 대응하는 입장이고, '수입자'인 경우 수출자에게 클레임을 제기하는 입장입니다. 수출자는 사과·보상 방안 제시가 중심이고, 수입자는 증빙 확보·보상 요구가 중심입니다."},
    {"field_key": "claim_role", "guide_level": 2,
     "guide_text": "수출자=클레임 접수·대응, 수입자=클레임 제기·보상 요구. 역할에 따라 이메일 톤 상이."},
    {"field_key": "claim_role", "guide_level": 1,
     "guide_text": "우리 회사 입장"},

    # ── claim_date ──
    {"field_key": "claim_date", "guide_level": 3,
     "guide_text": "클레임 발생일 또는 클레임 접수일을 입력하세요. 수출자 입장이면 바이어로부터 클레임을 접수한 날짜, 수입자 입장이면 하자를 발견하고 클레임을 제기하는 날짜입니다. 클레임 시효(통상 화물 인수 후 일정 기간)와 관련되므로 정확한 일자 기록이 중요합니다."},
    {"field_key": "claim_date", "guide_level": 2,
     "guide_text": "클레임 접수/제기 일자. 시효 관리 중요. YYYY-MM-DD 형식."},
    {"field_key": "claim_date", "guide_level": 1,
     "guide_text": "클레임 일자"},

    # ── product_name ──
    {"field_key": "product_name", "guide_level": 3,
     "guide_text": "클레임 대상 제품명을 입력하세요. 계약서, PO, CI 등에 기재된 정식 제품명을 사용합니다. 복수 품목인 경우 주요 품목명을 기재하고 상세는 클레임 내용에 작성합니다."},
    {"field_key": "product_name", "guide_level": 2,
     "guide_text": "클레임 대상 제품명. 계약서·PO 기재명 사용."},
    {"field_key": "product_name", "guide_level": 1,
     "guide_text": "제품명"},

    # ── order_no ──
    {"field_key": "order_no", "guide_level": 3,
     "guide_text": "해당 거래의 주문번호(PO No.)를 입력하세요. 클레임은 특정 거래 건에 대해 제기되므로, PO 번호를 통해 어떤 주문인지 명확히 특정해야 합니다. 계약서나 발주서에서 확인할 수 있습니다."},
    {"field_key": "order_no", "guide_level": 2,
     "guide_text": "주문번호(PO No.). 거래 건 특정용."},
    {"field_key": "order_no", "guide_level": 1,
     "guide_text": "주문번호"},

    # ── claim_description ──
    {"field_key": "claim_description", "guide_level": 3,
     "guide_text": "클레임의 구체적인 내용을 작성하세요. 수량클레임이면 계약 수량 대비 실제 인도 수량과 차이, 품질클레임이면 구체적인 불량 내용(변색, 파손, 규격 불일치 등)과 불량률, 지연클레임이면 약정일과 실제 인도일 차이 및 지연 사유를 기재합니다. 사실 관계를 객관적으로 기술해야 합니다."},
    {"field_key": "claim_description", "guide_level": 2,
     "guide_text": "클레임 상세 내용. 수량 차이, 불량 내용, 지연 일수 등 사실 관계 기술."},
    {"field_key": "claim_description", "guide_level": 1,
     "guide_text": "클레임 내용 기술"},

    # ── claimed_amount ──
    {"field_key": "claimed_amount", "guide_level": 3,
     "guide_text": "클레임 청구 금액을 원화(KRW) 단위로 입력하세요. 수출자 입장이면 바이어가 청구한 금액, 수입자 입장이면 우리가 수출자에게 청구하는 금액입니다. 수량클레임은 부족분 단가 × 수량, 품질클레임은 불량품 가액 또는 수리비, 지연클레임은 계약서 페널티 조항에 따른 금액으로 산정합니다."},
    {"field_key": "claimed_amount", "guide_level": 2,
     "guide_text": "클레임 금액(KRW). 수량=부족분 가액, 품질=불량 가액, 지연=페널티 금액."},
    {"field_key": "claimed_amount", "guide_level": 1,
     "guide_text": "청구 금액"},

    # ── evidence_docs ──
    {"field_key": "evidence_docs", "guide_level": 3,
     "guide_text": "클레임 증빙 서류를 기재하세요. 수량클레임은 PL(Packing List), B/L, 입고 검수 기록이 주요 증빙이며, 품질클레임은 품질검사성적서, 제3자 검정보고서(SGS 등), 사진이 필요합니다. 지연클레임은 계약서 납기 조항, 실제 선적/인도일 확인 서류가 증빙입니다. 증빙이 충실할수록 보상 협상에 유리합니다."},
    {"field_key": "evidence_docs", "guide_level": 2,
     "guide_text": "증빙 서류. 수량=PL·B/L, 품질=검사보고서·사진, 지연=계약서·선적기록."},
    {"field_key": "evidence_docs", "guide_level": 1,
     "guide_text": "증빙서류 목록"},

    # ── damage_photos ──
    {"field_key": "damage_photos", "guide_level": 3,
     "guide_text": "손상 또는 불량 사진 파일명을 입력하세요. 품질클레임에서는 불량 상태를 사진으로 촬영하여 증거로 보관합니다. 수량클레임에서도 포장 상태 등을 촬영할 수 있습니다. 해당사항 없으면 비워두세요."},
    {"field_key": "damage_photos", "guide_level": 2,
     "guide_text": "손상/불량 사진 파일명. 품질클레임 시 필수. 없으면 공란."},
    {"field_key": "damage_photos", "guide_level": 1,
     "guide_text": "사진 파일"},

    # ── response_type ──
    {"field_key": "response_type", "guide_level": 3,
     "guide_text": "클레임 대응 방식을 선택하세요. '전액보상'은 클레임 금액 전액을 인정하여 보상하는 것이고, '일부보상'은 일정 비율만 인정하여 보상(과실 분담)하는 것입니다. '거절'은 클레임을 인정하지 않는 것이며, '재선적'은 부족분이나 대체품을 다시 보내는 것입니다. 수출자 입장에서는 대응 방식을, 수입자 입장에서는 요구 방식을 선택합니다."},
    {"field_key": "response_type", "guide_level": 2,
     "guide_text": "전액보상/일부보상/거절/재선적. 수출자=대응방식, 수입자=요구방식 선택."},
    {"field_key": "response_type", "guide_level": 1,
     "guide_text": "대응 방식"},

    # ── response_amount ──
    {"field_key": "response_amount", "guide_level": 3,
     "guide_text": "실제 보상(합의) 금액을 원화(KRW) 단위로 입력하세요. 전액보상이면 클레임 청구 금액과 동일하고, 일부보상이면 협의된 금액을 입력합니다. 거절이면 0, 재선적이면 재선적 비용(물류비 포함)을 입력합니다. 수입자 입장에서는 요구 금액을 입력합니다."},
    {"field_key": "response_amount", "guide_level": 2,
     "guide_text": "보상/합의 금액(KRW). 전액=청구액, 일부=협의액, 거절=0, 재선적=재선적비용."},
    {"field_key": "response_amount", "guide_level": 1,
     "guide_text": "보상 금액"},

    # ── response_deadline ──
    {"field_key": "response_deadline", "guide_level": 3,
     "guide_text": "클레임 처리 기한을 입력하세요. 수출자 입장이면 보상 완료 예정일 또는 재선적 예정일이고, 수입자 입장이면 수출자에게 회신을 요구하는 기한입니다. 상대방과의 신뢰를 위해 합리적인 기한을 설정하고 준수해야 합니다."},
    {"field_key": "response_deadline", "guide_level": 2,
     "guide_text": "처리 기한. 수출자=보상 완료일, 수입자=회신 요구 기한. YYYY-MM-DD."},
    {"field_key": "response_deadline", "guide_level": 1,
     "guide_text": "처리 기한"},

    # ── internal_report ──
    {"field_key": "internal_report", "guide_level": 3,
     "guide_text": "내부 보고서를 작성하세요. 상사에게 보고하는 형식으로, 클레임 개요(유형, 상대방, 금액), 경위, 원인 분석, 대응 방안(보상 방식, 금액, 일정), 재발 방지 대책 순으로 정리합니다. 한국어 직장 보고체로 작성합니다."},
    {"field_key": "internal_report", "guide_level": 2,
     "guide_text": "내부 보고서. 클레임 개요→경위→원인→대응방안→재발방지 순서. 보고체."},
    {"field_key": "internal_report", "guide_level": 1,
     "guide_text": "내부 보고서 작성"},

    # ── external_email ──
    {"field_key": "external_email", "guide_level": 3,
     "guide_text": "상대방(바이어 또는 수출자)에게 보낼 이메일 본문을 작성하세요. 수출자 입장이면 사과와 보상 방안을 제시하는 이메일이고, 수입자 입장이면 클레임 내용과 보상 요구를 전달하는 이메일입니다. 비즈니스 영어 또는 한국어로, 정중하면서도 명확하게 작성합니다. 주문번호, 클레임 내용, 증빙 서류, 요구/제안 사항을 포함합니다."},
    {"field_key": "external_email", "guide_level": 2,
     "guide_text": "상대방 이메일. 수출자=사과+보상방안, 수입자=클레임통보+보상요구. 주문번호·금액 포함."},
    {"field_key": "external_email", "guide_level": 1,
     "guide_text": "이메일 작성"},
]

# ============================================================
# 2. 필드 매핑: 없음
# ============================================================

FIELD_MAPPINGS = []

# ============================================================
# 3. 태스크 필드: 14개
# ============================================================

FIELDS = [
    # Section: claim (클레임 기본 정보)
    {
        "field_key": "claim_type", "field_label": "클레임 유형",
        "field_type": "select", "field_order": 1, "is_required": False, "is_critical": True,
        "section": "claim",
        "options": {"choices": ["수량클레임", "품질클레임", "지연클레임"]},
        "help_text": "클레임 유형 (수량/품질/지연)",
    },
    {
        "field_key": "claim_role", "field_label": "우리 회사 입장",
        "field_type": "select", "field_order": 2, "is_required": False, "is_critical": True,
        "section": "claim",
        "options": {"choices": ["수출자", "수입자"]},
        "help_text": "클레임에서 우리 회사의 역할",
    },
    {
        "field_key": "claim_date", "field_label": "클레임 일자",
        "field_type": "date", "field_order": 3, "is_required": False, "is_critical": True,
        "section": "claim", "placeholder": "2026-03-20",
        "help_text": "클레임 접수/제기 일자",
    },
    {
        "field_key": "product_name", "field_label": "제품명",
        "field_type": "text", "field_order": 4, "is_required": False, "is_critical": False,
        "section": "claim", "placeholder": "냉동새우",
        "help_text": "클레임 대상 제품명",
    },
    {
        "field_key": "order_no", "field_label": "주문번호",
        "field_type": "text", "field_order": 5, "is_required": False, "is_critical": False,
        "section": "claim", "placeholder": "PO-2026-001",
        "help_text": "해당 거래의 PO 번호",
    },
    {
        "field_key": "claim_description", "field_label": "클레임 내용",
        "field_type": "textarea", "field_order": 6, "is_required": False, "is_critical": False,
        "section": "claim", "placeholder": "",
        "help_text": "클레임의 구체적인 내용을 기술",
    },

    # Section: detail (상세 정보)
    {
        "field_key": "claimed_amount", "field_label": "청구 금액 (원)",
        "field_type": "number", "field_order": 7, "is_required": False, "is_critical": True,
        "section": "detail", "placeholder": "2000000",
        "help_text": "클레임 청구 금액 (KRW)",
    },
    {
        "field_key": "evidence_docs", "field_label": "증빙 서류",
        "field_type": "text", "field_order": 8, "is_required": False, "is_critical": False,
        "section": "detail", "placeholder": "PL, B/L",
        "help_text": "클레임 증빙에 사용할 서류 목록",
    },
    {
        "field_key": "damage_photos", "field_label": "손상 사진",
        "field_type": "text", "field_order": 9, "is_required": False, "is_critical": False,
        "section": "detail", "placeholder": "",
        "help_text": "손상/불량 사진 파일명. 없으면 공란",
    },

    # Section: response (대응 방안)
    {
        "field_key": "response_type", "field_label": "대응 방식",
        "field_type": "select", "field_order": 10, "is_required": False, "is_critical": True,
        "section": "response",
        "options": {"choices": ["전액보상", "일부보상", "거절", "재선적"]},
        "help_text": "클레임 대응/요구 방식",
    },
    {
        "field_key": "response_amount", "field_label": "보상 금액 (원)",
        "field_type": "number", "field_order": 11, "is_required": False, "is_critical": True,
        "section": "response", "placeholder": "2000000",
        "help_text": "실제 보상/합의 금액 (KRW)",
    },
    {
        "field_key": "response_deadline", "field_label": "처리 기한",
        "field_type": "date", "field_order": 12, "is_required": False, "is_critical": False,
        "section": "response", "placeholder": "2026-04-05",
        "help_text": "클레임 처리 완료 기한",
    },

    # Section: communication (커뮤니케이션)
    {
        "field_key": "internal_report", "field_label": "내부 보고서",
        "field_type": "textarea", "field_order": 13, "is_required": False, "is_critical": False,
        "section": "communication", "placeholder": "",
        "help_text": "상사에게 보고할 클레임 내부 보고서",
    },
    {
        "field_key": "external_email", "field_label": "외부 이메일",
        "field_type": "textarea", "field_order": 14, "is_required": False, "is_critical": False,
        "section": "communication", "placeholder": "",
        "help_text": "상대방(바이어/수출자)에게 보낼 이메일 본문",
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
# 5. 시나리오 6종 (3유형 × 2역할)
# ============================================================

# ── Scenario 1: NCS/staff — 수량 클레임, 수출자 입장 ──

_S1_ANSWER_KEYS = {
    "claim_type": "수량클레임",
    "claim_role": "수출자",
    "claim_date": "2026-03-20",
    "product_name": "냉동새우",
    "order_no": "PO-2026-001",
    "claim_description": "",
    "claimed_amount": "2000000",
    "evidence_docs": "PL, B/L",
    "damage_photos": "",
    "response_type": "재선적",
    "response_amount": "2000000",
    "response_deadline": "2026-04-05",
    "internal_report": "",
    "external_email": "",
}

_S1_TASK_DATA = {
    "claim_type": "수량클레임",
    "claim_role": "수출자",
    "buyer": "베트남 바이어 A사",
    "product": "냉동새우",
    "ordered_qty": "500CTN",
    "received_qty": "480CTN",
    "shortage": "20CTN",
}

_S1_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "클레임 정리 잘 했어요. 수량 부족분이랑 대응 방안까지 깔끔하게 정리했네. 바이어 이메일도 적절한 톤이고, 내부 보고서도 잘 썼어. 이대로 진행하면 돼.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "클레임 금액이 좀 달라 보이는데? 부족분 20CTN 기준으로 다시 계산해봐. 이메일 내용은 괜찮은데 보상 금액이랑 대응 방식을 맞춰서 수정해.",
    },
    "major_error": {
        "from": "김과장",
        "text": "클레임 유형부터 정확히 파악해야 해. 수량 부족인데 유형이 다르게 들어갔어. 기본 정보(유형, 역할, 금액) 정리하고 나서 이메일 작성해. 내부 보고서도 빠졌는데, 상사한테 보고 안 하면 안 돼.",
    },
}

# ── Scenario 2: sme/staff — 수량 클레임, 수입자 입장 ──

_S2_ANSWER_KEYS = {
    "claim_type": "수량클레임",
    "claim_role": "수입자",
    "claim_date": "2026-03-22",
    "product_name": "전자부품",
    "order_no": "PO-2026-015",
    "claim_description": "",
    "claimed_amount": "1500000",
    "evidence_docs": "PL, 검수사진",
    "damage_photos": "damage_photo_001.jpg",
    "response_type": "일부보상",
    "response_amount": "1500000",
    "response_deadline": "2026-04-10",
    "internal_report": "",
    "external_email": "",
}

_S2_TASK_DATA = {
    "claim_type": "수량클레임",
    "claim_role": "수입자",
    "supplier": "중국 수출자",
    "product": "전자부품",
    "ordered_qty": "1000개",
    "received_qty": "950개",
    "shortage": "50개",
}

_S2_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "클레임 정리 잘 했어요. 증빙자료도 챙겼고, 보상 요청 금액도 적절해. 수출자한테 보내는 이메일도 정중하면서 명확하네. 이대로 보내.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "클레임 금액이 좀 달라 보이는데? 50개 부족분 기준으로 단가 곱해서 다시 계산해봐. 증빙서류는 PL이랑 검수사진 꼭 첨부하고.",
    },
    "major_error": {
        "from": "박대표",
        "text": "클레임 유형부터 정확히 적어야 해. 수량 부족인지 품질 문제인지 구분부터 하고, 우리가 수입자니까 입장도 정확히 선택해. 증빙 없이 클레임 걸면 안 먹혀.",
    },
}

# ── Scenario 3: NCS/senior — 품질 클레임, 수출자 입장 ──

_S3_ANSWER_KEYS = {
    "claim_type": "품질클레임",
    "claim_role": "수출자",
    "claim_date": "2026-03-25",
    "product_name": "냉동새우",
    "order_no": "PO-2026-008",
    "claim_description": "",
    "claimed_amount": "5000000",
    "evidence_docs": "품질검사성적서, 사진",
    "damage_photos": "quality_issue_001.jpg",
    "response_type": "일부보상",
    "response_amount": "2500000",
    "response_deadline": "2026-04-15",
    "internal_report": "",
    "external_email": "",
}

_S3_TASK_DATA = {
    "claim_type": "품질클레임",
    "claim_role": "수출자",
    "buyer": "일본 바이어 B사",
    "product": "냉동새우",
    "issue": "해동 후 변색",
    "claim_amount": "5,000,000원",
    "proposed_response": "일부보상 협의",
}

_S3_FEEDBACKS = {
    "normal": {
        "from": "김과장",
        "text": "클레임 정리 잘 했어요. 품질 문제 원인 분석도 하고, 일부보상 방안도 적절하게 제시했네. 바이어한테 보내는 이메일도 사과하면서 대안을 제시한 게 좋아. 이대로 협의 진행해.",
    },
    "minor_error": {
        "from": "김과장",
        "text": "클레임 금액이 좀 달라 보이는데? 전액보상은 어려우니까 일부보상 금액을 합리적으로 산정해봐. 우리 품질검사 기록이랑 대조해서 과실 비율을 따져봐야 해.",
    },
    "major_error": {
        "from": "김과장",
        "text": "클레임 유형부터 정확히 파악해야 해. 품질 문제인데 수량 클레임으로 처리하면 안 돼. 증빙 서류도 품질검사성적서가 핵심이야. 기본 정보부터 다시 정리해.",
    },
}

# ── Scenario 4: large_corp/senior — 품질 클레임, 수입자 입장 ──

_S4_ANSWER_KEYS = {
    "claim_type": "품질클레임",
    "claim_role": "수입자",
    "claim_date": "2026-03-28",
    "product_name": "산업기계부품",
    "order_no": "PO-2026-022",
    "claim_description": "",
    "claimed_amount": "8000000",
    "evidence_docs": "검사보고서, 불량사진",
    "damage_photos": "defect_001.jpg",
    "response_type": "전액보상",
    "response_amount": "8000000",
    "response_deadline": "2026-04-20",
    "internal_report": "",
    "external_email": "",
}

_S4_TASK_DATA = {
    "claim_type": "품질클레임",
    "claim_role": "수입자",
    "supplier": "독일 수출자",
    "product": "산업기계부품",
    "defect_rate": "3%",
    "claim_amount": "8,000,000원",
    "demand": "전액보상 요구",
}

_S4_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "클레임 정리 잘 했어요. 불량률 3% 근거도 명확하고, 전액보상 요구 논리도 탄탄해. 검사보고서랑 사진 첨부해서 이메일 보내면 되겠어. 잘 했어.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "클레임 금액이 좀 달라 보이는데? 불량률 3% 기준으로 금액 다시 계산해봐. 증빙도 검사보고서만으로는 부족할 수 있으니 불량 사진도 꼭 첨부해.",
    },
    "major_error": {
        "from": "이차장",
        "text": "클레임 유형부터 정확히 적어야 해. 품질 불량인데 다른 유형으로 들어갔어. 우리가 수입자 입장이니까 역할도 확인하고, 증빙 서류 없이 클레임 보내면 수출자가 안 받아들여.",
    },
}

# ── Scenario 5: sme/staff — 지연 클레임, 수출자 입장 ──

_S5_ANSWER_KEYS = {
    "claim_type": "지연클레임",
    "claim_role": "수출자",
    "claim_date": "2026-03-15",
    "product_name": "전자부품",
    "order_no": "PO-2026-030",
    "claim_description": "",
    "claimed_amount": "3000000",
    "evidence_docs": "원자재 수급 지연 확인서",
    "damage_photos": "",
    "response_type": "거절",
    "response_amount": "0",
    "response_deadline": "2026-04-01",
    "internal_report": "",
    "external_email": "",
}

_S5_TASK_DATA = {
    "claim_type": "지연클레임",
    "claim_role": "수출자",
    "buyer": "미국 바이어",
    "product": "전자부품",
    "delay": "2주",
    "reason": "원자재 수급 문제",
    "penalty_demand": "페널티 면제 요청",
}

_S5_FEEDBACKS = {
    "normal": {
        "from": "박대표",
        "text": "클레임 정리 잘 했어요. 지연 사유도 명확하고, 사과 이메일에 새 선적일도 안내했네. 페널티 면제 요청도 논리적으로 잘 작성했어. 이대로 보내.",
    },
    "minor_error": {
        "from": "박대표",
        "text": "클레임 금액이 좀 달라 보이는데? 계약서 페널티 조항 확인해서 금액 맞춰봐. 사과 이메일에 새 선적일이 빠졌는데 추가해야 바이어가 안심해.",
    },
    "major_error": {
        "from": "박대표",
        "text": "클레임 유형부터 정확히 파악해야 해. 선적 지연인데 유형이 다르게 들어갔어. 우리가 수출자 입장이니까 사과하고 대안을 제시하는 게 먼저야. 기본부터 다시 정리해.",
    },
}

# ── Scenario 6: large_corp/staff — 지연 클레임, 수입자 입장 ──

_S6_ANSWER_KEYS = {
    "claim_type": "지연클레임",
    "claim_role": "수입자",
    "claim_date": "2026-03-30",
    "product_name": "산업기계",
    "order_no": "PO-2026-025",
    "claim_description": "",
    "claimed_amount": "15000000",
    "evidence_docs": "계약서 지연 페널티 조항",
    "damage_photos": "",
    "response_type": "전액보상",
    "response_amount": "15000000",
    "response_deadline": "2026-04-30",
    "internal_report": "",
    "external_email": "",
}

_S6_TASK_DATA = {
    "claim_type": "지연클레임",
    "claim_role": "수입자",
    "supplier": "독일 수출자",
    "product": "산업기계",
    "delay": "3주",
    "penalty_clause": "계약서 지연 페널티 조항",
    "penalty_amount": "15,000,000원",
}

_S6_FEEDBACKS = {
    "normal": {
        "from": "이차장",
        "text": "클레임 정리 잘 했어요. 계약서 페널티 조항 근거도 명확하고, 금액 산정도 정확해. 수출자한테 보내는 통보 이메일도 정중하면서 단호하게 잘 썼어. 이대로 진행해.",
    },
    "minor_error": {
        "from": "이차장",
        "text": "클레임 금액이 좀 달라 보이는데? 계약서 페널티 조항 확인해서 지연 일수 기준으로 다시 계산해봐. 증빙으로 계약서 해당 조항을 인용해야 해.",
    },
    "major_error": {
        "from": "이차장",
        "text": "클레임 유형부터 정확히 적어야 해. 선적 지연인데 유형이 다르게 들어갔어. 우리가 수입자 입장이니까 페널티 부과 근거를 계약서에서 찾아야 해. 기본 정보부터 다시 정리해.",
    },
}

SCENARIOS = [
    # 1. NCS/staff — 수량 클레임, 수출자 입장
    {
        "tier": "ncs",
        "career_level": "staff",
        "scenario_name": "클레임 대응 — NCS/사원 (수량클레임·수출자)",
        "scenario_text": (
            "한양식품 수출팀에서 근무 중이다. 김과장이 "
            "'베트남 바이어 A사에서 냉동새우 500CTN 주문인데 480CTN만 받았다고 "
            "클레임 왔어. 20CTN 부족분에 대해 내부 보고서 작성하고, "
            "바이어한테 사과 이메일 보내줘. 부족분 재선적할지 환불할지 "
            "확인해야 해.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _S1_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S1_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S1_FEEDBACKS,
    },
    # 2. sme/staff — 수량 클레임, 수입자 입장
    {
        "tier": "sme",
        "career_level": "staff",
        "scenario_name": "클레임 대응 — 중소/사원 (수량클레임·수입자)",
        "scenario_text": (
            "세진전자 무역팀 신입사원이다. 박대표가 "
            "'중국에서 전자부품 1000개 주문했는데 950개만 왔어. "
            "50개 부족이야. 수출자한테 클레임 통보 이메일 보내고, "
            "증빙자료(PL, 검수 사진) 첨부해서 보상 요청해줘.'라고 말했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "전자",
        "task_specific_data": _S2_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S2_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S2_FEEDBACKS,
    },
    # 3. NCS/senior — 품질 클레임, 수출자 입장
    {
        "tier": "ncs",
        "career_level": "senior",
        "scenario_name": "클레임 대응 — NCS/대리 (품질클레임·수출자)",
        "scenario_text": (
            "한양식품 수출팀 대리로 근무 중이다. 김과장이 "
            "'일본 바이어 B사에서 냉동새우 품질 문제로 클레임이 왔어. "
            "해동 후 변색이 있다는데, 우리 품질검사 기록 확인하고 "
            "클레임 대응 방안 정리해. 전액보상은 어렵고, "
            "일부보상으로 협의해봐.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 3,
        "version": "1.0",
        "industry": "식품",
        "task_specific_data": _S3_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S3_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S3_FEEDBACKS,
    },
    # 4. large_corp/senior — 품질 클레임, 수입자 입장
    {
        "tier": "large_corp",
        "career_level": "senior",
        "scenario_name": "클레임 대응 — 대기업/대리 (품질클레임·수입자)",
        "scenario_text": (
            "대한무역 구매팀 대리로 근무 중이다. 이차장이 "
            "'독일에서 수입한 기계부품 중 불량이 3% 나왔어. "
            "수출자한테 품질 클레임 걸고 교체 또는 보상 요청해. "
            "불량 사진이랑 검사보고서 첨부하고, 전액보상 요구해봐.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 3,
        "version": "1.0",
        "industry": "기계",
        "task_specific_data": _S4_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S4_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S4_FEEDBACKS,
    },
    # 5. sme/staff — 지연 클레임, 수출자 입장
    {
        "tier": "sme",
        "career_level": "staff",
        "scenario_name": "클레임 대응 — 중소/사원 (지연클레임·수출자)",
        "scenario_text": (
            "세진전자 무역팀 신입사원이다. 박대표가 "
            "'미국 바이어한테 선적 2주 지연됐어. 원자재 수급 문제 "
            "때문인데, 사과 이메일 보내고 새 선적일 알려줘. "
            "지연 페널티 면제 요청도 해봐.'라고 말했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "전자",
        "task_specific_data": _S5_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S5_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S5_FEEDBACKS,
    },
    # 6. large_corp/staff — 지연 클레임, 수입자 입장
    {
        "tier": "large_corp",
        "career_level": "staff",
        "scenario_name": "클레임 대응 — 대기업/사원 (지연클레임·수입자)",
        "scenario_text": (
            "대한무역 구매팀 사원으로 근무 중이다. 이차장이 "
            "'독일 수출자가 기계 선적을 3주나 지연했어. "
            "계약서에 지연 페널티 조항이 있으니까 페널티 금액 계산하고 "
            "수출자한테 페널티 부과 통보 이메일 보내줘.'라고 지시했다."
        ),
        "situation_from": "manager",
        "time_pressure": False,
        "difficulty": 2,
        "version": "1.0",
        "industry": "기계",
        "task_specific_data": _S6_TASK_DATA,
        "reference_docs": [],
        "answer_keys": _S6_ANSWER_KEYS,
        "events": [],
        "feedbacks": _S6_FEEDBACKS,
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
        # ── 1. 기존 CLAIM_001 관련 데이터 삭제 (idempotent) ──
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
        print(f"  TaskGuideTexts: {len(GUIDE_TEXTS)}개 추가 (14필드 x 3레벨)")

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
