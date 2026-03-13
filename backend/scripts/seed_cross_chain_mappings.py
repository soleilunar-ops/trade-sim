"""크로스 체인 field_mappings 보완 시드 스크립트.

기존 task_data_flows 레코드의 field_mappings를 보완하고,
누락된 크로스 체인 매핑을 추가합니다.

실행: docker-compose exec backend python -m scripts.seed_cross_chain_mappings
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from uuid import uuid4
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.config import get_settings
from app.models.task_data_flow import TaskDataFlow


# --- 크로스 체인 매핑 정의 ---

CROSS_CHAIN_MAPPINGS = [
    # ■ 수출 체인1→2: PI → CI (auto_fill)
    {
        "from_task_id": "PI_001",
        "to_task_id": "CI_001",
        "mapping_type": "auto_fill",
        "field_mappings": {
            "mappings": [
                {"source_field": "pi.buyer_name", "target_field": "ci.consignee_name", "type": "auto_fill"},
                {"source_field": "pi.hs_code", "target_field": "ci.hs_code", "type": "auto_fill"},
                {"source_field": "pi.quantity", "target_field": "ci.quantity", "type": "auto_fill"},
                {"source_field": "pi.unit_price", "target_field": "ci.unit_price", "type": "auto_fill"},
                {"source_field": "pi.currency", "target_field": "ci.currency", "type": "auto_fill"},
                {"source_field": "pi.product_name", "target_field": "ci.description", "type": "auto_fill"},
                {"source_field": "pi.incoterms", "target_field": "ci.incoterms", "type": "auto_fill"},
            ]
        },
        "description": "PI 데이터 → CI 자동 입력 (수출 체인1→2 크로스)",
    },
    # ■ 수출 체인2→3: BL → EX_DEC (reference)
    {
        "from_task_id": "BL_001",
        "to_task_id": "EX_DEC_001",
        "mapping_type": "reference",
        "field_mappings": {
            "mappings": [
                {"source_field": "bl.vessel_name", "target_field": "export_declaration.vessel_name", "type": "reference"},
                {"source_field": "bl.port_of_loading", "target_field": "export_declaration.loading_port", "type": "reference"},
                {"source_field": "bl.port_of_discharge", "target_field": "export_declaration.discharge_port", "type": "reference"},
                {"source_field": "bl.gross_weight_kg", "target_field": "export_declaration.gross_weight_kg", "type": "reference"},
            ]
        },
        "description": "B/L 선적 정보 → 수출신고서 참조 (수출 체인2→3 크로스)",
    },
    # ■ 수입 체인B→C: IM_DEC → DO (reference)
    {
        "from_task_id": "IM_DEC_001",
        "to_task_id": "DO_001",
        "mapping_type": "reference",
        "field_mappings": {
            "mappings": [
                {"source_field": "import_declaration.declaration_no", "target_field": "do_exchange.declaration_no", "type": "reference"},
                {"source_field": "import_declaration.bl_no", "target_field": "do_exchange.bl_no", "type": "reference"},
            ]
        },
        "description": "수입신고 수리번호 → D/O 교환 참조 (수입 체인B→C 크로스)",
    },
]

# --- 기존 매핑 field_mappings 보완 ---

FIELD_MAPPINGS_UPDATES = [
    # IM_CONTRACT → LC (auto_fill fields)
    {
        "from_task_id": "IM_CONTRACT_001",
        "to_task_id": "LC_001",
        "field_mappings": {
            "mappings": [
                {"source_field": "import_contract.total_amount", "target_field": "lc.amount", "type": "auto_fill"},
                {"source_field": "import_contract.seller_name", "target_field": "lc.beneficiary", "type": "auto_fill"},
                {"source_field": "import_contract.product_name", "target_field": "lc.description_of_goods", "type": "auto_fill"},
                {"source_field": "import_contract.currency", "target_field": "lc.currency", "type": "auto_fill"},
                {"source_field": "import_contract.port_of_loading", "target_field": "lc.port_of_loading", "type": "auto_fill"},
                {"source_field": "import_contract.port_of_discharge", "target_field": "lc.port_of_discharge", "type": "auto_fill"},
            ]
        },
    },
    # IM_CONTRACT → IM_DEC (auto_fill fields)
    {
        "from_task_id": "IM_CONTRACT_001",
        "to_task_id": "IM_DEC_001",
        "field_mappings": {
            "mappings": [
                {"source_field": "import_contract.seller_name", "target_field": "import_declaration.overseas_supplier", "type": "auto_fill"},
                {"source_field": "import_contract.product_name", "target_field": "import_declaration.item_name", "type": "auto_fill"},
                {"source_field": "import_contract.hs_code", "target_field": "import_declaration.hs_code", "type": "auto_fill"},
                {"source_field": "import_contract.seller_country", "target_field": "import_declaration.overseas_supplier_country", "type": "auto_fill"},
                {"source_field": "import_contract.incoterms", "target_field": "import_declaration.incoterms", "type": "auto_fill"},
            ]
        },
    },
    # LC → IM_DEC (reference fields)
    {
        "from_task_id": "LC_001",
        "to_task_id": "IM_DEC_001",
        "field_mappings": {
            "mappings": [
                {"source_field": "lc.lc_no", "target_field": "import_declaration.lc_no", "type": "reference"},
                {"source_field": "lc.amount", "target_field": "import_declaration.settlement_amount", "type": "reference"},
            ]
        },
    },
    # CARGO_TRACK → DO (context fields)
    {
        "from_task_id": "CARGO_TRACK_001",
        "to_task_id": "DO_001",
        "field_mappings": {
            "mappings": [
                {"source_field": "cargo_tracking.bl_no", "target_field": "do_exchange.bl_no", "type": "context"},
                {"source_field": "cargo_tracking.eta", "target_field": "do_exchange.arrival_date", "type": "context"},
                {"source_field": "cargo_tracking.vessel_name", "target_field": "do_exchange.vessel_name", "type": "context"},
            ]
        },
    },
    # IM_DEC → IM_ACCT (auto_fill fields)
    {
        "from_task_id": "IM_DEC_001",
        "to_task_id": "IM_ACCT_001",
        "field_mappings": {
            "mappings": [
                {"source_field": "import_declaration.customs_value_krw", "target_field": "import_accounting.purchase_price", "type": "auto_fill"},
                {"source_field": "import_declaration.duty_amount", "target_field": "import_accounting.customs_duty", "type": "auto_fill"},
                {"source_field": "import_declaration.vat_amount", "target_field": "import_accounting.vat_amount", "type": "auto_fill"},
            ]
        },
    },
    # IM_ACCT → IM_COST (reference fields)
    {
        "from_task_id": "IM_ACCT_001",
        "to_task_id": "IM_COST_001",
        "field_mappings": {
            "mappings": [
                {"source_field": "import_accounting.customs_duty", "target_field": "import_cost.duty_amount", "type": "reference"},
                {"source_field": "import_accounting.freight_cost", "target_field": "import_cost.logistics_cost", "type": "reference"},
                {"source_field": "import_accounting.insurance_cost", "target_field": "import_cost.insurance_cost", "type": "reference"},
            ]
        },
    },
]


async def main():
    settings = get_settings()
    engine = create_async_engine(settings.DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as db:
        # 1. 새 크로스 체인 매핑 추가 (중복 시 건너뜀)
        added = 0
        for m in CROSS_CHAIN_MAPPINGS:
            # 기존 매핑 확인
            result = await db.execute(
                select(TaskDataFlow).where(
                    TaskDataFlow.from_task_id == m["from_task_id"],
                    TaskDataFlow.to_task_id == m["to_task_id"],
                )
            )
            existing = result.scalar_one_or_none()

            if existing:
                # 기존 레코드 field_mappings 업데이트
                existing.field_mappings = m["field_mappings"]
                existing.mapping_type = m["mapping_type"]
                existing.description = m.get("description", existing.description)
                print(f"  업데이트: {m['from_task_id']} → {m['to_task_id']} ({m['mapping_type']})")
            else:
                # 새 레코드 삽입
                flow = TaskDataFlow(
                    id=uuid4(),
                    from_task_id=m["from_task_id"],
                    to_task_id=m["to_task_id"],
                    mapping_type=m["mapping_type"],
                    field_mappings=m["field_mappings"],
                    description=m.get("description"),
                )
                db.add(flow)
                print(f"  삽입: {m['from_task_id']} → {m['to_task_id']} ({m['mapping_type']})")
                added += 1

        # 2. 기존 매핑 field_mappings 보완
        updated = 0
        for u in FIELD_MAPPINGS_UPDATES:
            result = await db.execute(
                select(TaskDataFlow).where(
                    TaskDataFlow.from_task_id == u["from_task_id"],
                    TaskDataFlow.to_task_id == u["to_task_id"],
                )
            )
            existing = result.scalar_one_or_none()
            if existing:
                existing.field_mappings = u["field_mappings"]
                updated += 1
                print(f"  보완: {u['from_task_id']} → {u['to_task_id']} field_mappings 추가")
            else:
                print(f"  ⚠ 미존재: {u['from_task_id']} → {u['to_task_id']} (건너뜀)")

        await db.commit()

    await engine.dispose()

    print(f"\n크로스 체인 매핑 완료: {added}건 신규, {updated}건 보완")


if __name__ == "__main__":
    asyncio.run(main())
