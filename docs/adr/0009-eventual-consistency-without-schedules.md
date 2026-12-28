# Agents catch up when they align: eventual consistency, no schedules

Several agents use the Vault at once (see 0001), so one of them will often know something the others do not know yet. me-md promises eventual consistency: what one agent writes, another agent knows the next time it aligns, which it does before it relies on memory or writes (principle 3). It does not promise that the other agent learns it in the middle of a conversation. Aligning means looking at the Vault's current state: main, open issues and failed runs. What an agent has read stays in its context, so in practice it reads the Vault about once per conversation.

## Considered Options

- **A scheduled job on each agent that copies the Vault into native memory.** Not every platform can run schedules, each schedule is one more thing to set up and to break, and between runs the copies are still out of date.
- **Pushing changes to every agent as they happen.** That needs a server and a way in that every platform accepts.
- **Also reading other agents' open pull requests when aligning.** It costs every agent many tokens on every alignment, for facts that will reach main soon anyway.
- **Extra rules to make alignment cheaper or stricter**, such as remembering the last commit read, or refusing a merge when a changed file has moved on since the branch was made. They add rules for a problem nobody has seen yet. The stricter check stays in reserve in case the eval shows concurrent writes losing facts.

## Consequences

- An agent can answer from out-of-date memory until its next alignment.
- Freshness depends on agents following principle 3. The workflow itself only guarantees that every write is merged against the latest main.
