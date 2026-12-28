# Agents sign in with `gh auth login`, without the `workflow` scope, and work through `gh`

Every agent connects to GitHub by running `gh auth login` on its own computer; the user signs in at github.com/login/device, types a code and approves. This works on any platform where the agent can run commands, and the user never handles a secret. Apart from creating their account, this is the only GitHub page the user needs. The token gets gh's minimum scopes: `repo`, `read:org` and `gist`. `repo` reaches all of the user's private repos and the repos of organizations they belong to, not only the Vault; we accept that for a sign-in that needs nothing else from the user.

The token must not have the `workflow` scope, which is what keeps the Vault's workflow fixed (see 0004). gh adds that scope on its own when it signs in over HTTPS and sets itself up as git's credential helper, so install is complete only once `gh auth status` shows no `workflow` scope. How to get there (SSH, no credential helper, or `gh auth refresh -r workflow`) is left to the agent.

All work on the Vault goes through `gh`, or through git signed in by `gh`: creating the Vault, writing, opening pull requests, reading check results and logs, and handling issues. Every `gh` command that accepts a repo names the Vault explicitly (`-R <account>/me-md-vault`), so a write does not go to another repo by mistake, especially not a public one. A platform's built-in GitHub connector may only be used as a shortcut for reading.

## Considered Options

- **A fine-grained personal access token per agent, limited to the Vault.** Narrower, but the user has to create it on github.com, pick the repo by hand and paste a secret into a chat.
- **A GitHub App published by me-md.** Its user tokens could be limited to the Vault and leave out workflows, but whoever holds the app's private key could read every user's Vault.
- **The platforms' GitHub connectors for writing.** Each one covers a different part of what me-md needs: some cannot create a repo from a template, delete files or read Actions logs.

## Consequences

- Removing an agent ends with its token revoked. `gh auth logout` does this from gh 2.106 on; with older gh, the user revokes it at github.com/settings/applications, which signs out every agent that uses gh at once.
- All agents sign in as the same account, so any agent can push to another agent's branch. The agent-id tag on a fact records where it came from; it does not prove it.
- GitHub keeps at most ten tokens per user, app and scope set and revokes the oldest beyond that, so more than about ten signed-in agents will sign each other out.
