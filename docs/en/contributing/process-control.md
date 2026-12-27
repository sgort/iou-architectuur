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

# Process Control — an Assessment

[Controls at a Glance](controls.md) lists which controls each repository has. This page asks a different question:
how much of the **process** that produces IOU those controls actually hold, as distinct from the code they check. It
answers five questions developers ask about AI-assisted development here: what the method is based on, which
guardrails keep it in line and how many of them are enforced, whether it scales, how much control there is, and how
the process is kept apart from the product. Each answer ends with what would improve it; the measures and their progress
are at the end.

The measures are tracked in [iou-architectuur#147](https://github.com/sgort/iou-architectuur/issues/147); the [progress](#progress-on-the-measures) section below shows where each stands, and this page is updated as each one lands.

The counts are a measurement: they are generated from one record that the weekly pass updates. What to make of them
is a judgement.

## The short answer

- **The delivery gates around the code are largely deterministic.** A pull request into `acc` must pass audit,
  scan, the lockfile or requirements review, the build with its tests and, except in the Norm Editor, a coverage floor,
  and, in the three applications and CPRMV, end-to-end journeys, in CI, with no bypass.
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
| Eighteen working rules (language, git, servers, verification gates, attribution, Azure, subagents) | `~/.claude/CLAUDE.md`, described on [Working with Claude Code](development-workflow/working-with-claude-code.md) | House rules |

The house rules grew from incidents: each closes a gap that had already caused a problem. That makes the method
**reactive by construction**. What it does not have:

- requirements from a client to start from: none are recorded in the repositories;
- a Definition of Done agreed with a client;
- an independent review step.

The ICTU guideline and the PSA anchor two areas externally, dependency management and architecture; they do not cover
the realisation process as a whole. [The Method](method.md) does: it describes each step, what it guards against, which
ISO/IEC 25010 quality characteristic it serves and what holds it. In the absence of client requirements it traces one
phase of the Infra-board from the process model to the tests.

**Would improve it:** requirements agreed with a client, starting with the province accepting the process models the
Infra-board is built on.

## 2. The guardrails, and how many are enforced

<!-- pc:guardrails -->

Counted by kind:

<!-- pc:counts -->

<!-- pc:summary -->

All enforced guardrails are on the server side, in GitHub's rulesets and CI. Locally, nothing deterministic encodes the
working rules: they are instructions, and the permission prompt hands the decision to a person, unless auto mode
approves the command.

The table above counts a guardrail once, also where one repository lacks it. Repository by repository, for the
guardrails that apply to a repository:

<!-- pc:repositories -->

A cell says whether the gate is there, not that it has no gaps. Pinning counts as enforced for the RONL Business API,
while some images in its server files are pinned by tag only
([Pinning](supply-chain.md#what-is-pinned-per-repository)). CPRMV's cooldown lists young versions in Renovate's own pull
requests and does not block them.

**Would improve it:** encode the git rules as deny rules in a project or managed Claude Code settings file
(force-push, `--no-verify`, pushes to `main`), add a CI check that rejects AI-attribution trailers, and give this site
the rulesets the other repositories have.

## 3. Whether it scales across developers

It works for **one product developer with an assistant**, and has not been tested beyond that.

- **The working rules are personal.** `~/.claude/CLAUDE.md` is user-scoped, and the assistant's memory lives on one
  machine. A second developer starts without them, possibly on other plugin versions.
- **Harmonisation is by copying.** Each gate script names the repositories that share it, and the copies drift: the
  CPSV Editor's dependency gate now follows lvg and pa, while the Linked Data Explorer's still says it is the same file
  as the CPSV Editor's. The daily audit can accept an advisory with a reason only in the RONL Business API
  (`audit-accepted.json`) and the Norm Editor (`scripts/npm-audit-accepted.txt`, `pip-audit-accepted.txt`); the CPSV
  Editor's and the Linked Data Explorer's copies cannot. Four scripts are guarded against that: a fingerprint test fails when a copy changes
  ([Code Standards & Hooks](code-standards.md#scripts-shared-by-copying)).
- **No review is required,** so a second developer would merge as freely as the first.
- **What does scale** is everything inside the repositories: rulesets, workflows, the gate scripts, `/bump-release`
  and the documentation skill.

**Would improve it:** move the process into one shared, versioned place (the delivery kit, phase 2 under [progress](#progress-on-the-measures)), require a review, and
onboard a second developer as the test — whatever they cannot reproduce from the repositories alone is still
personal configuration.

## 4. How much control there is

Two things are measured, both in the weekly pass:

- **Dependency management,** weekly against the ICTU guideline, out of 55 per application. The series
  below shows how far deterministic measures moved it: CI test gates, rulesets with required checks, digest pinning
  and release SBOMs, and the dependency register and cooldown in CI.

<!-- ictu:totals -->

- **Process control,** by the share of guardrails that a machine enforces, counted once for all repositories and again
  per repository:

<!-- pc:series -->

A count says how many guardrails hold by themselves, not how good the process is. As a judgement, process control is
about **five out of ten**: strong at the merge gate, weak in review, in independence, and in everything that happens
before a change reaches a pull request.

What moves it is the same each time: a rule that fails as an instruction becomes a gate. The fourteen-day cooldown is
the clearest case — a guideline, then a package-manager setting, then a CI check on every lockfile version, then a
daily proof that the package manager still refuses a version that is too young.

**Would improve it:** the measures of phase 1, which turn instructions into gates
([progress](#progress-on-the-measures)).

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
  RV --> P5[Norm Editor]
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

When a measure lands, its row below changes to *Done* and the guardrails it names change kind in the record behind
the [guardrail table](#2-the-guardrails-and-how-many-are-enforced). The table, the counts and the series follow.

```mermaid
flowchart LR
  P0["Phase 0: the yardstick"] --> P1["Phase 1: rules become gates"]
  P1 --> P2["Phase 2: process apart from product"]
  P2 --> P3["Phase 3: a second developer"]
```

| Phase | Measure | Objective | Changes in the guardrail table | Effort | Status |
|---|---|---|---|---|---|
| 0 | [The method](method.md) written down, mapped to ISO/IEC 25010 quality characteristics, with one phase of the Infra-board traced from its process model to its tests | all | Gives every row a step | Small | Done |
| 0 | A weekly process-control measure beside the ICTU series, from the baseline of 7 of 18 | measurability | Generates the table, the counts and the series | Small | Done |
| 0 | A risk in the PSA for the missing independent review | independence | None | Small | Done |
| 1 | One required approving review on `acc` and `main`, or a recorded self-review as a required check while there is one developer | independence | *A second person reviews before merge*: Not in place → CI gate | Small | Open |
| 1 | Rulesets and a build check on this documentation site; `mkdocs build --strict` | independence, determinism | *Branch protection on this documentation site*: Not in place → CI gate | Small to medium | Open |
| 1 | Deny rules for force-push, `--no-verify` and pushes to `main` in project or managed settings; a CI check against AI-attribution trailers | determinism | Part of *Instruction* (the git rules) → Local, deterministic and CI gate | Small | Open |
| 2 | A delivery kit in the `open-regels` organisation: shared workflows, the gate as one package, a Renovate preset, organisation rulesets, the working rules as a versioned plugin | scalability, separation | The rows kept per repository move to one versioned source | Medium | Open |
| 3 | A second developer onboarded from the repositories and the kit alone | scalability | Confirms what is still personal configuration | Medium | Open |

## Where it lives

| What | Where |
|---|---|
| The record behind the counts | `docs/data/process-control.yml`, rendered by `hooks/process_control.py` |
| The steps of the process | [The Method](method.md) |
| The controls per repository | [Controls at a Glance](controls.md) |
| Rulesets and required checks | [Branches & Promotion](branch-protection.md) |
| The working rules, plugins and skills | [Working with Claude Code](development-workflow/working-with-claude-code.md) |
| The dependency-management score | [ICTU Dependency Guideline](ictu-dependency-guideline.md) |
| The architecture decisions and risks | [Project Start Architectuur](../psa/index.md) |
