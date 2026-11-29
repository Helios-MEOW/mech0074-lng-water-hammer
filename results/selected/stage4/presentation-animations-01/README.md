# Final presentation animation receipt

The two compact B32 clips were rendered from supplied native exports and inserted beside the explanations in the final seven-slide presentation on 29 November 2026. This is the receipt for that earlier completed postprocessing task, not a new solver run or a new render during repository finalisation.

`receipt.json` preserves native input identities, fixed display ranges, sampled peak times, output hashes and the presentation checkpoint. Original absolute scratch paths are reduced to filenames; hashes and scientific values are unchanged. The exact MP4/GIF/PNG files and original compact source recipe remain in `MECH0074_Stage4_Animation_Pack.zip`, supplied with the presentation. Large media and raw animation CSVs are not duplicated in this source branch.

Use [the handover](../../../../docs/part-b/stage-4/HANDOVER.md) and `scripts/stage4/render_presentation_animations.py` for future local reproduction. The new CLI preserves the executed rendering body and adds input/output arguments, non-overwrite guards, optional GIF conversion and provenance. That wrapper is statically checked, not separately rerendered in the finalisation task.

Both movies combine simultaneous xyz translations. Motion is magnified ten times from the cold state; scalar colours are unamplified. The stress clip shows an upper nominal longitudinal element-end envelope, not a resolved wall contour. The 401 sampled frames span 0–1 s and are replayed at 30 fps. Their extrema do not replace the full-rate response peaks. GIF looping repeats saved frames; it does not demonstrate sustained periodic response or resonance.
