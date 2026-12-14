"""Thin client for the local Memanto REST server (`memanto serve`).

The server holds the Memanto Cloud credentials (set by `memanto login`);
this client only handles the per-agent session token.
"""

import json
import urllib.error
import urllib.request
from typing import Any

DEFAULT_URL = "http://localhost:8000/api/v2"


class MemantoError(RuntimeError):
    pass


class MemantoClient:
    def __init__(self, base_url: str = DEFAULT_URL, timeout: float = 180) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._token: str | None = None

    def _request(self, method: str, path: str, body: dict | None = None) -> Any:
        headers = {"Content-Type": "application/json"}
        if self._token:
            headers["X-Session-Token"] = self._token
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(
            self.base_url + path, data=data, headers=headers, method=method
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read() or b"null")
        except urllib.error.HTTPError as e:
            raise MemantoError(f"{method} {path} -> {e.code}: {e.read().decode()}") from e

    # Agents and sessions
    def create_agent(self, agent_id: str, description: str = "") -> dict:
        return self._request(
            "POST", "/agents", {"agent_id": agent_id, "description": description}
        )

    def delete_agent(self, agent_id: str) -> dict:
        # Cloud deletes the agent's memories with it; the server requires explicit confirmation.
        return self._request("DELETE", f"/agents/{agent_id}?delete-backup-too=true")

    def activate(self, agent_id: str) -> dict:
        session = self._request("POST", f"/agents/{agent_id}/activate")
        self._token = session["session_token"]
        return session

    # Memory
    def remember(self, agent_id: str, content: str, **fields: Any) -> dict:
        return self._request(
            "POST", f"/agents/{agent_id}/remember", {"content": content, **fields}
        )

    def recall(self, agent_id: str, query: str, **fields: Any) -> dict:
        return self._request(
            "POST", f"/agents/{agent_id}/recall", {"query": query, **fields}
        )

    def daily_summary(self, agent_id: str) -> dict:
        return self._request("POST", f"/agents/{agent_id}/daily-summary", {})

    # Conflicts: Memanto only scans `fact` and `preference` memories; others are ignored.
    def generate_conflicts(self, agent_id: str) -> dict:
        return self._request("POST", f"/agents/{agent_id}/conflicts/generate", {})

    def list_conflicts(self, agent_id: str) -> dict:
        return self._request("GET", f"/agents/{agent_id}/conflicts")
