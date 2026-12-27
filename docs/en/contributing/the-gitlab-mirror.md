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

# The GitLab Mirror

Development, pull requests and CI for the three applications, CPRMV, the Norm Editor and this documentation site
live on GitHub. Each
also has a copy on `git.open-regels.nl` (GitLab), and nothing pushes that copy automatically: a person pushes it, by
hand, with a fast-forward from the GitHub branch. This page says which repositories have a mirror, which branches go
there and when.

## How it works

```mermaid
flowchart LR
    GH["GitHub origin/acc, origin/main"] --> CHK["npm run check-mirror"]
    CHK -->|"MATCH"| DONE["nothing to push"]
    CHK -->|"BEHIND or MISSING"| PUSH["git push gitlab origin/BRANCH:refs/heads/BRANCH"]
    CHK -->|"DIVERGED"| STOP["stop: do not force"]
    PUSH --> LS["git ls-remote gitlab"]
    PUSH -.->|"CPRMV main only"| PAGES["GitLab Pages publishes the ReSpec"]
```

1. **A release, or a merged pull request here.** The three applications and CPRMV reconcile their mirror at a release,
   as the last steps of `/bump-release`; the Norm Editor in step 6 of the release in its `README.md`. This documentation site has no releases; its mirror is pushed after each
   merged pull request, during housekeeping.
2. **Compare.** `npm run check-mirror` (`scripts/check-mirror.sh`) fetches `origin` and `gitlab` and reports each of
   `acc` and `main` as `MATCH`, `BEHIND by N`, `MISSING` or `DIVERGED`. For a branch that is behind or missing it prints
   the push command and exits non-zero. It never pushes.
3. **Push.** A person runs the printed command. It names the remote-tracking branch (`origin/acc`), so what goes to
   GitLab is what GitHub holds, not whatever the local branch happens to be.
4. **Diverged means stop.** If GitLab holds commits GitHub does not, the branch is not fast-forwardable. It is archived
   on GitLab under another name, never forced into line.
5. **Confirm** with `git ls-remote gitlab` that both heads match GitHub.

The `gitlab` remote exists only in each clone's `.git/config`; no tracked file names it. A CI runner has no such
remote and no credentials for it, so the check runs on the workstation that pushes. On a clone without a `gitlab`
remote, `check-mirror` says so and exits 0.

## Per repository

| Repository | GitLab project | Branches mirrored | Pushed when | How | Pipeline on GitLab |
|---|---|---|---|---|---|
| CPSV Editor | `showcases/ttl-editor` | `acc`, `main` | at a release | `/bump-release` ends with `npm run check-mirror` | none (no `.gitlab-ci.yml`) |
| Linked Data Explorer | `hosting/linked-data-explorer` | `acc`, `main` | at a release | `/bump-release` ends with `npm run check-mirror` | none |
| RONL Business API | `hosting/ronl-business-api` | `acc`, `main` | at a release | `/bump-release` ends with `npm run check-mirror` | none |
| CPRMV | `standards/cprmv` | `main` only; the GitLab project has no `acc` | every release | step 6 of `/bump-release` pushes `main` (fast-forward checked with `git merge-base --is-ancestor`) | `create-pages`: publishes the ReSpec |
| Norm Editor | `regels/editor` | `acc`, `main` and the release tag | at a release | step 6 of *Cutting a release* in `README.md`: `scripts/check-mirror.sh <release>`, then `git ls-remote gitlab` | none (no `.gitlab-ci.yml`) |
| This site (`iou-architectuur`) | `showcases/iou-architectuur` | `acc`, `main` | after each merged pull request | housekeeping: fast-forward push of `acc` and `main`, then `git ls-remote gitlab` | none |

Between releases the component mirrors lag GitHub; that is expected. At the verified heads every mirrored `main`
matched GitHub, and the `acc` mirrors of the CPSV Editor, the Linked Data Explorer and the Norm Editor were behind it.

`scripts/check-mirror.sh` is the same file in all three applications. The Norm Editor's is a port of it that also
compares a release tag, run directly as `scripts/check-mirror.sh <release>`.

### CPRMV: the mirror that publishes

CPRMV's GitLab project is where its ReSpec is served from. `.gitlab-ci.yml` holds one job, `create-pages`, which runs
only when `main` is pushed and publishes the prebuilt `html/public` directory to
`https://standaarden.open-regels.nl/standards/cprmv/`. Nothing else runs on GitLab. Pushing `main` there is therefore
a publication, and it is a fixed step of every CPRMV release: running `/bump-release` is the go-ahead for that push.
The command checks before pushing (`equal`, `behind`, or `DIVERGED`, which stops it), pushes
`origin/main:refs/heads/main`, confirms with `git ls-remote gitlab refs/heads/main`, and then asks for the Pages
pipeline of that commit to be confirmed in the GitLab UI. Outside a release, a push of CPRMV's `main` to GitLab still
publishes, so it is asked for first.

## What it does not cover

- **No gate runs on GitLab.** Rulesets, required checks and every CI control on these pages run on GitHub Actions. A
  mirror carries the same commits, not the same guarantees.
- **No automatic sync.** Nothing pushes the mirror and nothing alerts when it lags; `check-mirror` runs only when a
  person runs it.
- **The component mirrors are not current between releases.** CPRMV's GitLab project has no `acc` branch.
- **The commit links on this site point at GitHub**, where the deploy runs are, not at the mirror
  ([Build Provenance](build-provenance.md)).

## Where it lives

| What | Where |
|---|---|
| The check | `scripts/check-mirror.sh`, run as `npm run check-mirror` (CPSV Editor, Linked Data Explorer, RONL Business API); `scripts/check-mirror.sh <release>` in the Norm Editor |
| When it runs | the GitLab-mirror step near the end of `.claude/commands/bump-release.md` in each of those repositories; step 6 of *Cutting a release* in the Norm Editor's `README.md` |
| CPRMV push | step 6, "Push `main` to GitLab", in `cprmv/.claude/commands/bump-release.md` |
| CPRMV Pages job | `cprmv/.gitlab-ci.yml` |
| The remote | `git remote -v` in each clone (local configuration, not in the repository) |
