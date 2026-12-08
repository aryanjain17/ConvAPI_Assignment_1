import pytest
from src.assistant import InspectionAssistant, REQUIRED_CHECKS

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

def test_approval_followup_uses_prior_site_context(bot):
    bot.create_site("SOLAR-001", "North Ridge")
    state = {}
    prompt, state = bot.reply("commission SOLAR-001", state)
    answer, state = bot.reply("approve by Demo Supervisor", state)
    assert "approval identity" in prompt.lower()
    assert "SOLAR-001" in answer and "NOT eligible" in answer
