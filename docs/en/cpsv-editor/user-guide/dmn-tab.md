---
component: CPSV Editor
---

# The DMN Tab

This guide walks through uploading, deploying, testing, and exporting a DMN decision model in the editor's DMN tab, as part of a service definition.

!!! tip "Looking for the whole route from a legal body's export to a published service?"
    This page covers the tab itself. [DMN to Linked Data Workflow](dmn-workflow.md) describes the nine-stage process the tab is one part of — receiving a DMN export, deciding how to derive a runnable model from it, testing it rule by rule and publishing it as linked data — as run for Amsterdam, SZW and Den Haag.

---

## Prerequisites

- A `.dmn` file (DMN 1.3 XML format)
- The service metadata tabs (Service, Organisation, Legal) filled in — the service identifier is used to construct DMN URIs
- Access to the Operaton rule engine (production `https://operaton.open-regels.nl`, acceptance `https://acc.operaton.open-regels.nl`)

---

## Step 1: Upload the DMN file

In the **DMN tab**, click **Upload DMN File** and select your `.dmn` file.

On upload, the editor:

- Parses all `<decision>` elements from the XML
- Filters out constant parameters (`p_*` prefix) automatically
- Extracts the primary decision key (the main output decision)
- Auto-generates a test request body from the `<inputData>` elements
- Shows a badge: "N testable decisions detected (p_* constants filtered)"

If you do not have a DMN file yet, click **Load Example** to use the provided AOW example.

Uploading a file over another one, or loading the example over it, starts clean: the deployment and the test result of the earlier file are cleared, because they do not belong to the new one.

### The version of the rules

Below the tab's header the editor shows which version of the rules the DMN is, for example **Version 2026.2**. You do not type this number: it is the `camunda:versionTag` of the DMN's main decision, the one no other decision requires. A number may hold letters, digits, dots and hyphens, starts with a letter or digit, and is at most 31 characters long.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: The version section of the DMN tab for a DMN with a version tag: the heading Version with the number, the sentence that the number comes from the DMN, the What changed field, the checkbox Example, not for real use, and the list Other versions in this file](../../assets/screenshots/cpsv-editor-dmn-version.png)
  <figcaption>The version section: the number comes from the DMN, what changed and the example mark are yours to fill in</figcaption>
</figure>

- **What changed** — a short text for the people who read the rules. It is published as Dutch text, so write it in Dutch.
- **Example, not for real use** — marks a version that is published to show how the rules work, not to apply them.
- **Other versions in this file** — the versions published earlier, as far as this file holds them, with their dates. They are read only.

What you fill in belongs to this number. Upload a DMN with another version tag and the fields start empty.

A DMN without a version tag shows *No version number* instead. Add the tag to the main decision to publish the model as a version; without one you can still publish, unless the service already has published versions (see [Publishing to TriplyDB](publishing-to-triplydb.md#versions-of-the-rules)):

```xml
<decision id="my_main_decision" name="…" camunda:versionTag="2026.2">
```

---

## Step 2: Review the syntactic validation result

Immediately after upload, the editor runs the file through the five-layer syntactic validator and displays the result in the file card.

**If the file is valid**, a green *Syntax valid* badge appears. Any warnings or informational messages are shown in a collapsed panel — review them before deploying.

**If the file has errors**, the panel expands automatically and lists the issues grouped by layer. Address the errors in your DMN authoring tool before proceeding with deployment.

| Badge | Meaning |
|---|---|
| 🟢 Syntax valid | No errors. Warnings and info messages may still be present. |
| 🔴 Validation failed | One or more errors detected. Deployment will likely fail or produce incorrect results. |

!!! tip
    Warnings in the **Interaction Rules** layer often indicate orphaned `<inputData>` elements — inputs that exist in the DRD but are not connected to any decision via `<informationRequirement>`. These are harmless for execution but result in dead data in the model.

For a full explanation of every issue code and its rationale, see the [DMN Validation Reference](../../../linked-data-explorer/reference/dmn-validation-reference.md).

---

## Step 3: Configure the API endpoint

The **Base URL** names the Operaton engine the decision is recorded against. It defaults to the deployed editor's own engine: `https://operaton.open-regels.nl` on production, `https://acc.operaton.open-regels.nl` on acceptance. It is not where the model is deployed or evaluated — see the tip below.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: API Configuration panel showing the Base URL and the Evaluation URL preview pointing at the Linked Data Explorer backend](../../assets/screenshots/cpsv-editor-dmn-api-configuration.png)
  <figcaption>API Configuration panel — the Evaluation URL preview shows the backend endpoint the editor actually calls</figcaption>
</figure>

The **Evaluation URL** preview below it shows the URL the editor will actually call. Since v2026.08.0 that is a Linked Data Explorer backend endpoint, not an Operaton one: the browser posts to the backend, and the backend calls Operaton server-to-server. Calling the engine directly from the browser is blocked by CORS, so this indirection is what makes deploy and evaluate work in local development.

!!! tip "What the Base URL does"
    The **Base URL** does not decide where the model is deployed or evaluated — the Linked Data Explorer backend does that, using its own Operaton. It decides the evaluate endpoint recorded for the decision and published with it as `cprmv:implementedBy`. It comes from the `operatonUrl` setting in `config.js`, which is `localhost:8081` in local development, so publish from acceptance or production rather than from a local session. A service published from acceptance names acceptance's engine.

---

## Step 4: Deploy to Operaton

What the Deploy button does depends on whether you are signed in, and with which role — see [Signing in](getting-started.md#signing-in).

- **Signed in with `lde-author`.** Click **Deploy to Operaton**. The editor posts the DMN file, with your sign-in token, to the backend's `POST /v1/dmns/deploy`, which forwards it to the engine. On success, the button changes to **Deployed — ID: {deployment-id}** and the deployment ID and timestamp are stored. These are included in the Turtle output.
- **Signed out or view only, where the backend offers test deploys.** The button reads **Test deploy to Operaton**, with a line below it: *Deploys to the test tenant TestOnly, removed automatically after 48 hours. Refused if a decision key already exists in the engine.* On success it reads **Test deploy — ID: {id}…, removed after 48 hours**, and every evaluation after it is sent to the tenant `TestOnly`. The Linked Data Explorer backend offers this on local development and acceptance.
- **Signed out or view only, where it does not** — production. **Deploy to Operaton** is locked, with *Sign in to deploy* or *You need permission to deploy* beside it.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: The DMN File card on production while signed out, with the Deploy to Operaton button greyed out behind a lock icon and the hint Sign in to deploy beside it](../../assets/screenshots/cpsv-editor-dmn-deploy-locked.png)
  <figcaption>Signed out on production, Deploy is locked; acceptance offers a test deploy in its place</figcaption>
</figure>

A refused deploy shows its reason directly under the button: the backend's own message, or *Too many test deploys from this address; try again later.* If your sign-in has lapsed by the time you click, the reason is *Your session has expired. Sign in again to deploy.*, and nothing is sent: an author's deploy never quietly becomes a test deploy. A test deployment's ID is stored like any other and appears in a downloaded Turtle file, although the deployment itself is gone after 48 hours.

---

## Step 5: Test the decision

Review the auto-generated request body in the test panel. Edit variable values to match your test scenario.

Click **Evaluate Decision**. The editor calls `POST /v1/dmns/evaluate/{decisionKey}` on the backend, which evaluates the decision on Operaton and returns the result. The response is displayed inline.

If the file contains more than one testable decision, use the **Decision Key** dropdown on the DMN File card to choose which decision to evaluate — the editor defaults to the root decision (one no other decision requires), but you can point it at any of them, and the evaluation URL updates to match (v1.10.3).

For multi-table DMNs, expand the **Intermediate Decision Tests** section and click **Run Intermediate Tests** to evaluate each sub-decision individually — useful for isolating which part of a complex DRD is producing an unexpected result. For batch, *verified* scenario testing, see [DMN Testing](dmn-testing.md).

---

## Step 6: Export TTL with DMN metadata

Click **Download TTL**. The exported file includes:

- The `cprmv:DecisionModel` entity with deployment ID (`cprmv:deploymentId`) and API endpoint (`cprmv:implementedBy`)
- All input variables as `cpsv:Input` entities and output variables as `cpsv:Output` entities
- When the DMN has a version tag and is deployed, the list of versions of the rules
- All extracted decision rules as `cpsv:Rule, cprmv:DecisionRule` entities (with `dct:title`/`dct:description`), each linked to the relevant legal article via `cprmv:isBasedOn` and, when a legal resource is set, to the `eli:LegalResource` via `cpsv:implements`

The DMN section is appended after the core service metadata.

---

## Tips

- Fill in the Service identifier before uploading the DMN — it is used to construct the DMN model URI.
- Use descriptive decision keys in your DMN XML (e.g. `zorgtoeslag_resultaat` rather than `Decision_1`).
- Do not use spaces in decision keys — use underscores or camelCase.
- Deploy and test before exporting. Undeployed DMN metadata in the Turtle output has no deployment ID, which limits its usefulness.
- Resolve all validation **errors** before deploying. **Warnings** are advisory and will not prevent a successful deployment.

---

## Authoring pitfalls

Bringing a real, tool-exported DMN (Amsterdam's 25-decision HvA model) to a deployable and evaluable state surfaced a set of defects that a syntactically valid file can still carry. They are worth checking in any DMN produced by an authoring tool rather than hand-written.

These are the checks that concern the editor directly. The full defect catalogue from all three passes — including the ones only a test suite or a published file reveals — is in [DMN to Linked Data Workflow — what kept going wrong](dmn-workflow.md#what-kept-going-wrong).

**Blocking deployment:**

| Symptom | Cause | Fix |
|---|---|---|
| Deployment rejected | No `camunda:historyTimeToLive` on the decisions | Set it on every `<decision>` |
| Deployment rejected, XML parse error | Unescaped `&` in `knowledgeSource` URLs | Escape as `&amp;` |

**Blocking evaluation** — the file deploys, but decisions cannot be evaluated:

| Symptom | Cause | Fix |
|---|---|---|
| `FEEL/SCALA-01008` | Multi-word bare names in input expressions — the FEEL engine consumes only the first word | Flatten names to a single token |
| Blank, unlogged exception | `<dmn:output>` declares `label` but no `name`; Operaton needs `name` to serialise the result | Add `name` to every `<dmn:output>` |
| `DMN-01005 Invalid value … for clause with type 'date'` | A date input sent as a string | Send the full ISO timestamp with `type: "Date"` — the editor now does this automatically |

**Silently wrong results** — evaluation succeeds but the logic is not what was intended:

- `not -` and `not(null) -` are malformed FEEL: `not` requires a parenthesised argument. Rewrite as `false` and `not(null)` respectively, after confirming the intent against the business rule.
- Bare `and`-joined comparisons are not valid unary tests. Rewrite in interval notation, e.g. `[18..67)`.
- `not "met partner"` needs parentheses: `not("met partner")`.
- A decision with a wildcard default rule must not use `hitPolicy="UNIQUE"` (the implicit default) — the default rule always matches alongside a specific one. Use `FIRST`.
