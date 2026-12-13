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
drained by the pass of 27 September, everything queued from 27 September to 3 October by the pass of 4 October, everything queued from 4 to 11 October by the pass of 11 October, and everything queued from 12 October to 7 November — the three syncs of 7 November — by the pass of 8 November, and everything queued from 8 to 14 November — the syncs of 12 and 14 November — by the pass of 15 November, and everything queued from 16 to 22 November by the pass of 22 November, and everything queued from 23 to 28 November — the CPRMV syncs of 24, 26, 27 and 28 November, the RONL Business API sync of 27 November and the three-component sync of 28 November — by the pass of 29 November, and everything queued from 30 November to 5 December — the process-control phase 0 of 2 December, the RONL Business API and CPRMV syncs of 2 December and the Linked Data Explorer sync of 4 December — by the pass of 6 December, with four carry-overs (see the table at the end).

### 6 December 2026 — carried over from the weekly pass

1. **The reasons recorded with the Linked Data Explorer's Semgrep Supply Chain accepted-risk entries** (`deepmerge`,
   `@tiptap/core`). Its `SECURITY-PIPELINE.md` at `365cd01` still has no accepted-findings table or per-finding
   reason, date and revisit condition, so iou-architectuur#132 stays open. (Was 29 November carry-over 1, and
   22 November, 15 November, 8 November, 11 October and 4 October before it.)
2. **For the Norm Editor component sync (the user, 6 December): the Norm Editor runs GitHub Actions.** `main` at
   `bc3dad4` carries `.github/workflows/deploy-acceptance.yml`, `deploy-production.yml` and `renew-certificate.yml`
   (`b57c7ef`), which run in the public repository `open-regels/norm-editor` (same `main`). Every acceptance run tests
   the four services, then fails at *Log in to Azure* (5 of 5 since 4 December); production is a manual promotion of an
   image SHA; the repository has no rulesets and `main` is unprotected. `.gitlab-ci.yml` is still there. Pages that say
   otherwise: `index.md` (GitLab CI), `supply-chain.md` (*no GitHub Actions*), `branch-protection.md` (deploy table, no
   deploy job), `code-standards.md`, `coverage-floor.md`, `dependency-scanning.md`, `the-gitlab-mirror.md` (GitLab its
   only remote), and the process-control record's `protection-gap` text, which names only GitLab. Settle `ci_repo` and
   the clone's remotes in that sync first. The five contributing pages re-stamped on 6 December dropped the Norm Editor
   from their stamps for this reason.
3. **CPRMV `acc` (`61817f0`) is ahead of what the contributing pages describe** (they were last verified at `ad2fc91`),
   with CI changes not yet on `main`: a specification build in a digest-pinned container (`html/build.Dockerfile`,
   pandoc and PlantUML checked by `sha256sum`), `spec.yml` checking that the committed specification is what the sources
   build (not a required check), and a daily audit of the specification's npm lockfile (`scripts/audit-npm-lock.sh`,
   `fcb6d52`), whose pull-request runs failed on `basic-ftp` and `js-yaml`. Seven workflows, not six. Re-check
   `supply-chain.md`, `dependency-scanning.md`, `controls.md` and `coverage-floor.md` once it is promoted; the five pages
   re-stamped on 6 December dropped CPRMV from their stamps until then. open-regels/cprmv#54 is still open.
4. **The process-control record covers six repositories; two more exist.** `open-regels/lvg` has the same two rulesets
   as the applications and is on the `~/.claude/CLAUDE.md` list of repositories changed only by pull request, and
   `open-regels/norm-editor` (item 2) has none. Adding either moves the denominator (iou-architectuur#147). Also a
   candidate guardrail: no ruleset requires an up-to-date branch.

### 8 December 2026 — Linked Data Explorer v2026.12.1 → v2026.12.2 (`main` `b7c226f`)

1. **LDE `acc` requires seven checks: `Build and Deploy DSO Map Site` joined the ruleset** (#405, closes #398; read with
   `gh api repos/sgort/linked-data-explorer/rulesets` on 8 December: `audit`, `scan`, `deploy`, `Build and Deploy
   Frontend`, `Build and Deploy ROPA Site`, `lockfile-review`, `Build and Deploy DSO Map Site`; `main` unchanged at
   `audit`, `scan`). Bears on `branch-protection.md` (LDE's required checks), `supply-chain.md`, and the LDE cells of
   `docs/data/process-control.yml`.
2. **LDE pins zizmor-action v0.9.2 at `1b4550e9`**, recorded in `SECURITY-PIPELINE.md` (#401, #406); zizmor itself stays
   at 1.29.0. Bears on `supply-chain.md` wherever it names the zizmor-action pin.
3. **The Renovate cooldown was described wrongly in all three applications** (LDE #409, `1ca3912`; the changelog says
   the same correction went to ttl-editor and ronl-business-api). With `min-release-age` in `.npmrc`, Renovate passes
   npm no `--before` and leaves the 14 days to npm, for update pull requests and lock-file maintenance alike; there is
   no "stricter of two cutoffs" and no retry on `ETARGET`. A security fix younger than 14 days stops at npm and needs a
   hand-made lockfile update with `--min-release-age=0`. Bears on `dependency-scanning.md` and `supply-chain.md`. Not
   for this queue but noticed: the RBA component page `ronl-business-api/developer/cicd.md` (around line 684) still
   says pull requests retry without the cutoff on `ETARGET`, for the next RBA sync.
4. **LDE #378 (dompurify GHSA-hrxw-jjj6-2g2j) and #388 (DMN 1.1 on Operaton) are closed**: dompurify 3.5.0 (#407),
   and the DMN download names unnamed outputs (#404). `ictu-dependency-guideline.md` cites the red daily audit on the
   `dompurify` high (R10 row and the 6 December narrative); re-read LDE's audit state at the next pass.

### 8 December 2026 — CPRMV v2026.11.2 → v2026.12.0 on `acc` (`ba31b3b`, not yet on `main`)

Read on `origin/acc`; production (`main` `17cfe59`) is unchanged. Most of carry-over 3 above lands here.

1. **CPRMV's rulesets: `acc` requires six checks, `main` five.** `gh api repos/open-regels/cprmv/rulesets` on 8 December:
   *acc supply-chain gate* `audit, scan, test, build, requirements-review, e2e` (`e2e` added by #71); *main promotion
   gate* `audit, scan, test, build, requirements-review`. Bears on `branch-protection.md` and CPRMV's cells in
   `docs/data/process-control.yml`.
2. **CPRMV has a per-file branch-coverage floor of 90%, with a ratchet**, enforced in CI's `test` job
   (`scripts/check-coverage.py serve_api/coverage.json serve_api/coverage-ratchet.json`; run 107: "every file reaches 90%
   or its ratchet (0 listed)") — on `acc` only. Bears on `coverage-floor.md`, the CPRMV tests row in
   `ictu-assessments.yml` (floor `false` → `true` once read at the pass's head) and process control's coverage guardrail.
3. **CPRMV's tests row grows.** At `ba31b3b`: 21 unit test files in `serve_api/test/unit` (197 tests, 13 xfail), 2
   specification test files in `html/test` (49), `serve_api/test/e2e` and `serve_api/test/live` (14 and 12 in run 107),
   and 10 `*.bats` files (96). Count them at the 13 December head for the ICTU tests chart.
4. **CPRMV runs seven workflows**: `spec.yml` (*Specification*, not a required check) checks the committed specification
   against its sources; the specification is built in a digest-pinned container (`scripts/build-spec.sh`); and
   `dependency-audit.yml` also audits `html/package-lock.json`. That daily audit has **failed on 6, 7 and 8 December**:
   `main`'s ReSpec toolchain lockfile has high advisories (basic-ftp, extract-zip, ip-address, js-yaml, tar-fs, ws, zod),
   and `filelock` 4.2.10 on `main` (fixed in 4.3.0 on `acc`, #62). Bears on `supply-chain.md`, `dependency-scanning.md`,
   `controls.md`, `code-standards.md` and CPRMV's R10 cell. This supersedes carry-over 3 above for everything except the
   promotion itself.
5. **open-regels/cprmv#54 is closed** (#68) and #69 too (#73). Two defects are open and recorded as expected test
   failures: #67 (the API answers errors with status 200) and #64 (an unknown format answers 200 `null`). Check whether
   the PSA's API decisions or risks (AB-05, R-07) should name #67.

### 12 December 2026 — CPSV Editor v2026.11.3 → v2026.12.0 (`main` `ae39d11`) and Linked Data Explorer v2026.12.2 → v2026.12.3 (`main` `dee6649`)

1. **Both repositories moved to the `open-regels` GitHub organisation on 12 December**: `open-regels/ttl-editor` and
   `open-regels/linked-data-explorer` (`gh repo view` answers under the new names; the old ones redirect). The LDE
   recorded it in its own source (8132405: `package.json` `repository.url`, the OpenAPI issue links, the problem-type
   links, the lockfile-review criteria link); the CPSV Editor changed no link in its source, and its workflows,
   `.npmrc`, `README.md` and `SECURITY-PIPELINE.md` still name `sgort/…` in comments and links. This sync moved the
   links on the two components' own pages and their `ci_repo`/`repo_url`. Still naming `sgort/ttl-editor` or
   `sgort/linked-data-explorer`: `contributing/index.md` (2), `branch-protection.md` (1), `coverage-floor.md` (1),
   `ictu-dependency-guideline.md` (8), `process-control.md` (1), `docs/data/ictu-assessments.yml` (2), the PSA's
   `index.md`, `03-architecture-frameworks.md` (1 each) and `11-decisions-and-risks.md` (3) in both languages (then
   regenerate the template zips), and `ci-posture-deck.md` (EN 2, NL 1). The RONL Business API's pages (21 links in
   nine pages) are for its next component sync. **The RONL Business API moved as well**: its clone's `origin` is
   `open-regels/ronl-business-api` and `gh repo view sgort/ronl-business-api` answers with the new name, but its
   `ci_repo` still names `sgort`, so `stamp-staleness.py` exits 1 on every stamp naming it ("no remote … points at
   github.com/sgort/ronl-business-api"). Its next component sync updates `ci_repo` and `repo_url` with the user. Check also `docs/data/process-control.yml` and `stamp-staleness.py`'s
   remote matching against the new `ci_repo`.
2. **The rulesets came across unchanged** (read with `gh api repos/open-regels/<repo>/rulesets` on 12 December): the
   CPSV Editor's `acc` requires `audit`, `scan`, `Build and deploy ACC` and `lockfile-review`, its `main` `audit` and
   `scan`; the LDE's `acc` requires the seven of 8 December, its `main` `audit` and `scan`. No approvals required on
   any. Bears on `branch-protection.md`, `process-control.yml`.
3. **CPSV Editor: the strict SBOM check compares content only** (2786217, ttl-editor#269): the release-PR check now
   also ignores `metadata.tools`, as the LDE's (#299) does. **zizmor-action v0.9.2** is pinned by digest `1b4550e9` and
   registered in `SECURITY-PIPELINE.md` (97094dc, cda6b7a), still running zizmor 1.29.0, and `zizmor.yml` describes the
   action's lock files (a871d73, #270). The Renovate/`min-release-age` correction landed here too (2cfaf16,
   linked-data-explorer#373), completing the carry-over in all three applications. Bears on `supply-chain.md`,
   `code-standards.md`.
4. **LDE deploys wait longer and check more** (422e69c, #357; f5902ca and 5970282, #414): both backend workflows poll
   `/v1/health` against a ten-minute deadline instead of twelve attempts; the ACC deploy package carries
   `e2e-fixtures/`, and a new step "E2E fixtures in step" fails the run when the engine's sync reports failed, is off,
   or does not settle within five minutes. Bears on `code-standards.md` (the CI section) and
   `development-workflow/overview.md` if it describes the ACC deploy.
5. **The LDE backend's external task worker is removed** (aa81166, linked-data-explorer#372): the eDOCS writes belong
   to the RONL Business API alone; `GET /v1/edocs/status` stays. A lead for the PSA's integration decisions and any
   risk that names two workers on one engine.
6. **Semgrep registers projects by `GITHUB_REPOSITORY`** (comment in both `semgrep.yml` files): after the move the
   scans register `open-regels/ttl-editor` and `open-regels/linked-data-explorer`, so the Semgrep projects and any
   triage under the `sgort/…` names may have to be carried over. Check on `supply-chain.md` / `dependency-scanning.md`.
7. **Tests, measured 12 December at the `main` heads**: CPSV Editor 76 files, 906 tests; LDE 190 files, 4,038 tests
   (backend 89 / 2,380, frontend 93 / 1,596, map site 8 / 62), plus the new `scripts/wait-for-fixtures.test.mjs` in
   `test:scripts`. Count the tests rows at the 13 December `acc` heads.

### 13 December 2026 — RONL Business API v2026.12.0 → v2026.12.1 (`main` `a856500`)

1. **The RONL Business API moved to `open-regels/ronl-business-api`** (a241e04; `gh repo view sgort/ronl-business-api`
   answers with the new name). This sync set its `ci_repo` and `repo_url` to GitHub `open-regels` and moved the links
   on its own pages, which ends the `stamp-staleness.py` failures noted in item 1 of 12 December. Still naming
   `sgort/ronl-business-api`: `contributing/ictu-dependency-guideline.md` (2), `contributing/index.md` (1),
   `contributing/method.md` (1), `docs/data/ictu-assessments.yml` (1), the PSA's `11-decisions-and-risks.md` (2 in
   each language; regenerate the template zips), and CPRMV's `developer/vm-deployment.md` (1, for its next sync).
   `check-previews.sh` now looks for the Static Web Apps by the new repository name.
2. **The rulesets came across unchanged** (`gh api repos/open-regels/ronl-business-api/rulesets`, 13 December): `acc`
   requires `audit`, `scan`, `build`, `Build and Deploy ACC Frontend`, `Build and Deploy ACC PA Demo`, `Build and
   Deploy ACC Public Site` and `lockfile-review`; `main` requires `audit` and `scan`. Bears on `branch-protection.md`
   and `process-control.yml`.
3. **The production advisories are cleared** (4d176ed, 7a840da, 414d9a7, b73df66): React Router 7.18.7 replaces
   react-router-dom 6 in all four apps and its four findings leave `SECURITY-PIPELINE.md`'s accepted-risk table
   (#542); cross-spawn 7.1.1 clears the critical and two high advisories behind the failing daily audit (#543);
   dompurify 3.5.0. `audit-tree.mjs` now reads `audit-accepted.json` (an advisory with a reason, an issue and an until
   date is reported but does not fail the audit until then); it is empty again. #516 was closed on 13 December by a clean audit run started by hand (run 49089591898). Bears on RBA's R10
   cell, `supply-chain.md`, `dependency-scanning.md`.
4. **Two new checks run on a schedule or a gate**: `security-txt.yml` checks every `security.txt` copy and the live
   file daily and opens an issue 45 days before `Expires` (cbc4ec1, closes #512; tests in
   `scripts/check-security-txt.test.mjs`, 9); and the install-script decisions ahead of npm 12 are recorded in the
   root `package.json` (`allowScripts`: esbuild approved by exact version, msw and three telemetry packages denied;
   7b0aac8, #500). Bears on `supply-chain.md`, `code-standards.md` (workflow count), `controls.md`.
5. **CI**: a change under `packages/shared/styles/**` alone no longer builds or restarts the backend (2d4c08b, #474;
   `promotion-targets.sh` takes an exclusion per target); the strict SBOM check drops `metadata.tools` and
   `write-sbom.mjs` is the LDE's again, byte for byte (985a0ec, #481, #539), so all three applications now compare
   content only; zizmor-action v0.9.2 (`1b4550e9`) is pinned and registered (05a3718, 7e046dc); `.npmrc` and
   `SECURITY-PIPELINE.md` give the manual `--min-release-age=0` override (0b01511), completing the Renovate carry-over
   in all three. Bears on `code-standards.md`, `supply-chain.md`.
6. **The document gate covers machine-to-machine completion** (01d9a9f, #529): `POST /v1/m2m/task/{id}/complete`
   drops `linkedDoc_*` variables and refuses with 422 `LINKED_DOCUMENT_MISSING` like the user route; the RIP document
   routes admit the Infra-board roles, and linking follows `mayWorkTask`. A lead for AB-18 (the task check) in the
   PSA. #498 is closed (bd1cac7).
7. **Tests, measured 13 December at `a856500`** on Node 24.22.3, each workspace serially: 361 files, 5,766 tests
   (backend 117 / 2,990, frontend 147 / 1,875, pa-cockpit 43 / 516, pa-demo 19 / 109, public site 35 / 276), plus 14
   script self-tests (two new: `audit-tree` 7, `check-security-txt` 9). Count the tests row at the 13 December `acc`
   head; the 20 end-to-end specs did not change.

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
| 6 December 2026 | 29 November carry-over 2 (CPRMV scored: 38, first entry; the Python reading of each recommendation is on the ICTU page); carry-over 1 stays (iou-architectuur#132). Every entry of 2 December process control (1–2), 2 December RBA (1–5), 2 December CPRMV (1–2) and 4 December LDE (1–7). Process control: no guardrail moved (7 of 18, 27 of 46). PSA: R-18 added (no second reviewer), AB-18 and AB-05 reworded, chapters 5, 7 and 8 corrected, no status changed. RBA #2: demand 5 of the R2.1 trace stays **Partly** (the candidate check is tested, but not against the R2.1 model's roles); RBA #3: the journey was repaired by #518 and passed against a local stack, still by hand. RBA #5 and LDE #5: both daily audits red since 1 December; the RONL Business API's R10 moved 4 → 3. LDE #3 settled by the user on 4 December and filed as linked-data-explorer#398, still open. LDE #7 belongs to the next LDE component sync: the backend-started nightly run works (the public API served data dated 6 December) and `DSO_MAP_NIGHTLY_ENABLED` is still `false`. Found in the same pass, not queued: the Norm Editor's GitHub workflows (carried over as item 2, for its component sync), CPRMV's `acc` CI changes (item 3), the two repositories outside the process-control record (item 4), the `github` plugin's version | `supply-chain.md`, `branch-protection.md`, `build-provenance.md`, `code-standards.md`, `coverage-floor.md`, `method.md`, `development-workflow/working-with-claude-code.md`, `ictu-dependency-guideline.md`, `docs/data/ictu-assessments.yml`, `docs/data/process-control.yml`, `hooks/kpi_charts.py` (the 16-week window, a component that joins later); `docs/{nl,en}/psa/**` and the template; no new source findings |
