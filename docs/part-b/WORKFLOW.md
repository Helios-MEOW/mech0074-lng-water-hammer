# Part B: staged development and local execution

## Part B repository consolidation — 29 November 2026

The owner supplied the remaining team Stage 1–3 packages and authorised their addition to the respective branches. They are now retained as a combined snapshot alongside Stage 4. Use the [Part B index](../../part-b/README.md), [import/interface review](RECEIVED_STAGES_20261129.md) and [snapshot identities](../../part-b/snapshot.json) for current navigation. Part A is outside this coding repository's deliverable scope.

All 70 archive entries are accounted for. Original source/data bytes are preserved; two MATLAB text scripts and five CSV views were extracted for readability. The only executed new helper verifies file hashes. No MATLAB, ANSYS, numerical model, parameter sweep, regression suite or document build was run for the import. The complete Stage 2 native Workbench project is not present; the Stage 3 archive contains source only.

Existing Stage 4 source, load contracts, solver results and scientific limitations are unchanged. Receipt of the Stage 1 five-second hydraulic record does not produce a five-second structural result. Earlier current-action wording below is historical; the combined index and final Stage 4 handover take precedence for navigation. Main integration remains a separate action.


## Previous Stage 4 handover checkpoint — 29 November 2026

The owner requested consolidation of the code, execution order, expected outputs and interpretation on the Stage 4 branch. [HANDOVER.md](stage-4/HANDOVER.md) and [CODE_GUIDE.md](stage-4/CODE_GUIDE.md) are the current entry points. The completed one-second results are the presentation basis; the longer preferred-design run is not completed or scheduled. The prior presentation request separately authorised postprocessing and rendering of supplied animation data. This repository-finalisation increment performs static source/document checks only, not solver runs or numerical regression execution.

The dated checkpoints below preserve the development record. Their next-action instructions are superseded by the current handover. Teammates' code will be reviewed on the respective stage branches when supplied; this update neither merges main nor changes those branches.

## Historical working agreement — 23 November 2026

Develop the coursework in stages with the owner. Explain the engineering question, derivations, given values, modelling assumptions, verification evidence and limitations before advancing to the next implementation step.

The assistant prepares and reviews repository content. The owner executes all computations on their own computer. Do not run simulations, numerical scripts, tests, notebooks, parameter sweeps, solver jobs or document builds in assistant/cloud environments. Do not introduce GitHub Actions, Colab, Codespaces or remote execution as a substitute. GitHub is for source control and review. Repository reads, documentation edits and commits do not constitute simulation evidence.

On 27 November the owner explicitly chose the UCL Windows session accessed through Citrix for ANSYS execution. Owner-launched jobs in that session are authorised; they execute on UCL infrastructure rather than the Arch display client. This choice does not authorise assistant-hosted computations.

On 27 November the owner chose to supply remaining secondary files in ZIP archives at the end. Preserve complete run folders locally; request an individual missing file sooner only if it blocks a specific modelling decision. Missing secondary evidence remains explicitly unconfirmed and does not alone require a repeat solve or numerical check.

Older run records describe historical work only; they do not authorize new execution. The current local-only agreement supersedes older computing advice.

## Branches

| Stage | Working branch | Scope |
| --- | --- | --- |
| B1 — Pressure waves | [Helios-MEOW/b1-pressure-waves](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b1-pressure-waves) | Derivation, 100 m benchmark, verification, limitations, pressure interface |
| B2 — Cantilever verification | [Helios-MEOW/b2-cantilever-verification](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b2-cantilever-verification) | Fluid mass, element formulation, 4/10/20 m bending frequencies |
| B3 — Expansion-loop modes | [Helios-MEOW/b3-expansion-loop-modes](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b3-expansion-loop-modes) | Geometry, restraints, bend flexibility, modes and sensitivity |
| B4 — Coupled response | [Helios-MEOW/b4-coupled-response](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b4-coupled-response) | Load transfer, cooldown, transient response and modifications |

B1–B3 start from the main-branch scaffold plus this shared workflow. B4 retains its existing history and draft PR #2. A branch is a work area, not evidence that its stage is complete.

Read the canonical [AGENTS.md on main](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/blob/main/AGENTS.md) and this working agreement before edits. The root AGENTS.md remains identical to main. Do not merge into main without the owner's approval. This is a working rule; this document does not configure or certify GitHub branch-protection enforcement.

## Learning and implementation sequence

1. Formulate the question and define the quantities to be solved.
2. Derive the governing equations and predictions, with units and explicit assumptions.
3. Explain the numerical method and write a small, inspectable implementation.
4. Supply local commands and expected checks. The owner runs them.
5. Review the owner's logs and figures; record actual results separately from expectations.
6. Investigate a specific discrepancy or modelling limitation, then decide the next increment together.

Current owner action — 28 November: [M64, H800 and T250 numerical refinements](stage-4/refinement-run.md), each compared separately with B32. [The received B32 reference](../../results/selected/stage4/transient-b32-01/README.md) completes 2000 transient steps, passes the sampled nonzero force-table and final result-set guards, and exports its responses. Neither supplied main transcript has error/warning/fatal markers. Its full-record response remains a formal single-phase continuation, with response convergence still pending. [Z06](../../results/selected/stage4/transient-z06-pass/README.md) remains accepted within its three declared zero-surge screens. Reuse unchanged b4trans03 inputs; do not repeat B32 or Z06. Outstanding transient error files, startup banners, executed-copy and native identities remain secondary evidence for the later ZIP. No assistant-hosted numerical execution is authorised.

Earlier study preparation and component checkpoints: [the combined transient study](stage-4/transient-study-run.md). Its local preparation command consumes the completed [modal handoff](stage-4/modal-handoff-run.md), performs the pending shape matching and stages the response/sensitivity batch; no new numerical run is claimed complete. The owner reports all three combined cold-state numerical screens passing; [the checkpoint](../../results/selected/stage4/cold-01/README.md) records that summary and the directly reviewed PH32 files. Raw combined-state review remains qualified by received evidence. The owner requested a four-hour focused session and authorised an illustrative network; [the session plan](stage-4/four-hour-run-plan.md) retains all brief-required comparisons and sensitivities. The cold numerical pass is owner-reported; no unreceived detailed combined-state result or unexecuted transient is claimed accepted. The [four-case full-loop PIPE288 formulation check](stage-4/loop-pressure.md) is the completed preceding increment. Thermal, gravity and straight-pipe pressure evidence remains recorded separately. All 40 full-loop CSVs, the passing owner numerical report and all four completed solver transcripts are received. The declared static response screens are accepted with the documented zero-gravity warnings; run-specific release, executed/native identity and test-output coverage remain unconfirmed. Animations are deferred. Start with [the B4 reading guide](stage-4/README.md), then [the verification run guide](stage-4/verification.md) and its LaTeX specification. All [45 CSVs for the nine verification cases](../../results/selected/stage4/verification-02-partial/README.md) are available. [The comparative review](stage-4/thermal-verification-review.tex) documents the bar limits and selected linear/cubic loop responses. The received owner checker report passes all 308 case checks and 42 comparisons; its sole reported provenance failure was the shared macro absent from the transferred folder. The owner has since confirmed use of the supplied macro, whose retained source matches the expected hash. No further macro recovery or repeat thermal solve is required to continue baseline preparation. Raw solver/native identity review remains open. The optional PyMAPDL runner uses the same native case definitions on the owner-selected ANSYS host; that launch route remains unverified. An illustrative centred 100 m hydraulic placement is now authorised; actual team network confirmation and the operating/transient studies remain outstanding. No simulation, numerical checker, test, animation render or document build has been executed by the assistant for this increment.

The owner's completed folder is `/home/helios/Desktop/b4verify02` on Arch; the numerical checker and seven regression tests have been run by the owner. [The existing-run guide](stage-4/review-existing-run.md) provides the local checker steps without another solve. [The cold operating baseline specification](stage-4/cold-operating-baseline.tex) prepares the next load cases. The owner adopted a horizontal XY loop with gravity in negative Z on 27 November. [G32 and G64](stage-4/gravity-check.md) are completed owner-run weight/balance diagnostics, with gravity magnitude 9.81 m/s² stated as an assumption. Both sets of eight CSVs, both solver outputs and worker error files have been received. The supplied 2024 R1 logs show completed static steps and exports, with no error or warning markers found in those files. Reported force/moment screens pass; tracked sag changes from 20.07397 mm to 20.07620 mm. The received owner-local Python report passes all 1,397 G32 checks, 2,741 G64 checks and six paired quantities, with a largest relative change of 0.366618%. All 24 input hashes match the retained files. The scoped gravity response screen is accepted; retain the 192-element representation for continued baseline preparation and proceed to defining steady-pressure loading. The five regression-test outcomes remain unconfirmed. Processor-zero error files and native identity remain outside this received record. Pressure representation and the production mesh remain explicit decisions. An unrecorded original Git commit is kept unknown while the checker continues to enforce saved macro hashes and the case contract.

The independent B1 closure-profile work remains on [the B1 branch](https://github.com/Helios-MEOW/mech0074-lng-water-hammer/tree/Helios-MEOW/b1-pressure-waves). A proposed profile is not a completed hydraulic or coupled-response result.

## Dependencies

- B1 benchmark and B2 straight-cantilever verification can be developed independently.
- B3 planning can begin immediately; its structural formulation depends on B2 verification.
- B4 force derivations and interfaces can be prepared early. Actual response requires B1 pressure histories and the B3 geometry, restraints and structural model.
- The hydraulic length and bend stations for B4 come from the group's geometry. The 100 m B1 benchmark is not automatically the loop or network length.
- Update numerical interfaces through reviewed changes. Do not mix the histories, geometry or conclusions from unrelated example projects.

## Evidence and provenance

The coursework brief is the requirements source. The teammate Stage 1 MATLAB package is supplied work to inspect and attribute; it is not a new run by this project. The separate MECH0074_PartB_project.zip was inspected as a reference only and is excluded from implementation and results.

Keep given values, adopted assumptions, derived predictions, imported evidence and newly executed results distinct. Maintain scientific prose in LaTeX, and keep learning prompts, execution instructions and progress commentary in Markdown.

Store local jobs and large outputs under runs/. Record the input snapshot, commit, command, installed versions, outputs and limitations before selecting small results for Git. Do not label a check as passed until the owner's corresponding execution evidence has been inspected.
