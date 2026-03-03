import os
import json
from datetime import datetime
from typing import Any, Dict, Optional

from src.config import cfg
from src.auth.token_manager import TokenManager
from src.acc.client import ACCClient


def _client() -> ACCClient:
    tm = TokenManager(
        client_id=cfg.ACC_CLIENT_ID,
        client_secret=cfg.ACC_CLIENT_SECRET,
        scopes=cfg.ACC_SCOPES,
        callback_url=cfg.APS_CALLBACK_URL,
        cache_path=cfg.USER_TOKEN_CACHE_FILE,
    )

    return ACCClient(
        token_manager=tm,
        base_url=cfg.ACC_BASE_URL,
        region=getattr(cfg, "ACC_REGION", "US"),
    )


def _save_to_cache(project_id: str, data: Dict) -> str:
    os.makedirs("data/cache", exist_ok=True)

    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%S")
    file_path = f"data/cache/issues_{project_id}_{timestamp}.json"

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return file_path


# -----------------------------
# MCP TOOL
# -----------------------------
def fetch_all_issues(
    project_id: str,
    limit: int = 100,
    offset: int = 0,
) -> Any:
    """
    Fetch issues from ACC and store response in data/cache
    """

    client = _client()

    params: Dict[str, Any] = {
        "limit": max(1, min(limit, 100)),
        "offset": max(0, offset),
    }

    response = client.get_issues(project_id, params=params)

    cache_path = _save_to_cache(project_id, response)

    return {
        "message": "Issues fetched successfully",
        "cache_file": cache_path,
        "api_response": response,
    }
    
def list_issues_page(
    project_id: str,
    limit: int = 100,
    offset: int = 0,
):
    """
    Fetch a single page of issues and store in cache
    """
    client = _client()

    params = {
        "limit": max(1, min(limit, 100)),
        "offset": max(0, offset),
    }

    response = client.get_issues(project_id, params=params)

    cache_path = _save_to_cache(project_id, response)

    return {
        "message": "Issues page fetched successfully",
        "cache_file": cache_path,
        "api_response": response,
    }