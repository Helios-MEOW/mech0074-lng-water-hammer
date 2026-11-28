# Branch guide

Snapshot: 28 November 2026. A branch is a work area, not a completion certificate.

| Branch | Purpose | Relationship / review route |
| --- | --- | --- |
| `main` | Shared foundation and canonical AGENTS.md | Owner-approved integration; observed head `21ee91b` |
| `setup/multisystem-assessor-foundation` | Earlier setup work | Retained history; not current Stage 4 source |
| `Helios-MEOW/b1-pressure-waves` | Pressure-wave formulation and closure profiles | Separate B1 development; does not automatically update B4 |
| `Helios-MEOW/b2-cantilever-verification` | Cantilever verification work area | Shares foundation `f2250a9` with B3; branch existence does not establish implementation |
| `Helios-MEOW/b3-expansion-loop-modes` | Loop modal work area | Prepared branch; owner-supplied modal evidence is separately retained in B4 |
| `Helios-MEOW/b4-coupled-response` | Current cold/transient implementation and evidence | [Draft PR #2](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/pull/2) targets main; checkpoint `0566e30` |
| `Helios-MEOW/data-visualisation` | Notebook, visualisation interfaces and publication documentation | Created from B4 `0566e30afb3ac1de9e6ce6d122957ff11596bf79`; review against B4 first |

[Browse branches](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/branches).

## Integration order

Current macros and CSV evidence are on B4, not yet main. The visualisation branch therefore starts from B4. Intended order: visualisation → B4 → main, with owner review. Until B4 is integrated, a direct visualisation-to-main comparison includes B4's existing changes; the new draft PR targets B4 to isolate this increment.

Branches do not synchronise automatically. Fetch and inspect differences before deliberately incorporating later B4 changes. Preserve uncommitted work; do not force-push or rewrite shared history.

## Local checkout

From an existing clone:

```bash
git status --short
git fetch origin
git switch --track origin/Helios-MEOW/data-visualisation
```

If it already exists locally, use `git switch Helios-MEOW/data-visualisation`. A new user first clones the repository using their normal GitHub authentication. Never embed credentials in source or notebooks.

Use personal task branches for separate contributions. Commit focused changes and open a draft PR against the branch whose source you changed. Describe model consequences, evidence and limitations. No automatic merge or direct main update is authorised.

## Canonical instructions and approval

Read [main/AGENTS.md](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/blob/main/AGENTS.md) at the start of work. Keep its root copy unchanged unless the owner requests an instruction update. Git does not dynamically share a file between branches: record the canonical revision and reconcile future changes explicitly.

On 28 November GitHub reported every existing branch as `protected: false`. The ruleset endpoint returned HTTP 403 with an upgrade/public-repository requirement. **Owner approval is presently a workflow rule, not enforced branch protection.** Do not change visibility to obtain protection, since that discloses repository contents. If protection becomes available, configure PR review, owner/CODEOWNER review where supported and direct-update restrictions, then verify them separately. This guide configures no rules.

## Handoffs

State the source revision, input hashes, solver/version, run identity, status and missing evidence. Keep raw outputs immutable. Plotting changes must declare conversions, pressure conventions and time/baseline references; they must not silently regenerate loads or upgrade provisional results to accepted.
