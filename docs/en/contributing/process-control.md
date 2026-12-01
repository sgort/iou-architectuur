---
scope: cross-cutting
verified:
  date: 2026-12-01
  against:
    CPSV Editor: "4ec37df"
    Linked Data Explorer: "6ce7df8"
    RONL Business API: "f267d7a"
    CPRMV: "ad2fc91"
    Norm Editor: "fed2de3"
---

# Process Control — an Assessment

[Controls at a Glance](controls.md) lists which controls each repository has. This page asks a different question:
how much of the **process** that produces IOU those controls actually hold, as distinct from the code they check. It
answers five questions developers ask about AI-assisted development here: what the method is based on, which
guardrails keep it in line and how many of them are enforced, whether it scales, how much control there is, and how
the process is kept apart from the product. Each answer ends with what would improve it; the measures and their progress
are at the end.

The measures are tracked in [iou-architectuur#147](https://github.com/sgort/iou-architectuur/issues/147); the [progress](#progress-on-the-measures) section below shows where each stands, and this page is updated as each one lands.

It is an assessment, not a measurement. The counts below follow from the guardrail table on this page; the overall
rating is a judgement.

## The short answer

- **The delivery gates around the code are largely deterministic.** A pull request into `acc` must pass audit,
  scan, the lockfile or requirements review and the build with its tests and coverage floor, in CI, with no bypass.
- **The working method that produces the code is largely not.** It rests on written instructions to the assistant
  and on one person who approves every commit, merge and promotion.
- **Nothing requires a second pair of eyes.** Every ruleset requires zero approvals.
- **The process lives partly outside the repositories,** in one person's configuration, and spreads between
  repositories by copying.

```mermaid
flowchart LR
  subgraph Local["On the developer's machine"]
    I["Working rules and method (instructions to the assistant)"]
    P["Permission prompt (allow-lists, no deny rules)"]
    H["Git hooks (lint, format, type check)"]
    G["Semgrep Guardian hook"]
  end
  subgraph CI["In CI, on GitHub"]
    R["Rulesets: PR only, required checks"]
    C["Audit, scan, lockfile review, build, tests, coverage floor"]
  end
  Human["One person approves commit, merge, promotion"]
  I --> Human
  P --> Human
  H -. "skippable" .-> R
  G --> Human
  Human --> R --> C
```

## 1. What the method is based on

The method is **assembled, not derived from a single quality approach or from client requirements.** It combines:

| Part | Source | Kind |
|---|---|---|
| Brainstorm → spec → plan → subagent-driven execution, test-driven development | The Superpowers skills for Claude Code | Third-party working method, adopted as is |
| Dependency management | The ICTU dependency guideline, scored weekly on [its own page](ictu-dependency-guideline.md) | External norm |
| Architecture decisions and risks for adopters | The [Project Start Architectuur](../psa/index.md) | External frame |
| Sixteen working rules (git, servers, verification gates, attribution, Azure, subagents) | `~/.claude/CLAUDE.md`, described on [Working with Claude Code](development-workflow/working-with-claude-code.md) | House rules |

The house rules grew from incidents: each closes a gap that had already caused a problem. That makes the method
**reactive by construction**. What it does not have:

- an explicit quality model, such as the ISO 25010 quality characteristics, against which a change is judged;
- traceability from a requirement or user story to the tests that cover it;
- a Definition of Done agreed with a client;
- an independent review step.

The ICTU guideline and the PSA anchor two areas externally, dependency management and architecture; they do not cover
the realisation process as a whole.

**Would improve it:** describe the method as a method — each step, what it guards against, which quality
characteristic it serves, and whether it is enforced — and add requirement-to-test traceability where client
requirements exist (the RONL Business API's boards).

## 2. The guardrails, and how many are enforced

| Guardrail | Where | Kind |
|---|---|---|
| Changes reach `acc` and `main` only by pull request (the four GitHub repositories) | GitHub rulesets | CI gate |
| Required checks on `acc`: audit, scan, lockfile or requirements review, build and tests | GitHub rulesets, CI | CI gate |
| Required checks on `main`: audit and scan (CPRMV also test, build and requirements review) | GitHub rulesets, CI | CI gate |
| Per-file 80% branch-coverage floor | Test-runner configuration, in the build job | CI gate |
| Dependency register: a new direct dependency needs an assessed entry | `lockfile-review`, `requirements-review` | CI gate |
| Fourteen-day cooldown on every changed lockfile version | `lockfile-review`, `requirements-review` | CI gate |
| Actions pinned by commit hash, images by digest, lockfiles with integrity hashes | zizmor and the audit job | CI gate |
| Daily dependency audit, with a tracking issue | Scheduled workflow | Monitoring |
| Weekly ICTU and PSA assessment | The weekly pass, approved by a person | Monitoring |
| Documentation re-checked against source | `/iou-document-patch`, stamp report | Monitoring |
| Semgrep Guardian scan of code the assistant writes | Claude Code plugin hook | Local, deterministic |
| A command not on an allow-list asks a person first; no deny rules are configured | Claude Code permissions | Local, deterministic |
| Lint, format, type check and install check before commit or push | Git hooks | Local, skippable |
| Ask before every commit; never merge, force-push or bypass a hook; no AI attribution; branch first | `~/.claude/CLAUDE.md` | Instruction |
| Brainstorm → spec → plan → subagents → tests first | Superpowers skills | Instruction |
| One person approves every commit, merge and promotion, and checks ACC | Working practice | Human judgement |
| A second person reviews before merge | Every ruleset requires 0 approvals | **Not in place** |
| Branch protection on this documentation site and on the Norm Editor | No rulesets on `iou-architectuur`; the Norm Editor's `main` takes direct pushes and force-pushes from Maintainers | **Not in place** |

Of these eighteen guardrails:

| Kind | Count | What it means |
|---|--:|---|
| CI gate | 7 | Blocks a merge; no bypass |
| Monitoring | 3 | Detects and reports; does not block |
| Local, deterministic | 2 | Runs every time, but neither encodes the working rules |
| Local, skippable | 1 | `--no-verify` passes it |
| Instruction | 2 | Holds as long as the assistant follows it |
| Human judgement | 1 | Holds as long as the person does |
| Not in place | 2 | — |

**Seven of eighteen (about 40%) are enforced deterministically, and all seven are in CI.** Counting monitoring, ten
of eighteen (about 55%) are either blocked or reported by a machine. Locally, nothing deterministic encodes the
working rules: they are instructions, and the permission prompt only hands the decision to a person.

**Would improve it:** encode the git rules as deny rules in a project or managed Claude Code settings file
(force-push, `--no-verify`, pushes to `main`), add a CI check that rejects AI-attribution trailers, and give this site
and the Norm Editor the rulesets the other repositories have.

## 3. Whether it scales across developers

It works for **one product developer with an assistant**, and has not been tested beyond that.

- **The working rules are personal.** `~/.claude/CLAUDE.md` is user-scoped, and the assistant's memory lives on one
  machine. A second developer starts without them, possibly on other plugin versions.
- **Harmonisation is by copying.** The dependency gate's script is "copied from linked-data-explorer" into the other
  repositories, and copies drift: the three repositories' `.npmrc` comments contradict each other on how Renovate
  applies the cooldown ([linked-data-explorer#373](https://github.com/sgort/linked-data-explorer/issues/373)).
- **No review is required,** so a second developer would merge as freely as the first.
- **What does scale** is everything inside the repositories: rulesets, workflows, the gate scripts, `/bump-release`
  and the documentation skill.

**Would improve it:** move the process into one shared, versioned place (the delivery kit, phase 2 under [progress](#progress-on-the-measures)), require a review, and
onboard a second developer as the test — whatever they cannot reproduce from the repositories alone is still
personal configuration.

## 4. How much control there is

There is no measured number for process control. Two proxies:

- **Dependency management is measured** weekly against the ICTU guideline, out of 55 per application. The series
  below shows how far deterministic measures moved it: CI test gates, rulesets with required checks, digest pinning
  and release SBOMs, and the dependency register and cooldown in CI.

<!-- ictu:totals -->

- **Process control is estimated** at about **five out of ten**: strong at the merge gate, weak in review, in
  independence, and in everything that happens before a change reaches a pull request. The guardrail count above
  gives the same picture: about 40% enforced, all of it in CI.

What moves it is the same each time: a rule that fails as an instruction becomes a gate. The fourteen-day cooldown is
the clearest case — a guideline, then a package-manager setting, then a CI check on every lockfile version, then a
daily proof that the package manager still refuses a version that is too young.

**Would improve it:** measure process control the way dependency management is measured — the share of guardrails
enforced deterministically, local against CI — as a column beside the ICTU series in the weekly pass.

## 5. Keeping the process apart from the product

Today the process is **not separated** from the product. Its parts live in three places:

| Where | What | Reviewed and versioned? |
|---|---|---|
| Each product repository | Workflows, `SECURITY-PIPELINE.md`, the gate scripts, `bump-release.md` | Yes, but inside product pull requests, and per copy |
| The developer's home directory | `CLAUDE.md`, the assistant's memory, plugin versions | No |
| This documentation repository | The `/iou-document-patch` skill | Yes, with the documentation |

A change to the process therefore has no review path, version or changelog of its own, and reaches the other
repositories by hand.

```mermaid
flowchart LR
  K["Delivery kit (one repository in open-regels)"] -->|"versioned release"| RV["Renovate bump per product"]
  RV --> P1[CPSV Editor]
  RV --> P2[Linked Data Explorer]
  RV --> P3[RONL Business API]
  RV --> P4[CPRMV]
  K -->|"organisation rulesets and managed settings"| ORG["open-regels organisation"]
```

**Would improve it:** one process repository in the `open-regels` organisation — reusable workflows and actions, the
gate scripts as one versioned package, a shared Renovate preset, organisation-level rulesets, and the working rules
and skills as a versioned Claude Code plugin or managed settings. Process changes then get their own pull request,
version and changelog, and reach each product as a pinned update, not a copy.

## Progress on the measures

The measures are carried out in four phases, tracked in [iou-architectuur#147](https://github.com/sgort/iou-architectuur/issues/147). Each phase builds on the one
before it: first the yardstick, then the cheapest rules turned into gates, then the process separated from the
product, and last the test that it scales. They serve five objectives: **independence** (no change reaches `main` on
one person's judgement alone), **determinism** (a rule that matters is enforced by a machine), **scalability** (a
second developer works to the process from the repositories alone), **separation** (the process changes through its
own versioned path) and **measurability** (control is a number with a trend).

When a measure lands, its row below changes to *Done*, the guardrail rows it names change kind in the
[guardrail table](#2-the-guardrails-and-how-many-are-enforced), and the counts there are recomputed.

```mermaid
flowchart LR
  P0["Phase 0: the yardstick"] --> P1["Phase 1: rules become gates"]
  P1 --> P2["Phase 2: process apart from product"]
  P2 --> P3["Phase 3: a second developer"]
```

| Phase | Measure | Objective | Changes in the guardrail table | Effort | Status |
|---|---|---|---|---|---|
| 0 | The method written down, mapped to ISO 25010 quality characteristics, with requirement-to-test traceability for the RONL Business API boards | all | Adds a step-by-step basis for every row | Small | Open |
| 0 | A weekly process-control measure beside the ICTU series, from the baseline of 7 of 18 | measurability | Turns the counts on this page into a series | Small | Open |
| 1 | One required approving review on `acc` and `main`, or a recorded self-review as a required check while there is one developer | independence | *A second person reviews before merge*: Not in place → CI gate | Small | Open |
| 1 | Rulesets and a build check on this documentation site; `mkdocs build --strict`; the Norm Editor's `main` protected | independence, determinism | *Branch protection on this site and the Norm Editor*: Not in place → CI gate | Small to medium | Open |
| 1 | Deny rules for force-push, `--no-verify` and pushes to `main` in project or managed settings; a CI check against AI-attribution trailers | determinism | Part of *Instruction* (the git rules) → Local, deterministic and CI gate | Small | Open |
| 2 | A delivery kit in the `open-regels` organisation: shared workflows, the gate as one package, a Renovate preset, organisation rulesets, the working rules as a versioned plugin | scalability, separation | The rows kept per repository move to one versioned source | Medium | Open |
| 3 | A second developer onboarded from the repositories and the kit alone | scalability | Confirms what is still personal configuration | Medium | Open |

## Where it lives

| What | Where |
|---|---|
| The controls per repository | [Controls at a Glance](controls.md) |
| Rulesets and required checks | [Branches & Promotion](branch-protection.md) |
| The working rules, plugins and skills | [Working with Claude Code](development-workflow/working-with-claude-code.md) |
| The dependency-management score | [ICTU Dependency Guideline](ictu-dependency-guideline.md) |
| The architecture decisions and risks | [Project Start Architectuur](../psa/index.md) |
