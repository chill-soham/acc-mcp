# src/config.py
import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


@dataclass
class Config:
    # APS / ACC app credentials
    ACC_CLIENT_ID: str = os.getenv("ACC_CLIENT_ID", "")
    ACC_CLIENT_SECRET: str = os.getenv("ACC_CLIENT_SECRET", "")
    ACC_BASE_URL: str = os.getenv("ACC_BASE_URL", "https://developer.api.autodesk.com")

    # OAuth callback URL (must match APS app settings)
    APS_CALLBACK_URL: str = os.getenv("APS_CALLBACK_URL", "http://localhost:8000/auth/callback")

    # Scopes for 3-legged auth
    ACC_SCOPES: str = os.getenv("ACC_SCOPES", "data:read account:read")

    # Region header used by Issues API
    ACC_REGION: str = os.getenv("ACC_REGION", "US")

    # Issue caching
    ISSUE_CACHE_ENABLED: bool = os.getenv("ISSUE_CACHE_ENABLED", "true").lower() == "true"
    ISSUE_CACHE_DIR: str = os.getenv("ISSUE_CACHE_DIR", "data/cache")

    # 3-legged user token cache file
    USER_TOKEN_CACHE_FILE: str = os.getenv("USER_TOKEN_CACHE_FILE", ".cache/user_token.json")


cfg = Config()