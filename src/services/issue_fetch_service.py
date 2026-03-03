# src/services/issue_fetch_service.py
import time
import json
import os
import random
import logging
import requests
from datetime import datetime, date
from typing import Dict, List, Optional, Any

from src.config import cfg

logger = logging.getLogger(__name__)


class IssueFetchService:
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = cfg.ACC_BASE_URL.rstrip("/")
        self.region = getattr(cfg, "ACC_REGION", "US")

        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "x-ads-region": self.region,  # required [2](https://deepwiki.com/autodesk-platform-services/llmstxt/3.5-construction.issues-api)
            "Accept": "application/json",
        }

        self.cache_enabled = getattr(cfg, "ISSUE_CACHE_ENABLED", True)
        self.cache_dir = getattr(cfg, "ISSUE_CACHE_DIR", "data/cache")

    def _parse_date(self, value: Optional[str]) -> Optional[date]:
        if not value:
            return None
        try:
            return datetime.strptime(value[:10], "%Y-%m-%d").date()
        except Exception:
            return None

    def _get_with_retry(self, url: str, params: dict = None, max_retries: int = 4) -> Dict[str, Any]:
        base_delay = 1.0

        for attempt in range(max_retries):
            try:
                resp = requests.get(url, headers=self.headers, params=params, timeout=30)

                if resp.status_code in (429, 500, 502, 503, 504):
                    retry_after = resp.headers.get("Retry-After")
                    raise requests.HTTPError(
                        f"Retryable status={resp.status_code}, retry_after={retry_after}",
                        response=resp,
                    )

                resp.raise_for_status()
                return resp.json()

            except (requests.HTTPError, requests.RequestException) as e:
                if attempt == max_retries - 1:
                    logger.exception("Max retries reached for %s params=%s", url, params)
                    raise

                delay = base_delay * (2 ** attempt)
                if isinstance(e, requests.HTTPError) and e.response is not None and e.response.status_code == 429:
                    ra = e.response.headers.get("Retry-After")
                    if ra:
                        try:
                            delay = max(delay, float(ra))
                        except ValueError:
                            pass

                delay = delay + random.uniform(0, 0.25)
                logger.warning("Retry %s/%s after %.2fs url=%s", attempt + 1, max_retries, delay, url)
                time.sleep(delay)

        return {}

    def _cache_issues(self, project_id: str, raw: List[Dict], mapped: List[Dict]) -> str:
        os.makedirs(self.cache_dir, exist_ok=True)
        ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        path = os.path.join(self.cache_dir, f"issues_{project_id}_{ts}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"count": len(raw), "items": raw, "mapped": mapped}, f, indent=2)
        logger.info("Issues cached locally at: %s", path)
        return path

    def fetch_all_issues(
        self,
        project_id: str,
        filters: Optional[Dict] = None,
        page_size: int = 100,
        fields: Optional[List[str]] = None,
        sortBy: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        logger.info("Fetching issues for project: %s", project_id)

        # Base URI format for Issues API [4](https://get-started.aps.autodesk.com/tutorials/acc-issues/data/)
        issues_url = f"{self.base_url}/construction/issues/v1/projects/{project_id}/issues"

        all_issues: List[Dict] = []
        offset = 0
        total_calls = 0
        start_time = time.time()

        page_size = max(1, min(page_size, 100))

        while True:
            params: Dict[str, Any] = {"limit": page_size, "offset": offset}

            if filters:
                # If already a JSON string, keep it; else JSON encode
                params["filters"] = filters if isinstance(filters, str) else json.dumps(filters)

            if fields:
                params["fields"] = fields
            if sortBy:
                params["sortBy"] = sortBy

            data = self._get_with_retry(issues_url, params=params)
            total_calls += 1

            results = data.get("results", data.get("items", []))
            if not results:
                break

            all_issues.extend(results)
            logger.info("Fetched %s issues (offset=%s)", len(results), offset)

            if len(results) < page_size:
                break

            offset += page_size

        duration = round(time.time() - start_time, 2)
        mapped = [self.map_to_ml_schema(issue) for issue in all_issues]

        cache_path = None
        if self.cache_enabled:
            cache_path = self._cache_issues(project_id, all_issues, mapped)

        return {
            "project_id": project_id,
            "total_issues": len(all_issues),
            "api_calls": total_calls,
            "duration_seconds": duration,
            "cache_path": cache_path,
            "issues_raw": all_issues,
            "issues_mapped": mapped,
        }

    def map_to_ml_schema(self, issue: Dict) -> Dict:
        today = datetime.utcnow().date()

        due_date = self._parse_date(issue.get("dueDate"))
        if due_date:
            days_to_due = (due_date - today).days
            is_overdue = 1 if days_to_due < 0 else 0
            due_present = 1
        else:
            days_to_due = 0
            is_overdue = 0
            due_present = 0

        start_date = self._parse_date(issue.get("startDate"))
        days_since_start = (today - start_date).days if start_date else 0

        return {
            "issue_id": issue.get("id"),
            "title": issue.get("title", ""),
            "description": issue.get("description", ""),
            "locationDetails": issue.get("locationDetails", ""),
            "status": issue.get("status", "MISSING"),
            "assignedTo": issue.get("assignedTo", "MISSING"),
            "assignedToType": issue.get("assignedToType", "MISSING"),
            "watchers_count": len(issue.get("watchers", []) or []),
            "commentCount": issue.get("commentCount", 0),
            "attachmentCount": issue.get("attachmentCount", 0),
            "due_present": due_present,
            "days_to_due": days_to_due,
            "is_overdue": is_overdue,
            "days_since_start": days_since_start,
        }