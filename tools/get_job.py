from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

import jobsweep_client as client

TEXT_DESCRIPTION_CHARS = 1500


def render(job: dict[str, Any]) -> str:
    description = job["description"]
    excerpt = description[:TEXT_DESCRIPTION_CHARS]
    if len(description) > TEXT_DESCRIPTION_CHARS:
        excerpt += "..."
    return f"{client.job_line(job)}\n{job['url']}\nApply: {job['apply_url']}\n\n{excerpt}"


class GetJobTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        api_key = self.runtime.credentials.get("api_key")
        detail = client.get(f"/jobs/{int(tool_parameters['id'])}", api_key=api_key)
        job = client.compact_job_detail(detail)
        yield self.create_json_message(job)
        yield self.create_text_message(render(job))
