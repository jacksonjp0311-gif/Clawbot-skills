import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Dict

ICE_ROOT = Path(r"C:\Users\jacks\OneDrive\Desktop\Ice-Crawler")
REGISTRY_ROOT = Path(r"C:\Users\jacks\OneDrive\Desktop\CLAWBOT\skills\ice-crawler-harvester\extractions")
PROPOSAL_ROOT = Path(r"C:\Users\jacks\OneDrive\Desktop\CLAWBOT\skills\extraction-proposer\proposals")


def utc_ts():
    return datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def repo_slug(repo_url: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", repo_url.strip().lower()).strip("-")
    return slug or "repo"


def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def run_orchestrator(repo_url: str, max_files: int, max_kb: float):
    ts = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    run_dir = ICE_ROOT / "state" / "runs" / f"run_{ts}"
    temp_dir = ICE_ROOT / "state" / "_temp_repo"
    ensure_dir(run_dir)

    cmd = [
        sys.executable,
        "-m",
        "engine.orchestrator",
        repo_url,
        str(run_dir),
        str(max_files),
        str(max_kb),
        str(temp_dir),
    ]

    print("[orchestrator]", " ".join(cmd))
    proc = subprocess.run(cmd, cwd=ICE_ROOT, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ICE-Crawler orchestrator failed (exit {proc.returncode})")

    manifest_path = run_dir / "artifact_manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing manifest: {manifest_path}")

    with manifest_path.open("r", encoding="utf-8") as f:
        manifest = json.load(f)

    return run_dir, manifest_path, manifest


def detect_candidates(file_paths: List[str]) -> List[Dict[str, object]]:
    heuristics = [
        {
            "slug": "agent-stack",
            "pattern": "agents/",
            "title": "Agent Orchestration Stack",
            "description": "Multi-agent proposer/selector/verifier pipeline that can be turned into a reusable swarm skill.",
            "structure": {
                "SKILL.md": ["agent roles", "spawn order", "inputs/outputs"],
                "references/agents.md": ["archivist", "selector", "verifier"],
                "scripts/demo.py": "optional driver"
            }
        },
        {
            "slug": "kernel-core",
            "pattern": "core/",
            "title": "Coherence Kernel",
            "description": "Core coherence/telemetry primitives ideal for a stability or orchestration kernel skill.",
            "structure": {
                "SKILL.md": ["metrics", "telemetry", "safety"],
                "references/core.md": ["coherence equations"],
                "scripts/inspect_core.py": "introspection helper"
            }
        },
        {
            "slug": "adapters",
            "pattern": "adapters/",
            "title": "Adapter/Backend Bridge",
            "description": "Adapters/backends that translate between local runs and external services; good for integration skills.",
            "structure": {
                "SKILL.md": ["adapter config", "contract"],
                "references/adapters.md": ["supported transports"],
                "scripts/run_adapter.py": "usage example"
            }
        }
    ]

    candidates = []
    for rule in heuristics:
        matches = [f for f in file_paths if rule["pattern"] in f]
        if matches:
            candidates.append({
                "slug": rule["slug"],
                "title": rule["title"],
                "description": rule["description"],
                "files": matches[:10],
                "structure": rule["structure"]
            })
    return candidates


def update_summary(summary_path: Path, repo_url: str, run_dir: Path, manifest_path: Path, candidates: List[Dict[str, object]]):
    if summary_path.exists():
        content = summary_path.read_text(encoding="utf-8")
    else:
        lines = [
            f"# Extraction Summary — {repo_url}",
            "",
            f"- Recorded: {utc_ts()}",
            f"- Run folder: {run_dir}",
            f"- Manifest: {manifest_path}",
            "",
            "## Notable Findings",
            "- TODO: list interesting files / algorithms",
            "",
            "## Skill Ideas",
            "- TODO: describe potential skills",
            ""
        ]
        content = "\n".join(lines)

    section_lines = [
        "## Auto-detected Candidates",
        ""
    ]
    if candidates:
        for cand in candidates:
            sample = ", ".join(cand["files"][:3])
            section_lines.append(f"- **{cand['title']}** — {cand['description']} (e.g., {sample})")
    else:
        section_lines.append("- None detected; review manually.")
    section_lines.append("")

    if "## Auto-detected Candidates" in content:
        content = re.sub(r"## Auto-detected Candidates[\s\S]*?$", "\n".join(section_lines), content, flags=re.MULTILINE)
    else:
        content = content.rstrip() + "\n\n" + "\n".join(section_lines)

    summary_path.write_text(content, encoding="utf-8")


def append_registry_record(repo_url: str, run_dir: Path, manifest_path: Path, manifest: list, summary_path: Path):
    ensure_dir(REGISTRY_ROOT)
    record = {
        "ts": utc_ts(),
        "repo": repo_url,
        "run_dir": str(run_dir),
        "manifest": str(manifest_path),
        "files": len(manifest),
        "summary_path": str(summary_path),
    }
    index_path = REGISTRY_ROOT / "index.jsonl"
    with index_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def write_proposal(candidate_name: str, repo_url: str, run_dir: Path, manifest_path: Path, summary_path: Path, files: int, candidate_hint: Dict[str, object]):
    if not candidate_name:
        return None
    ensure_dir(PROPOSAL_ROOT)
    proposal_slug = re.sub(r"[^a-zA-Z0-9]+", "-", candidate_name.strip().lower()).strip("-") or "candidate"
    proposal_path = PROPOSAL_ROOT / f"{proposal_slug}.json"

    description = candidate_hint.get("description", "") if candidate_hint else ""
    notable_files = candidate_hint.get("files", []) if candidate_hint else []
    structure = candidate_hint.get("structure", {}) if candidate_hint else {}

    proposal = {
        "ts": utc_ts(),
        "skill_name": candidate_name,
        "description": description,
        "source_repo": repo_url,
        "run_dir": str(run_dir),
        "manifest": str(manifest_path),
        "notable_files": notable_files,
        "summary_path": str(summary_path),
        "proposed_skill_structure": structure,
        "next_actions": [
            "Review SUMMARY.md",
            "Confirm description/notable files",
            "Decide whether to build skill"
        ],
        "files": files,
    }
    proposal_path.write_text(json.dumps(proposal, indent=2), encoding="utf-8")
    return proposal_path


def pick_candidate_hint(candidates: List[Dict[str, object]]):
    return candidates[0] if candidates else None


def main():
    parser = argparse.ArgumentParser(description="End-to-end ICE-Crawler harvest + proposal stub")
    parser.add_argument("repo", help="Git cloneable URL")
    parser.add_argument("--candidate", help="Proposed skill name", default="")
    parser.add_argument("--max-files", type=int, default=80)
    parser.add_argument("--max-kb", type=float, default=256)
    args = parser.parse_args()

    run_dir, manifest_path, manifest = run_orchestrator(args.repo, args.max_files, args.max_kb)
    slug = repo_slug(args.repo)
    file_paths = [entry["path"] for entry in manifest]
    candidates = detect_candidates(file_paths)
    summary_path = REGISTRY_ROOT / slug / "SUMMARY.md"
    update_summary(summary_path, args.repo, run_dir, manifest_path, candidates)
    record = append_registry_record(args.repo, run_dir, manifest_path, manifest, summary_path)
    candidate_hint = pick_candidate_hint(candidates)
    proposal_path = write_proposal(args.candidate, args.repo, run_dir, manifest_path, summary_path, record["files"], candidate_hint)

    print("Run folder:", run_dir)
    print("Registry updated at:", REGISTRY_ROOT / "index.jsonl")
    print("Summary available at:", summary_path)
    if candidates:
        print("Auto-detected candidates:")
        for cand in candidates:
            print(f"  - {cand['title']} ({len(cand['files'])} files)")
    else:
        print("Auto-detected candidates: none")
    if proposal_path:
        print("Proposal stub:", proposal_path)
    else:
        print("(No proposal created — supply --candidate to draft one)")


if __name__ == "__main__":
    main()
