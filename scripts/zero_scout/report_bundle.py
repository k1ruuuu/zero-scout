from __future__ import annotations

import html
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

from .evidence import validate_evidence_bundle
from .findings import validate_findings
from .validations import validate_validations
from .scoring import score_vector

SEVERITIES = ("critical", "high", "medium", "low", "informational")
FORMATS = ("md", "json", "html", "pdf", "docx")


def _records(value: Any, key: str) -> list[dict]:
    if not isinstance(value, dict) or not isinstance(value.get(key), list):
        raise ValueError(f"{key} must be a list inside a mapping")
    records = value[key]
    if any(not isinstance(item, dict) for item in records):
        raise ValueError(f"{key} contains a non-mapping record")
    if any(not isinstance(item.get("id"), str) or not item["id"].strip() for item in records):
        raise ValueError(f"{key} requires non-empty string IDs")
    if len({item["id"] for item in records}) != len(records):
        raise ValueError(f"{key} contains duplicate IDs")
    return records


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "\n".join("- " + _text(item) for item in value)
    if value is None:
        return ""
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def build_report(bundle: Any, *, bundle_root: Path | None = None) -> dict:
    """Create a review draft from recorded, passed findings; never submit it."""
    if not isinstance(bundle, dict):
        raise ValueError("report input must be a mapping")
    title = bundle.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("report title is required")
    finding_doc = bundle.get("findings")
    validation_doc = bundle.get("validations")
    evidence_doc = bundle.get("evidence")
    findings = _records(finding_doc, "findings")
    validations = _records(validation_doc, "validations")
    evidence = _records(evidence_doc, "evidence")
    if not findings:
        raise ValueError("at least one finding is required")
    errors = validate_findings(finding_doc) + validate_validations(validation_doc)
    errors += validate_evidence_bundle(
        evidence_doc, known_refs={r["id"] for r in findings + validations}
        | {r["candidate_ref"] for r in validations if isinstance(r.get("candidate_ref"), str)},
        bundle_root=bundle_root,
    )
    if errors:
        raise ValueError("; ".join(errors))
    evidence_by_id = {item["id"]: item for item in evidence}
    selected = []
    for finding in findings:
        fid = finding["id"]
        if finding.get("status") not in {"confirmed", "submitted"}:
            raise ValueError(f"{fid}: only confirmed/submitted records belong in a report")
        passed = [record for record in validations if record.get("finding_ref") == fid
                  and record.get("status") == "passed"]
        if len(passed) != 1:
            raise ValueError(f"{fid}: exactly one passed validation is required")
        if finding.get("candidate_ref") and passed[0].get("candidate_ref") != finding["candidate_ref"]:
            raise ValueError(f"{fid}: candidate reference mismatch")
        refs = finding.get("evidence")
        if not isinstance(refs, list) or not refs or not all(isinstance(ref, str) and ref in evidence_by_id for ref in refs):
            raise ValueError(f"{fid}: evidence must contain existing evidence IDs")
        for ref in refs:
            if evidence_by_id[ref].get("redaction_status") != "reviewed":
                raise ValueError(f"{fid}: evidence {ref} requires redaction review")
        if not isinstance(finding.get("severity"), str) or finding["severity"] not in SEVERITIES:
            raise ValueError(f"{fid}: invalid severity")
        supplied_cvss = finding.get("cvss")
        if isinstance(supplied_cvss, str) and supplied_cvss.startswith("CVSS:"):
            assessment = {**score_vector(supplied_cvss), "verification": "calculated_from_supplied_vector"}
        elif type(supplied_cvss) in (int, float) and math.isfinite(supplied_cvss) and 0 <= supplied_cvss <= 10:
            assessment = {"score": supplied_cvss, "verification": "supplied_score_only"}
        else:
            raise ValueError(f"{fid}: CVSS must be a 0-10 number or supported vector")
        fields = ("id", "title", "target", "class", "severity", "cvss", "summary",
                  "impact", "reproduction", "remediation")
        entry = {field: finding[field] for field in fields}
        entry["validation_ref"] = passed[0]["id"]
        entry["cvss_assessment"] = assessment
        entry["evidence"] = [
            {key: evidence_by_id[ref][key] for key in ("id", "kind", "captured_at", "sha256")}
            for ref in dict.fromkeys(refs)
        ]
        selected.append(entry)
    selected.sort(key=lambda entry: (SEVERITIES.index(entry["severity"]), entry["id"]))
    counts = Counter(item["severity"] for item in selected)
    return {"title": title, "status": "review_draft", "total": len(selected),
            "severity_counts": {level: counts[level] for level in SEVERITIES},
            "findings": selected,
            "limitations": "Recorded validation and evidence metadata only; human review required. Raw artifacts are not embedded."}


def report_text(report: dict) -> str:
    lines = [report["title"], "", "REVIEW DRAFT", report["limitations"], "",
             "Executive summary", f"Recorded findings: {report['total']}"]
    lines.extend(f"{level.title()}: {count}" for level, count in report["severity_counts"].items())
    for finding in report["findings"]:
        lines.extend(["", f"{finding['id']} - {finding['title']}"])
        for key in ("target", "class", "severity", "cvss", "cvss_assessment", "summary", "impact",
                    "reproduction", "remediation", "validation_ref"):
            lines.extend([key.replace("_", " ").title() + ": " + _text(finding[key])])
        lines.append("Evidence metadata:")
        lines.extend(f"{item['id']} | {item['kind']} | {item['captured_at']} | SHA-256 {item['sha256']}"
                     for item in finding["evidence"])
    return "\n".join(lines) + "\n"


def export_report(report: dict, destination: Path, fmt: str) -> None:
    if fmt not in FORMATS:
        raise ValueError("unsupported report format")
    destination = Path(destination)
    if destination.suffix.lower() != "." + fmt:
        raise ValueError("destination extension does not match report format")
    # Refuse overwrites, including symlinks; binary formats use a memory buffer.
    from io import BytesIO
    buffer = BytesIO()
    text = report_text(report)
    if fmt == "json":
        data = (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode()
    elif fmt == "html":
        data = ("<!doctype html><html lang='en'><meta charset='utf-8'>"
                "<title>Zero-Scout report draft</title><style>body{max-width:900px;margin:2rem auto;"
                "font:16px system-ui;padding:1rem}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style>"
                "<body><pre>" + html.escape(text) + "</pre></body></html>").encode()
    elif fmt == "md":
        # Escape HTML and Markdown control characters in supplied content.
        safe = html.escape(text, quote=False)
        safe = re.sub(r"([\\`*_{}\[\]()#+.!|>~-])", r"\\\1", safe)
        data = ("# Zero-Scout report draft\n\n" + safe).encode()
    elif fmt == "docx":
        from docx import Document
        doc = Document()
        doc.add_heading("Zero-Scout report draft", 0)
        for line in text.splitlines():
            doc.add_paragraph(line)
        doc.save(buffer)
        data = buffer.getvalue()
    else:
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        styles = getSampleStyleSheet()
        story = [Paragraph("Zero-Scout report draft", styles["Title"])]
        for line in text.splitlines():
            story.append(Paragraph(html.escape(line), styles["BodyText"]) if line else Spacer(1, 6))
        SimpleDocTemplate(buffer).build(story)
        data = buffer.getvalue()
    with destination.open("xb") as handle:
        handle.write(data)
