#!/usr/bin/env python3
"""Generate a claim-bound Lean 4 audit for the membrane Tier 2 counting-threshold pilot.

Contract (WorkItem work-36c214b5-c575-45ed-beae-c3bc5f71e350):
static declaration/token checks, an external ``lake env lean`` compilation gate,
and an external ``#print axioms`` gate. Mirrors the baseline0-content Lean audit
contract, scoped to this repository's lean/claims.yaml. No network access and no
package installation are involved.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any

import typer
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]

AXIOM_RE = re.compile(r"\baxiom\s+([A-Za-z0-9_.]+)\b")
FORBIDDEN_PROOF_TOKENS = ("sorry", "sorryAx", "admit", "native_decide", "unsafe")
DEFAULT_ALLOWLIST = ["propext", "Classical.choice", "Quot.sound"]

app = typer.Typer(add_completion=False, help="Audit the membrane Lean 4 pilot claims.")


def get_git_sha() -> str:
    """HEAD at audit generation time (the pilot commit does not exist yet)."""
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        return proc.stdout.strip()
    except Exception:
        return "unknown"


def file_digest(path: Path) -> str | None:
    """SHA-256 of the audited proof file's exact bytes (None if unreadable)."""
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def lean_evidence_of(claim: dict[str, Any]) -> dict[str, Any]:
    """Return the single-key ``lean`` evidence item, from either v2 list or dict shape."""
    evidence = claim.get("evidence", [])
    if isinstance(evidence, list):
        for item in evidence:
            if isinstance(item, dict) and "lean" in item:
                return item["lean"] or {}
    elif isinstance(evidence, dict):
        return evidence.get("lean") or {}
    return {}


def run_lean_env_check(project_path: Path, lean_file: Path) -> dict[str, Any]:
    """Compile the declared file with the pinned toolchain; fail on nonzero exit or sorryAx."""
    try:
        rel_file = str(lean_file.resolve().relative_to(project_path.resolve()))
    except ValueError:
        rel_file = str(lean_file)
    cmd = ["lake", "env", "lean", rel_file]
    proc = subprocess.run(cmd, cwd=project_path, capture_output=True, text=True, check=False)
    output = proc.stdout + "\n" + proc.stderr
    sorry_ax = "sorryAx" in output
    return {
        "command": " ".join(cmd),
        "exit_code": proc.returncode,
        "sorry_ax": sorry_ax,
        "status": "FAIL" if (proc.returncode != 0 or sorry_ax) else "PASS",
        "message": f"`lake env lean {rel_file}` exit {proc.returncode}"
        + ("; output mentions sorryAx" if sorry_ax else ""),
    }


def run_axiom_report(project_path: Path, module: str, theorem_name: str, allowlist: list[str]) -> dict[str, Any]:
    """External ``#print axioms`` gate; a transient driver is deleted after the run."""
    full_name = f"{module}.{theorem_name}" if module else theorem_name
    driver = project_path / "_axiom_report_driver.lean"
    driver.write_text(f"import {module}\n#print axioms {full_name}\n", encoding="utf-8")
    try:
        proc = subprocess.run(
            ["lake", "env", "lean", driver.name],
            cwd=project_path,
            capture_output=True,
            text=True,
            check=False,
        )
        attempts = 0
        while proc.returncode != 0 and attempts < 2:
            attempts += 1
            subprocess.run(["lake", "build"], cwd=project_path, capture_output=True, check=False)
            proc = subprocess.run(
                ["lake", "env", "lean", driver.name],
                cwd=project_path,
                capture_output=True,
                text=True,
                check=False,
            )
    finally:
        driver.unlink(missing_ok=True)

    output = proc.stdout + "\n" + proc.stderr
    names: list[str] = []
    match = re.search(r"axioms:\s*\[([^\]]*)\]", output)
    if match:
        names = [name.strip() for name in match.group(1).split(",") if name.strip()]
    elif "does not depend on any axioms" in output:
        names = []
    else:
        names = [name.strip() for name in re.findall(r"axioms:\s*([^\s,\]]+)", output) if name.strip()]
    disallowed = [name for name in names if name not in allowlist]
    return {
        "theorem": full_name,
        "axioms_reported": names,
        "allowlist": list(allowlist),
        "disallowed_axioms": disallowed,
        "exit_code": proc.returncode,
        "status": "FAIL" if (proc.returncode != 0 or disallowed) else "PASS",
        "output": output[:4000],
        "message": (
            f"#print axioms reports disallowed axiom(s): {', '.join(disallowed)}"
            if disallowed
            else f"axioms {names} are within the allowlist"
        ),
    }


def audit_lean_file(lean_file: Path, expected_name: str, expected_kind: str, allowlist: list[str]) -> dict[str, Any]:
    """Static check: declaration present with the right kind, no forbidden tokens or axioms."""
    if not lean_file.is_file():
        return {"exists": False, "status": "FAIL", "message": f"Lean source '{lean_file}' does not exist."}
    try:
        content = lean_file.read_text(encoding="utf-8")
    except OSError as exc:
        return {"exists": False, "status": "FAIL", "message": f"Could not read '{lean_file}': {exc}"}

    target_name = expected_name.split(".")[-1]
    decl_match = re.search(rf"\b(theorem|def|lemma)\s+{re.escape(target_name)}\b", content)
    if not decl_match:
        return {
            "exists": False,
            "status": "FAIL",
            "message": f"Declaration '{target_name}' not found in {lean_file.name}.",
        }

    actual_kind = decl_match.group(1)
    if expected_kind == "theorem" and actual_kind not in ("theorem", "lemma"):
        return {
            "exists": True,
            "actual_kind": actual_kind,
            "status": "FAIL",
            "message": f"'{target_name}' is declared as '{actual_kind}', expected 'theorem'.",
        }

    # Limit the token scan to the declaration body, up to the next declaration.
    rest = content[decl_match.start() :]
    next_decl = re.search(r"\n(?:theorem|def|lemma|inductive|structure|class|namespace|section|end)\b", rest[1:])
    decl_body = rest[: next_decl.start() + 1] if next_decl else rest
    forbidden = [tok for tok in FORBIDDEN_PROOF_TOKENS if re.search(rf"\b{re.escape(tok)}\b", decl_body)]
    if forbidden:
        return {
            "exists": True,
            "actual_kind": actual_kind,
            "status": "FAIL",
            "message": f"Declaration '{target_name}' contains forbidden tokens: {', '.join(forbidden)}.",
        }

    axioms = AXIOM_RE.findall(content)
    disallowed_axioms = [axiom for axiom in axioms if axiom not in allowlist]
    if disallowed_axioms:
        return {
            "exists": True,
            "actual_kind": actual_kind,
            "axioms": axioms,
            "status": "FAIL",
            "message": f"Unapproved declared axiom(s): {', '.join(disallowed_axioms)}.",
        }

    return {
        "exists": True,
        "actual_kind": actual_kind,
        "uses_sorry": False,
        "uses_admit": False,
        "uses_native_decide": False,
        "uses_unsafe": False,
        "axioms": axioms,
        "status": "PASS",
        "message": f"Declaration '{target_name}' verified: no forbidden tokens, approved axioms only.",
    }


def run_audit(project_path: Path, claims_path: Path) -> dict[str, Any]:
    claims_data = yaml.safe_load(claims_path.read_text(encoding="utf-8")) or {}
    project_name = str(claims_data.get("project") or claims_path.parent.name)
    claims_list = claims_data.get("claims", [])

    lake_build: dict[str, Any] = {
        "command": "lake build",
        "exit_code": 0,
        "log": "static audit (no lakefile on PATH)",
    }
    if shutil.which("lake") and (project_path / "lakefile.lean").is_file():
        proc = subprocess.run(["lake", "build"], cwd=project_path, capture_output=True, text=True)
        lake_build["exit_code"] = proc.returncode
        lake_build["log"] = proc.stdout + "\n" + proc.stderr

    declarations_out: list[dict[str, Any]] = []
    blockers: list[str] = []

    for claim in claims_list:
        lean_evidence = lean_evidence_of(claim)
        if not lean_evidence.get("required"):
            continue

        cid = claim.get("id", "UNKNOWN")
        decls = lean_evidence.get("declarations", [])
        if not decls:
            # A required Lean claim with no declarations must never yield a vacuous PASS.
            blockers.append(f"{cid}: Lean audit is required but no declarations are declared.")
            continue

        audit_opts = lean_evidence.get("audit", {})
        allowlist = audit_opts.get("axiom_allowlist", DEFAULT_ALLOWLIST)
        for decl in decls:
            module = decl.get("module", "")
            name = decl.get("name", "")
            expected_kind = decl.get("kind", "theorem")
            file_ref = decl.get("file", "")

            candidates = [
                REPO_ROOT / file_ref,
                project_path / file_ref,
                project_path / Path(file_ref).name,
                claims_path.parent / file_ref,
            ]
            target_file = next((path for path in candidates if path.is_file()), candidates[0])

            static_check = audit_lean_file(target_file, name, expected_kind, allowlist)
            passed = static_check["status"] == "PASS"

            env_check: dict[str, Any] | None = None
            if static_check.get("exists"):
                env_check = run_lean_env_check(project_path, target_file)
                if env_check["status"] == "FAIL":
                    passed = False

            axiom_report: dict[str, Any] | None = None
            if env_check and env_check["status"] == "PASS" and static_check.get("exists"):
                axiom_report = run_axiom_report(project_path, module, name, allowlist)
                if axiom_report["status"] == "FAIL":
                    passed = False

            declarations_out.append(
                {
                    "claim_id": cid,
                    "module": module,
                    "name": name,
                    "file": str(file_ref),
                    "kind": expected_kind,
                    "exists": static_check.get("exists", False),
                    "statement_binding": decl.get("statement_binding", "exact"),
                    "uses_sorry": static_check.get("uses_sorry", False),
                    "uses_admit": static_check.get("uses_admit", False),
                    "uses_native_decide": static_check.get("uses_native_decide", False),
                    "uses_unsafe": static_check.get("uses_unsafe", False),
                    "axioms": static_check.get("axioms", []),
                    "axiom_allowlist": allowlist,
                    "lean_file_sha256": file_digest(target_file),
                    "lean_env": env_check,
                    "axioms_external": axiom_report,
                    "status": "PASS" if passed else "FAIL",
                }
            )
            if not passed:
                blockers.append(f"{cid}: {static_check['message']}")
                if env_check and env_check["status"] == "FAIL":
                    blockers.append(f"{cid}: {env_check['message']}")
                if axiom_report and axiom_report["status"] == "FAIL":
                    blockers.append(f"{cid}: {axiom_report['message']}")

    if not declarations_out:
        blockers.append("No Lean declarations were audited; refusing a vacuous PASS.")

    return {
        "schema_version": "1.0",
        "project": project_name,
        "git_sha": get_git_sha(),
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "build": lake_build,
        "declarations": declarations_out,
        "overall_status": "PASS" if not blockers and lake_build["exit_code"] == 0 else "FAIL",
        "blockers": blockers,
    }


@app.command()
def audit(
    claims: Annotated[Path, typer.Option("--claims", "-c", help="Path to claims.yaml")],
    project: Annotated[Path, typer.Option("--project", "-p", help="Lean project root")],
    output: Annotated[Path, typer.Option("--output", "-o", help="Where to write audit.json")],
) -> None:
    result = run_audit(project, claims)
    payload = json.dumps(result, indent=2) + "\n"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(payload, encoding="utf-8")
    print(f"Lean audit report written to {output} (status: {result['overall_status']})")
    if result["overall_status"] != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    app()
