# app/main.py
from typing import Optional
import os
import asyncio
from fastapi import FastAPI, Depends, Request, Response
from fastapi.security import OAuth2PasswordBearer
import httpx

from app.jwt_verify import verify_jwt

app = FastAPI(title="API Gateway")

# -----------------------------
# Service URLs (from environment variables)
# -----------------------------
SERVICE_URLS = {
    "auth_service": os.getenv("AUTH_SERVICE_URL", "http://auth-service:8001"),
    "user_service": os.getenv("USER_SERVICE_URL", "http://user-service:8002"),
    "url_service": os.getenv("URL_SERVICE_URL", "http://url-service:8003"),
    "analytics_service": os.getenv("ANALYTICS_SERVICE_URL", "http://analytics-service:8004")
}

# OAuth2 token URL (points to auth-service)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{SERVICE_URLS['auth_service']}/login")


# -----------------------------
# Helper Function: Prepare Request
# -----------------------------
async def prepare_request(request: Request):
    body = await request.body()

    excluded_headers = {
        "host",
        "content-length",
        "transfer-encoding",
        "connection"
    }

    headers = {
        k: v
        for k, v in request.headers.items()
        if k.lower() not in excluded_headers
    }

    params = dict(request.query_params)
    return body, headers, params


# -----------------------------
# JWT Dependency
# -----------------------------
def get_current_user(service_name: str, required_role: Optional[str] = None):
    async def dependency(token: str = Depends(oauth2_scheme)):
        return verify_jwt(token, service_name, required_role)
    return dependency


# -----------------------------
# Forward Request to Microservice with Retry
# -----------------------------
async def forward_request(service_name: str, path: str, method="GET", data=None, headers=None, params=None):
    url = f"{SERVICE_URLS[service_name]}/{path}"

    for _ in range(5):  # retry up to 5 times
        try:
            async with httpx.AsyncClient() as client:
                response = await client.request(
                    method=method,
                    url=url,
                    content=data,
                    headers=headers,
                    params=params
                )
                return response.json()
        except httpx.ConnectError:
            await asyncio.sleep(2)  # wait 2 seconds and retry
    raise Exception(f"Failed to connect to {service_name} after retries")


# -----------------------------
# AUTH SERVICE (PUBLIC)
# -----------------------------
@app.api_route(
    "/auth_service/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"]
)
async def auth_service_proxy(request: Request, path: str):
    body, headers, params = await prepare_request(request)
    return await forward_request(
        "auth_service",
        path,
        method=request.method,
        data=body,
        headers=headers,
        params=params
    )


# -----------------------------
# USER SERVICE (PROTECTED)
# -----------------------------
@app.api_route(
    "/user_service/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"]
)
async def user_service_proxy(
    request: Request,
    path: str,
    user=Depends(get_current_user("user_service"))
):
    body, headers, params = await prepare_request(request)

    # Inject user info into headers
    headers.update({
        "X-User-Id": user["sub"],
        "X-User-Role": user["role"]
    })

    return await forward_request(
        "user_service",
        path,
        method=request.method,
        data=body,
        headers=headers,
        params=params
    )
    
# -----------------------------
# URL SERVICE (PROTECTED)
# -----------------------------
@app.api_route(
    "/url_service/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"]
)
async def url_service_proxy(
    request: Request,
    path: str,
    user=Depends(get_current_user("url_service"))
):
    body, headers, params = await prepare_request(request)

    # Inject user info into headers
    headers.update({
        "X-User-Id": user["sub"],
        "X-User-Role": user["role"]
    })

    return await forward_request(
        "url_service",
        path,
        method=request.method,
        data=body,
        headers=headers,
        params=params
    )
    
# -----------------------------
# USER-FACING REDIRECT: /r/{short_code}
# -----------------------------
@app.get("/r/{short_code}")
async def redirect_short_url(short_code: str):
    # Forward to URL service internal endpoint that handles redirects
    path = f"r/{short_code}"  # internal path in url_service
    try:
        async with httpx.AsyncClient() as client:
            # call URL service redirect endpoint
            resp = await client.get(f"{SERVICE_URLS['url_service']}/{path}", follow_redirects=False)
            return Response(
                content=resp.content,
                status_code=resp.status_code,
                headers=resp.headers
            )
    except httpx.ConnectError:
        return {"error": "URL service unreachable"}