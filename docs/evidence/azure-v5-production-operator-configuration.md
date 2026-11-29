# Azure ES256 v5 operator configuration (2026-10-29)

## Status

This is an operator review template, not a deployed configuration. Azure
inventory found no ReplayForge Key Vault, Container Apps Job/managed
environment, managed identity, or ReplayForge database endpoint. The existing
ReplayForge worker entry point is local: `scripts/run_verification_worker.py`.
The intended PostgreSQL database remains on Windows loopback, so an Azure-hosted
worker cannot reach it. The Azure subscription's unrelated PostgreSQL resource
is not part of ReplayForge and must not be reused. No Azure resource, identity,
role assignment, key, or charge was created.

## Proposed smallest managed-identity host

Use an Azure Container Apps scheduled Job on the Consumption workload profile,
with one replica, one completion, parallelism 1, retry limit 0, and a bounded
execution timeout. Give the job a system-assigned managed identity. The worker
only polls durable completed verification bundles; it must not receive Nebius,
GitHub, auth-service, or model-provider credentials. Container Apps Jobs support
managed identities and scheduled/manual execution. Consumption has per-second
active execution billing and a subscription-shared free grant; check the live
subscription price calculator before provisioning.

This host is not operational until the database is reachable over an approved
private/TLS path. The current DB is `127.0.0.1` on the Windows host. A cloud job
cannot route to that loopback address. The operator must either move the
application database to a separately provisioned Azure PostgreSQL service and
perform an approved migration/restore, or provide an independently reviewed
private network path to the existing DB. Do not use the unrelated PostgreSQL
server discovered in inventory. A public database endpoint is not an acceptable
shortcut.

The Consumption profile minimum currently shown is 0.25 vCPU / 0.5 GiB. Jobs
are charged at active per-second resource rates while an execution runs. The
subscription-level monthly free compute grant is shared by all Consumption
workloads; the Visual Studio subscription's separate credit/benefit should not
be treated as a zero-cost guarantee. No host size, schedule, networking cost or
total Azure estimate is final until the DB connectivity design is priced.

## Key and trust profile

Provision a dedicated Azure Key Vault **Premium** vault in South India with the
RBAC permission model, only for this ReplayForge environment. In it, provision
one HSM-backed elliptic-curve P-256 key whose operation set is signing only.
Pin the exact returned key version; do not resolve a moving alias at runtime.
The host's system-assigned identity must use managed identity, not Azure CLI
credentials. `AzureES256KeyVaultBackend.from_environment()` requires:

```text
REPLAYFORGE_AZURE_CREDENTIAL_MODE=managed_identity
REPLAYFORGE_AZURE_GATE_KEY_ID=<stable key alias>
REPLAYFORGE_AZURE_GATE_KEY_VERSION=https://<vault>.vault.azure.net/keys/<alias>/<version>
AZURE_CLIENT_ID=<omit for system-assigned identity; set only for user-assigned>
```

Before activating the trust profile, an operator must independently inspect the
versioned key's public JWK and record its exact `kid`, `kty=EC-HSM`, `crv=P-256`,
`x`, `y`, and sign-only `key_ops`. The public JWK is not secret; private key
material must never be exported. Example read-only inspection after provisioning:

```powershell
az keyvault key show --vault-name <vault-name> --name <key-alias> --version <version> --query "key.{kid:kid,kty:kty,crv:crv,x:x,y:y,key_ops:key_ops}" --output json
```

Do not run a key-create command until the operator approves the vault, region,
SKU, name, role model, and cost. `az keyvault key create` creates a new version
when a name already exists; accidental execution can rotate the active key.
After scoped approval, the reviewed creation shape is:

```powershell
az keyvault key create --vault-name <dedicated-vault> --name <stable-gate-key-alias> --kty EC-HSM --curve P-256 --ops sign --output json
```

This command is not authorized or executed in this task. Inspect the resulting
version with the read-only `az keyvault key show` command above, record the
immutable `kid`, and validate it independently before configuring the worker.

### Separate trust roles

The deployed trust provider must return distinct, externally administered
identities for:

1. v5 gate signer (Azure non-exportable key) and independent gate verifier
   (pinned public P-256 key/version and trusted key ID);
2. receipt collector (separate public trust root/key ID); and
3. capability assessor (separate public trust root/key ID).

The same key or key ID must not be reused across roles. The current v5 durable
producer/test path is accepted, but the production deployment trust document
loader is still v4-only. Therefore a v5 trust document cannot yet be loaded by
the production startup path; do not label the following template operational.

```json
{
  "schema": "replayforge-deployment-trust-v5",
  "environment": "<operator-selected environment>",
  "gate_signer": {
    "profile": "ES256",
    "key_id": "<stable alias>",
    "key_version": "https://<vault>.vault.azure.net/keys/<alias>/<version>",
    "public_jwk": {"kty": "EC-HSM", "crv": "P-256", "x": "<base64url>", "y": "<base64url>"}
  },
  "gate_verifier": {"key_id": "<independently pinned verifier ID>", "key_version": "<exact version>", "public_jwk_sha256": "<digest>"},
  "collector_trust": {"key_id": "<independent collector ID>", "public_key_sha256": "<digest>"},
  "assessor_trust": {"key_id": "<independent assessor ID>", "public_key_sha256": "<digest>"},
  "valid_from": "<UTC timestamp>",
  "valid_until": "<UTC timestamp>"
}
```

The proposed Azure custom role definition and assignment are also write
operations and were not run. After the vault and system-assigned principal
exist, an administrator can create this narrow role (the JSON should be saved
to a reviewed local file before use):

```json
{
  "Name": "ReplayForge Gate Signer",
  "IsCustom": true,
  "Description": "Read gate key public metadata and sign gate digests.",
  "Actions": [],
  "NotActions": [],
  "DataActions": ["Microsoft.KeyVault/vaults/keys/read", "Microsoft.KeyVault/vaults/keys/sign/action"],
  "NotDataActions": [],
  "AssignableScopes": ["/subscriptions/<subscription-id>"]
}
```

Then bind only the worker's system-assigned managed identity to that role at
the dedicated vault scope:

```powershell
az role assignment create --assignee-object-id <worker-principal-id> --assignee-principal-type ServicePrincipal --role <custom-role-definition-guid> --scope <dedicated-vault-resource-id>
```

The Azure role catalog was read-only inspected: built-in `Key Vault Crypto User`
includes key update, backup, encryption/decryption, wrap/unwrap,
sign, and verify actions, so it is intentionally rejected as broader than this
signing workload. The custom role above is only a template; validate the
provider data-action names and scope in Azure before using it.

The worker adapter must validate the public-key fingerprint and exact key
version against the separately provisioned verifier trust before startup. Never
generate or promote production key material in application code.

## Key Vault permissions

Use a dedicated single-purpose vault and a custom data role assigned to the
worker identity at that dedicated vault's resource scope. The role contains only these
data actions:

```json
{
  "Actions": [],
  "NotActions": [],
  "DataActions": [
    "Microsoft.KeyVault/vaults/keys/read",
    "Microsoft.KeyVault/vaults/keys/sign/action"
  ],
  "NotDataActions": []
}
```

Do not assign Secrets User, Crypto Officer, Key Vault Administrator, key
create/update/delete, backup, restore, or recovery permissions to the worker.
The human vault/key administrator and the worker identity are separate. The
Microsoft RBAC guide says individual Key Vault object assignments do not
provide application-team isolation for administrative operations. A dedicated
single-application vault is therefore the isolation boundary; at that scope
the custom worker role contains only the read/sign actions above. The
read-only Azure CLI built-in `Key Vault Crypto User` role includes additional
key update, backup, encrypt/decrypt, wrap/unwrap and verify actions, so it is
too broad for this signer; do not assign it to the worker.

## Worker settings after host and DB are approved

The existing entry point requires an operator-owned Python trust-provider
module exposing `provide_verification_trust()`. The v5-capable provider must
remain unavailable until the deployment loader supports the schema above and
independently validates all role-separated trust anchors.

```text
REPLAYFORGE_VERIFICATION_TRUST_PROVIDER=<installed operator trust module>
REPLAYFORGE_VERIFICATION_WORKER_ID=<stable UUID for this job identity>
REPLAYFORGE_VERIFICATION_WORKER_ROLE=<future least-privilege DB role>
REPLAYFORGE_DATABASE_NAME=rf_auth_local_d448de3d7a19
REPLAYFORGE_SCHEMA_REVISION=0036
REPLAYFORGE_DATABASE_URL=<TLS-verified DSN supplied via protected secret store>
```

The dedicated verification-worker DB role does not currently exist. Existing
`rf_migrate_d448de3d7a19`, `rf_image_journal_writer`, and collection roles are
not worker identities. Derive grants from all SQL accessed by the worker and
producer; do not grant schema-wide write access. The worker must not read
`auth_credentials`, and the startup health check must enforce the exact DB,
revision, role, and non-privileged role flags.

Bounded command after the host image contains the reviewed application revision
and operator trust module:

```powershell
python -m scripts.run_verification_worker --run --max-ticks 1 --idle-seconds 1
```

This performs one bounded worker invocation; the orchestration schedule and
non-overlap policy must be reviewed with actual run duration. No automatic
restart may resubmit a provider POST; this worker only finalizes already-retained
trusted evidence.

## Existing database migration readiness

The protected backup is `C:\Users\dhanu\AppData\Local\ReplayForge\backups\replayforge-rf_auth_local_d448de3d7a19-owned-20261028T010717Z.dump`,
127,279 bytes and SHA256
`d7e326454eba0d4c5df577af4d07d0f6344ad71c690c84b350656d880ad9a434`. Its custom
archive restores to the intended DB identity. The intended DB is still at
`0031`; local Alembic head is `0036`. A fresh disposable restore was migrated
from `0031` to `0036` using the existing migration-owner role
`rf_migrate_d448de3d7a19`; it retained the one image-import attempt and three
events and had both v5 envelope columns. The disposable DB was then dropped.
This does not apply or authorize a change to the intended DB.

Exact scoped migration sequence, after separate approval and after supplying the
protected migration-owner connection through the current process only:

```powershell
# First verify through a protected local DB client: exact database name,
# effective user rf_migrate_d448de3d7a19, and current revision 0031.
# REPLAYFORGE_MIGRATION_DATABASE_URL must not be written to source or logs.
uv run --no-env-file alembic upgrade 0036
uv run --no-env-file alembic current
```

Beforehand, retain the verified backup above. If any migration fails, stop and
preserve the Alembic output and DB state; do not stamp, reset, downgrade, or
recreate the intended database. After success, confirm current revision
`0036`, the v5 envelope columns, historical image journal rows/event hashes,
and worker-role permissions. The latter role must be separately provisioned
with reviewed grants.

The preserved fixed image-preparation bindings are base image UUID
`4fa16c8f-62a9-35a4-a4ea-07b7e8cd44ae`, source digest
`5afa068f938625fde9e38cdb32747b79c105986bf4866e8828886d106adf2126`, fixed
preparation request digest
`15a1b4350b2a18cf64c2e274dc692bcdf594ddeb801e0552bd8a0b92744d414f`, and
installer digest
`f7bf1c7eb942ba319332e4824c93754319c3bfdf72cf534fe6e56541d28ad9eb`. The old
failed OCI import has its own terminal request digest
`55e73c24b627976bf85ed0f5982a38f80ebfc6ee34b0126bdffe33a600958884`; preserve
it as historical evidence and do not reuse it as a preparation request.

Read-only public list-price lookup for South India showed Key Vault Premium
HSM-protected advanced keys at USD 5 per active key-month in the first tier and
USD 0.15 per 10,000 advanced key operations. This excludes VAT, negotiated
pricing, compute, networking, logs, database and container registry. No exact
end-to-end Azure estimate is possible until the host, schedule and secure DB
networking choice are selected. A Visual Studio subscription credit is not a
spending approval.

## Existing Nebius journal and current external blockers

Read-only reconciliation found terminal failed historical import attempt
`dfef78f7-c4a6-420f-b279-85e7853f4e49`, provider operation
`01a17900-0b82-7006-9584-77d718afd5fa`, and three valid-hash events. It is not a
pytest preparation attempt. The five wheel hashes, fixed base image, plan
digest, request digest, and installer digest remain in the existing preparation
manifest/journal; no upload or setup spawn was sent. Keep that prior failed
attempt and all duplicate/uncertainty guards. Any new five-upload plus retained
setup operation still requires its own explicit billing authorization.

M3 blockers remain: production v5 startup/trust-loader integration, externally
provisioned independent trust anchors, Azure worker hosting plus secure DB
connectivity, a dedicated least-privilege verification DB role, separately
authorized intended DB migration, separately authorized Nebius preparation and
runtime diagnostic, and real trusted checkout phases. No M3/M4 completion is
claimed.

## Microsoft documentation checked on 2026-10-29

- [Key Vault Premium HSM-backed EC-HSM curves](https://learn.microsoft.com/en-us/azure/key-vault/keys/about-keys): EC-HSM P-256 is listed for Premium vaults.
- [Key Vault RBAC guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide): dedicated vault scope is the isolation boundary; operator role-assignment permission is required.
- [Container Apps managed identity](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity): system identity is supported and managed by the Container Apps resource.
- [Container Apps Consumption billing](https://learn.microsoft.com/en-us/azure/container-apps/billing): job execution compute is billed at active per-second rates; free grants are subscription-shared and network resources can add charges.
- [Container Apps Consumption sizes](https://learn.microsoft.com/en-us/azure/container-apps/workload-profiles-overview): profile minimum shown is 0.25 vCPU / 0.5 GiB.
- [Azure Key Vault pricing](https://azure.microsoft.com/en-in/pricing/details/key-vault/): public list price only; actual subscription price must be reviewed before provisioning.
