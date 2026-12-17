from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

import jobsweep_client as client

UNVERIFIED_NOTE = (
    "The source was not re-checked for over 3 days, so JobSweep cannot confirm it is still open."
)


def render(check: dict[str, Any]) -> str:
    report = check["report"]
    if report is None:
        return "This link is not in the JobSweep index, so its history is unknown."
    lines = [
        f"{report['title']} at {report['company']}: {report['status']}",
        f"Open for {report['days_open']} days, published {report['publications_total']} time(s), "
        f"{report['publications_closed']} closed.",
        f"Last verified: {report['verified_at']}",
        report["url"],
    ]
    if report["status"] == "unverified":
        lines.append(UNVERIFIED_NOTE)
    return "\n".join(lines)


class CheckJobLinkTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        api_key = self.runtime.credentials.get("api_key")
        check = client.get("/ghost-check", {"url": tool_parameters["url"]}, api_key)
        result = client.compact_link_check(check)
        yield self.create_json_message(result)
        yield self.create_text_message(render(result))
