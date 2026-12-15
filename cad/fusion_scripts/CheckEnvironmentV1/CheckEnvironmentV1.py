"""Read the open Fusion document and Bridge state; never change or save CAD.

Run manually from Scripts and Add-Ins. This script is deliberately outside
cad/bridge/jobs, so loading it cannot enqueue or repeat a CAD job.
"""
import datetime
import hashlib
import json
from pathlib import Path
import sys
import traceback

import adsk.core


def run(context):
    app = adsk.core.Application.get()
    root = Path(__file__).resolve().parents[3]
    output = root / "venv" / "setup-logs" / "fusion-readiness.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    report = {"checked_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        doc = app.activeDocument
        if doc is None or doc.dataFile is None:
            raise RuntimeError("Open the saved autoDrommate document first.")
        modified_before = doc.isModified
        data_file = doc.dataFile
        report["fusion_version"] = app.version
        report["document"] = {
            "name": doc.name,
            "version": data_file.versionNumber,
            "description": data_file.description,
            "modified_before": modified_before,
        }
        report["open_documents"] = []
        for i in range(app.documents.count):
            opened = app.documents.item(i)
            if opened.dataFile is not None:
                report["open_documents"].append({
                    "name": opened.name,
                    "version": opened.dataFile.versionNumber,
                    "description": opened.dataFile.description,
                    "modified": opened.isModified,
                })
        versions = []
        saved_versions = data_file.versions
        for i in range(saved_versions.count):
            version = saved_versions.item(i)
            if version.versionNumber >= 110:
                versions.append({
                    "version": version.versionNumber,
                    "description": version.description,
                    "modified_at_utc": datetime.datetime.fromtimestamp(
                        version.dateModified, datetime.timezone.utc
                    ).isoformat(),
                })
        report["recent_versions"] = sorted(versions, key=lambda row: row["version"])
        state_path = Path.home() / ".claudebridge_done.json"
        state_bytes = state_path.read_bytes()
        state = json.loads(state_bytes)
        jobs = sorted((root / "cad" / "bridge" / "jobs").glob("*.py"))
        pending = [job.name for job in jobs
                   if state.get(job.name) != hashlib.sha256(job.read_bytes()).hexdigest()]
        modules = []
        for name, module in list(sys.modules.items()):
            source = getattr(module, "__file__", "") or ""
            if Path(source).name.lower() == "claudebridge.py":
                stop_event = getattr(module, "_stop", None)
                modules.append({
                    "module": name,
                    "source": str(Path(source).resolve()),
                    "polling": stop_event is not None and not stop_event.is_set(),
                })
        report["bridge"] = {
            "job_count": len(jobs),
            "pending_jobs": pending,
            "state_sha256": hashlib.sha256(state_bytes).hexdigest(),
            "loaded_modules": modules,
        }
        report["document"]["modified_after"] = doc.isModified
        report["verified_v112"] = (
            data_file.versionNumber == 112
            and data_file.name == "autoDrommate chassis v1"
            and not modified_before
            and not doc.isModified
            and not pending
        )
    except Exception:
        report["error"] = traceback.format_exc()
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    app.userInterface.messageBox(
        "Read-only environment check complete.\n"
        "Active version: %s\nPending old jobs: %s\nReport: %s"
        % (report.get("document", {}).get("version", "unknown"),
           len(report.get("bridge", {}).get("pending_jobs", [])), output)
    )
