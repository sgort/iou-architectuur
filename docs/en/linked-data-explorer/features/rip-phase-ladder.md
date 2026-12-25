---
component: Linked Data Explorer
---

# RIP Phase Ladder

*Flevoland's Regionaal Investeringsprogramma, modelled as deployable BPMN*

The RIP ladder is the sequence of phases a Flevoland infrastructure project passes
through, from project definition to discharge. Each phase is authored here as a BPMN
bundle — the process, its forms and its document templates — and deployed to Operaton
through the [BPMN Modeler](bpmn-modeler.md). The
[RONL Business API](../../ronl-business-api/user-guide/infra-board.md) adopts the
deployed definitions into its phase catalogue and draws the Infra-board from them.

Two phases have their own deep pages, written when they were the only ones modelled:
[R2.1](rip-phase1-bundle.md) and [R2.2](rip-r22-bundle.md). This page covers the ladder
as a whole.

!!! info "Linked documents in R2.1 to R2.4, since v2026.11.4"
    The R2.1 to R2.4 models also name the documents a task links from eDOCS rather
    than generates: `ronl:linkedDocumentRef`, with key figures
    (`ronl:documentFigures`), a checklist (`ronl:documentChecklist`) and a
    kredietcheck (`ronl:kredietCheck`). The RONL Business API asks for them when the
    task is completed —
    [Documents at a task](../../ronl-business-api/user-guide/infra-board.md#documents-at-a-task).
    That is what the models declare. All twelve phases are among the E2E fixtures, so the
    [e2e-fixtures sync](../developer/backend.md#the-e2e-fixtures-sync-acc) keeps all four
    on ACC's engine. On 28 November 2026 none of the four was deployed on production.

---

## What is modelled

**Twelve of twelve phases**, as of v2026.09.2. Nine landed in v2026.09.1, R2.1 and
R2.2 preceded it, and R5.3 closed the ladder in v2026.09.2.

!!! success "R5.3 lands where its neighbours said it would"
    R5.3 — *(vervroegde) Ingebruikname / Oplevering* — was the one phase left
    unmodelled for want of a design, so **R5.2 and R5.4 were built to step over it**:
    R5.2's *Werk gereed?* exit and R5.4's entry criteria were fixed before the phase
    between them existed. The sheet, dated 3 September 2026, enters and leaves exactly
    where those two anticipated, which is the useful confirmation — the ladder's shape
    was inferred correctly from a gap's edges.

    Downstream, the
    [RONL Business API's Faseladder](../../ronl-business-api/user-guide/infra-board.md)
    reads *twelve of twelve deelprocessen inzetbaar* from its v2026.09.3, which is
    how a phase modelled here becomes visible to a caseworker there.

| Phase | Subject | Nodes | Flows | Lanes | Forms | Docs |
|---|---|--:|--:|--:|--:|--:|
| [R2.1](rip-phase1-bundle.md) | Projectdefinitie en voorbereiding VO | 20 | 22 | 9 | 12 | 3 |
| [R2.2](rip-r22-bundle.md) | Voorlopig ontwerp | 17 | 21 | 4 | 9 | 2 |
| R2.3 | VO-raming | 23 | 24 | 9 | 12 | 5 |
| R2.4 | DO en -raming | 30 | 34 | 6 | 18 | 7 |
| R3.1 | Opstellen bestek en tekeningen | 25 | 31 | 4 | 12 | 6 |
| R3.2 | Afronding bestek en tekeningen | 27 | 30 | 7 | 18 | 7 |
| R4.1 | Aanbestedingsproces | 25 | 27 | 7 | 17 | 7 |
| R5.1 | Voorbereiding op uitvoering | 25 | 30 | 8 | 19 | 10 |
| R5.2 | Directievoering en toezicht UAV | **56** | **67** | 7 | **36** | **11** |
| R5.3 | (vervroegde) Ingebruikname / Oplevering | 15 | 14 | 3 | 7 | 6 |
| R5.4 | Oplevering en onderhoudsperiode | 39 | 46 | 6 | 26 | 8 |
| R6.1 | Projectdecharge | 28 | 32 | 6 | 21 | 4 |

!!! note "Counted from the BPMN, not from the release notes"
    Every figure above was derived by parsing the twelve `RipR*Process.bpmn` files at
    the v2026.10.0 release commit — flow nodes (tasks, events and gateways),
    `sequenceFlow` elements, `lane` elements, distinct `camunda:formRef`/`formKey`
    values, and distinct `ronl:documentRef`/`ronl:signatureRef` ids, a
    comma-separated `ronl:documentRef` counting each of its ids. The R2.1 to R2.4
    rows were counted again at v2026.11.4, the release that changed those four models.

    They agreed with the release notes everywhere the notes stated a figure, with one
    exception: **R2.3 had 22 flow nodes, where the notes said 21.** The file is the
    authority. At v2026.10.0 it had 12 user tasks, 1 start event, 4 end events,
    4 exclusive gateways and 1 parallel gateway. v2026.11.4 added a 13th user task.

    **Docs counts templates only.** Since v2026.11.4, a document kept in eDOCS is linked
    with `ronl:linkedDocumentRef` rather than generated, and is not counted. R2.1 links
    one, and R2.2, R2.3 and R2.4 link three each. That is why R2.2 fell from 5 to 2, R2.3
    from 6 to 5 and R2.4 from 9 to 7. R2.1 gained a service task, *Aanmaken projectmap
    eDOCS*. The new user tasks *Opstellen SSK-raming* (R2.3) and *Samenstellen
    Verzamelmap V&G* (R2.4) have no form, so Forms did not change.

---

## Modelling decisions that recur

The phases were not laid out uniformly, and the differences are deliberate. Four
patterns are worth knowing before reading any individual diagram.

### Parallel splits where the source draws no order

Several phases fan out into streams that share no data and have no sequence in the
source sheet. R5.1 has five preparation streams — VISI, Better Performance, the
toezichtsplan, the besteksadministratie and the startoverleg — and R6.1 has three
(financial overview, transfer declaration, final evaluation) converging on the
dechargedossier. Where the sheet draws no order, **a parallel split and join is more
faithful than an arbitrary sequence**.

### A period, not a deliverable

R5.2 is the only phase whose subject is an ongoing period rather than a product, and
it is the densest in the ladder. It is modelled as a parallel split into the weekly
cycle, invoicing and the delivery request, joined before the phase exit.

The flat alternative was considered and rejected on a concrete failure: **one loop
containing every stream would force an invoice and a delivery request through every
week**, and deadlock a real instance on the parallel join. The repetition is confined
to the weekly branch, where the source sheet's own *Werk gereed* decision sits.

### Rework loops belong to the phase that owns the decision

Rework is modelled where the source puts the decision, not where it would be tidiest.
R2.4 carries the ladder's first rework loop; R5.2 carries three — weekstaat rejected,
AWR overview rejected, and work not finished. R4.1 runs two irregularity checks *in
sequence*, each with its own remedy: an unlawful tender is set aside and rejected on a
terminating path, while an unclear tender prompts a request for clarification that
loops back into the unit-price check.

### One *forward* exit per phase, so progression stays detectable

The ladder's progression rule depends on a completion being observable, so **exactly
one end event per phase names the phase it hands off to** — the ones whose labels
carry a `→`. That holds for eleven of the twelve; R6.1 ends the ladder and so names
no successor, closing at *Einde proces (project gedechargeerd)*.

Phases may still end at several events: four do. The extra ones close parallel
branches that carry no handover (*Klanteisen teruggekoppeld* in R2.2,
*Inkoopstrategie bepaald* in R2.3) or terminate an instance that will not continue
(*Inschrijving afgewezen* in R4.1).

Two phases needed work to preserve the forward exit:

- **R6.1's sheet draws two *Einde proces* markers**, one per closing action. They mean
  the same completion, so they are modelled as one end event behind a parallel join.
- **R5.1's BO13.1 branch is a round trip, not an exit.** On *ja* the installation part
  is handed to Beheer en Onderhoud, which communicates the handover back, so the leg
  rejoins the document check and the phase keeps its single R5.2 exit.

!!! warning "R5.3 is the exception, and it is deliberate"
    All four of R5.3's end events name a destination, which no other phase does. Only
    one advances the ladder — *oplevering areaal → R5.4*. The other three return to
    **R5.2 *Start werk "buiten"***, including the *ja* on early commissioning: taking a
    work into use early does not finish it, so the restpunten go back to the phase that
    executes them. A reader counting arrows out of R5.3 sees three of four pointing
    backwards, and that is the phase, not a modelling slip.

### Mirror paths that never rejoin

R5.3 is a single early choice — *oplevering* or *(vervroegde) ingebruikname* — opening
two near-mirror branches: interne schouw, then schouw with the aannemer and
toezichthouder, then vaststellen, then exit. They differ only in what they are called,
which sjabloon they use, and where they leave to. **They are not joined**, because a
join would assert that the two outcomes converge on one state and they do not.

**There is no loop anywhere in the phase.** A rejected schouw does not re-run the
schouw here; it exits to R5.2 so the restpunten are executed by the phase that owns
execution. That is the same rule as *Rework loops belong to the phase that owns the
decision*, applied in the direction that removes a loop rather than adding one — at 15
nodes and 14 flows R5.3 is the smallest phase in the ladder, and it is small because
the rework it triggers lives next door.

---

## Two traps the modelling surfaced

**An empty lane deploys as a lane no task can land in.** R5.4's source sheet draws an
*Aannemer* band carrying no activity — the contractor is written about in that phase
but never acts. The lane is omitted and the reason recorded in a text annotation on
the diagram, rather than deployed as a band that can never receive work. R5.1 is the
first phase in which the contractor genuinely occupies a lane.

**A start form on a programmatically started process leaves the instance stuck.** R2.3
was the first phase generated from the reusable BPMN toolchain rather than laid out by
hand, and it surfaced this: on a programmatic start the gating variable would be
unset, leaving the instance with no selectable outgoing flow. The start form was moved
into the first task.

---

## Forms bind to their own deployment

Since v2026.09.0 every form reference in these bundles uses
`camunda:formRefBinding="deployment"` rather than `"latest"`.

Tenanting a process definition made the process unambiguous and its forms ambiguous:
`"latest"` resolves a form key across the whole engine repository rather than within
the bundle, so deploying under tenant `flevoland` produced `ENGINE-03109` — the key
existing for multiple tenants. `"deployment"` resolves the form from the process
definition's own deployment, unique by construction, so tenanted and untenanted copies
coexist and no deployment history has to be destroyed.

Every `camunda:formRef` in the processes the Modeler seeds from `public/examples/` binds
this way, the Thuisbatterij bundle included. The only `"latest"` references left in the repository's BPMN files are in
`examples/organizations/ind/`, which is not seeded. `examples/organizations/flevoland/thuisbatterij/`
is the authored copy of the Thuisbatterij bundle the Modeler seeds: the authored-copy parity test
(`public-example-fixture-parity.test.ts`) requires every file under `public/examples/flevoland/`
to have exactly one byte-identical copy under `examples/organizations/flevoland/`.

The Modeler's **Link to Form** dropdown writes the same binding, so a form linked in the
Modeler binds to its own deployment too — see [Form linking](bpmn-modeler.md#form-linking).

---

## Deploying a phase

The [BPMN Modeler](bpmn-modeler.md) deploy dialog refuses a bundle whose forms or
documents are missing from local storage — listing them by name and disabling Deploy
while any remain. That guard exists because its absence produced a failure three
components away: a phase deployed without its documents, and the RONL Business API's
phase-exit approval silently rendered an ordinary form instead of the signing panel.

On ACC, every phase reaches the engine from the E2E fixtures, through the
[e2e-fixtures sync](../developer/backend.md#the-e2e-fixtures-sync-acc). Production does
not use the fixtures: there a phase is deployed from the Modeler.

!!! warning "Already-deployed definitions do not heal themselves"
    `public/examples` is seeded into `localStorage` and re-fetched only when its
    version rises. After a change to the seeded bundles you need a frontend deploy and
    a page load that re-seeds. The `e2e-fixtures` copies are deployed with
    `npm run e2e:deploy-fixtures`, which sends every bundle in
    `e2e-fixtures/manifest.json` through the local LDE backend, the way a Modeler
    deploy would, and refuses to run when that backend deploys to an Operaton
    that is not on the local machine.
