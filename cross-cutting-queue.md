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
drained by the pass of 27 September, everything queued from 27 September to 3 October by the pass of 4 October, everything queued from 4 to 11 October by the pass of 11 October, and everything queued from 12 October to 7 November — the three syncs of 7 November — by the pass of 8 November, and everything queued from 8 to 14 November — the syncs of 12 and 14 November — by the pass of 15 November, and everything queued from 16 to 22 November by the pass of 22 November, and everything queued from 23 to 28 November — the CPRMV syncs of 24, 26, 27 and 28 November, the RONL Business API sync of 27 November and the three-component sync of 28 November — by the pass of 29 November, and everything queued from 30 November to 5 December — the process-control phase 0 of 2 December, the RONL Business API and CPRMV syncs of 2 December and the Linked Data Explorer sync of 4 December — by the pass of 6 December, and everything queued from 7 to 13 December — the Linked Data Explorer and CPRMV syncs of 8 December, the CPSV Editor and Linked Data Explorer sync of 12 December and the RONL Business API sync of 13 December — by the pass of 13 December, with six carry-overs (see the table at the end).

### 20 December 2026 — carried over from the weekly pass

1. **The reasons recorded with the Linked Data Explorer's Semgrep Supply Chain accepted-risk entries** (`deepmerge`,
   `@tiptap/core`). Its `SECURITY-PIPELINE.md` at `5867e47` still has no accepted-findings table or per-finding
   reason, date and revisit condition, so iou-architectuur#132 stays open. (Carried by every pass since 4 October.)
2. **For the Norm Editor component sync (the user, 6 December): the Norm Editor runs GitHub Actions.** `main` at
   `950bbb1` carries `.github/workflows/deploy-acceptance.yml`, `deploy-production.yml` and `renew-certificate.yml`
   (`b57c7ef`), which run in the public repository `open-regels/norm-editor` (same `main`). Every acceptance run tests
   the four services, then fails at *Log in to Azure* (the last three on 4 December); *Renew SSL certificate* succeeded
   on 14 December; production is a manual promotion of an image SHA; the repository has no rulesets and `main` is
   unprotected. `.gitlab-ci.yml` is still there. Pages that say otherwise: `index.md` (GitLab CI), `supply-chain.md`
   (*no GitHub Actions*), `branch-protection.md` (deploy table, no deploy job), `code-standards.md`,
   `coverage-floor.md`, `dependency-scanning.md`, `the-gitlab-mirror.md` (GitLab its only remote), the
   process-control record's `protection-gap` text, and the PSA's chapter 10 (*op GitLab gebouwd*). Settle `ci_repo`
   and the clone's remotes in that sync first. The contributing pages re-stamped on 6, 13 and 20 December leave the Norm
   Editor out of their stamps for this reason.
3. **CPRMV `acc` (`ba31b3b`, 64 commits ahead of `main` `17cfe59`) waits for its promotion.** The weekly pass of
   13 December corrected what is already true on GitHub (the `e2e` check required on `acc`, the acceptance
   environment's `acc`-only branch policy) and marked the coverage floor and `e2e` job as `acc` only. Still to describe
   once promoted: seven workflows (`spec.yml` checks the committed specification against its sources, not a required
   check) with 36 external `uses:` (26 on `main`), the specification built in a digest-pinned container
   (`scripts/build-spec.sh`), the daily npm audit of `html/package-lock.json` and its red runs on `main`'s ReSpec
   toolchain ([open-regels/cprmv#65](https://github.com/open-regels/cprmv/issues/65)), and the floor on `main`. Pages:
   `supply-chain.md`, `dependency-scanning.md`, `code-standards.md`, `controls.md`, `coverage-floor.md`; the PSA's
   chapter 10 (no per-file coverage floor) on `main`. CPRMV stays out of the contributing stamps until then. CPRMV
   still pins zizmor-action v0.8.1 (`45d7276c`) on both branches, against v0.9.2 in the three applications.
4. **The process-control record covers six repositories; four more exist.** `open-regels/lvg`, `open-regels/pa` and
   `open-regels/docs` have rulesets like the applications' (no approvals), and `open-regels/norm-editor` (item 2) has
   none. Adding any moves the denominator (iou-architectuur#147). Also a candidate guardrail: no ruleset in any
   repository requires an up-to-date branch (`strict_required_status_checks_policy` is false everywhere).
5. **The interactive architecture diagram on the home page** (`docs/en/architecture-diagram.html`, last changed
   14 March) does not match the components; filed as
   [iou-architectuur#153](https://github.com/sgort/iou-architectuur/issues/153), not for a weekly pass.

### 25 December 2026 — five component syncs at `main`

CPSV Editor v2026.12.6 (`d05e69d`), Linked Data Explorer v2026.12.8 (`34e7ce7`), RONL Business API v2026.12.4 and
v2026.12.5 (`cb8e115`), Norm Editor 2026.12.04 and 2026.12.5 (`39e840a`), CPRMV `main` without a new release
(`d27f726`). Read at `main`; the weekly pass reads `acc`.

**Acceptance has its own engine and Keycloak**

1. **ACC and PROD no longer share an Operaton engine** (ronl-business-api#547, closed 25 December). ACC runs
   Operaton 2.1.5 on PostgreSQL 16 under a pull-model reconciler on `vm-cprmv-acc`; PROD stays on the old VM
   (Operaton 1.0.0, H2), to move to a hosted engine (ronl-business-api#610). The ACC frontends of all three
   applications name the ACC engine (`operatonUrl` in each ACC `config.js`; ttl-editor `974e584`, LDE `0680fab`, RBA
   `c952861`), and the LDE ACC backend deploys its test models there. Bears on the PSA: chapter 9's environment table
   (the Operaton row "deelt de engine van ACC") and **R-12** in chapter 11, which say the two share one engine; the
   home page's Quick Links, which list only the PROD engine, and its Architecture Overview (6b-home); and any
   contributing page that says ACC uses production's engine.
2. **ACC Keycloak moved to `vm-cprmv-acc` on 22 December** and is deployed by a reconciler from what is merged into
   `acc` (RBA #582, #587); the old VM's ACC Keycloak is removed (#584). Images pinned by digest; daily public-status
   checks (`keycloak-acc-status.yml`, `operaton-acc-status.yml`). CPRMV's acc Caddy now loads other services' site
   files (cprmv `702a0f6`, RBA#578). PROD is still deployed by hand (#196 open). Bears on
   `development-workflow/overview.md` (how a release lands), `supply-chain.md` (image pinning), `build-provenance.md`,
   and the PSA chapters on hosting.

**Supply chain**

3. **The lockfile review checks origin and hash against the registry in all three applications** (ttl-editor#351,
   LDE #492, RBA #606): every lockfile entry's `resolved` must be the registry tarball and its integrity the registry's;
   each `package.json` is compared with the lockfile and a `package.json`-only change triggers the review; one npm
   lockfile, no `npm-shrinkwrap.json`; reviewed files must be regular files (`scripts/check-regular-files.sh`, with a
   new `node --test` harness); bundled packages get the cooldown, so the `inBundle` limit is gone; the comment says when
   the review could not run. Bears on `supply-chain.md`, `dependency-scanning.md`, `controls.md`, `code-standards.md`
   and the ICTU reading of R1 and R9 for the three applications (candidate moves on 27 December).
4. **CPRMV's `requirements-review` compares every Python pin with PyPI** (cprmv `9d1ddfc`): hash ↔ file of that exact
   version, a wheel required for the image, requirements files must be pure `pip-compile` output, no other
   dependency-declaring file, regular files only; its register has **16** direct dependencies (`pyshacl` added).
   Bears on `supply-chain.md` and `dependency-scanning.md` wherever 15 is stated, and CPRMV's ICTU reading.
5. **The supply-chain scripts are no longer copies across the three applications.** ttl-editor's
   `dependency-gate.mjs`, `lockfile-diff.mjs` and `dependency-review.mjs` now say "the same file in lvg, ttl-editor and
   pa" and differ from the Linked Data Explorer's and the RONL Business API's; `check-lockfile-complete.mjs` and
   `check-regular-files.sh` are still identical in all three. Bears on `code-standards.md` (*Scripts shared by
   copying*) and `supply-chain.md`.
6. **Node 24.24.0 in the CPSV Editor only** (`.nvmrc` and the literal pins in four workflows; the Dockerfile stays on
   `node:24.23.0-slim`; npm 11.21.3). The Linked Data Explorer and the RONL Business API stay on 24.23.0 (RBA's Renovate
   PR #599 is open). The Norm Editor's images and workflows use 24.24.0. Bears on `supply-chain.md` and the ICTU page's
   R2 and R6 evidence.
7. **The RONL Business API has 22 workflows and 38 jobs** (four new: `keycloak-acc-site`, `keycloak-acc-status`,
   `operaton-acc-site`, `operaton-acc-status`), with 82 digest-pinned `uses:`; shellcheck and six bats suites test the
   reconcilers. Renovate skips Operaton major and minor updates for `deployment/operaton-acc/**` on purpose. A daily
   audit run that could not finish still counts as clean (RBA#605, open). Bears on `code-standards.md`,
   `supply-chain.md`, `coverage-floor.md`.
8. **The Linked Data Explorer's `SECURITY-PIPELINE.md` ruleset table still omits `TTL editor journeys`** at `main`
   and `acc`; the live ruleset requires nine checks. Filed as an item in open-regels/linked-data-explorer#485 (open).
   `branch-protection.md` follows the ruleset, not that table.

**End-to-end tests**

9. **All twelve RIP phases are journeyed** in the RONL Business API's `E2E` gate (`rip-phases-journey.spec.ts`;
   80 tests in 19 specs on the release pull request: 73 passed, 1 flaky, 6 skipped, run 51778078884), against a fixture
   bundle from the Linked Data Explorer that now holds all twelve phases. Bears on `coverage-floor.md`
   (*End-to-end suites in CI*), `method.md` and the test-gate chart.
10. **CPRMV's `e2e` has reported on a pull request into `main`** (PR #112). `SECURITY-PIPELINE.md` says `e2e` joins
    the `main` gate once that happens; the live `main` ruleset still requires `audit`, `scan`, `test`, `build` and
    `requirements-review` only. CI now validates SHACL shapes and API output (#72, #99). Bears on
    `branch-protection.md`, `code-standards.md`, `coverage-floor.md`.

**CPRMV on production**

11. **Carry-over 3 of 20 December is unblocked**: CPRMV `main` = `acc` tree since 25 December (`d27f726`), so its seven
    workflows, the digest-pinned spec container, the daily npm audit of `html/package-lock.json` and the per-file 90%
    floor are on `main`. The audit was red on `main` from 6 to 24 December; #65 closed on 25 December. CPRMV can enter
    the contributing stamps. The release tag `:v2026.12.0` now points at a build with more in it than the release
    (`build-provenance.md`, if it equates a release tag with release content).
12. **The 0.4.4 specification is published**: CPRMV `main` was pushed to `gitlab` on 25 December (the user's go-ahead
    outside a `/bump-release`), and `standaarden.open-regels.nl/standards/cprmv/0.4.4/` answers 200, which had returned
    404. `the-gitlab-mirror.md` says CPRMV's GitLab is pushed only by `/bump-release`. PSA AB-05 still refers to
    cprmv#67, which is closed (fixed by #89, now in production).

**The Norm Editor moved to GitHub**

13. **CI, deploy and issues are on GitHub `open-regels/norm-editor`**; the GitLab pipeline is gone (`71e2e44`) and
    GitLab is a release-time mirror. `repo-versions.json` records the GitHub `ci_repo` since this sync. Branches `acc`
    (default) and `main`, two rulesets, pull requests only, merge commits only, no bypass, required `audit`, `build`,
    `lockfile-review`, `requirements-review`, `scan`, `test`. Deploy: GitHub Actions with OIDC to Azure Container Apps;
    `acc` deploys acceptance, a promotion to `main` rolls the same images to production, a manual run with an earlier
    sha rolls back. Build provenance: the header's build line, the `org.opencontainers.image.revision` label and
    full-sha tags. Hooks: `.githooks/commit-msg` and `pre-push` only. Bears on nearly every contributing page that names
    the Norm Editor: `the-gitlab-mirror.md`, `contributing/index.md`, `code-standards.md`, `controls.md`,
    `branch-protection.md`, `process-control.md` and `process-control.yml` (measure #1, *Norm Editor's `main`
    protected*), `method.md`, `build-provenance.md`, `development-workflow/overview.md`, `supply-chain.md`,
    `dependency-scanning.md`, `coverage-floor.md` (it says "no tests": 345 tests in 30 files now run in CI, no coverage,
    no end-to-end), `working-with-claude-code.md`; carry-over 2 of 20 December and carry-over 4 (the Norm Editor has
    rulesets now) are answered by this.
14. **The Norm Editor joins the ICTU guideline on 27 December 2026** (the user's decision of 25 December): the series,
    colour and page text are prepared; its first scores go into the Sunday entry, read at its `acc` head on GitHub, with
    its tests row. The reading prepared on 25 December is in the skill (Stage 6c). The clone `../editor` still has only
    the GitLab remote: the stamp script needs a GitHub remote there (the user changes remotes).
15. **Home page outside the card** (6b-home): "Backed by NLP, unwrap, and wrap-up services" is now NLP and one RDF
    service (`rdf-api`); the technology row "Vue/Quasar (Norm Editor) — MIT" is wrong, the repository is Apache 2.0.

**Run IOU Yourself (6b-run)**

16. **The compose stack can run the RONL Business API as the optional profile `rba`** (LDE #488; closes LDE#473):
    services `rba-preflight`, `rba-database`, `rba-realm`, `rba-backend`, `rba-frontend`; the realm gains RBA's client
    and roles; `postgres/rba-database.sh` creates RBA's `audit_logs` table, which the image does not (RBA#602). The
    organisation guide covers it. The guide's `index.md` (EN and NL) says the RONL Business API is not in the stack.
17. **The `lde-frontend` and `rba-frontend` images require `OPERATON_URL` from 2026.12.8 and 2026.12.5** and refuse to
    start without it; compose passes it. Bears on `configure.md` and `operate.md` (set it before moving a pin).
18. **Image pins**: `.env.example` on `main` pins lde 2026.12.7, ttl-editor 2026.12.5 and rba 2026.12.4; the pins of
    v2026.12.8 are on `acc` only (LDE #501). The guide's example version tag is `2026.12.7`.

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
| 13 December 2026 | 6 December carry-overs 1, 2 and 4 stay (iou-architectuur#132; the Norm Editor's GitHub workflows, deferred to its sync, now with the 7 December certificate run; lvg and norm-editor outside the record); carry-over 3 is merged with 8 December CPRMV 4 into the new carry-over 3, which waits for CPRMV's promotion. Every entry of 8 December LDE (1–4), 8 December CPRMV (1–3 and 5; 5 went to the PSA as AB-05's cprmv#67), 12 December CPSV Editor and LDE (1–7: links moved on the contributing, PSA and deck pages and in the ICTU data; 5 went to the PSA's chapter 5) and 13 December RBA (1–7; 3 recorded #516 closed, 6 went to the PSA's AB-18). New: carry-over 5 (LDE's stale cooldown overrides) and 6 (iou-architectuur#153) | `branch-protection.md`, `index.md`, `controls.md`, `coverage-floor.md`, `supply-chain.md`, `dependency-scanning.md`, `build-provenance.md`, `code-standards.md`, `process-control.md`, `method.md`, `working-with-claude-code.md`, `doc-architecture/overview.md`, `ci-posture-deck.md` (EN, NL), `ictu-dependency-guideline.md`, the PSA (chapters 3, 5, 8, 10, 11 and the index), the home page, `ictu-assessments.yml`, `process-control.yml` |
| 20 December 2026 | 13 December carry-overs 1–4 and 6 stay (now 1–5); carry-over 5 closed: the `tar` cooldown override is gone, the `cross-spawn` one is open-regels/linked-data-explorer#485. Every entry of 17 December (1–10) and 19 December (1–8) | `supply-chain.md`, `dependency-scanning.md`, `code-standards.md`, `coverage-floor.md`, `branch-protection.md`, `controls.md`, `build-provenance.md`, `index.md`, `method.md`, `process-control.md`, the ICTU page and data, the PSA's chapters 8 and 11 (R-13 narrowed, R-06 and AB-10 reworded, no status change), and Run IOU Yourself |
