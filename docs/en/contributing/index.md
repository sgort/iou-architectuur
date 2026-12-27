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

# Contributing

This section describes how the five IOU repositories are built, checked and released as they are now: which branch a
change goes into, which checks must pass before it merges, how it reaches acceptance and production, and what each
build records. Each mechanism has its own page; [Controls at a Glance](controls.md) shows all of them side by side.

## The repositories

| Component | Repository | CI runs on | Branches | Issues | Release numbering |
|---|---|---|---|---|---|
| CPSV Editor | [open-regels/ttl-editor](https://github.com/open-regels/ttl-editor) | GitHub Actions | `acc`, `main` | [GitHub](https://github.com/open-regels/ttl-editor/issues) | CalVer `YYYY.MM.N` |
| Linked Data Explorer | [open-regels/linked-data-explorer](https://github.com/open-regels/linked-data-explorer) | GitHub Actions | `acc`, `main` | [GitHub](https://github.com/open-regels/linked-data-explorer/issues) | CalVer `YYYY.MM.N`, one sequence for all packages |
| RONL Business API | [open-regels/ronl-business-api](https://github.com/open-regels/ronl-business-api) | GitHub Actions | `acc`, `main` | [GitHub](https://github.com/open-regels/ronl-business-api/issues) | CalVer `YYYY.MM.N` |
| CPRMV | [open-regels/cprmv](https://github.com/open-regels/cprmv) | GitHub Actions; GitLab CI publishes the ReSpec only | `acc`, `main` | [GitHub](https://github.com/open-regels/cprmv/issues) | release `vYYYY.MM.N` beside a vocabulary version |
| Norm Editor | [open-regels/norm-editor](https://github.com/open-regels/norm-editor) | GitHub Actions | `acc`, `main` | [GitHub](https://github.com/open-regels/norm-editor/issues) | git tags `YYYY.MM.N` (`RELEASE`), plus a SemVer version per service (`versions.json`) |

`acc` is the default branch of all five repositories; `main` is production. Each keeps a copy on `git.open-regels.nl`
that is pushed by hand ([The GitLab Mirror](the-gitlab-mirror.md)); issues and pull requests go to GitHub. All five are
in the `open-regels` GitHub organisation.

## How a change travels

```mermaid
flowchart TD
    A["Feature branch from acc"] --> B["Pull request into acc"]
    B --> C{"Required checks green?"}
    C -->|no| A
    C -->|yes| D["Merge commit on acc"]
    D --> E["ACC deploy"]
    E --> F["Person checks the change on ACC"]
    F --> G["Release pull request into acc (bump-release)"]
    G --> H["Promotion pull request acc to main"]
    F -.->|"promotion without a release"| H
    H --> I{"Required checks green?"}
    I -->|yes| J["Merge commit on main"]
    J --> K["PROD deploy"]
    J --> L["GitLab mirror pushed, at a release"]
```

1. **Feature branch.** Work starts on a branch from `acc`; nothing is committed to `acc` or `main` directly. See
   [Branches & Promotion](branch-protection.md).
2. **Pull request into `acc`.** A ruleset makes the pull request the only way in and names the checks that must pass:
   the supply-chain `audit`, the Semgrep `scan`, the `lockfile-review` ([Pinning](supply-chain.md),
   [Dependencies](dependency-scanning.md)) and the deploy workflows' build jobs, which run lint, type checks and the
   unit suites under a per-file coverage floor ([Tests & Coverage Gates](coverage-floor.md),
   [Code Standards & Hooks](code-standards.md)). End-to-end journeys on a stack of their own are required as well. CPRMV requires `audit`, `scan`, `requirements-review`, `test`, `build` and `e2e`. The Norm Editor requires `audit`, `scan`, `lockfile-review`, `requirements-review`, `test` and `build`, on `main` as well. In the three
   applications, git hooks run lint and format before the push.
3. **ACC deploy.** The merge pushes `acc`, which fires the acceptance deploys. Each build stamps its commit and run
   number, and the backend deploys wait until `/health` reports that commit ([Build Provenance](build-provenance.md)).
4. **Check on ACC.** A person checks the change in the acceptance environment. No ruleset or workflow records that
   check.
5. **Release.** `/bump-release` sets the version, writes the release SBOM and lands both through another pull request
   into `acc` ([Branches & Promotion](branch-protection.md#releases), [Build Provenance](build-provenance.md#release-sboms)).
6. **Promotion pull request.** A pull request from `acc` into `main`, which requires `audit` and `scan` (CPSV Editor:
   also its full production build with the tests; CPRMV: also `requirements-review`, `test` and `build`; Norm Editor: the same six checks as on `acc`) ([Branches & Promotion](branch-protection.md#what-blocks-a-merge)).
7. **PROD deploy.** The merge pushes `main`, which fires the production deploy; it runs lint and the suites again
   before it builds ([Branches & Promotion](branch-protection.md#deploys-per-branch)).
8. **GitLab mirror.** At a release, `acc` and `main` are fast-forwarded to GitLab by hand; for CPRMV the push of
   `main` publishes the ReSpec ([The GitLab Mirror](the-gitlab-mirror.md)).

In CPRMV, `/bump-release` runs steps 5 to 8 itself, opening each pull request for a person to merge. In the Norm
Editor the push to `acc` builds, starts and pushes images tagged with the full commit, and the production deploy (step
7) builds and tests nothing: it rolls out the images acceptance ran, after checking that their run on `acc` succeeded.
Its release steps are in its `README.md`, *Cutting a release*.

How a piece of work is designed, planned and handed over before step 1 is on
[Development Workflow](development-workflow/overview.md); the [Quality by Construction deck](../quality-by-construction-deck.md)
shows the whole path, its controls and its tests in slides.

## Where to read next

1. [Controls at a Glance](controls.md): every control, per repository, in one matrix.
   [Process Control](process-control.md) measures how much of the process those controls hold, and
   [The Method](method.md) describes that process step by step.
2. [Branches & Promotion](branch-protection.md): rulesets, required checks, deploys and releases.
3. [Pinning](supply-chain.md): actions, images, lockfiles and toolchains, and Renovate.
4. [Dependencies](dependency-scanning.md): the lockfile review, the dependency register, audits, Semgrep.
5. [Tests & Coverage Gates](coverage-floor.md): which suites run where, and the coverage floor.
6. [Code Standards & Hooks](code-standards.md): lint, format, type checks and git hooks.
7. [Build Provenance](build-provenance.md): build ids, `/health`, attestations and release SBOMs.
8. [The GitLab Mirror](the-gitlab-mirror.md): which repositories mirror, and when.
9. [ICTU Dependency Guideline](ictu-dependency-guideline.md): the eleven recommendations and today's scores.
10. [Development Workflow](development-workflow/overview.md): from design to promotion.
11. [Working with Claude Code](development-workflow/working-with-claude-code.md): plugins, skills and working
    boundaries.
12. [Documentation Architecture](doc-architecture/overview.md): how this site is built and deployed.

## Licence and contact

The IOU Architecture Framework is published under the
[European Union Public Licence v1.2 (EUPL-1.2)](https://eupl.eu/1.2/en/), and participation follows the
[Contributor Covenant Code of Conduct](https://www.contributor-covenant.org/version/2/1/code_of_conduct/). Questions,
and conduct reports in confidence, go to Steven Gort (ICTU), [steven.gort@ictu.nl](mailto:steven.gort@ictu.nl).

Not a developer? [Submit a use case →](../../use-case-form.html){ .md-button .md-button--primary }
