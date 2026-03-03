from typing import Any, Dict, Optional
import requests
from src.auth.token_manager import TokenManager


class ACCClient:
    def __init__(self, token_manager: TokenManager, base_url: Optional[str] = None, region: str = "US"):
        self.token_manager = token_manager
        self.base_url = base_url.rstrip("/") if base_url else "https://developer.api.autodesk.com"
        self.region = region

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.token_manager.get_access_token()}",
            "Accept": "application/json",
            "x-ads-region": self.region,
        }

    # --------------------------------------------------
    # ACC Issues (3-legged required)
    # --------------------------------------------------
    def get_issues(
        self,
        project_id: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        url = f"{self.base_url}/construction/issues/v1/projects/{project_id}/issues"
        response = requests.get(url, headers=self._headers(), params=params or {}, timeout=30)

        if response.status_code >= 400:
            raise requests.HTTPError(
                f"{response.status_code} {response.reason}: {response.text}",
                response=response,
            )

        return response.json()