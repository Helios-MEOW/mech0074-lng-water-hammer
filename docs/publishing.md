# Publication and packaging

This prepares a readable release; it does not publish one. The repository is private and has no assigned open-source licence. No visibility change, release tag, main merge or public deployment is part of this increment.

## Reader-facing contents

The README states the question, current status and active implementation. The [branch guide](BRANCHES.md) distinguishes work areas from accepted evidence. The [walkthrough](../notebooks/stage4_model_walkthrough.ipynb) connects equations to source; scientific derivations remain in the Stage 4 LaTeX files.

Before selecting a release revision, review the required comparisons and update evidence status accurately. Retain interrupted/failed attempts as history while directing readers to the current scoped acceptance. Do not remove physical limitations to make the project appear complete.

## Selection and attribution

Include source, configurations, exact resolved software versions, run instructions, selected outputs and input identities. Keep large native binaries on durable owner storage and identify how they relate to CSVs. Figure provenance must include commit, input hashes, case, units and processing.

Before a public visibility change, review the whole Git history for credentials, licence settings, account/host paths and material whose redistribution has not been approved. Native logs may contain institutional/user paths. The private assessed bundle and public portfolio may need different selected contents. Preserve raw evidence; document any redacted public derivative separately. Establish permission for coursework briefs, UCL templates and teammate material before redistribution. Citation does not itself grant redistribution rights. No licence is chosen on contributors' behalf.

## Owner-local reproduction

Use a clean checkout of the agreed revision, record the environment, reproduce representative cases on the licensed host and inspect logs/results. Run relevant local tests. Check figure conventions against raw exports. Record outcomes; static source inspection is not numerical execution evidence. This notebook has no saved numerical outputs and has not been executed by the assistant.

## Approval and delivery

Review the visualisation PR against B4; the owner decides when the combined work enters main. Only after review should an agreed submission tag be created. For an existing approved tag:

```bash
git archive --format=zip --output=../mech0074-submission.zip submission-v1
```

This is illustrative; no tag was created here. The archive contains tracked files only. Decide explicitly which ignored owner outputs, native results and external handoffs the assessment needs, and inspect the ZIP. [Submission guidance](submission.md) covers Moodle, slides/recording and IPAC.

`main` was reported unprotected on 28 November; [BRANCHES.md](BRANCHES.md) records the ruleset limitation. Approval workflow, enforced protection and public release are distinct states.
