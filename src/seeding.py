"""Opt-in synthetic inspection data seeding."""
from __future__ import annotations

from pathlib import Path

from src.assistant import DB_PATH, InspectionAssistant, REQUIRED_CHECKS

_DEMO_SITES = (
    ("DEMO-PASS", "Synthetic Passed Inspection", "passed"),
    ("DEMO-FAIL", "Synthetic Failed Inspection", "failed"),
    ("DEMO-PEND", "Synthetic Pending Inspection", "pending"),
)


def seed_demo_data(db_path: Path | str = DB_PATH) -> int:
    """Create missing synthetic passed, failed, and pending inspection records.

    Existing sites are left untouched. Returns the number of sites created.
    """
    assistant = InspectionAssistant(db_path)
    existing_ids = {site["site_id"] for site in assistant.list_sites()}
    created = 0

    for site_id, site_name, scenario in _DEMO_SITES:
        if site_id in existing_ids:
            continue

        was_created, _ = assistant.create_site(site_id, site_name)
        if not was_created:
            continue
        created += 1

        if scenario == "passed":
            for check_id, _ in REQUIRED_CHECKS:
                assistant.update_check(
                    site_id, check_id, "PASS", f"SYNTHETIC-{site_id}-{check_id}"
                )
        elif scenario == "failed":
            assistant.update_check(
                site_id, REQUIRED_CHECKS[0][0], "FAIL", f"SYNTHETIC-{site_id}-FAIL"
            )

    return created
