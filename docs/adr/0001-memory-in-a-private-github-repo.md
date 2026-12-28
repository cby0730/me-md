# The user's memory lives in a private GitHub repo they own

me-md exists so that a user's memory belongs to them, not to any AI platform. Any personal agent can join, be replaced or be removed, and several can use the same memory at once; switching platforms is just the case where one of them stops. So the only source of truth is the Vault: a private GitHub repo in the user's own account, made of plain Markdown files. Every agent reads and writes it, and each platform's native memory is only a cache of it (see 0007).

We chose GitHub because the agents people already use can reach it, and because it provides storage, history, review (pull requests) and automation (Actions) without anyone running a server. Plain Markdown with `[[links]]` stays readable by people and by tools such as Obsidian, and outlives me-md itself.

## Considered Options

- **One platform's memory as the source, copied to the others.** This ties the memory to that platform, and the copies drift apart because every agent keeps writing to its own native memory.
- **A me-md server or database.** Someone would have to host, secure and pay for it, and the user would have to trust that operator with everything they have told their agents.

## Consequences

- The user needs a GitHub account and has to connect each agent once.
- The Vault is not encrypted beyond what GitHub provides; the user accepts GitHub as the host.
- A Vault that becomes public stops working: the checks turn red instead of merging.
