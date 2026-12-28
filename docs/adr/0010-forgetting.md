# Forgetting deletes the fact, and a deleted fact cannot come back

When the user asks an agent to forget something, the agent deletes the line from the Vault's current files. Other agents may still hold it in native memory. Principle 2 in `AGENTS.md` covers that: an agent that finds something in its cache that the Vault lacks checks the Vault's git history first, and if the Vault deleted it, deletes it from the cache instead of writing it back. The line stays in git history. Whether to rewrite that history is the user's choice; me-md neither does it nor detects it.

Agents can miss this, and a union merge can revive a deleted line. So the Referee fails a pull request that adds a fact whose date and content match a line ever deleted from main, whichever agent wrote either line; the agent-id tag is ignored. The error message tells the agent what to do. If the line came from its cache, it removes the line from the pull request and from native memory. If the user has just confirmed the fact should be remembered, it adds the fact again with today's date, because that is when the user said it, and puts the original time in the content if it matters (for example `- 2026-12-28 Started learning the cello in March 2026`).

## Considered Options

- **Rewriting git history on every forget.** It breaks every agent's clone and open branch, cannot be undone, and would make me-md responsible for something only the user can judge.
- **Leaving it all to the agents.** An exact copy written back from a cache, or revived by a union merge, would get in without anyone noticing.
- **Comparing whole lines, agent-id tag included.** A fact written back by a different agent carries a different tag, so it would pass.

## Consequences

- A forgotten fact that comes back reworded is not caught by the check. That depends on principle 2, and is tested before each release.
- Until the user rewrites history, every agent with access to the Vault can still read the forgotten fact in git history. Even after a rewrite, GitHub may keep old commits reachable through the pull requests that contained them.
- Forgetting means agents stop using the fact. Copies outside the Vault, such as a platform's chat history, are beyond me-md's reach.
