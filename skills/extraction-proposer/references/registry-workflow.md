# Extraction-to-Skill Workflow

Registry root: `../ice-crawler-harvester/extractions` (relative to this skill folder).

## Files
- `index.jsonl` — append-only list per harvest.
- `<repo-slug>/SUMMARY.md` — collected notes (algorithms, tools, heuristics).
- Optional assets inside `<repo-slug>/` (cleaned code, prompts, screenshots).

## Binder Script Idea
When promoting an extraction to a skill, capture:
```jsonc
{
  "ts": "2026-02-24T16:40:00Z",
  "repo": "https://github.com/example/project",
  "run_dir": "state/runs/run_20260224_113500",
  "manifest": "state/runs/run_20260224_113500/artifact_manifest.json",
  "candidate": {
    "name": "triadic-selector",
    "type": "algorithm",
    "files": ["glacier/selector.py", "docs/triadic.md"],
    "summary_path": "extractions/triadic-selector/SUMMARY.md"
  }
}
```

## Promotion Steps
1. **Select a candidate**
   - Filter `index.jsonl` (use `jq` / Python) based on tags, repo, etc.
2. **Load artifacts**
   - Pull from `state/runs/<run>/artifact/` via manifest paths.
   - Optionally copy into a work dir.
3. **Analyze & Summarize**
   - Produce a focused description and code snippet list in `SUMMARY.md`.
   - Tag with potential skill name and use cases.
4. **Propose a Skill**
   - Decide on target skill folder/name (e.g., `skills/triadic-selector`).
   - Outline SKILL.md contents + references needed.
5. **Output**
   - Minimal spec for future automation:
     - skill name
     - description/triggers
     - key files
     - commands/scripts needed
   - Save to `proposals/<skill-name>.json` (see SKILL.md instructions).

---

This reference feeds the `extraction-proposer` skill so every promotion is traceable and structured.
