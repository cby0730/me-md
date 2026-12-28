# Agents catch up when they align: eventual consistency, no scheduled syncing

Several agents use the Vault at once (see 0001), so one of them will often know something the others do not know yet. me-md promises eventual consistency: what one agent writes, another agent knows the next time it aligns, which it does before it relies on memory or writes. It does not promise that the other agent learns it in the middle of a conversation. Aligning means looking at the Vault's current state: main, open issues and failed runs (principle 3 in `AGENTS.md`). What an agent has read stays in its context, so in practice it reads the Vault about once per conversation.

## Considered Options

- **A scheduled job on each agent that copies the Vault into native memory.** It is one more thing to set up and to break on every agent, and between runs the copies are still out of date.
- **Pushing changes to every agent as they happen.** That needs a server and a way in that every platform accepts.
- **Also reading other agents' open pull requests when aligning.** It costs every agent many tokens on every alignment, for facts that will reach main soon anyway.
- **Extra rules to make alignment cheaper or stricter**, such as remembering the last commit read, or refusing a merge when main has changed a file since the branch last merged main. They add rules for a problem that has not shown up yet. The stricter check stays in reserve in case testing shows concurrent writes losing facts.

## Consequences

- An agent can answer from out-of-date memory until its next alignment.
- Freshness depends on agents following principle 3. The Referee itself only guarantees that every write is merged against the latest main.
- The Vault's workflow does run once a day, but only to check main (see 0002); it does not bring anything to the agents.
