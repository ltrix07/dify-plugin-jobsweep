from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

import jobsweep_client as client

TEXT_TOP = 10


def render(coverage: dict[str, Any]) -> str:
    lines = [
        f"JobSweep indexes {coverage['active_jobs_total']:,} open jobs across "
        f"{coverage['platforms_total']} platforms. Largest:"
    ]
    lines += [
        f"- {row['name']}: {row['active_jobs']:,} jobs, {row['tenants']:,} employers"
        for row in coverage["platforms"][:TEXT_TOP]
    ]
    lines.append(f"Details: {client.SITE}/coverage")
    return "\n".join(lines)


class GetCoverageTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        api_key = self.runtime.credentials.get("api_key")
        coverage = client.compact_coverage(client.get("/platforms", api_key=api_key))
        yield self.create_json_message(coverage)
        yield self.create_text_message(render(coverage))
