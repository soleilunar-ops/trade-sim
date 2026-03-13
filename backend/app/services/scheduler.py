"""APScheduler 스케줄러 — 관세환율 주간 동기화 + 만료 캐시 정리.

스케줄:
1. sync_customs_exchange_rate: 매주 월요일 00:30 KST (주요 6통화)
2. cleanup_expired_cache: 매일 03:00 KST
"""

import logging
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(
    timezone="Asia/Seoul",
    job_defaults={
        "max_instances": 1,
        "coalesce": True,
        "misfire_grace_time": 3600,
    },
)

# 동기화 대상 통화
SYNC_CURRENCIES = ["USD", "EUR", "JPY", "CNY", "GBP", "AUD"]


async def sync_customs_exchange_rate():
    """관세환율 주간 동기화 (주요 6통화).

    CUSTOMS_API_KEY가 비어있으면 건너뜀.
    개별 통화 실패 시 로그만 출력하고 계속 진행.
    """
    from app.config import get_settings
    from app.database import async_session
    from app.services.customs_api_client import CustomsAPIClient
    from app.services.cache_manager import CacheManager

    settings = get_settings()
    if not settings.CUSTOMS_API_KEY:
        logger.info("CUSTOMS_API_KEY 미설정 — 환율 동기화 건너뜀")
        return

    client = CustomsAPIClient(
        api_key=settings.CUSTOMS_API_KEY,
        base_url=settings.CUSTOMS_API_BASE_URL,
    )

    search_date = datetime.now().strftime("%Y%m%d")
    synced = []

    async with async_session() as db:
        for currency in SYNC_CURRENCIES:
            try:
                result = await client.fetch_exchange_rate(search_date, currency)
                if result:
                    await CacheManager.set(
                        db,
                        "customs_exchange_rate",
                        currency,
                        result,
                        ttl_hours=CustomsAPIClient.TTL_EXCHANGE_RATE,
                        source_url=f"관세청 관세환율정보 ({search_date})",
                    )
                    synced.append(currency)
                    logger.info("환율 동기화 성공: %s", currency)
                else:
                    logger.warning("환율 데이터 없음: %s", currency)
            except Exception as e:
                logger.warning("환율 동기화 실패: %s — %s", currency, str(e))

        if synced:
            await db.commit()

    logger.info("환율 동기화 완료: %d/%d 통화 (%s)", len(synced), len(SYNC_CURRENCIES), ", ".join(synced))


async def cleanup_expired_cache():
    """만료된 캐시 레코드 정리."""
    from app.database import async_session
    from app.services.cache_manager import CacheManager

    async with async_session() as db:
        deleted_count = await CacheManager.delete_expired(db)
        await db.commit()

    logger.info("만료 캐시 정리 완료: %d건 삭제", deleted_count)


def register_jobs():
    """스케줄러에 작업 등록."""
    scheduler.add_job(
        sync_customs_exchange_rate,
        trigger=CronTrigger(day_of_week="mon", hour=0, minute=30),
        id="sync_customs_exchange_rate",
        name="관세환율 주간 동기화",
        replace_existing=True,
    )
    scheduler.add_job(
        cleanup_expired_cache,
        trigger=CronTrigger(hour=3, minute=0),
        id="cleanup_expired_cache",
        name="만료 캐시 정리",
        replace_existing=True,
    )
    logger.info("스케줄러 작업 등록 완료 (환율 동기화: 매주 월 00:30, 캐시 정리: 매일 03:00)")
