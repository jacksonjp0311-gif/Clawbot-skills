# Clawbot Skills Library

Curated collection of OpenClaw skills harvested from live projects. This repo bundles:
- A full copy of the **ICE-Crawler** pipeline (`Ice-Crawler/`)
- Three ready-to-use skills (`ice-crawler-harvester`, `harvest-proposal-pipeline`, `extraction-proposer`)

Everything you need to ingest repositories, log fossils, auto-detect skill candidates, and produce ready-to-review proposals is packaged here.

## Getting Started
1. Clone this repo: `git clone https://github.com/jacksonjp0311-gif/Clawbot-skills.git`
2. Install prerequisites:
   - Python 3.10+
   - Tkinter (for the UI)
   - Git on PATH
3. Set an environment variable `ICE_CRAWLER_ROOT` to the path of the `Ice-Crawler/` folder inside this repo.
4. Read each skill’s `SKILL.md` before running commands; follow the instructions exactly.

## Skills Included
| Skill | Summary |
| --- | --- |
| `ice-crawler-harvester` | Run ICE-Crawler (Frost→Glacier→Crystal→Residue) to create sealed repo fossils + AI handoff bundles. |
| `harvest-proposal-pipeline` | Automate ICE-Crawler ingestion, registry logging, candidate detection, and proposal generation in one command. |
| `extraction-proposer` | Read the extraction registry, summarize notable findings, and emit ready-to-review skill specs. |

Each skill lives under `skills/<name>/` with:
- `SKILL.md` – when to trigger the skill and how to use it
- `references/` – supporting docs/quick-start guides
- `scripts/` (when present) – helper CLIs

## Folder Structure
```
Clawbot-skills/
├── Ice-Crawler/                # full ICE-Crawler repo (Frost/Glacier/Crystal pipeline)
├── skills/
│   ├── ice-crawler-harvester/
│   ├── harvest-proposal-pipeline/
│   └── extraction-proposer/
├── README.md
├── LICENSE
└── .gitignore
```

## Running the Pipeline
1. `cd Ice-Crawler`
2. `python icecrawler.py` for the UI or `python -m engine.orchestrator ...` for CLI (see `skills/ice-crawler-harvester/SKILL.md`).
3. Use the skills under `skills/` to automate the harvest → proposal → approval flow.

## License
See `LICENSE` for distribution terms inherited from source projects.
