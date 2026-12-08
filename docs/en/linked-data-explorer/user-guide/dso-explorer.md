---
component: Linked Data Explorer
---

# DSO Explorer

A step-by-step walkthrough for searching the Digitaal Stelsel Omgevingswet from inside LDE and linking the result to a BPMN subprocess. For the architectural overview and API surface, see [DSO Integration](../features/dso-integration.md).

---

## Before you start

- Open LDE and navigate to the **DSO Explorer** view in the sidebar (the globe icon).
- Decide which DSO environment you need. Most authority data is published in pre-production first; production carries the authoritative live ruleset. Test anchors per environment are listed in [DSO Integration Phase Plan](../features/dso-integration-phase-plan.md).
- Confirm the environment in **Settings → DSO environment**. The header badge turns amber for pre-production, green for production.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: Settings panel open over the DSO Explorer with the DSO environment section visible — two radio options labelled Pre-production (default) and Production, with the Pre-production radio currently selected](../../assets/screenshots/linked-data-explorer-dso-settings-panel.png)
  <figcaption>Switching the DSO environment in Settings</figcaption>
</figure>

The setting persists in localStorage — closing and reopening LDE keeps the same environment.

---

## Workflow 1 — Find a werkzaamheid by citizen-facing name

Use this when you know the public name of the task (the term a citizen would use on the Omgevingsloket) but not the underlying URN.

1. Open the **Works** tab.
2. Start typing — autocomplete suggestions appear after two characters. The list is sorted by `meestGekozen`, so the most-used Omgevingsloket terms surface first.
3. Pick a suggestion or hit Enter to run the full search.
4. Click a result to open the detail panel. The panel shows the current version's omschrijving, validity period, and the full version history with start/end dates. (Search and autocomplete come from the Zoekinterface; the detail panel is a separate call to the Opvragen Werkzaamheden API.)

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: Works tab showing the detail panel open for a selected werkzaamheid — heading with the omschrijving, a metadata row with begindatum and a current badge, the functioneleStructuurRef URI on its own line, and below that a Version history section with three rows each showing a date range and one marked current](../../assets/screenshots/linked-data-explorer-dso-works-detail.png)
  <figcaption>Werkzaamheid detail panel with version history</figcaption>
</figure>

The `functioneleStructuurRef` URI on each result is the pivot to the STTR file used by the Phase 4 rule extraction (see Workflow 4 below). Copy it now if you'll be linking it to a BPMN subprocess later.

---

## Workflow 2 — Browse activiteiten by authority

Use this when you know which authority publishes the activity (e.g. gemeente Lelystad) and want to see what they have on a given date.

1. Open the **Activities** tab.
2. Pick the **Level** — gemeente, provincie, waterschap or rijk — and then the **Authority**.
   Every municipality, province, water board and ministry with an OIN is listed, and you
   can type the name to jump to it. The same list supplies the authority name shown when
   importing a form.
3. The date input defaults to today; change it if you need a historical view.
4. Click **Load**. The list refreshes with **all** of that authority's activiteiten valid on the selected date — every page is fetched and combined, up to 2,000 activities.

Each card shows badges for which rule types are present:

- **Conclusie** — DMN decision content available
- **Indieningsvereisten** — application questionnaire available
- **Maatregelen** — textual measures available

The badges tell you ahead of time which downstream LDE assets the activity can support.

5. Click an activity card to open the detail panel.

!!! note "Activities with many children fill in progressively"
    The RTR hands LDE only a list of links for an activity's child activities, with no names
    attached, so the panel looks each child up individually — one request per child, on top of
    the request for the activity itself. Opening an activity with 23 children means 24 calls.
    They go out five at a time rather than all at once, so the names appear in waves as each
    child resolves. Children whose lookup fails or that come back nameless are shown as their
    raw URN instead of a name; they are still clickable. The backend remembers each activity
    for five minutes, so re-opening one you have just visited is quick.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: Activities tab with gemeente Lelystad selected in the Level and Authority dropdowns, todays date shown in the date input, and a list of activity cards beneath — each card has the omschrijving, validity from-date, and small green pill badges for the rule types present, with the Bed & Breakfast starten card highlighted to show it has both Conclusie and Indieningsvereisten](../../assets/screenshots/linked-data-explorer-dso-activities-with-badges.png)
  <figcaption>Activities filtered by Lelystad with rule-type badges</figcaption>
</figure>

---

## Workflow 3 — Verify a URN you already have

Use this when someone has handed you a DSO URN and you need to confirm it resolves and see what it points to.

1. Open a BPMN process in the **BPMN Modeler**.
2. Scroll to the **DSO Activity** section in the footer panel.
3. Paste the URN into the input. The button next to it changes from **Verify** to **Save** as
   soon as the text differs from what is stored — it is one button doing both jobs.
4. Click it. The URN is written to the process straight away, and LDE then queries the live
   DSO RTR — **always the pre-production one**. (A URN already stored on the process is
   re-verified automatically whenever the panel opens.)
   - On success, a teal info card appears below showing the omschrijving, the authority block, and a link icon that opens the URN in the public DSO RTR viewer.
   - On 404, a red error appears: "URN not found in DSO".
5. The URN is persisted as `ronl:dsoActiviteitUrn` on the BPMN process when you click **Save** in the canvas toolbar.

!!! warning "This panel ignores the DSO environment setting"
    Unlike the DSO Explorer, the BPMN **DSO Activity** selector always queries pre-production.
    Switching to production in Settings changes nothing here, so a production-only URN — for
    example `nl.imow-gm0995.activiteit.HoutopstandVellen` — will always report "URN not found
    in DSO". Confirm such a URN in the DSO Explorer's Activities tab (with the toggle on
    production), then paste it in and save it without verification.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: BPMN Modeler with the footer DSO Activity section showing a URN field with a Lelystad URN entered, the Verify button just clicked, and below it the teal verification card showing the activity omschrijving, the authority block on three lines (gemeente Lelystad GM 0995), and an external-link icon link to the RTR viewer](../../assets/screenshots/linked-data-explorer-dso-verify-bpmn.png)
  <figcaption>Verifying a URN against the live DSO RTR</figcaption>
</figure>

The URN is stored as typed, whether or not verification succeeded — verification is a check, not a gate.

---

## Workflow 4 — Extract an activity's rules into LDE (Phase 4)

Use this to turn a DSO activity's *toepasbare regels* into LDE assets. Open the activity's detail panel (Workflow 2 or 3) and find the **Applicable Rules** section, which lists the rules grouped by type (Conclusie / Indieningsvereisten) with validity date and STTR version.

- **↓ STTR** — download the raw STTR XML for any rule type.
- **↓ Extract DMN** (Conclusie) — download the embedded decision table as a standalone, deploy-ready `.dmn` (normalized to DMN 1.3 with FEEL-safe names, output `typeRef`s and `camunda:historyTimeToLive`, so it deploys and evaluates on Operaton as-is).
- **↓ Form scaffold** (Indieningsvereisten) — download a form-js JSON scaffold generated from the questionnaire.
- **↓ Import into LDE** (Indieningsvereisten) — save that scaffold straight into the Form Editor as a draft, tagged with the authority name and a green **DSO** badge — no manual download/import.
- **Publish via CPSV Editor** (Conclusie) — open the CPSV Editor with a deep-link to publish the extracted DMN to TriplyDB, where the LDE DMN picker (Chain Builder) can consume it.

---

## Workflow 5 — Read an activity's quality profile

Use this to see how legible a published activity's rules actually are — which decisions and
inputs are named in words, which are GUIDs, and whether the reasoning can be recovered from
what the authority published.

1. Select an activity in the **Activities** tab (Workflow 2 or 3).
2. Open the **Quality Profile** tab. The selection travels with you — the activity, the
   validity date and the authority all stay as you left them.
3. The first open fetches the dossier, which is the most expensive call the viewer makes: it
   fans out across three DSO APIs. It is then remembered for as long as the tab is open, so
   going back and forth is instant.

**What you are reading.** Two separate figures, never one grade:

- **Legibility** — how readable the rules are as they stand.
- **Recoverability** — where they are not, how far the dossier could recover the reasoning
  from the published material.

There is deliberately no overall score. The point of the profile is to compare activities and
authorities, and a single grade hides which of the two is weak.

Each decision and input name is marked as **semantic** (it says what it is),
**opaque-resolvable** (a GUID, but the dossier found what it refers to) or **opaque-dangling**
(a GUID that resolves to nothing). Expand an item to see the evidence: its class, the input's
own question text, and the article in the legal source it came from.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: Quality Profile tab in Scorecard layout for a selected activity, showing the Conclusie and Indieningsvereisten rule sets in separate blocks with their own decision-naming and input-naming counts, a breakdown by naming class, and an expanded evidence row showing an input's question text and the legal-source article it came from](../../assets/screenshots/linked-data-explorer-dso-quality-profile-scorecard.png)
  <figcaption>Scorecard layout — the two rule sets side by side, never summed</figcaption>
</figure>

!!! important "Conclusie and Indieningsvereisten are never added together"
    They are always shown as two separate rule sets. If one is absent, the tab says so rather
    than showing zeros — zeros would read as *"we measured it and there is nothing"*, which is
    a different statement.

4. **Compare** puts a second authority in its own column beside the first. **Clear compare**
   sits next to **Dossier .md** while a comparison is active.
5. **Dossier .md** downloads the whole dossier — legal source, annotations, decision criteria,
   submission requirements and the profile — as a Markdown document you can circulate.

To see the same profile for **all** gemeenten at once, use the public [DSO quality map](../features/dso-quality-map.md). Its button **Openen in Linked Data Explorer** brings you to this tab, with the activity, the production environment and the date already chosen.

The compact version of the same figures appears in the activity detail panel, summing both
rule sets into one line each. That is a teaser pointing at this tab, not a score, and it only
ever shows figures already fetched — selecting an activity never triggers the dossier call.

---

## Common situations

**An activity card has only Indieningsvereisten — no Conclusie.** That activity has questionnaire logic but no full decision model. You can still link it to a BPMN subprocess and generate a form scaffold from it, but there is no DMN to extract.

**The detail panel shows "not available in this environment".** The URN was queried with the wrong DSO environment toggle. Switch in Settings and try again.

**A DMN you extracted evaluates to an empty result.** The download names the output of a decision table with a single output, which Operaton needs to return a result. A table with several outputs and no names is left as it is, since nothing says which output is the result: name them in a DMN editor before you deploy the model.

**A werkzaamheid result shows no `ref:` line.** The Zoekinterface didn't return a `functioneleStructuurRef` for that werkzaamheid version. Try a different version from the version history, or contact the publishing authority — the activity may not yet carry a structuur reference.

**Some child activities show as long URNs instead of names.** Their individual name lookup failed or returned no omschrijving. The links still work — click through and the child's own detail panel will load.

**Loading an authority gives an empty list.** Either the authority has no activities for that date, or the date is outside the validity windows of all activities. Try a recent date close to today.

**The Quality Profile tab says the activity groups others.** That activity is a taxonomy node: it carries no rules of its own, so its dossier is correctly empty. The tab lists its child activities as links — open one and you get that child's own profile. *Rijksmonumentenactiviteit*, for example, points at `RijksmonArchMonument` and `RijkmonMonument`, which each carry a Conclusie and Indieningsvereisten.

**The profile shows a rule set as absent rather than as zero.** Nothing failed. The activity simply has no rules of that type published, and the tab distinguishes that from a rule set it measured and found empty.

---

## Related documentation

- [DSO Integration](../features/dso-integration.md) — overview of the six APIs and what each enables
- [DSO Quality Map](../features/dso-quality-map.md) — one activity's quality profile for all gemeenten
- [DSO Integration Phase Plan](../features/dso-integration-phase-plan.md) — current phase status and test anchors
- [BPMN Modeler — DSO activiteit linkage](../features/bpmn-modeler.md#dso-activiteit-linkage)