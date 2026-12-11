from contextlib import closing
import sqlite3

import pytest
import src.assistant as assistant_module
from src.assistant import InspectionAssistant, REQUIRED_CHECKS
from src.seeding import seed_demo_data
from src.utils import (
    connect_database,
    has_evidence,
    is_valid_check_status,
    is_valid_site_id,
    normalize_site_id,
)

@pytest.fixture
def bot(tmp_path):
    return InspectionAssistant(tmp_path / "test.db")

def test_create_site_and_mandatory_checks(bot):
    ok, _ = bot.create_site("SOLAR-001", "North Ridge")
    assert ok and len(bot.checks("SOLAR-001")) == len(REQUIRED_CHECKS)

def test_duplicate_site_rejected(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    ok, msg = bot.create_site("SOLAR-001", "Duplicate")
    assert not ok and "already exists" in msg

def test_pass_requires_evidence(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    ok, msg = bot.update_check("SOLAR-001", REQUIRED_CHECKS[0][0], "PASS", "")
    assert not ok and "Evidence is mandatory" in msg

def test_commissioning_blocked_when_incomplete(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    ok, msg = bot.commission("SOLAR-001", "Inspector")
    assert not ok and "NOT eligible" in msg

def test_commissioning_allowed_only_after_all_checks_pass_with_evidence(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    for check_id, _ in REQUIRED_CHECKS:
        assert bot.update_check("SOLAR-001", check_id, "PASS", f"EVID-{check_id}")[0]
    ok, msg = bot.commission("SOLAR-001", "Authorised Demo Approver")
    assert ok and "SIMULATED" in msg

def test_invalid_status_rejected(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    ok, msg = bot.update_check("SOLAR-001", REQUIRED_CHECKS[0][0], "DONE", "E-1")
    assert not ok and "Status must be" in msg

def test_unknown_site_graceful(bot):
    assert not bot.commission("MISSING-001", "Inspector")[0]

def test_multi_turn_site_context_is_retained(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    state = {}
    first, state = bot.reply("show checks for SOLAR-001", state)
    second, state = bot.reply("show missing checks", state)
    assert "SOLAR-001" in first and "SOLAR-001" in second


@pytest.mark.parametrize("site_id", ["123_SITE", "_SITE", "-SITE"])
def test_chat_accepts_valid_site_ids_without_leading_letters(bot, site_id):
    assert bot.create_site(site_id, "Test Site")[0]
    answer, state = bot.reply(f"show checks for {site_id}", {})
    assert f"{site_id}: 0/6 checks complete" in answer
    assert state["site_id"] == site_id

def test_missing_site_clarification_recovers_and_replays_request(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    state = {}

    clarification, state = bot.reply("show checks", state)
    invalid, state = bot.reply("?", state)
    answer, state = bot.reply("SOLAR-001", state)

    assert "Which site" in clarification
    assert "valid site ID" in invalid
    assert "SOLAR-001" in answer and "0/6 checks complete" in answer
    assert "electrical_isolation" in answer
    assert "awaiting" not in state

def test_approval_followup_uses_prior_site_context(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    state = {}
    prompt, state = bot.reply("commission SOLAR-001", state)
    answer, state = bot.reply("approve by Demo Supervisor", state)
    assert "approval identity" in prompt.lower()
    assert "SOLAR-001" in answer and "NOT eligible" in answer

def test_validation_and_connection_helpers(tmp_path):
    assert normalize_site_id(" solar-001 ") == "SOLAR-001"
    assert is_valid_site_id("solar-001")
    assert not is_valid_site_id("x")
    assert is_valid_check_status(" pass ")
    assert not is_valid_check_status("DONE")
    assert has_evidence(" REPORT-1 ")
    assert not has_evidence("  ")

    with closing(connect_database(tmp_path / "helper.db")) as connection, connection:
        row = connection.execute("SELECT 1 AS value").fetchone()
        assert row["value"] == 1

def test_demo_seeding_is_idempotent_and_covers_all_scenarios(bot):
    assert seed_demo_data(bot.db_path) == 3
    assert seed_demo_data(bot.db_path) == 0

    outcomes = {
        site["site_id"]: bot.evaluate(site["site_id"])
        for site in bot.list_sites()
    }
    assert outcomes["DEMO-PASS"]["eligible"]
    assert not outcomes["DEMO-FAIL"]["eligible"]
    assert outcomes["DEMO-FAIL"]["failed"]
    assert not outcomes["DEMO-PEND"]["eligible"]
    assert outcomes["DEMO-PEND"]["missing"]

def test_demo_seeding_does_not_overwrite_existing_site(bot):
    bot.create_site("DEMO-PASS", "Existing Site")
    check_id = REQUIRED_CHECKS[0][0]
    bot.update_check("DEMO-PASS", check_id, "FAIL", "EXISTING-EVIDENCE")

    assert seed_demo_data(bot.db_path) == 2
    site = next(site for site in bot.list_sites() if site["site_id"] == "DEMO-PASS")
    check = next(row for row in bot.checks("DEMO-PASS") if row["check_id"] == check_id)
    assert site["site_name"] == "Existing Site"
    assert check["status"] == "FAIL"
    assert check["evidence"] == "EXISTING-EVIDENCE"

def test_commissioning_blocked_by_failed_check(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    for check_id, _ in REQUIRED_CHECKS:
        assert bot.update_check("SOLAR-001", check_id, "PASS", f"EVID-{check_id}")[0]
    assert bot.update_check("SOLAR-001", REQUIRED_CHECKS[0][0], "FAIL", "FAIL-REPORT")[0]

    ok, message = bot.commission("SOLAR-001", "Inspector")
    assert not ok
    assert "NOT eligible" in message


@pytest.mark.parametrize("message", [
    "commission SOLAR-001 approve",
    "commission SOLAR-001 approve by",
])
def test_commissioning_requires_named_inline_approval(bot, message):
    bot.create_site("SOLAR-001", "North Ridge")
    for check_id, _ in REQUIRED_CHECKS:
        bot.update_check("SOLAR-001", check_id, "PASS", "EVIDENCE")

    answer, state = bot.reply(message, {})
    assert "approval identity" in answer.lower()
    assert state["awaiting"] == "approval"
    assert bot.list_sites()[0]["commissioned"] == 0


def test_approval_followup_requires_name(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    for check_id, _ in REQUIRED_CHECKS:
        bot.update_check("SOLAR-001", check_id, "PASS", "EVIDENCE")

    _, state = bot.reply("commission SOLAR-001", {})
    answer, state = bot.reply("approve by", state)
    assert "approval identity" in answer.lower()
    assert state["awaiting"] == "approval"
    assert bot.list_sites()[0]["commissioned"] == 0
    answer, _ = bot.reply("approve by Commissioning Supervisor", state)
    assert "SIMULATED" in answer


def test_commissioning_accepts_named_inline_approval(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    for check_id, _ in REQUIRED_CHECKS:
        bot.update_check("SOLAR-001", check_id, "PASS", "EVIDENCE")

    answer, _ = bot.reply("commission SOLAR-001 approved by Inspector", {})
    assert "SIMULATED" in answer
    assert bot.list_sites()[0]["commissioned"] == 1


def test_approval_cannot_commission_a_different_active_site(bot):
    for site_id in ("SOLAR-001", "SOLAR-002"):
        bot.create_site(site_id, site_id)
        for check_id, _ in REQUIRED_CHECKS:
            bot.update_check(site_id, check_id, "PASS", "EVIDENCE")

    _, state = bot.reply("commission SOLAR-001", {})
    _, state = bot.reply("show checks for SOLAR-002", state)
    answer, state = bot.reply("approve by Inspector", state)
    assert "active site changed" in answer.lower()
    assert all(not site["commissioned"] for site in bot.list_sites())
    assert "awaiting" not in state


def test_commission_normalizes_site_id_before_updating(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    for check_id, _ in REQUIRED_CHECKS:
        bot.update_check("SOLAR-001", check_id, "PASS", "EVIDENCE")

    ok, _ = bot.commission(" solar-001 ", "Inspector")
    assert ok
    assert bot.list_sites()[0]["commissioned"] == 1


def test_assistant_closes_database_connections(tmp_path, monkeypatch):
    connections = []
    original_connect = assistant_module.connect_database

    def track_connection(path):
        connection = original_connect(path)
        connections.append(connection)
        return connection

    monkeypatch.setattr(assistant_module, "connect_database", track_connection)
    bot = InspectionAssistant(tmp_path / "closed.db")
    bot.create_site("SOLAR-001", "North Ridge")
    bot.list_sites()
    for connection in connections:
        with pytest.raises(sqlite3.ProgrammingError, match="closed"):
            connection.execute("SELECT 1")
