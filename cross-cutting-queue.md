# Cross-cutting queue

What a component sync noticed but did not act on, waiting for the weekly Sunday
pass over `docs/en/contributing/**`.

**Why this file exists.** Until 20 September 2026 every component sync carried the
cross-cutting re-check with it. That made a sync too large to finish in one
sitting, and it meant the contributing pages were re-read only when a component
happened to ship. The two halves now run on different cadences — but a component
sync still *reads* the changelog that falsifies a contributing page, and that
observation is worth more on the day it is made than a week later, reconstructed.
So a sync records it here instead of acting on it.

**The contract.**

- A component sync **appends** one entry per release range it documents, with one
  bullet per cross-cutting fact: what changed, the evidence (the changelog entry,
  or the source file and what it says), and the page it bears on. If a release
  surfaced nothing cross-cutting, it writes that sentence with the date — a silent
  no-op cannot be told apart from a forgotten step.
- A component sync **never** edits a contributing page and **never** refreshes a
  `verified:` stamp. Both assert a re-check that did not happen.
- The weekly pass **verifies each entry against source** — an entry is a lead, not
  a finding — then strikes it, in the same commit as the corrections it produced.
  Anything it cannot verify stays, with a note saying why.

## Pending

Each section below was queued by one run and waits for the next weekly pass, which verifies
every entry against source before draining it. Everything queued on 24 and 26 September was
drained by the pass of 27 September, everything queued from 27 September to 3 October by the pass of 4 October, everything queued from 4 to 11 October by the pass of 11 October, and everything queued from 12 October to 7 November — the three syncs of 7 November — by the pass of 8 November, and everything queued from 8 to 14 November — the syncs of 12 and 14 November — by the pass of 15 November, and everything queued from 16 to 22 November by the pass of 22 November, and everything queued from 23 to 28 November — the CPRMV syncs of 24, 26, 27 and 28 November, the RONL Business API sync of 27 November and the three-component sync of 28 November — by the pass of 29 November, with two carry-overs (see the table at the end).

### 29 November 2026 — carried over from the weekly pass

1. **The reasons recorded with the Linked Data Explorer's Semgrep Supply Chain accepted-risk entries** (`deepmerge`,
   `@tiptap/core`). Its `SECURITY-PIPELINE.md` at `6ce7df8` still has no accepted-findings table or per-finding
   reason, date and revisit condition, so iou-architectuur#132 stays open. (Was 22 November carry-over 1, and
   15 November, 8 November, 11 October and 4 October before it.)
2. **Score CPRMV as a fourth component, from the pass of 6 December** (the user, 29 November; was 26 November item 7,
   27 November item 6 and 28 November CPRMV item 5): write the Python reading of each recommendation. CPRMV now also
   has the register gate, the cooldown check on its requirements and the quarterly review (`46a0eaa`, release
   v2026.11.2), besides the SBOM per release, hashes, digests, the daily pip-audit and Semgrep.

### 2 December 2026 — process control, phase 0 of iou-architectuur#147

1. **PSA, a new risk for the missing independent review** (for the pass of 6 December; the user approves it). Every
   ruleset requires zero approvals, so the same person writes, approves, accepts and promotes a change; the Norm Editor
   and this site have no rulesets at all. Evidence: `docs/data/process-control.yml` (measured 1 December, approvals
   re-read 2 December), `contributing/process-control.md`. Next free R-ID, Dutch first, generic wording, naming the
   decision it bears on (AB-29 is the closest: changes only through a pull request). The measure is phase 1 of #147.
2. **The first weekly process-control measurement** (skill, Stage 6c-pc): compare with the 1 December baseline, 7 of 18
   guardrails and 27 of 46 per repository.

### 2 December 2026 — RONL Business API v2026.11.7 → v2026.12.0 (`9e8d9ec` → `a84e936`)

1. **PSA AB-18 (authorisation per case, in the backend): re-read the wording.** Within the owning organisation, only a
   task's candidates or its assignee may now claim it, complete it or request a signature on it. Evidence:
   `packages/backend/src/auth/task-access.ts`, #517, changelog v2026.12.0. Until this release the routes checked the
   organisation only. The machine-to-machine routes make no such check. Bears on
   `psa/08-security-and-privacy.md` and `psa/11-decisions-and-risks.md`; re-pin the RONL Business API to `a84e936`.
2. **`contributing/method.md`, demand 5 of the R2.1 trace** (*each task belongs to the role named for it*, now **Partly**):
   `task-access.test.ts` (8) and `task.routes.test.ts` (claim and complete refused with `403 NOT_CANDIDATE`) now cover
   it. Re-judge the verdict, and the totals that count it.
3. **`contributing/method.md`, the R2.1 journey:** `rip-r21-journey.spec.ts` now links the PSU-presentatie and passed in the
   owner's run against localhost (#518). Re-judge the rows that rest on it. It still has not run on ACC with the new
   models, which are not deployed there.
4. **Test counts:** 360 files and 5,720 tests (backend 116 and 2,954, frontend 147 and 1,865), coverage in
   `ronl-business-api/developer/testing/coverage.md`. Bears on every contributing page and data file that states the
   RONL Business API's figures.
5. **ICTU and the daily audit:** #516 reports `cross-spawn` (critical, Windows only) and `react-router` 6 (high). Check its state
   at the pass; it bears on the recommendation on known vulnerabilities.

### 2 December 2026 — CPRMV v2026.11.1 → v2026.11.2 (`0c4d236` → `17cfe59`)

1. **Nothing new for the contributing pages:** the pass of 29 November already described `requirements-review`, the
   cooldown and the quarterly review at `ad2fc91`, the same code. Re-read the live rulesets and whether
   open-regels/cprmv#54 (`SECURITY-PIPELINE.md` still calls the check not required) is closed.
2. **For the first CPRMV score on 6 December:** the cooldown blocks on a person's pull request and is only logged on
   Renovate's, keyed on the pull request's author (`SECURITY-PIPELINE.md`, *Cooldown*); eight of 15 direct dependencies
   are marked to be replaced (open-regels/cprmv#48).

### 4 December 2026 — Linked Data Explorer v2026.11.4 → v2026.12.1 (`7925e61` → `4f89f40`)

1. **A fourth package and a second public site.** `packages/dso-map-site` (dso.open-regels.nl, acc.dso.open-regels.nl) is
   an npm workspace with its own lint, typecheck, format check, tests and Renovate group. Evidence: its `package.json`,
   `renovate.json`, `SECURITY-PIPELINE.md`. Bears on every contributing page that lists the repository's packages, sites
   or addresses.
2. **Fifteen workflows, eight of which deploy** (were twelve and six). New: `azure-dso-map-site-acc.yml`, `-prod.yml` and
   `dso-map-nightly.yml`. The promotion calls four deploys. Both backend workflows first wake Azure's deployment service
   (`scripts/wake-deploy-service.mjs`, #395). Bears on the CI and deployment pages.
3. **`Build and Deploy DSO Map Site` is not a required check on `acc`** (rulesets read on 4 December). Adding it is the
   user's decision; `SECURITY-PIPELINE.md` says it can be added once it has reported. Bears on the rulesets table and on
   `contributing/process-control.md`.
4. **Test counts:** 188 files and 3,992 tests (backend 87 and 2,345, frontend 93 and 1,586, map site 8 and 61), coverage
   in `linked-data-explorer/developer/testing.md`. Script harnesses: eight, of which `npm run test:scripts` runs four.
   `promotion-targets.test.mjs` has 26 checks.
5. **Dependencies and ICTU:** 23 advisories cleared (#383) with two recorded cooldown exceptions under #378, a root override
   of node-gyp's `tar`, and `libxmljs2` that can no longer be compiled from source. #378 stays open for dompurify
   (GHSA-hrxw-jjj6-2g2j, high) until 3.5.0 is old enough on 6 December, the day of the pass: read its state again. The SBOM of
   2026.12.1 has 494 components (475 at 2026.11.4), and `dependency-register.json` gained the map site's dependencies.
6. **PSA:** a new public service and open data API without sign-in and without personal data; a machine client
   (`lde-batch`) with a role of its own beside `lde-author`; a batch that limits its own calls to a national service; and
   GitHub's scheduler judged unfit for a run with a fixed time. Read whether a decision or a risk names the public
   services, the machine-to-machine access or the DSO as a dependency, and re-pin the Linked Data Explorer to `4f89f40`.
7. **The first nightly run started by the backend** was due in the night of 4 to 5 December, and
   `DSO_MAP_NIGHTLY_ENABLED` was still `false`. Check both at the pass. The component pages that say so are
   `linked-data-explorer/developer/dso-quality-map.md` (*The nightly run*, *The daily check*), for the next component sync.

## Drained

| Pass | Entries drained | Where they landed |
|---|---|---|
| 20 September 2026 | — | The first weekly pass predates this queue: the cross-cutting re-check ran inside the RONL Business API sync to v2026.09.9, which is the run that split the two halves apart |
| 27 September 2026 | All of 24 September LDE (1–10) and RBA (1–15); all of 26 September CPSV (1–7), LDE (1–11) and RBA (1–10, 12). LDE-26 #11 (Windows `test:scripts`) is a tooling defect, filed as iou-architectuur#105 item 5 rather than documented; RBA-24 #11 (preview opt-in) is documented on the component's own `cicd.md` and `backend-development.md`, and no contributing page contradicts it; LDE-24 #4 settled by reading the four App Services from Azure (LDE `NODE\|24-lts`, RBA `NODE\|22-lts`) | `supply-chain.md`, `dependency-scanning.md`, `controls.md`, `code-standards.md`, `branch-protection.md`, `coverage-floor.md`, `build-provenance.md`, `the-gitlab-mirror.md`, `index.md`, `ictu-dependency-guideline.md`, `ci-posture-deck.md`, `development-workflow/*`, `doc-architecture/*`; source defects to iou-architectuur#105 items 8–18 |
| 4 October 2026 | Every entry of 27 September (carry-overs 1–2), 28 September RBA (1–6), 30 September RBA (1–3, 5, 7–12, and the first halves of 4 and 6), 2 October CPSV (1–4), 3 October RBA (1–7) and 3 October LDE (1–9). Carry-over 2 (the `api-specification.md` comment) was fixed by the Linked Data Explorer sync of 3 October. 2 October CPSV #4 changed before it could land: `0bf8e46` runs the live-stack preflight only for journeys that need it. 3 October RBA #1 was partly right — the RONL Business API's first audit catch was #208 (adm-zip), #303 the first on `acc`'s own tree. 30 September #4 (Semgrep UI) and #6 (85% margin) carried over above | `supply-chain.md`, `dependency-scanning.md`, `ictu-dependency-guideline.md`, `controls.md`, `branch-protection.md`, `coverage-floor.md`, `build-provenance.md`, `the-gitlab-mirror.md`, `ci-posture-deck.md` (and its Dutch translation), `code-standards.md`, `index.md`, `development-workflow/*`, `doc-architecture/openapi-rendering.md` and `technology-stack.md`; source findings to ronl-business-api (Redis Renovate hold, `SECURITY-PIPELINE.md` `main` row, docker major approval), linked-data-explorer#254 and ttl-editor |
| 11 October 2026 | Every entry of 4 October (carry-over 2, the 85% margin, now restated with the files below it), 6 October LDE (1–7), 9 October RBA (1–9), 9 October Norm Editor (3–4), 10 October CPRMV (1–3), 10 October CPSV (1–5), 10 October LDE (1–5; item 5 was done by the RBA sync of 11 October) and 11 October RBA (1–6). 9 October RBA #1 (SBOM checks cannot fail) is history in all three since #274/#354; CPRMV #1 became one sentence on `controls.md`; 4 October carry-over 1 and Norm Editor 1–2 carried over above, with a new lead on the Azure DevOps pipeline file | `supply-chain.md`, `dependency-scanning.md`, `controls.md`, `build-provenance.md`, `ci-posture-deck.md` (and its Dutch translation), `code-standards.md`, `branch-protection.md`, `coverage-floor.md`, `the-gitlab-mirror.md`, `index.md`, `ictu-dependency-guideline.md`, `development-workflow/*`, `doc-architecture/*`; no new source findings |
| 8 November 2026 | 11 October carry-over 2 (Norm Editor `build_gui`: observed in pipeline 737 — the step fails on a missing `node` without failing the job; remote tags still only `2026.07.0` and `2026.07.1`) and the first, existence half of carry-over 1 (accepted-risk entries read from Semgrep; the unreadable reasons carried over above); every entry of 7 November CPSV (1–4), LDE (1–5) and RBA (1–8). LDE #2 was partly wrong — the Linked Data Explorer already carried ten inline `nosemgrep` lines, and `aec5c34` added five; LDE #3 was wider than queued — the `follow-redirects` high is open on `acc` too. The PSA items (CPSV #4, LDE #4, RBA #4–5) were verified by the PSA re-check: AB-13, AB-08 and R-01 reworded, AB-04 updated, AB-03 / R-04 and AB-20 / R-02 unchanged. RBA #6 touched no contributing page; RBA #7 landed on the ICTU page. Found in the same pass, not queued: `ci-posture-deck.md` left `lockfile-review` out of its `acc` cells, and four pages dated three RONL Business API changes to v2026.09.11 that shipped in v2026.09.10. Carry-over 3 (Azure DevOps pipeline file) stays, still unverifiable | `supply-chain.md`, `dependency-scanning.md`, `code-standards.md`, `controls.md`, `branch-protection.md`, `coverage-floor.md`, `build-provenance.md`, `the-gitlab-mirror.md`, `ci-posture-deck.md` (and its Dutch translation), `index.md`, `ictu-dependency-guideline.md`, `development-workflow/*`, `doc-architecture/*`; `docs/{nl,en}/psa/**`; no new source findings |
| 15 November 2026 | 8 November carry-over 2 (the Azure DevOps pipeline file): settled by the user — a push of `acc` to `flevoland` deploys the acceptance site through the root `azure-static-web-apps-pipeline.yml`, which the 14 November push showed within two minutes; `az devops` is still not installed. Every entry of 12 November CPSV (1–3), LDE (1–5) and RBA (1–3), 14 November RBA v2026.11.3 (1–5) and 14 November RBA v2026.11.4 (1–7). The PSA items were verified on `main` by the PSA re-check: no status changed; AB-08, AB-17, AB-20, AB-21, AB-23, AB-18, AB-26 and AB-32 reworded, R-02 reworded with links to the closed parts (linked-data-explorer#163, ttl-editor#234), and R-16 added for the open authentication gap, generic and unlinked. Leads that did not hold: the Linked Data Explorer does not record who may start a process (only the RONL Business API enforces it), and `keycloak-js` 23.0.7 dates from February 2024, not December 2023. 14 November v2026.11.4 #6 (the BES test users in ACC and PROD) rests on the owner's note; AB-15 does not depend on it. `upstream-certs.yml` also runs on pull requests that touch its own files. Found in the same pass, not queued: the Keycloak VM's Postgres has been digest-pinned since 6 November, the RONL Business API local stack has six images, and `openapi-rendering.md` said the Linked Data Explorer's API declares no security scheme. 8 November carry-over 1 stays above | `supply-chain.md`, `dependency-scanning.md`, `code-standards.md`, `controls.md`, `branch-protection.md`, `coverage-floor.md`, `build-provenance.md`, `the-gitlab-mirror.md`, `ci-posture-deck.md` (and its Dutch translation), `index.md` (stamp only), `ictu-dependency-guideline.md`, `development-workflow/*`, `doc-architecture/*`; `docs/{nl,en}/psa/**` and the template; source findings: the Linked Data Explorer's `SECURITY-PIPELINE.md` counts eleven workflows (twelve; linked-data-explorer#342), the RONL Business API's five local images (six; added to ronl-business-api#457) |
| 22 November 2026 | 15 November carry-over 1 halved (the RONL Business API's reasons are in git; the Linked Data Explorer's two stay above). Every entry of 18 November RBA (1–7) and 22 November CPSV Editor and LDE (1–7). 18 November #5 (the two live-realm scripts) landed on no page, since none lists how the realms change; 22 November #1 was wider than queued, since zizmor-action installs zizmor from hash-locked wheels for the RONL Business API's v0.8.0 too, while its v0.8.1 update (#461) has waited on its register row since 17 November. The PSA items were verified on `main`: no status changed; AB-18, AB-19, AB-23 and R-03 reworded; R-17 added for the browser-visible citizen service number and the incomplete lookup audit, generic and unlinked. Found in the same pass, not queued: the RONL Business API accepts an ID token as a bearer token (ronl-business-api#482), and two source comments still describe zizmor-action's digest table (RBA `SECURITY-PIPELINE.md:61-75`, ronl-business-api#483; ttl-editor `.github/workflows/zizmor.yml:84-86`, ttl-editor#270) | `supply-chain.md`, `code-standards.md`, `dependency-scanning.md`, `controls.md`, `branch-protection.md`, `coverage-floor.md`, `build-provenance.md`, `the-gitlab-mirror.md`, `ci-posture-deck.md` (and its Dutch translation), `index.md`, `ictu-dependency-guideline.md`, `development-workflow/*`, `doc-architecture/*`; `docs/{nl,en}/psa/**` and the template; source findings: ronl-business-api#482 and #483, ttl-editor#270 |
| 29 November 2026 | 22 November carry-over 1 stays (the Linked Data Explorer's `SECURITY-PIPELINE.md` at `6ce7df8` records no reason per accepted Supply Chain finding). Every entry of 24 November CPRMV (1–4), 26 November `~/.claude/CLAUDE.md` and skill (1–3), 26 November CPRMV move (1–6, 8–10), 27 November CPRMV v2026.11.0 (1–5), 27 November RBA v2026.11.6 (1–5), 28 November CPSV Editor, LDE and RBA (1–11) and 28 November CPRMV v2026.11.1 (1–4). 26 November #7, 27 November #6 and 28 November CPRMV #5 (whether to score CPRMV) were settled by the user: CPRMV is scored from the pass of 6 December, carried over above as that pass's task. The ICTU assessment of 29 November is recorded: CPSV Editor 44, LDE 43, RBA 42 (R1 3 → 4 and R6 4 → 5 in all three, LDE R8 4 → 5). The contributing section had been rewritten to current state on 28 November, so most entries were already right on the new pages and landed as checks, not edits. CPRMV moved after the rewrite (`46a0eaa`: the register gate, the cooldown check and the quarterly review in Python, `requirements-review` required on `acc` and `main`; release v2026.11.2), which is most of the edits. Leads that did not hold: GitLab has no CPRMV `acc` at all (27 November #3 said "not kept current"), and the gate port 28 November #10 and CPRMV #5 called not started had landed. 28 November #2's remaining gap (the npm Renovate installs) and #8's register-only limit were on no page and were added. The PSA items were verified on `main` by the PSA re-check: chapters 3, 8, 9, 10 and 11 corrected, no status changed. Found in the same pass, not queued: CPRMV's `SECURITY-PIPELINE.md` still calls `requirements-review` "still to be added" though both rulesets require it; CPRMV's release commit is `chore: release v<version>`, not `chore: bump release to …`; the Triage sentence claimed a `SECURITY-PIPELINE.md` table in all repositories; the RONL Business API platform VM's seven `security.txt` files have expired | `controls.md`, `dependency-scanning.md`, `supply-chain.md`, `branch-protection.md`, `index.md`, `coverage-floor.md`, `the-gitlab-mirror.md`; stamps only on `code-standards.md`, `build-provenance.md`, `development-workflow/*`; `ictu-dependency-guideline.md` and `docs/data/ictu-assessments.yml`; `docs/{nl,en}/psa/**` and the template; source findings: open-regels/cprmv#54 (the `SECURITY-PIPELINE.md` ruleset text), ronl-business-api#512 (the expired `security.txt`); the TTL and LDE `.npmrc` Renovate comments are covered by linked-data-explorer#373 |
