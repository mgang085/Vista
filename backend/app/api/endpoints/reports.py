from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.report import Report, ReportSchedule

router = APIRouter()


class ReportCreate(BaseModel):
    name: str
    description: Optional[str] = None
    report_type: str
    filters: dict = {}
    configuration: dict = {}
    format: str = "pdf"


class ReportResponse(BaseModel):
    id: int
    name: str
    report_type: str
    format: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime]
    file_path: Optional[str]

    class Config:
        from_attributes = True


class ReportScheduleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    report_type: str
    filters: dict = {}
    configuration: dict = {}
    schedule_type: str
    schedule_config: dict = {}
    format: str = "pdf"
    email_enabled: bool = False
    email_recipients: List[str] = []


class ReportScheduleResponse(BaseModel):
    id: int
    name: str
    report_type: str
    schedule_type: str
    format: str
    is_active: bool
    last_run: Optional[datetime]
    next_run: Optional[datetime]

    class Config:
        from_attributes = True


@router.get("/", response_model=List[ReportResponse])
async def get_reports(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all reports for current user."""
    result = await db.execute(
        select(Report)
        .where(Report.created_by_id == current_user.id)
        .order_by(Report.created_at.desc())
    )
    return result.scalars().all()


@router.post("/", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
async def create_report(
    report: ReportCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new report."""
    new_report = Report(
        **report.model_dump(),
        created_by_id=current_user.id,
        status="pending"
    )
    db.add(new_report)
    await db.commit()
    await db.refresh(new_report)

    # TODO: Trigger background task to generate report

    return new_report


@router.get("/schedules", response_model=List[ReportScheduleResponse])
async def get_report_schedules(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all report schedules."""
    result = await db.execute(
        select(ReportSchedule)
        .where(ReportSchedule.created_by_id == current_user.id)
        .order_by(ReportSchedule.created_at.desc())
    )
    return result.scalars().all()


@router.post("/schedules", response_model=ReportScheduleResponse, status_code=status.HTTP_201_CREATED)
async def create_report_schedule(
    schedule: ReportScheduleCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new report schedule."""
    new_schedule = ReportSchedule(
        **schedule.model_dump(),
        created_by_id=current_user.id
    )
    db.add(new_schedule)
    await db.commit()
    await db.refresh(new_schedule)

    return new_schedule


@router.delete("/schedules/{schedule_id}")
async def delete_report_schedule(
    schedule_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a report schedule."""
    result = await db.execute(
        select(ReportSchedule).where(ReportSchedule.id == schedule_id)
    )
    schedule = result.scalar_one_or_none()

    if not schedule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found")

    if schedule.created_by_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    await db.delete(schedule)
    await db.commit()

    return {"message": "Schedule deleted successfully"}
