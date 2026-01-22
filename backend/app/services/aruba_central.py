import httpx
from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta
from app.core.config import settings
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.aruba import ArubaToken, ArubaCustomer


class ArubaCentralAPI:
    """Service for interacting with Aruba Central API."""

    def __init__(self, base_url: str = None):
        self.base_url = base_url or settings.ARUBA_CENTRAL_BASE_URL
        self.client_id = settings.ARUBA_CLIENT_ID
        self.client_secret = settings.ARUBA_CLIENT_SECRET

    async def get_access_token(self, db: AsyncSession, customer_id: str) -> str:
        """Get or refresh access token for a customer."""
        result = await db.execute(
            select(ArubaToken)
            .join(ArubaCustomer)
            .where(ArubaCustomer.customer_id == customer_id)
            .order_by(ArubaToken.created_at.desc())
        )
        token = result.scalar_one_or_none()

        if token and not token.is_expired:
            return token.access_token

        # Refresh token or get new one
        return await self.refresh_token(db, customer_id, token)

    async def refresh_token(
        self, db: AsyncSession, customer_id: str, token: Optional[ArubaToken] = None
    ) -> str:
        """Refresh or obtain new access token."""
        async with httpx.AsyncClient() as client:
            data = {
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "grant_type": "client_credentials",
            }

            if token and token.refresh_token:
                data["grant_type"] = "refresh_token"
                data["refresh_token"] = token.refresh_token

            response = await client.post(
                f"{self.base_url}/oauth2/token",
                data=data,
            )
            response.raise_for_status()
            token_data = response.json()

            # Save new token
            result = await db.execute(
                select(ArubaCustomer).where(ArubaCustomer.customer_id == customer_id)
            )
            customer = result.scalar_one()

            new_token = ArubaToken(
                customer_id=customer.id,
                access_token=token_data["access_token"],
                refresh_token=token_data.get("refresh_token"),
                token_type=token_data.get("token_type", "Bearer"),
                expires_at=datetime.utcnow() + timedelta(seconds=token_data["expires_in"]),
            )
            db.add(new_token)
            await db.commit()

            return new_token.access_token

    async def _make_request(
        self,
        method: str,
        endpoint: str,
        db: AsyncSession,
        customer_id: str,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        """Make authenticated request to Aruba Central API."""
        access_token = await self.get_access_token(db, customer_id)

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=method,
                url=f"{self.base_url}{endpoint}",
                headers=headers,
                params=params,
                json=data,
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    # Device Management APIs

    async def get_devices(
        self, db: AsyncSession, customer_id: str, device_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get all devices or filter by type."""
        endpoint = "/monitoring/v1/devices"
        params = {}
        if device_type:
            params["device_type"] = device_type

        result = await self._make_request("GET", endpoint, db, customer_id, params=params)
        return result.get("devices", [])

    async def get_device_details(
        self, db: AsyncSession, customer_id: str, serial: str
    ) -> Dict[str, Any]:
        """Get detailed information about a specific device."""
        endpoint = f"/monitoring/v1/devices/{serial}"
        return await self._make_request("GET", endpoint, db, customer_id)

    async def get_switches(
        self, db: AsyncSession, customer_id: str
    ) -> List[Dict[str, Any]]:
        """Get all switches."""
        endpoint = "/monitoring/v1/switches"
        result = await self._make_request("GET", endpoint, db, customer_id)
        return result.get("switches", [])

    async def get_access_points(
        self, db: AsyncSession, customer_id: str
    ) -> List[Dict[str, Any]]:
        """Get all access points."""
        endpoint = "/monitoring/v1/aps"
        result = await self._make_request("GET", endpoint, db, customer_id)
        return result.get("aps", [])

    async def get_gateways(
        self, db: AsyncSession, customer_id: str
    ) -> List[Dict[str, Any]]:
        """Get all gateways."""
        endpoint = "/monitoring/v1/gateways"
        result = await self._make_request("GET", endpoint, db, customer_id)
        return result.get("gateways", [])

    # Inventory APIs

    async def get_inventory(
        self, db: AsyncSession, customer_id: str
    ) -> List[Dict[str, Any]]:
        """Get device inventory."""
        endpoint = "/platform/device_inventory/v1/devices"
        result = await self._make_request("GET", endpoint, db, customer_id)
        return result.get("devices", [])

    # Firmware APIs

    async def get_firmware_versions(
        self, db: AsyncSession, customer_id: str, device_type: str
    ) -> List[Dict[str, Any]]:
        """Get available firmware versions for device type."""
        endpoint = f"/firmware/v1/versions/{device_type}"
        result = await self._make_request("GET", endpoint, db, customer_id)
        return result.get("versions", [])

    async def get_device_firmware(
        self, db: AsyncSession, customer_id: str, serial: str
    ) -> Dict[str, Any]:
        """Get firmware information for a specific device."""
        endpoint = f"/firmware/v1/status/{serial}"
        return await self._make_request("GET", endpoint, db, customer_id)

    # Client APIs

    async def get_clients(
        self, db: AsyncSession, customer_id: str, **filters
    ) -> List[Dict[str, Any]]:
        """Get wireless clients."""
        endpoint = "/monitoring/v1/clients/wireless"
        result = await self._make_request("GET", endpoint, db, customer_id, params=filters)
        return result.get("clients", [])

    async def get_wired_clients(
        self, db: AsyncSession, customer_id: str, **filters
    ) -> List[Dict[str, Any]]:
        """Get wired clients."""
        endpoint = "/monitoring/v1/clients/wired"
        result = await self._make_request("GET", endpoint, db, customer_id, params=filters)
        return result.get("clients", [])

    # Application Visibility APIs

    async def get_top_applications(
        self, db: AsyncSession, customer_id: str, count: int = 10
    ) -> List[Dict[str, Any]]:
        """Get top applications by usage."""
        endpoint = "/monitoring/v1/applications/top"
        params = {"count": count}
        result = await self._make_request("GET", endpoint, db, customer_id, params=params)
        return result.get("applications", [])

    # Site APIs

    async def get_sites(
        self, db: AsyncSession, customer_id: str
    ) -> List[Dict[str, Any]]:
        """Get all sites."""
        endpoint = "/central/v2/sites"
        result = await self._make_request("GET", endpoint, db, customer_id)
        return result.get("sites", [])

    # Group APIs

    async def get_groups(
        self, db: AsyncSession, customer_id: str
    ) -> List[Dict[str, Any]]:
        """Get all groups."""
        endpoint = "/configuration/v1/groups"
        result = await self._make_request("GET", endpoint, db, customer_id)
        return result.get("groups", [])

    # WLAN/SSID APIs

    async def create_wlan(
        self, db: AsyncSession, customer_id: str, group_name: str, wlan_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create a new WLAN/SSID."""
        endpoint = f"/configuration/v1/wlan/{group_name}"
        return await self._make_request("POST", endpoint, db, customer_id, data=wlan_config)

    async def delete_wlan(
        self, db: AsyncSession, customer_id: str, group_name: str, ssid_name: str
    ) -> Dict[str, Any]:
        """Delete a WLAN/SSID."""
        endpoint = f"/configuration/v1/wlan/{group_name}/{ssid_name}"
        return await self._make_request("DELETE", endpoint, db, customer_id)

    async def get_wlans(
        self, db: AsyncSession, customer_id: str, group_name: str
    ) -> List[Dict[str, Any]]:
        """Get all WLANs for a group."""
        endpoint = f"/configuration/v1/wlan/{group_name}"
        result = await self._make_request("GET", endpoint, db, customer_id)
        return result.get("wlans", [])

    # Configuration APIs

    async def get_device_configuration(
        self, db: AsyncSession, customer_id: str, serial: str
    ) -> Dict[str, Any]:
        """Get device configuration."""
        endpoint = f"/configuration/v1/devices/{serial}/configuration"
        return await self._make_request("GET", endpoint, db, customer_id)

    # Audit and Logs

    async def get_audit_logs(
        self, db: AsyncSession, customer_id: str, **filters
    ) -> List[Dict[str, Any]]:
        """Get audit logs."""
        endpoint = "/platform/auditlogs/v1/logs"
        result = await self._make_request("GET", endpoint, db, customer_id, params=filters)
        return result.get("logs", [])

    # License APIs

    async def get_licenses(
        self, db: AsyncSession, customer_id: str
    ) -> List[Dict[str, Any]]:
        """Get license information."""
        endpoint = "/platform/licensing/v1/licenses"
        result = await self._make_request("GET", endpoint, db, customer_id)
        return result.get("licenses", [])
