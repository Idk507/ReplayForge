# ReplayForge — Codex GPT-6 Luna: Low-Token SHIP MODE

**Date:** 27 October 2026  
**Target:** Submit by 29 October, before the official 30 October 2026 10:00 PDT / 22:30 IST deadline.  
**Scope:** Existing ReplayForge repository (`Idk507/ReplayForge`). This document changes **development procedure**, not security or correctness requirements.

## 1. Why this document exists

Codex usage is being exhausted before the product is deployed. The remedy is smaller, evidence-driven coding tasks, short context, inexpensive default model, and bounded test execution. **Do not rebuild ReplayForge, add features, or rewrite the architectural documentation.** The critical gap reported in the repository is live isolated baseline → candidate → clean replay verification and public deployment. Its latest tracker reports a failed runtime OCI import (HTTP 404), local test evidence, and unfinished live acceptance; these are not deployment successes.

## 2. Model choice

Use GPT-6 Luna (`gpt-6-luna`) for limited coding changes, tests, deployment configuration, docs, and focused diagnosis. Escalate a single well-articulated problem to GPT-6.1 Sol (`gpt-6.1-sol`) only after a bounded Luna attempt shows why deeper reasoning is needed. Do not automatically switch models or perform broad rewrites.

PowerShell from repository root:

```powershell
codex -m gpt-6-luna
```

In interactive Codex, use `/model` and choose GPT-6 Luna with low/default reasoning effort if available. Verify availability in your account. Optional persistent CLI setting in `$HOME\.codex\config.toml`:

```toml
model = "gpt-6-luna"
model_reasoning_effort = "low"
approval_policy = "on-request"
sandbox_mode = "workspace-write"
```

Edit existing config carefully instead of replacing it. The specific available reasoning settings can differ by client. **Changing the Codex model does not remove usage caps**; check the product's Usage settings. API usage is separately billed and not a workaround for subscription quotas.

## 3. The shipping order

**P0 Deployment:** Get existing Next.js + FastAPI + PostgreSQL app reachable at a stable HTTPS address using the smallest supported environment. Use proper secret injection, origin/cookie settings, a real persistent database, and health endpoints. Never make an unisolated code-execution worker publicly callable. If the worker is not qualified, disable remote execution and label evidence as recorded rather than live.

**P1 One complete vertical scenario:** Reproduce the fixed checkout fixture on an approved pinned repository, collect baseline failure evidence, apply one Nemotron-generated patch, execute candidate and clean replay in a qualified sandbox, evaluate required gates, and display genuine evidence. Never treat synthetic/offline tests as evidence of live sandbox execution.

**P2 Approval and optional draft PR:** Connect exact patch digest/commit to authenticated human approval, and only then execute user-approved GitHub writes. If unavailable by the cut-off, deliver a verified downloadable patch/diff and clearly state the limitation.

**P3 Submission:** Public repo and license, hosted demo link, honest project story and actual test evidence, public demo video under three minutes, Devpost submission by October 29. Verify URLs in a clean browser.

## 4. One Codex task = one bounded engineering change

Each Codex session must have: (a) one goal; (b) at most ~3–6 specifically relevant files initially; (c) one named acceptance command; (d) a strict time/command budget; (e) no unauthorized remote actions; (f) a short final handoff. Keep the request under about 200–350 words when possible; this is a practical working guideline, not a platform-enforced token quota.

Start with `README.md`, the first 100–150 lines of `todo.md`, and **one** relevant technical guide. Read additional files only when needed. Do not recursively read all Markdown files. Do not dump the entire repository tree, history, dependency lockfile, or test output into the conversation. Use targeted search for symbols and narrow snippets. Avoid parallel subagents and repetitive exploratory tool calls.

Run targeted tests after each small change. Run the complete test suite only at a release checkpoint or when a shared core module changes. Capture output in local files, then report summary and failure excerpts rather than full logs. Never omit required safety tests and never claim a pass without actual execution.

Limit each task to one code concern, typically 1–3 production files plus related tests. Prefer small diffs. Stop if the problem requires a significant architecture redesign and present a short decision with concrete options. Never manufacture execution receipts, verification gates, production status, or measured benchmarks.

## 5. Budget and stop rules

Use a **soft** iteration budget per request: initial inspection, one implementation pass, up to two targeted test/fix cycles, then report or hand off. If blocked, stop with the actual failure, file references, attempted commands, and next single action. These are prompt instructions, not enforced API billing limits.

Codex may perform local, non-destructive edits and targeted tests in the workspace. It must ask for permission before cloud charges, public deployment, GitHub pushes/PRs, resource deletion, networked execution that can charge, credentials changes, or permission changes. Keep `approval_policy=on-request` and `sandbox_mode=workspace-write` unless an intentional operator-approved change is needed.

When a live Nebius environment is not qualified, **do not bypass the isolation gate** by executing repository code on the workstation or API host. Do not weaken auth or verification predicates to make a demo green.

## 6. Master start prompt — paste into Codex

> You are ReplayForge's delivery engineer. We have less than three days until the hackathon deadline. Work in SHIP MODE with GPT-6 Luna; conserve context and tool calls. First inspect `README.md`, only the current-focus portion of `todo.md`, and the deployment-related source/configuration files. Do not read every Markdown document, scan the entire repository, run subagents, or execute the full test suite.
>
> **One task:** identify and implement the smallest change needed to make the existing Next.js workbench and FastAPI API deployment-ready, while keeping unqualified remote code execution disabled. First report the deployment blocker and exact files you will modify in no more than 150 words; then implement the fix in the same session. Use no more than two targeted test/fix cycles. Preserve strict authentication, secret isolation, evidence integrity, and no-auto-PR rules. Do not make paid cloud calls, pushes, or deployments without approval.
>
> Update `SHIP_STATUS.md` with: current deployment capability, remaining blocker, run commands, environment variable names (never values), tested checks, and next single task. Final response must be under 200 words and include modified files, commands actually run, pass/fail results, and blocker. If genuinely blocked, stop rather than inventing success.

## 7. Subsequent task prompt — replace the TASK line

> Read `SHIP_STATUS.md` and the immediately relevant implementation file(s). Do **only** this task: **TASK: [describe one specific behavior and acceptance command]**. Preserve architecture and security boundaries. Limit edits to related files. Run only the identified tests, with at most two fix cycles. No cloud charges, external writes, sandbox shortcuts, repository-wide refactors, or speculative features. Update `SHIP_STATUS.md` and provide a concise result including real test evidence and the next single blocker. Stop after this task.

### Example small tasks

**Deploy:** `TASK: Make the API container build and pass /health/live locally using production environment-variable configuration; run exactly the Docker build and health smoke test; do not deploy.`

**Frontend:** `TASK: Wire the Next.js frontend's backend URL and cookie/CORS behavior for the intended HTTPS domain. Run frontend typecheck/build only.`

**Runtime:** `TASK: Diagnose the saved OCI image HTTP 404 using the recorded request/error and provider documentation. Propose one supported corrective action; no live billable retry.`

**End-to-end:** `TASK: Connect one existing fixed-fixture evidence manifest to the workbench with clear recorded-versus-live labeling; run affected API and UI tests only.`

**Submission:** `TASK: Audit public README, LICENSE, three-minute video link, demo URL, and Devpost checklist. Create a short list of missing items, without claiming anything is live.`

## 8. Escalation handoff to GPT-6.1 Sol

If Luna is stuck, do not ask Sol to reread everything. Prepare a compact problem statement:

```text
Goal:
Exact observed failure:
Relevant files and line ranges:
Single reproducer command:
Last two attempted fixes and results:
Safety constraints:
Requested decision or patch (one task only):
```

Use Sol only for that diagnosis. Then resume Luna for straightforward implementation and focused checks. High reasoning effort is reserved for truly difficult debugging, not the default.

## 9. Minimal SHIP_STATUS.md template

```markdown
# ReplayForge SHIP STATUS
Updated: YYYY-MM-DD HH:mm local
Release commit: <SHA>
Public demo URL: NOT DEPLOYED / <tested HTTPS URL>

## Working, with evidence
- <feature> — <test command> — <observed result>

## Critical blockers
- <one blocking fact and reproduction>

## Next single task
- <one change, file scope, acceptance command>

## Safety state
- External execution: disabled / qualified, evidence link
- GitHub writes: disabled / explicitly approved
- Secrets: injected, not committed

## Submission
- Repo/license: pending / verified
- Video: pending / verified
- Devpost: pending / submitted
```

## 10. Source references

OpenAI Codex model selection and CLI: https://learn.chatgpt.com/docs/models and https://learn.chatgpt.com/docs/cli/reference  
Codex config basics: https://learn.chatgpt.com/docs/config-file/config-basic  
Work and Codex usage: https://help.openai.com/en/articles/20001516-managing-usage-with-gpt-6-astra-in-work-and-codex  
Existing implementation status: https://github.com/Idk507/ReplayForge (README.md, todo.md; checked 27 October 2026)
