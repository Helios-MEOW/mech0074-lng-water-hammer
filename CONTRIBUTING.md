# Group branches and owner review

Start from the current main branch after the owner accepts the foundation PR. Replace the example branch name with your own username and work package.

```bash
git fetch origin
git switch -c yourname/b1-pressure-waves origin/main
git push -u origin HEAD
```

Read the root `AGENTS.md` and any instructions in the directory you edit. Git copies the instructions at the branch point. To incorporate later changes, commit or stash your local edits, then run `git fetch origin` and `git merge origin/main` on your own branch. Resolve conflicts there. Keep local instruction changes intended for the whole team visible in the PR.

Open a pull request from your branch to main. State the coursework question, changed files, commands run, verification results and assumptions affecting other stages. Request review from @Helios-MEOW. Push requested fixes to the same branch. The owner reviews the latest revision before merge.

## Enabling enforcement

At preparation time this personal private repository reported main unprotected and GitHub returned a plan restriction for rulesets. Until enforcement is enabled, anyone with upstream write access can technically update main. If owner control is essential in the meantime, reserve upstream write access for the owner and accept patches from local branches. This trade-off removes the ability for teammates to push their branches to this upstream.

On an eligible plan, land the owner-approved foundation changes so main contains `.github/CODEOWNERS`. In Settings → Rules → Rulesets, import `docs/github/main-ruleset.json`, check its target and activate it. The rule targets only main, requires a PR and one code-owner approval, dismisses stale approvals after reviewable changes, and blocks deletion and force-push. The bypass list is empty. GitHub evaluates CODEOWNERS on the PR base branch. Check the active rule and confirm that a teammate's unapproved PR shows a required code-owner review; have the teammate commit a reviewable change after approval to verify that approval resets.

GitHub prevents self-approval. With one code owner and no bypass, PRs opened under @Helios-MEOW cannot obtain that account's own approving review. Have a teammate open the PR for owner-authored work where the owner will be the required reviewer. PR #1 was opened under the owner's account before enforcement, so the owner should decide that bootstrap merge personally.

[GitHub code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) · [GitHub repository rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets)
