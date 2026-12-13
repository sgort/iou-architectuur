---
component: Linked Data Explorer
---

# DSO Quality Map — Implementation

The [DSO quality map](../features/dso-quality-map.md) has two parts: a batch in the backend that collects quality profiles from the DSO and stores them in PostgreSQL, and a static site, `packages/dso-map-site`, that reads them through a public API. This page covers both. In the repository, `docs/dso-map.md` and the site's `README.md` are the working notes it is based on.

```
DSO (production)                     LDE backend                          Browser
RTR · Uitvoeren Gegevens · Ozon ──►  nightly batch ──► PostgreSQL ──►  /v1/dso/map/public ──►  dso.open-regels.nl
                                     (once a night)                        (reads only)
```

---

## Where things are

| Part | Location |
|---|---|
| Activities on the map | `packages/backend/config/dso-map-activities.json`, changed by pull request |
| Gemeenten and their OINs | `packages/backend/config/dso-authorities.json` |
| The batch | `services/dsoMap.service.ts`, with its SQL in `services/dsoMap.store.ts` |
| The clock | `services/dsoMap.timer.ts` |
| Pace and refusals | `utils/dsoPace.ts` |
| The state of a map cell | `services/mapCell.service.ts` |
| Public reads | `routes/dsoMap.public.routes.ts`, `services/dsoMap.public.service.ts` |
| Starting and following a run | `routes/dsoMap.routes.ts` |
| The site | `packages/dso-map-site` |
| Daily check and manual start | `.github/workflows/dso-map-nightly.yml` |

The batch calls the same `buildDossier` and `profileDossier` as the Quality Profile tab, so the map and the DSO Explorer measure the same thing. `dso-authorities.json` is a copy of the frontend's list, because the deployed backend contains `packages/backend` only. `npm run authorities:generate` writes both, and a test fails when they differ.

---

## The nightly run

**Matching.** An activity has a different URN in every gemeente, so it is matched on its name: diacritics removed, lower case, white space collapsed.

| Outcome per gemeente | When |
|---|---|
| `done` | Exactly one activity has the name, and its profile is stored |
| `not_published` | No activity has the name |
| `ambiguous` | Two or more have it; each profile is stored |
| `failed` | The list or the activity could not be read, or the list was cut off at 2,000 activities, because a name cannot be proven absent from a partial list |

**The backend starts it itself** (v2026.12.1). `DSO_MAP_NIGHTLY_UTC` holds the time, and the backend looks every minute whether the run is due. Until three hours after that time it still starts a run that has not happened, and resumes one that a restart cut short. A run that failed is not repeated before the next night, since the DSO may have refused it. GitHub does not start the run, because its scheduled workflows start late: the repository's daily audit started a median of 6.6 hours late over 70 runs. That would put the run in office hours.

**App Service must keep the app awake**, so *Always On* has to be on for the production app. On 4 December 2026 both settings were in place on production, with the time `01:17`. The timer runs: on 8 December 2026 the public API gave data of that same date, with 339 gemeenten `done` and 3 `not_published`.

**One run at a time.** A PostgreSQL advisory lock guards it. A run works through its pending items, two gemeenten at the same time by default. A full run on acceptance takes about 13 minutes, according to the script that starts one.

**Failures are repeated once.** A call to the DSO that gets a server error or no answer is made again after five seconds. When a step of a dossier still fails, only the dimensions that depend on it become *incomplete*. A gemeente that fails altogether keeps its last successful result, marked with the date. Calls made for users are not repeated.

### Staying within the DSO's limits

The DSO publishes limits per API: 14 calls per second for the RTR, 42 for Uitvoeren Gegevens and 200 for Omgevingsdocumenten Presenteren. Its [fair use policy](https://developer.omgevingswet.overheid.nl/services/fair-use-policy/) allows it to withdraw a key that overloads it, and the batch shares its key with the rest of the Linked Data Explorer. Therefore:

- a run starts at most `DSO_MAP_MAX_PER_SECOND` calls per second, to all the DSO APIs together;
- on a `429` the whole run pauses for a minute, or longer when `Retry-After` says so, and then makes the call again;
- at the fourth refusal, or when it would have to wait more than three minutes, the run ends as `failed` and is not resumed. The site keeps showing the last completed run.

Calls the Linked Data Explorer makes for its users are not paced.

### Acceptance has no nightly run

Acceptance reads the DSO's production environment too, so a nightly run there would double the calls. Leave `DSO_MAP_NIGHTLY_UTC` empty. To update [acc.dso.open-regels.nl](https://acc.dso.open-regels.nl), run:

```bash
bash scripts/dso-map-run-acc.sh                  # all gemeenten
bash scripts/dso-map-run-acc.sh gm0995 gm0361    # only these
```

It asks for the secret of the Keycloak client `lde-batch` on acceptance, and refuses to run against any other environment. Do not start it while production's run is going.

### The daily check

`dso-map-nightly.yml` reads the public map once a day, at 04:47 UTC, and fails when last night's run stored no new data, or when every gemeente failed. It does so only when the repository variable `DSO_MAP_NIGHTLY_ENABLED` is `true`, which it was on 8 December 2026. The cron time has to stay behind the three-hour window, so a change of `DSO_MAP_NIGHTLY_UTC` needs a change here too.

The same workflow can be started by hand, for all gemeenten or for a list of activities and gemeente codes.

---

## The API

| Route | Access | Returns |
|---|---|---|
| `GET /v1/dso/map/public/activities` | open | The activities on the map, the date of their data, and the number of gemeenten per outcome |
| `GET /v1/dso/map/public/activities/{key}` | open | Every gemeente, with the state and value of each dimension |
| `GET /v1/dso/map/public/activities/{key}/authorities/{code}` | open | One gemeente with the full profile of each activity found |
| `POST /v1/dso/map/runs` | `lde-batch` | Starts or resumes a run: `202` with its id, or `409 RUN_ACTIVE` |
| `GET /v1/dso/map/runs/{id}` | `lde-batch` | The status and counts of a run |

The public routes answer any origin, for `GET` and `OPTIONS`, like the other [public mounts](backend.md#security). They carry an `ETag` and `Cache-Control: public, max-age=300`, and reading them never calls the DSO. They contain names and quality figures derived from what the DSO already publishes, and no personal data. The reason a gemeente failed is not published.

`{key}` is the normalised activity name:

```bash
curl -s "https://backend.linkeddata.open-regels.nl/v1/dso/map/public/activities/boom%20kappen%20of%20houtopstand%20vellen" \
  | jq '.data.authorities[] | select(.code == "gm0175")'
```

Request and response shapes are in the [API Specification](../reference/api-specification.md).

**The state of a cell comes from the backend.** `mapCell.service.ts` decides whether a cell is `scored`, `not_published`, `ambiguous`, `failed`, `incomplete`, `absent` or `none`. The site displays that and calculates nothing. It adds one state of its own, `unknown`, for a gemeente that no run has covered.

---

## Database

`migrate()` creates three tables and a view in the Linked Data Explorer's database. Runs and results are only added; the status of an item is the only thing that changes while its run is going.

| Object | Holds |
|---|---|
| `dso_map_run` | One row per run: its date, the activities it used, how it was started, its status and its counts |
| `dso_map_item` | One row per run, gemeente and activity: the outcome, the number of matches and the error |
| `dso_map_result` | One row per activity found: its URN, rule sets, quality profile and failed steps |
| `dso_map_latest` (view) | Per gemeente and activity, the outcome of the latest completed run and, when that failed, the last run that succeeded |

The unit tests mock the database. After changing the view or a query, run `npm run test:dso-map-smoke` in `packages/backend` against a scratch database.

To see why gemeenten failed or are incomplete:

```sql
SELECT authority_code, match_count, error FROM dso_map_item
WHERE run_id = '<run id>' AND status = 'failed';

SELECT f->>'step' AS step, count(*) FROM dso_map_result, jsonb_array_elements(failures) f
WHERE run_id = '<run id>' GROUP BY 1 ORDER BY 2 DESC;
```

---

## Settings

On the backend App Service, all optional:

| Setting | Default | Meaning |
|---|---|---|
| `DSO_MAP_NIGHTLY_UTC` | empty | Time of the nightly run, `HH:MM` in UTC. Empty is off. `01:17` on production. A value that is not a time is logged as an error, and no run starts |
| `DSO_MAP_CONCURRENCY` | `2` | Gemeenten worked on at the same time |
| `DSO_MAP_MAX_PER_SECOND` | `5` | Calls per second, to all DSO APIs together |
| `DSO_MAP_ROLE` | `lde-batch` | Realm role that may start a run |
| `DSO_MAP_CLIENTS` | `lde-batch` | Keycloak clients whose tokens are accepted for it |
| `DSO_API_KEY_PROD` | — | The key the DSO Explorer already uses for production |

In the GitHub repository: the secret `DSO_MAP_CLIENT_SECRET`, and the variables `DSO_MAP_NIGHTLY_ENABLED` and, only when the client has another name, `DSO_MAP_CLIENT_ID`.

**To stop the nightly run**, remove `DSO_MAP_NIGHTLY_UTC` and restart the app. That also stops a run that is going.

### The Keycloak client

Starting a run needs a token of the confidential client `lde-batch` in the realm `ronl`, with the realm role `lde-batch` on its service account. It can only use the client credentials grant. The two roles do not overlap: a person's `lde-author` token does not start runs, and the batch's token opens none of the [author routes](backend.md#sign-in).

---

## The site

Plain TypeScript, [OpenLayers](https://openlayers.org/) 10.11 and Tailwind, built with Vite. It has no framework and no background map: the gemeente boundaries are a GeoJSON file that the site serves itself.

| File | What it does |
|---|---|
| `src/app.ts` | The page: loading, state, redrawing |
| `src/model.ts` | Dimensions, states, texts, the colour scale, sorting and searching |
| `src/urlState.ts` | The pickers and the selection in the query string |
| `src/map.ts`, `src/mapStyle.ts` | The map, and how it looks |
| `src/legend.ts`, `src/table.ts`, `src/panel.ts` | The other parts of the page |
| `public/staticwebapp.config.json` | The response headers |

**The Content-Security-Policy is enforced**, unlike the frontend's, which only reports. It starts from `default-src 'none'`, takes scripts and styles from the site itself only, allows connections to the two Linked Data Explorer backends, and lets no other page frame the site. It allows no inline styles, so styles that depend on data are set through `element.style`.

**Which backend it reads depends on the host name**, as in the public ROPA site:

| Served on | Backend | Links to |
|---|---|---|
| `localhost` or `127.0.0.1` | `http://localhost:3001` | `http://localhost:3000` |
| a host starting with `acc.` | `https://acc.backend.linkeddata.open-regels.nl` | `https://acc.linkeddata.open-regels.nl` |
| anything else | `https://backend.linkeddata.open-regels.nl` | `https://linkeddata.open-regels.nl` |

A pull request preview has an `azurestaticapps.net` host, so it reads production.

**The build line** at the top gives the host, the release from the root `package.json`, the commit and the run number, or *local build*. The package itself stays at version `0.0.0` and is never bumped: `vite.config.ts` reads the version from the root `package.json`, so the line shows the LDE release. Both of the site's deploy workflows include the root `package.json` in their path filters, so the release commit redeploys it on ACC and the promotion in production, and the line moves to the new release with them.

**The social card** is chosen at build time with `DSO_SITE_ENV` (`prod` or `acc`), because crawlers run no JavaScript. Acceptance and every pull request preview into `acc` are `noindex`.

### Running it locally

With the backend on port 3001:

```bash
npm run dev --workspace=packages/dso-map-site    # http://localhost:5501
npm test --workspace=packages/dso-map-site
```

A local database holds no results until a run has filled it.

### Every January

Municipal mergers take effect on 1 January. Once CBS has published the boundaries of the new year:

1. `npm run authorities:generate`
2. `npm run boundaries:generate -- <year>`, which stops when the gemeenten and the boundaries do not match
3. set `BOUNDARY_YEAR` in `src/main.ts`, and remove the previous year's file.

A gemeente that merged keeps its results. It no longer has a boundary, so it appears in the table only.

---

## Deployment

| Tier | Workflow | Address |
|---|---|---|
| Acceptance | `azure-dso-map-site-acc.yml`, on a push to `acc` | `https://acc.dso.open-regels.nl` |
| Production | `azure-dso-map-site-prod.yml`, called by `promote-to-production.yml` after the backend | `https://dso.open-regels.nl` |

Both lint, check the formatting, typecheck, test and build on the runner, and upload `dist`. Each needs its own Azure Static Web App, with its token in `AZURE_STATIC_WEB_APPS_API_TOKEN_DSO_MAP_ACC` or `…_PROD`. Without the token a workflow still builds and tests, warns, and deploys nothing. The backend package must contain the two files from `config/`; the backend does not start without them, so the workflow fails when one is missing.

See [Deployment](deployment.md) for the workflows around it, and [Testing](testing.md) for the suites.

---

## Related documentation

- [DSO Quality Map](../features/dso-quality-map.md) — what the map shows and how to read it
- [DSO Integration](../features/dso-integration.md#activity-dossier-and-quality-profile) — the dossier and the quality profile
- [Backend Architecture](backend.md) — the public mounts and the sign-in
