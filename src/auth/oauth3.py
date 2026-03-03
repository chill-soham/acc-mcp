# src/auth/oauth3.py
import base64
from typing import Dict, Optional
from urllib.parse import urlencode
import requests

# APS Authentication v2 endpoints:
# https://developer.api.autodesk.com/authentication/v2/authorize
# https://developer.api.autodesk.com/authentication/v2/token
# (See APS v1->v2 migration notes.) [1](https://aps.autodesk.com/blog/migration-guide-oauth2-v1-v2)[2](http://aps.autodesk.com/en/docs/oauth/v2/tutorials/get-3-legged-token-pkce/)

AUTH_BASE = "https://developer.api.autodesk.com/authentication/v2"
AUTHORIZE_URL = f"{AUTH_BASE}/authorize"
TOKEN_URL = f"{AUTH_BASE}/token"


def build_authorize_url(client_id: str, redirect_uri: str, scope: str, state: str) -> str:
    """
    Build the 3-legged authorize URL (authorization code grant).
    """
    params = {
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": scope,        # space-separated scopes
        "state": state,
        "prompt": "login",
    }
    return f"{AUTHORIZE_URL}?{urlencode(params)}"


def exchange_code_for_token(
    client_id: str,
    client_secret: str,
    code: str,
    redirect_uri: str,
    timeout: int = 15,
) -> Dict:
    """
    Exchange authorization code for access_token + refresh_token.
    Uses Basic auth header as required by Authentication v2 token endpoint. [1](https://aps.autodesk.com/blog/migration-guide-oauth2-v1-v2)
    """
    auth_raw = f"{client_id}:{client_secret}"
    auth_b64 = base64.b64encode(auth_raw.encode("utf-8")).decode("utf-8")

    headers = {
        "Authorization": f"Basic {auth_b64}",
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
    }
    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_uri,
    }

    resp = requests.post(TOKEN_URL, headers=headers, data=data, timeout=timeout)
    if resp.status_code >= 400:
        raise requests.HTTPError(f"{resp.status_code} {resp.reason}: {resp.text}", response=resp)

    return resp.json()


def refresh_access_token(
    client_id: str,
    client_secret: str,
    refresh_token: str,
    scope: Optional[str] = None,
    timeout: int = 15,
) -> Dict:
    """
    Refresh access_token using refresh_token.
    """
    auth_raw = f"{client_id}:{client_secret}"
    auth_b64 = base64.b64encode(auth_raw.encode("utf-8")).decode("utf-8")

    headers = {
        "Authorization": f"Basic {auth_b64}",
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
    }
    data = {"grant_type": "refresh_token", "refresh_token": refresh_token}
    if scope:
        data["scope"] = scope

    resp = requests.post(TOKEN_URL, headers=headers, data=data, timeout=timeout)
    if resp.status_code >= 400:
        raise requests.HTTPError(f"{resp.status_code} {resp.reason}: {resp.text}", response=resp)

    return resp.json()