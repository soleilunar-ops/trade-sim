"""보고서 양식 + 포트폴리오 설정 라우터."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.report_template import ReportTemplate
from app.models.portfolio_settings import PortfolioSettings
from app.models.user import User
from app.schemas.report import ReportTemplateResponse
from app.schemas.portfolio import PortfolioSettingsResponse, PortfolioSettingsUpdate
from app.utils.deps import get_current_user

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/templates", response_model=list[ReportTemplateResponse])
async def list_report_templates(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """보고서 양식 전체 조회."""
    result = await db.execute(
        select(ReportTemplate).order_by(ReportTemplate.id)
    )
    templates = result.scalars().all()
    return templates


@router.get("/templates/{report_type}", response_model=list[ReportTemplateResponse])
async def get_templates_by_type(
    report_type: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """보고서 양식 유형별 조회."""
    result = await db.execute(
        select(ReportTemplate).where(
            ReportTemplate.report_type == report_type
        ).order_by(ReportTemplate.id)
    )
    templates = result.scalars().all()
    if not templates:
        raise HTTPException(status_code=404, detail="해당 양식을 찾을 수 없습니다")
    return templates


@router.get("/portfolio-settings", response_model=PortfolioSettingsResponse)
async def get_portfolio_settings(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """현재 사용자의 포트폴리오 설정 조회.

    설정이 없으면 기본값으로 자동 생성.
    """
    result = await db.execute(
        select(PortfolioSettings).where(
            PortfolioSettings.user_id == current_user.id
        )
    )
    settings = result.scalar_one_or_none()

    if not settings:
        # 기본 설정 자동 생성
        settings = PortfolioSettings(
            user_id=current_user.id,
            sections=[
                {"type": "summary", "title": "업무 경험 요약"},
                {"type": "task_list", "title": "수행한 업무 목록", "show_grade": True},
                {"type": "best_works", "title": "우수 결과물", "max_items": 3},
                {"type": "skill_radar", "title": "역량 분포"},
            ],
        )
        db.add(settings)
        await db.commit()
        await db.refresh(settings)

    return settings


@router.put("/portfolio-settings", response_model=PortfolioSettingsResponse)
async def update_portfolio_settings(
    body: PortfolioSettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """포트폴리오 설정 업데이트 (없으면 생성)."""
    result = await db.execute(
        select(PortfolioSettings).where(
            PortfolioSettings.user_id == current_user.id
        )
    )
    settings = result.scalar_one_or_none()

    if settings:
        if body.sections is not None:
            settings.sections = body.sections
    else:
        settings = PortfolioSettings(
            user_id=current_user.id,
            sections=body.sections or [
                {"type": "summary", "title": "업무 경험 요약"},
                {"type": "task_list", "title": "수행한 업무 목록", "show_grade": True},
                {"type": "best_works", "title": "우수 결과물", "max_items": 3},
                {"type": "skill_radar", "title": "역량 분포"},
            ],
        )
        db.add(settings)

    await db.commit()
    await db.refresh(settings)
    return settings


@router.post("/portfolio-pdf")
async def generate_portfolio_pdf(
    current_user: User = Depends(get_current_user),
):
    """포트폴리오 PDF 생성 (Step 6.7에서 구현)."""
    return JSONResponse(
        status_code=501,
        content={"detail": "PDF 생성 기능은 준비 중입니다"},
    )
