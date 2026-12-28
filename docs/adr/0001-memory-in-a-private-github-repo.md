# The user's memory lives in a private GitHub repo they own

The only source of truth for a user's memory is the Vault: a private GitHub repo in the user's own account, made of plain Markdown files. me-md exists so that this memory belongs to the user, not to any AI platform. Agents can join, be replaced or be removed, and several can use the same memory at once; moving to a new platform is simply a new agent joining and an old one leaving. Every agent reads and writes the Vault, and each agent's native memory is only a cache of it (see 0007).

We chose GitHub because any agent that can run commands can reach it, and because it provides storage, history, pull requests and automation (Actions) without anyone running a server. Plain Markdown with `[[links]]` stays readable by people and by tools such as Obsidian, and outlives me-md itself.

## Considered Options

- **One platform's memory as the source, copied to the others.** This ties the memory to that platform, and the copies drift apart because every agent keeps writing to its own native memory.
- **A me-md server or database.** Someone would have to host, secure and pay for it, and the user would have to trust that operator with everything they have told their agents.

## Consequences

- The user needs a GitHub account and has to connect each agent once.
- The Vault is not encrypted beyond what GitHub provides; the user accepts GitHub as the host.
- If the Vault becomes public, the Referee stops merging and every run fails (see 0004). That does not undo the exposure (see 0011).
