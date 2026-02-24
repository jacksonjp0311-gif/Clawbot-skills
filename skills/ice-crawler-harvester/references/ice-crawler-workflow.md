# ICE-Crawler Workflow Reference

Source repo: clone [Ice-Crawler](https://github.com/jacksonjp0311-gif/Ice-Crawler) locally and set `ICE_CRAWLER_ROOT` to that path.

## Engine Phases
1. **Frost** — telemetry-only `git ls-remote` to capture HEAD + metadata without cloning. Writes `frost_summary.json`, emits `FROST_VERIFIED`.
2. **Glacier** — deterministic shallow clone into temporary workspace, bounded file selection using the triadic-balanced selector. Outputs `glacier_ref.json`, `tree_snapshot.txt`, and a list of picked files.
3. **Crystal** — copies the selected files into `state/runs/<run>/artifact/`, enforces per-file size limit, writes manifests (`artifact_manifest.json`, `crystal_copy_report.json`, `artifact_hashes.json`, `crystal_index.json`).
4. **Residue** — deletes the temp clone, writes `residue_truth.json`, then emits `RESIDUE_EMPTY_LOCK` as completion proof.

UI event order is recorded in `ui_events.jsonl` so the Tkinter UI (or any observer) can render state without touching git.

## Orchestrator CLI
Entry point: `python -m engine.orchestrator <repo_url> <state_run_dir> <max_files> <max_kb> <temp_dir>`.

Example (PowerShell):
```powershell
cd $env:ICE_CRAWLER_ROOT
$run = "state/runs/run_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
$temp = "state/_temp_repo"
New-Item -ItemType Directory -Force -Path $run | Out-Null
python -m engine.orchestrator "https://github.com/openclaw/openclaw.git" $run 80 256 $temp
```
- `max_files` → number of files Glacier will pick.
- `max_kb` → max per-file size Crystal copies into the artifact bundle.
- `temp_dir` → gets purged automatically; failure to delete triggers a residue violation.

## UI Mode
- Launch with `python icecrawler.py` (uses Tkinter). Paste a cloneable repo URL and press the glowing triangle.
- Sidebars + terminal show live updates driven by `ui_events.jsonl`.
- UI never performs git commands; it simply streams orchestrator output.

## Outputs Per Run (`state/runs/<run>/`)
- `frost_summary.json` — repo metadata, HEAD.
- `glacier_ref.json`, `tree_snapshot.txt` — deterministic selection record.
- `artifact/` — crystallized file bundle, repository-relative paths preserved.
- `artifact_manifest.json` — list of copied files with `sha256`.
- `artifact_hashes.json` — sealed manifest hash list.
- `crystal_copy_report.json` — what was picked vs crystallized and skip reasons.
- `ui_events.jsonl`, `run_cmds.jsonl` — event + command logs.
- `residue_truth.json` — cleanup proof.
- `ai_handoff/` — compact manifest + root seal for follow-on agent analysis.

## Agentic Hooks (Optional)
- `agentics/hook.py` can partition Frost/Crystal outputs into bounded tasks when `agentics` module is available. Controlled by environment flags; errors emit `AGENTIC_*` UI events and do not stop the main pipeline.

## Safety/Constraints
- Temporary clone is always purged; failure raises `Residue violation`.
- File size and count bounds are enforced before copying into `artifact/`.
- Uses `git` CLI (`ls-remote`, `clone`, `ls-files`). Ensure git is on PATH.
- Tkinter required for UI mode (install `python3-tk` on Linux if missing).

Use this reference when building automation around ICE-Crawler or when extending the skill to new ingestion targets.
