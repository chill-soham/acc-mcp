# src/auth/token_manager.py
import json
import os
import secrets
import time
from typing import Dict, Optional

from src.auth.oauth3 import build_authorize_url, exchange_code_for_token, refresh_access_token


class TokenManager:
    """
    3-legged token manager:
    - /auth/login -> authorize URL
    - /auth/callback -> exchange code for token and store refresh_token
    - get_access_token() -> returns cached access token or refreshes using refresh_token
    """

    def __init__(self, client_id: str, client_secret: str, scopes: str, callback_url: str, cache_path: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.scopes = scopes
        self.callback_url = callback_url
        self.cache_path = cache_path

        os.makedirs(os.path.dirname(cache_path) or ".", exist_ok=True)

    def get_authorize_url(self) -> str:
        state = secrets.token_urlsafe(16)
        return build_authorize_url(self.client_id, self.callback_url, self.scopes, state)

    def exchange_and_store(self, code: str) -> Dict:
        token = exchange_code_for_token(
            client_id=self.client_id,
            client_secret=self.client_secret,
            code=code,
            redirect_uri=self.callback_url,
        )
        now = int(time.time())
        token["expires_at"] = now + int(token.get("expires_in", 0)) - 30  # safety
        self._write_cache(token)
        return token

    def get_access_token(self) -> str:
        cached = self._read_cache()
        if not cached:
            raise RuntimeError("No cached user token found. Visit /auth/login first.")

        now = int(time.time())
        if cached.get("access_token") and now < int(cached.get("expires_at", 0)):
            return cached["access_token"]

        refresh_tok = cached.get("refresh_token")
        if not refresh_tok:
            raise RuntimeError("Missing refresh_token in cache. Re-run /auth/login.")

        new_token = refresh_access_token(
            client_id=self.client_id,
            client_secret=self.client_secret,
            refresh_token=refresh_tok,
            scope=self.scopes,
        )
        # keep old refresh if API doesn't return a new one
        new_token["refresh_token"] = new_token.get("refresh_token", refresh_tok)
        new_token["expires_at"] = now + int(new_token.get("expires_in", 0)) - 30
        self._write_cache(new_token)
        return new_token["access_token"]

    def _read_cache(self) -> Optional[Dict]:
        if not os.path.exists(self.cache_path):
            return None
        with open(self.cache_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write_cache(self, token: Dict) -> None:
        with open(self.cache_path, "w", encoding="utf-8") as f:
            json.dump(token, f, indent=2)