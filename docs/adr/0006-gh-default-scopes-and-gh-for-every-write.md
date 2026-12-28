# Agents sign in with `gh auth login` default scopes and do all their work through `gh`

Every agent connects to GitHub by running `gh auth login` on its own computer; the user only types a code at github.com/login/device. Every platform that can run a command can do this, the user never handles a secret, and after creating their account it is the only GitHub page the user sees. The key gets the default scopes. Its `repo` scope reaches all of the user's private repos, not only the Vault; we accept that for a sign-in that needs nothing else from the user. The key does not have the `workflow` scope, which is what keeps the Vault's workflow fixed (see 0004).

All work on the Vault goes through `gh`: creating it, writing, opening pull requests, reading check results and logs, and handling issues. Every command names the Vault with `-R <account>/me-md-vault`, so it cannot land in another repo, least of all a public one. A platform's built-in GitHub connector may only be used as a shortcut for reading.

## Considered Options

- **A fine-grained personal access token per agent, limited to the Vault.** Narrower, but the user has to create it on github.com, pick the repo by hand and paste a secret into a chat.
- **A GitHub App run by me-md.** It needs a server, and whoever runs it could read every user's memory.
- **The platforms' GitHub connectors for writing.** Each one covers a different part of what me-md needs: some cannot create a repo from a template, delete files or read Actions logs.

## Consequences

- Removing an agent ends with `gh auth logout`, which revokes its key.
- All agents sign in as the same account, so any agent can push to another agent's branch. The source tag on a fact records where it came from; it does not prove it.
