from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.models.external_data_cache import ExternalDataCache
from app.models.user import User
from app.utils.deps import get_current_user
from app.services.cache_manager import CacheManager
from app.services.customs_api_client import CustomsAPIClient

router = APIRouter(prefix="/api/external", tags=["external"])


def _get_customs_client() -> CustomsAPIClient:
    """설정 기반 CustomsAPIClient 인스턴스 생성."""
    settings = get_settings()
    return CustomsAPIClient(
        api_key=settings.CUSTOMS_API_KEY,
        base_url=settings.CUSTOMS_API_BASE_URL,
    )


@router.get("/exchange-rate")
async def get_exchange_rate(
    currency: str = "USD",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """환율 조회 (캐시)."""
    cached = await CacheManager.get(db, "exchange_rate", currency.upper())
    if not cached:
        return {
            "currency": currency.upper(),
            "rate": None,
            "message": "환율 데이터가 아직 캐시되지 않았습니다",
        }
    return {
        "currency": currency.upper(),
        "rate": cached["data"],
        "fetched_at": cached["fetched_at"],
        "expired": cached["expired"],
    }


@router.get("/hs-codes")
async def list_hs_codes(
    level: Optional[str] = Query(None, description="chapter/heading/subheading/hsk"),
    parent: Optional[str] = Query(None, description="부모 코드 (예: 03 → 하위 호 반환)"),
    search: Optional[str] = Query(None, description="품명/코드 검색"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """HS코드 목록 조회 (레벨/부모/검색 필터).

    - level=chapter → 류(2자리) 전체 목록
    - parent=03 → 류 03의 하위 호 목록
    - search=새우 → 이름에 '새우' 포함하는 코드 검색
    """
    query = select(ExternalDataCache).where(
        ExternalDataCache.data_type == "hs_code"
    )
    result = await db.execute(query)
    rows = result.scalars().all()

    items = []
    for row in rows:
        data = row.data_value
        if not data:
            continue

        # level 필터
        if level and data.get("level") != level:
            continue

        # parent 필터: parent_code가 지정된 코드와 일치
        if parent and data.get("parent_code") != parent:
            continue

        # search 필터: code 또는 name_ko에 검색어 포함
        if search:
            q = search.lower()
            code_match = q in data.get("code", "").lower()
            name_match = q in data.get("name_ko", "").lower()
            en_match = q in data.get("name_en", "").lower()
            if not (code_match or name_match or en_match):
                continue

        items.append(data)

    # 코드 순 정렬
    items.sort(key=lambda x: x.get("code", ""))

    return {
        "count": len(items),
        "items": items,
    }


@router.get("/hs-code/{code}")
async def get_hs_code(
    code: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """HS코드 상세 조회 (캐시)."""
    cached = await CacheManager.get(db, "hs_code", code)
    if not cached:
        return {
            "code": code,
            "data": None,
            "message": "해당 HS코드 데이터가 없습니다",
        }
    return {
        "code": code,
        "data": cached["data"],
        "fetched_at": cached["fetched_at"],
    }


@router.get("/fta-psr/{fta}/{hs}")
async def get_fta_psr(
    fta: str,
    hs: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """FTA PSR 조회 (캐시)."""
    data_key = f"{fta.upper()}:{hs}"
    cached = await CacheManager.get(db, "fta_psr", data_key)
    if not cached:
        return {
            "fta": fta.upper(),
            "hs_code": hs,
            "psr": None,
            "message": "해당 FTA PSR 데이터가 없습니다",
        }
    return {
        "fta": fta.upper(),
        "hs_code": hs,
        "psr": cached["data"],
        "fetched_at": cached["fetched_at"],
    }


# --- 관세청 공공데이터 API 연동 엔드포인트 ---


@router.get("/customs-exchange-rate")
async def get_customs_exchange_rate(
    currency: str = "USD",
    date: str = "",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """관세환율정보 조회 (관세청 API + 캐시).

    관세청 고시 환율. 수입신고 과세가격 산출에 사용.
    기존 /exchange-rate (시장환율)와 별도.
    """
    cache_key = currency.upper()

    # 1. 캐시 확인
    cached = await CacheManager.get(db, "customs_exchange_rate", cache_key)
    if cached and not cached["expired"]:
        return {
            "currency": cache_key,
            "data": cached["data"],
            "fetched_at": cached["fetched_at"],
            "expired": False,
            "source": "cache",
        }

    # 2. API 호출 시도
    client = _get_customs_client()
    if not client.is_configured:
        if cached:
            return {
                "currency": cache_key,
                "data": cached["data"],
                "fetched_at": cached["fetched_at"],
                "expired": True,
                "source": "cache_expired",
            }
        return {
            "currency": cache_key,
            "data": None,
            "error": "데이터 없음",
            "message": "관세청 API 키가 설정되지 않았습니다",
        }

    search_date = date or datetime.now().strftime("%Y%m%d")
    result = await client.fetch_exchange_rate(search_date, currency)

    if result:
        await CacheManager.set(
            db, "customs_exchange_rate", cache_key, result,
            ttl_hours=CustomsAPIClient.TTL_EXCHANGE_RATE,
            source_url=f"관세청 관세환율정보 ({search_date})",
        )
        await db.commit()
        return {
            "currency": cache_key,
            "data": result,
            "fetched_at": datetime.utcnow().isoformat(),
            "expired": False,
            "source": "api",
        }

    # 3. API 실패 → 만료 캐시라도 반환
    if cached:
        return {
            "currency": cache_key,
            "data": cached["data"],
            "fetched_at": cached["fetched_at"],
            "expired": True,
            "source": "cache_expired",
        }
    return {
        "currency": cache_key,
        "data": None,
        "error": "데이터 없음",
        "message": "관세청 API 응답을 받지 못했습니다",
    }


@router.get("/trade-statistics")
async def get_trade_statistics(
    hs_code: str,
    year: str = "",
    country: str = "",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """품목별 국가별 수출입실적 조회 (관세청 API + 캐시)."""
    if not year:
        year = str(datetime.now().year)
    cache_key = f"{hs_code}:{year}"
    if country:
        cache_key += f":{country}"

    # 1. 캐시 확인
    cached = await CacheManager.get(db, "trade_statistics", cache_key)
    if cached and not cached["expired"]:
        return {
            "hs_code": hs_code,
            "year": year,
            "data": cached["data"],
            "fetched_at": cached["fetched_at"],
            "expired": False,
            "source": "cache",
        }

    # 2. API 호출 시도
    client = _get_customs_client()
    if not client.is_configured:
        if cached:
            return {
                "hs_code": hs_code,
                "year": year,
                "data": cached["data"],
                "fetched_at": cached["fetched_at"],
                "expired": True,
                "source": "cache_expired",
            }
        return {
            "hs_code": hs_code,
            "year": year,
            "data": None,
            "error": "데이터 없음",
            "message": "관세청 API 키가 설정되지 않았습니다",
        }

    result = await client.fetch_trade_statistics(hs_code, year, country)

    if result:
        await CacheManager.set(
            db, "trade_statistics", cache_key, result,
            ttl_hours=CustomsAPIClient.TTL_TRADE_STATS,
            source_url=f"관세청 수출입실적 ({hs_code}/{year})",
        )
        await db.commit()
        return {
            "hs_code": hs_code,
            "year": year,
            "data": result,
            "fetched_at": datetime.utcnow().isoformat(),
            "expired": False,
            "source": "api",
        }

    # 3. API 실패 → 만료 캐시라도 반환
    if cached:
        return {
            "hs_code": hs_code,
            "year": year,
            "data": cached["data"],
            "fetched_at": cached["fetched_at"],
            "expired": True,
            "source": "cache_expired",
        }
    return {
        "hs_code": hs_code,
        "year": year,
        "data": None,
        "error": "데이터 없음",
        "message": "관세청 API 응답을 받지 못했습니다",
    }


@router.get("/customs-check")
async def get_customs_check_items(
    hs_code: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """세관장확인대상물품 조회 (관세청 API + 캐시)."""
    cache_key = hs_code

    # 1. 캐시 확인
    cached = await CacheManager.get(db, "customs_check_items", cache_key)
    if cached and not cached["expired"]:
        return {
            "hs_code": hs_code,
            "data": cached["data"],
            "fetched_at": cached["fetched_at"],
            "expired": False,
            "source": "cache",
        }

    # 2. API 호출 시도
    client = _get_customs_client()
    if not client.is_configured:
        if cached:
            return {
                "hs_code": hs_code,
                "data": cached["data"],
                "fetched_at": cached["fetched_at"],
                "expired": True,
                "source": "cache_expired",
            }
        return {
            "hs_code": hs_code,
            "data": None,
            "error": "데이터 없음",
            "message": "관세청 API 키가 설정되지 않았습니다",
        }

    result = await client.fetch_customs_check_items(hs_code)

    if result:
        await CacheManager.set(
            db, "customs_check_items", cache_key, result,
            ttl_hours=CustomsAPIClient.TTL_CUSTOMS_CHECK,
            source_url=f"관세청 세관장확인 ({hs_code})",
        )
        await db.commit()
        return {
            "hs_code": hs_code,
            "data": result,
            "fetched_at": datetime.utcnow().isoformat(),
            "expired": False,
            "source": "api",
        }

    # 3. API 실패 → 만료 캐시라도 반환
    if cached:
        return {
            "hs_code": hs_code,
            "data": cached["data"],
            "fetched_at": cached["fetched_at"],
            "expired": True,
            "source": "cache_expired",
        }
    return {
        "hs_code": hs_code,
        "data": None,
        "error": "데이터 없음",
        "message": "관세청 API 응답을 받지 못했습니다",
    }


@router.post("/sync-exchange-rates")
async def sync_exchange_rates(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """관세환율 수동 동기화 (관리용).

    CUSTOMS_API_KEY가 미설정이면 빈 결과 반환.
    """
    settings = get_settings()
    if not settings.CUSTOMS_API_KEY:
        return {
            "synced_currencies": [],
            "message": "CUSTOMS_API_KEY 미설정",
            "timestamp": datetime.utcnow().isoformat(),
        }

    client = _get_customs_client()
    search_date = datetime.now().strftime("%Y%m%d")
    synced = []

    currencies = ["USD", "EUR", "JPY", "CNY", "GBP", "AUD"]
    for currency in currencies:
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
        except Exception:
            pass

    await db.commit()

    return {
        "synced_currencies": synced,
        "total": len(currencies),
        "timestamp": datetime.utcnow().isoformat(),
    }
