from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.conference import ConferenceSchedule
from app.models.organization import Site

router = APIRouter()


class ConferenceScheduleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    ssid_name: str
    ssid_config: dict
    site_id: int
    ap_group: Optional[str] = None
    start_time: datetime
    end_time: datetime
    auto_remove: bool = True


class ConferenceScheduleResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    ssid_name: str
    site_id: int
    ap_group: Optional[str]
    start_time: datetime
    end_time: datetime
    status: str
    auto_remove: bool

    class Config:
        from_attributes = True


@router.get("/schedules", response_model=List[ConferenceScheduleResponse])
async def get_conference_schedules(
    site_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all conference schedules."""
    query = select(ConferenceSchedule)

    if site_id:
        if not current_user.is_superuser and not current_user.has_access_to_site(site_id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        query = query.where(ConferenceSchedule.site_id == site_id)

    result = await db.execute(query.order_by(ConferenceSchedule.start_time.desc()))
    return result.scalars().all()


@router.post("/schedules", response_model=ConferenceScheduleResponse)
async def create_conference_schedule(
    schedule: ConferenceScheduleCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new conference schedule."""
    # Check site access
    if not current_user.is_superuser and not current_user.has_access_to_site(schedule.site_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    # Verify site exists
    site_result = await db.execute(select(Site).where(Site.id == schedule.site_id))
    if not site_result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Site not found")

    # Create schedule
    new_schedule = ConferenceSchedule(
        **schedule.model_dump(),
        created_by=current_user.id,
        status="scheduled"
    )
    db.add(new_schedule)
    await db.commit()
    await db.refresh(new_schedule)

    return new_schedule


@router.delete("/schedules/{schedule_id}")
async def delete_conference_schedule(
    schedule_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a conference schedule."""
    result = await db.execute(
        select(ConferenceSchedule).where(ConferenceSchedule.id == schedule_id)
    )
    schedule = result.scalar_one_or_none()

    if not schedule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found")

    # Check access
    if not current_user.is_superuser and not current_user.has_access_to_site(schedule.site_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    await db.delete(schedule)
    await db.commit()

    return {"message": "Schedule deleted successfully"}
