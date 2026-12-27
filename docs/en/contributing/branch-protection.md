---
scope: cross-cutting
verified:
  date: 2026-12-27
  against:
    CPSV Editor: "ca2e319"
    Linked Data Explorer: "8755c94"
    RONL Business API: "43600653"
    CPRMV: "aa70663"
    Norm Editor: "5a6f509"
---

# Branches & Promotion

Every repository works with two long-lived branches: `acc`, which deploys to acceptance, and `main`, which deploys
to production. On GitHub, a ruleset on each branch makes a pull request the only way in, with named checks that must
pass and merge commits as the only merge method. A change reaches production in two pull requests: one into `acc`,
then a promotion from `acc` into `main`.

## How it works

```mermaid
sequenceDiagram
    participant F as Feature branch
    participant A as acc
    participant AE as ACC environment
    participant M as main
    participant PE as PROD environment
    F->>A: Pull request (required checks, merge commit)
    A->>AE: Push to acc fires the ACC deploy workflows
    Note over A: /bump-release lands a release through another PR into acc
    A->>M: Promotion pull request acc to main (its own required checks)
    M->>PE: Push to main fires the PROD deploy
```

1. **Branch from `acc`.** Work happens on a feature branch; nothing is committed to `acc` or `main` directly.
2. **Pull request into `acc`.** The `acc` ruleset requires a pull request and a set of passing status checks (table
   below). The deploy workflows run on the pull request too, so their build, lint and test jobs are among the required
   checks, as are the end-to-end checks of the Linked Data Explorer and the RONL Business API. No approval count is
   required.
3. **ACC deploy.** Merging pushes `acc`, and the push fires the acceptance deploy workflows (path-filtered, see
   below). CPRMV's `ci.yml` publishes an image and waits for the acceptance VM to run it; the Norm Editor's `ci.yml` builds
   its images and rolls acceptance to them.
4. **Release.** `/bump-release` sets the version, writes the release SBOM ([Build Provenance](build-provenance.md)) and
   lands both through a pull request into `acc` like any other change.
5. **Promotion pull request `acc` → `main`.** The `main` ruleset requires a pull request and passing `audit` and
   `scan` (CPSV Editor: also `Build and deploy PROD`; CPRMV: also `requirements-review`, `test` and `build`; Norm
   Editor: the same six checks as on `acc`).
6. **PROD deploy.** Merging pushes `main`. The Linked Data Explorer and the RONL Business API run one
   `Promote to Production` workflow that deploys the backend first and the sites after it; the CPSV Editor runs its
   PROD Static Web App workflow; CPRMV's stable VM pulls the new image; the Norm Editor's `deploy-production.yml` rolls
   production to the images acceptance ran.

## What blocks a merge

Every ruleset is `active`, has **no bypass actors**, requires a pull request with **0 approvals**, allows the `merge`
method only, blocks deletion and non-fast-forward pushes, and does not require the branch to be up to date with its
base (`strict_required_status_checks_policy: false`).

| Component | `acc` ruleset: required checks | `main` ruleset: required checks |
|---|---|---|
| CPSV Editor | `audit`, `scan`, `lockfile-review`, `Build and deploy ACC` | `audit`, `scan`, `Build and deploy PROD` |
| Linked Data Explorer | `audit`, `scan`, `lockfile-review`, `deploy`, `Build and Deploy Frontend`, `Build and Deploy ROPA Site`, `Build and Deploy DSO Map Site`, `E2E`, `TTL editor journeys` | `audit`, `scan` |
| RONL Business API | `audit`, `scan`, `lockfile-review`, `build`, `Build and Deploy ACC Frontend`, `Build and Deploy ACC PA Demo`, `Build and Deploy ACC Public Site`, `E2E` | `audit`, `scan` |
| CPRMV | `audit`, `scan`, `requirements-review`, `test`, `build`, `e2e` | `audit`, `scan`, `requirements-review`, `test`, `build` |
| Norm Editor | `audit`, `scan`, `lockfile-review`, `requirements-review`, `test`, `build` | `audit`, `scan`, `lockfile-review`, `requirements-review`, `test`, `build` |

Where the check names come from:

| Check | Workflow | What it is documented on |
|---|---|---|
| `audit`, `lockfile-review`, `requirements-review` (CPRMV, Norm Editor) | `zizmor.yml` (Supply-chain audit) | [Pinning](supply-chain.md), [Dependencies](dependency-scanning.md) |
| `scan` | `semgrep.yml` | [Dependencies](dependency-scanning.md) |
| `Build and deploy ACC`, `deploy`, `build`, `Build and Deploy …` | the ACC deploy workflows | [Tests & Coverage Gates](coverage-floor.md) |
| `Build and deploy PROD` (CPSV Editor) | the PROD deploy workflow | [Tests & Coverage Gates](coverage-floor.md) |
| `E2E` (LDE, RBA), `TTL editor journeys` (LDE) | `e2e.yml` | [Tests & Coverage Gates](coverage-floor.md#end-to-end-suites-in-ci) |
| `test`, `build`, `e2e` (CPRMV) | `ci.yml` | [Tests & Coverage Gates](coverage-floor.md) |
| `test`, `build` (Norm Editor) | `ci.yml` | [Tests & Coverage Gates](coverage-floor.md) |

The merge method is also a repository setting. The three applications and the Norm Editor allow merge commits only and
delete the head branch on merge. CPRMV's repository settings still allow squash and rebase, but both rulesets pin
`allowed_merge_methods` to `merge`, so only a merge commit can land; head branches are not deleted on merge.

### Path-filtered deploys as required checks

A required check must report on every pull request, or a pull request that does not touch the watched paths could
never merge. So the ACC deploy workflows of the three applications, and the CPSV Editor's PROD one, put **no** path filter
on `pull_request`: a first `changes` job compares the pull request's files with the workflow's paths, and the build
job is skipped by its own `if:` when nothing relevant changed. A skipped job reports success. If `changes` fails, the
build runs. The `push` trigger keeps its path filter, because nothing is required on a push. The RONL Business API's
`E2E` check decides the same way inside its job: when nothing the suite tests changed, it passes without starting a
stack. The Linked Data Explorer's two end-to-end checks always run.

The CPSV Editor's deploy workflows filter `push` with `paths-ignore` (`docs/**`, `.claude/**`, `**/*.md`). `zizmor.yml` and `semgrep.yml` have no branch or path filter on `pull_request` in any
repository, so `audit` and `scan` report on every pull request, whatever its base.

## Deploys per branch

| Component | `acc` push deploys | `main` push deploys | Path filter on push |
|---|---|---|---|
| CPSV Editor | Azure Static Web App `orange-beach` (`Deploy ACC (orange-beach)`) | Azure Static Web App `white-sky` (`Deploy PROD (white-sky)`) | `paths-ignore`: docs, `.claude`, Markdown |
| Linked Data Explorer | App Service `ronl-linkeddata-backend-acc`; Static Web Apps for the frontend, the ROPA site and the DSO map site | `promote-to-production.yml`: backend (`ronl-linkeddata-backend-prod`), then frontend, ROPA site and DSO map site | ACC: `paths:` per workflow. PROD: none; `scripts/promotion-targets.mjs` decides which deploys run |
| RONL Business API | App Service `ronl-business-api-acc`; Static Web Apps for the frontend, PA demo and public site | `promote-to-production.yml`: backend (`ronl-business-api-prod`), then frontend, PA demo and public site | ACC: `paths:` per workflow. PROD: none; `scripts/promotion-targets.sh` decides |
| CPRMV | `ci.yml` pushes `ghcr.io/open-regels/cprmv-api` and waits for `acc.cprmv.open-regels.nl` to run the commit | the same, for `cprmv.open-regels.nl` (environment `stable`) | none |
| Norm Editor | `ci.yml`: five images, tagged with the full commit SHA, to Azure Container Registry, rolled out to the acceptance Container Apps (`scripts/roll-images.sh`), then a smoke test through the gateway and a prediction compared with the recorded one | `deploy-production.yml` rolls production to the images of the `acc` commit the promotion merged (`scripts/promotion-sha.mjs`); a manual run with an earlier SHA rolls back | none |

CPRMV's VMs pull rather than receive: a reconciler (`deployment/vm/reconciler/reconcile.sh`, a systemd timer every 2
minutes per tier) reads the head of its branch on GitHub, pulls the image tagged `sha-<commit>` by digest, starts it,
checks `/health`, and restores the previous release if that fails. The `deploy` job in `ci.yml` waits on the VM's
`deploy-status.json` until it reports the pushed commit.

Beside these deploys, a push to `acc` or `main` in the three applications publishes container images to GHCR
(`images.yml`). The Azure environments do not run them; they are for organisations that run IOU themselves and for the
end-to-end checks ([Build Provenance](build-provenance.md#the-applications-images)).

The production promotions in the Linked Data Explorer and the RONL Business API call the individual production deploy
workflows as reusable workflows (`workflow_call`); those workflows have no push trigger of their own. Each one has a
`workflow_dispatch` trigger for deploying a single part by hand. In the Linked Data Explorer the `production`
environment accepts deployments from `main` only, in CPRMV the `acceptance` environment from `acc` only, and in the
Norm Editor `acceptance` from `acc` and `production` from `main` and `acc` (the scheduled certificate renewal runs
from `acc`); the other environments carry no protection rules.

## Releases

| Component | Release number | Where it is written | Tags |
|---|---|---|---|
| CPSV Editor | CalVer `YYYY.MM.N` (`2026.11.3`) | `package.json`, `package-lock.json`, `src/data/changelog.json` | no git tags; image tag `<version>` |
| Linked Data Explorer | CalVer `YYYY.MM.N`, one sequence for all packages | the in-scope `package.json` files, the lockfile, the frontend's `changelog.json` | no git tags; image tag `<version>` |
| RONL Business API | CalVer `YYYY.MM.N` | the in-scope `package.json` files, the lockfile, `changelog-data.ts` | no git tags; image tag `<version>` |
| CPRMV | `vYYYY.MM.N` release beside a vocabulary version (`v2026.11.2`, vocabulary `0.4.3`) | `serve_api/RELEASE` (validated by `scripts/read-release.sh`); vocabulary in `serve_api/pyproject.toml` | image tags `:vYYYY.MM.N` and `:<vocabulary>` on stable; no git tags |
| Norm Editor | `YYYY.MM.N` (`2026.12.5`) plus a SemVer version per component | `RELEASE`; `versions.json`, set by `scripts/bump-version.mjs` | a git tag on the promoted `acc` commit, set after the production deploy; `scripts/generate-changelog.mjs` groups commits by tag; images carry the commit SHA only |

The commit that cuts a release is `chore: bump release to v<version>` (CPRMV: `chore: release v<version>`; Norm
Editor: `chore: release <version>`). This site prints every release with a `v`
prefix.

`/bump-release` in the three applications cuts the release on a working branch and opens the pull request into `acc`;
it does not promote. The promotion is a separate pull request from `acc` into `main`, titled
`chore: promote acc to main …` (CPSV Editor: `release: promote acc to main …`); a promotion without a release cut says
so in its title. In CPRMV, `/bump-release` runs the whole path: the release pull request into `acc`, the promotion
pull request into `main`, confirmation that stable runs the release, and the push of `main` to GitLab. In every
repository with the command, it opens pull requests and the user merges them. The Norm Editor has no `/bump-release`:
its README's *Cutting a release* runs the same path by hand, from the release pull request into `acc` and the
promotion into `main` to the tag and the push to GitLab.

## What it does not cover

- **No review requirement.** Every ruleset requires 0 approvals; a pull request can be merged by its author once the
  checks pass.
- **In the Linked Data Explorer and the RONL Business API, `main` requires the scanners only.** No build or test is a
  required check on their promotion pull request. The Linked Data Explorer's frontend, ROPA site and DSO map site build a
  preview on it, which is not required; the production build and its tests run after the merge.
- **In the three applications the container images are not a required check.** `images.yml` builds and tests them on
  every pull request, and a red run does not block the merge. The Norm Editor's `build` is required.
- **No up-to-date requirement.** A pull request can merge with a base that has moved since its checks ran.
- **The GitLab side is unprotected by these rulesets.** The mirrors are pushed by hand ([The GitLab Mirror](the-gitlab-mirror.md)).

## Where it lives

| What | Where |
|---|---|
| Rulesets | GitHub → Settings → Rules → Rulesets (`acc supply-chain gate`, `main promotion gate`); `gh api repos/<owner>/<repo>/rulesets` |
| Merge methods, branch deletion | GitHub → Settings → General → Pull Requests |
| Environments | GitHub → Settings → Environments |
| End-to-end checks, images | `.github/workflows/e2e.yml` (LDE, RBA), `images.yml` (the three applications) |
| ACC / PROD deploys | `.github/workflows/azure-*.yml`, `promote-to-production.yml` (LDE, RBA); `ci.yml` and `deployment/vm/` (CPRMV); `ci.yml`, `deploy-production.yml` and `scripts/roll-images.sh` (Norm Editor) |
| Promotion targets | `scripts/promotion-targets.mjs` (LDE), `scripts/promotion-targets.sh` (RBA) |
| Release command | `.claude/commands/bump-release.md` in the CPSV Editor, the Linked Data Explorer, the RONL Business API and CPRMV; *Cutting a release* in the Norm Editor's `README.md` |
| RBA promotion runbook | `docs/promote-ACC-to-PROD.md` in `ronl-business-api` |
| Norm Editor rulesets and promotion | `.github/rulesets/acc.json`, `main.json`; `scripts/promotion-sha.mjs`; `RELEASE`, `versions.json`, `scripts/bump-version.mjs` in `open-regels/norm-editor` |
