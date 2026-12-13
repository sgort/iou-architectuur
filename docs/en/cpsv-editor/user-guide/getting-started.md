---
component: CPSV Editor
---

# Getting Started

---

## Prerequisites

**To use the web application:** a modern browser (Chrome, Firefox, Edge, or Safari). No installation required — the editor runs entirely in the browser at [cpsv-editor.open-regels.nl](https://cpsv-editor.open-regels.nl).

**To run the editor locally:**

- Node.js 24.22.3, the version pinned in the repository's `.nvmrc`
- npm

---

## Signing in

Signing in is optional. Everything except deploying and publishing works signed out: editing, importing, validating and downloading Turtle.

Click **Sign in** at the top right of the header and choose a route:

- **Flevoland-account** — straight to Flevoland's own sign-in.
- **Medewerker** — the employee password page.

The sign-in opens in a popup, so the service you are editing stays where it is. When it is done the popup closes, and the header shows your name and **Sign out**. If the browser blocks the popup, the whole page goes to the sign-in and comes back. A browser that has signed in once restores the session on the next visit without asking.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: The editor header with the Sign in menu open, offering Flevoland-account and Medewerker; the menu covers the right end of the toolbar, leaving Import TTL File and the CPRMV selector in view, above the Service tab of an imported service](../../assets/screenshots/cpsv-editor-sign-in.png)
  <figcaption>The Sign in menu in the header</figcaption>
</figure>

Deploying to Operaton and publishing to TriplyDB need the `lde-author` role, the same role the Linked Data Explorer uses. An account without it is shown as **View only**, with a note that can be dismissed; ask an administrator for the role. Where the backend offers test deploys, the note says that you can still test-deploy a DMN, to the tenant and for the time the backend names (`TestOnly`, removed after 48 hours), while deploying to Operaton and publishing stay locked; elsewhere it says only that they are locked. Signed out or view only, the **Publish** button is locked, and the DMN tab's **Deploy** is either locked or, on acceptance, a test deploy — see [The DMN Tab](dmn-tab.md#step-4-deploy-to-operaton).

---

## Local installation

```bash
git clone https://github.com/open-regels/ttl-editor.git
cd ttl-editor
npm ci
npm start
```

The application opens at `http://localhost:3000`.

To build a production bundle:

```bash
npm run build
```

The `dist/` directory contains the static files ready for deployment.

---

## Creating your first service definition

The typical workflow for a new service definition follows these steps:

1. **Fill in Service Details** — Enter the service identifier, official name, description, and sector. The identifier becomes the base for all RDF URIs in the output, so choose something stable and descriptive (e.g. `aow-leeftijdsbepaling`).

2. **Add Organisation** — Enter the competent authority. The geographic jurisdiction (`dct:spatial`) is mandatory.

3. **Link Legal Resource** — Enter the BWB ID of the governing legislation (e.g. `BWBR0002221`). The editor validates the format and constructs the ELI URI.

4. **Define Rules** *(optional)* — Add temporal rules that implement the legal resource.

5. **Add Parameters** *(optional)* — Add configurable constants used by the rules.

6. **Add Policy (CPRMV)** *(optional)* — Import or enter normative rules extracted from the legislation.

7. **Validate** — Click the **Validate** button to check for errors. Missing mandatory fields are highlighted.

8. **Download TTL** — Click **Download TTL** to export the compliant Turtle file.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: The editor in its initial empty state, signed out: Sign in above the toolbar, the CPRMV selector, the Service tab with empty fields down to Required services, Service Cost and Service Output, and at the bottom Validate, a locked Publish with the hint Sign in to publish, and Download TTL](../../assets/screenshots/cpsv-editor-empty-state.png)
  <figcaption>The editor in its initial empty state, signed out</figcaption>
</figure>

---

## Importing an existing file

If you have an existing `.ttl` file:

1. Click **Import TTL File** in the header.
2. Select the file.
3. All tabs populate automatically from the imported data.
4. Edit the fields as needed.
5. Download the updated Turtle.

---

## Clearing the editor

Click **Clear All** in the header to reset all fields. A confirmation dialog — **Clear All Fields?** — prevents accidental data loss; confirm with **Clear All Data**. It also empties the DMN tab, including a DMN file you loaded there.
