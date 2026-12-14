<!-- File UUID: 1f3c61b2-8a47-4d0e-9c13-5e7a2f4d6b80 -->
<!-- Feature: 1f3c61 · 2026-12-14 · hermes-on-overwatch -->
# Hermes fork on Overwatch + OCP

**TLDR:** Hermes runs its agents as OCP guests; uploads cross on ocpfs.

![Hermes fork on Overwatch, four seams](arch/hermes-fork-on-overwatch-3eafe4.v1.png)

Phone width: [arch/hermes-fork-on-overwatch-mobile-3eafe4.v1.png](arch/hermes-fork-on-overwatch-mobile-3eafe4.v1.png)

Rebuilds the 2026-12-10 fork rework (lost before it was pushed) against the canonical
architecture in andrewhopper/overwatch `docs/ARCHITECTURE.md` (PR 72) and the running slice in
overwatch `integrations/hermes/` (PR 38). Every delta is off unless its env var is set, so the fork
behaves as upstream by default.

## Mapping: Hermes internals to the canonical pieces

| Id | Hermes internal | Canonical piece (ARCHITECTURE.md) | In this branch |
|---|---|---|---|
| M1 | Process management: dashboard chat runs the agent in-process | AE2 guest placed by `ocp run` on an AEH node (§1, §5) | **F3** launcher seam, built |
| M2 | File store: browser uploads in `<profile>/uploads` | ocpfs export backed by the storage gateway, mounted read-only in the guest (§5.3) | **F4** publish + redeem, built |
| M3 | Database: SQLite `state.db` under `HERMES_HOME` | stays SQLite on the guest's `/memory` export; no new persistence provider | placement only (overwatch `guest.py`); dashboard reading guest sessions is next |
| M4 | Front-end/back-end messaging: TUI gateway WebSocket | `ocp.io.*` frames on the bus; hook events to the overwatchd socket (§3) | pty framing in slice 1; structured chat events next |
| M5 | Identity: dashboard's own sign-in | shared broker sign-in; guests get an on-behalf-of grant (§5b) | next |

## Fork deltas

| Delta | Files | Env |
|---|---|---|
| F3 launcher seam | `hermes_cli/web_server_chat.py` | `HERMES_AGENT_LAUNCHER` (dashboard) |
| F4 uploads via ocpfs | `hermes_cli/ocpfs_uploads.py`, `hermes_cli/web_routers/uploads.py`, `tui_gateway/prompt_attachments.py` | `HERMES_OCPFS_UPLOADS_ROOT`, `HERMES_OCPFS_UPLOADS_EXPORT` (dashboard); `HERMES_OCPFS_UPLOADS_MOUNT` (guest) |

F4 wiring on the Overwatch side: the launcher adds `-v hermes-uploads:/uploads:ro` to `ocp run` and
sets `HERMES_OCPFS_UPLOADS_MOUNT=/uploads` in the guest env. On a localhost host the export is a
directory under the host's volume root, which is what `HERMES_OCPFS_UPLOADS_ROOT` points at.

## Tests

`PYTHONPATH=. python -m pytest --noconftest tests/hermes_cli/test_ocpfs_uploads.py`: 10 pass
(roundtrip, path traversal, symlink escape, size cap, tampered bytes, unset env).
Not run here: the full Hermes suite and a live dashboard-to-guest attach.

## Folder

- `arch/`: diagram (SVG, PNG, phone PNG) and the scripts that render them
- `interface/api-changes.md`: the receipt's new `ocpfs` ref
- `model/README.md`: no DDL change
- `logic/sequence.md`: upload-to-attach sequence
- `requirements/requirements.html`: functional and non-functional
- `copy-provenance.yml`, `review.md`, `feature.yml`
