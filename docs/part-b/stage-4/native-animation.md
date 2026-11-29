# Native loop animation on Arch, with large results retained in Citrix

The 50 GB native run stays in Citrix. A POST1 macro reads selected existing result
sets and exports the complete loop's nodal translations and element-end
resultants. Python/PyVista renders that smaller export on the owner's Arch
computer. This route needs no ANSYS installation or DPF server on Arch and
does not solve again. It avoids transferring or committing native result files.

**Current status — 29 November 2026:** The two compact recording clips have been rendered, checked visually and inserted on slides 2 and 5. Their [receipt](../../../results/selected/stage4/presentation-animations-01/README.md) retains exact input/output identities. Use the consolidated B4 branch and the compact command in [HANDOVER.md](HANDOVER.md). The new generalized CLI wrapper has static source checks only; numerical/physical limitations remain.

**Earlier layout history:** B32 native export completed in MAPDL 2024 R1 with 401 frames,
193 nodes and 192 elements. The supplied files passed structural inspection;
the owner subsequently reported three completed local movies after the
renderer cross-checks. The first stills revealed overlapping colour-bar labels,
small axes, a hidden anchor label and seams between separate display tubes.
The owner subsequently rendered the upright isometric view; that still showed
the coordinate frame crossing the colour bar and captions, with small axis
text. The current revision reserves separate header, pipe and footer viewports
and enlarges the coordinate text. Local rendering and visual review of this
layout revision were pending at that earlier checkpoint; the compact presentation render is now recorded above. Regression-test results
remain pending. Mesh and hydraulic comparisons met the declared screens, while 30 of
56 timestep channels require review. Animations remain provisional.

## What the pictures represent

| Field option | Quantity | Colour convention |
| --- | --- | --- |
| `du` | Cold-relative translation magnitude, mm | Sequential; zero to maximum exported value |
| `ut` | Total translation magnitude from installation geometry, mm | Sequential |
| `dx`, `dy`, `dz` | Signed cold-relative component, mm | Diverging, symmetric about zero |
| `sigma_max` | Maximum upper longitudinal stress bound over an element's two ends, MPa | Signed diverging; constant colour per element |
| `sigma_min` | Minimum lower longitudinal stress bound over an element's two ends, MPa | Signed diverging; constant colour per element |
| `bending` | Maximum bending-moment magnitude over an element's two ends, kN m | Sequential; constant colour per element |

The renderer connects actual FE nodal coordinates using actual element
connectivity. It adds a continuous circular display skin of the model's outer
radius, using one shared 48-point ring per node. Parallel transport orients
these display rings; it does not infer physical section rotations. Each
element owns its own strip of quads, so stress colours remain element values
and are never averaged across a junction. Lighting is disabled to keep the
surface colours consistent with the colour bar.
Translations are recovered at every retained node, not interpolated from the
four bend histories. Straight segments join the nodal positions: this is not
the complete cubic intra-element displacement recovery, a deformable wall mesh,
or a reconstruction of cross-section rotations/ovalisation. Colours for nodal
quantities interpolate along those display segments. Stress colours represent
the specified element-end envelope, uniformly around the displayed tube.

**Every animation moves one pipe in x, y and z simultaneously.** `--fields`
chooses the colour quantity only. Selecting `dz` does not suppress x/y motion;
selecting `du` displays $\sqrt{\Delta u_x^2+\Delta u_y^2+\Delta u_z^2}$ as colour.
There is no need to combine component movies to obtain the full deformation.

There is no von Mises, fatigue, code-utilisation or temperature-transient map.
Those would require suitable additional results and interpretation. Uniform
111 K in this structural model does not provide a transient thermal field.

## 1. Export on Citrix

1. Download [export_B32_animation.mac](../../../models/ansys/transient/export_B32_animation.mac)
   using GitHub's **Download raw file** button. Put it in the original completed
   B32 folder, alongside `B32T.db` and the combined `B32T.rst`. The reviewed folder
   name was `b4b3201`; use the actual location in your session.
2. Open a **new disposable MAPDL session**, with this folder as its working
   directory and a fresh job name, such as `B4animlaunch01`. One core is enough
   for this export; this is result reading, not a parallel solve. Keep unrelated
   running solver sessions separate.
3. In the MAPDL command input, run:

   ```text
   /INPUT,export_B32_animation,mac
   ```

4. Wait for `B4_ANIMATION_EXPORT_COMPLETE`. The file `B32a01_progress.txt`
   reports the last exported frame. Large-result reading may be limited by
   Citrix storage speed. The macro requests only 401 sets, but makes no runtime
   guarantee. No `SOLVE` or `SAVE` command is present.
5. Exit this postprocessing session **without saving the database**. Select all
   `B32a01*` files in File Explorer, zip them and copy the ZIP to Arch. Also retain
   the exact macro used. Include the export log and `.err` for review, as well as
   the six CSVs and completion marker. The CSVs should be of order tens of MB,
   not tens of GB; compression will depend on their contents.

The macro is deliberately B32-specific for the first end-to-end check. It
verifies final step, set count, time and PIPE288 numbering. A prior `_started`
file prevents overwriting a partial/previous export. For a repeat, use a fresh
session and change `AVOUT = 'B32a01'` to `AVOUT = 'B32a02'`; pass the matching
`--prefix B32a02` on Arch. Do not rename result files to disguise a different
case. Other cases need their own matched exporter settings.

Default `AVSTR = 5` exports the static equilibrium at physical time zero and
every fifth B32 transient step through 1 s. This gives 0.0025 s between frames.
The renderer plays those actual snapshots at 30 fps: approximately 13.4 s of
video for the one-second response. It does not create a sinusoidal loop from a
single deformed shape, or interpolate extra times. Decimation can omit peaks
or alias high-frequency motion; retain the existing full-rate CSVs for metrics.
For denser animation, use stride 1 in a fresh export; it reads five times as many
transient sets. A reduced frame interval does not improve solver convergence.

## 2. Prepare Arch

From the existing repository, fetch the consolidated Stage 4 branch. If Git
reports local edits, preserve them before switching; do not reset or discard.

```bash
cd /home/helios/Projects/mech0074-lng-water-hammer
git fetch origin
git switch Helios-MEOW/b4-coupled-response
git pull --ff-only
.venv/bin/python -m pip install -r requirements-animation.txt
.venv/bin/python -m unittest discover -s tests -p 'test_stage4_native_animation.py' -v
```

Use the existing detached evidence worktree at
`../mech0074-stage4-evidence/results/incoming/stage4`. If not already present,
create it once, following the [comparison guide](response-comparisons.md).
Extract the transferred files into `~/Desktop/b4anim01`, directly inside that
folder rather than inside a second nested directory.

First validate without opening a rendering backend:

```bash
.venv/bin/python scripts/stage4/animate_native.py \
  --export-dir "$HOME/Desktop/b4anim01" \
  --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4 \
  --check-only
```

This checks completeness, numbering, geometry, timestamps, initial displacement,
global displacement extrema, all four bend increments, and nominal stress
extrema at every exported time against the hash-pinned reviewed CSVs. It rejects
mismatches rather than repairing or smoothing them. The RST/DB themselves are
not hashed by this lightweight macro; source-run metadata and these independent
checks establish the stated, limited correspondence. Review the native export
log and `.err` too. A completion marker alone cannot rule out MAPDL warnings.

Then render:

```bash
.venv/bin/python scripts/stage4/animate_native.py \
  --export-dir "$HOME/Desktop/b4anim01" \
  --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4 \
  --fields du sigma_max dz \
  --motion incremental --scale 10 --fps 30
```

Each requested field produces a 1920×1080 MP4 and a 3840×2160 PNG at its largest
absolute displayed value. The output path is printed and defaults to a fresh
`runs/visualisation/animation-<UTC timestamp>/`. `provenance.json` records input
hashes, source revision, package versions, units, scale, frame times and limits.
The PNG's time is recorded there: it is a **sampled** extremum, not necessarily
the full-rate peak. Partial movies are marked unusable if rendering fails.

The writer explicitly uses H.264 (`libx264`), `yuv420p` and ImageIO's
`macro_block_size=2` resize policy to preserve the even 1920×1080 frame size.
Earlier renders used ImageIO's default multiple-of-16 policy, which rescaled
1080 rows to 1088 and issued a warning. Such movies can still be inspected;
regenerate only the visualisation when exact 1080p delivery is needed. No new
MAPDL export or structural solve is required. Encoding settings are recorded
with each movie in the provenance file.

Other combinations:

```bash
# Total motion from the installation geometry, at actual displacement scale.
.venv/bin/python scripts/stage4/animate_native.py \
  --export-dir "$HOME/Desktop/b4anim01" \
  --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4 \
  --fields ut sigma_min bending --motion total --scale 1 --view xy
```

### One pipe, all three displacement components, upright isometric view

This produces one magnitude-coloured movie with simultaneous x/y/z motion.
The loop's legs rise vertically on screen in an upright isometric view:

```bash
.venv/bin/python scripts/stage4/animate_native.py \
  --export-dir "$HOME/Desktop/b4anim01" \
  --evidence-root ../mech0074-stage4-evidence/results/incoming/stage4 \
  --fields du --motion incremental --scale 10 --fps 30 \
  --view upright-iso
```

Camera azimuth is measured about global +z, from +x towards +y. Elevation is
measured above the xy plane. Camera changes do not rotate the model, loads or
result components. Omitting both angles uses the selected `--view` preset:

| Option | Camera view |
| --- | --- |
| `--view upright-iso` (default) | Isometric view from the (+x, −y, +z) direction, with projected +y vertically upwards; the loop appears upright |
| `--view iso` | Oblique overview from azimuth −60°, elevation 35°; both anchors face the viewer |
| `--view xy` | Top view from +z; x horizontal, y vertical |
| `--view xz` | Side view from −y; x horizontal, z vertical |
| `--view yz` | End view from +x; y horizontal, z vertical |

The upright preset uses parallel projection, camera offset proportional to
$(1,-1,1)$ and view-up $(0,1,0)$. Equal absolute direction components give equal
foreshortening of the three coordinate axes. This is a camera orientation,
not a change to the physical horizontal XY loop or gravity in global −Z.
The axes widget continues to identify the original global coordinates.

Either angle overrides the entire preset, including its view-up direction;
custom angles use global +z as view-up. Remove earlier `--azimuth` and
`--elevation` arguments when using `--view upright-iso`. An omitted companion
angle uses −60° or 35°, respectively. Use `--view xy` for an exact top view instead of a custom
90° elevation. All motion components remain active in every view. A top or
side projection can conceal motion along its viewing direction, so use an
oblique view to inspect simultaneous three-dimensional motion. No extra
out-of-plane motion is added to make it more visible.

The grey outline is the reference tube silhouette. Its visible portions depend
on occlusion and the actual displacement. Offset labels with leader lines
identify both anchors. A single pipe scene occupies the middle 74% of the frame;
the top 12% holds the heading, clock and motion description, and the bottom 14%
holds the colour bar and its title. These are separate non-overlapping rendering
viewports, so fitting the upright model cannot push its coordinate frame across
the colour bar. The footer separates the bar title and tick labels. The three
annotations beginning "Grey outline", "PROVISIONAL" and "Beyond nonpositive-pressure"
are omitted from the figure at the owner's request; their interpretation belongs
in the presentation caption or accompanying discussion. Axis titles use font
size 28 and ticks size 22, with an
explicit VTK-version-aware screen-size setting; the orientation triad is larger
too. The colour bar uses the pipe actor's mapper, preserving its physical scale.
Camera position, layout and the inclusion of all three motion components are
stored in provenance. Each movie also records `external_caption_context`,
including the reference state, stress interpretation, nonpositive-pressure
time and pending numerical review, so removing overlays does not discard context.

PyVista uses the local graphics stack; ImageIO/FFmpeg writes the movies. No
browser, cloud service or solver connection is used. If off-screen rendering
fails on Hyprland, retain the traceback and `provenance.json`. The earlier
CSV-only comparison suite does not establish that VTK/OpenGL is configured.
Do not alter or rerun the structural simulation to fix a rendering dependency.

## Mathematical definitions and display assumptions

Let $\mathbf{x}_n$ be the installation coordinate and
$\mathbf{u}_{n,0}=\mathbf{u}_n(t=0)$ the equilibrated cold displacement.

$$
\Delta\mathbf{u}_n(t)=\mathbf{u}_n(t)-\mathbf{u}_{n,0}.
$$

Default display geometry, with amplification $s$, is

$$
\mathbf{x}^{\mathrm{display}}_n(t)
=\mathbf{x}_n+\mathbf{u}_{n,0}+s\Delta\mathbf{u}_n(t).
$$

Total-motion display instead uses
$\mathbf{x}^{\mathrm{display}}_n=\mathbf{x}_n+s\mathbf{u}_n(t)$.
The scalar colours always use physical, **unamplified** values. Pipe radius is
not amplified. The grey silhouette shows the appropriate reference geometry.
Large display factors may visually overlap tubes without representing contact.

At each element end, local PIPE288 resultants give the circular-section nominal
longitudinal envelope:

$$
A_s=\frac{\pi}{4}(D_o^2-D_i^2),\qquad
I=\frac{\pi}{64}(D_o^4-D_i^4),\qquad R_o=\frac{D_o}{2},
$$

$$
\sigma_\pm=\frac{N}{A_s}\pm\frac{R_o}{I}\sqrt{M_y^2+M_z^2}.
$$

The model values are $D_o=0.813\,\mathrm{m}$ and
$D_i=0.79394\,\mathrm{m}$. The exporter reads $A_s,I,R_o$ from the saved model;
the renderer checks them against these declared values. SMISC positions
1/2/3 and 14/15/16 supply $N,M_y,M_z$ at ends I and J. This matches the existing
history exporter. It is not an equivalent stress or a separate hoop/shear
assessment. Neither envelope identifies the circumferential point of a peak.

The numerical cross-check uses relative tolerance $10^{-6}$ plus absolute
$10^{-9}\,\mathrm{m}$ for displacement histories and $100\,\mathrm{Pa}$ for
stress extrema. Geometry/initial cold displacement use $10^{-7}\,\mathrm{m}$.
These are export-consistency tolerances, not convergence criteria.

Colour limits are fixed across all exported frames of each movie. Signed fields
use symmetric limits about zero; magnitude fields start at zero. Separate cases
would need shared colour limits, camera and amplification for visual comparison.
The current CLI prepares single-case movies, not a quantitative side-by-side
case comparison.

Solver timestamps are converted once: $t=t_{\mathrm{solver}}-0.001\,\mathrm{s}$.
The configured first nonpositive-pressure time is retained in provenance rather
than overlaid on the video. The complete record includes formal single-phase
continuation beyond that event; earlier positive pressure does not validate LNG
phase stability. Timestep review remains pending. State these qualifications
in the presentation caption or accompanying discussion, together with the
reference outline and deformation scale where needed.

## Software references

- Ansys, [PIPE288 element reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_elem/Hlp_E_PIPE288.html): linearised longitudinal stress and SMISC definitions. Online 2024 R2 reference consulted; production solves used 2024 R1 and the mappings agree with the existing exporter.
- Ansys, [RESUME](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_RESUME.html), [*VGET](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_VGET_st.html), and [*VLEN](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_VLEN.html): database/result extraction and vector row controls. These online pages are 2025 R2; local 2024 R1 execution remains the compatibility check.
- PyVista, [tube filter](https://docs.pyvista.org/api/core/_autosummary/pyvista.PolyDataFilters.tube.html) and [movie writer](https://docs.pyvista.org/api/plotting/_autosummary/pyvista.Plotter.open_movie.html): display geometry and local video encoding.
- PyVista, [Plotter](https://docs.pyvista.org/api/plotting/_autosummary/pyvista.Plotter.html), [scalar bar](https://docs.pyvista.org/api/plotting/_autosummary/pyvista.Plotter.add_scalar_bar.html), and [cube axes source](https://github.com/pyvista/pyvista/blob/main/pyvista/plotting/cube_axes_actor.py): separate viewport sizes, explicit mapper association and VTK-dependent text sizing. These document software behaviour, not a visual acceptance check of the local render.

These are primary software references, not evidence of physical validation.
