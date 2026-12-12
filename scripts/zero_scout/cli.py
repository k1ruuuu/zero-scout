from __future__ import annotations

import argparse
import json
from pathlib import Path
import sqlite3
import sys

import yaml

from .advisory import load as load_advisory, refresh as refresh_advisory
from .benchmark import load as load_benchmark, protocol as benchmark_protocol
from .burp_native import connect as connect_burp
from .dedup import deduplicate, load_inventory as load_dedup
from .engagement import record as record_memory, resume as resume_memory
from .hunt_engine import generate as generate_hunt, load as load_hunt
from .installer import build as build_installer, load_plan as load_installer
from .dispatch import build_plan
from .documents import VALIDATORS
from .findings import DEFAULT_REPORT_STYLE, REPORT_STYLES, load_findings, render_finding
from .evaluation import score as score_evaluation, compare as compare_evaluation
from .evaluation_online import load_cases as load_online_cases, run as run_online_evaluation
from .graph import build_graph, load_bundle
from .local_input import read_local_yaml
from .manifest import load_manifest, registry_entries
from .online import fetch
from .mcp_metadata import inspect_config
from .live_dispatch import execute as run_workflow, load_request
from .reports import harvest as harvest_reports, ingest as ingest_reports, load as load_reports
from .review import review_bundle
from .route_coverage import MAX_IMPORTS, compare_routes, openapi_routes
from .scope import evaluate_scope
from .state import read_checkpoint, save_checkpoint, serialize
from .validate import adapter_files, validate
from .versions import audit_versions
from .tool_deps import load as load_deps, resolve as resolve_deps
from .tool_inventory import load_catalog, validate_catalog, inventory
from .tool_normalize import load_json, normalize as normalize_findings
from .tool_permissions import grant as grant_permission, list_grants, allows
from .tool_select import load as load_selection, select as select_tools
from .tool_review import environment_details, review_records
from .tool_resources import verify_resources
from .tool_audit import append_review, attest_audit, verify_audit
from .tool_actions import apply as apply_actions, load_plan
from .tool_assurance import doctor, diff_reviews, review_sbom
from .tool_hosts import check_hosts, load_config as load_hosts
from .tool_mcp import guarded_call, load_config as load_mcp
from .tool_verify import load_declarations, verify_release_declarations


def _source(path, url, loader=read_local_yaml):
    if url:
        return fetch(url)
    if path is None:
        raise ValueError("provide a path or --url")
    return loader(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="zero-scout")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("mcp-config-review", help="inspect local MCP declaration metadata without connecting").add_argument("path", type=Path)
    burp_native = commands.add_parser("burp-native", help="inspect and call a locally declared Burp MCP server")
    burp_native.add_argument("config", type=Path)
    burp_native.add_argument("--scope", required=True)
    burp_native.add_argument("--permission-db", type=Path)
    burp_native.add_argument("--call")
    burp_native.add_argument("--arguments", default="{}")
    advisory = commands.add_parser("advisory-refresh", help="normalize advisories from a path or URL")
    advisory.add_argument("path", type=Path, nargs="?")
    advisory.add_argument("--url")
    reports = commands.add_parser("reports-corpus", help="normalize disclosed reports from a path or URL")
    reports.add_argument("path", type=Path, nargs="?")
    reports.add_argument("--url")
    harvest = commands.add_parser("reports-harvest", help="run operator-supplied harvest actions")
    harvest.add_argument("path", type=Path, nargs="?")
    harvest.add_argument("--url")
    harvest.add_argument("--execute", action="store_true")
    harvest.add_argument("--permission-db", type=Path)
    benchmark = commands.add_parser("benchmark-protocol", help="verify supplied independent benchmark artifacts")
    benchmark.add_argument("cases", type=Path)
    benchmark.add_argument("answers", type=Path)
    benchmark.add_argument("predictions", type=Path)
    benchmark.add_argument("--holdout", type=float, default=0.25)
    evaluation = commands.add_parser("eval-score", help="score evidence review decisions from files or URLs")
    evaluation.add_argument("cases", type=Path, nargs="?")
    evaluation.add_argument("answers", type=Path, nargs="?")
    evaluation.add_argument("predictions", type=Path, nargs="?")
    evaluation.add_argument("--cases-url")
    evaluation.add_argument("--answers-url")
    evaluation.add_argument("--predictions-url")
    evaluation.add_argument("--compare", type=Path, help="compare a second prediction set on identical cases")
    online_eval = commands.add_parser("eval-online", help="generate predictions through an AI endpoint and score")
    online_eval.add_argument("cases")
    online_eval.add_argument("answers", type=Path)
    online_eval.add_argument("--endpoint", required=True)
    online_eval.add_argument("--model", required=True)
    online_eval.add_argument("--api-key-env")
    commands.add_parser("tools-doctor", help="self-check Zero-Scout runtime online-capable")
    difference = commands.add_parser("tools-review-diff", help="compare local software review declarations")
    difference.add_argument("before", type=Path)
    difference.add_argument("after", type=Path)
    commands.add_parser("tools-sbom-review", help="summarize a supplied local CycloneDX JSON inventory").add_argument("path", type=Path)
    audit_save = commands.add_parser("tools-audit-save", help="append a local software review summary")
    audit_save.add_argument("database", type=Path)
    audit_save.add_argument("path", type=Path)
    audit_save.add_argument("--expected-revision", type=int, required=True)
    audit_verify = commands.add_parser("tools-audit-verify", help="verify local review history and optional external anchor")
    audit_verify.add_argument("database", type=Path)
    audit_verify.add_argument("--expected-head")
    audit_verify.add_argument("--attestation", type=Path)
    audit_verify.add_argument("--hmac-key-file", type=Path)
    attest = commands.add_parser("tools-audit-attest", help="sign the current audit head")
    attest.add_argument("database", type=Path)
    attest.add_argument("--hmac-key-file", required=True, type=Path)
    attest.add_argument("--attestation", type=Path)
    commands.add_parser("tools-resources-check", help="verify local documentation and evidence digests").add_argument("path", type=Path)
    commands.add_parser("tools-environment", help="report local environment metadata only")
    commands.add_parser("tools-review", help="validate and summarize supplied software review declarations").add_argument("path", type=Path)
    catalog = commands.add_parser("tools-list", help="read descriptive tool catalog from path or URL")
    catalog.add_argument("--url")
    commands.add_parser("tools-inventory", help="check PATH presence without executing tools")
    verify = commands.add_parser("tools-verify", help="check release declarations from a path or URL")
    verify.add_argument("path", type=Path, nargs="?")
    verify.add_argument("--url")
    apply_cmd = commands.add_parser("tools-apply", help="apply operator-supplied tool actions under permission control")
    apply_cmd.add_argument("path", type=Path)
    apply_cmd.add_argument("--execute", action="store_true")
    apply_cmd.add_argument("--permission-db", type=Path)
    apply_cmd.add_argument("--state", type=Path)
    burp = commands.add_parser("tools-burp", help="call an operator-configured Burp MCP server")
    burp.add_argument("config", type=Path)
    burp.add_argument("--scope", required=True)
    burp.add_argument("--permission-db", type=Path)
    call = burp.add_mutually_exclusive_group(required=True)
    call.add_argument("--list", action="store_true")
    call.add_argument("--call")
    burp.add_argument("--arguments", default="{}")
    hosts = commands.add_parser("hosts-check", help="check configured host discovery without model reasoning")
    hosts.add_argument("config", type=Path)
    hosts.add_argument("--scope", required=True)
    hosts.add_argument("--permission-db", type=Path)
    deps = commands.add_parser("tools-deps", help="resolve tool dependencies from a path or URL")
    deps.add_argument("path", type=Path, nargs="?")
    deps.add_argument("--url")
    selection = commands.add_parser("tools-select", help="select catalog tools from declared categories")
    selection.add_argument("path", type=Path)
    selection.add_argument("--permission-db", type=Path)
    normalization = commands.add_parser("tools-normalize", help="normalize scanner output to the finding schema")
    normalization.add_argument("path", type=Path, nargs="?")
    normalization.add_argument("--url")
    normalization.add_argument("--mapping", required=True, type=Path)
    permission = commands.add_parser("tools-permission", help="manage local tool permissions")
    permission.add_argument("database", type=Path)
    action = permission.add_mutually_exclusive_group(required=True)
    action.add_argument("--grant", type=Path)
    action.add_argument("--check", nargs=3, metavar=("TOOL", "ACTION", "SCOPE"))
    action.add_argument("--list", action="store_true")
    commands.add_parser("dispatch", help="resolve a phase path without executing anything").add_argument("path", type=Path)
    workflow = commands.add_parser("workflow-run", help="plan phases or execute a read-only local evidence review")
    workflow.add_argument("request", type=Path)
    workflow.add_argument("actions", type=Path)
    workflow.add_argument("--execute", action="store_true")
    workflow.add_argument("--permission-db", type=Path)
    memory = commands.add_parser("engagement", help="append or resume local engagement memory")
    memory.add_argument("database", type=Path)
    mode = memory.add_mutually_exclusive_group(required=True)
    mode.add_argument("--record", type=Path)
    mode.add_argument("--resume", action="store_true")
    memory.add_argument("--after", type=int, default=0)
    memory.add_argument("--event")
    installer = commands.add_parser("hosts-install", help="apply multi-host installer plans")
    installer.add_argument("path", type=Path)
    installer.add_argument("--execute", action="store_true")
    installer.add_argument("--permission-db", type=Path)
    hunt = commands.add_parser("hunt-generate", help="generate hypotheses from a surface map path or URL")
    hunt.add_argument("path", type=Path, nargs="?")
    hunt.add_argument("--url")
    commands.add_parser("validate", help="check registry integrity and boundaries")
    commands.add_parser("list", help="list canonical units and phase ids")
    info = commands.add_parser("info", help="show a canonical unit or phase")
    info.add_argument("identifier")
    for name, (help_text, _, _, _) in VALIDATORS.items():
        sub = commands.add_parser(name, help=help_text)
        sub.add_argument("path")
    render_file = commands.add_parser("render", help="render a finding YAML file to Markdown")
    render_file.add_argument("path")
    format_options = render_file.add_mutually_exclusive_group()
    format_options.add_argument(
        "--style", choices=REPORT_STYLES, type=str.lower, default=DEFAULT_REPORT_STYLE,
        help="report layout (default: %(default)s)",
    )
    format_options.add_argument("--ask-style", action="store_true", help="ask which report layout to use")
    routes = commands.add_parser("route-coverage", help="compare local registered and reviewed routes")
    routes.add_argument("path", type=Path)
    routes.add_argument("--openapi", action="append", nargs=2, default=[], metavar=("SERVICE", "FILE"),
                        help="add operations from a local OpenAPI 3.0 or 3.1 file; repeat for multiple files")
    routes.add_argument("--openapi-mount", action="append", nargs=3, default=[],
                        metavar=("SERVICE", "PREFIX", "FILE"), help="add OpenAPI operations under a declared mount")
    routes.add_argument("--inventory", action="append", type=Path, default=[], metavar="FILE",
                        help="merge another route coverage file from the same deployment")
    commands.add_parser("dedup", help="fingerprint findings for duplicate review").add_argument("path", type=Path)
    commands.add_parser("adapters", help="list and verify registered agent adapters")
    commands.add_parser("versions", help="check component and adapter version compatibility")
    commands.add_parser("graph", help="build an attack surface graph from a review bundle").add_argument("path", type=Path)
    for name, text in (
        ("scope-check", "evaluate scope metadata from a path or URL"),
        ("review-bundle", "check an evidence bundle and its references"),
    ):
        commands.add_parser(name, help=text).add_argument("path", type=Path)
    save = commands.add_parser("state-save", help="append a local review checkpoint")
    save.add_argument("database", type=Path)
    save.add_argument("path", type=Path)
    save.add_argument("--expected-revision", required=True, type=int)
    resume = commands.add_parser("state-resume", help="read and verify a saved review checkpoint")
    resume.add_argument("database", type=Path)
    resume.add_argument("--revision", type=int)
    output = resume.add_mutually_exclusive_group()
    output.add_argument("--evidence-id", help="write the selected saved evidence bytes to stdout")
    output.add_argument("--checkpoint-input", action="store_true", help="output an editable state-save input")

    args = parser.parse_args(argv)
    try:
        return dispatch(args)
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        message = f"invalid YAML at line {mark.line + 1}" if mark is not None else "invalid YAML"
    except (UnicodeError, RecursionError):
        message = "invalid text encoding or excessive document nesting"
    except (OSError, sqlite3.Error, ValueError) as exc:
        message = str(exc)
    print(f"ERROR {message}", file=sys.stderr)
    return 1


def dispatch(args: argparse.Namespace) -> int:
    if args.command == "route-coverage":
        imports = [(service, "/", path) for service, path in args.openapi] + args.openapi_mount
        if len(imports) + len(args.inventory) > MAX_IMPORTS:
            raise ValueError(f"route coverage accepts at most {MAX_IMPORTS} additional files")
        imported = [route for service, prefix, path in imports
                    for route in openapi_routes(read_local_yaml(path), service, prefix=prefix)]
        result = compare_routes(read_local_yaml(args.path), imported=imported,
                                inventories=tuple(read_local_yaml(path) for path in args.inventory))
        print(json.dumps(result, indent=2))
        return 0 if result["complete"] else 1
    if args.command == "mcp-config-review":
        print(json.dumps(inspect_config(args.path), sort_keys=True))
        return 0
    if args.command == "eval-score":
        cases = _source(args.cases, args.cases_url)
        answers = _source(args.answers, args.answers_url)
        predictions = _source(args.predictions, args.predictions_url)
        result = (compare_evaluation(cases, answers, predictions, read_local_yaml(args.compare))
                  if args.compare else score_evaluation(cases, answers, predictions))
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "eval-online":
        cases = load_online_cases(args.cases)
        answers = read_local_yaml(args.answers)
        result = run_online_evaluation(cases, answers, endpoint=args.endpoint,
                                       model=args.model, api_key_env=args.api_key_env)
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "tools-doctor":
        report = doctor()
        print(json.dumps(report, sort_keys=True))
        return 0 if report["status"] == "passed" else 1
    if args.command == "tools-review-diff":
        print(json.dumps(diff_reviews(read_local_yaml(args.before), read_local_yaml(args.after)), sort_keys=True))
        return 0
    if args.command == "tools-sbom-review":
        print(json.dumps(review_sbom(args.path), sort_keys=True))
        return 0
    if args.command == "tools-audit-save":
        print(json.dumps(append_review(args.database, read_local_yaml(args.path), expected_revision=args.expected_revision), sort_keys=True))
        return 0
    if args.command == "tools-audit-attest":
        result = attest_audit(args.database, key=args.hmac_key_file.read_bytes(), attestation_path=args.attestation)
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "tools-audit-verify":
        key = args.hmac_key_file.read_bytes() if args.hmac_key_file else None
        result = verify_audit(args.database, args.expected_head,
                              attestation_path=args.attestation, key=key)
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "tools-resources-check":
        print(json.dumps(verify_resources(read_local_yaml(args.path), args.path.parent), sort_keys=True))
        return 0
    if args.command == "tools-environment":
        print(json.dumps(environment_details(), sort_keys=True))
        return 0
    if args.command == "tools-review":
        print(json.dumps(review_records(read_local_yaml(args.path)), sort_keys=True))
        return 0
    if args.command == "tools-list":
        catalog = fetch(args.url) if args.url else load_catalog()
        errors = validate_catalog(catalog)
        if errors:
            raise ValueError("; ".join(errors))
        print(json.dumps(catalog, sort_keys=True))
        return 0
    if args.command == "tools-inventory":
        print(json.dumps(inventory(), sort_keys=True))
        return 0
    if args.command == "dispatch":
        print(json.dumps(build_plan(read_local_yaml(args.path)), sort_keys=True))
        return 0
    if args.command == "burp-native":
        result = connect_burp(args.config, scope=args.scope, permission_db=args.permission_db,
                              call=args.call, arguments=json.loads(args.arguments))
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "advisory-refresh":
        result = refresh_advisory(_source(args.path, args.url, load_advisory))
        result["network_access"] = bool(args.url)
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "reports-corpus":
        result = ingest_reports(_source(args.path, args.url, load_reports))
        result["network_access"] = bool(args.url)
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "reports-harvest":
        if args.execute and args.url:
            raise ValueError("remote action recipes cannot execute; use a reviewed local plan")
        payload = _source(args.path, args.url, load_reports)
        print(json.dumps(harvest_reports(payload, db=args.permission_db,
                                         execute=args.execute), sort_keys=True))
        return 0
    if args.command == "benchmark-protocol":
        print(json.dumps(benchmark_protocol(load_benchmark(args.cases), load_benchmark(args.answers),
                                           load_benchmark(args.predictions), holdout=args.holdout), sort_keys=True))
        return 0
    if args.command == "engagement":
        if args.record:
            result = record_memory(args.database, read_local_yaml(args.record))
        else:
            result = resume_memory(args.database, after=args.after, event=args.event)
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "hosts-install":
        result = build_installer(load_installer(args.path), db=args.permission_db, execute=args.execute)
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "hunt-generate":
        print(json.dumps(generate_hunt(_source(args.path, args.url, load_hunt)), sort_keys=True))
        return 0
    if args.command == "workflow-run":
        print(json.dumps(run_workflow(load_request(args.request), read_local_yaml(args.actions),
                                      db=args.permission_db, run=args.execute, root=args.actions.parent), sort_keys=True))
        return 0
    if args.command == "tools-apply":
        result = apply_actions(load_plan(args.path), db=args.permission_db,
                               execute=args.execute, state=args.state)
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "tools-burp":
        config = load_mcp(args.config)
        if args.list:
            if args.permission_db is None or not allows(args.permission_db, "burpsuite", "mcp-call", args.scope):
                raise ValueError("permission denied for burpsuite/mcp-call")
            from .tool_mcp import MCPClient

            with MCPClient(config) as client:
                result = {"tools": client.tools(), "host_config_changed": False}
        else:
            result = guarded_call(config, db=args.permission_db, scope=args.scope,
                                  name=args.call, arguments=json.loads(args.arguments))
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "hosts-check":
        print(json.dumps(check_hosts(load_hosts(args.config), db=args.permission_db,
                                     scope=args.scope), sort_keys=True))
        return 0
    if args.command == "tools-permission":
        if args.grant:
            result = grant_permission(args.database, read_local_yaml(args.grant))
        elif args.check:
            result = {"allowed": allows(args.database, *args.check)}
        else:
            result = {"grants": list_grants(args.database)}
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.command == "tools-deps":
        print(json.dumps(resolve_deps(_source(args.path, args.url, load_deps)), sort_keys=True))
        return 0
    if args.command == "tools-select":
        print(json.dumps(select_tools(load_selection(args.path), db=args.permission_db), sort_keys=True))
        return 0
    if args.command == "tools-normalize":
        source = fetch(args.url) if args.url else load_json(args.path)
        print(json.dumps(normalize_findings(source, read_local_yaml(args.mapping)), sort_keys=True))
        return 0
    if args.command == "tools-verify":
        result = verify_release_declarations(_source(args.path, args.url, load_declarations))
        print(json.dumps(result, sort_keys=True))
        return 0 if result["status"] == "owner-declaration-checked" else 1
    if args.command == "scope-check":
        print(json.dumps(evaluate_scope(read_local_yaml(args.path)), sort_keys=True))
        return 0
    if args.command == "review-bundle":
        normalized, _ = review_bundle(read_local_yaml(args.path), args.path.parent)
        print(serialize(normalized))
        return 0
    if args.command == "state-save":
        checkpoint = save_checkpoint(args.database, read_local_yaml(args.path), args.path.parent,
                                     expected_revision=args.expected_revision)
        print(json.dumps({key: checkpoint[key] for key in ("engagement_id", "revision", "saved_at")}))
        return 0
    if args.command == "state-resume":
        checkpoint = read_checkpoint(args.database, args.revision, evidence_id=args.evidence_id)
        if isinstance(checkpoint, bytes):
            sys.stdout.buffer.write(checkpoint)
        elif args.checkpoint_input:
            print(serialize({key: checkpoint[key] for key in ("state_version", "engagement_id", "progress", "bundle")}))
        else:
            print(serialize(checkpoint))
        return 0

    data = load_manifest()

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

    if args.command == "dedup":
        errors, result = deduplicate(load_dedup(args.path))
        if errors:
            for error in errors:
                print(f"ERROR {error}", file=sys.stderr)
            return 1
        print(json.dumps(result, sort_keys=True))
        return 0

    if args.command == "render":
        payload = load_findings(args.path)
        style = args.style
        if args.ask_style:
            print("Report style [HackerOne / Bugcrowd / YesWeHack] (default: HackerOne): ",
                  file=sys.stderr, end="", flush=True)
            choice = sys.stdin.readline()
            if not choice:
                raise ValueError("no report style supplied on stdin")
            style = choice.strip().lower() or DEFAULT_REPORT_STYLE
        print(render_finding(payload, style=style), end="")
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

    if args.command == "graph":
        bundle = load_bundle(args.path)
        try:
            result = build_graph(bundle.get("documents", bundle) if isinstance(bundle, dict) else bundle)
        except ValueError as exc:
            print(f"ERROR {exc}", file=sys.stderr)
            return 1
        print(json.dumps(result, sort_keys=True))
        return 0

    if args.command == "versions":
        errors, rows = audit_versions()
        for identifier, group, version in rows:
            print(f"{identifier:<36} {group:<10} {version}")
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

    raise ValueError("unknown command")
