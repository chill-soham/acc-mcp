import base64
from typing import Dict
import requests

# APS/Autodesk OAuth v2 token endpoint
AUTH_URL = "https://developer.api.autodesk.com/authentication/v2/token"

def request_token(client_id: str, client_secret: str, scope: str, timeout: int = 10) -> Dict:
    """Request a two-legged OAuth token using APS OAuth v2."""
    if not client_id or not client_secret:
        raise ValueError("client_id and client_secret must be provided")

    auth_raw = f"{client_id}:{client_secret}"
    auth_b64 = base64.b64encode(auth_raw.encode("utf-8")).decode("utf-8")

    headers = {
        "Authorization": f"Basic {auth_b64}",
        "Content-Type": "application/x-www-form-urlencoded",
    }

    data = {
        "grant_type": "client_credentials",
        "scope": scope,
    }

    resp = requests.post(AUTH_URL, headers=headers, data=data, timeout=timeout)
    resp.raise_for_status()
    return resp.json()