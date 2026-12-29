from utcp.utcp_client import UtcpClient

from app.services.cache_service import (
    ResilientUtcpClient,
)


async def create_utcp_client() -> ResilientUtcpClient:
    raw_client = await UtcpClient.create(
        config={
            "manual_call_templates": [
                {
                    "name": "travel_tools",
                    "call_template_type": "http",
                    "url": "http://127.0.0.1:8000/utcp",
                    "http_method": "GET",
                }
            ]
        }
    )

    return ResilientUtcpClient(raw_client)