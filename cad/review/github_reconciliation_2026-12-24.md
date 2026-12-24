# GitHub / Fusion reconciliation — 24 December 2026

Read-only reconciliation before continuing the previously authorized hole cleanup. No pull, merge, CAD edit/save/export, old-job replay or printing during this check. `git fetch --no-tags` retrieved commit objects and remote references only; existing working files were preserved.

## GitHub state

- Local HEAD: `19155322185140f76e0ccfcf35af89b7b3977e86`.
- GitHub main: `4503df12964078049a6c04eb24084f4da5830235`; local main is behind by two commits, ahead by zero.
- [Merged PR #6](https://github.com/prommitr27-dev/autoDrommate/pull/6): Ruby 1 Pro red ×2, JST three-wire 20 cm, proposed 3V3 / GPIO32–33. Seven documentation files changed. Actual dimensions, connector clearance and J4 readings at 5/8 mm remain prerequisites for Floor_A. This is a plan, not a CAD implementation or physical pass. M1 remains open.
- [Open PR #5](https://github.com/prommitr27-dev/autoDrommate/pull/5), branch `codex/fusion-v125-print-files`, head `b225f5f6addf988e30837ac74f5a7abd80f53ea8`: five replacement STL files, README and manifest in `cad/print_packages/v125_hole_cleanup_2026-12-23`. Not merged into main.
- Other open item: PR #3, Pi web. Outside this CAD task.
- GitHub milestones API returned an empty list; project M1 is tracked in the project documents. No milestone completion inferred.

## Current Fusion evidence

[Job 286](../bridge/results/286_read_current_after_github_update.json) reads saved/latest **v125**, unmodified, 378 solids, timeline/marker 1025, with the earlier cleanup283 tag still present. The five native volumes agree with the PR #5 manifest to its printed six-decimal precision. This verifies manifest/native consistency; it does not independently verify the remote STL geometry or physical fits.

Compared with the v124 candidate, Floor_B, Deck_Rear, Cover_Front and Cover_Rear have identical native volumes. Deck_Front has 9.560169267 mm³ additional material. All 373 unrelated solid snapshots are unchanged.

[Job 287](../bridge/results/287_check_v125_protected_voids.json) checks the 180 prior cylindrical/conical void gauges without editing the model. 176 have no material increase above 0.001 mm³. Four increases are at old ESP32 positions on Deck_Front: (165.5,78.2), (208.9,27.39), (160.5,25.68), (193.46,78.2). Job204 intended to fill the old ESP32 footprint using rounded centers (166,78), (209,27), (160,26), (193,78), explaining the residual crescents. Current ESP32 mounting axes from job204 are (161.5,68.3), (207.5,68.3), (174.4,20.3), (201.4,20.3), distinct from these four legacy positions. The four increases sum to the Deck_Front volume change. Do not describe v125 as an unchanged 180-void result; keep this explicit retirement reconciliation.

Job284 stopped before editing/export because no chassis was active. Job285 did not pass its obsolete v124 timeline expectation; it made no geometry edit/save. Their failed logs remain as evidence. Job286 confirms v125 supersedes the pending v124 export. Do not replay either job or create a redundant v124 print release.

## Resume

1. Preserve the existing local CAD audit and other chats' dirty Gantt/IR files. Integrate the two main commits without overwriting those edits when updating the working tree; no integration was performed in this check.
2. Reuse/review the existing v125 release on PR #5 before producing any further STL. Do not merge that PR or claim its STL validation independently completed from this metadata check alone.
3. Finish the CAD evidence/Notebook/current catalog handoff against v125 and the Ruby plan. Existing printed pieces do not need automatic reprinting solely for retired-hole cleanup. Physical N20 fit, switch/cable/cover fit and Ruby J4 remain open; no full-robot test was started.

## Authorized continuation completed on 24 December

Joo subsequently authorized validation and synchronization. Main was fast-forwarded to4503df1 with all ten dirty-file hashes and81 prior untracked-file hashes preserved first. Original PR5 coarse meshes were independently rejected; fresh high-refinement v125 exports passed176 native protected-surface checks,3wire checks, mesh aperture checks and145 assembly pairs. The original PR bytes remain in commitb225f5f; repaired PR commitb7dac3f replaces five meshes and records both dispositions. Its history was merged into localmain, with the current32-position catalog added. No geometry edit/save or old-job replay occurred during validation. Four foreign Gantt/IR files remain uncommitted and must stay byte-identical to the preservation snapshot. See the current WORKLOG for the resulting handoff; the earlier read-only snapshot above remains history.
