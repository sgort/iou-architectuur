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

# Controls at a Glance

One matrix of every control in the five repositories. Each row links to the page and section that explains the
mechanism, names its files and lists its limits; a cell says only whether and where the control holds.

## The matrix

| Control | CPSV Editor | Linked Data Explorer | RONL Business API | CPRMV | Norm Editor |
|---|---|---|---|---|---|
| [Pull request required into `acc` and `main`](branch-protection.md#what-blocks-a-merge) | required | required | required | required | required |
| [Required checks on `acc`](branch-protection.md#what-blocks-a-merge) | 4, with build | 9, with builds | 8, with builds | 6, with test | 6, with test and build |
| [Required checks on `main`](branch-protection.md#what-blocks-a-merge) | audit, scan, build and tests | audit, scan | audit, scan | audit, scan, requirements-review, test, build | audit, scan, lockfile-review, requirements-review, test, build |
| [Actions pinned by hash](supply-chain.md#what-is-pinned-per-repository) | all | all | all | all | all |
| [Images by digest](supply-chain.md#what-is-pinned-per-repository) | all | all | mostly | all | all |
| [Lockfile with integrity or hashes](supply-chain.md#how-it-works) | npm integrity | npm integrity | npm integrity | pip hashes | npm integrity, pip hashes |
| [Renovate, 14-day minimum age](supply-chain.md#renovate-per-repository) | 14 days | 14 days | 14 days | 14 days | 14 days |
| [Package-manager cooldown (`.npmrc`, pip)](supply-chain.md#the-cooldown-stops-at-the-manifest) | 14 days | 14 days | 14 days | `make deps-linux` | partial |
| [CI cooldown on lockfile versions](dependency-scanning.md#the-cooldown-on-lockfile-versions) | required on `acc` | required on `acc` | required on `acc`, daily proof | required, both; Renovate logged | required, both |
| [Dependency register gate](dependency-scanning.md#a-new-direct-dependency-needs-a-register-entry) | required on `acc` | required on `acc` | required on `acc` | required, both | required, both |
| [Dependency audit](dependency-scanning.md#when-the-scans-run) | daily, npm | daily, npm | daily, npm | daily, pip-audit | daily, npm and pip-audit |
| [Registry signatures](dependency-scanning.md#when-the-scans-run) | in `audit` | in `audit` | in `audit` | hashes instead | in `audit` |
| [Quarterly dependency review](dependency-scanning.md#when-the-scans-run) | quarterly | quarterly | quarterly | quarterly | quarterly |
| [Semgrep](dependency-scanning.md#when-the-scans-run) | required, both | required, both | required, both | required, both | required, both |
| [Per-file coverage floor](coverage-floor.md#coverage-floors) | 80% branches | 80% branches | 80% branches | 90% branches | no coverage |
| [Tests before deploy](coverage-floor.md#per-repository) | ACC and PROD | ACC and PROD | ACC and PROD | ACC and stable | ACC; PROD takes ACC's images |
| [End-to-end tests in CI](coverage-floor.md#per-repository) | before ACC and PROD deploy | required on `acc` | required on `acc`; public site by hand | required on `acc`; runs on `main` | none |
| [Lint, format, type check in CI](code-standards.md#per-repository) | lint, format | all three | all three | shellcheck only | Python lint and format, shellcheck |
| [Git hooks](code-standards.md#per-repository) | Husky | Husky | Husky | not in place | opt-in, commit messages |
| [Build id on the running app](build-provenance.md#per-repository) | changelog tab | changelog | changelog, footer | no frontend | header build line |
| [`/health` build stamp](build-provenance.md#per-repository) | no backend | deploy waits | deploy waits | deploy waits | not in place |
| [Provenance attestation](build-provenance.md#the-applications-images) | image, in GHCR | images, in GHCR | images, in GHCR | image, in GHCR | not in place |
| [Release SBOM](build-provenance.md#release-sboms) | every release | every release | every release | every release | every release |
| [GitLab mirror](the-gitlab-mirror.md#per-repository) | at a release | at a release | at a release | `main`, publishes | at a release |

## Legend

| Cell | Means |
|---|---|
| required | a GitHub ruleset makes it a condition of merging (a pull request, or a named status check) |
| required on `acc` | a required check on `acc`; `main` changes only by promotion of commits that passed it |
| required, both | a required check on `acc` and on `main` |
| Renovate logged | young versions in Renovate's routine pull requests are listed in the review comment, not blocked |
| 4, with build | the number of required checks on `acc`, of which the deploy build or test jobs are part; the names are on [Branches & Promotion](branch-protection.md#what-blocks-a-merge) |
| in `audit` | a step of the required `audit` job |
| daily, quarterly | a scheduled workflow that opens or updates an issue; it does not block a merge |
| mostly, partial | in place for some inputs and not for others; the row's page names which |
| by hand | the suite exists and is run by a person, not by CI |
| image, in GHCR | the published container image is attested; the bundle or package on Azure is not |
| not in place | no such mechanism at the verified head |
| no frontend, no backend | the control has nothing to apply to |

## What none of these cover

- **No one else has to look.** Every ruleset requires 0 approvals, so the author can merge their own pull request
  once the checks pass ([Branches & Promotion](branch-protection.md#what-it-does-not-cover)).
- **`main` takes the scanners' word.** In the Linked Data Explorer and the RONL Business API the promotion pull request
  requires `audit` and `scan` only; the production build and its tests run after the merge, and a red run stops the deploy without
  undoing the merge ([Tests & Coverage Gates](coverage-floor.md#what-it-does-not-cover)).
- **A green check on a stale base.** No ruleset requires a branch to be up to date, so two pull requests that each
  pass can combine into a state neither was checked in ([Dependencies](dependency-scanning.md#what-it-does-not-cover)).
- **A pull request runs its own copy of the gates.** The workflows and scripts that check a pull request come from
  that pull request, so a change can weaken a gate; it shows only in the diff.
- **The hosting platform floats.** The Static Web Apps upload container, the hosted runner image and the App Service
  Node runtime are named by a tag, a release or a major, not pinned
  ([Pinning](supply-chain.md#what-this-does-not-protect)).
- **Nothing runs on GitLab.** The mirrors carry the same commits without any of these gates
  ([The GitLab Mirror](the-gitlab-mirror.md#what-it-does-not-cover)).
