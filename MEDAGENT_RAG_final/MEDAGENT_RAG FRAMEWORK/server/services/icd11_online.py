"""Live ICD-11 MMS lookup clients.

Two sources, tried in order:
  1. WHO ICD-11 API (official, needs free client id/secret: https://icd.who.int/icdapi)
  2. NLM Clinical Tables ICD-11 search (no key needed)

Both are best-effort: any network/parse failure returns [] so the caller falls back to the
local curated list. Results are cached on disk so repeated diagnoses are instant/offline.
"""
import json
import logging
import os
import re
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from server.config import settings

logger = logging.getLogger("medagent.icd11_online")

_CACHE_PATH = Path(__file__).resolve().parent.parent / "data" / "icd11" / ".online_cache.json"
_TAG_RE = re.compile(r"<[^>]+>")


def online_enabled() -> bool:
    mode = settings.ICD_ONLINE_LOOKUP
    if mode in ("false", "0", "no", "off"):
        return False
    if mode in ("true", "1", "yes", "on"):
        return True
    return os.getenv("OFFLINE_MODE", "false").lower() != "true"


class OnlineICD11Client:
    def __init__(self, cache_path: Optional[Path] = None):
        self.cache_path = Path(cache_path) if cache_path else _CACHE_PATH
        self._cache: Dict[str, Any] = {}
        self._lock = threading.Lock()
        self._token: Optional[str] = None
        self._token_expiry = 0.0
        self._down_until = 0.0  # circuit breaker so an unreachable network costs one timeout, not one per query
        self._load_cache()

    # ------------------------------------------------------------------ cache
    def _load_cache(self):
        try:
            if self.cache_path.exists():
                self._cache = json.loads(self.cache_path.read_text(encoding="utf-8"))
        except Exception:  # pragma: no cover
            self._cache = {}

    def _save_cache(self):
        try:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self.cache_path.write_text(json.dumps(self._cache, indent=0), encoding="utf-8")
        except Exception:  # read-only deployments are fine
            pass

    # ---------------------------------------------------------------- sources
    def _who_token(self) -> Optional[str]:
        if not (settings.WHO_ICD_CLIENT_ID and settings.WHO_ICD_CLIENT_SECRET):
            return None
        if self._token and time.time() < self._token_expiry - 60:
            return self._token
        res = requests.post(
            "https://icdaccessmanagement.who.int/connect/token",
            data={
                "client_id": settings.WHO_ICD_CLIENT_ID,
                "client_secret": settings.WHO_ICD_CLIENT_SECRET,
                "scope": "icdapi_access",
                "grant_type": "client_credentials",
            },
            timeout=settings.ICD_ONLINE_TIMEOUT,
        )
        res.raise_for_status()
        body = res.json()
        self._token = body["access_token"]
        self._token_expiry = time.time() + int(body.get("expires_in", 3600))
        return self._token

    def _search_who(self, query: str, limit: int) -> List[Dict[str, Any]]:
        token = self._who_token()
        if not token:
            return []
        url = f"https://id.who.int/icd/release/11/{settings.WHO_ICD_RELEASE}/mms/search"
        res = requests.get(
            url,
            params={"q": query, "useFlexisearch": "true", "flatResults": "true"},
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Accept-Language": "en",
                "API-Version": "v2",
            },
            timeout=settings.ICD_ONLINE_TIMEOUT,
        )
        res.raise_for_status()
        out = []
        for ent in res.json().get("destinationEntities", []):
            code = (ent.get("theCode") or "").strip()
            if not code:
                continue
            out.append({
                "code": code,
                "title": _TAG_RE.sub("", ent.get("title", "")).strip(),
                "who_score": float(ent.get("score", 0) or 0),
                "source": "WHO ICD-11 API",
            })
            if len(out) >= limit:
                break
        return out

    def _search_nlm(self, query: str, limit: int) -> List[Dict[str, Any]]:
        res = requests.get(
            "https://clinicaltables.nlm.nih.gov/api/icd11_codes/v3/search",
            params={"terms": query, "maxList": limit, "sf": "code,title,synonyms", "df": "code,title"},
            timeout=settings.ICD_ONLINE_TIMEOUT,
        )
        res.raise_for_status()
        body = res.json()
        rows = body[3] if len(body) > 3 and body[3] else []
        out = []
        for row in rows:
            if not row or len(row) < 2 or not row[0]:
                continue
            out.append({"code": str(row[0]).strip(), "title": _TAG_RE.sub("", str(row[1])).strip(),
                        "who_score": 0.0, "source": "NLM Clinical Tables (WHO ICD-11 MMS)"})
        return out

    # ----------------------------------------------------------------- public
    def search(self, query: str, limit: int = 8) -> List[Dict[str, Any]]:
        q = (query or "").strip().lower()
        if not q or not online_enabled():
            return []
        key = f"{settings.WHO_ICD_RELEASE}|{q}"
        with self._lock:
            if key in self._cache:
                return self._cache[key][:limit]
        if time.time() < self._down_until:
            return []
        results: List[Dict[str, Any]] = []
        reached = False
        for fn in (self._search_who, self._search_nlm):
            try:
                results = fn(q, limit)
                reached = True
                if results:
                    break
            except Exception as exc:
                logger.info("ICD-11 online source %s unavailable: %s", fn.__name__, exc)
        if not reached:
            self._down_until = time.time() + 60
            return []
        if results:
            with self._lock:
                self._cache[key] = results
                self._save_cache()
        return results
