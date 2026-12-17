from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

import jobsweep_client as client

_TEXT_PARAMS = (
    "q",
    "company",
    "location",
    "remote",
    "employment_type",
    "platform",
    "salary_currency",
    "cursor",
)
_INT_PARAMS = ("max_age_days", "min_salary", "limit")


def build_params(tool_parameters: dict[str, Any]) -> dict[str, Any]:
    params: dict[str, Any] = {}
    for name in _TEXT_PARAMS:
        value = tool_parameters.get(name)
        if value:
            params[name] = value
    for name in _INT_PARAMS:
        value = tool_parameters.get(name)
        if value is not None and value != "":
            params[name] = int(value)
    for name in ("has_salary", "include_closed"):
        if tool_parameters.get(name):
            params[name] = "true"
    return params


def render(page: dict[str, Any]) -> str:
    if not page["jobs"]:
        return "No jobs found for these filters."
    lines = [f"{index}. {client.job_line(job)}\n   {job['url']}" for index, job in enumerate(page["jobs"], 1)]
    if "next_cursor" in page:
        lines.append(f"More results: pass cursor={page['next_cursor']}")
    return "\n".join(lines)


class SearchJobsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        api_key = self.runtime.credentials.get("api_key")
        page = client.compact_page(client.get("/jobs", build_params(tool_parameters), api_key))
        yield self.create_json_message(page)
        yield self.create_text_message(render(page))
