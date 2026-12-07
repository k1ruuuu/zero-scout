"""Build an explicitly approved local review package, not a submission."""
from __future__ import annotations

import hashlib
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from .report_bundle import build_report, report_text

MAX_ARTIFACT = 5 * 1024 * 1024
MAX_TOTAL = 25 * 1024 * 1024


def export_review_archive(bundle: dict, root: Path, selected_ids: list[str], output: Path) -> None:
    if not isinstance(selected_ids, list) or not 1 <= len(selected_ids) <= 20:
        raise ValueError("explicitly select 1-20 reviewed evidence IDs")
    if any(not isinstance(ref, str) or not ref for ref in selected_ids) or len(set(selected_ids)) != len(selected_ids):
        raise ValueError("evidence IDs must be distinct non-empty strings")
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("evidence root must be a directory")
    output = Path(output)
    if output.suffix.lower() != ".zip":
        raise ValueError("archive output must use .zip")
    report = build_report(bundle, bundle_root=root)
    report_ids = {item["id"] for finding in report["findings"] for item in finding["evidence"]}
    if not set(selected_ids).issubset(report_ids):
        raise ValueError("only reviewed evidence referenced by the report may be attached")
    records = {item["id"]: item for item in bundle["evidence"]["evidence"]}
    files = []
    total = 0
    for index, ref in enumerate(selected_ids, 1):
        record = records[ref]
        raw_path = record.get("artifact_path")
        if not isinstance(raw_path, str):
            raise ValueError("selected evidence requires a local artifact path")
        relative = Path(raw_path)
        source = root / relative
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("invalid local artifact path")
        if any(p.is_symlink() for p in [source, *source.parents] if p != root and p.is_relative_to(root)):
            raise ValueError("symlinked artifacts are not accepted")
        source = source.resolve(strict=True)
        if not source.is_relative_to(root) or not source.is_file():
            raise ValueError("artifact must remain inside the evidence root")
        with source.open("rb") as handle:
            data = handle.read(MAX_ARTIFACT + 1)
        total += len(data)
        if len(data) > MAX_ARTIFACT or total > MAX_TOTAL:
            raise ValueError("selected artifacts exceed archive size limits")
        digest = hashlib.sha256(data).hexdigest()
        if digest != record["sha256"].lower():
            raise ValueError("selected artifact changed after review")
        # Generated member names cannot contain traversal or absolute paths.
        suffix = source.suffix.lower()
        if not suffix or len(suffix) > 10 or not suffix[1:].isalnum():
            suffix = ".bin"
        member = f"evidence/{index:03d}{suffix}"
        files.append((member, data, {"id": ref, "member": member, "sha256": digest, "bytes": len(data)}))
    buffer = BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
        archive.writestr("report.json", json.dumps(report, indent=2, ensure_ascii=False))
        archive.writestr("report.txt", report_text(report))
        archive.writestr("manifest.json", json.dumps(
            {"status": "review_draft", "attachments": [entry[2] for entry in files],
             "note": "Operator-selected reviewed artifacts; independent redaction review remains required."},
            indent=2, ensure_ascii=False))
        for member, data, _ in files:
            archive.writestr(member, data)
    with output.open("xb") as handle:
        handle.write(buffer.getvalue())
