---
component: RONL Business API
---

# Shared Package

`packages/shared` (`@ronl/shared`) carries the TypeScript types and constant data shared across the workspace, and since v2026.10.3 the shared stylesheets — and, deliberately, no logic at all. It has no runtime dependencies and must be built before a consuming package can be built or type-checked.

It is consumed by the backend, the frontend and the PA-demo. The demo's TypeScript imports are **type-only** and erased before the bundler sees them, but since v2026.11.0 it also imports `@ronl/shared/styles/v2-chrome.css` (`packages/pa-demo/src/App.tsx`), so a change to the shared stylesheets does alter its build. `packages/shared/**` is in the demo's CI path filter either way.

!!! note "This is not the only workspace package"
    [`@ronl/pa-cockpit`](pa-cockpit-package.md) is the other one: the Public Affairs cockpit, imported by both the caseworker frontend and the public demo. Unlike `shared` it ships React components and carries a host contract.

---

## Build

```bash
npm run build --workspace=@ronl/shared
```

Output is written to `packages/shared/dist/`. Both `@ronl/backend` and `@ronl/frontend` reference `@ronl/shared: "*"` in their `package.json`, resolving to the `dist/index.js` and `dist/index.d.ts` files.

---

## Contents

The shared package exports the TypeScript types used across the system, plus constant data such as the RIP and Awb phase definitions and the citizen-service registry. Key exports include:

**`ApiResponse<T>`** — standard response envelope used by the backend endpoints:
```typescript
interface ApiResponse<T = unknown> {
  success: boolean;
  data?: T;
  error?: ApiError; // { code: string; message: string; details?: string; instance?: string }
}
```

**`OrganisationType`** — the one tenant type the package holds, because it is a claim on the user's token that both sides read:
```typescript
type OrganisationType = 'municipality' | 'province' | 'national' | 'commercial';
```

A tenant's configuration is not shared. The frontend reads `tenants.json` with its own `TenantConfig` in `services/tenant.ts` (landing-page boards, logo, link preview, theme, landing copy) — see [Municipality Themes](../reference/municipality-themes.md#tenantconfig-schema). The package carried an older copy of that type, with `TenantTheme`, `TenantContact` and `TenantRegistry`, until v2026.11.4 removed it: nothing imported it, and it had fallen behind the frontend's. There is no per-tenant `features` list either: which citizen services a tenant offers follows from `CITIZEN_SERVICES` (below) and from what is deployed under the tenant.

**`KeycloakUser`** — the decoded Keycloak token claims, and **`AuthenticatedUser`** — the normalised caller the backend attaches to `req.user`:
```typescript
interface KeycloakUser {
  sub: string;
  name?: string;
  email?: string;
  municipality: string;
  organisation_type: OrganisationType;
  loa: AssuranceLevel;
  roles: string[];
  mandate?: MandateInfo;
  preferred_username?: string;
  bsn?: string;
  employeeId?: string;
}

interface AuthenticatedUser {
  userId: string;
  tenantId: string;
  organisationType: OrganisationType;
  roles: string[];
  assuranceLevel: AssuranceLevel;
  mandate?: MandateInfo;
  displayName?: string;
  preferredUsername?: string;
  employeeId?: string;
  email?: string;
  givenName?: string;
  familyName?: string;
  bsn?: string;
}
```

**`CITIZEN_SERVICES`** — the registry of services a citizen can apply for on the dashboard, one entry per service: its id, the process it starts, and its scope.
```typescript
export const CITIZEN_SERVICES = [
  { id: 'zorgtoeslag', processKey: 'AwbZorgtoeslagProcess', scope: 'cross-tenant' },
  { id: 'vergunningen', processKey: 'AwbShellProcess', scope: 'own-tenant' },
  { id: 'subsidies', processKey: 'ThuisbatterijSubsidieAanvraagProcess', scope: 'own-tenant' },
  { id: 'heusdenpas', processKey: 'HeusdenpasAanvraagProcess', scope: 'own-tenant' },
] as const;
```

An `own-tenant` service is offered only when its process is deployed under the citizen's own tenant; a `cross-tenant` service is offered to every citizen when exactly one tenant deploys it, and that tenant handles the case (Zorgtoeslag at Dienst Toeslagen). The backend derives the dashboard's cards from it (`GET /v1/process/available`) and uses it to decide whether a citizen's start may land under another tenant than their own, and to refuse a citizen's start of anything it does not list; the frontend gives each id its label, icon and form (`pages/citizen/citizenServiceUi.ts`). `CitizenServiceId` and `CitizenServiceScope` are derived from the same constant.

### Stylesheets

`packages/shared/styles/` is imported by path (`@ronl/shared/styles/…`), not built:

| File | What it holds | Loaded by |
|---|---|---|
| `tokens.css` | One `:root` block of `--rba-*` design tokens: Flevoland's fixed brand colours, the themed brand chained to the tenant's `--color-primary`, neutrals, status colours by role, fill tokens and the RIP document chips (`--rba-doc-*`); under `:root[data-tenant="flevoland"]` they point at Flevoland IT's semantic tokens, apart from `--rba-idle` and the accent fill, which is pink | The frontend (`App.tsx`) and PA-Cockpit (`styles.css`), and so the PA-demo |
| `v2-chrome.css` | The dashboard chrome Caseworker V2 and PA-Cockpit share, as grouped rules on the tokens | The frontend and the PA-demo, first, in their `App.tsx` |
| `flevoland/` | Flevoland IT's `tokens.css` and its element styles (`base.css`, kept for the next step of the Flevoland look, [#405](https://github.com/open-regels/ronl-business-api/issues/405)) | Through `tokens.css` |

See [Frontend development — Styling guidelines](frontend-development.md#styling-guidelines) for the rules and the tests that hold them.

---

## Kept declarations-only

`@ronl/shared` holds types and constant data, and nothing that executes. That is a checked property rather than a habit: `npm run check-shared` enforces it from the [`audit` job](cicd.md#audit-the-required-check), on every pull request.

**Why it needs a check at all.** The per-file 80% branch floor is enforced in the five workspaces that have a test runner. This package is not one of them, so a function placed here is not under-tested — it is outside the measurement entirely, and nothing signals that: no run fails and no number moves. v2026.09.4 moved a branching label helper back out of this package for exactly that reason, found by hand rather than by any check.

**Why the TypeScript compiler API rather than a pattern over text.** A regex cannot tell `(x: string) => void` inside an interface — a `FunctionType`, which is precisely what this package is for — from the same syntax assigned to a `const`, which is an `ArrowFunction` and is not. It would also miss a function expression assigned to a const. The parser knows the difference, and a check with false positives gets disabled. Flagged: function declarations and expressions, arrow functions, class declarations, method implementations, and the branching statements — `if`, `switch`, a ternary, the four loop forms, and `try`/`catch`. Not flagged: `FunctionType` and `MethodSignature`, and every type-level construct.

**Why the `audit` job rather than a workspace suite.** `audit` carries no paths filter and is the required check, so every pull request reaches it. A suite that only ran when `packages/shared/**` changed would not catch the pull request that adds the first function to a package that filter does not yet watch. Giving this package its own test runner was the other option, and it is worse today: with no executable lines to measure, the runner would report a green check over an empty set — the same false comfort the coverage floor exists to remove.

A passing run reads:

```
check-shared-declarations: 13 file(s) in packages/shared/src/ — declarations and constant data only.
```

A failure names the file, the line, and where the logic should live instead. If the package ever genuinely needs runtime logic, the documented path is to give it a Vitest runner with the same per-file floor and delete the script — a deliberate change, not a workaround.

---

## Development workflow

When you modify a type in `packages/shared/src/`, both the backend and frontend need to pick up the change:

```bash
# Rebuild shared
npm run build --workspace=@ronl/shared

# tsx watch (backend) and Vite HMR (frontend) pick up the rebuilt types automatically
# If they don't, restart npm run dev
```

The pre-push Husky hook runs `npm run type-check` across all workspaces, which catches type mismatches between shared types and their consumers before the push reaches CI.
