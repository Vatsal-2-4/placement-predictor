"""Exercise a configured API with two disposable, confirmed student accounts."""
import json
import os
import secrets
from getpass import getpass
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4


def request(url, method="GET", payload=None, headers=None, expected=200):
    headers = headers or {}
    if payload is not None:
        headers = {**headers, "Content-Type": "application/json"}
    data = json.dumps(payload).encode() if payload is not None else None
    try:
        response = urlopen(Request(url, data=data, headers=headers, method=method), timeout=45)
    except HTTPError as error:
        response = error
    with response:
        if response.status != expected:
            raise RuntimeError(f"{method} failed: expected HTTP {expected}, got {response.status}")
        return json.load(response)


def verify():
    api_url = os.environ["PLACIFY_API_URL"].rstrip("/")
    local_demo = os.environ.get("PLACIFY_VERIFY_LOCAL_DEMO") == "1"
    if local_demo:
        if not api_url.startswith("http://127.0.0.1:"):
            raise RuntimeError("Local demo verification requires a loopback API.")
        credentials = [(f"placify-{uuid4().hex}@example.com", secrets.token_urlsafe(24)) for _ in range(2)]
        for email, password in credentials:
            request(f"{api_url}/auth/register", "POST", {"name": "Demo student", "email": email, "password": password})
    else:
        supabase_url = os.environ["SUPABASE_URL"].rstrip("/")
        key = os.environ["SUPABASE_PUBLISHABLE_KEY"]
        credentials = [
            (input(f"Confirmed demo account {i} email: "), getpass("Password: "))
            for i in (1, 2)
        ]

    def sign_in(index):
        email, password = credentials[index]
        if local_demo:
            session = request(f"{api_url}/auth/login", "POST", {"email": email, "password": password})
            return {"Authorization": f"Bearer {session['token']}"}
        session = request(
            f"{supabase_url}/auth/v1/token?grant_type=password",
            "POST", {"email": email, "password": password}, {"apikey": key},
        )
        return {"Authorization": f"Bearer {session['access_token']}"}

    def api(path, headers=None, method="GET", payload=None, expected=200):
        return request(f"{api_url}{path}", method, payload, headers, expected)

    api("/health")
    first, second = sign_in(0), sign_in(1)
    assert api("/auth/me", first)["id"] != api("/auth/me", second)["id"]
    questions = api("/assessments/technical", first)["questions"]
    payload = {"answers": [0] * len(questions), "submission_id": str(uuid4())}
    endpoint = "/assessments/technical/submit"
    attempt = api(endpoint, first, "POST", payload)
    assert attempt == api(endpoint, first, "POST", payload)
    assert attempt["score"] == sum(item["is_correct"] for item in attempt["review"])
    assert all(item["explanation"] for item in attempt["review"])
    missed = next(item for item in attempt["review"] if not item["is_correct"])
    task = f"Demo: review {missed['topic']} question {missed['id'] + 1}"
    action = api("/plan/actions", first, "POST", {"text": task}, 201)
    action_url = f"/plan/actions/{action['id']}"
    api(action_url, second, "PATCH", {"completed": True}, 404)
    api(action_url, first, "PATCH", {"completed": True})
    second_progress = api("/progress", second)
    assert action["id"] not in {item["id"] for item in second_progress["actions"]}
    assert attempt["id"] not in {item["id"] for item in second_progress["attempts"]}
    progress = api("/progress", sign_in(0))
    assert any(item["id"] == action["id"] and item["completed"] for item in progress["actions"])
    assert sum(item["id"] == attempt["id"] for item in progress["attempts"]) == 1
    communication = api("/assessments/communication", first)["questions"]
    api("/assessments/communication/submit", first, "POST", {
        "answers": [0] * len(communication), "submission_id": str(uuid4()),
    })
    meta = api("/meta")
    profile = {
        "department": (meta.get("branches") or meta["departments"])[0],
        "gender": meta.get("genders", [""])[0], "degree": meta.get("degrees", [""])[0],
        "cgpa": 7.5, "tenth": 80, "twelfth": 78, "backlogs": 0,
        "internships": 1, "projects": 2, "certifications": 0, "aptitude": 70,
        "communication": 70, "technical": 70, "soft_skills": 7, "skills": ["Python"],
    }
    estimate = api("/predict", first, "POST", profile)
    assert 0 <= estimate["probability"] <= 100
    assert estimate["factors"]
    assert len(estimate["provenance"]["placement_version"]) == 64
    print("Assessment scoring, retry, saved plan, re-authentication, account isolation and model inference passed.")


if __name__ == "__main__":
    verify()
