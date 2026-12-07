from zero_scout.state import (
    checkpoint_state,
    mark_phase_complete,
    resume_plan,
    record_research_attempt,
    save_engagement_state,
    validate_engagement_state,
)

STATE = {
    "engagement_id": "ENG-001",
    "program": "Example Program",
    "authorization_ref": "AUTH-001",
    "scope_snapshot_ref": "SCOPE-001",
    "created_at": "2026-12-07T10:00:00Z",
    "updated_at": "2026-12-07T10:00:00Z",
    "current_phase": "P02",
    "phase_status": {"P01": "completed", "P02": "in_progress"},
    "step_status": {"P02:R01": "completed"},
    "evidence_refs": ["E-001"],
    "finding_refs": [],
    "last_checkpoint": {
        "phase": "P02",
        "step": "R01",
        "result": "completed",
        "timestamp": "2026-12-07T10:00:00Z",
    },
}


def test_valid_engagement_state_passes():
    assert validate_engagement_state(STATE) == []


def test_resume_plan_continues_from_first_incomplete_step():
    result = resume_plan(STATE)
    assert result["action"] == "resume_phase"
    assert result["phase"] == "P02"
    assert result["next_step"] == "R02"
    assert result["preserve_evidence_refs"] == ["E-001"]


def test_blocked_phase_requires_clarification():
    state = dict(STATE)
    state["phase_status"] = dict(STATE["phase_status"], P02="blocked")
    result = resume_plan(state)
    assert result["action"] == "clarify_before_resume"


def test_completed_p03_unlocks_p04_and_optional_p05():
    state = dict(STATE)
    state["current_phase"] = "P03"
    state["phase_status"] = {"P01": "completed", "P02": "completed", "P03": "completed"}
    result = resume_plan(state)
    assert result["action"] == "continue_with_eligible_phases"
    assert {"P04", "P05"} <= set(result["eligible_phases"])


def test_checkpoint_preserves_evidence_and_adds_new_refs():
    updated = checkpoint_state(
        STATE,
        phase="P02",
        step="R02",
        result="completed",
        timestamp="2026-12-07T11:00:00Z",
        evidence_refs=["E-002"],
    )
    assert updated["evidence_refs"] == ["E-001", "E-002"]
    assert updated["step_status"]["P02:R02"] == "completed"
    assert STATE["evidence_refs"] == ["E-001"]


def test_mark_phase_complete_and_atomic_save(tmp_path):
    updated = mark_phase_complete(STATE, "P02", "2026-12-07T12:00:00Z")
    assert updated["phase_status"]["P02"] == "completed"
    destination = tmp_path / "state.yaml"
    save_engagement_state(destination, updated)
    assert destination.is_file()
    assert validate_engagement_state(updated) == []



def test_research_attempt_is_persisted_for_adaptive_resume():
    attempt = {
        "id": "TRY-001",
        "hypothesis_id": "C-001",
        "technique": "read_only_compare",
        "variant": "default",
        "outcome": "rejected",
        "attempted_at": "2026-12-07T13:00:00Z",
        "evidence_refs": ["E-001"],
    }
    updated = record_research_attempt(STATE, attempt)
    assert updated["research_attempts"] == [attempt]
    assert updated["updated_at"] == "2026-12-07T13:00:00Z"
    assert STATE.get("research_attempts") is None


def test_research_attempt_rejects_secret_fields():
    attempt = {
        "id": "TRY-002",
        "hypothesis_id": "C-001",
        "technique": "read_only_compare",
        "variant": "default",
        "outcome": "rejected",
        "attempted_at": "2026-12-07T13:00:00Z",
        "metadata": {"api_key": "must-not-be-stored"},
    }
    try:
        record_research_attempt(STATE, attempt)
    except ValueError as exc:
        assert "forbidden field" in str(exc)
    else:
        raise AssertionError("secret field should be rejected")
