<!-- File UUID: 1f3c61e6-9c4b-4a52-a1d8-3f6b2e9c0d47 -->
# Model (1f3c61 · v1 · 2026-12-14)

No DDL change. Decision: Hermes keeps its SQLite store (`state.db`); in a guest it lives under
`HERMES_HOME` on the `/memory` export, which the storage gateway backs (ARCHITECTURE.md §5.3). No
Overwatch persistence provider is added to `persistence_assembly._KNOWN_PROVIDERS`.
