# app/config.py
import os

SERVICES = {
    "auth_service": os.getenv("AUTH_SERVICE_URL", "http://auth-service:8001"),
    "user_service": os.getenv("USER_SERVICE_URL", "http://user-service:8002"),
    "url_service": os.getenv("URL_SERVICE_URL", "http://url-service:8003"),
    "analytics_service": os.getenv("ANALYTICS_SERVICE_URL", "http://analytics-service:8004")
}
PUBLIC_KEY_PATH = "../keys/public_key.pem"