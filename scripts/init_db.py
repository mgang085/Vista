#!/usr/bin/env python3
"""
Script to initialize the database with default data
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.database import AsyncSessionLocal, init_db
from app.models.user import User, Role, Permission
from app.models.organization import Organization
from app.core.security import get_password_hash


async def create_default_permissions():
    """Create default permissions."""
    async with AsyncSessionLocal() as db:
        permissions = [
            Permission(name="view_dashboard", description="View dashboard"),
            Permission(name="view_devices", description="View devices"),
            Permission(name="manage_devices", description="Manage devices"),
            Permission(name="view_firmware", description="View firmware compliance"),
            Permission(name="manage_firmware", description="Manage firmware compliance"),
            Permission(name="view_reports", description="View reports"),
            Permission(name="create_reports", description="Create reports"),
            Permission(name="view_insights", description="View operational insights"),
            Permission(name="manage_conference", description="Manage conference tool"),
            Permission(name="manage_users", description="Manage users"),
            Permission(name="manage_settings", description="Manage settings"),
        ]

        for perm in permissions:
            db.add(perm)

        await db.commit()
        print("✓ Created default permissions")


async def create_default_roles():
    """Create default roles."""
    async with AsyncSessionLocal() as db:
        # Admin role
        admin_role = Role(
            name="Admin",
            description="Full system access"
        )
        db.add(admin_role)

        # Operator role
        operator_role = Role(
            name="Operator",
            description="Day-to-day operations"
        )
        db.add(operator_role)

        # Viewer role
        viewer_role = Role(
            name="Viewer",
            description="Read-only access"
        )
        db.add(viewer_role)

        await db.commit()
        print("✓ Created default roles")


async def create_default_admin():
    """Create default admin user."""
    async with AsyncSessionLocal() as db:
        # Check if admin exists
        from sqlalchemy import select
        result = await db.execute(select(User).where(User.username == "admin"))
        if result.scalar_one_or_none():
            print("ℹ Admin user already exists")
            return

        admin = User(
            username="admin",
            email="admin@example.com",
            hashed_password=get_password_hash("admin123"),
            full_name="System Administrator",
            is_superuser=True,
            is_active=True,
            is_verified=True,
            auth_method="local",
        )
        db.add(admin)
        await db.commit()

        print("✓ Created default admin user")
        print("  Username: admin")
        print("  Password: admin123")
        print("  ⚠ CHANGE THIS PASSWORD IMMEDIATELY!")


async def create_default_organization():
    """Create default organization."""
    async with AsyncSessionLocal() as db:
        org = Organization(
            name="Default Organization",
            is_active=True,
        )
        db.add(org)
        await db.commit()
        print("✓ Created default organization")


async def main():
    print("Initializing database...")

    # Create tables
    await init_db()
    print("✓ Created database tables")

    # Create default data
    await create_default_permissions()
    await create_default_roles()
    await create_default_organization()
    await create_default_admin()

    print("\n✓ Database initialization complete!")
    print("\nYou can now access the application at http://localhost")
    print("Login with username 'admin' and password 'admin123'\n")


if __name__ == "__main__":
    asyncio.run(main())
