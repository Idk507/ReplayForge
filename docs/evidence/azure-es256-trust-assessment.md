# Azure ES256 trust assessment — 2026-10-28

## Finding

Azure Key Vault and Managed HSM document P-256/ES256 signing. Their documented
algorithm tables do not list Ed25519/EdDSA. The existing ReplayForge production
worker contract is specifically Ed25519 v4 (`sign_bytes(bytes)`, `SignedGates`,
and `GateVerifier`). Azure ES256 cannot be passed through that callback: both
schemes return 64-byte signatures, so doing so would mislabel an ES256 result as
Ed25519. Historical Ed25519 v4 envelopes and verification remain unchanged.

The operator's instruction to retain the existing Ed25519 history and use
judgment permits an additive, separately versioned v5 profile. This is a
cryptographic adapter implementation only; it is **not yet integrated into the
durable production gate producer, verification journal, worker startup, or
production trust-document loader**. Those components still accept v4 Ed25519.
No run should use this profile as production evidence until that durable
integration and its PostgreSQL acceptance are completed.

## Implementation in this checkout

- `services/verifier/azure_es256.py` defines a distinct v5 envelope with fixed
  purpose `replayforge.verification-gates.v5`, fixed `ES256` algorithm, a
  required full key-version URI, alias/key identity, and the existing typed
  gate payload.
- The Azure adapter hashes canonical unsigned v5 envelope bytes with SHA-256,
  calls the Azure SDK `CryptographyClient.sign(ES256, digest)`, and validates
  the exact returned key-version URI, algorithm, and 64-byte signature.
- The environment loader performs read-only key retrieval for the exact
  version. It requires an enabled HSM-backed P-256 signing key and constructs
  only public verifier material from its JWK. It creates no Azure resources and
  never loads or exports a private key. It now requires an explicit
  `REPLAYFORGE_AZURE_CREDENTIAL_MODE` of `managed_identity` or
  `workload_identity`; Azure CLI, developer CLI and other implicit credential
  fallbacks are rejected.
- A separately configured v5 verifier pins key ID, exact key version and P-256
  public key; it verifies the cryptographic signature and then applies the
  existing shared gate-evidence policy. v4 continues using its Ed25519 verifier.
- Azure SDK dependencies are pinned in `pyproject.toml`:
  `azure-identity==1.27.0`, `azure-keyvault-keys==4.11.2`.
- Local tests use generated synthetic P-256 keys and a fake SDK transport only;
  they are not Azure identities, resource evidence, or production trust.

## Actual verification

Command:

```powershell
uv run pytest -q --tb=short --junitxml=docs/evidence/azure-es256-trust-focused.xml tests/unit/test_azure_es256_signing.py tests/unit/test_authenticated_gates.py tests/unit/test_gate_signing.py
```

Result: **43 passed, 0 failed**, exit 0. Covered canonical ES256 signing and
verification, all seven shared gate claims, stable envelope identity on
re-verification, signature tampering, key-version substitution, test-transport
rejection, wrong algorithm response, non-P-256 trust, and fail-closed missing
or unversioned environment configuration, rejection of Azure CLI credential
fallback, and missing workload identity fields. Evidence:
`docs/evidence/azure-es256-trust-focused.xml`.

The first adapter run reported 2 failures/2 passes: the extracted shared
gate-policy routine still
referenced the old `signed` local (fixed to use its authenticated `payload`)
and the fake malformed-algorithm response was classified as a generic invalid
response, not an algorithm-specific error. The implementation remained
fail-closed; the test now asserts the actual stable invalid-response category.
The final 43-test run above is green.

Commands:

```powershell
uv run ruff check services/verifier/azure_es256.py services/verifier/authenticated.py tests/unit/test_azure_es256_signing.py
uv run ruff format --check services/verifier/azure_es256.py services/verifier/authenticated.py tests/unit/test_azure_es256_signing.py
uv run mypy services/verifier/azure_es256.py services/verifier/authenticated.py
```

Result: Ruff passed, format check passed, mypy passed (2 source files), each
exit 0. `git diff --check` passed.

After the user explicitly directed CLI use, local Azure CLI checks confirmed an
enabled Visual Studio Enterprise subscription in the same Student Ambassadors
tenant shown in Portal. `az ad signed-in-user show --query id --output tsv`
returned the signed-in principal ID (not reproduced here). A scoped
`az role assignment list` query returned `Owner` at the subscription scope, and
`az provider show --namespace Microsoft.KeyVault --query registrationState`
returned `Registered`.

The first `az resource list` attempt failed with `ResourceGroupNotFound` for
`rg-frontier-embedder-dev`. Read-only `az config get defaults.group` exposed
that as the CLI's saved default resource group; it was not changed because it
may belong to another project. A scoped read-only Azure Resource Manager call
with explicit subscription scope returned an empty Key Vault/Managed HSM list.
No Azure CLI token or credential was printed.

## Azure account and provisioning status

The required Azure Cloud Intelligence connector was called twice for a
read-only subscription inventory. Both attempts failed before reaching Azure:
`MCP SSE probe returned 404 from ngrok-free.dev` (connector returned
`UNAVAILABLE`). A subsequent read-only inspection of the already-authenticated
Azure Portal confirmed the following visible facts: an active Visual Studio
Enterprise subscription in the Student Ambassadors tenant; the current portal
principal has the **Owner** role at subscription scope; the
`Microsoft.KeyVault` resource provider is registered; the subscription lists
10 resources and none are Key Vault or Managed HSM resources; and the empty
`placement-readiness` resource group is in South India. No other subscription,
tenant membership, provider permission, Managed HSM availability, or CLI token
state was inferred. The account display name in the portal differs from the
local ReplayForge owner name and should be confirmed as the intended operator
identity before provisioning.

Azure Cloud Intelligence remains unavailable, but CLI account/subscription,
role assignment, provider registration and resource inventory have now been
checked read-only. Portal and CLI show the same subscription and tenant; the
portal account's displayed name differs from the local project owner name, so
the exact principal match has not been established.

No Azure key/vault/HSM was created, modified, or charged. No live signing call
occurred. The production worker has no provisioned Azure managed/workload
identity.
The locally generated test keys exist only inside the test process.

## Required next engineering and operator steps

1. Confirm the authenticated portal principal is the intended operator. The
   subscription-scoped Owner role and `Microsoft.KeyVault` registration are
   already visible, so no new human role grant or provider-registration change
   appears necessary for Key Vault resource administration.
2. Decide where the production verification worker runs and provision its
   non-human managed/workload identity first. The local `az login` session is a
   human developer credential and is not an acceptable production signer
   identity. Do not grant the worker identity any key permissions until the
   host identity exists.
3. After scoped approval for resource creation/cost, provision an HSM-backed
   P-256 signing key in Key Vault Premium or Managed HSM, controls for custody
   and rotation, and grant the worker identity only key read/public-key and sign
   rights. The built-in Key Vault Crypto User role includes additional update,
   backup, encrypt/decrypt and wrap/unwrap powers, so a custom role limited to
   key read plus sign is a better least-privilege fit. Pin the exact key-version
   URI and key ID. No application-generated production key.
4. Extend deployment trust with an explicit versioned v5 profile while keeping
   the v4 profile parser and verifier intact. Keep signer, gate verifier,
   collectors and assessors in separate trust roles.
5. Add durable envelope-version persistence and worker/orchestration wiring;
   independently verify the persisted v5 envelope after write. Rehearse any
   schema change only on disposable PostgreSQL and test old v4 history remains
   readable.
6. Only after a real operator identity resolves the pinned Azure key, test a
   real signature against an independently provisioned verifier anchor. This
   does not by itself qualify Nebius runtime or make M3 complete.

M3 remains incomplete: intended database migration, production worker identity
and role, actual production trust, paid Nebius image preparation, qualified
runtime, real checkout phase executions, and seven independently trusted live
gates are still outstanding.

## Durable v5 pipeline acceptance — 2026-10-28

The earlier v5 integration-gap notes above are superseded for local application
integration by this acceptance. `ProductionGateProducer`, `VerificationJournal`,
the evidence evaluator, and the worker now accept only a matched v4 Ed25519 pair
or v5 ES256 pair. The producer derives the same four persisted phases and seven
gates; the Azure envelope binds its `ES256` algorithm, key alias and immutable
Key Vault key-version URI. The journal stores the complete canonical record and
also stores the exact canonical signed-envelope bytes with explicit
`envelope_version` 4 or 5. Post-write decoding checks both byte-for-byte
equality and the matching version before signature verification. The additive
migration `0036` preserves old v4 rows (nullable new columns) and cannot be
downgraded without an archival procedure.

Controlled PostgreSQL acceptance uses an ephemeral P-256 key and fake Key
Vault transport only in test code. It is synthetic evidence, not Azure signing
or live M3 evidence. The `positive_v5` case exercised worker restart,
concurrent finalizers, all seven PASS gates, durable v5 envelope bytes,
independent signature verification, one VERIFIED transition, idempotent repeat
finalization, and rejection after stored envelope-byte tampering. Cross-profile
v4/v5 signer-verifier construction is rejected. The existing v4 positive case
also passed in the same run.

```text
uv run python -m scripts.test_postgres --pytest-target tests/integration/test_production_verification_loader.py --pytest-target tests/integration/test_verification_journal.py --evidence-name m3-azure-es256-v5-durable-acceptance.xml --timeout-seconds 1200
uv run pytest -q tests/unit/test_azure_es256_signing.py tests/unit/test_authenticated_gates.py tests/unit/test_gate_signing.py tests/unit/test_verification_worker.py
uv run ruff check services/orchestrator/production_verification.py services/orchestrator/verification_worker.py services/persistence/verification.py services/persistence/evidence.py services/persistence/memory.py services/verifier/azure_es256.py tests/integration/test_production_verification_loader.py tests/unit/test_verification_worker.py
uv run mypy services/orchestrator/production_verification.py services/orchestrator/verification_worker.py services/persistence/verification.py services/persistence/evidence.py services/persistence/memory.py services/verifier/azure_es256.py
git diff --check
```

The final combined run passed **64 tests, 0 failures, 0 errors, 0 skips** in
222.54 seconds. It covered both the production verification loader and signed
verification journal against the harness's disposable PostgreSQL 18.6 database
after replaying the local migration chain through 0036. JUnit evidence:
`docs/evidence/m3-azure-es256-v5-durable-acceptance-final.xml`. An initial
combined run had one expected assertion-order failure because the pre-existing
v4 signature-tamper fixture updated the payload/digest but not the new exact
envelope column. The fixture was corrected to mutate the v4 envelope bytes
consistently; the focused journal rerun passed **35/35**, then the final
combined run passed **64/64**. The production invariant was not relaxed.

The actual worker host remains unconfigured. The only established executable
entry point is the local process `scripts/run_verification_worker.py`; the
Azure subscription inventory contains no ReplayForge worker host or managed
identity. Local `az login` is not accepted as worker identity. The Key Vault
provider reports both `vaults` and `managedHSMs` available in South India, but
that provider-location list does not itself prove SKU/key availability or
provisioning. The CLI inventory found no Key Vault/HSM. No Azure write or key
sign operation was performed.

Read-only Azure Retail Prices API lookup for South India returned Key Vault
Premium HSM-protected Advanced Key at USD 5 per active key per month for the
first tier (<250 keys), plus USD 0.15 per 10,000 advanced key operations. The
Microsoft price page states active HSM keys and each used key version are
charged. This is public list pricing, subject to subscription agreement, tax,
currency and date; no Key Vault or signing-operation charge was incurred.
Managed HSM has a continuously billed per-pool hourly charge and should not be
selected for this single key without an explicit price review. Sources:
[Key Vault pricing](https://azure.microsoft.com/en-in/pricing/details/key-vault/),
[Key Vault key algorithm support](https://learn.microsoft.com/en-us/azure/key-vault/keys/about-keys-details),
[Managed HSM key algorithm support](https://learn.microsoft.com/en-us/azure/key-vault/managed-hsm/about-keys-details).

Operator review configuration: choose and provision the actual worker host
first, then assign it a user-assigned or system-assigned managed identity (or
an explicitly configured workload identity on a supported external host). In
South India, create an Azure Key Vault Premium vault and an HSM-protected
EC/P-256 key with sign-only use, preserve its public JWK as an independently
reviewed v5 trust anchor, and pin the returned immutable key-version URI. Grant
only that worker identity the minimum key `get` and `sign` actions at the
individual key scope using a reviewed custom role; do not grant secret access,
key creation/update, backup, deletion, or data-plane administration to the
worker. The vault administrator remains a separate human identity. Add the
v5 key alias, algorithm, public key, exact version URI, validity interval and
worker credential mode to the deployment trust document before enabling the
worker. No such resources, identities, role assignments or production v5
trust-document profile have been provisioned yet; this operator step remains
open.

### October 29 scope correction and current host inventory

Correction to the earlier recommendation above: use a dedicated,
single-purpose vault per ReplayForge environment and assign a custom data role
at that vault's resource scope containing only key read (for public JWK loading)
and key sign actions. No secrets, key administration, rotation, backup, delete,
or recovery actions belong to the worker. Microsoft's RBAC guide says
object-scope assignments do not provide application-team isolation for
administrative operations, so the dedicated vault is the isolation boundary.
The exact proposed data actions and reviewer commands are recorded in
`docs/evidence/azure-v5-production-operator-configuration.md`.

Read-only Azure CLI/ARM inventory on 2026-10-29 found no ReplayForge Key Vault,
Container Apps job/managed environment, user-assigned managed identity, or
database endpoint. A PostgreSQL Flexible Server belonging to another project
was excluded. The proposed lowest-complexity managed-identity host is an Azure
Container Apps scheduled Consumption Job, but the actual application DB is
still Windows loopback, so this host cannot start successfully until secure
database connectivity is provided. No resources or permissions were changed.

## Documentation consulted

- [Azure Key Vault key algorithms](https://learn.microsoft.com/en-us/azure/key-vault/keys/about-keys-details)
- [Azure Managed HSM key algorithms](https://learn.microsoft.com/en-us/azure/key-vault/managed-hsm/about-keys-details)
- [Azure Key Vault REST sign operation](https://learn.microsoft.com/en-us/rest/api/keyvault/keys/sign/sign?tabs=HTTP&view=rest-keyvault-keys-7.4)
- [Azure Key Vault Python SDK](https://learn.microsoft.com/en-us/python/api/overview/azure/azure-keyvault-keys-readme?view=azure-python)
- [Microsoft Azure Python SDK package index](https://learn.microsoft.com/en-us/azure/developer/python/sdk/azure-sdk-library-package-index)
- [Azure Key Vault RBAC roles and grants](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)
- [Azure built-in security roles](https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles/security)
