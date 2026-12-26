import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, parse_qs

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import purili
from provider.purili import PuriliProvider
from dify_plugin.entities.tool import ToolRuntime


class PuriliTests(unittest.TestCase):
    def test_invoke_and_request(self):
        data = {"results": [
            {"url": "javascript:alert(1)"},
            {"title": "Python", "url": "https://python.org", "description": "Docs"},
            {"title": "Other", "url": "https://example.com"},
        ], "hasNext": True}
        with patch.object(purili, "build_opener") as opener:
            opener.return_value.open.return_value = io.BytesIO(json.dumps(data).encode())
            tool = purili.PuriliTool(ToolRuntime(credentials={}, user_id=None, session_id=None), None)
            msg, = tool.invoke({"query": "async + context & docs", "page": 2.0, "limit": 1})
            self.assertEqual(msg.message.json_object, {"results": [
                {"title": "Python", "url": "https://python.org", "description": "Docs"}
            ], "page": 2, "has_next": True})
            req = opener.return_value.open.call_args.args[0]
            url = urlsplit(req.full_url)
            self.assertEqual(url.hostname, "puri.li")
            self.assertEqual(url.path, "/api/search")
            self.assertEqual(parse_qs(url.query), {"q": ["async + context & docs"], "page": ["2"]})
            self.assertNotIn("Authorization", req.headers)
            self.assertEqual(opener.return_value.open.call_args.kwargs["timeout"], 10)

    def test_invalid_inputs(self):
        for args in [("",), ("x"*501,), ("x", 0), ("x", 1, 0), ("x", 1.1), ("x", True)]:
            with self.assertRaises(ValueError):
                purili.search(*args)

    def test_errors(self):
        for exc, text in [(URLError("secret"), "request failed"),
                          (HTTPError("https://puri.li/api/search?q=secret", 429, "", {}, None), "HTTP 429")]:
            with patch.object(purili, "build_opener") as opener:
                opener.return_value.open.side_effect = exc
                with self.assertRaisesRegex(RuntimeError, text) as ctx:
                    purili.search("test")
                self.assertNotIn("secret", str(ctx.exception))

    def test_response_bounds_and_shape(self):
        for body in [b"{}", b"invalid", b"x" * (purili._MAX_BODY+1)]:
            with patch.object(purili, "build_opener") as opener:
                opener.return_value.open.return_value = io.BytesIO(body)
                with self.assertRaises(RuntimeError):
                    purili.search("x")

    def test_empty(self):
        with patch.object(purili, "build_opener") as opener:
            opener.return_value.open.return_value = io.BytesIO(b'{"results":[],"hasNext":false}')
            self.assertEqual(purili.search("x"), {"results": [], "page": 1, "has_next": False})

    def test_no_credentials_or_redirect(self):
        self.assertIsNone(PuriliProvider()._validate_credentials({}))
        self.assertIsNone(purili._NoRedirect().redirect_request(None, None, 301, "", {}, "https://example.net"))


if __name__ == "__main__":
    unittest.main()
