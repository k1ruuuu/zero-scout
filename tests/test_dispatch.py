import yaml

from helpers import run_cli
from zero_scout.dispatch import build_plan
from zero_scout.validate import load_yaml_file, read_text


def request(start="P01", end="P10"):
    return {"schema_version": 1, "authorization_ref": "engagement:plan", "start": start, "end": end}


def test_dry_run_plan_follows_registered_transitions():
    plan = build_plan(request())
    assert plan["execution"] is False
    assert plan["tools_invoked"] == [] and plan["targets_contacted"] == []
    assert plan["authorization_granted"] is False
    path = [(step["from"], step["to"]) for step in plan["path"]]
    assert ("P03", "P04") in path and ("P03", "P05") in path
    assert ("P04", "P06") in path and ("P09", "P10") in path
    assert any(step["via"] == "zs.workflow.correlation" for step in plan["path"])


def test_dry_run_plan_accepts_single_branch():
    plan = build_plan(request("P04", "P06"))
    assert [(step["from"], step["to"]) for step in plan["path"]] == [("P04", "P06")]


def test_invalid_request_is_rejected():
    for bad in ({**request(), "end": "P99"}, {**request(), "authorization_ref": ""}):
        try:
            build_plan(bad)
        except ValueError:
            continue
        raise AssertionError("invalid plan request was accepted")


def test_dispatch_workflow_is_registered():
    ids = {row["id"] for row in load_yaml_file(".agents/manifest.yaml")["workflows"]}
    assert "zs.workflow.dispatch" in ids
    workflow = yaml.safe_load(read_text("workflows/dispatch.yaml"))
    assert workflow["source_of_truth"] == "zs.graph.phases"
    assert [step["id"] for step in workflow["steps"]] == ["D01", "D02", "D03"]


def test_cli_dispatch(tmp_path):
    source = tmp_path / "plan.yaml"
    source.write_text(yaml.safe_dump(request()), encoding="utf-8")
    result = run_cli("dispatch", str(source))
    assert result.returncode == 0, result.stderr
    assert '"execution": false' in result.stdout
