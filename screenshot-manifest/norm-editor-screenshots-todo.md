# Norm Editor — screenshots to capture

*A running record across syncs, newest first. Last reviewed for 2026.12.5 on
25 December 2026 — **nothing outstanding, and nothing requested**.*

Real screenshot files live in **`docs/assets/screenshots/`** (language-neutral,
served at the site root). Docs reference them as
`../../assets/screenshots/<file>` inside a `<figure markdown>` block.

---

## Sync 2026.09.15-2 → 2026.12.5 — no screenshots warranted

Reviewed on 25 December 2026 for 2026.12.04 and 2026.12.5.

**This gap warrants no screenshots.** The Norm Editor's pages embed none, so no existing
picture goes stale, and the gap changes almost nothing a picture would show: 2026.12.04 is a
restructuring behind the interface (one `rdf-api` in place of two conversion services, the
shared `contracts/`, a split backend, one HTTP client in the GUI), and most of 2026.12.5 is
the CI, deploy and supply-chain regime on GitHub. The two visible changes are small and
textual — the **build line** in the top bar (`<host> · v2026.12.5 · build 62c50c1 · #75`) and
the repository button that now reads **GitHub** — and the pages describe both in prose
([Getting started](../docs/en/norm-editor/user-guide/getting-started.md),
[Frontend](../docs/en/norm-editor/developer/frontend.md#the-header)). That follows the 9 October
decision to keep the Norm Editor's documentation in prose. The new messages (the TriplyDB time
limit, the save confirmation) are quoted as text on
[Saving and loading](../docs/en/norm-editor/user-guide/saving-and-loading.md).

The Norm Editor is not covered by the screenshot script, which serves the CPSV Editor and the
Linked Data Explorer only. If pictures are wanted later, the four views proposed on 9 October
remain the place to start, and a picture of the header would show the build line.

---

## Sync 2026.09.1 → 2026.09.15-2 — no screenshots, by decision

Reviewed on 9 October 2026 for 2026.09.12, .13, .15 and .15-2.

This gap is the first that would have justified screenshots: 2026.09.12 restyled the whole
editor, 2026.09.15-2 laid *Interpret sources* out as three panes under a status bar, and
*View interpretation* became a dependency network with a details panel. Four views were
proposed — Interpret sources with an act open, the annotation pop-up, View interpretation
with an act selected, and the *What's new* dialog — and **the user decided against
screenshots for this sync**. The pages describe those views in prose.

The proposal stands for a later run: if screenshots are wanted, those four are where to
start, and each page that would embed one is named above.

---

## Sync 2026.07.0 → 2026.09.1 — no screenshots requested

Reviewed on 7 September 2026 for the five-version gap covering 2026.07.1, .2, .3,
.4 and 2026.09.1.

**The Norm Editor's documentation embeds no screenshots at all**, and this sync
does not change that. The decision is recorded here rather than left silent, so a
later run can tell a deliberate choice from a forgotten step.

The one candidate was the **NLP model dropdown** added in 2026.09.1 — a genuine
new user-facing control, on the Act frame form. It is documented in prose on
[Using NLP suggestions](../docs/en/norm-editor/user-guide/using-nlp-suggestions.md)
and [NLP Assistance](../docs/en/norm-editor/features/nlp-assistance.md) instead,
for two reasons:

- **A single-field dropdown is fully describable in a sentence.** What matters is
  which models exist, that the choice is per request, and that an unknown key
  falls back to the default and says so in the response — none of which a picture
  conveys better than the text does.
- **Starting a screenshot practice for a component is a decision in its own
  right.** Every image added has to be recaptured when the UI moves, and this
  component has no existing set to keep consistent with. Worth doing deliberately
  rather than as a side effect of one dropdown.

**Nothing else in the gap has a visual surface.** 2026.07.1 is a filesystem-import
fix, .2 a pre-commit hook, .3 tests and CI, .4 Python packaging and pipeline steps.

**If a screenshot practice does start here**, the strongest first candidates are
the Act frame form as a whole (which the FLINT frame model pages describe at
length) and the source-annotation view — not this dropdown on its own.
