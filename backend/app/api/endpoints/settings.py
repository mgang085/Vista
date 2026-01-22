from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from pydantic import BaseModel
import os
import shutil

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.core.config import settings as app_settings
from app.models.user import User
from app.models.organization import Organization

router = APIRouter()


class ThemeSettings(BaseModel):
    theme: str = "light"  # light, dark, high-contrast, colorblind
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None


class OrganizationSettings(BaseModel):
    name: str
    logo_url: Optional[str] = None
    settings: dict = {}


@router.get("/theme")
async def get_theme_settings(
    current_user: User = Depends(get_current_active_user)
):
    """Get user theme settings."""
    preferences = current_user.preferences or {}
    return {
        "theme": preferences.get("theme", "light"),
        "primary_color": preferences.get("primary_color"),
        "secondary_color": preferences.get("secondary_color"),
    }


@router.put("/theme")
async def update_theme_settings(
    theme_settings: ThemeSettings,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update user theme settings."""
    preferences = current_user.preferences or {}
    preferences.update(theme_settings.model_dump())
    current_user.preferences = preferences

    await db.commit()

    return {"message": "Theme settings updated successfully"}


@router.post("/upload-photo")
async def upload_user_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload user photo."""
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "image/gif"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Only JPEG, PNG, and GIF are allowed."
        )

    # Create upload directory if it doesn't exist
    upload_dir = os.path.join(app_settings.UPLOAD_DIR, "photos")
    os.makedirs(upload_dir, exist_ok=True)

    # Save file
    file_extension = file.filename.split(".")[-1]
    file_path = os.path.join(upload_dir, f"user_{current_user.id}.{file_extension}")

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Update user photo URL
    current_user.photo_url = f"/uploads/photos/user_{current_user.id}.{file_extension}"
    await db.commit()

    return {"photo_url": current_user.photo_url}


@router.post("/upload-logo")
async def upload_organization_logo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload organization logo."""
    if not current_user.organization_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not associated with an organization"
        )

    # Check permissions
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only superusers can update organization logo"
        )

    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "image/gif", "image/svg+xml"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type"
        )

    # Create upload directory
    upload_dir = os.path.join(app_settings.UPLOAD_DIR, "logos")
    os.makedirs(upload_dir, exist_ok=True)

    # Save file
    file_extension = file.filename.split(".")[-1]
    file_path = os.path.join(upload_dir, f"org_{current_user.organization_id}.{file_extension}")

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Update organization logo URL
    result = await db.execute(
        select(Organization).where(Organization.id == current_user.organization_id)
    )
    org = result.scalar_one()
    org.logo_url = f"/uploads/logos/org_{current_user.organization_id}.{file_extension}"
    await db.commit()

    return {"logo_url": org.logo_url}


@router.get("/organization")
async def get_organization_settings(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get organization settings."""
    if not current_user.organization_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User is not associated with an organization"
        )

    result = await db.execute(
        select(Organization).where(Organization.id == current_user.organization_id)
    )
    org = result.scalar_one_or_none()

    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )

    return {
        "id": org.id,
        "name": org.name,
        "logo_url": org.logo_url,
        "settings": org.settings,
    }
