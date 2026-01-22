from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.device import Device
from app.models.firmware import FirmwareCompliance
from app.models.organization import Site

router = APIRouter()


class FirmwareComplianceRule(BaseModel):
    id: Optional[int] = None
    device_type: str
    target_version: str
    minimum_version: str
    allow_minor_updates: bool = True

    class Config:
        from_attributes = True


class DeviceFirmwareStatus(BaseModel):
    serial_number: str
    model: str
    device_type: str
    current_version: Optional[str]
    target_version: str
    is_compliant: bool
    needs_update: bool


class FirmwareComplianceReport(BaseModel):
    device_type: str
    total_devices: int
    compliant_devices: int
    non_compliant_devices: int
    compliance_percentage: float
    devices: List[DeviceFirmwareStatus]


@router.get("/compliance", response_model=List[FirmwareComplianceReport])
async def get_firmware_compliance(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get firmware compliance report for all device types."""
    # Get accessible sites
    if current_user.is_superuser:
        sites_result = await db.execute(select(Site).where(Site.is_active == True))
        accessible_sites = sites_result.scalars().all()
    else:
        accessible_sites = current_user.accessible_sites

    site_ids = [site.id for site in accessible_sites]

    # Get compliance rules
    rules_result = await db.execute(
        select(FirmwareCompliance).where(FirmwareCompliance.is_active == True)
    )
    rules = {rule.device_type: rule for rule in rules_result.scalars()}

    # Get devices by type
    device_types = ["switch", "ap", "gateway"]
    reports = []

    for device_type in device_types:
        if device_type not in rules:
            continue

        rule = rules[device_type]

        # Get devices of this type
        devices_result = await db.execute(
            select(Device)
            .where(Device.device_type == device_type)
            .where(Device.site_id.in_(site_ids))
        )
        devices = devices_result.scalars().all()

        device_statuses = []
        compliant_count = 0

        for device in devices:
            is_compliant = check_version_compliance(
                device.firmware_version,
                rule.minimum_version,
                rule.target_version,
                rule.allow_minor_updates
            )

            if is_compliant:
                compliant_count += 1

            device_statuses.append(
                DeviceFirmwareStatus(
                    serial_number=device.serial_number,
                    model=device.model,
                    device_type=device.device_type,
                    current_version=device.firmware_version,
                    target_version=rule.target_version,
                    is_compliant=is_compliant,
                    needs_update=not is_compliant,
                )
            )

        total = len(devices)
        compliance_pct = (compliant_count / total * 100) if total > 0 else 0

        reports.append(
            FirmwareComplianceReport(
                device_type=device_type,
                total_devices=total,
                compliant_devices=compliant_count,
                non_compliant_devices=total - compliant_count,
                compliance_percentage=round(compliance_pct, 2),
                devices=device_statuses,
            )
        )

    return reports


@router.get("/rules", response_model=List[FirmwareComplianceRule])
async def get_compliance_rules(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all firmware compliance rules."""
    result = await db.execute(
        select(FirmwareCompliance).where(FirmwareCompliance.is_active == True)
    )
    return result.scalars().all()


@router.post("/rules", response_model=FirmwareComplianceRule)
async def create_compliance_rule(
    rule: FirmwareComplianceRule,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new firmware compliance rule."""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only superusers can create compliance rules"
        )

    new_rule = FirmwareCompliance(**rule.model_dump(exclude={"id"}))
    db.add(new_rule)
    await db.commit()
    await db.refresh(new_rule)

    return new_rule


@router.put("/rules/{rule_id}", response_model=FirmwareComplianceRule)
async def update_compliance_rule(
    rule_id: int,
    rule: FirmwareComplianceRule,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a firmware compliance rule."""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only superusers can update compliance rules"
        )

    result = await db.execute(
        select(FirmwareCompliance).where(FirmwareCompliance.id == rule_id)
    )
    existing_rule = result.scalar_one_or_none()

    if not existing_rule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rule not found")

    for key, value in rule.model_dump(exclude={"id"}).items():
        setattr(existing_rule, key, value)

    await db.commit()
    await db.refresh(existing_rule)

    return existing_rule


def check_version_compliance(
    current_version: Optional[str],
    minimum_version: str,
    target_version: str,
    allow_minor: bool
) -> bool:
    """Check if current version is compliant."""
    if not current_version:
        return False

    try:
        current = parse_version(current_version)
        minimum = parse_version(minimum_version)
        target = parse_version(target_version)

        # Must be at least minimum version
        if current < minimum:
            return False

        # If exact match to target, compliant
        if current == target:
            return True

        # If allowing minor updates, check major version matches
        if allow_minor:
            return current[0] == target[0] and current >= minimum

        return False
    except:
        return False


def parse_version(version: str) -> tuple:
    """Parse version string to tuple for comparison."""
    parts = version.split('.')
    return tuple(int(p) for p in parts if p.isdigit())
