<!-- File UUID: 1f3c61d5-6e2a-4c38-b947-0d8f5a2e7c13 -->
# API changes (1f3c61 · v1 · 2026-12-14)

`POST /api/chat/file-upload`: unchanged unless `HERMES_OCPFS_UPLOADS_ROOT` is set. Then
`staged_upload` gains an `ocpfs` ref (and exists even without an install id):

```json
{"ok": true, "path": "...", "size": 11,
 "staged_upload": {"install_id": "...", "path": "...", "profile_home": "...",
   "ocpfs": {"schema": "ocpfs.ref/v1", "export": "hermes-uploads", "path": "work/<hex>-report.pdf",
             "size": 11, "sha256": "<hex>"}}}
```

`file.attach` (TUI gateway) with a `staged_upload` that carries `ocpfs`: when the guest has
`HERMES_OCPFS_UPLOADS_MOUNT`, the file is read from `<mount>/<path>` after path, size and sha256
checks; otherwise the upstream install-id flow runs. No UI changes.
