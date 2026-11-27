# Modal handoff: owner run 01

Source: owner-uploaded `D32C0.zip`, staged from commit `22974bed1e6c3b65b5b8778de7cfdd2b393a613a` and executed in ANSYS 2024 R1. The receipt records the archive and every supplied member hash. Selected small exports and logs are retained here; full mode-shape CSVs and native binaries belong with the owner's complete run archive.

## Observed outcome

All six cold/modal transcripts contain solve and export completion evidence. Each modal transcript reports 40 converged eigenvalues and a readable fortieth result set. The 24 case error files contain release headers only. The separate launcher log records an earlier missing-macro warning at 22:29:36; later case solves completed. The staging manifest remains unchanged, including its original `prepared_not_executed` status.

All 48 CSVs were inspected for row counts and table-key uniqueness. Only the three `M_Bends.csv` tables have duplicate keys. The remaining tables use their complete keys: `(Mode, Node)`, `(Element, End)`, `(Element, Component)`, `(Node, Kind)` or their respective single ID/metric.

## Bend-table correction

The original exporter placed array entries directly in `*VWRITE` inside a four-iteration loop. Each invocation traversed the remaining array entries, yielding blocks of 4, 3, 2 and 1 rows. Therefore each file contains ten rows, with bend labels `1,1,1,1,2,2,2,3,3,4`.

The [corrected copies](corrected/) retain data rows **1, 5, 8 and 10**. Every discarded node/station pair matches the corresponding subsequent block's first row. Numerical values are copied exactly; no coordinates, stations, frequencies or eigenvectors are recomputed. The originals remain unchanged. This is a documented correction of a specific exporter defect, not general deduplication.

The macro now writes scalar temporaries. The checker identifies filenames on table errors and permits this exact legacy pattern only under the retained original contract with matching original macro hashes. It records recovery in the report without modifying input CSVs. Other duplicate patterns remain errors. No repeat ANSYS solve is needed for this defect.

## Interpretation limits

The three cold balance files report passing force and moment screens. Their balance has not been independently reconstructed in this review. The modal transcripts acknowledge mass normalization; their separate modal-mass summary explicitly uses unity-normalized modes and is not evidence that the requested normalization was ignored.

The frequency and shape exports are available for subsequent analysis. Six-mode classification, quantitative MAC matching, modal frequency acceptance, transient peaks and transient convergence are **not claimed passed here**. No assistant solver, numerical checker, test or document build was executed. Source parsing, file hashes and export-format inspection do not constitute a numerical mesh study.

See [the scientific review note](../../../../docs/part-b/stage-4/modal-export-review.tex) and [the run guide](../../../../docs/part-b/stage-4/modal-handoff-run.md).
