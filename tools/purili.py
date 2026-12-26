"""Read-only search against Purili's documented public web search API."""

from collections.abc import Generator
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

_ENDPOINT = "https://puri.li/api/search"
_MAX_BODY = 2 * 1024 * 1024


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _bounded_integer(value: int | float, name: str) -> int:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not 1 <= value <= 10
        or int(value) != value
    ):
        raise ValueError(f"{name} must be an integer from 1 to 10.")
    return int(value)


def search(query: str, page: int = 1, limit: int = 10) -> dict[str, Any]:
    """Fetch one bounded page from a fixed destination without credentials."""
    query = query.strip() if isinstance(query, str) else ""
    if not query or len(query) > 500:
        raise ValueError("Query must contain 1–500 characters.")
    page = _bounded_integer(page, "Page")
    limit = _bounded_integer(limit, "Limit")
    request = Request(
        _ENDPOINT + "?" + urlencode({"q": query, "page": page}),
        headers={"Accept": "application/json"},
    )
    try:
        with build_opener(_NoRedirect()).open(request, timeout=10) as response:
            raw = response.read(_MAX_BODY + 1)
    except HTTPError as exc:
        raise RuntimeError(f"Purili search returned HTTP {exc.code}.") from None
    except (URLError, TimeoutError, OSError):
        raise RuntimeError("Purili search request failed. Try again later.") from None
    if len(raw) > _MAX_BODY:
        raise RuntimeError("Purili returned an oversized response.")
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError):
        raise RuntimeError("Purili returned an invalid response.") from None
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise RuntimeError("Purili returned an invalid search response.")

    results = []
    for row in data["results"]:
        if not isinstance(row, dict) or not isinstance(row.get("url"), str):
            continue
        try:
            link = urlsplit(row["url"])
            if link.scheme not in {"http", "https"} or not link.hostname or link.username:
                continue
        except ValueError:
            continue
        results.append({
            "title": str(row.get("title") or "")[:500],
            "url": row["url"][:2000],
            "description": str(row.get("description") or "")[:2000],
        })
        if len(results) >= limit:
            break
    return {"results": results, "page": page, "has_next": data.get("hasNext") is True}


class PuriliTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        result = search(
            tool_parameters.get("query", ""),
            tool_parameters.get("page", 1),
            tool_parameters.get("limit", 10),
        )
        yield self.create_json_message(result)
