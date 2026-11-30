---
name: github-ai-collaboration
description: GitHub-based collaboration workflow for Horsebox Nav multi-assistant development - issue authorisation, review procedures, branch rules, and communication protocols. Use when creating issues, PRs, reviews, or coordinating with ChatGPT/Codex.
---

# GitHub AI Collaboration (Horsebox Nav)

This repository uses GitHub as the shared project record for all AI assistants (ChatGPT, Claude Code, Codex, gateway environments). These rules implement the collaboration agreement in `docs/AI-COLLABORATION.md` and `CLAUDE.md`.

## 1. Task authorisation (AI-COLLABORATION.md §6)

**Automated implementation requires:**
- Open GitHub issue with `[ChatGPT]` title prefix
- Clearly defined requirements and acceptance criteria
- Verifiable owner authorisation recorded in the issue
- Exact `approved` label applied by the owner
- One designated implementing assistant named
- No conflict with existing safety rules or development restrictions

**Manual implementation requires:**
- Explicit owner authorisation and defined scope

**Read-only analysis** does not authorise implementation, remote comments, or repository changes.

## 2. Branch and PR rules (AI-COLLABORATION.md §8, CLAUDE.md)

- **Branch naming:** `task/issue-N`, `fix/...`, `feat/...`, or `docs/...-issue-N`
- **Base branch:** `main` (live GitHub Pages — every merge is a production release)
- **PR requirements:**
  - References authorised issue (`Closes #N`)
  - Reports implementing assistant and environment
  - Exact head commit SHA
  - Files modified with description of changes
  - Tests executed and results
  - Safety and regression considerations
  - Known limitations and outstanding device/vehicle validation
- **No push directly to main** (AI-COLLABORATION.md §5)
- **No merge without explicit owner authorisation** for reviewed commit SHA (AI-COLLABORATION.md §16)

## 3. Single task ownership (AI-COLLABORATION.md §7)

- Only one implementing assistant owns an active task
- Others may inspect, review, recommend — not implement competing changes
- Handoff between assistants/environments requires recorded:
  - Assigned implementing assistant
  - GitHub issue
  - Development branch
  - Current commit SHA
  - Completed work and remaining tasks
  - Validation results
  - Known limitations and risks

## 4. Independent review (AI-COLLABORATION.md §9)

- **ChatGPT:** primary independent reviewer (except when it implemented)
- **Codex:** additional independent technical review when assigned
- **Review must:**
  - Inspect actual diff and current head SHA
  - Cover compliance with authorised scope, code correctness, routing/vehicle safety, security/privacy, existing functionality/regression, offline behaviour, iPhone/PWA compatibility, performance/usability, relevant automated test evidence, production deployment implications
  - Post one substantive review per reviewer per unchanged commit SHA
  - Not duplicate existing findings without new evidence
- **Conclusions:** "Changes required", "No blocking findings", "Unable to verify"
- **These do not constitute owner approval**

## 5. Automated Codex reviews (AI-COLLABORATION.md §10)

Requires:
- Open PR with `codex-review` label applied by owner
- Open associated issue with authorised scope
- Explicit owner authorisation: `AUTHORISE CODEX REVIEW [FULL SHA] ISSUE [NUMBER] IMPLEMENTER [ASSISTANT]`
- Reviewer independent of implementing assistant
- Read-only repository access during analysis
- Separate controlled publisher may post review after verification
- Never modify code, apply labels, formally approve, merge, or deploy

## 6. Correction workflow (AI-COLLABORATION.md §11)

1. Findings recorded on relevant PR
2. Owner applies `corrections-needed` label to trigger authorised corrections
3. Assigned developer corrects only findings within original scope, same branch
4. Adds/updates relevant tests when behaviour changes
5. Reports new commit SHA and validation results
6. Only owner removes correction trigger after successful completion
7. Maximum three correction rounds; then escalate to owner

## 7. Communication (AI-COLLABORATION.md §16, CLAUDE.md)

- **GitHub Issues/PRs:** Shared collaboration record
- **Every substantive update identifies:** Assistant, environment, model/provider when known
- **Avoid:** Duplicate comments, repeated reviews of unchanged commits, automated response loops

## 8. Production protection (AI-COLLABORATION.md §5, CLAUDE.md)

- Horsebox Nav is a live iPhone PWA on GitHub Pages
- `main` = production — every merge is a release
- **Never:** Push directly to main, merge without owner authorisation, auto-deploy, change production settings without approval, trigger fuel publishing without approval
- **Owner-imposed freeze must be respected** until explicitly lifted

## 9. Validation (AI-COLLABORATION.md §14, AGENTS.md)

When authorised and environment available:
```bash
cd tests
npm install leaflet@1.9.4 leaflet-rotate@0.6.2
./run_all.sh
```
- **Code changes:** Tests workflow must pass on PR
- **Documentation-only:** Static diff validation, browser tests not required (but must say so)
- **Distinguish:** Personally executed tests, CI results independently inspected, results reported by developer, tests not executed/unavailable, physical iPhone/vehicle testing still required

## 10. Security (AI-COLLABORATION.md §15)

- Never commit/expose: HERE API keys, Fuel Finder credentials, GitHub tokens, OmniRoute keys, private user info, private journey/location records, sensitive diagnostic data
- Least-privilege credentials, authorised AI providers
- Automated review credentials isolated from implementation/publishing credentials
- Review comments must not expose raw credentials or private records

## 11. Safety-critical invariants (CLAUDE.md, AI-COLLABORATION.md §12)

**Never weaken these safeguards:**
- HERE routing: `transportMode=truck` with vehicle dimensions, axles, gross/current weight
- Critical restriction notices block real drives (`canDrive`)
- Missing restriction data → "None reported for your lorry" (never "safe")
- Fuel access unknown → "Lorry access: unknown"
- Route age > 36h blocks real drives
- Different truck/load blocks real drives
- Road closure / pending fuel-stop blocks real drives
- Reroute failure → guidance suspended ("follow road signs")
- UK goods vehicle speed limits (GB/Scotland), never exceed signed limit
- Conservative estimated limits for unknown road types