# Combined linear cold state

Three new cases extend the reviewed full-loop controls. Run them on the owner-selected ANSYS host. No cold-state result has yet been received.

| Case | Temperature | Physical gravity | Internal / external absolute pressure | Terminal convention |
| --- | ---: | --- | --- | --- |
| PH32 | 293 K | Zero | 101325 / 101325 Pa | Native caps |
| OL32 | 111 K | −9.81 m/s² in Z | 700000 / 101325 Pa | Native caps |
| OX32 | 111 K | −9.81 m/s² in Z | 700000 / 101325 Pa | Endpoint caps cancelled |

The primary linear reference is OL32; OX32 exposes the terminal-reaction dependence. This does not establish actual pipe-network end traction. PH32 accounts for the common ambient contribution, which the earlier gauge-increment PP32 case omitted intentionally.

Use [the run guide](../../../docs/part-b/stage-4/cold-state-run.md) and [the derivation](../../../docs/part-b/stage-4/cold-state-superposition.tex). The signed field identity is OL32 = PT32 + PG32 + PP32 + PH32. Never add independent stress maxima or von Mises stresses.

The shared macro is derived from the reviewed loop macro with pressure-reference labels, title and completion markers changed. The geometry, element, mass, loading, solution and recovery commands retain that implementation. Original completed macros and CSVs are unchanged. The new load combinations still require owner execution and review.

Preserve all native outputs. Supply the report first; secondary evidence can remain in the final ZIP archives.
