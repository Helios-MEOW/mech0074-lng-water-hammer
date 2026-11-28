# Stage 4 evidence intake

This folder is for copies of completed run evidence awaiting review. Uploading
files does not establish convergence or physical validity. Original ANSYS run
folders and native result databases remain with the owner.

Temporary upload branch: `Helios-MEOW/b4-run-evidence`.

Base: `Helios-MEOW/b4-coupled-response` at
`716daca96d80394b48325e7018b44bfb318e715d`.

## Upload with VS Code in the Windows/Citrix session

1. Open VS Code. Its Git integration needs Git installed. If Source Control
   reports that Git is missing, install Git for Windows through the official
   installer if the university session permits it, then reopen VS Code.
2. Press `Ctrl+Shift+P`, choose **Git: Clone**, and enter
   `https://github.com/Helios-MEOW/mech0074-lng-water-hammer.git`.
   Sign in to the GitHub account with access when prompted. Choose a writable
   folder with sufficient free space, outside every active ANSYS run folder.
   Open the cloned repository.
3. Click the branch name in the lower-left status bar and select
   `origin/Helios-MEOW/b4-run-evidence`. VS Code creates its local tracking branch.
   If the clone already existed, run **Git: Fetch** first. Confirm the current
   branch is `Helios-MEOW/b4-run-evidence` before copying files.
4. Copy finished run folders under `results/incoming/stage4/`, retaining their
   names and nested case folders. Copy rather than move the originals. Only copy
   a case after its exports finish and that case's MAPDL session exits normally.
   Use distinct enclosing folders for reruns; never overwrite evidence from an
   earlier run. Do not copy another Git repository or its configuration files.
5. Open **Source Control** (`Ctrl+Shift+G`). Review the files, then stage the new
   files under this intake folder. The allowlist includes CSV, MAC, OUT, ERR,
   LOG, JSON and TXT, including uppercase extensions. Check that these are the
   intended run inputs/outputs and contain no licence files or credentials.
6. Commit with `Add completed Stage 4 run evidence [skip ci]`, then choose
   **Push** from Source Control's menu. A commit alone stays on this computer;
   pushing makes it available on GitHub for review. No merge into main is needed.
7. Tell the reviewer that the branch has been pushed. Include which run folders
   were uploaded, and distinguish any partial or abandoned runs explicitly.

## What to retain together

- CSV exports, including History, Anchors, BendMotion, RunStatus, and cold,
  modal, mesh-verification or thermal-control exports where available.
- Solver OUT and ERR files, progress TXT files, and launcher/startup text that
  records the ANSYS release, parallel mode and requested core count.
- The MAC inputs actually used, their loading tables and force histories,
  `cases.json` and other existing JSON manifests. Do not replace executed inputs
  with newly generated versions merely because their filenames match.

Include the relevant completed folders for Z0, B32, M64, H800, T250, S200, L8,
D005 and D020, and the preceding verification/cold/modal work if available.
Missing evidence can be added later; its absence must not be silently treated
as a passed review. No additional simulation is required merely to use this
upload workflow.

## Native files and file size

The local ignore rules exclude files outside the text allowlist, including RST,
DB, RDB, EMAT, ESAV, FULL, LOCK and ZIP. Native databases remain needed for later
postprocessing and animation. Do not force-add them or delete the originals.

Copying a whole folder also copies its ignored binaries locally and can consume
substantial disk space. If space is limited, copy only the listed text formats
while retaining the folder structure. Keep the original run folder intact.

The allowlist does not enforce file sizes or prove a file contains text. Review
any large text file before committing it: GitHub warns above 50 MiB and blocks
ordinary Git files above 100 MiB. Arrange a separate transfer for oversized
evidence rather than truncating the only copy. Small text exports can be read
through the GitHub connection once pushed; a local clone is not remote access
to the Citrix filesystem.

The scoped attributes disable Git's line-ending conversion for received
evidence. Preserve the original files without resaving them in an editor so
their bytes can subsequently be compared with input/output hashes.

## References

- [VS Code source control](https://code.visualstudio.com/docs/sourcecontrol/overview)
- [VS Code branches](https://code.visualstudio.com/docs/sourcecontrol/branches-worktrees)
- [Git for Windows](https://git-scm.com/download/win)
- [Git ignore patterns](https://git-scm.com/docs/gitignore)
- [Git file attributes](https://git-scm.com/docs/gitattributes)
- [GitHub file-size limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
