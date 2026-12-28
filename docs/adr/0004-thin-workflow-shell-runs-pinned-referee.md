# The Vault's workflow is a thin shell that runs a pinned Referee from upstream

The Vault's workflow, `.github/workflows/me-md.yml`, is a small file that never changes. It reads the file `ME_MD_VERSION` (a release tag and its commit SHA) from main, checks that the tag in the public me-md repo still points to that commit and that the version has not gone backwards, then downloads the Referee from that commit and runs it. Pinning the SHA means a moved tag, or a commit that only exists in someone's fork of me-md, is refused.

Free private repos have no branch protection or rulesets, so an agent can push anything straight to main. What GitHub does enforce is that a token without the `workflow` scope cannot change files under `.github/workflows/`, and agents sign in without that scope (see 0006). The Vault never runs checking code from its own files, so an agent cannot weaken the checks by editing them by mistake. An agent can still disable the workflow; 0011 explains why me-md accepts that.

A template update is an ordinary pull request on the reserved branch `me-md/update`, opened by an agent after the user agrees. It changes `ME_MD_VERSION` and makes the template files identical to the new release, and the current Referee checks it. When a release also changes the shell, the user grants one agent the `workflow` scope for that update. The agent merges that pull request itself, because the workflow's own token cannot change workflow files, and then signs in again without the scope.

The shell is the same file in the template and in every Vault, so it first checks which repo it is running in: in the template it only tests the Referee, in a private Vault it checks and merges, and in a public Vault it stops and fails.

## Considered Options

- **The workflow and its checking scripts both inside the Vault.** Any agent could edit the scripts the workflow runs, so the checks protected nothing, and every template update that touched the workflow needed the `workflow` scope.
- **Granting the `workflow` scope at install.** Every agent could then rewrite the workflow at any time.
- **A separate repo for the Referee.** Two repos with two sets of versions to keep in step, for no gain.

## Consequences

- The `main` branch of the public me-md repo must always hold a release, because new Vaults copy `main`, not a tag. A release takes two commits, because a commit cannot contain its own SHA: first the new files, which get the tag, then `ME_MD_VERSION` updated to that tag and SHA.
- Each kind of file in the Vault has one way to change: memory and the user's skills through agents' pull requests, an agent's registration through its own pull request, `INDEX.md` only through the Referee, the shell only as described above, and everything else through a template update.
- If the public me-md repo disappears, every run fails, but `AGENTS.md` and the me-md skill (`skills/me-md/`) are still in the Vault, so agents can still read the rules.
- A Vault trusts every me-md release it accepts, because the Referee runs with write access to the Vault (see 0011).
