"""Core conversational and validation logic for Group 67 project.
Uses synthetic demonstration records only; no real site data is included.
"""
from __future__ import annotations
from contextlib import closing
import re
import sqlite3
from pathlib import Path
from typing import Optional

from src.utils import (
    connect_database,
    has_evidence,
    is_valid_check_status,
    is_valid_site_id,
    normalize_site_id,
)

DB_PATH = Path(__file__).resolve().parent.parent / "inspection.db"
REQUIRED_CHECKS = [
    ("electrical_isolation", "Electrical isolation and lockout verification"),
    ("earthing", "Protective earthing continuity verification"),
    ("module_mounting", "PV module mounting and structural inspection"),
    ("dc_polarity", "DC string polarity and voltage verification"),
    ("inverter_config", "Inverter configuration and protection settings"),
    ("test_report", "Signed commissioning test report evidence"),
]

class InspectionAssistant:
    """Manage inspection records and commissioning validation."""

    def __init__(self, db_path: Path | str = DB_PATH):
        self.db_path = str(db_path)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        """Open a configured connection to this assistant's database."""
        return connect_database(self.db_path)

    def _init_db(self):
        with closing(self._connect()) as c, c:
            c.execute('''CREATE TABLE IF NOT EXISTS sites (
                site_id TEXT PRIMARY KEY, site_name TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'UNDER_REVIEW',
                commissioned INTEGER NOT NULL DEFAULT 0)''')
            c.execute('''CREATE TABLE IF NOT EXISTS checks (
                site_id TEXT NOT NULL, check_id TEXT NOT NULL, description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING', evidence TEXT, updated_by TEXT,
                PRIMARY KEY(site_id, check_id), FOREIGN KEY(site_id) REFERENCES sites(site_id))''')

    def create_site(self, site_id: str, site_name: str):
        site_id = normalize_site_id(site_id)
        if not is_valid_site_id(site_id):
            return False, "Invalid site ID. Use 3–30 letters, numbers, hyphens or underscores."
        if not site_name.strip():
            return False, "Site name cannot be empty."
        try:
            with closing(self._connect()) as c, c:
                c.execute("INSERT INTO sites(site_id, site_name) VALUES (?, ?)", (site_id, site_name.strip()))
                c.executemany("INSERT INTO checks(site_id, check_id, description) VALUES (?, ?, ?)",
                              [(site_id, k, d) for k, d in REQUIRED_CHECKS])
            return True, f"Created inspection record for {site_id} with {len(REQUIRED_CHECKS)} mandatory checks."
        except sqlite3.IntegrityError:
            return False, f"Site {site_id} already exists. No duplicate record was created."

    def list_sites(self):
        with closing(self._connect()) as c, c:
            return [dict(r) for r in c.execute("SELECT * FROM sites ORDER BY site_id")]

    def _site_exists(self, site_id):
        with closing(self._connect()) as c, c:
            return c.execute("SELECT 1 FROM sites WHERE site_id=?", (site_id.upper(),)).fetchone() is not None

    def checks(self, site_id: str):
        site_id = site_id.strip().upper()
        with closing(self._connect()) as c, c:
            return [dict(r) for r in c.execute("SELECT * FROM checks WHERE site_id=? ORDER BY check_id", (site_id,))]

    def update_check(self, site_id: str, check_id: str, status: str, evidence: str = "", updated_by: str = "operator"):
        site_id, check_id = normalize_site_id(site_id), check_id.strip().lower()
        status = status.strip().upper()
        if not is_valid_check_status(status):
            return False, "Status must be PASS, FAIL or PENDING."
        if status == "PASS" and not has_evidence(evidence):
            return False, "Evidence is mandatory before a check can be marked PASS. Provide an evidence reference."
        with closing(self._connect()) as c, c:
            cur = c.execute("UPDATE checks SET status=?, evidence=?, updated_by=? WHERE site_id=? AND check_id=?",
                            (status, evidence.strip() or None, updated_by, site_id, check_id))
            if cur.rowcount == 0:
                return False, "Unknown site or check ID. Use 'show checks' to see valid check IDs."
            c.execute("UPDATE sites SET commissioned=0, status='UNDER_REVIEW' WHERE site_id=?", (site_id,))
        return True, f"Updated {check_id} to {status} for {site_id}."

    def evaluate(self, site_id: str) -> dict:
        site_id = normalize_site_id(site_id)
        if not self._site_exists(site_id):
            return {"exists": False, "message": f"Site {site_id} was not found."}
        rows = self.checks(site_id)
        missing = [r for r in rows if r["status"] != "PASS" or not r["evidence"]]
        failed = [r for r in rows if r['status'] == 'FAIL']
        eligible = len(rows) == len(REQUIRED_CHECKS) and not missing and not failed
        return {"exists": True, "site_id": site_id, "total": len(rows), "passed": len(rows)-len(missing),
                "missing": missing, "failed": failed, "eligible": eligible,
                "message": "Eligible for commissioning review." if eligible else "NOT eligible: mandatory checks or evidence remain incomplete."}

    def commission(self, site_id: str, approved_by: Optional[str] = None):
        site_id = normalize_site_id(site_id)
        result = self.evaluate(site_id)
        if not result["exists"]: return False, result["message"]
        if not result["eligible"]:
            return False, f"{site_id.upper()}: " + result["message"] + " Resolve all pending/failed checks and attach evidence first."
        if not approved_by or not approved_by.strip():
            return False, "Approval identity is required. No commissioning action was performed."
        with closing(self._connect()) as c, c:
            c.execute("UPDATE sites SET commissioned=1, status='COMMISSIONED' WHERE site_id=?", (site_id,))
        return True, f"SIMULATED commissioning recorded for {site_id} by {approved_by}. This is a demo workflow, not a real-world electrical approval."

    def reply(self, message: str, state: dict):
        """Small deterministic dialogue manager. state persists per Streamlit session."""
        msg = message.strip()
        if not msg:
            return "Please enter a request. For example: 'check status for SOLAR-001'.", state
        m = re.search(r'(?:\bFOR\s+|\bSITE\s+|\bCOMMISSION\s+)([A-Z0-9_-]{3,30})(?![A-Z0-9_-])', msg.upper())
        site = m.group(1) if m else state.get("site_id")
        if state.get("awaiting") == "site_id" and not m:
            candidate = normalize_site_id(msg)
            if not is_valid_site_id(candidate):
                return "Please provide a valid site ID using 3–30 letters, numbers, hyphens or underscores.", state
            state["site_id"] = candidate
            state.pop("awaiting", None)
            pending_message = state.pop("pending_message", None)
            if pending_message:
                return self.reply(pending_message, state)
            return f"Using site {candidate}. What would you like to check?", state
        if m and state.get("awaiting") == "site_id":
            state.pop("awaiting", None)
            state.pop("pending_message", None)
        if re.search(r'create|register|new site', msg, re.I):
            parts = re.split(r'\s+for\s+', msg, maxsplit=1, flags=re.I)
            if len(parts) == 2:
                bits = parts[1].split(maxsplit=1)
                if len(bits) == 2:
                    ok, answer = self.create_site(bits[0], bits[1]);
                    if ok: state["site_id"] = bits[0].upper()
                    return answer, state
            state["awaiting"] = "new_site"
            return "Please provide both a site ID and site name, e.g. 'SOLAR-002 North Ridge Solar'.", state
        if state.get("awaiting") == "new_site":
            bits = msg.split(maxsplit=1)
            if len(bits) == 2:
                ok, answer = self.create_site(bits[0], bits[1]); state.pop("awaiting", None)
                if ok: state["site_id"] = bits[0].upper()
                return answer, state
            return "I still need a site ID and a site name.", state
        if re.search(r'list sites|show sites', msg, re.I):
            sites = self.list_sites()
            return ("No sites registered yet." if not sites else "Registered sites:\n" + "\n".join(f"{s['site_id']} — {s['site_name']} ({s['status']})" for s in sites)), state
        if not site:
            state["awaiting"] = "site_id"
            state["pending_message"] = msg
            return "Which site should I use? Please provide its site ID.", state
        state["site_id"] = site
        if re.search(r'show checks|checklist|missing|pending|failed|status|progress', msg, re.I):
            rows = self.checks(site)
            if not rows: return f"No inspection record found for {site}. Create the site first.", state
            res = self.evaluate(site)
            lines = [f"{r['check_id']}: {r['status']} | evidence: {r['evidence'] or 'NOT PROVIDED'}" for r in rows]
            return f"{site}: {res['passed']}/{res['total']} checks complete. {res['message']}\n" + "\n".join(lines), state
        if re.match(r'^approv(?:e|ed)\s+by\b', msg, re.I) and state.get("awaiting") == "approval":
            if state.get("approval_site_id") != site:
                state.pop("awaiting", None)
                state.pop("approval_site_id", None)
                return "The active site changed. Request commissioning again for the intended site.", state
            approval = re.fullmatch(r'approv(?:e|ed)\s+by\s+(.+?)\s*', msg, re.I)
            if not approval:
                return "Approval identity is required. Reply 'approve by [name]'.", state
            state.pop("awaiting", None)
            state.pop("approval_site_id", None)
            ok, answer = self.commission(site, approval.group(1))
            return answer, state
        if re.search(r'commission', msg, re.I):
            approval = re.search(r'\bapprov(?:e|ed)\s+by\s+(.+?)\s*$', msg, re.I)
            if not approval:
                state["awaiting"] = "approval"
                state["approval_site_id"] = site
                return "Commissioning requires explicit approval identity. If you are authorised, reply 'approve by [name]'.", state
            state.pop("awaiting", None)
            state.pop("approval_site_id", None)
            ok, answer = self.commission(site, approval.group(1))
            return answer, state
        return ("I can create a site, list sites, show a checklist/status, update a check through the structured form, or evaluate commissioning. What would you like to do?"), state
