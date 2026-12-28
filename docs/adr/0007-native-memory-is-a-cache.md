# Each platform's native memory is a cache of the Vault

Every platform keeps its own memory about the user, and most of them write to it on their own, often in ways that cannot be switched off. me-md does not fight that. The Vault is the only source of truth, and native memory is a cache: an agent may keep writing to it, but anything another agent should know tomorrow must also go into the Vault, and anything deleted from the Vault must also be deleted from the cache. Each agent decides for itself what to cache and in what form. The user's own skills follow the same model: the copy in the Vault's `skills/` is the source, and what a platform has installed is a cache.

## Considered Options

- **Turning native memory off.** Several platforms do not allow it.
- **Generating a version of the memory for each platform** (to fit its size limit, format and load timing). me-md would have to track every platform's internals and keep up whenever they change; each agent already knows its own platform better.

## Consequences

- me-md contains nothing written for one particular platform. The only file the workflow generates is `INDEX.md`, the same for every agent.
- An agent may answer from its cache between alignments, so it can briefly be out of date (see 0009).
