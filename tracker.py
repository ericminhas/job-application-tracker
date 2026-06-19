"""Read and write job application data."""

import json
from datetime import datetime
from pathlib import Path

DATA_FILE = Path(__file__).parent / "Resume Data.txt"
ACTIVE = {"active", "under review"}
REJECTED = {"rejected"}


def load_applications() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open(encoding="utf-8") as f:
        data = json.load(f)
    return data["applications"] if isinstance(data, dict) else data


def save_applications(applications: list[dict]) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump({"applications": applications}, f, indent=2)
        f.write("\n")
    try:
        from build_html import build
        build()
    except ImportError:
        pass


def get_date(app: dict) -> str:
    return app.get("dateApplied", "")


def sort_by_date(applications: list[dict]) -> list[dict]:
    return sorted(applications, key=get_date, reverse=True)


def is_active(app: dict) -> bool:
    return app.get("status", "").lower() in ACTIVE


def is_rejected(app: dict) -> bool:
    return app.get("status", "").lower() in REJECTED


def filter_active(applications: list[dict]) -> list[dict]:
    return [app for app in applications if is_active(app)]


def filter_rejected(applications: list[dict]) -> list[dict]:
    return [app for app in applications if is_rejected(app)]


def search_by_company(applications: list[dict], query: str) -> list[dict]:
    query = query.strip().lower()
    if not query:
        return applications
    return [app for app in applications if query in app.get("company", "").lower()]


def add_application(company: str, role: str, date_applied: str, status: str, notes: str = "") -> dict:
    company = company.strip()
    role = role.strip()
    date_applied = date_applied.strip()
    status = status.strip()
    notes = notes.strip()

    if not company or not role:
        raise ValueError("Company and role are required.")

    normalized = status.lower()
    if normalized not in ACTIVE | REJECTED:
        raise ValueError("Status must be Active, Under Review, or Rejected.")

    datetime.strptime(date_applied, "%Y-%m-%d")

    display_status = {"active": "Active", "under review": "Under Review", "rejected": "Rejected"}[normalized]

    return {
        "company": company,
        "role": role,
        "dateApplied": date_applied,
        "status": display_status,
        "fitScore": 0.0,
        "interviewOdds": 0.0,
        "contactedHiringManager": False,
        "notes": notes,
    }
