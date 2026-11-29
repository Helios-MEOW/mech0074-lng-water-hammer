# Branch guide and teammate integration

Snapshot: 29 November 2026. A branch is a work area, not a completion certificate.

| Branch | Role at this handover | Handoff expected |
| --- | --- | --- |
| `main` | Shared foundation, observed head `21ee91b`; unchanged by finalisation | Reviewed integration only |
| `Helios-MEOW/b1-pressure-waves` | Teammate pressure-wave work | Source, input parameters, geometry/stations, time in s, declared absolute/gauge/incremental pressure in Pa, validation and run identity |
| `Helios-MEOW/b2-cantilever-verification` | Cantilever verification work area | Element/fluid-mass conventions, analytical frequency comparison, mesh checks and solver exports |
| `Helios-MEOW/b3-expansion-loop-modes` | Loop modal work area | Geometry/restraints, coordinates, signed eigenvectors, normalization, frequencies and mode tracking |
| `Helios-MEOW/b4-coupled-response` | Consolidated Stage 4 source, reviews, plotting, animation and final handover | [Start here](part-b/stage-4/HANDOVER.md); [draft PR #2](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/pull/2) remains the main integration route |
| `Helios-MEOW/b4-run-evidence` | Separate raw received evidence | Pinned snapshot `a095c4264eee5e1af3639da7507e2cee14b89d54`; do not overwrite raw inputs |
| `Helios-MEOW/data-visualisation` | Retained development history | Code/docs through `dfa9558eac439ff217edcfe3df1ad992bf4a1bd3` incorporated into B4; use B4 for current reproduction |
| `Helios-MEOW/b4-modal-acceleration` | Experimental acceleration work | Not the full-direct-transient source of the reported results; no speed-up/accuracy claim adopted |
| `setup/multisystem-assessor-foundation` | Earlier setup history | Retained, not current Stage 4 implementation |

[Browse branches](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/branches).

## What finalisation incorporates

The B4 review base is `4a954dec7d1a8c6cd6f536c630161d0ae7cce7a6`. Plotting, native animation, thermal and focused-timestep reviews come from the visualisation snapshot above. Current B4 evidence dispositions are preserved. Overlapping entry-point documents are reconciled around the completed one-second study. Optional T125 material is retained and explicitly labelled unexecuted. The compact presentation renderer, recording script and final handover are added on B4.

This is a focused consolidation into B4, not a main merge, branch deletion or history rewrite. The retained source branches may diverge later; they do not synchronise automatically. Resolve future differences deliberately.

## Add teammates' code when supplied

1. Identify stage, author, source archive/revision, licence/attribution where relevant and whether the files are source, inputs or generated results.
2. Inspect the relevant branch and its existing files before choosing paths. Preserve unrelated work and original reference files.
3. Add code and its stage-specific README explaining purpose, dependencies, order, inputs, outputs, units and interpretation. Record actual test/solver evidence separately from expected behaviour.
4. Check shared interfaces: pressure convention and travel times; coordinate frame and stations; fluid-mass treatment; signed modal normalization; steady versus incremental loads; output units.
5. Review differences against the frozen B4 assumptions before integrating. A teammate's new waveform or modal basis must not silently replace inputs behind the current figures. Any revised calculation receives a new input snapshot and run identity.
6. Commit to the appropriate stage branch. Describe validation and missing evidence in the handoff before any shared integration.

No placeholder teammate implementation is added. The current B1/B2/B3 branches remain unchanged pending the supplied code.

## Local checkout

```bash
git status --short
git fetch origin
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
```

If no local tracking branch exists, use `git switch --track origin/Helios-MEOW/b4-coupled-response`. A new user clones through normal GitHub authentication; credentials never belong in source or notebooks. Keep raw evidence in the separate pinned worktree described in the handover.

## Canonical instructions and integration

Read [main/AGENTS.md](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/blob/main/AGENTS.md). Its root copy is unchanged. Canonical source was read during this finalisation at main `21ee91b`; Git does not dynamically share instruction files between branches.

The branch list observed on 29 November reported `protected: false`. Owner review remains the working integration rule; this document configures no branch protection. The owner has authorised this B4 finalisation. Main integration is a separate action.

Every scientific handoff should state source revision, input identities, actual software/solver version, run status, output meaning and limitations. Plotting or documentation changes do not upgrade numerical/physical acceptance.
