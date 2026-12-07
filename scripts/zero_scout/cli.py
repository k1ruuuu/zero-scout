from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import yaml

from .tool_policy import load_tool_registry, validate_tool_request
from .report_bundle import FORMATS, build_report, export_report
from .scoring import score_vector
from .static_review import review_python_files
from .host_doctor import inspect_hosts
from .review_archive import export_review_archive
from .mcp_client import ALLOWED, call_local_review

from .assets import load_inventory, summarize, validate_inventory
from .candidates import load_candidates, summarize as summarize_candidates, validate_candidates
from .cleanups import load_cleanups, summarize as summarize_cleanups, validate_cleanups
from .findings import load_findings, render_finding, summarize as summarize_findings, validate_findings
from .graph import load_attack_surface_graph, summarize_graph, validate_attack_surface_graph
from .evidence import load_evidence_bundle, validate_evidence_bundle
from .leads import load_leads, summarize as summarize_leads, validate_leads
from .integrity import validate_engagement_bundle
from .manifest import load_manifest, registry_entries
from .scopes import evaluate_scope, load_scope_snapshot, summarize_scope, validate_scope_snapshot
from .sessions import load_sessions, summarize as summarize_sessions, validate_sessions
from .submissions import load_submissions, summarize as summarize_submissions, validate_submissions
from .state import checkpoint_state, load_engagement_state, mark_phase_complete, record_research_attempt, resume_plan, save_engagement_state, validate_engagement_state
from .surfaces import load_surface_map, summarize as summarize_surfaces, validate_surface_map
from .validate import adapter_files, validate
from .schema_tools import load_yaml
from .triage import classify_candidate, deduplicate_findings, plan_next_research_action
from .validations import load_validations, summarize as summarize_validations, validate_validations

VALIDATORS = {
    "assets": ("validate an asset inventory file", load_inventory, validate_inventory, summarize),
    "scopes": ("validate a scope snapshot file", load_scope_snapshot, validate_scope_snapshot, summarize_scope),
    "evidence": ("validate an evidence bundle", load_evidence_bundle, validate_evidence_bundle, lambda data: "evidence=" + str(len(data.get("evidence") or []))),
    "graph": ("validate an attack surface graph", load_attack_surface_graph, validate_attack_surface_graph, summarize_graph),
    "surfaces": ("validate a surface map file", load_surface_map, validate_surface_map, summarize_surfaces),
    "candidates": ("validate a candidate inventory file", load_candidates, validate_candidates, summarize_candidates),
    "leads": ("validate a source lead inventory file", load_leads, validate_leads, summarize_leads),
    "validations": ("validate a validation record file", load_validations, validate_validations, summarize_validations),
    "sessions": ("validate an access session inventory file", load_sessions, validate_sessions, summarize_sessions),
    "cleanups": ("validate a cleanup record file", load_cleanups, validate_cleanups, summarize_cleanups),
    "submissions": ("validate a submission inventory file", load_submissions, validate_submissions, summarize_submissions),
    "findings": ("validate a finding file", load_findings, validate_findings, summarize_findings),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="zero-scout")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate", help="check registry integrity and boundaries")
    commands.add_parser("list", help="list canonical units and phase ids")
    info = commands.add_parser("info", help="show a canonical unit or phase")
    info.add_argument("identifier")
    for name, (help_text, _, _, _) in VALIDATORS.items():
        sub = commands.add_parser(name, help=help_text)
        sub.add_argument("path")
        if name == "evidence":
            sub.add_argument("--bundle-root", help="verify artifact bytes beneath this evidence bundle directory")
    render_file = commands.add_parser("render", help="render a finding YAML file to Markdown")
    render_file.add_argument("path")
    commands.add_parser("adapters", help="list and verify registered agent adapters")
    triage_file = commands.add_parser("triage", help="classify a candidate using recorded evidence context")
    triage_file.add_argument("path")
    dedup_file = commands.add_parser("dedup", help="group findings by conservative root-cause fingerprint")
    dedup_file.add_argument("path")
    plan_file = commands.add_parser("research-plan", help="suggest a distinct next research step without executing it")
    plan_file.add_argument("path")
    scope_check = commands.add_parser("scope-check", help="evaluate one asset and technique against a scope snapshot")
    scope_check.add_argument("path")
    scope_check.add_argument("target")
    scope_check.add_argument("--type", dest="target_type", required=True, choices=["domain", "subdomain", "hostname", "ip", "url", "api", "repository", "mobile_app", "device", "service"])
    scope_check.add_argument("--technique", default="passive", choices=["passive", "active_read_only", "controlled_state_change", "high_impact_validation"])
    state_file = commands.add_parser("state-validate", help="validate a resumable engagement state file")
    state_file.add_argument("path")
    resume_file = commands.add_parser("resume", help="show the safe resume point for an engagement state file")
    resume_file.add_argument("path")
    checkpoint_file = commands.add_parser("checkpoint", help="save a phase-step checkpoint and preserve references")
    checkpoint_file.add_argument("path")
    checkpoint_file.add_argument("phase")
    checkpoint_file.add_argument("step")
    checkpoint_file.add_argument("result", choices=["completed", "skipped", "blocked"])
    checkpoint_file.add_argument("--evidence-ref", action="append", default=[])
    checkpoint_file.add_argument("--finding-ref", action="append", default=[])
    complete_file = commands.add_parser("phase-complete", help="mark a runtime phase complete in engagement state")
    complete_file.add_argument("path")
    complete_file.add_argument("phase")
    research_record = commands.add_parser("research-record", help="append a research attempt to engagement state")
    research_record.add_argument("state_path")
    research_record.add_argument("attempt_path")
    tool_check = commands.add_parser("tool-check", help="check a tool request against scope, authorization, and integration policy")
    tool_check.add_argument("path")
    engagement_check = commands.add_parser("engagement-validate", help="validate cross-record references in an engagement bundle")
    engagement_check.add_argument("path")

    report = commands.add_parser("report-export", help="export a consolidated local review draft")
    report.add_argument("path")
    report.add_argument("--format", choices=FORMATS, required=True)
    report.add_argument("--output", required=True)
    report.add_argument("--bundle-root")
    score = commands.add_parser("cvss", help="calculate a supplied CVSS 3.1 or 4.0 vector")
    score.add_argument("vector")

    static_review = commands.add_parser("static-review", help="review explicitly selected owned Python source files locally")
    static_review.add_argument("root")
    static_review.add_argument("files", nargs="+")
    static_review.add_argument("--authorization-ref", required=True)
    commands.add_parser("host-doctor", help="inspect local CLI presence and repository layout; not a runtime smoke test")

    archive = commands.add_parser("report-archive", help="package explicitly selected reviewed local artifacts")
    archive.add_argument("path")
    archive.add_argument("--bundle-root", required=True)
    archive.add_argument("--evidence-id", action="append", required=True)
    archive.add_argument("--output", required=True)
    local_mcp = commands.add_parser("mcp-local", help="call a fixed local review MCP tool")
    local_mcp.add_argument("tool", choices=sorted(ALLOWED))
    local_mcp.add_argument("path", help="JSON or YAML tool arguments")

    args = parser.parse_args(argv)
    data = load_manifest()

    if args.command in {"report-archive", "mcp-local"}:
        try:
            payload = load_yaml(args.path)
            if args.command == "report-archive":
                export_review_archive(payload, Path(args.bundle_root), args.evidence_id, Path(args.output))
                print("OK: local review archive exported")
                return 0
            result = call_local_review(args.tool, payload)
            print(json.dumps(result, indent=2))
            return 0 if result["ok"] else 1
        except (OSError, ValueError, TypeError, KeyError, ImportError, yaml.YAMLError) as exc:
            print(f"ERROR {exc}", file=sys.stderr)
            return 1

    if args.command == "host-doctor":
        print(json.dumps(inspect_hosts(), indent=2))
        return 0
    if args.command == "static-review":
        try:
            result = review_python_files(Path(args.root), args.files, authorization_ref=args.authorization_ref)
            print(json.dumps(result, indent=2))
        except (OSError, ValueError) as exc:
            print(f"ERROR {exc}", file=sys.stderr)
            return 1
        return 0

    if args.command in {"report-export", "cvss"}:
        try:
            if args.command == "cvss":
                print(json.dumps(score_vector(args.vector), indent=2))
            else:
                bundle = load_yaml(args.path)
                report_data = build_report(bundle, bundle_root=Path(args.bundle_root) if args.bundle_root else None)
                export_report(report_data, Path(args.output), args.format)
                print("OK: review draft exported")
        except (OSError, ValueError, TypeError, KeyError, ImportError, yaml.YAMLError) as exc:
            print(f"ERROR {exc}", file=sys.stderr)
            return 1
        return 0

    if args.command == "engagement-validate":
        payload = load_yaml(args.path)
        errors = validate_engagement_bundle(payload)
        if errors:
            for error in errors:
                print(f"ERROR {error}", file=sys.stderr)
            return 1
        print("OK: engagement record references are consistent")
        return 0

    if args.command == "tool-check":
        payload = load_yaml(args.path)
        result = validate_tool_request(
            payload.get("request") or {},
            scope_decision=payload.get("scope_decision") or {},
            authorization=payload.get("authorization") or {},
            registry=load_tool_registry(),
        )
        print(yaml.safe_dump(result, sort_keys=False), end="")
        return 0 if result.get("allowed") else 1

    if args.command == "scope-check":
        snapshot = load_scope_snapshot(args.path)
        errors = validate_scope_snapshot(snapshot)
        if errors:
            for error in errors:
                print(f"ERROR {error}", file=sys.stderr)
            return 1
        result = evaluate_scope(snapshot, args.target, target_type=args.target_type, technique=args.technique)
        print(yaml.safe_dump(result, sort_keys=False), end="")
        return 0

    if args.command == "evidence":
        payload = load_evidence_bundle(args.path)
        errors = validate_evidence_bundle(payload, bundle_root=args.bundle_root)
        if errors:
            for error in errors:
                print(f"ERROR {error}", file=sys.stderr)
            return 1
        print("OK: evidence bundle integrity metadata is valid")
        return 0

    if args.command == "triage":
        payload = load_yaml(args.path)
        result = classify_candidate(payload.get("candidate") or {}, payload.get("context") or {})
        print(yaml.safe_dump(result, sort_keys=False), end="")
        return 0

    if args.command == "dedup":
        payload = load_yaml(args.path)
        result = deduplicate_findings(payload.get("findings") or [])
        print(yaml.safe_dump(result, sort_keys=False), end="")
        return 0

    if args.command == "research-plan":
        payload = load_yaml(args.path)
        result = plan_next_research_action(
            scope_status=payload.get("scope_status", "uncertain"),
            authorized_techniques=payload.get("authorized_techniques") or [],
            available_techniques=payload.get("available_techniques") or [],
            attempts=payload.get("attempts") or payload.get("research_attempts") or [],
        )
        print(yaml.safe_dump(result, sort_keys=False), end="")
        return 0

    if args.command == "state-validate":
        errors = validate_engagement_state(load_engagement_state(args.path))
        if errors:
            for error in errors:
                print(f"ERROR {error}", file=sys.stderr)
            return 1
        print("OK: engagement state is valid")
        return 0

    if args.command == "resume":
        state = load_engagement_state(args.path)
        errors = validate_engagement_state(state)
        if errors:
            for error in errors:
                print(f"ERROR {error}", file=sys.stderr)
            return 1
        print(yaml.safe_dump(resume_plan(state), sort_keys=False), end="")
        return 0

    if args.command == "checkpoint":
        state = load_engagement_state(args.path)
        updated = checkpoint_state(
            state,
            phase=args.phase,
            step=args.step,
            result=args.result,
            evidence_refs=args.evidence_ref,
            finding_refs=args.finding_ref,
        )
        save_engagement_state(args.path, updated)
        print(f"OK: checkpoint saved for {args.phase}:{args.step}")
        return 0

    if args.command == "phase-complete":
        state = load_engagement_state(args.path)
        updated = mark_phase_complete(state, args.phase)
        save_engagement_state(args.path, updated)
        print(f"OK: phase {args.phase} marked complete")
        return 0

    if args.command == "research-record":
        state = load_engagement_state(args.state_path)
        attempt = load_yaml(args.attempt_path)
        updated = record_research_attempt(state, attempt)
        save_engagement_state(args.state_path, updated)
        print("OK: research attempt recorded")
        return 0

    if args.command in VALIDATORS:
        _, loader, validator, summarizer = VALIDATORS[args.command]
        payload = loader(args.path)
        errors = validator(payload)
        if errors:
            for error in errors:
                print(f"ERROR {error}", file=sys.stderr)
            return 1
        print(f"OK: {summarizer(payload)}")
        return 0

    if args.command == "validate":
        errors = validate()
        if errors:
            for error in errors:
                print(f"ERROR {error}", file=sys.stderr)
            print(f"{len(errors)} validation error(s)", file=sys.stderr)
            return 1
        print("OK: registry, references, contracts, and boundaries are valid")
        return 0

    if args.command == "list":
        for group, item in registry_entries(data):
            print(f"{item['id']:<32} {group:<10} {item.get('path', '')}")
        for phase in data.get("phases") or []:
            print(f"{phase['id']:<32} phase      {phase['name']} ({phase['status']})")
        return 0

    if args.command == "render":
        payload = load_findings(args.path)
        try:
            print(render_finding(payload), end="")
        except ValueError as exc:
            print(f"ERROR {exc}", file=sys.stderr)
            return 1
        return 0

    if args.command == "adapters":
        errors = [err for err in validate() if any(a.get("path", "") in err for a in data.get("adapters") or [])]
        for adapter in data.get("adapters") or []:
            print(f"{adapter['id']:<14} {adapter['mechanism']:<18} {adapter['path']}")
        if errors:
            for error in errors:
                print(f"ERROR {error}", file=sys.stderr)
            return 1
        return 0

    if args.command == "info":
        for _, item in registry_entries(data):
            if item.get("id") == args.identifier:
                for key, value in item.items():
                    print(f"{key}: {value}")
                return 0
        for phase in data.get("phases") or []:
            if phase.get("id") == args.identifier or phase.get("name") == args.identifier:
                for key, value in phase.items():
                    print(f"{key}: {value}")
                return 0
        if args.identifier in adapter_files():
            print(f"path: {args.identifier}")
            return 0
        print(f"unknown identifier: {args.identifier}", file=sys.stderr)
        return 1

    parser.error("unknown command")
    return 2
