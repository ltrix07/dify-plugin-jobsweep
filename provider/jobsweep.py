from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

import jobsweep_client as client


class JobsweepProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            client.get("/companies", {"q": "a", "limit": 1}, credentials.get("api_key"))
        except client.JobSweepError as error:
            raise ToolProviderCredentialValidationError(str(error)) from error
