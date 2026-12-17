from conftest import JOB, FakeResponse

from provider.jobsweep import JobsweepProvider
from tools.check_job_link import CheckJobLinkTool
from tools.get_coverage import GetCoverageTool
from tools.get_job import GetJobTool
from tools.search_jobs import SearchJobsTool, build_params


class Runtime:
    def __init__(self, credentials):
        self.credentials = credentials


def make(tool_class, credentials=None):
    tool = tool_class.__new__(tool_class)
    tool.runtime = Runtime(credentials or {})
    tool.create_json_message = lambda payload: ("json", payload)
    tool.create_text_message = lambda text: ("text", text)
    return tool


def test_build_params_skips_empty_and_casts():
    params = build_params(
        {
            "q": "python",
            "location": "",
            "remote": "remote",
            "limit": 10.0,
            "max_age_days": None,
            "has_salary": True,
            "include_closed": False,
            "min_salary": 90000.0,
        }
    )
    assert params == {
        "q": "python",
        "remote": "remote",
        "limit": 10,
        "has_salary": "true",
        "min_salary": 90000,
    }


def test_search_jobs_returns_json_and_text_with_urls(calls):
    calls.responses["/jobs"] = FakeResponse(payload={"items": [JOB], "next_cursor": "abc", "complete": True})
    json_message, text_message = list(
        make(SearchJobsTool, {"api_key": "k"})._invoke({"q": "backend", "limit": 5})
    )
    assert json_message[1]["jobs"][0]["url"] == "https://jobsweep.works/jobs/7"
    assert json_message[1]["next_cursor"] == "abc"
    assert "https://jobsweep.works/jobs/7" in text_message[1]
    assert "cursor=abc" in text_message[1]
    assert calls[0]["params"] == {"q": "backend", "limit": 5}
    assert calls[0]["headers"]["Authorization"] == "Bearer k"


def test_search_jobs_empty_page(calls):
    calls.responses["/jobs"] = FakeResponse(payload={"items": [], "next_cursor": None, "complete": True})
    _, text_message = list(make(SearchJobsTool)._invoke({"q": "zzz"}))
    assert text_message[1] == "No jobs found for these filters."


def test_get_job(calls):
    calls.responses["/jobs/7"] = FakeResponse(
        payload={
            "job": JOB,
            "description_text": "d" * 2000,
            "postings": [{"platform": "greenhouse", "tenant": "acme", "status": "active"}],
        }
    )
    json_message, text_message = list(make(GetJobTool)._invoke({"id": 7.0}))
    assert json_message[1]["sources"][0]["tenant"] == "acme"
    assert text_message[1].endswith("...")
    assert "https://jobsweep.works/jobs/7" in text_message[1]


def test_check_job_link_known(calls):
    match = {
        "job_id": 7,
        "title": "Backend Engineer",
        "company": "Acme",
        "status": "unverified",
        "verified_at": "2026-12-01T00:00:00Z",
        "posted_at": None,
        "first_seen_at": "2026-12-01T00:00:00Z",
        "closed_at": None,
        "apply_url": "https://acme.example/jobs/7",
    }
    calls.responses["/ghost-check"] = FakeResponse(
        payload={
            "report": {"match": match, "days_open": 16, "publications_total": 2, "publications_closed": 1},
            "other_matches": [],
        }
    )
    json_message, text_message = list(make(CheckJobLinkTool)._invoke({"url": "https://acme.example/jobs/7"}))
    assert json_message[1]["report"]["days_open"] == 16
    assert "cannot confirm it is still open" in text_message[1]
    assert calls[0]["params"] == {"url": "https://acme.example/jobs/7"}


def test_check_job_link_unknown(calls):
    calls.responses["/ghost-check"] = FakeResponse(payload={"report": None, "other_matches": []})
    _, text_message = list(make(CheckJobLinkTool)._invoke({"url": "https://x.example/1"}))
    assert "not in the JobSweep index" in text_message[1]


def test_get_coverage(calls):
    calls.responses["/platforms"] = FakeResponse(
        payload=[
            {"key": "ashby", "name": "Ashby", "status": "supported", "tenants": 3, "active_jobs": 10},
        ]
    )
    json_message, text_message = list(make(GetCoverageTool)._invoke({}))
    assert json_message[1]["active_jobs_total"] == 10
    assert "Ashby: 10 jobs" in text_message[1]


def test_validate_credentials_ok_without_key(calls):
    calls.responses["/companies"] = FakeResponse(payload=[])
    JobsweepProvider.__new__(JobsweepProvider)._validate_credentials({})
    assert "Authorization" not in calls[0]["headers"]


def test_validate_credentials_rejects_bad_key(calls):
    import pytest
    from dify_plugin.errors.tool import ToolProviderCredentialValidationError

    calls.responses["/companies"] = FakeResponse(status_code=401)
    with pytest.raises(ToolProviderCredentialValidationError, match="rejected the API key"):
        JobsweepProvider.__new__(JobsweepProvider)._validate_credentials({"api_key": "bad"})
