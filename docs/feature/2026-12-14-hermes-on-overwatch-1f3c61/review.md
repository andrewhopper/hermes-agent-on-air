<!-- File UUID: 1f3c61ca-3a8f-4b96-e51c-7d0a6c3e4b81 -->
# Review gate: hermes-on-overwatch (1f3c61)

## 1. Polymorphism
answer: yes
evidence: launcher seam (in-process vs OCP guest); receipt redemption branches on ref kind (install-id vs ocpfs).

## 2. Generalization
answer: yes
evidence: ocpfs.ref/v1 is harness-agnostic; any OCP guest (T3, OpenClaw) can redeem it the same way.

## 3. DRY
answer: yes
evidence: reuses publish_staged_upload, the existing file.attach copy path and WEBAPP_ATTACHMENT_MAX_BYTES; reuses OCP Volume mounts.

## 4. Bounded
answer: yes
evidence: one new stdlib module; two call sites, each a guarded branch.

## 5. Redundancy
answer: n/a
evidence: no UI change.

## 6. Rule of seven
answer: n/a
count:
evidence: no UI change.

## Decisions
- 2026-12-14 (Andrew, voice): rebuild the lost 2026-12-10 fork rework in hermes-agent-on-air.
- 2026-12-14 [inferred, Claude]: database stays SQLite on the guest /memory export; no Overwatch persistence provider.
- 2026-12-14 [inferred, Claude; from overwatch PR 37 design]: uploads cross as an ocpfs ref checked by sha256; bytes never ride the bus.
