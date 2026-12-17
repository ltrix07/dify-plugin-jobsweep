import pytest
from conftest import JOB, FakeResponse

import jobsweep_client as client


def test_get_sends_key_and_drops_none_params(calls):
    calls.responses["/jobs"] = FakeResponse(payload={"items": [], "next_cursor": None})
    client.get("/jobs", {"q": "python", "location": None}, "secret")
    assert calls[0]["params"] == {"q": "python"}
    assert calls[0]["headers"]["Authorization"] == "Bearer secret"


def test_get_without_key_sends_no_authorization(calls):
    calls.responses["/jobs"] = FakeResponse(payload={})
    client.get("/jobs")
    assert "Authorization" not in calls[0]["headers"]


@pytest.mark.parametrize(
    ("status", "fragment"),
    [
        (429, "rate limit"),
        (401, "rejected the API key"),
        (404, "Not found"),
        (422, "rejected the arguments"),
        (500, "HTTP 500"),
    ],
)
def test_get_maps_errors(calls, status, fragment):
    calls.responses["/jobs"] = FakeResponse(status_code=status, text="boom")
    with pytest.raises(client.JobSweepError, match=fragment):
        client.get("/jobs")


def test_compact_job_adds_site_url_and_drops_nulls():
    job = client.compact_job(JOB)
    assert job["url"] == "https://jobsweep.works/jobs/7"
    assert "department" not in job
    assert "locations" not in job


def test_compact_page_keeps_cursor_only_when_present():
    assert "next_cursor" not in client.compact_page({"items": [JOB], "next_cursor": None})
    assert client.compact_page({"items": [JOB], "next_cursor": "abc"})["next_cursor"] == "abc"


def test_compact_job_detail_truncates_description():
    detail = {
        "job": JOB,
        "description_text": "x" * 9000,
        "postings": [
            {"platform": "greenhouse", "tenant": "acme", "status": "active", "closed_at": None, "extra": 1}
        ],
    }
    result = client.compact_job_detail(detail)
    assert len(result["description"]) == client.DESCRIPTION_LIMIT
    assert result["description_truncated"] is True
    assert result["sources"] == [{"platform": "greenhouse", "tenant": "acme", "status": "active"}]


def test_compact_link_check_unknown_link():
    assert client.compact_link_check({"report": None, "other_matches": []}) == {
        "report": None,
        "other_matches": [],
    }


def test_compact_coverage_sorts_and_totals():
    rows = [
        {"key": "a", "name": "A", "status": "supported", "tenants": 1, "active_jobs": 5, "x": 1},
        {"key": "b", "name": "B", "status": "supported", "tenants": 2, "active_jobs": 9},
    ]
    result = client.compact_coverage(rows)
    assert [r["key"] for r in result["platforms"]] == ["b", "a"]
    assert result["active_jobs_total"] == 14
    assert "x" not in result["platforms"][1]


def test_job_line_formats_salary():
    assert (
        client.job_line(client.compact_job(JOB))
        == "Backend Engineer | Acme | Berlin, Germany | hybrid | EUR 90,000-120,000 a year"
    )


def test_job_line_shortens_long_location():
    job = client.compact_job({**JOB, "location_raw": "Austria; " * 40})
    assert len(client.job_line(job)) < 220
    assert "..." in client.job_line(job)
