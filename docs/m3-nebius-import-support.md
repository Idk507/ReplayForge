# Nebius support packet: digest import fails during registry pull

Prepared 2026-10-26. This packet contains public image identities and operator
metadata only. It contains no API key, signing key, customer source or raw logs.

To: contree@nebius.com

Subject: Sandboxes image import: valid Python OCI digest returns registry HTTP 404

Hi Nebius Sandboxes team,

ReplayForge needs a provenance-bound Python runtime for a small repair workflow.
A single direct REST image import was accepted, but failed inside the registry
pull with HTTP 404. We independently fetched the public manifest successfully
and verified its SHA256. We have preserved the operation and will not repeat it.

- Project: `aiproject-e00bzf586kz2r694kr`
- Operation: `01a17900-0b82-7006-9584-77d718afd5fa`
- UTC observation: `2026-10-26T16:16:51.377001Z`
- Endpoint: `POST https://api.tokenfactory.nebius.com/sandboxes/v1/images/import`
- Client: HTTPX 0.28.1, installed contree-sdk 0.3.6 (SDK import/retry wrapper unused)
- Status: accepted operation, terminal `FAILED`, no result image
- Registry failure: HTTP 404 pulling
  `registry-1.docker.io/library/python@sha256:57d96f71de145a98e7ceca18ee4ade77bba4103a33a72dfaea026b23625c6bf0`
- Independently resolved platform: `linux/amd64`, official Python `3.12-slim-bookworm`
- Source index digest: `sha256:6a0e06f5ba0b373d051aabd3fffb9b873f27f9a2a3a14bcbe37dee6f0e3bbc70`
- Request SHA256: `55e73c24b627976bf85ed0f5982a38f80ebfc6ee34b0126bdffe33a600958884`

Exact public request body (target tag intentionally omitted):

```json
{
  "registry": {
    "url": "docker://docker.io/library/python@sha256:57d96f71de145a98e7ceca18ee4ade77bba4103a33a72dfaea026b23625c6bf0"
  },
  "timeout": 120
}
```

An earlier platform digest also failed with registry HTTP 404:
`01a173a3-0a88-765e-91e1-7a4a476328da`, source
`sha256:2986c55feb36e6cae00fa1fefb454283e4b33f35e75ff8bdd123b134130be301`.
Docker Hub still returns HTTP 200 for that manifest and its body hash matches.
A bounded operation-history query found no operations in the separate historical
index-attempt window; we do not treat that as permission to resubmit it.

Could you confirm whether digest-addressed registry imports are supported and
investigate the 404 in the accepted operation? If digest syntax is unsupported,
please provide the supported method to bind an imported snapshot to an exact
OCI manifest/platform, including any rootfs conversion differences.

On 2026-10-27 the exact platform manifest returned HTTP 200 from Docker Hub
with a matching SHA256; HEAD requests for its config and all four layer blobs
also returned HTTP 200. This proves availability from our client at that time,
not from your import worker. Please identify the exact registry endpoint and
object type that returned 404, the resolved reference/platform, and whether
registry challenge, Accept headers or reference normalization affected the pull.
Please provide a documented import example and digest/platform binding method.
Sanitized evidence: `docs/evidence/m3-registry-blob-diagnosis.json`.

For runtime qualification, we also need confirmation of retention/deletion
behavior for uploads, saved images, operation records and captured streams. We
will keep unsupported controls unknown until their scope is established.

Thanks.

## Retained local evidence

- `docs/evidence/m3-runtime-current-oci-source.json`
- `docs/evidence/m3-runtime-readonly-diagnosis-20261026.json`
- `docs/evidence/m3-runtime-import-fresh-attempt.jsonl`
- `docs/evidence/m3-runtime-import-fresh-result.json`
- `docs/evidence/m3-runtime-import-failure-support.json`
- `docs/evidence/m3-index-operation-history-discovery.json`

No message has been sent. Provider billing was not returned. This import failure
is not a baseline/candidate/clean execution or an M3 gate result.
