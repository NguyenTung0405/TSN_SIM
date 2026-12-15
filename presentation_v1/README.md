# Frozen TSN presentation-data exporter

**EXPLORATORY_NOT_FINAL / DRAFT_SUPERVISOR_DISCUSSION_ONLY.**

This helper copies the six existing E1 balanced V2 / E2 reference cases into
two static JavaScript data assets. It does not import the scientific engine,
schedule flights, calculate a new objective, create a new scenario, or access
the existing host's simulation code/data. It checks all346files in the frozen
benchmark manifest before and after reading/exporting.

From the TSN_SIM project directory:

```powershell
python -B -m unittest discover -s presentation_v1/tests -v
python -B -m presentation_v1.export_frozen
```

The default output is the new existing-host namespace:
`../../beijing_emit/web/story/tsn-sim/` relative to TSN_SIM.
Only `frozen-data.js` and `snapshot-info.js` are written. The current host
supports `.js` static files but not `.json`; both files therefore contain
`export default <JSON>;` with UTF-8/LF bytes. The frontend imports snapshot
metadata, fetches the data file as text, checks its SHA256, and parses the
exact wrapper as JSON without evaluating it.

Alternate output paths are allowed only in TSN_SIM's internal
`tmp/test_scratch/`; old scientific/result directories are rejected. Symlinks,
Windows reparse points including broken junction metadata, and hardlinked
output targets are rejected before writing either asset.

The payload copies full provenance-rich source rows:

| Payload field | Frozen source |
| --- | --- |
| `metrics` | B01 COMPARISON |
| `group_periods` | B02 GROUP_PERIODS,60rows/case |
| `groups` | B03 FAIRNESS_GROUPS |
| `recovery` / `group_recovery` | B05/B06 |
| `utilization` | B08,full/degraded/recovery windows |
| `sector_periods` / `stage1_totals` | Matching report JSON reference case |
| `scenario_definitions` | Locked V2/E2 contracts and matching frozen rows |

Primary source: `results/report_package_v1/REPORT_DATA_EXPLORATORY.json`.
The scientific/audit source hashes and exact pointers remain visible in the
payload. No Cost/TD/L/J or recovery formula is recomputed here. Counts,cohorts,
quota0/max-delay outcomes and null utilization at q=0 remain as sourced.

Exporter evidence is in `verification/EXPORT_VERIFICATION.json`:13testsPASS,
two identical exports,source hashes and confinement checks. This is technical
presentation verification,not a new research result or publication approval.
