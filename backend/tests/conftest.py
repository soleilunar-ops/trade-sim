"""공통 fixture — DB 없이 서비스 단위 테스트용 모의 객체."""
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest


# ──────────────────────────────────────
# TaskField 모의 객체
# ──────────────────────────────────────

@dataclass
class MockTaskField:
    """TaskField 모델 대체."""
    field_key: str
    field_type: str = "text"
    is_required: bool = True
    is_critical: bool = False
    validation_rule: dict | None = None
    options: Any = None
    field_label: str = ""
    field_order: int = 0
    placeholder: str | None = None
    help_text: str | None = None
    calculation: str | None = None
    section: str | None = None


def make_fields(specs: list[dict]) -> list[MockTaskField]:
    """딕셔너리 목록으로부터 MockTaskField 리스트 생성."""
    return [MockTaskField(**s) for s in specs]


# ──────────────────────────────────────
# 샘플 데이터
# ──────────────────────────────────────

@pytest.fixture
def ci_fields():
    """CI_001 핵심 필드 8개 (간소화)."""
    return make_fields([
        {"field_key": "invoice_no", "field_type": "text", "is_required": True, "is_critical": True},
        {"field_key": "invoice_date", "field_type": "date", "is_required": True},
        {"field_key": "buyer_name", "field_type": "text", "is_required": True},
        {"field_key": "quantity", "field_type": "number", "is_required": True},
        {"field_key": "unit_price", "field_type": "number", "is_required": False},
        {"field_key": "total_amount", "field_type": "calculated", "is_required": True, "is_critical": True},
        {"field_key": "trade_terms", "field_type": "select", "is_required": True,
         "options": ["FOB", "CIF", "CFR"]},
        {"field_key": "remarks", "field_type": "textarea", "is_required": False},
    ])


@pytest.fixture
def ci_answer_keys():
    """CI_001 정답 키."""
    return {
        "invoice_no": "INV-2026-001",
        "invoice_date": "2026-03-01",
        "buyer_name": "ABC Trading Co.",
        "quantity": "10000",
        "unit_price": "2.50",
        "total_amount": "25000",
        "trade_terms": "FOB",
        "remarks": "N/A",
    }


@pytest.fixture
def ci_correct_submission():
    """CI_001 정답 제출 데이터."""
    return {
        "invoice_no": "INV-2026-001",
        "invoice_date": "2026-03-01",
        "buyer_name": "ABC Trading Co.",
        "quantity": "10000",
        "unit_price": "2.50",
        "total_amount": "25000",
        "trade_terms": "FOB",
        "remarks": "Special packaging required",
    }


@pytest.fixture
def ci_feedbacks():
    """CI_001 시나리오 피드백 3종."""
    return {
        "normal": {"from": "바이어 담당자", "text": "인보이스 확인했습니다. 정확하게 잘 작성해주셨네요."},
        "minor_error": {"from": "바이어 담당자", "text": "인보이스에 일부 수정이 필요한 부분이 있습니다."},
        "major_error": {"from": "바이어 담당자", "text": "인보이스 내용에 문제가 있어서 다시 확인이 필요합니다."},
    }


# ──────────────────────────────────────
# 비동기 DB 세션 모의 객체
# ──────────────────────────────────────

@pytest.fixture
def mock_db():
    """AsyncSession 모의 객체."""
    db = AsyncMock()
    db.execute = AsyncMock()
    db.commit = AsyncMock()
    db.flush = AsyncMock()
    db.refresh = AsyncMock()
    return db
