# First full-loop PIPE288 controls: reviewed static response

The declared linear static response screens are accepted for continued baseline preparation. This record contains all 40 original CSVs, the unchanged owner checker report and four subsequently supplied solver transcripts. It does not establish the physical operating pressure or terminal traction, pressure mesh sensitivity, bend ovalisation or dynamic response.

## Received evidence

`PX32_LoadBalance.zip`, received on 27 November 2026, contained ten CSVs for each of PT32, PG32, PP32 and PX32. Every CSV is retained byte-for-byte; [the original archive receipt](archive-receipt.json) records their hashes, sizes and row counts.

The [owner report](loop_pressure_report_20261127T210502475472.json) was supplied as `loop_pressure_report_20261127T210502475472(1).json`. Its bytes and original `numerical_screens_pass_solver_logs_pending` status are unchanged. The later [solver review receipt](solver-review-receipt.json) records the separate transcript review and hashes. All 48 report input hashes and five reviewer-source hashes match the retained files at commit `5bff8e6da97b388470655e2a1c6415697d6bdb96`. Repository hashes are not proof of execution-time source identity.

| Case | Check groups | Samples | Numerical result | Transcript warnings |
| --- | ---: | ---: | --- | ---: |
| PT32 | 122 | 2,434 | All pass | 4 |
| PG32 | 126 | 3,019 | All pass | 0 |
| PP32 | 122 | 2,434 | All pass | 4 |
| PX32 | 122 | 2,434 | All pass | 4 |

All 29 comparison groups pass, covering 11,390 samples with no failed samples. These include all eleven thermal/gravity formulation quantities, the signed pressure/thermal fields, terminal identities and coordinate correspondence. The five PP32/PX32 response-file pairs remain byte-identical. The checker also passes reconstructed force and moment balance; PG32's reconstructed moment residual is 1.01713024 N m against a 1.97538833 N m limit.

## Solver completion and warning disposition

Each transcript shows a completed static step 1/substep 1, readable corresponding result set, database save and `B4_LOOP_CASE_EXPORTS_COMPLETE_REVIEW_CHECKS`. All report 192 cubic PIPE288 elements, 577 nodes including internal cubic nodes and 3,450 equations. The thick-pipe setting is selected after the initial default thin-pipe note. No error, fatal or invalid-result marker was found in the supplied transcripts.

PT32, PP32 and PX32 each warn four times about retaining interior fluid/free-surface input without vertical acceleration. Zero gravity is intentional in these isolated component controls. Their static response identities pass, while the gravity case uses positive frame acceleration and has no such warning. The warnings are accepted only within this diagnostic scope; they do not validate a zero-gravity fluid model or dynamic mass behaviour. See [the LaTeX review](../../../../docs/part-b/stage-4/loop-pressure-result-review.tex) for the reasoning and vendor reference.

The run-specific release is unknown: these transcripts have no release banner. Separate error-file coverage, executed inputs, native-file identity and regression-test output remain unconfirmed. Missing evidence is not described as clean.

## Secondary files and later local checks

Per the owner's instruction, remaining secondary evidence will be supplied in ZIP archives at the end. Preserve the complete run folders locally. There is no immediate upload request and no repeat solve or numerical-check request solely to change the original report's status.

The checker was adjusted after this report to distinguish an absent release banner from a solver failure. Actual errors, invalid-result markers and incomplete steps still fail; warnings still require review. Response calculations and tolerances are unchanged. Two regression cases were added, bringing the suite to ten. These changes were source-reviewed and AST syntax-parsed only; tests were not run by the assistant, and owner test output is deferred.

For later owner validation, from the repository root:

```bash
python3 -m unittest discover -s tests -p 'test_stage4_loop_pressure.py'
python3 -m scripts.stage4.check_loop_pressure
```

No solver is launched. The default inputs are the retained CSVs, transcripts and C32/G32 references. A new report goes into a timestamped ignored run folder. Any new report remains separate from the original owner report and this human review. No numerical checker, test, simulation or document build was executed by the assistant.
