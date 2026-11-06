# Reproducible submission

The brief requires a project ZIP containing configurations, code, selected outputs and short run instructions. GitHub alone does not replace the Moodle ZIP.

Before submission:
1. Complete verified run instructions, software/dependency versions and licence requirements.
2. Resolve or clearly document every assumption used by submitted cases.
3. Include input files, scripts, selected outputs and their run metadata.
4. Identify supplied material, third-party code and the group's changes.
5. Reproduce representative cases from a clean checkout.
6. Commit the reviewed submission contents and create an agreed submission tag.
7. Export that exact tag to ZIP and inspect its contents.

Example after an actual submission tag has been created:
```bash
git archive --format=zip --output=../mech0074-submission.zip submission-v1
```

This exports tracked files only. Ignored runs, uncommitted changes, Git LFS content and external data require explicit packaging decisions; inspect the archive rather than assuming it is complete.
Slides/recording and individual IPAC remain separate brief requirements.

