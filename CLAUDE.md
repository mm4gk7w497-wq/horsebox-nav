# CLAUDE.md — Horsebox Nav

> Assistant names in this file stand for roles, not fixed providers. Current assignments: `roles.md` in `mm4gk7w497-wq/universal-memory`; see "Role assignments" in `docs/AI-COLLABORATION.md`.

Shared development rules for Claude Code and ChatGPT working on Horsebox Nav, a lorry sat-nav web app for a 12-tonne horsebox (iPhone PWA, hosted on GitHub Pages).

## Roles

- **ChatGPT:** architecture, UX/UI audits, performance reviews, testing recommendations and code review.
- **Claude Code:** implementation, debugging, automated tests and pull requests.
- **Project owner:** final approval for major changes and releases.

## Development rules

1. Preserve existing working functionality.
2. Prioritise safe routing for a 12-tonne horsebox, including vehicle restrictions and realistic journey times.
3. Never treat missing routing restriction data as proof that a road is safe.
4. Preserve offline navigation capabilities and the existing safety warnings.
5. Keep the interface mobile-friendly, particularly on iPhone.
6. Avoid unnecessary dependencies or large architectural changes.
7. Never commit credentials, API keys or private user information.
8. Update documentation when behaviour changes.
9. Run relevant automated tests after modifying code.
10. Do not change production settings or deploy unapproved features without the project owner's approval.

## Collaboration workflow

- Use a separate development branch for significant changes.
- Commit changes with clear descriptions.
- Prefer pull requests for review rather than pushing significant changes directly to `main`.
- Provide ChatGPT with the GitHub pull request URL for independent review.
- Respond to review findings with specific fixes and tests.
- Do not merge significant changes until the project owner approves.

## GitHub as the shared channel

GitHub Issues and pull requests in this repository are how ChatGPT, Claude Code and the project owner communicate about development work.

- **Picking up tasks.** When the project owner asks Claude Code to check for ChatGPT tasks, it reads the open Issues and takes only those whose title starts with `[ChatGPT]`. Manual pickup stays available: the owner can ask at any time. Owner-configured event routines may also pick up approved `[ChatGPT]` issues without being asked (see **Approval label**); there is no other continuous monitoring.
- **Requirements.** Claude Code reads the whole issue, including its requirements, acceptance criteria and any comments, before starting. If anything is unclear or conflicts with the development rules above, it asks the owner instead of guessing.
- **Branch and pull request.** Each task is done on its own branch (for example `fix/…`, `feat/…` or `docs/…-issue-N`) and opened as a pull request that references the issue (`Closes #N`). The pull request states what changed, the validation performed and any limitations.
- **Review comments.** ChatGPT reviews the pull request through comments. Claude Code reads every review comment, answers each one with a specific fix or a reason, adds or updates tests where behaviour changes, and pushes the corrections to the same branch.
- **Approval label.** An event routine takes only an open `[ChatGPT]` issue that carries the exact `approved` label, applied by the project owner. Neither assistant may apply or remove that label. Approval of the work is not approval to merge.
- **Approval and merging.** Nothing is merged without explicit approval from the project owner, given in the conversation or on the pull request. Both assistants may appear under the owner's GitHub account, so their comments are not formal, independent GitHub approvals and do not count as the owner's approval.
- **Tests.** For code changes, the Tests workflow must pass on the pull request. Documentation-only changes do not need the browser tests, and the report must say so rather than claiming tests passed.
- **Releases.** `main` is the live app on GitHub Pages, so merging a pull request into `main` releases it.

## Review corrections

When the `corrections-needed` label is applied to an open pull request after a review says corrections are needed, the scoped correction routine runs and Claude Code makes scoped corrections to that pull request, limited to the authorised requirements, with a maximum of three correction rounds. Corrections never imply merge approval: merging needs separate explicit approval from the project owner.

## Completion reports

For each completed development task, report:

- What changed
- Files modified
- Tests executed and results
- Known issues or limitations
- Commit SHA
- Pull request URL, if applicable
- Any outstanding items requiring review

## Project layout

- `index.html` — the whole app (HTML, CSS and JavaScript in one file). No build step.
- `sw.js` — service worker: offline app shell and saved "no-signal" map pieces. Bump `CACHE` when shell files change.
- `manifest.webmanifest`, `icon-180.png`, `icon-512.png` — PWA files.
- `tests/` — Playwright + Chrome browser tests with fake HERE / Fuel Finder replies. Run `cd tests && npm install leaflet@1.9.4 leaflet-rotate@0.6.2 && ./run_all.sh`. The **Tests** GitHub workflow runs them on every change to the app or tests; a FAIL line, crash, timeout or non-zero exit fails the run.
- `tools/fuel_sync.py`, `tools/windows/`, `tools/mac/` — diesel prices from gov.uk Fuel Finder, fetched from the owner's Windows PC or Mac (Fuel Finder blocks GitHub runners and browser apps) and published to the `fuel-data` branch. The GitHub "Fuel prices" schedule is paused for that reason.
- `README.md` — user guide; keep it in step with behaviour.
- Live app: https://mm4gk7w497-wq.github.io/horsebox-nav/ (GitHub Pages from `main`, so a push to `main` is a release).

## Safety behaviour that must be kept

- Routes are requested from HERE as `transportMode=truck` with the vehicle's height, width, length, axles, gross and current weight. Restriction notices marked critical block real drives (`canDrive`); test drive still works.
- Wording stays "None reported for your lorry", never "safe". Fuel stations show "Lorry access: unknown".
- `canDrive` also blocks a route that is older than 36 hours, planned for a different truck or load, has a reported road closure, or is waiting for a fuel-stop update.
- Any change to the trip (destination, start, time, Leave at / Arrive by) cancels the planned route, and late answers from earlier requests are discarded.
- If a re-route fails or every route is restricted, guidance is suspended ("follow road signs") until a valid lorry route is found.
- The speed sign shows the vehicle's legal limit for goods vehicles (GB rules, Scotland separately) and never exceeds the signed limit; an unknown road type shows "EST. LIMIT" using the lower limit.
- HERE usage: "Keep it free" pauses services at their free monthly amount; offline map pieces are kept no longer than 7 days.
- Never store the HERE key, Fuel Finder credentials or GitHub tokens in the repository; they live on the owner's devices only.

## Shared AI collaboration

Horsebox Nav uses a shared collaboration system between ChatGPT, Claude Code, Codex and their Gateway environments.

All assistants must read and follow docs/AI-COLLABORATION.md and AGENTS.md in addition to the existing project rules.

- Claude Code remains the lead developer.
- ChatGPT provides architecture, design, planning and primary independent reviews.
- Codex provides additional independent technical reviews and explicitly assigned development work.
- Gateway environments inherit their respective assistant's assigned role.
- Only one assistant may implement a particular task at a time.
- No assistant may independently review its own implementation as an independent reviewer.
- GitHub issues and pull requests remain the shared collaboration record.
- Automated implementation requires verifiable owner authorisation and the exact owner-applied approved label.
- Automated Codex reviews require the owner-applied codex-review label and explicit authorisation for the exact pull request head SHA.
- Only the owner may apply or remove approval and correction-trigger labels.
- Review corrections remain limited to the original authorised scope and a maximum of three automated correction rounds.
- Every merge into main requires separate, explicit owner authorisation for the reviewed commit SHA because main is the live GitHub Pages application.
- No assistant or scheduled routine may automatically merge, deploy or release.

All existing routing safety, vehicle restriction, offline navigation, iPhone compatibility, testing, security and privacy requirements remain in force.

If instructions conflict or authorisation is unclear, stop and ask the project owner.

## Protocolo de trabajo obligatorio

El siguiente manifiesto es obligatorio y permanente en este proyecto. Complementa, sin sustituir, las reglas anteriores de seguridad, autorización y colaboración.

@MANIFIESTO-EFICIENCIA.md
