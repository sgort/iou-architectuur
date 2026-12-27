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

# Build Provenance

A release number says which version is meant; it does not say which build is running. Deploys are path-filtered and
can happen without a release, so two environments at the same version can run different code. Each CI build
therefore stamps the commit SHA and the Actions run number into what it ships, the running application reports them,
and the deploy waits until it does. Each release also commits a bill of materials (SBOM).

## How it works

```mermaid
flowchart LR
    C["commit on acc or main"] --> B["CI build stamps sha and run"]
    B --> FE["frontend bundle: VITE_BUILD_SHA, VITE_BUILD_RUN"]
    B --> BE["backend artifact: build-info.json"]
    B --> IMG["CPRMV image: BUILD_SHA, BUILD_RUN, BUILD_RELEASE"]
    B --> AIMG["application images: sha-commit and version tags"]
    AIMG --> ATT
    IMG --> ATT["provenance and SBOM attestations in GHCR"]
    FE --> LINE["build line in the app"]
    BE --> H["backend health: build"]
    IMG --> H2["CPRMV health: build, release, digest"]
    H --> WAIT["deploy waits for build.sha"]
    H2 --> WAIT
    LINE --> SITE["this site's page header"]
    H --> SITE
```

1. **Stamp.** The deploy workflows pass `github.sha` and `github.run_number` into the build: as `VITE_BUILD_SHA` and
   `VITE_BUILD_RUN` for a Vite frontend, as a `build-info.json` (`sha`, `run`, `runId`) written into the backend's
   deployment package, as Docker build arguments for the CPRMV image, and, in the Norm Editor, as the `build` of the GUI's
   `changelog.json`, written before the image is built.
2. **Report.** The frontends print a build line, `build <sha7> · #<run>`, in their changelog panel, footer or (Norm Editor)
   header. The
   backends and CPRMV return the build in their health response.
3. **Verify the deploy.** The backend deploy workflows of the Linked Data Explorer and the RONL Business API poll the
   health endpoint until `build.sha` equals the commit they deployed, and fail if it never does. CPRMV's `ci.yml`
   smoke-tests the image's `/health` against the commit before and after pushing, then waits for the VM to report it.
   The Norm Editor's rollout waits until each app's new revision, running the images tagged with that commit, is
   healthy and serving, then smoke-tests the site through its gateway.
4. **Record.** Every container image published to GHCR, CPRMV's and the applications', carries a signed
   build-provenance attestation and a BuildKit SBOM attestation.
   Every release commits a CycloneDX SBOM under `docs/sbom/`.
5. **Show here.** This site's page header for a component prints the build recorded for it.

A build line counts as tracked only when both values are present (CPSV Editor: when the SHA is present). Anything
else, such as a local development build, reads `local build`. A backend reads its `build-info.json` once, when the
process starts, so a process that is still serving after a new package is unpacked reports its own build, not the new
one.

## Per repository

| Component | Build line in the app | Health endpoint and its build field | Deploy waits for the SHA | Attestation | Release SBOM |
|---|---|---|---|---|---|
| CPSV Editor | changelog tab (`ChangelogTab.jsx`) | no backend | no | image `ttl-editor` in GHCR; the Azure bundle none | `docs/sbom/ttl-editor-<version>.cdx.json` |
| Linked Data Explorer | frontend changelog (`Changelog.tsx`); the DSO map site's header; the ROPA site has none | `/v1/health` → `build`: `sha`, `shortSha`, `run`, `isTracked`, `label` | yes, backend ACC and PROD (also waits for `shacl.complete`; ACC also until `e2eFixtures` reports the engine in step) | images `lde-backend`, `lde-frontend` in GHCR; the Azure packages none | `docs/sbom/linked-data-explorer-<version>.cdx.json` |
| RONL Business API | frontend changelog panel; public-site footer; the PA demo has none | `/v1/health` → `data.build`: `sha`, `run`, `runId`, or `null` when not recorded | yes, backend ACC and PROD | images `rba-backend`, `rba-frontend` in GHCR; the Azure packages none | `docs/sbom/ronl-business-api-<version>.cdx.json` |
| CPRMV | no frontend | `/health` → `version` (vocabulary), `release`, `environment`, `build.sha`, `build.run`, `image.digest` | yes, via `deploy-status.json` and `/health` | build provenance (`actions/attest-build-provenance`) and BuildKit SBOM, both stored with the image in GHCR | `docs/sbom/cprmv-api-<release>.cdx.json` |
| Norm Editor | header (`BuildLine.vue`): release, `build <sha7> · #<run>`, from `changelog.json` | `/health` on the backend, `rdf-api` and `nlp-api`: liveness only, no build | the rollout waits for the revisions of that commit to be healthy and serving (`scripts/roll-images.sh`) | none: five images in Azure Container Registry, tagged with the full SHA and labelled `org.opencontainers.image.revision` | `docs/sbom/<component>-<version>.cdx.json` for `gui`, `backend`, `rdf-api`, `nlp-api` |

The live health endpoints:

| Component | ACC | PROD |
|---|---|---|
| Linked Data Explorer | `https://acc.backend.linkeddata.open-regels.nl/v1/health` | `https://backend.linkeddata.open-regels.nl/v1/health` |
| RONL Business API | `https://acc.api.open-regels.nl/v1/health` | `https://api.open-regels.nl/v1/health` |
| CPRMV | `https://acc.cprmv.open-regels.nl/health` | `https://cprmv.open-regels.nl/health`, and `/deploy-status.json` |

On the verified date each of these reported the head of its branch, or the newest commit on it that touches the
backend: a commit outside the workflow's paths does not deploy.

In production, the Linked Data Explorer and the RONL Business API deploy every part of a promotion as jobs of one
`Promote to Production` run ([Branches & Promotion](branch-protection.md)), so the backend and the frontends report the
same run number. The Linked Data Explorer's backend writes `runId` into `build-info.json` but does not return it.

### CPRMV's image

The `publish` job of `ci.yml` builds `ghcr.io/open-regels/cprmv-api` with `BUILD_SHA`, `BUILD_RUN` and `BUILD_RELEASE`
(from `serve_api/RELEASE`), sets the OCI label `org.opencontainers.image.revision` to the SHA, and tags it
`sha-<commit>` and `acc` or `stable`; on `main` also `:<vocabulary>` and `:vYYYY.MM.N`. It pushes with `sbom: true`,
re-runs the `/health` smoke test against the pushed digest, and attests build provenance for that digest
(`push-to-registry: true`). The VM's reconciler pulls `sha-<commit>`, resolves it to a digest, and passes the digest to
the container as `CPRMV_IMAGE_DIGEST`, which `/health` returns. `deploy-status.json` reports the target and running
SHA, the running digest and the last attempt.

### The applications' images

`images.yml` in each application builds its images on every pull request into `acc` and `main`, smoke-tests them and
pushes nothing. On a push to `acc` or `main` it publishes them to `ghcr.io/open-regels`, for `linux/amd64`:

| Tag | Set by | Moves |
|---|---|---|
| `sha-<commit>` | every push | never |
| `acc`, `stable` | every push to `acc`; every push to `main` | to the newest |
| `<version>` | the first push to `main` with that version | never |

Each image is pushed with a BuildKit SBOM and a provenance attestation signed by
`actions/attest-build-provenance`, then pulled back by digest and tested again. `gh attestation verify
oci://ghcr.io/open-regels/<image>:<tag> --owner open-regels` checks that the workflow of that repository built it. The
images name no IOU address: each reads its settings when it starts. [Run IOU Yourself](../run-iou-yourself/index.md)
describes running them.

### Norm Editor

On every push to `acc`, `ci.yml` builds the five images, labels each `org.opencontainers.image.revision` with the
commit, tags it with the full SHA only, starts and probes it, and pushes it to Azure Container Registry before rolling
acceptance to it. Production builds nothing: `deploy-production.yml` rolls it to the images of the `acc` commit the
promotion merged (`scripts/promotion-sha.mjs` refuses anything else), so production's build line names that `acc`
commit, not the merge commit on `main`. A manual run with an earlier SHA is the rollback. The images carry no
attestation or BuildKit SBOM; the registry still holds older `latest` images that no workflow pushes or deploys.

## Release SBOMs

`sbom.yml` (`Release SBOM`) runs on a push to `main`, on demand, and on pull requests that touch the SBOM tooling or
`docs/sbom/`. There are no git tags or GitHub Releases except in the Norm Editor: elsewhere the commit on `main` is
the release.

| Step | What it checks |
|---|---|
| Release pull request (the one that changes this version's SBOM file) | the committed SBOM matches what the lockfile generates (`--check`), compared without `serialNumber`, `metadata.timestamp` and `metadata.tools` |
| Promotion (push to `main`) | the SBOM for the released version exists; drift is a warning (`--verify-release`) |
| Every run | generates the SBOM and uploads it as artifact `sbom-<sha>`, kept 90 days |

The committed file is the durable copy; the artifact is for a scanner to fetch without a checkout. The applications
generate it with `scripts/write-sbom.mjs` (production dependencies, from the lockfile); CPRMV with
`scripts/write-sbom.py` (the hash-locked `serve_api/requirements.txt`, via `cyclonedx-py`). CPRMV's Debian packages
are in the BuildKit SBOM attestation, not in the committed file. `/bump-release` writes the file: `npm run sbom`, then
`npm run sbom:check`, in the applications; `python scripts/write-sbom.py` in CPRMV.

The Norm Editor writes one SBOM per released component (`scripts/write-sbom.mjs` for `gui` and `backend`,
`scripts/write-sbom.py` for `rdf-api` and `nlp-api`) in its release pull request. Its `release-sbom` refuses a change
to a file already on `main`, requires an exact match for a file a pull request into `acc` changes, and on a pull
request into `main` and after the merge requires a file for every version, with drift as a warning; it does not run
on demand and is not a required check.

## This site's header

`docs/repo-versions.json` may record, per component, a `build` object: `sha`, `run` and `run_url`, the build that was
serving the recorded environment at the recorded commit. `hooks/repo_versions.py` loads the file at build time and
`overrides/partials/doc-meta.html` prints it in the header of a component page as `build <sha> · #<run>`, linked to
the run, beside the version (and, for CPRMV, the vocabulary version). A reader can compare it with the build line or
health response of the running application. The recorded value is set when the documentation is synced; the site
build does not query any endpoint.

Cross-cutting pages such as this one carry a `verified` stamp instead: the commit of each component the page was last
checked against, linked to the repository where that component's CI runs (GitHub, for all five), where
the deploy runs for that commit are listed.

## What it does not cover

- **What IOU's own Azure environments run is not attested.** The Static Web App bundles and App Service packages are
  built separately from the signed images; their build line and `build-info.json` are unsigned values set by the workflow.
- **Pull request builds stamp a synthetic SHA.** On a pull request `github.sha` is the merge commit GitHub creates,
  not a commit on the branch.
- **Not every surface has a build line**: the Linked Data Explorer's ROPA site and the RONL Business API's PA demo do
  not stamp one.
- **The CPSV Editor's deploy does not verify which build is serving.**
- **The Norm Editor's images are not attested**, and its health endpoints report no build: the header's build line
  is the only reading of what runs.
- **CPRMV's release tags move.** Every push to `main` tags the image `:<version>` and `:vYYYY.MM.N` again, from
  `pyproject.toml` and `serve_api/RELEASE`, so after a promotion without a release they name a build with more in it
  than the release; only `sha-<commit>` names one build.
- **The application SBOMs cover npm dependencies**, not the runtime or the hosting platform.

## Where it lives

| What | Where |
|---|---|
| Frontend build line | `src/utils/buildInfo.js` (CPSV Editor); `packages/frontend/src/utils/buildInfo.ts` (LDE, RBA); `packages/public-site/src/lib/buildInfo.ts` (RBA) |
| Backend build | `packages/backend/src/utils/buildInfo.ts` and `routes/health.routes.ts` (LDE); `packages/backend/src/utils/build-info.ts` and `routes/health.routes.ts` (RBA) |
| Stamping and the SHA wait | the `azure-*` deploy workflows: `VITE_BUILD_*` on the build step, "Prepare deployment package" writes `build-info.json` |
| CPRMV | `.github/workflows/ci.yml`, `serve_api/Dockerfile`, `serve_api/src/serve.py` (`/health`), `scripts/smoke-health.sh`, `deployment/vm/reconciler/reconcile.sh` |
| Application images | `.github/workflows/images.yml`, `scripts/image-tags.mjs`, the Dockerfiles |
| Norm Editor | `scripts/generate-changelog.mjs`, `gui/src/components/BuildLine.vue`, `.github/workflows/ci.yml`, `deploy-production.yml`, `scripts/roll-images.sh`, `scripts/promotion-sha.mjs`, `scripts/write-sbom.mjs`, `scripts/write-sbom.py` |
| SBOMs | `.github/workflows/sbom.yml`, `scripts/write-sbom.mjs` or `scripts/write-sbom.py`, `docs/sbom/` |
| This site | `docs/repo-versions.json`, `hooks/repo_versions.py`, `overrides/partials/doc-meta.html` |
