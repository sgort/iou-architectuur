---
scope: cross-cutting
verified:
  date: 2026-12-27
  against:
    CPSV Editor: "ca2e319"
    Linked Data Explorer: "8755c94"
    RONL Business API: "43600653"
---

# The Method

How a change to IOU comes about, step by step: what each step guards against, which quality characteristic it serves,
and what makes sure it happens. [Development Workflow](development-workflow/overview.md) describes how to carry the
steps out; this page is the yardstick they are judged by. [Process Control](process-control.md) counts how many of
them a machine enforces.

The quality characteristics are those of **ISO/IEC 25010:2023**, the product quality model: functional suitability,
performance efficiency, compatibility, interaction capability, reliability, security, maintainability, flexibility
and safety. They are used here as a checklist for the method. IOU is not assessed or certified against the standard.

## The steps

```mermaid
flowchart LR
  S1["1 Design"] --> S2["2 Plan"] --> S3["3 Build"] --> S4["4 Commit"]
  S4 --> S5["5 Pull request into acc"] --> S6["6 Check on ACC"]
  S6 --> S7["7 Promotion to main"] --> S8["8 Watch and re-check"]
  S8 -. "findings" .-> S1
```

| Step | What happens | Guards against | Serves | Held by |
|---|---|---|---|---|
| **1 Design** | An idea or issue becomes a written spec, agreed before code | Building the wrong thing | Functional suitability | Instruction |
| **2 Plan** | The spec is cut into tasks that can each be tested | Work that cannot be checked or reviewed in parts | Functional suitability, maintainability | Instruction |
| **3 Build** | On a feature branch, tests first; the assistant's code is scanned as it is written | Untested behaviour; vulnerable code | Functional suitability, maintainability, security | Instruction; the scan runs locally |
| **4 Commit** | Hooks check lint and format, and in part types; a person approves the commit | Unreadable code; a change nobody looked at | Maintainability | Hooks that can be skipped; a person |
| **5 Pull request into `acc`** | Audit, scan, dependency review, build, tests and the coverage floor must pass | A defect, a vulnerable or unvetted dependency, or an untested branch reaching acceptance | Security, functional suitability, reliability, maintainability | CI gates |
| **6 Check on ACC** | A person uses the change in the acceptance environment | A change that passes its tests and still does not work for its user | Functional suitability, interaction capability | A person; nothing records it |
| **7 Promotion to `main`** | A pull request from `acc`, with its own checks; the deploy runs the suites again | An untested combination reaching production | Reliability, security | CI gates; a person decides when |
| **8 Watch and re-check** | Daily audits; the weekly ICTU, PSA and process-control assessment; documentation checked against source | Quality that decays without anyone changing the code | Security, maintainability | Monitoring |

**Between steps 5 and 7 a review by a second person is missing.** Every ruleset requires zero approvals, so steps 4, 6
and 7 rest on the same person.

## Every guardrail has a step

Each guardrail counted on [Process Control](process-control.md#2-the-guardrails-and-how-many-are-enforced) belongs to
one or more steps:

| Guardrail | Step | Serves |
|---|---|---|
| Changes only by pull request | 5, 7 | Reliability |
| Required checks on `acc` | 5 | Security, functional suitability |
| Required checks on `main` | 7 | Security |
| Per-file coverage floor | 5 | Maintainability |
| Dependency register | 5 | Security, maintainability |
| Fourteen-day cooldown | 5 | Security |
| Actions, images and lockfiles pinned | 5, 7 | Security, reliability |
| Daily dependency audit | 8 | Security |
| Weekly ICTU, PSA and process-control assessment | 8 | Security, maintainability |
| Documentation re-checked against source | 8 | Maintainability |
| Semgrep Guardian scan of the assistant's code | 3 | Security |
| Permission prompt for commands off the allow-list | 3, 4 | Security, reliability |
| Git hooks: lint, format, type check, install check | 4 | Maintainability |
| Working rules: ask before commit, no force-push, no skipped hook, branch first | 3, 4, 5 | Reliability |
| Working method: spec, plan, tests first | 1, 2, 3 | Functional suitability, maintainability |
| One person approves commit, merge and promotion, and checks ACC | 4, 6, 7 | Functional suitability |
| A second person reviews before merge | 5, 7 | All; **not in place** |
| Branch protection on this site | 5, 7 | Reliability; **not in place** |

## What the method covers, per characteristic

The steps lean heavily towards security, maintainability and correctness. The other characteristics get far less:

| Characteristic | What serves it | What is missing |
|---|---|---|
| Functional suitability | Specs, unit and contract tests, the check on ACC | Requirements from a client; see [the trace below](#from-requirement-to-test) |
| Performance efficiency | The RONL Business API's frontend has a performance test that runs before each deploy | Any target or test in the other components |
| Compatibility | The backends of the Linked Data Explorer and the RONL Business API test their answers against their own OpenAPI description; end-to-end journeys run the applications against each other before a merge, among them the CPSV Editor's against a changed Linked Data Explorer; CPRMV tests its API output against its own SHACL shapes | Such a test for the Norm Editor |
| Interaction capability | Accessibility checks with axe in the RONL Business API: its frontend's are part of a required check, its public site's are run by hand; accessibility lint rules in the CPSV Editor | Such checks in the other interfaces, and a check with users |
| Reliability | Tests before every deploy; health checks that confirm the new version runs | Targets for availability or recovery |
| Security | Audit, Semgrep, pinning, register, cooldown | An independent review |
| Maintainability | Coverage floor, lint, types, documentation checked against source | A coverage floor for the Norm Editor |
| Flexibility | Configuration per organisation in the RONL Business API | A step that tests installing it elsewhere |
| Safety | — | Not considered |

## From requirement to test

**No client requirements are recorded in the repositories:** no user stories, no programme of requirements, no
acceptance criteria agreed with a client. The design specs do not fill that place. They were written while building, so
tracing tests back to them would show only that the code does what its authors decided.

The closest thing to a requirement is a **process model**. The Infra-board carries out the province's process for
infrastructure projects, RIP, and that process is modelled in BPMN: which steps there are, who takes them, which
decisions are made and which documents must exist. The trace below takes phase **R2.1** and asks of each demand in the
model whether an automated test would notice if the product stopped meeting it.

!!! warning "A process model is not a signed-off requirement"
    The model says how the process runs. It does not say that the province accepted this version of it, nor what a user
    needs from the screen. The trace shows what the tests cover of the model, and no more than that.

R2.1 has 13 tasks for people, 2 automated tasks and 3 decisions. The tests read a copy of the model that a check keeps
identical to the original in the Linked Data Explorer.

| # | What the model demands | Test that would notice | Covered |
|--:|---|---|---|
| 1 | The phase can be worked from start to end | `rip-r21-journey.spec.ts` starts it and works its tasks, with every decision answered favourably | **Yes**, in the required `E2E` check, on a stack of its own |
| 2 | An intake that is not accepted goes back for improvement | None: the journey leaves this route out | **No** |
| 3 | A rejected intake report goes back to the project leader | `bpmn-swimlane.test.ts` checks that the diagram draws the route; no test takes it | **Partly** |
| 4 | Rejected starting points for the design phase go back to the project leader | The same diagram check, and `validsignCompletion.service.test.ts`: a signer who declines gives a rejection. No test follows it back | **Partly** |
| 5 | Each task belongs to the role named for it | `task-access.test.ts` and `task.routes.test.ts`: only a task's candidate groups, named candidates or assignee may claim it, complete it or ask for its signature, and the task list shows a person the tasks of their roles. No test reads the roles from the R2.1 model | **Partly** |
| 6 | The intake report, the PSU report and the starting points exist as documents | `externalTaskWorker.service.test.ts` renders all three. No test shows that finishing the step produces them | **Partly** |
| 7 | The PSU presentation is linked before its task can be finished | `document-spec.test.ts` reads the demand from the R2.1 model; `logic.test.ts`, `task.routes.test.ts` and `TaskCompletion.test.tsx` refuse completion without the document | **Yes** |
| 8 | The starting points are approved by signature | `operaton.service.test.ts` finds the signature demand; `validsignCompletion.service.test.ts` completes the task once signed | **Yes**, against a stand-in for ValidSign |
| 9 | A Relatics workspace is created | `externalTaskWorker.service.test.ts` tests a simulation: the product does not create one yet | **No** |
| 10 | The project folder in eDOCS is found or created, and a failure there does not stop the process | `externalTaskWorker.service.test.ts`, six cases | **Yes**, against a stand-in for eDOCS |
| 11 | Finishing R2.1 makes the project ready for R2.2 | `rip-phase-counts.test.ts` for the calculation; the journey of row 1 ends by checking that R2.2 gained one | **Yes** |

**Five of eleven demands are covered, four partly and two not.** The favourable route is tested as a whole: a pull
request that changes the frontend, the backend or the stack cannot merge into `acc` when it breaks. The unfavourable
routes, where a project is sent back, are not taken by any test.

The same `E2E` check works nine more phases from start to end on one route each: R2.3 and R3.1 to R6.1
(`rip-phases-journey.spec.ts`). R2.2 and R2.4 are only shown.

**Would improve it:**

- a test for each route on which a project is sent back (rows 2, 3 and 4);
- the R2.1 journey run on the acceptance environment as well, where the real engine and settings are (rows 1 and 11);
- the process model accepted by the province, with a date, so that the trace starts from something agreed;
- the same trace for the other phases and boards.

## Where it lives

| What | Where |
|---|---|
| How to carry out the steps | [Development Workflow](development-workflow/overview.md) |
| How many guardrails are enforced, week by week | [Process Control](process-control.md) |
| The R2.1 process model | `examples/organizations/flevoland/rip-phase-21/RipR21Process.bpmn` in the Linked Data Explorer |
| The copy the tests read, and the check on it | `packages/backend/src/rip-swimlane/__fixtures__/`, `scripts/check-swimlane-fixtures.mjs` in the RONL Business API |
| The backend tests named above | `packages/backend/src/` in the RONL Business API |
| The journey through R2.1 | `packages/frontend/e2e/rip-r21-journey.spec.ts` in the RONL Business API |
