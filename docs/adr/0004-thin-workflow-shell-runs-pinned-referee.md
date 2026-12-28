# The Vault's workflow is a thin shell that runs a pinned Referee from upstream

Free private repos have no branch protection or rulesets, so anything an agent's key can push, it can push straight to main. The one hard limit GitHub gives is that a key without the `workflow` scope cannot change files under `.github/workflows/`, and the keys agents get from a default `gh auth login` do not have it (see 0006). So the Vault's workflow, `.github/workflows/me-md.yml`, is a small shell that never changes. It reads `ME_MD_VERSION` (a release tag and its commit SHA) from main, checks that the tag in the public me-md repo still points to that commit and that the version has not gone backwards, then downloads the Referee from that commit and runs it. The Vault never runs code from its own files, so editing them cannot weaken the checks; pinning the commit SHA means a moved tag or a commit that only exists in someone's fork is refused.

The Referee lives in `referee/` of the public me-md repo, which is also the template. Updating me-md is an ordinary pull request on the branch `me-md/update`: it changes `ME_MD_VERSION` and makes the template files identical to the new release, and the current Referee checks it. Only a change to the shell itself needs the `workflow` scope; the user grants it for that one update and revokes it afterwards.

The shell is the same file in the template and in every Vault, so it acts on where it runs: in the template it only tests the Referee, in a private Vault it checks and merges, and in a public Vault it stops and turns red.

## Considered Options

- **The workflow and its checking scripts both inside the Vault.** Any agent could edit the scripts the workflow runs, so the checks protected nothing, and every template update that touched the workflow needed the `workflow` scope.
- **Granting the `workflow` scope at install.** Every agent could then rewrite the workflow at any time.
- **A separate repo for the Referee.** Two repos with two sets of versions to keep in step, for no gain.

## Consequences

- main of the public me-md repo must always be a released version, because new Vaults copy main, not a tag. A release takes two commits: the new files, which get the tag, then `ME_MD_VERSION` pointing at that tag and commit.
- Outside the memory folders, files in the Vault change only through a template update.
- If the public me-md repo disappears, the checks turn red, but `AGENTS.md` and the skill are still in the Vault, so agents can still read the rules.
