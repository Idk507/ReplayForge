# Command reference

What each command does, what every argument means, and what it changes. Sections
are added as new command sets come up. Commands that need `sudo` are run by the
user; an assistant never enters your password.

Conventions: `$USER` is your Linux username; `$(...)` runs a command and inserts
its output; `&&` runs the next command only if the previous one succeeded.

---

## 1. Installing Docker Engine inside WSL Ubuntu

Why: OpenShell sandboxes use host networking. With Docker Desktop that means the
Docker VM's loopback, so the sandbox cannot reach the gateway in WSL. A native
engine in the same distro fixes this.

### 1.1 Prerequisites
```bash
sudo apt-get update && sudo apt-get install -y ca-certificates curl
```
| Part | Meaning |
|---|---|
| `sudo` | run as root; asks for your password; needed to change system packages |
| `apt-get update` | refresh the package index (list of available packages and versions); installs nothing |
| `&&` | run the install only if the update succeeded |
| `apt-get install` | install packages and their dependencies |
| `-y` | answer "yes" to prompts so it does not stop and wait |
| `ca-certificates` | trusted root certificates, so HTTPS downloads can be verified |
| `curl` | command-line downloader used in the next steps |

### 1.2 Docker's signing key
```bash
sudo install -m 0755 -d /etc/apt/keyrings && sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc && sudo chmod a+r /etc/apt/keyrings/docker.asc
```
| Part | Meaning |
|---|---|
| `install -d` | create a directory (not copy a file) |
| `-m 0755` | permissions: owner read/write/execute, everyone else read/execute |
| `/etc/apt/keyrings` | standard place for apt repository signing keys |
| `curl -f` | fail with an error on HTTP errors instead of saving an error page |
| `curl -s` | silent: no progress bar |
| `curl -S` | still show an error if `-s` hides one |
| `curl -L` | follow redirects |
| `-o <file>` | write the download to this file |
| `…/ubuntu/gpg` | Docker's public signing key; apt uses it to check packages really come from Docker |
| `chmod a+r` | make the key readable by all users (apt runs unprivileged during checks) |

### 1.3 Docker's apt repository
```bash
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" | sudo tee /etc/apt/sources.list.d/docker.list
```
| Part | Meaning |
|---|---|
| `deb [...] URL suite component` | one apt source line: binary packages from this URL |
| `$(dpkg --print-architecture)` | your CPU architecture, e.g. `amd64` |
| `signed-by=…docker.asc` | trust only this key for this repository (not the whole system) |
| `$(. /etc/os-release && echo $VERSION_CODENAME)` | reads the Ubuntu release name (24.04 = `noble`) |
| `stable` | the stable Docker release channel |
| `\| sudo tee <file>` | write the line to a root-owned file; `tee` is used because `sudo echo > file` would write as you, not root |

### 1.4 Install the engine
```bash
sudo apt-get update && sudo apt-get install -y docker-ce docker-ce-cli containerd.io
```
| Package | Meaning |
|---|---|
| `docker-ce` | the Docker daemon (engine) |
| `docker-ce-cli` | the `docker` command |
| `containerd.io` | the container runtime the daemon uses |

### 1.5 Start it and allow your user
```bash
sudo usermod -aG docker $USER && sudo systemctl enable --now docker
```
| Part | Meaning |
|---|---|
| `usermod -aG docker $USER` | **a**ppend your user to the **G**roup `docker` (without `-a` it would replace all your groups). Members can use the Docker socket without sudo. Takes effect at next login |
| `systemctl enable` | start the service automatically at boot |
| `--now` | also start it right now |
| `docker` | the systemd service name |

Side effect to know: members of the `docker` group can effectively become root on
that machine. Only add accounts you trust.

### 1.6 Restart WSL and verify
```powershell
wsl --shutdown
```
Stops all WSL distros so the group change and systemd state reload. Reopen Ubuntu afterwards.
```bash
docker info | grep -E "Server Version|Operating System"
```
| Part | Meaning |
|---|---|
| `docker info` | show daemon details |
| `\| grep` | keep only matching lines |
| `-E` | extended regular expressions, so `\|`-style alternation works |
| `"Server Version\|Operating System"` | match either label; it should say Ubuntu, not Docker Desktop |

---

## 2. OpenShell (NVIDIA) gateway and CLI

```bash
openshell status
```
Asks the local gateway for health. Shows the gateway name, URL
(`https://127.0.0.1:17670`), connection state and authentication (mTLS).

```bash
openshell gateway list
```
Lists configured gateways; `*` marks the active one.

```bash
systemctl --user restart openshell-gateway && openshell status
```
| Part | Meaning |
|---|---|
| `systemctl --user` | manage services of your own user session (not system-wide) |
| `restart openshell-gateway` | stop and start the gateway service |
| `openshell status` | confirm it is back. Wait a few seconds after restart: an immediate call can say "connection refused" while it starts |

```bash
systemctl --user status openshell-gateway --no-pager
journalctl --user -u openshell-gateway --no-pager -n 25
```
| Part | Meaning |
|---|---|
| `status` | is the service running, plus recent log lines |
| `--no-pager` | print everything instead of opening a scrolling viewer |
| `journalctl` | read the systemd log |
| `-u <unit>` | only this service |
| `-n 25` | last 25 lines |

### 2.1 Sandbox lifecycle (what the spike ran)
```bash
openshell sandbox create --name rf-spike-5 --cpu 1 --memory 1Gi -- sleep 200
```
| Part | Meaning |
|---|---|
| `sandbox create` | make an isolated container-based sandbox |
| `--name` | give it a name (auto-generated if omitted) |
| `--cpu 1` | limit to 1 CPU core (`500m` = half) |
| `--memory 1Gi` | limit memory to 1 GiB |
| `--` | everything after is the command to run inside, not an option |
| `sleep 200` | the sandbox's main process. When it exits the sandbox becomes `Completed` and refuses later commands, so a long-lived process keeps it `Ready` |
| `--from <image>` | (not used yet) start from another image or rootfs tar |
| `--policy <file>` | (not used yet) custom sandbox policy YAML |
| `--no-keep` | (not used) delete it after the command exits |

```bash
openshell sandbox list
```
Shows each sandbox's name, creation time and phase (`Ready`, `Completed`, `Error`).

```bash
openshell sandbox exec -n rf-spike-5 --timeout 20 -- sh -c 'id; uname -r'
```
| Part | Meaning |
|---|---|
| `exec` | run a command in a running sandbox |
| `-n <name>` | which sandbox |
| `--timeout 20` | stop the command after 20 seconds |
| `-- sh -c '…'` | `sh -c` runs the quoted string as a shell command; `id` shows user/group, `uname -r` the kernel |

```bash
openshell sandbox upload rf-spike-5 /tmp/t_inert.py /tmp/t_inert.py
openshell sandbox download rf-spike-5 /sandbox/out/result.txt /tmp/dl
```
`upload <name> <local> [dest]` copies a local file in. `download <name> <path> [dest]`
copies a file out. Observed: downloads worked for paths under `/sandbox`.
Outside a Git work tree uploads warn that `.gitignore` filtering is not applied.

```bash
openshell sandbox delete rf-spike-5
```
Removes the sandbox and its state (copy files out first). Cleanup can finish a few
seconds after the command returns.

---

## 3. WSL and Docker diagnostics

| Command | What it does |
|---|---|
| `wsl -l -v` | list WSL distros, state and WSL version |
| `wsl -d Ubuntu -- <cmd>` | run one command in the Ubuntu distro. `-d` picks the distro; `--` ends wsl's own options |
| `wsl -d Ubuntu -- bash -lc '<cmd>'` | `bash -l` loads your login profile (PATH), `-c` runs the quoted string |
| `wsl -d Ubuntu -- bash -s < file` | run a script fed on stdin. Caution: a command inside that reads stdin (like `openshell sandbox create`) can swallow the rest of the script; add `</dev/null` or run from a file |
| `docker inspect <container> --format '{{json .HostConfig.NetworkMode}}'` | print one field of a container's configuration (this showed `host` networking) |
| `ss -ltn` | list listening TCP sockets (`-l` listening, `-t` TCP, `-n` numeric) |
| `zcat /proc/config.gz \| grep LANDLOCK` | read the running kernel's build options to check a feature exists |
| `sha256sum file` | print a file's SHA-256, used to prove an upload arrived unchanged |

---

## 4. Project quality gates (Windows, repo root)

| Command | What it does |
|---|---|
| `uv run ruff check .` | lint all Python (`uv run` uses the project's pinned environment) |
| `uv run ruff format --check .` | verify formatting without changing files |
| `uv run mypy` | static type check of the configured typed modules |
| `uv run pytest tests/unit tests/contract -q -x` | run those tests; `-q` quiet, `-x` stop at the first failure |
| `uv run -m scripts.test_postgres` | full backend run against a throwaway PostgreSQL (creates and drops its own databases/roles) |
| `git push origin <branch>` | publish the branch's commits to GitHub; never forced |

---

## 5. OpenShell adapter checks (this repo)

```powershell
uv run python -m scripts.check_openshell --live --wsl-distro Ubuntu
```
| Part | Meaning |
|---|---|
| `uv run` | run inside the project's pinned Python environment |
| `python -m scripts.check_openshell` | run the module as a program (the `-m` form keeps repo imports working) |
| `--live` | required opt-in: without it the script prints `NOT_RUN` and exits 2, touching nothing |
| `--wsl-distro Ubuntu` | run each `openshell` call as `wsl -d Ubuntu -- openshell …` and stage files through that distro's own filesystem |

What it does: starts an OpenShell sandbox from the pinned image digest, runs the
shared provider contract (allowlisted commands only, budget, name checks, upload/
download round-trip, idempotent destroy), and always deletes what it created. It
runs no repository code and spends nothing. Result is labelled `TEST_TRANSPORT`
because a laptop gateway is not a designated remote host.

Why files are staged under `//wsl$/Ubuntu/tmp/rf-stage` (a Windows path into the
distro): files passed through `/mnt/c` (DrvFs) arrived in the sandbox as zero bytes
in the first attempt, so the adapter stages on the distro's ext4 filesystem.

```bash
openshell sandbox create --name N --from nvcr.io/nvidia/base/ubuntu@sha256:<digest> --cpu 1 --memory 1Gi -- sleep <seconds>
```
`--from image@sha256:…` pins the exact image by content digest (a tag can change;
a digest cannot). The adapter runs this and polls `openshell sandbox list` until
the phase is `Ready`.

---

## 6. Building the pytest runner image (WSL, native Docker)

```bash
sh images/pytest-runner/build.sh
```
Run from the repo root inside WSL. It stages `Dockerfile`, `requirements.txt` and the
hash-verified wheels from `artifacts/nebius-pytest-wheelhouse/` into a temporary
directory, builds the image `replayforge/pytest-runner:0.2.0`, and prints its ID.

| Part | Meaning |
|---|---|
| `set -eu` | stop at the first error (`-e`) and treat unset variables as errors (`-u`) |
| `mktemp -d` / `trap 'rm -rf "$stage"' EXIT` | make a scratch directory and delete it when the script ends, even on failure |
| `docker build -t NAME DIR` | build an image from `DIR/Dockerfile` and tag it `NAME` |
| `docker image inspect … --format '{{.Id}}'` | print the image's content ID |

Dockerfile lines worth knowing:

| Line | Meaning |
|---|---|
| `FROM python@sha256:…` | base image pinned by digest, so it cannot change underneath us |
| `COPY wheelhouse/ /opt/wheelhouse/` | the pinned wheels are copied in; nothing is downloaded during the build |
| `pip install --no-index --find-links DIR --require-hashes -r requirements.txt` | `--no-index` forbids PyPI; `--find-links` points to local wheels; `--require-hashes` rejects any wheel whose SHA-256 differs from `requirements.txt` |
| `useradd --uid 1000 … sandbox` / `USER sandbox` | run as an unprivileged user (uid 1000), as in the default OpenShell image |
| `PYTHONDONTWRITEBYTECODE=1` | do not write `.pyc` files into the workspace |

```bash
openshell sandbox create --from replayforge/pytest-runner:0.2.0@sha256:<id> -- sleep 90
```
OpenShell uses the image already present in the local engine. `name:tag@sha256:…`
was accepted; the digest part is the image ID printed by `build.sh`.

```bash
openshell sandbox exec -n NAME --timeout 60 -- python -m pytest -q -p no:cacheprovider /sandbox/test_fx.py
```
| Part | Meaning |
|---|---|
| `python -m pytest` | run pytest as a module |
| `-q` | quiet output |
| `-p no:cacheprovider` | disable pytest's cache plugin so it writes no `.pytest_cache` |
| `/sandbox/test_fx.py` | the file uploaded earlier; the adapter only accepts `/sandbox/<name>` arguments, so an argument can never be an option like `-c` |

Opt-in live check including the pytest fixture:
```powershell
uv run python -m scripts.check_openshell --live --wsl-distro Ubuntu --pytest
```
`--pytest` adds one failing and one passing test run inside the runner image and
asserts the exit codes 1 and 0.

---

## 7. Real pytest templates through OpenShell (this repo)

```bash
openshell sandbox create --name N --cpu 1 --memory 1Gi --detach --no-tty \
  --policy /tmp/rf-stage/sandbox-policy.yaml \
  --from replayforge/pytest-runner:0.2.0@sha256:<id> -- sleep <seconds>
```
| Flag | Meaning |
|---|---|
| `--detach` | start the main process without attaching a client to it. Without it the sandbox waits for the creating client, and when that connection broke the sandbox stayed `Provisioning` (observed as intermittent `SANDBOX_NOT_READY`; 5 of 5 starts were fast with `--detach`) |
| `--no-tty` | do not allocate a pseudo-terminal (we are not interactive) |
| `--policy FILE` | filesystem/network policy for this sandbox (see below); the file must be readable by the CLI, so it is staged under `/tmp/rf-stage` in WSL |

```bash
openshell policy get N --full
```
Prints the effective policy of sandbox `N` (version, hash, YAML). Used to read the
default policy before writing ours.

`images/pytest-runner/sandbox-policy.yaml`, line by line:
| Key | Meaning |
|---|---|
| `filesystem_policy.read_only` | paths the sandbox may read but not change (system dirs, plus `/workspace` because pytest scans parents of the repo root) |
| `filesystem_policy.read_write` | `/tmp`, `/dev/null`, and `/workspace/repo` (the only place the extractor writes source) |
| `include_workdir: true` | also allow the sandbox working directory `/sandbox` |
| `landlock.compatibility: hard_requirement` | the kernel sandbox (Landlock) must really be enforced; `best_effort` would silently run unconfined on a kernel without it |
| no `network_policies` | nothing is allowed out; direct TCP was refused with `PermissionError` |

```bash
openshell sandbox exec -n N --timeout 60 --workdir /workspace/repo -- /usr/local/bin/python -B -I -m pytest -c /dev/null -o addopts= -q -p no:cacheprovider --import-mode=importlib --junitxml=/sandbox/replayforge-result.xml -- tests/test_good.py
```
| Part | Meaning |
|---|---|
| `--workdir` | start in the extracted repository |
| `python -B -I` | `-B` no `.pyc` files, `-I` isolated mode (ignores env vars and the user site directory) |
| `-m pytest` | run pytest as a module |
| `-c /dev/null` | use an empty config file, so repository config cannot change behaviour |
| `-o addopts=` | clear any default options |
| `-q` | quiet |
| `-p no:cacheprovider` | no `.pytest_cache` |
| `--import-mode=importlib` | import test files without changing `sys.path` |
| `--junitxml=/sandbox/…` | write a machine-readable result where the CLI can download it (the Nebius path writes `/tmp/…`; the CLI refuses downloads outside `/sandbox`) |
| `--` | everything after is a test path, never an option |

The extractor runs as `python -I -S -c <program>` with the source tar piped to its
stdin (`stdin_artifact` in the port); `-S` skips the `site` module.

```powershell
uv run python -m scripts.check_openshell --live --wsl-distro Ubuntu --pytest --real-templates
```
`--real-templates` extracts a tiny tar (modes 0755/0644 as the extractor requires),
runs a passing and a failing test through the real templates, downloads the JUnit
XML each time, and asserts exit codes 0 and 1.

---

## 8. Local baseline lane (this repo)

```powershell
uv run python -m scripts.local_baseline --live --wsl-distro Ubuntu
uv run python -m scripts.local_baseline --live --wsl-distro Ubuntu --fixed
```
| Part | Meaning |
|---|---|
| `--live` | required opt-in; without it the script prints `NOT_RUN` and exits 2 |
| `--wsl-distro Ubuntu` | run the `openshell` CLI inside that WSL distro |
| `--fixed` | control run: patches the checkout defect first, so the same test must pass; expect `INVALID_REPRODUCTION / TEST_PASSED_ON_BASELINE` |

It verifies the checkout fixture's bytes by hash, adds a reproduction test, runs the
real extractor and pytest templates in a fresh sandbox, classifies the JUnit result
with the existing `inspect_baseline` rules, deletes the sandbox, and prints an
observation. Expected result on the original source: `BASELINE_FAILURE_OBSERVED /
ASSERTION_MATCH`. The observation always has `can_authorize_verification: false` and
`advances_run_state: false`.

```powershell
wsl --terminate Ubuntu
```
Stops the Ubuntu distro immediately (like powering it off). Used to test a cold
start. `wsl --shutdown` stops every distro and the WSL VM.

```bash
openshell sandbox exec ... --env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 ...
```
`--env KEY=VALUE` sets one environment variable for the command. The application's
plan requires `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` (stops pytest loading third-party
plugins found in the environment); the template passes exactly that.

```bash
python ... -m pytest -c /dev/null ... --rootdir=/workspace/repo -- tests/test_x.py
```
`--rootdir` fixes pytest's root directory. Without it, `-c /dev/null` makes pytest use
`/dev` as the root, JUnit `classname` comes out empty, and the strict report parser
rejects the report. The application template now includes `--rootdir=/workspace/repo` itself (fixed 2026-11-11), so the OpenShell template matches it except for the junit path.

---

## 9. Local patch check (baseline -> candidate -> clean replay)

```powershell
uv run python -m scripts.local_repair --live --wsl-distro Ubuntu
uv run python -m scripts.local_repair --live --wsl-distro Ubuntu --bad-patch
```
| Part | Meaning |
|---|---|
| `--live` | required opt-in; without it the script prints `NOT_RUN` and exits 2 |
| `--wsl-distro Ubuntu` | run the `openshell` CLI inside that WSL distro |
| `--bad-patch` | use a plausible but wrong fix (dedupes by amount, not checkout id) to show that the extra oracle test catches it |

What it does, in three fresh sandboxes (each destroyed afterwards):
1. **Baseline**: original checkout source plus the reproduction test must fail with the expected assertion.
2. **Candidate**: the repository-owned candidate fix is applied in memory with a strict diff applier (exact context match, no fuzz, modify-only, tests untouchable), then the unchanged reproduction test and the oracle test must both pass, with a strictly parsed JUnit report showing exactly 2 clean cases.
3. **Clean replay**: the archive is rebuilt from the original files and the diff, must be byte-identical to the candidate archive, and passes again in a new sandbox.

Expected: good patch -> `PATCH_REPLAY_PASSED`; bad patch -> `CANDIDATE_FAILED / TESTS_FAILED`. Every observation carries
`can_authorize_verification: false`, `can_open_pull_request: false`, `advances_run_state: false`.
