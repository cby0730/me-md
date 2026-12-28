# Forgetting deletes the fact, and a deleted line cannot come back

When the user asks an agent to forget something, the agent deletes the line from the Vault's current files, and every other agent deletes it from its native memory at its next alignment (principle 2). The line stays in git history. Whether to rewrite that history is the user's choice; me-md neither does it nor detects it.

Deleting is not enough on its own: another agent's cache still holds the fact and may write it back, and a union merge can revive a deleted line. So the workflow turns red when a pull request adds a line identical, date included, to any line ever deleted from main. The error message tells the agent what to do: if the line came from its cache, drop it and delete it from native memory; if the user has confirmed today that it should be remembered, record it again with today's date.

## Considered Options

- **Rewriting git history on every forget.** It breaks every agent's clone and open branch, cannot be undone, and would make me-md responsible for something only the user can judge.
- **Leaving it all to the agents.** An exact copy written back from a cache, or revived by a union merge, would get in without anyone noticing.

## Consequences

- A forgotten fact that comes back reworded is not caught by the check. That depends on principle 2, and the eval tests it.
- Until the user rewrites history, every agent with access to the Vault can still read the forgotten fact in git history.
