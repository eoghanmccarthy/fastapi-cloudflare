# services/health_service.py
from typing import Dict
from ..clients.d1_client import SimpleD1Client
from ..clients.r2_client import SimpleR2Client


class HealthService:
    """Simple health check service"""

    def __init__(self, d1_client: SimpleD1Client, r2_client: SimpleR2Client):
        self.d1 = d1_client
        self.r2 = r2_client

    async def check_health(self) -> Dict[str, str]:
        # Test D1 connection
        await self.d1.test_connection()

        # Test R2 connection
        await self.r2.test_connection()

        return {
            "status": "healthy",
            "database": "connected",
            "storage": "connected"
        }