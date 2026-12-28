# A Vault is created from the template, not forked, and is always named `me-md-vault`

The public me-md repo is a GitHub template. On install, the agent creates the user's Vault from it with `gh repo create me-md-vault --private --template <owner>/me-md`, so the user never has to open GitHub beyond signing in. A Vault created from a template has its own history and no link back to me-md; later me-md releases arrive as template update pull requests (see 0004).

Every Vault has the same name, `me-md-vault`. Any agent, on any platform, can then find the Vault with only the user's GitHub account and never has to ask which repo it is. The name also differs from `me-md`, so an agent does not mistake someone's public fork of me-md for the user's memory.

## Considered Options

- **Forking me-md.** A fork of a public repo cannot be made private, and Actions are disabled on forks by default, so the checks would never run.
- **Letting the user choose the name.** Every new agent would have to ask for it or guess, and a wrong guess could write memory into the wrong repo.

## Consequences

- A GitHub account holds one Vault.
