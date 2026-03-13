"""FTA PSR 외부 데이터 캐시 시드 스크립트.

external_data_cache 테이블에 6개 FTA PSR 레코드를 삽입한다.
CacheManager.set()을 사용하여 upsert 처리.

실행: docker-compose exec backend python -m scripts.seed_fta_psr_data
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from app.config import get_settings
from app.models.external_data_cache import ExternalDataCache
from app.services.cache_manager import CacheManager


# ============================================================
# FTA PSR 데이터 (6개)
# ============================================================

FTA_PSR_RECORDS = [
    # 1. 한-아세안 FTA — 냉동 새우
    {
        "data_key": "ASEAN:0306171000",
        "data_value": {
            "fta": "한-아세안 FTA",
            "fta_code": "ASEAN",
            "hs_code": "0306171000",
            "product_name": "냉동 새우(Penaeus속)",
            "rule_type": "CTC",
            "rule_detail": "CC (류 변경)",
            "description": "제0306호의 물품은 다른 류에 해당하는 재료로부터 생산되어야 함",
            "preferential_rate": 0.0,
            "normal_rate": 20.0,
            "rvc_threshold": None,
            "origin_country": "베트남",
        },
    },
    # 2. 한-EU FTA — 시트마스크
    {
        "data_key": "EU:3304991000",
        "data_value": {
            "fta": "한-EU FTA",
            "fta_code": "EU",
            "hs_code": "3304991000",
            "product_name": "시트마스크",
            "rule_type": "RVC",
            "rule_detail": "역내부가가치 45% 이상",
            "description": "공장도가격의 45% 이상이 역내 부가가치에 해당하여야 함 (EXW 기준)",
            "preferential_rate": 0.0,
            "normal_rate": 6.5,
            "rvc_threshold": 45.0,
            "origin_country": "프랑스",
        },
    },
    # 3. 한-미 FTA — 면 티셔츠
    {
        "data_key": "US:6109100000",
        "data_value": {
            "fta": "한-미 FTA",
            "fta_code": "US",
            "hs_code": "6109100000",
            "product_name": "면 티셔츠",
            "rule_type": "Yarn Forward",
            "rule_detail": "원사 기준 (Yarn Forward Rule)",
            "description": "원사 단계부터 당사국에서 생산되어야 함 (원사 전진 규정)",
            "preferential_rate": 0.0,
            "normal_rate": 13.0,
            "rvc_threshold": None,
            "origin_country": "미국",
        },
    },
    # 4. 한-중 FTA — 스테인리스 프라이팬
    {
        "data_key": "CN:7323931000",
        "data_value": {
            "fta": "한-중 FTA",
            "fta_code": "CN",
            "hs_code": "7323931000",
            "product_name": "스테인리스 프라이팬",
            "rule_type": "CTC",
            "rule_detail": "CTH (호 변경)",
            "description": "제7323호의 물품은 다른 호에 해당하는 재료로부터 생산되어야 함",
            "preferential_rate": 0.0,
            "normal_rate": 8.0,
            "rvc_threshold": None,
            "origin_country": "중국",
        },
    },
    # 5. RCEP — CNC 수평선반
    {
        "data_key": "RCEP:8458110000",
        "data_value": {
            "fta": "RCEP",
            "fta_code": "RCEP",
            "hs_code": "8458110000",
            "product_name": "CNC 수평선반",
            "rule_type": "RVC",
            "rule_detail": "역내부가가치 40% 이상",
            "description": "FOB 가격의 40% 이상이 역내 부가가치에 해당하여야 함",
            "preferential_rate": 0.0,
            "normal_rate": 0.0,
            "rvc_threshold": 40.0,
            "origin_country": "독일",
        },
    },
    # 6. CPTPP — DDR5 SDRAM
    {
        "data_key": "CPTPP:8542321010",
        "data_value": {
            "fta": "CPTPP",
            "fta_code": "CPTPP",
            "hs_code": "8542321010",
            "product_name": "DDR5 SDRAM",
            "rule_type": "CTC",
            "rule_detail": "CTSH (소호 변경)",
            "description": "제854232호의 물품은 다른 소호에 해당하는 재료로부터 생산되어야 함",
            "preferential_rate": 0.0,
            "normal_rate": 0.0,
            "rvc_threshold": None,
            "origin_country": "대만",
        },
    },
]

TTL_HOURS = 2160  # 90일


async def main():
    settings = get_settings()
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session_factory = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session_factory() as session:
        # 기존 fta_psr 레코드 삭제
        await session.execute(
            delete(ExternalDataCache).where(ExternalDataCache.data_type == "fta_psr")
        )
        await session.flush()
        print("기존 fta_psr 레코드 삭제 완료")

        # 6개 FTA PSR 레코드 삽입
        count = 0
        for record in FTA_PSR_RECORDS:
            await CacheManager.set(
                db=session,
                data_type="fta_psr",
                data_key=record["data_key"],
                data_value=record["data_value"],
                ttl_hours=TTL_HOURS,
            )
            count += 1
            print(f"  삽입: {record['data_key']}")

        await session.commit()
        print(f"\nFTA PSR 데이터 {count}건 삽입 완료")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
