from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.aruba import ArubaToken, ArubaCustomer
from app.models.organization import Site

router = APIRouter()


@router.get("/api-health")
async def get_api_health(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get API health and token status."""
    # Get all Aruba tokens
    result = await db.execute(
        select(ArubaToken, ArubaCustomer)
        .join(ArubaCustomer, ArubaToken.customer_id == ArubaCustomer.id)
        .order_by(ArubaToken.created_at.desc())
    )

    token_status = []
    for token, customer in result:
        token_status.append({
            "customer_id": customer.customer_id,
            "customer_name": customer.customer_name,
            "expires_at": token.expires_at,
            "time_until_expiry": token.time_until_expiry,
            "is_expired": token.is_expired,
        })

    return {"token_status": token_status}


@router.get("/audit-logs")
async def get_audit_logs(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get change tracking and audit logs."""
    # This would integrate with actual audit log system
    # For now, return placeholder
    return {
        "logs": [
            {
                "timestamp": datetime.utcnow(),
                "user": current_user.username,
                "action": "login",
                "resource": "system",
                "details": "User logged in successfully"
            }
        ]
    }


@router.get("/license-compliance")
async def get_license_compliance(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get license and subscription compliance status."""
    # This would fetch license info from Aruba Central
    return {
        "licenses": [],
        "compliance_status": "compliant"
    }


@router.get("/remediation-suggestions")
async def get_remediation_suggestions(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get automated remediation suggestions."""
    suggestions = []

    # Check for expiring tokens
    result = await db.execute(
        select(ArubaToken, ArubaCustomer)
        .join(ArubaCustomer, ArubaToken.customer_id == ArubaCustomer.id)
    )

    for token, customer in result:
        if token.time_until_expiry < 3600:  # Less than 1 hour
            suggestions.append({
                "severity": "high",
                "category": "authentication",
                "issue": f"API token for {customer.customer_name} expiring soon",
                "suggestion": "Refresh the API token to maintain connectivity",
                "action": "refresh_token",
                "customer_id": customer.customer_id,
            })

    return {"suggestions": suggestions}
