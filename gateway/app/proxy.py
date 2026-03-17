# app/proxy.py
import asyncio
import httpx
from fastapi import Response
from app.config import SERVICES  # dict with service_name -> base URL

async def forward_request(
    service_name: str,
    path: str,
    method: str,
    data=None,
    headers=None,
    params=None,
    retries: int = 5,
    timeout: int = 30
):
    """
    Forward an HTTP request to the given microservice.
    Retries a few times if the service is not ready.
    """
    base_url = SERVICES.get(service_name)

    if not base_url:
        return Response(
            content=f"Service {service_name} not found",
            status_code=500
        )

    url = f"{base_url}/{path}"

    for attempt in range(1, retries + 1):
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.request(
                    method=method,
                    url=url,
                    content=data,
                    headers=headers,
                    params=params
                )

                # Convert httpx response to FastAPI Response
                return Response(
                    content=resp.content,
                    status_code=resp.status_code,
                    headers=dict(resp.headers)
                )

        except httpx.ConnectError:
            if attempt == retries:
                return Response(
                    content=f"Cannot connect to {service_name} at {base_url}",
                    status_code=502
                )
            # wait before retrying
            await asyncio.sleep(2)