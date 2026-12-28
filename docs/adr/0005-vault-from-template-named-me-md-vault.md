# A Vault is created from the template, not forked, and is always named `me-md-vault`

The public me-md repo is a GitHub template. On install, the first agent creates the user's Vault from it with `gh repo create me-md-vault --private --template <me-md-owner>/me-md`, so the user never has to open GitHub beyond signing in. A Vault created from a template starts with a single commit and shares no history with me-md; later releases arrive as template updates (see 0004).

Every Vault has the same name, `me-md-vault`. Any agent, on any platform, can then find the Vault from the user's GitHub account alone and never has to ask which repo it is. The name also differs from `me-md`, so an agent does not mistake a fork of me-md in the user's account, which is public, for the user's memory.

## Considered Options

- **Forking me-md.** A fork of a public repo cannot be made private, and workflows on a fork do not run until someone enables them, so the checks would not run.
- **Letting the user choose the name.** Every new agent would have to ask for it or guess, and a wrong guess could write memory into the wrong repo.

## Consequences

- A GitHub account can have only one Vault.
