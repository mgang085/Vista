from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.device import Device, DeviceInventory
from app.models.organization import Site

router = APIRouter()


class DeviceResponse(BaseModel):
    id: int
    serial_number: str
    mac_address: Optional[str]
    model: str
    device_type: str
    ip_address: Optional[str]
    hostname: Optional[str]
    firmware_version: Optional[str]
    status: str
    health_score: Optional[float]
    client_count: int
    site_id: int

    class Config:
        from_attributes = True


class DeviceDetailResponse(DeviceResponse):
    uptime: Optional[int]
    cpu_utilization: Optional[float]
    memory_utilization: Optional[float]
    aruba_device_id: Optional[str]
    aruba_group: Optional[str]
    details: dict


@router.get("/", response_model=List[DeviceResponse])
async def get_devices(
    device_type: Optional[str] = Query(None),
    site_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all devices with optional filters."""
    # Get accessible sites
    if current_user.is_superuser:
        sites_result = await db.execute(select(Site).where(Site.is_active == True))
        accessible_sites = sites_result.scalars().all()
    else:
        accessible_sites = current_user.accessible_sites

    site_ids = [site.id for site in accessible_sites]

    # Build query
    query = select(Device).where(Device.site_id.in_(site_ids))

    if device_type:
        query = query.where(Device.device_type == device_type)
    if site_id:
        if site_id not in site_ids:
            return []
        query = query.where(Device.site_id == site_id)
    if status:
        query = query.where(Device.status == status)

    result = await db.execute(query)
    devices = result.scalars().all()

    return devices


@router.get("/{serial_number}", response_model=DeviceDetailResponse)
async def get_device_detail(
    serial_number: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get detailed information about a specific device."""
    result = await db.execute(
        select(Device).where(Device.serial_number == serial_number)
    )
    device = result.scalar_one_or_none()

    if not device:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")

    # Check access
    if not current_user.is_superuser and not current_user.has_access_to_site(device.site_id):
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    return device


@router.get("/inventory/all")
async def get_inventory(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get complete hardware inventory."""
    # Get accessible sites
    if current_user.is_superuser:
        sites_result = await db.execute(select(Site).where(Site.is_active == True))
        accessible_sites = sites_result.scalars().all()
    else:
        accessible_sites = current_user.accessible_sites

    site_ids = [site.id for site in accessible_sites]

    # Get devices with inventory
    result = await db.execute(
        select(Device, DeviceInventory)
        .outerjoin(DeviceInventory, Device.id == DeviceInventory.device_id)
        .where(Device.site_id.in_(site_ids))
    )

    inventory = []
    for device, inv in result:
        inventory.append({
            "serial_number": device.serial_number,
            "model": device.model,
            "device_type": device.device_type,
            "ip_address": device.ip_address,
            "mac_address": device.mac_address,
            "firmware_version": device.firmware_version,
            "health_score": device.health_score,
            "status": device.status,
            "manufacturer": inv.manufacturer if inv else None,
            "part_number": inv.part_number if inv else None,
            "hardware_version": inv.hardware_version if inv else None,
            "warranty_expiry": inv.warranty_expiry if inv else None,
        })

    return {"inventory": inventory}
