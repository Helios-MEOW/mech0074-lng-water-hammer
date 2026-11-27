# First owner-run thermal diagnostic

These five text/CSV files are byte-preserved copies of the owner-supplied exports. They are selected computational evidence, not an assistant simulation. This first result is suitable for diagnostic review; convergence, formulation adequacy and the full operating baseline are not established.

## Provenance

- Prepared source commit: `2ab53984361e4593bc16eec871255ca28506612c`.
- Executed macro: `models/ansys/stage4_cooldown.mac`.
- Macro SHA-256: `c6b7a489ac68109575d47d664916eedebbd179dd192aaada0b33f07b17b751f8`; the copy uploaded in `cool.zip` exactly matches the prepared macro.
- Native archive: `cool.zip`, SHA-256 `d5eaa3a88c82682060d1f47d71c2491d895c9496092ba144041a165c2dbf9c94`.
- Complete text export archive: `OneDrive_1_27-11-2026(1).zip`, SHA-256 `8479317c6e15e6e2d45c22277302596b13aa6413429958d64216e8b1fbd3301d`.
- Solver release identified in the native monitor: ANSYS 2024 R1, build 24.1.
- Execution: owner-operated UCL Windows environment accessed through Citrix. The owner confirmed the macro finished. The exact launch command was instructed as `/INPUT,stage4_cooldown,mac`, but no command log was supplied to independently verify it.
- The native archive contains a `.db`, `.rst`, `.mntr` and `.DSP` file. Its monitor records load step/substep 1/1 at total load factor 1, and its sparse-solver report records 570 equations, four processes and zero negative pivots. These files remain outside Git.
- The original native archive contained an empty anchor CSV and omitted the other text exports. The later archive supplies all five nonempty exports. The reason for the earlier omission is not established.
- Complete `.out`/`.err`/`.log` evidence has not been supplied. The native binary files were not numerically postprocessed by the assistant.

## Setup and observed records

The conventions file confirms 97 nodes, 96 elements, both end anchors fixed, stress-free reference temperature 293 K, uniform final temperature 111 K, E = 213.233 GPa and alpha = 1.4e-5/K. There is no gravity, pressure or surge load, no intermediate guide, and no geometric nonlinearity or plasticity.

File inspection found 97 unique displacement rows, 97 unique rotation rows, two anchor rows and 192 unique element/end records, all with finite numeric fields. Both anchor translations and rotations are zero. All exported UZ values are zero.

| Quantity read from the supplied records | Value | Location/convention |
| --- | ---: | --- |
| Minimum UY | -25.20492163 mm | Top midpoint, node 49 |
| Maximum/minimum UX | +7.388546878 / -7.388546878 mm | Nodes 34 / 64 |
| Anchor FX | -41.65724110 / +41.65724110 kN | Nodes 1 / 97; support-on-model signs |
| Anchor MZ | +212.8634978 / -212.8634978 kN m | Nodes 1 / 97; support-on-model signs |
| Largest nominal axial-bending stress | +46.26984771 MPa | Elements 1 and 96 near the anchors |
| Smallest nominal axial-bending stress | -42.81057651 MPa | Elements 1 and 96 near the anchors |

The horizontal reactions and direct Z reaction moments cancel at the printed precision. The remaining net Y force from the printed values is approximately 2e-7 N. Including the position cross force term, the remaining Z moment about the origin is approximately 3e-6 N m; these are negligible compared with the listed reaction scales. This is a basic equilibrium consistency observation, not a mesh-convergence or physical-validation result.

The loop contracts through axial strain and bending while its terminal positions remain fixed. The negative Y motion is in-plane; the model includes no gravitational sag. The large top displacement is therefore not a contradiction of the 15.288 mm free-contraction reference for an isolated 6 m straight.

## Meaning of the beam end columns

The current BEAM188 setting is `KEYOPT(3)=0`. ANSYS uses one axial integration point and reports the same centroidal SMISC values in both end slots. Consequently the `End` and `Node` columns identify output slots/connectivity; the values are not independently resolved endpoint stresses. This explains the identical I/J results and the difference between the recovered element moment near an anchor and the actual anchor reaction moment. See the [BEAM188 element-technology documentation](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_elem/Hlp_E_BEAM188.html).

The reported stress extrema are nominal axial-plus-bending values based on an analytical circular annulus. They exclude hoop stress, elbow ovalisation, local stress concentration and shear contributions to an equivalent stress. They do not establish allowable-stress or code compliance.

## Next checks and visualisation

Inspect the thermal shape using [animate_cooldown.mac](../../../../models/ansys/animate_cooldown.mac) in the owner's solved session. It uses a 20-times deformation scale and a display interpolation of the static result. This is not a physical cooldown time history, and the helper has not been executed by the assistant.

Before accepting a production thermal result, perform the separately documented free/fully restrained bar checks, mesh refinement and element-interpolation comparison. Assess geometric stiffness before cold-state modal analysis. Steady-pressure/free-body conventions, gravity, hydraulic stationing, damping and transient loading remain separate work.

## File hashes

| File | SHA-256 |
| --- | --- |
| B4Cool_NodeDisplacements.csv | `993d3ab80561439a261be555c984d7f7beb14ec00fdd108d8083e691f41b3b84` |
| B4Cool_NodalRotations.csv | `e8c2479ca68bed48db6b356346ac796dde93107123e3bbb72b297ab645d6c438` |
| B4Cool_AnchorReactions.csv | `e57fe7d4409043a23be6b6217ae59c3c64930f1c97f086148774040d7a65f724` |
| B4Cool_BeamEndResults.csv | `8d31dca39eae053bb40754706427c11c2b316d983fbb02c55af640f2a653f5f9` |
| B4Cool_Conventions.txt | `8ca8e48fd2c2cd927e30814807e22c539487bf70a4a00e42e32548bf1e1e1b5b` |
