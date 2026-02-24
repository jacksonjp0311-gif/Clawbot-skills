# Accepted Skill Catalog

Store every approved extraction-to-skill decision here.

## Workflow
1. Review proposal JSON in `../proposals/`.
2. When approved, move/copy it here as `<skill-name>.json` and add a `status` block:
   ```jsonc
   {
     "status": "approved",
     "approved_ts": "2026-02-24T16:50:00Z",
     "notes": "Ready for skill-creator"
   }
   ```
3. Link back to the originating run + summary so provenance stays intact.
4. Use this catalog as the authoritative list of green-lit skills/algorithms.

Rejected concepts can either stay in `proposals/` with `status: rejected` or be archived in a subfolder.
