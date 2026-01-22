from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Dict, Any
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.device import Device
from app.models.organization import Site
from app.services.aruba_central import ArubaCentralAPI

router = APIRouter()


# Schemas
class DeviceSummary(BaseModel):
    total_devices: int
    switches: int
    access_points: int
    gateways: int
    healthy: int
    warning: int
    down: int


class SiteStats(BaseModel):
    site_id: int
    site_name: str
    device_count: int
    client_count: int
    health_score: float


class DashboardData(BaseModel):
    device_summary: DeviceSummary
    site_stats: List[SiteStats]
    recent_alerts: List[Dict[str, Any]]
    top_sites_by_devices: List[Dict[str, Any]]


@router.get("/summary", response_model=DashboardData)
async def get_dashboard_summary(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get dashboard summary with aggregate data from all accessible sites."""

    # Get accessible sites for user
    if current_user.is_superuser:
        # Superuser can see all sites
        sites_result = await db.execute(select(Site).where(Site.is_active == True))
        accessible_sites = sites_result.scalars().all()
    else:
        accessible_sites = current_user.accessible_sites

    if not accessible_sites:
        raise HTTPException(status_code=404, detail="No accessible sites found")

    site_ids = [site.id for site in accessible_sites]

    # Get device summary
    device_result = await db.execute(
        select(
            func.count(Device.id).label("total"),
            func.count(Device.id).filter(Device.device_type == "switch").label("switches"),
            func.count(Device.id).filter(Device.device_type == "ap").label("aps"),
            func.count(Device.id).filter(Device.device_type == "gateway").label("gateways"),
            func.count(Device.id).filter(Device.status == "up").label("healthy"),
            func.count(Device.id).filter(Device.status == "warning").label("warning"),
            func.count(Device.id).filter(Device.status == "down").label("down"),
        ).where(Device.site_id.in_(site_ids))
    )
    device_stats = device_result.one()

    device_summary = DeviceSummary(
        total_devices=device_stats.total or 0,
        switches=device_stats.switches or 0,
        access_points=device_stats.aps or 0,
        gateways=device_stats.gateways or 0,
        healthy=device_stats.healthy or 0,
        warning=device_stats.warning or 0,
        down=device_stats.down or 0,
    )

    # Get site statistics
    site_stats_result = await db.execute(
        select(
            Site.id,
            Site.name,
            func.count(Device.id).label("device_count"),
            func.sum(Device.client_count).label("client_count"),
            func.avg(Device.health_score).label("avg_health"),
        )
        .outerjoin(Device, Device.site_id == Site.id)
        .where(Site.id.in_(site_ids))
        .group_by(Site.id, Site.name)
    )

    site_stats = []
    for row in site_stats_result:
        site_stats.append(
            SiteStats(
                site_id=row.id,
                site_name=row.name,
                device_count=row.device_count or 0,
                client_count=row.client_count or 0,
                health_score=round(row.avg_health or 0, 2),
            )
        )

    # Get top sites by device count
    top_sites_result = await db.execute(
        select(
            Site.name,
            func.count(Device.id).label("device_count")
        )
        .outerjoin(Device, Device.site_id == Site.id)
        .where(Site.id.in_(site_ids))
        .group_by(Site.name)
        .order_by(func.count(Device.id).desc())
        .limit(5)
    )

    top_sites = [
        {"site_name": row.name, "device_count": row.device_count}
        for row in top_sites_result
    ]

    # Recent alerts (placeholder - would come from monitoring system)
    recent_alerts = []

    return DashboardData(
        device_summary=device_summary,
        site_stats=site_stats,
        recent_alerts=recent_alerts,
        top_sites_by_devices=top_sites,
    )


@router.get("/devices/health")
async def get_device_health(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get device health details."""
    # Get accessible sites
    if current_user.is_superuser:
        sites_result = await db.execute(select(Site).where(Site.is_active == True))
        accessible_sites = sites_result.scalars().all()
    else:
        accessible_sites = current_user.accessible_sites

    site_ids = [site.id for site in accessible_sites]

    # Get devices with low health
    devices_result = await db.execute(
        select(Device)
        .where(Device.site_id.in_(site_ids))
        .where(Device.health_score < 80)
        .order_by(Device.health_score)
        .limit(20)
    )

    devices = []
    for device in devices_result.scalars():
        devices.append({
            "serial_number": device.serial_number,
            "model": device.model,
            "device_type": device.device_type,
            "ip_address": device.ip_address,
            "health_score": device.health_score,
            "status": device.status,
            "site_id": device.site_id,
        })

    return {"devices": devices}


@router.get("/troubleshooting/suggestions")
async def get_troubleshooting_suggestions(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get troubleshooting suggestions based on device health and status."""
    suggestions = []

    # Get accessible sites
    if current_user.is_superuser:
        sites_result = await db.execute(select(Site).where(Site.is_active == True))
        accessible_sites = sites_result.scalars().all()
    else:
        accessible_sites = current_user.accessible_sites

    site_ids = [site.id for site in accessible_sites]

    # Find devices with issues
    devices_result = await db.execute(
        select(Device)
        .where(Device.site_id.in_(site_ids))
        .where((Device.status == "down") | (Device.health_score < 70))
    )

    for device in devices_result.scalars():
        if device.status == "down":
            suggestions.append({
                "device": device.serial_number,
                "severity": "high",
                "issue": "Device is down",
                "suggestion": "Check power and network connectivity. Verify device is powered on and cables are properly connected.",
            })
        elif device.health_score and device.health_score < 50:
            suggestions.append({
                "device": device.serial_number,
                "severity": "medium",
                "issue": f"Low health score: {device.health_score}",
                "suggestion": "Check CPU and memory utilization. Review device logs for errors. Consider rebooting if necessary.",
            })

        if device.cpu_utilization and device.cpu_utilization > 90:
            suggestions.append({
                "device": device.serial_number,
                "severity": "medium",
                "issue": f"High CPU utilization: {device.cpu_utilization}%",
                "suggestion": "Review running processes. Check for configuration issues or excessive traffic.",
            })

        if device.memory_utilization and device.memory_utilization > 90:
            suggestions.append({
                "device": device.serial_number,
                "severity": "medium",
                "issue": f"High memory utilization: {device.memory_utilization}%",
                "suggestion": "Check for memory leaks. Consider upgrading firmware or adding more memory if supported.",
            })

    return {"suggestions": suggestions}
