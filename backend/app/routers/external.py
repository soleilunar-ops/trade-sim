from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.utils.deps import get_current_user
from app.services.cache_manager import CacheManager

router = APIRouter(prefix="/api/external", tags=["external"])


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
