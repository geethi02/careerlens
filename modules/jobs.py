"""Job search: real listings via JSearch API (free tier on RapidAPI) if key set,
otherwise honest fallback = direct search links to Naukri/LinkedIn/Indeed.
We never fabricate job listings."""
import os
import urllib.parse
import requests


def search_links(role: str, city: str) -> list[dict]:
    q = urllib.parse.quote_plus(f"{role}")
    c = urllib.parse.quote_plus(city)
    role_slug = role.lower().replace(" ", "-")
    city_slug = city.lower().split(",")[0].strip().replace(" ", "-")
    return [
        {"site": "Naukri", "url": f"https://www.naukri.com/{role_slug}-jobs-in-{city_slug}"},
        {"site": "LinkedIn", "url": f"https://www.linkedin.com/jobs/search/?keywords={q}&location={c}"},
        {"site": "Indeed India", "url": f"https://in.indeed.com/jobs?q={q}&l={c}"},
        {"site": "Foundit", "url": f"https://www.foundit.in/srp/results?query={q}&locations={c}"},
    ]


def live_jobs(role: str, city: str, max_results: int = 15) -> tuple[list[dict], str | None]:
    """Returns (jobs, error). Requires RAPIDAPI_KEY env var (JSearch API)."""
    key = os.getenv("RAPIDAPI_KEY")
    if not key:
        return [], "No RAPIDAPI_KEY set — showing direct job-portal search links instead."
    try:
        headers = {"X-RapidAPI-Key": key, "X-RapidAPI-Host": "jsearch.p.rapidapi.com"}
        params = {"query": f"{role} in {city}, India", "date_posted": "month"}
        r = None
        for endpoint in ("https://jsearch.p.rapidapi.com/search-v2",
                         "https://jsearch.p.rapidapi.com/search"):
            r = requests.get(endpoint, headers=headers,
                             params={**params, "num_pages": 1}, timeout=20)
            if r.status_code != 404:
                break
        r.raise_for_status()
        payload = r.json()
        data = payload.get("data", [])
        # v2 sometimes nests the list inside a dict — find the job list either way
        if isinstance(data, dict):
            for v in data.values():
                if isinstance(v, list):
                    data = v
                    break
            else:
                data = []
        if not isinstance(data, list):
            data = []
        out = []
        for j in data[:max_results]:
            out.append({
                "title": j.get("job_title") or j.get("title"),
                "company": j.get("employer_name") or j.get("company"),
                "location": f'{j.get("job_city") or ""} {j.get("job_state") or ""}'.strip(),
                "posted": j.get("job_posted_at_datetime_utc", "")[:10],
                "apply_link": j.get("job_apply_link") or j.get("apply_link") or j.get("job_google_link"),
                "type": j.get("job_employment_type"),
            })
        return out, None
    except Exception as e:
        return [], f"Job API error: {e}"
