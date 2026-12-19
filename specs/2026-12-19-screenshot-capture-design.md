# Scripted screenshots: pilot with the CPSV Editor and the Linked Data Explorer

**Date:** 2026-12-19
**Status:** approved on 19 December 2026; built, first capture waits for the next `/iou-document-patch` run
**Scope:** this repository only. No component code changes.

## Problem

A component sync writes the screenshots it needs into `screenshot-manifest/`, and
someone takes them by hand later. That has three weak points:

- **Stale pictures are found by reasoning.** Nobody sees a changed screen unless the
  sync predicts it from the changelog.
- **The status drifts.** Three Linked Data Explorer rows for the DSO quality profile
  still read NEW, although their files have existed since 24 September.
- **Nothing ties a picture to a build.** The files do not say which release they show.

The documentation site for PA (`open-regels/docs`) takes its screenshots with a script
that replays a list of steps. This design brings that approach here, for ten pictures.

## Decisions already made

- The script may run as part of an `/iou-document-patch` run. Starting the skill is the
  approval for that, and for nothing wider: no other browser use, and no checking of UI
  changes with a browser.
- The pilot covers the CPSV Editor and the Linked Data Explorer.
- Pictures are 1440 × 900 at 1.5 times, so 2160 pixels wide.
- Pictures come from acceptance or production, depending on what is being documented:
  the script follows `environment` in `repo-versions.json`.

## The list

`docs/data/screenshots.json`, the same place and basic format as in `open-regels/docs`,
so that it can move along when this site migrates to Zensical (#129).

```json
{
  "Linked Data Explorer": {
    "site": {
      "prod": "https://linkeddata.open-regels.nl",
      "acc": "https://acc.linkeddata.open-regels.nl"
    },
    "allow_post": ["/v1/triplydb/query", "/v1/shacl/validate"],
    "build_steps": [["open", "/"], ["click", "Changelog"]],
    "shots": [
      {
        "file": "linked-data-explorer-sign-in-menu.png",
        "region": [940, 0, 500, 330],
        "build": "build 99aa4fa · #21",
        "steps": [
          ["open", "/"],
          ["click", "BPMN Modeler"],
          ["see", "Phases (RBA stepper)"],
          ["click", "Sign in"],
          ["see", "Flevoland-account"]
        ]
      }
    ]
  }
}
```

- **Names** match `repo-versions.json`, which says the environment and build to expect.
- **Steps** taken over from PA: `open`, `fill`, `choose`, `click`, `see`. The last step
  is always `see`, so that a half-loaded page is never photographed.
- **Steps added:**
  - `select` picks a value in a dropdown;
  - `upload` gives a file to a file field;
  - `node` selects an element on the BPMN canvas by its id.
- **Fields added per picture:** `region` (a CSS selector, `"page"` or
  `[x, y, width, height]`; the whole window by default)
  and `viewport` (1440 × 900 by default).
- **Uploads** name a file in the component's repository. The script reads it at the
  recorded commit with `git show`, so no example files are copied here.
- **Manual entries** have `"manual": "<reason>"` instead of steps, and an optional
  `"todo"` saying what the new picture must show. They replace the NEW and REPLACE rows
  for pictures that cannot be scripted.

## The script

`.claude/skills/iou-document-patch/scripts/screenshots.py`, adapted from
`open-regels/docs`:

```bash
python …/screenshots.py "Linked Data Explorer" --dry-run
python …/screenshots.py "Linked Data Explorer"
```

1. **Check the build first.** It opens the application's Changelog screen and compares
   the build line with `repo-versions.json`. Another build means no pictures at all.
   Both production sites matched the record on 19 December.
2. **Take each picture** in a fresh browser session, signed out.
3. **Block writes.** Every request other than GET, HEAD and OPTIONS is refused unless its
   path is in `allow_post`. That list is only for calls that read or validate, such as a
   SPARQL query or a SHACL validation.
4. **Write the pictures that worked** to `docs/assets/screenshots/` under their current
   names, with the build in the list, and report the others. PA's script writes nothing
   if one step fails. With more pictures, one changed button should not hold up the rest.

A `--check` option needs no browser. It reports pictures that are on a live page but not
in the list, listed but not on a page, missing, or taken from an older build than the
recorded one. Archived pages are left out. During the pilot it covers only the ten.

## The pilot pictures

| # | Picture | Why it is in the pilot |
|---|---|---|
| 1 | `cpsv-editor-empty-state` | The simplest case. The current file is a JPEG with a `.png` name |
| 2 | `cpsv-editor-sign-in` | An open menu |
| 3 | `cpsv-editor-service-tab` | Upload of a TTL file |
| 4 | `cpsv-editor-vendor-tab` | **Open REPLACE row**; vendor list from live data |
| 5 | `cpsv-editor-dmn-deploy-locked` | Upload of a DMN file; its caption is about production |
| 6 | `linked-data-explorer-sign-in-menu` | A cropped region |
| 7 | `linked-data-explorer-bpmn-modeler` | The BPMN canvas |
| 8 | `linked-data-explorer-bpmn-phase-marker-picker` | **Open REPLACE row**; a selected canvas element |
| 9 | `linked-data-explorer-form-editor-overview` | **Open REPLACE row**; bundled example form |
| 10 | `linked-data-explorer-shacl-validator-layers` | Upload and a validation call, so `allow_post` is tested |

All ten show a signed-out screen according to their captions and the source. The first
dry run has to confirm it. A picture that turns out to need a sign-in becomes a manual
entry, with that reason.

**Left out on purpose:**

- `cpsv-editor-cprmv-version-selector` and `cpsv-editor-vendor-dropdown` show an open
  browser dropdown. The browser draws that outside the page, so a screenshot misses it.
- Everything behind a sign-in, and everything that deploys, publishes or claims a task.

## What changes in the skill

- **Stage 2b:** during the pilot, changes to the ten pictures go into the list. All other
  pictures keep their manifest rows.
- **Stage 3:** run the script after `repo-versions.json` is updated, dry run first.
- **Stage 4:** look at every changed picture and check its caption and the text around it.
  A picture is committed only with the user's approval of that commit, as now.
- **Guardrails:** record the permission above, with its limits.

## Dependency

Playwright 1.65.3 in `requirements-dev.txt`, the version `open-regels/docs` assessed on
18 December. The site build installs only `requirements.txt`, so no pipeline gets it.
Chromium is a separate download, done once by hand.

## Tests

Against a small local page, as in `open-regels/docs`: a picture is taken and its build
recorded; another build stops the run; a missing text skips only that picture; a blocked
request never leaves the browser; a dry run writes nothing; `--check` finds each kind of
mismatch.

## When the pilot has succeeded

1. At least eight of the ten are taken by the script, including two of the three open rows.
2. A second run on the same build gives the same pictures, apart from live data.
3. No write request was needed outside `allow_post`.
4. The user finds the pictures at least as good as the current ones.
5. One later release of either component has been synced with it.

**If it succeeds**, the other live pictures of both components go into the list, scripted
or manual, and their two manifests are removed. The 73 and 25 live pictures are not
re-taken in one go. **If not**, the script and the list are removed and the manifests stay.

## Not in this design

- **Pictures that need a sign-in or write data.** They need a local stack with throwaway
  data. The Linked Data Explorer's compose stack can serve both components. The user
  starts it; the script never does.
- **The RONL Business API**, until it joins that stack (linked-data-explorer#473).
- **Running in a pipeline.**
