# M3 runtime and baseline recovery: research and implementation draft

Status: draft, 2026-10-27. This is an implementation plan, not M3 acceptance.
Preserve existing uncommitted work and all historical attempt guards.

The latest complete M3/M4 implementation handoff is
[the shared technical completion plan](m3-m4-terra-completion-plan.md). It supersedes this
draft's incomplete implementation snapshot: the baseline journal, confined
provider/controller and produced-report delivery now have initial local tests;
the complete worker, trust deployment, gate producer and live exits remain open.
Use [model routing](m3-m4-model-routing.md) for the Terra/Luna task allocation.

## What we know

- The one-shot import of a directly verified Python platform manifest was
  accepted as operation `01a17900-0b82-7006-9584-77d718afd5fa`, then failed
  during the provider's registry pull with HTTP 404. The exact internal cause is
  unknown; evidence is in `docs/evidence/m3-runtime-import-failure-support.json`.
  The support packet is `docs/m3-nebius-import-support.md`.
- The existing baseline dispatcher journals its one-use claim and operation ID.
  The ordinary baseline provider cannot supply a durable measured/confined
  backend. The existing `ProducerJournal` is scoped to replay reservations and
  cannot recover baseline measurements.
- A small authorized repository read exists, but no actual baseline, candidate,
  clean execution or three trusted receipts exist for a complete repair.

## Research and implications

- [Nebius image import](https://docs.tokenfactory.nebius.com/api-reference/sandboxes/images/import-a-container-image-from-a-registry)
  is asynchronous and imports a flattened filesystem; most OCI configuration
  is not retained. Therefore keep OCI digest, platform, provider UUID, prepared
  tree and execution configuration as distinct bindings. A catalog UUID alone
  does not prove the selected OCI manifest. Do not blindly repeat an uncertain
  or failed import; diagnose with the retained operation and provider support.
- [Execution lifecycle](https://docs.tokenfactory.nebius.com/sandboxes/concepts/execution-lifecycle)
  says a new operation starts fresh compute; saved images preserve filesystem
  state rather than a live process. Operation success and process exit must be
  inspected separately. Persist operation IDs before recovery; client closure
  does not itself prove termination or deletion.
- [Security and data handling](https://docs.tokenfactory.nebius.com/sandboxes/operate/security-and-data-handling)
  documents that networking defaults on and must be disabled for each relevant
  spawn. The same page identifies retention and deletion matters to confirm.
  A requested control or signed assertion is not a measured capability.

## Alternatives

1. **Recommended: baseline-specific durable producer journal.** Reuse the
   existing measured/confined backend and immutable action/submission journals;
   add baseline-specific append-only preparation and produced-receipt storage.
   Bind exact action, operation, plan, source tree, key, origin and expiry under
   the current lease/version/consent fence. No second POST on uncertainty.
2. **Use in-memory measured execution only.** Smaller, but a worker crash loses
   the source measurement and cannot safely restore a trusted receipt. Reject.
3. **Trust the provider image UUID or sign expected hashes.** Neither proves
   image provenance or an actual measurement. Reject.

## Ordered implementation and acceptance

1. **Local schema implemented:** additive append-only baseline preparation and producer receipt tables,
   bounded payloads, foreign keys and a nonempty-ledger downgrade guard. Validate
   upgrades, restricted grants and nonempty rollback with disposable PostgreSQL
   only: `docs/evidence/m3-baseline-schema.xml`, 2 passed. This is not yet
   applied to the configured application database. Empty rollback, concurrent
   journaling and the actual producer remain to be tested.
2. Build the baseline-specific journal: preserve actual measurements before POST;
   restore only known operations; verify canonical payloads, keys and exact
   bindings; preserve original expiry and observation times; deny stale lease,
   revoked consent, mismatch, corruption and unknown submission.
3. Compose a baseline-capable durable confined backend and provider. Keep the
   ordinary provider's measured-plan denial. Retain the signed receipt before
   delivering through the existing baseline reducer. Exercise restart, concurrent
   collection and failure paths with fake HTTP and an isolated database.
4. Resolve provider image import through a supported, documented path. Then
   independently qualify the exact image/template and provision distinct trusted
   assessor and collector keys. Unsupported controls remain UNKNOWN or FAIL.
5. Run one small authorized real repair: original failing test, retained patch,
   candidate and independent clean replay. Persist three trusted receipts and
   generate the seven deterministic gates. Inspect them in the workbench.

M3 remains open until step 5 is evidenced. Local tests and schema creation are
not evidence of live execution, provider isolation or successful verification.
M4 approval/publication is separate and is not required to establish M3.
