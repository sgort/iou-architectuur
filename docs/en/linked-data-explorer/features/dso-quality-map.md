---
component: Linked Data Explorer
---

# DSO Quality Map

**[dso.open-regels.nl](https://dso.open-regels.nl)** is a public map of the Netherlands that shows, for one activity in the Digitaal Stelsel Omgevingswet (DSO), how readable each gemeente's *toepasbare regels* are. It answers one question: *Hoe leesbaar zijn de toepasbare regels per gemeente?*

It is new in v2026.12.0. The map puts the [Quality Profile](dso-integration.md#activity-dossier-and-quality-profile) of the DSO Explorer side by side for all 342 gemeenten, where the Explorer shows one activity of one authority at a time. The site is in Dutch. It needs no sign-in, sets no cookies, and sends no requests to third parties. Its header gives info@open-regels.nl for questions or remarks, also when there are no data.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: the DSO Kwaliteitskaart in the map view for the activity Boom kappen of houtopstand vellen, rule set Conclusie and dimension Besluitnaamgeving — a map of all gemeenten coloured from light yellow for 0% to dark blue for 100%, with a legend that lists the value scale, 271 gemeenten met waarde, and each reason for having no value with its own pattern and count](../../assets/screenshots/linked-data-explorer-dso-map-overview.png)
  <figcaption>One activity, one rule set, one dimension — 271 gemeenten with a value, and a separate pattern for each reason the others have none</figcaption>
</figure>

---

## Choosing what the map shows

| Picker | Choice |
|---|---|
| **Activiteit** | The DSO activity. One is configured at v2026.12.1: *Boom kappen of houtopstand vellen* |
| **Regelset** | *Conclusie* (the decision) or *Indieningsvereisten* (the questions an applicant answers) |
| **Dimensie** | One of the five dimensions below |
| **Weergave** | *Kaart* or *Tabel* |
| **Gemeente zoeken** | Type at least two letters, or a gemeente code. Accents do not matter: `sudwest` finds Súdwest-Fryslân |

### The five dimensions

| Dimension | What it measures |
|---|---|
| **Besluitnaamgeving** | The share of decisions in the DMN with a readable (semantic) name. An opaque decision name can never be traced back |
| **Invoernaamgeving** | The share of input fields with a readable name. An opaque one can still be traced when the field has its own question text |
| **Vraagdekking** | The share of input fields with their own question text |
| **Herleidbare verwijzingen** | The share of IMOW references in the DMN that can be found in the annotations |
| **Juridische herleidbaarheid** | The share of legal rules whose article text was retrieved. It belongs to the activity, so the choice of rule set makes no difference |

!!! important "There is no overall score"
    The map shows one dimension of one rule set at a time. The dimensions are never averaged, and the two rule sets are never added up, for the same reason as in the [Quality Profile](dso-integration.md#what-the-profile-measures): a single grade hides exactly the differences the map is there to show.

---

## When a gemeente has no value

A missing value is never shown as 0%. Each reason has its own pattern on the map and its own words in the table.

| Label | Meaning |
|---|---|
| **Niet gepubliceerd** | The gemeente publishes no activity with this name |
| **Meerdere activiteiten** | Two or more activities have this name. The map does not choose one; the side panel lists them all, each with its own profile |
| **Ophalen mislukt** | The data could not be fetched, and never were before |
| **Onvolledig** | The activity was fetched, but a part this dimension depends on was not |
| **Regelset ontbreekt** | The activity has no rule set of this kind |
| **Niets te meten** | The rule set has nothing this dimension applies to, for example no references |
| **Nog geen gegevens** | No run has covered this gemeente yet. The legend lists it only when it occurs |

**Verouderd** is something else. When the latest run failed for a gemeente, the map keeps showing the last successful result, with a dashed border and the date it is from.

!!! note "One activity name, many activities"
    Each gemeente publishes its own activity with its own identifier. The map finds them by name, ignoring case, accents and extra spaces. A gemeente that gives the same activity another name therefore shows as *Niet gepubliceerd*.

On 4 December 2026, 339 gemeenten published the activity and 3 did not. Of those 339, 271 had a *Conclusie* and 333 *Indieningsvereisten*. *Herleidbare verwijzingen* says little for this activity: only seven gemeenten have references in their *Conclusie* at all, and one in its *Indieningsvereisten*.

---

## The table

**Tabel** shows the same data as text: the status, the count and the percentage of every gemeente. It can be filtered by status and sorted by each column. Gemeenten without a value always come last when sorting by value, because they do not have a low score.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: the same selection in the table view — a status filter set to Alle gemeenten, 342 gemeenten, and rows with the gemeente and its code, its status, its count and percentage such as 7/36 · 19%, and a bar; Alblasserdam and Ameland read Regelset ontbreekt with a dash instead of a value](../../assets/screenshots/linked-data-explorer-dso-map-table.png)
  <figcaption>The table view — every value as text, so colour is never the only way to read the map</figcaption>
</figure>

Percentages never claim more than was measured: 199 of 200 reads 99%, not 100%, and 1 of 300 reads 1%, not 0%.

---

## One gemeente in detail

Choose a gemeente on the map, in the table or with the search field. The side panel shows the chosen value, followed by the full profile of the activity: its legal traceability, and the four other dimensions for *Conclusie* and *Indieningsvereisten* separately.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: Ommen selected on the map, with the side panel showing 15/30, 50% semantisch for Besluitnaamgeving in the Conclusie, the activity's URN, 16/16 regels met artikeltekst, a card each for Conclusie and Indieningsvereisten with their four dimensions, the button Openen in Linked Data Explorer, and the key to the three naming colours](../../assets/screenshots/linked-data-explorer-dso-map-panel.png)
  <figcaption>Ommen — half of its Conclusie's decisions have a readable name, while every decision in its Indieningsvereisten has one</figcaption>
</figure>

In the bars for decision and input names, green is a readable name, yellow an opaque name that the question text explains, and red an opaque name that nothing explains.

**Openen in Linked Data Explorer** opens the same activity, on the same date, in the DSO Explorer's Quality Profile tab. There you find the evidence behind each count: every name, its question text and the article it comes from. See [Opening the Explorer from a link](dso-integration.md#opening-the-explorer-from-a-link).

---

## Sharing a view

The pickers, the chosen gemeente and the view are in the address, so you can share exactly what you see:

```
https://dso.open-regels.nl/?activiteit=…&regelset=conclusie&dimensie=decisionNaming&gemeente=gm0175&weergave=tabel
```

---

## Where the data come from

The data come from the production environment of the DSO, and are collected once a night by the Linked Data Explorer's backend. Nothing is requested from the DSO while somebody looks at the map. The top of the page gives the date of the data and the build of the site; the bottom names the source of the boundaries, CBS/PDOK.

The words *nachtelijke run* next to the date are fixed: they also appear when the run was started by hand.

[acc.dso.open-regels.nl](https://acc.dso.open-regels.nl) is the acceptance version. It also shows production data from the DSO, but it has no nightly run, so its data can be older.

---

## Related documentation

- [DSO Integration](dso-integration.md) — the dossier and the quality profile behind the map
- [DSO Explorer user guide](../user-guide/dso-explorer.md) — reading one activity's quality profile
- [DSO Quality Map — implementation](../developer/dso-quality-map.md) — the nightly run, the public API, settings and deployment
