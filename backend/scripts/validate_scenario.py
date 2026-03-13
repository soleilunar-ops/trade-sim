"""시나리오 JSON 검증 스크립트.

검증 항목:
1. answer_keys ↔ task_fields field_key 일치
2. feedbacks에 normal/minor_error/major_error 존재
3. events 분기 트리 유효성 (모든 next_event가 실존)
4. reference_docs 문서 타입 유효
5. 같은 task_id 시나리오 간 task_specific_data 구조 일치
6. scenario_text 금지 용어 확인

사용법:
  docker-compose exec backend python -m scripts.validate_scenario
"""

import asyncio
import sys
from uuid import UUID

from sqlalchemy import select

from app.database import async_session
from app.models.scenario import Scenario
from app.models.task_field import TaskField


# 금지 용어
FORBIDDEN_TERMS = ["학습", "실습", "훈련"]

# 유효 참조문서 타입
VALID_DOC_TYPES = {
    "PI", "CONTRACT", "PO", "LC", "CI", "PL", "BL", "SI",
    "CO", "INSURANCE", "PACKING_LIST", "INVOICE",
    "EXPORT_DECLARATION", "IMPORT_DECLARATION",
    "BL_DRAFT", "HS", "MARKET_DATA", "BUSINESS_CARD",
    "BUYER_INQUIRY", "CONTRACT_DRAFT", "CONTRACT",
    "PSR_TABLE", "OC_LETTER", "LC_EXCERPT", "DRAWBACK_TABLE",
    "BOM", "CO_FORM", "DRAWBACK_RATE_TABLE",
    "ORIGIN_CONFIRMATION_TEMPLATE", "SUPPLIER_LETTER", "INSPECTION",
    # Phase 5: 수입 문서 유형
    "IMPORT_CONTRACT", "LC_MT700", "PURCHASE_CERT", "IMPORT_DEC",
    "ARRIVAL_NOTICE", "DO", "DAMAGE_REPORT", "INSURANCE_CLAIM",
    "ACCOUNTING_SLIP", "IMPORT_REQ_GUIDE",
}


class ScenarioValidator:
    """시나리오 검증기."""

    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str):
        self.errors.append(msg)

    def warn(self, msg: str):
        self.warnings.append(msg)

    async def validate_one(self, scenario: Scenario, task_field_keys: set[str]) -> None:
        """단일 시나리오 검증."""
        sid = f"{scenario.task_id}/{scenario.scenario_name}"

        # 1. answer_keys ↔ task_fields
        answer_keys = scenario.answer_keys or {}
        for field_key in answer_keys:
            if field_key not in task_field_keys:
                self.error(
                    f"[{sid}] answer_keys의 '{field_key}'가 task_fields에 없음"
                )

        # 2. feedbacks 구조
        feedbacks = scenario.feedbacks
        if feedbacks:
            required_fb = {"normal", "minor_error", "major_error"}
            if isinstance(feedbacks, dict):
                missing = required_fb - set(feedbacks.keys())
                if missing:
                    self.error(f"[{sid}] feedbacks에 {missing} 누락")
            else:
                self.error(f"[{sid}] feedbacks가 dict가 아님: {type(feedbacks)}")
        else:
            self.warn(f"[{sid}] feedbacks가 None (기본 피드백 사용)")

        # 3. events 분기 트리
        events = scenario.events
        if events and isinstance(events, dict):
            all_triggers = set(events.keys())
            for trigger, ev in events.items():
                if not isinstance(ev, dict):
                    continue
                options = ev.get("options", [])
                if isinstance(options, list):
                    for opt in options:
                        next_ev = opt.get("next_event")
                        if next_ev and next_ev not in all_triggers:
                            self.error(
                                f"[{sid}] event '{trigger}'의 next_event '{next_ev}'가 events에 없음"
                            )

        # 4. reference_docs 문서 타입
        ref_docs = scenario.reference_docs
        if ref_docs and isinstance(ref_docs, (list, dict)):
            docs = ref_docs if isinstance(ref_docs, list) else [ref_docs]
            for doc in docs:
                if isinstance(doc, dict):
                    doc_type = doc.get("doc_type", "")
                    if doc_type and doc_type.upper() not in VALID_DOC_TYPES:
                        self.warn(
                            f"[{sid}] reference_docs 문서 타입 '{doc_type}' 미확인"
                        )

        # 5. scenario_text 금지 용어
        text = scenario.scenario_text or ""
        for term in FORBIDDEN_TERMS:
            if term in text:
                self.error(f"[{sid}] scenario_text에 금지 용어 '{term}' 포함")

    async def validate_structure_consistency(
        self, scenarios_by_task: dict[str, list[Scenario]]
    ) -> None:
        """같은 task_id 시나리오 간 task_specific_data 키 구조 일치 확인."""
        for task_id, scenarios in scenarios_by_task.items():
            structures: list[set[str]] = []
            for s in scenarios:
                tsd = s.task_specific_data
                if tsd and isinstance(tsd, dict):
                    structures.append(set(tsd.keys()))

            if len(structures) >= 2:
                base = structures[0]
                for i, struct in enumerate(structures[1:], 1):
                    if struct != base:
                        diff = base.symmetric_difference(struct)
                        self.warn(
                            f"[{task_id}] 시나리오 간 task_specific_data 키 불일치: {diff}"
                        )
                        break

    def report(self) -> bool:
        """결과 출력. True=통과, False=오류 있음."""
        if self.errors:
            print(f"\n❌ 오류 {len(self.errors)}건:")
            for e in self.errors:
                print(f"  - {e}")
        if self.warnings:
            print(f"\n⚠️  경고 {len(self.warnings)}건:")
            for w in self.warnings:
                print(f"  - {w}")
        if not self.errors and not self.warnings:
            print("\n✅ 모든 검증 통과!")
        elif not self.errors:
            print(f"\n✅ 오류 없음 (경고 {len(self.warnings)}건)")

        return len(self.errors) == 0


async def validate_all():
    """전체 시나리오 검증."""
    validator = ScenarioValidator()

    async with async_session() as db:
        # task_fields 조회
        result = await db.execute(select(TaskField))
        all_fields = result.scalars().all()
        fields_by_task: dict[str, set[str]] = {}
        for f in all_fields:
            fields_by_task.setdefault(f.task_id, set()).add(f.field_key)

        # scenarios 조회
        result = await db.execute(select(Scenario))
        all_scenarios = result.scalars().all()

        print(f"📋 검증 대상: {len(all_scenarios)}개 시나리오")

        scenarios_by_task: dict[str, list[Scenario]] = {}
        for s in all_scenarios:
            scenarios_by_task.setdefault(s.task_id, []).append(s)
            field_keys = fields_by_task.get(s.task_id, set())
            await validator.validate_one(s, field_keys)

        # 구조 일관성 검증
        await validator.validate_structure_consistency(scenarios_by_task)

    passed = validator.report()
    return 0 if passed else 1


async def validate_single(scenario_id: str):
    """단일 시나리오 검증 (ID로)."""
    validator = ScenarioValidator()

    async with async_session() as db:
        result = await db.execute(
            select(Scenario).where(Scenario.id == UUID(scenario_id))
        )
        scenario = result.scalar_one_or_none()
        if not scenario:
            print(f"❌ 시나리오 '{scenario_id}'를 찾을 수 없습니다")
            return 1

        result = await db.execute(
            select(TaskField).where(TaskField.task_id == scenario.task_id)
        )
        field_keys = {f.field_key for f in result.scalars().all()}

        print(f"📋 검증 대상: {scenario.task_id}/{scenario.scenario_name}")
        await validator.validate_one(scenario, field_keys)

    passed = validator.report()
    return 0 if passed else 1


if __name__ == "__main__":
    if len(sys.argv) > 1:
        code = asyncio.run(validate_single(sys.argv[1]))
    else:
        code = asyncio.run(validate_all())
    sys.exit(code)
