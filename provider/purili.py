from typing import Any
from dify_plugin import ToolProvider


class PuriliProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # Purili's public developer-preview API does not require credentials.
        return None
