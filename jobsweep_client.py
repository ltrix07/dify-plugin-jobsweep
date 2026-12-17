from typing import Any

import requests

SITE = "https://jobsweep.works"
API = f"{SITE}/api/v1"
KEY_URL = f"{SITE}/api/key"
USER_AGENT = "dify-plugin-jobsweep/0.0.1 (+https://github.com/ltrix07/dify-plugin-jobsweep)"
DESCRIPTION_LIMIT = 8000
TIMEOUT_SECONDS = 30
LOCATION_CHARS = 80

_JOB_FIELDS = (
    "id",
    "title",
    "company",
    "location_raw",
    "remote",
    "employment_type",
    "salary_raw",
    "salary_year_min",
    "salary_year_max",
    "salary_currency",
    "posted_at",
    "first_seen_at",
    "status",
    "apply_url",
    "platform",
    "department",
)
_SOURCE_FIELDS = ("platform", "tenant", "status", "last_seen_at", "closed_at", "apply_url")


class JobSweepError(Exception):
    pass


def get(path: str, params: dict[str, Any] | None = None, api_key: str | None = None) -> Any:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    query = {k: v for k, v in (params or {}).items() if v is not None}
    response = requests.get(f"{API}{path}", params=query, headers=headers, timeout=TIMEOUT_SECONDS)
    if response.status_code == 429:
        raise JobSweepError(
            "JobSweep rate limit reached: without a key 50 requests a day and 10 a minute are "
            f"allowed per IP address. A free API key raises this to 200 a day: {KEY_URL}. "
            f"Paid plans: {SITE}/pricing"
        )
    if response.status_code == 401:
        raise JobSweepError(f"JobSweep rejected the API key. Get a free key at {KEY_URL}")
    if response.status_code == 404:
        raise JobSweepError("Not found in the JobSweep index.")
    if response.status_code == 422:
        raise JobSweepError(f"JobSweep rejected the arguments: {response.text}")
    if not response.ok:
        raise JobSweepError(f"JobSweep returned HTTP {response.status_code}: {response.text[:300]}")
    return response.json()


def job_url(job_id: int) -> str:
    return f"{SITE}/jobs/{job_id}"


def compact_job(job: dict[str, Any]) -> dict[str, Any]:
    result = {k: job[k] for k in _JOB_FIELDS if job.get(k) is not None}
    result["url"] = job_url(job["id"])
    return result


def compact_page(page: dict[str, Any]) -> dict[str, Any]:
    result: dict[str, Any] = {"jobs": [compact_job(j) for j in page["items"]]}
    if page["next_cursor"]:
        result["next_cursor"] = page["next_cursor"]
    return result


def compact_job_detail(detail: dict[str, Any]) -> dict[str, Any]:
    description = detail["description_text"] or ""
    result = compact_job(detail["job"])
    result["description"] = description[:DESCRIPTION_LIMIT]
    result["description_truncated"] = len(description) > DESCRIPTION_LIMIT
    result["sources"] = [
        {k: p[k] for k in _SOURCE_FIELDS if p.get(k) is not None} for p in detail["postings"]
    ]
    return result


def compact_link_check(check: dict[str, Any]) -> dict[str, Any]:
    report = check["report"]
    if report is None:
        return {"report": None, "other_matches": check["other_matches"]}
    match = report["match"]
    return {
        "report": {
            "job_id": match["job_id"],
            "url": job_url(match["job_id"]),
            "title": match["title"],
            "company": match["company"],
            "status": match["status"],
            "verified_at": match["verified_at"],
            "posted_at": match["posted_at"],
            "first_seen_at": match["first_seen_at"],
            "closed_at": match["closed_at"],
            "apply_url": match["apply_url"],
            "days_open": report["days_open"],
            "publications_total": report["publications_total"],
            "publications_closed": report["publications_closed"],
        },
        "other_matches": check["other_matches"],
    }


def compact_coverage(platforms: list[dict[str, Any]]) -> dict[str, Any]:
    rows = sorted(
        ({k: p[k] for k in ("key", "name", "status", "tenants", "active_jobs")} for p in platforms),
        key=lambda row: row["active_jobs"],
        reverse=True,
    )
    return {
        "platforms_total": len(rows),
        "active_jobs_total": sum(row["active_jobs"] for row in rows),
        "platforms": rows,
    }


def salary_text(job: dict[str, Any]) -> str | None:
    low, high, currency = job.get("salary_year_min"), job.get("salary_year_max"), job.get("salary_currency")
    if low and high and currency:
        return f"{currency} {int(float(low)):,}-{int(float(high)):,} a year"
    return job.get("salary_raw")


def short(text: str | None) -> str | None:
    if text and len(text) > LOCATION_CHARS:
        return text[:LOCATION_CHARS].rstrip() + "..."
    return text


def job_line(job: dict[str, Any]) -> str:
    parts = [
        job["title"],
        job.get("company"),
        short(job.get("location_raw")),
        job.get("remote"),
        salary_text(job),
    ]
    return " | ".join(str(p) for p in parts if p)
