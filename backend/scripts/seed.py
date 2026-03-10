"""
기초 데이터 시딩 스크립트
실행: docker-compose exec backend python -m scripts.seed
"""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import engine, async_session
from app.models import Task, Chain, ChainTask, SubTask, ReportTemplate


# ============================================================
# 44개 태스크 데이터
# ============================================================
TASKS = [
    # 수출 체인2: 서류·선적
    {"id": "CI_001", "name": "CI (Commercial Invoice) 작성", "part": "export_doc", "chain": "export_chain2", "part_order": 1, "ai_eval_required": False, "panels_used": ["FormPanel", "DocViewerPanel", "GuidePanel"], "est_time_min": 20, "est_time_max": 30},
    {"id": "PL_001", "name": "PL (Packing List) 작성", "part": "export_doc", "chain": "export_chain2", "part_order": 2, "ai_eval_required": False, "panels_used": ["FormPanel", "DocViewerPanel", "GuidePanel"], "est_time_min": 15, "est_time_max": 20},
    {"id": "SI_001", "name": "S/I 작성 + 포워더 Booking", "part": "export_doc", "chain": "export_chain2", "part_order": 3, "ai_eval_required": True, "panels_used": ["FormPanel", "EmailEditorPanel", "GuidePanel"], "est_time_min": 25, "est_time_max": 35},
    {"id": "CLP_001", "name": "CLP (Container Load Plan) 작성", "part": "export_doc", "chain": "export_chain2", "part_order": 4, "ai_eval_required": False, "panels_used": ["FormPanel", "CalcPanel", "GuidePanel"], "est_time_min": 15, "est_time_max": 25},
    {"id": "BL_001", "name": "B/L Draft 확인 + Amendment", "part": "export_doc", "chain": "export_chain2", "part_order": 5, "ai_eval_required": True, "panels_used": ["ComparePanel", "EmailEditorPanel"], "est_time_min": 25, "est_time_max": 35},
    {"id": "SHIP_NOTICE_001", "name": "선적통지", "part": "export_doc", "chain": "export_chain2", "part_order": 6, "ai_eval_required": True, "panels_used": ["EmailEditorPanel"], "est_time_min": 10, "est_time_max": 15},

    # 수출 체인3: 통관
    {"id": "HS_001", "name": "HS코드 확인", "part": "customs", "chain": "export_chain3", "part_order": 1, "ai_eval_required": False, "panels_used": ["TreePanel", "FormPanel", "GuidePanel"], "est_time_min": 20, "est_time_max": 30},
    {"id": "EX_REQ_001", "name": "수출요건 확인 (전략물자 포함)", "part": "customs", "chain": "export_chain3", "part_order": 2, "ai_eval_required": False, "panels_used": ["FormPanel", "GuidePanel"], "est_time_min": 15, "est_time_max": 20},
    {"id": "EX_DEC_001", "name": "수출신고서 작성", "part": "customs", "chain": "export_chain3", "part_order": 3, "ai_eval_required": False, "panels_used": ["FormPanel", "DocViewerPanel", "CalcPanel", "GuidePanel", "EventBar"], "est_time_min": 30, "est_time_max": 45},

    # 수출 체인1: 영업·계약
    {"id": "MARKET_001", "name": "해외시장조사", "part": "sales", "chain": "export_chain1", "part_order": 1, "ai_eval_required": True, "panels_used": ["FormPanel", "ReportPanel"], "est_time_min": 30, "est_time_max": 45},
    {"id": "BUYER_001", "name": "바이어 선별 + 팔로업", "part": "sales", "chain": "export_chain1", "part_order": 2, "ai_eval_required": True, "panels_used": ["FormPanel", "EmailEditorPanel"], "est_time_min": 30, "est_time_max": 45},
    {"id": "PI_001", "name": "PI 작성 + 가격 네고", "part": "sales", "chain": "export_chain1", "part_order": 3, "ai_eval_required": True, "panels_used": ["FormPanel", "EmailEditorPanel", "ChatPanel", "ReportPanel"], "est_time_min": 40, "est_time_max": 60},
    {"id": "CONTRACT_001", "name": "수출계약 검토", "part": "sales", "chain": "export_chain1", "part_order": 4, "ai_eval_required": True, "panels_used": ["ComparePanel", "EmailEditorPanel"], "est_time_min": 30, "est_time_max": 40},
    {"id": "ORDER_001", "name": "오더관리", "part": "sales", "chain": "export_chain1", "part_order": 5, "ai_eval_required": False, "panels_used": ["FormPanel", "EmailEditorPanel", "EventBar"], "est_time_min": 30, "est_time_max": 40},

    # 수출 체인4: FTA·원산지
    {"id": "PSR_001", "name": "PSR 판정 (BOM 기반)", "part": "fta", "chain": "export_chain4", "part_order": 1, "ai_eval_required": False, "panels_used": ["CalcPanel", "FormPanel", "GuidePanel"], "est_time_min": 30, "est_time_max": 40},
    {"id": "OC_001", "name": "원산지확인서 수집", "part": "fta", "chain": "export_chain4", "part_order": 2, "ai_eval_required": True, "panels_used": ["FormPanel", "EmailEditorPanel", "ComparePanel"], "est_time_min": 20, "est_time_max": 30},
    {"id": "CO_001", "name": "C/O 발급", "part": "fta", "chain": "export_chain4", "part_order": 3, "ai_eval_required": False, "panels_used": ["FormPanel", "GuidePanel"], "est_time_min": 20, "est_time_max": 30},

    # 수출 체인5: 대금·마무리
    {"id": "DOC_SET_001", "name": "서류세트 구성 (L/C건)", "part": "payment", "chain": "export_chain5", "part_order": 1, "ai_eval_required": False, "panels_used": ["ComparePanel", "FormPanel"], "est_time_min": 20, "est_time_max": 30},
    {"id": "PAYMENT_001", "name": "대금수령(T/T) or 은행네고(L/C)", "part": "payment", "chain": "export_chain5", "part_order": 2, "ai_eval_required": False, "panels_used": ["FormPanel", "DocViewerPanel", "ComparePanel"], "est_time_min": 25, "est_time_max": 35},
    {"id": "DRAWBACK_001", "name": "관세환급 + 회계처리", "part": "payment", "chain": "export_chain5", "part_order": 3, "ai_eval_required": False, "panels_used": ["CalcPanel", "FormPanel"], "est_time_min": 20, "est_time_max": 30},

    # 공통: 이메일
    {"id": "EMAIL_001", "name": "무역 영문이메일 (20+ 상황)", "part": "email", "chain": "common_email", "part_order": 1, "ai_eval_required": True, "panels_used": ["EmailEditorPanel", "DocViewerPanel"], "est_time_min": 15, "est_time_max": 20},

    # 수입 체인A: 계약·발주
    {"id": "IM_CONTRACT_001", "name": "수입계약 + 결제조건 결정", "part": "import_contract", "chain": "import_chainA", "part_order": 1, "ai_eval_required": False, "panels_used": ["FormPanel", "DocViewerPanel"], "est_time_min": 20, "est_time_max": 30},
    {"id": "LC_001", "name": "L/C 개설 or T/T 송금", "part": "import_contract", "chain": "import_chainA", "part_order": 2, "ai_eval_required": False, "panels_used": ["FormPanel", "DocViewerPanel", "GuidePanel"], "est_time_min": 25, "est_time_max": 35},
    {"id": "PURCHASE_CERT_001", "name": "구매확인서", "part": "import_contract", "chain": "import_chainA", "part_order": 3, "ai_eval_required": False, "panels_used": ["FormPanel", "GuidePanel"], "est_time_min": 15, "est_time_max": 20},

    # 수입 체인B: 수입통관
    {"id": "IM_REQ_001", "name": "수입요건 확인", "part": "import_customs", "chain": "import_chainB", "part_order": 1, "ai_eval_required": False, "panels_used": ["FormPanel", "GuidePanel"], "est_time_min": 15, "est_time_max": 20},
    {"id": "IM_DEC_001", "name": "수입신고서 + 과세가격 + 세액산출", "part": "import_customs", "chain": "import_chainB", "part_order": 2, "ai_eval_required": False, "panels_used": ["FormPanel", "CalcPanel", "DocViewerPanel", "GuidePanel"], "est_time_min": 40, "est_time_max": 50},
    {"id": "BONDED_001", "name": "보세화물 관리", "part": "import_customs", "chain": "import_chainB", "part_order": 3, "ai_eval_required": False, "panels_used": ["FormPanel", "CalcPanel"], "est_time_min": 15, "est_time_max": 20},

    # 수입 체인C: 물류·입고
    {"id": "CARGO_TRACK_001", "name": "화물 추적 + 이슈 대응", "part": "import_logistics", "chain": "import_chainC", "part_order": 1, "ai_eval_required": True, "panels_used": ["FormPanel", "EmailEditorPanel", "EventBar"], "est_time_min": 20, "est_time_max": 25},
    {"id": "DO_001", "name": "D/O 교환 + 내륙운송", "part": "import_logistics", "chain": "import_chainC", "part_order": 2, "ai_eval_required": False, "panels_used": ["FormPanel", "CalcPanel"], "est_time_min": 20, "est_time_max": 25},
    {"id": "DEMURRAGE_001", "name": "Demurrage 관리", "part": "import_logistics", "chain": "import_chainC", "part_order": 3, "ai_eval_required": True, "panels_used": ["CalcPanel", "EmailEditorPanel"], "est_time_min": 20, "est_time_max": 25},
    {"id": "INSPECT_001", "name": "화물 검수 (보험청구)", "part": "import_logistics", "chain": "import_chainC", "part_order": 4, "ai_eval_required": True, "panels_used": ["FormPanel", "EmailEditorPanel", "ReportPanel"], "est_time_min": 25, "est_time_max": 30},

    # 수입 체인D: 정산
    {"id": "IM_ACCT_001", "name": "수입 회계처리", "part": "import_settlement", "chain": "import_chainD", "part_order": 1, "ai_eval_required": False, "panels_used": ["CalcPanel", "FormPanel"], "est_time_min": 25, "est_time_max": 30},
    {"id": "IM_COST_001", "name": "수입원가 분석 보고", "part": "import_settlement", "chain": "import_chainD", "part_order": 2, "ai_eval_required": True, "panels_used": ["CalcPanel", "ReportPanel", "ChartPanel"], "est_time_min": 30, "est_time_max": 35},

    # 공통: 환율관리
    {"id": "FX_EXPOSURE_001", "name": "환노출 분석", "part": "fx", "chain": "common_fx", "part_order": 1, "ai_eval_required": False, "panels_used": ["CalcPanel", "ChartPanel", "ReportPanel"], "est_time_min": 30, "est_time_max": 35},
    {"id": "FX_HEDGE_001", "name": "선물환 헤지", "part": "fx", "chain": "common_fx", "part_order": 2, "ai_eval_required": False, "panels_used": ["CalcPanel", "ChartPanel", "FormPanel"], "est_time_min": 25, "est_time_max": 30},
    {"id": "FX_REPORT_001", "name": "외국환거래 신고", "part": "fx", "chain": "common_fx", "part_order": 3, "ai_eval_required": False, "panels_used": ["FormPanel", "GuidePanel"], "est_time_min": 15, "est_time_max": 20},

    # 공통: 이슈대응
    {"id": "CLAIM_001", "name": "클레임 대응", "part": "issue", "chain": "common_issue", "part_order": 1, "ai_eval_required": True, "panels_used": ["FormPanel", "ChatPanel", "EmailEditorPanel", "ReportPanel"], "est_time_min": 35, "est_time_max": 40},
    {"id": "OV_001", "name": "원산지 검증 대응", "part": "issue", "chain": "common_issue", "part_order": 2, "ai_eval_required": True, "panels_used": ["FormPanel", "DocViewerPanel", "ReportPanel"], "est_time_min": 30, "est_time_max": 35},

    # 공통: 보고서
    {"id": "EXHIBIT_001", "name": "전시회 후속 업무 + 보고", "part": "report", "chain": "common_report", "part_order": 1, "ai_eval_required": True, "panels_used": ["FormPanel", "EmailEditorPanel", "ReportPanel"], "est_time_min": 30, "est_time_max": 35},
    {"id": "PERF_001", "name": "실적분석/보고", "part": "report", "chain": "common_report", "part_order": 2, "ai_eval_required": True, "panels_used": ["CalcPanel", "ChartPanel", "ReportPanel"], "est_time_min": 35, "est_time_max": 40},
    {"id": "DORMANT_001", "name": "휴면 바이어 재활성화", "part": "report", "chain": "common_report", "part_order": 3, "ai_eval_required": True, "panels_used": ["FormPanel", "EmailEditorPanel"], "est_time_min": 20, "est_time_max": 25},

    # 심화 모듈
    {"id": "AEO_001", "name": "인증수출자 자체평가", "part": "advanced", "chain": "common_advanced", "part_order": 1, "is_advanced": True, "ai_eval_required": False, "panels_used": ["FormPanel", "GuidePanel"], "est_time_min": 35, "est_time_max": 45},
    {"id": "AMEND_DEC_001", "name": "수정신고/경정청구", "part": "advanced", "chain": "common_advanced", "part_order": 2, "is_advanced": True, "ai_eval_required": False, "panels_used": ["FormPanel", "CalcPanel"], "est_time_min": 25, "est_time_max": 35},
    {"id": "BIZ_PLAN_001", "name": "사업계획서 (과장급 한정)", "part": "advanced", "chain": "common_advanced", "part_order": 3, "is_advanced": True, "ai_eval_required": True, "panels_used": ["ReportPanel"], "est_time_min": 50, "est_time_max": 60},
]

# ============================================================
# 14개 체인 데이터
# ============================================================
CHAINS = [
    {"id": "export_chain1", "name": "수출 체인1: 영업·계약", "flow_type": "export", "chain_order": 1},
    {"id": "export_chain2", "name": "수출 체인2: 서류·선적", "flow_type": "export", "chain_order": 2},
    {"id": "export_chain3", "name": "수출 체인3: 통관", "flow_type": "export", "chain_order": 3},
    {"id": "export_chain4", "name": "수출 체인4: FTA·원산지", "flow_type": "export", "chain_order": 4},
    {"id": "export_chain5", "name": "수출 체인5: 대금·마무리", "flow_type": "export", "chain_order": 5},
    {"id": "import_chainA", "name": "수입 체인A: 계약·발주", "flow_type": "import", "chain_order": 1},
    {"id": "import_chainB", "name": "수입 체인B: 수입통관", "flow_type": "import", "chain_order": 2},
    {"id": "import_chainC", "name": "수입 체인C: 물류·입고", "flow_type": "import", "chain_order": 3},
    {"id": "import_chainD", "name": "수입 체인D: 정산", "flow_type": "import", "chain_order": 4},
    {"id": "common_email", "name": "공통: 이메일", "flow_type": "common", "chain_order": 1},
    {"id": "common_fx", "name": "공통: 환율관리", "flow_type": "common", "chain_order": 2},
    {"id": "common_issue", "name": "공통: 이슈대응", "flow_type": "common", "chain_order": 3},
    {"id": "common_report", "name": "공통: 보고서", "flow_type": "common", "chain_order": 4},
    {"id": "common_advanced", "name": "심화 모듈", "flow_type": "common", "chain_order": 5},
]

# 체인-태스크 매핑 (chain_id → task_ids 순서대로)
CHAIN_TASKS = {
    "export_chain1": ["MARKET_001", "BUYER_001", "PI_001", "CONTRACT_001", "ORDER_001"],
    "export_chain2": ["CI_001", "PL_001", "SI_001", "CLP_001", "BL_001", "SHIP_NOTICE_001"],
    "export_chain3": ["HS_001", "EX_REQ_001", "EX_DEC_001"],
    "export_chain4": ["PSR_001", "OC_001", "CO_001"],
    "export_chain5": ["DOC_SET_001", "PAYMENT_001", "DRAWBACK_001"],
    "import_chainA": ["IM_CONTRACT_001", "LC_001", "PURCHASE_CERT_001"],
    "import_chainB": ["IM_REQ_001", "IM_DEC_001", "BONDED_001"],
    "import_chainC": ["CARGO_TRACK_001", "DO_001", "DEMURRAGE_001", "INSPECT_001"],
    "import_chainD": ["IM_ACCT_001", "IM_COST_001"],
    "common_email": ["EMAIL_001"],
    "common_fx": ["FX_EXPOSURE_001", "FX_HEDGE_001", "FX_REPORT_001"],
    "common_issue": ["CLAIM_001", "OV_001"],
    "common_report": ["EXHIBIT_001", "PERF_001", "DORMANT_001"],
    "common_advanced": ["AEO_001", "AMEND_DEC_001", "BIZ_PLAN_001"],
}

# ============================================================
# 이메일 하위 태스크 20개
# ============================================================
SUB_TASKS = [
    {"id": "EMAIL_SUB_01", "parent_task_id": "EMAIL_001", "name": "첫 거래 제안 (Cold Email)", "sub_order": 1},
    {"id": "EMAIL_SUB_02", "parent_task_id": "EMAIL_001", "name": "가격 문의 답변", "sub_order": 2},
    {"id": "EMAIL_SUB_03", "parent_task_id": "EMAIL_001", "name": "견적서(PI) 발송", "sub_order": 3},
    {"id": "EMAIL_SUB_04", "parent_task_id": "EMAIL_001", "name": "가격 네고 대응", "sub_order": 4},
    {"id": "EMAIL_SUB_05", "parent_task_id": "EMAIL_001", "name": "발주(PO) 확인 회신", "sub_order": 5},
    {"id": "EMAIL_SUB_06", "parent_task_id": "EMAIL_001", "name": "선적 지연 통보", "sub_order": 6},
    {"id": "EMAIL_SUB_07", "parent_task_id": "EMAIL_001", "name": "선적서류 송부", "sub_order": 7},
    {"id": "EMAIL_SUB_08", "parent_task_id": "EMAIL_001", "name": "대금 결제 요청", "sub_order": 8},
    {"id": "EMAIL_SUB_09", "parent_task_id": "EMAIL_001", "name": "클레임 접수 및 초기 대응", "sub_order": 9},
    {"id": "EMAIL_SUB_10", "parent_task_id": "EMAIL_001", "name": "품질 이슈 해결 제안", "sub_order": 10},
    {"id": "EMAIL_SUB_11", "parent_task_id": "EMAIL_001", "name": "포워더에게 Booking 요청", "sub_order": 11},
    {"id": "EMAIL_SUB_12", "parent_task_id": "EMAIL_001", "name": "B/L Amendment 요청", "sub_order": 12},
    {"id": "EMAIL_SUB_13", "parent_task_id": "EMAIL_001", "name": "전시회 참관 후 팔로업", "sub_order": 13},
    {"id": "EMAIL_SUB_14", "parent_task_id": "EMAIL_001", "name": "신규 제품 소개", "sub_order": 14},
    {"id": "EMAIL_SUB_15", "parent_task_id": "EMAIL_001", "name": "납기 확인 요청", "sub_order": 15},
    {"id": "EMAIL_SUB_16", "parent_task_id": "EMAIL_001", "name": "L/C 조건 수정 요청", "sub_order": 16},
    {"id": "EMAIL_SUB_17", "parent_task_id": "EMAIL_001", "name": "원산지증명서 요청", "sub_order": 17},
    {"id": "EMAIL_SUB_18", "parent_task_id": "EMAIL_001", "name": "Demurrage 연장 요청", "sub_order": 18},
    {"id": "EMAIL_SUB_19", "parent_task_id": "EMAIL_001", "name": "거래 종료/일시 중단 통보", "sub_order": 19},
    {"id": "EMAIL_SUB_20", "parent_task_id": "EMAIL_001", "name": "감사 인사 + 차기 거래 제안", "sub_order": 20},
]

# ============================================================
# 보고서 양식 7종
# ============================================================
REPORT_TEMPLATES = [
    {
        "id": "RPT_APPROVAL",
        "name": "품의서",
        "report_type": "approval",
        "recipient": "대표/상사",
        "purpose": "승인 요청 → 결재/반려",
        "template_data": {"sections": ["제목", "목적", "세부내용", "예상비용", "기대효과", "첨부"]},
        "feedback_approve": "확인했어. 진행해.",
        "feedback_reject": "마진이 너무 낮아. 다시 검토해와.",
        "feedback_revise": "비용 부분 좀 더 구체적으로 정리해줘."
    },
    {
        "id": "RPT_MARKET",
        "name": "시장조사 보고서",
        "report_type": "market_research",
        "recipient": "과장/대표",
        "purpose": "의사결정 자료",
        "template_data": {"sections": ["시장 개요", "경쟁사 현황", "진입 전략", "리스크", "결론"]},
        "feedback_approve": "좋아, 이걸로 다음 주 회의 자료 만들어.",
        "feedback_reject": "경쟁사 분석이 부족해. HS코드별로 다시 조사해와.",
        "feedback_revise": "숫자가 좀 오래됐어. 최신 데이터로 업데이트해."
    },
    {
        "id": "RPT_CLAIM",
        "name": "클레임 보고서",
        "report_type": "claim",
        "recipient": "대표/품질팀",
        "purpose": "원인분석 + 대응방안",
        "template_data": {"sections": ["클레임 개요", "원인 분석", "바이어 요구사항", "대응 방안", "재발 방지"]},
        "feedback_approve": "대응 방안 괜찮아. 바이어한테 바로 연락해.",
        "feedback_reject": "원인 분석이 너무 피상적이야. 공장 쪽이랑 확인해봐.",
        "feedback_revise": "보상 범위를 좀 더 구체적으로 명시해줘."
    },
    {
        "id": "RPT_EXHIBIT",
        "name": "전시회 성과보고서",
        "report_type": "exhibition",
        "recipient": "대표",
        "purpose": "성과 + 후속계획",
        "template_data": {"sections": ["전시회 개요", "방문객/명함 수집", "유망 바이어", "경쟁사 동향", "후속 계획"]},
        "feedback_approve": "수고했어. 유망 바이어 리스트 따로 정리해둬.",
        "feedback_reject": "이건 일지 수준이야. 구체적인 후속 액션이 없잖아.",
        "feedback_revise": "유망도 판단 기준을 추가해줘."
    },
    {
        "id": "RPT_PERFORMANCE",
        "name": "실적 보고서",
        "report_type": "performance",
        "recipient": "경영진",
        "purpose": "실적 현황 + 전략",
        "template_data": {"sections": ["실적 요약", "품목별 분석", "지역별 분석", "전년 대비", "다음 분기 전략"]},
        "feedback_approve": "좋아, 이걸로 이사회 보고 올릴게.",
        "feedback_reject": "전략 부분이 너무 일반적이야. 구체적인 액션 플랜을 넣어.",
        "feedback_revise": "차트 추가해서 시각적으로 정리해줘."
    },
    {
        "id": "RPT_QUOTE_COMPARE",
        "name": "견적비교 보고",
        "report_type": "quote_comparison",
        "recipient": "대표/상사",
        "purpose": "포워더/업체 선정 근거",
        "template_data": {"sections": ["비교 대상", "가격 비교", "서비스 비교", "추천 업체", "선정 사유"]},
        "feedback_approve": "이 업체로 진행해.",
        "feedback_reject": "비교 업체가 두 군데밖에 없어. 최소 세 군데는 받아봐.",
        "feedback_revise": "운송 리드타임 비교도 추가해."
    },
    {
        "id": "RPT_OV_RESPONSE",
        "name": "원산지 검증 소명서",
        "report_type": "ov_response",
        "recipient": "세관 (대외)",
        "purpose": "법적 대응",
        "template_data": {"sections": ["건명", "수출자 정보", "물품 설명", "원산지 판정 근거", "증빙 서류 목록"]},
        "feedback_approve": None,
        "feedback_reject": None,
        "feedback_revise": None
    },
]


async def seed():
    async with async_session() as session:
        # 기존 데이터 확인 (중복 방지)
        existing = await session.execute(select(func.count()).select_from(Task))
        if existing.scalar() > 0:
            print("⚠️  이미 시딩된 데이터가 있습니다. 스킵합니다.")
            print("   초기화하려면: docker-compose exec db psql -U trade_sim -d trade_sim_db -c 'TRUNCATE tasks, chains, chain_tasks, sub_tasks, report_templates CASCADE;'")
            return

        # 1. 태스크 44개
        for t in TASKS:
            task = Task(**t)
            session.add(task)
        await session.flush()
        print(f"✅ Tasks: {len(TASKS)}개 추가")

        # 2. 체인 14개
        for c in CHAINS:
            chain = Chain(**c)
            session.add(chain)
        await session.flush()
        print(f"✅ Chains: {len(CHAINS)}개 추가")

        # 3. 체인-태스크 매핑
        ct_count = 0
        for chain_id, task_ids in CHAIN_TASKS.items():
            for order, task_id in enumerate(task_ids, 1):
                ct = ChainTask(chain_id=chain_id, task_id=task_id, step_order=order)
                session.add(ct)
                ct_count += 1
        await session.flush()
        print(f"✅ ChainTasks: {ct_count}개 추가")

        # 4. 이메일 하위 태스크 20개
        for st in SUB_TASKS:
            sub = SubTask(**st)
            session.add(sub)
        await session.flush()
        print(f"✅ SubTasks: {len(SUB_TASKS)}개 추가")

        # 5. 보고서 양식 7종
        for rt in REPORT_TEMPLATES:
            template = ReportTemplate(**rt)
            session.add(template)
        await session.flush()
        print(f"✅ ReportTemplates: {len(REPORT_TEMPLATES)}개 추가")

        await session.commit()
        print("\n🎉 시딩 완료!")
        print(f"   Tasks: {len(TASKS)}, Chains: {len(CHAINS)}, ChainTasks: {ct_count}")
        print(f"   SubTasks: {len(SUB_TASKS)}, ReportTemplates: {len(REPORT_TEMPLATES)}")


if __name__ == "__main__":
    asyncio.run(seed())
