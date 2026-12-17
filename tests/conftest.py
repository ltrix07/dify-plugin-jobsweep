import pytest

JOB = {
    "id": 7,
    "title": "Backend Engineer",
    "company": "Acme",
    "location_raw": "Berlin, Germany",
    "remote": "hybrid",
    "employment_type": "full_time",
    "salary_raw": None,
    "salary_year_min": "90000",
    "salary_year_max": "120000",
    "salary_currency": "EUR",
    "posted_at": None,
    "first_seen_at": "2026-12-01T10:00:00Z",
    "status": "active",
    "apply_url": "https://acme.example/jobs/7",
    "platform": "greenhouse",
    "department": None,
    "locations": [{"city": "Berlin"}],
    "member_count": 1,
}


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload
        self.text = text
        self.ok = status_code < 400

    def json(self):
        return self._payload


class Calls(list):
    def __init__(self):
        super().__init__()
        self.responses = {}


@pytest.fixture
def calls(monkeypatch):
    recorded = Calls()

    def fake_get(url, params=None, headers=None, timeout=None):
        recorded.append({"url": url, "params": params, "headers": headers})
        return recorded.responses[url.removeprefix("https://jobsweep.works/api/v1")]

    monkeypatch.setattr("jobsweep_client.requests.get", fake_get)
    return recorded
