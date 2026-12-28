# The workflow only runs deterministic checks; judgment belongs to the agents

Keeping memory correct takes two kinds of work. Some of it is mechanical: is the file in the right folder, is the date valid, does every link resolve, has this exact line been deleted before. The workflow does all of that, with no LLM, so the same Vault always gets the same verdict. The rest needs judgment: are these two lines the same fact, which of two contradicting facts is true, should this be kept. That is left to the agents, which already have a model and the user in front of them, and which handle it while they read and write.

For the same reason, `AGENTS.md` gives agents five principles and a few desired states (for example, what must be true once install is done), not step-by-step procedures. Platforms differ too much for one procedure to fit all of them, and a capable agent can work out the steps for its own platform.

## Considered Options

- **An LLM inside Actions that deduplicates and summarises.** GitHub Models has been shut down, so this would need the user's own API key stored in the Vault's secrets, cost money on every run, and give different answers for the same input.
- **Fuzzy rules in the workflow, such as opening an issue when two lines are 85% similar.** Any threshold is arbitrary, and it flags lines that merely look alike.
- **Per-platform instructions.** They go stale whenever a platform changes. We only add a short note for a platform after the same problem keeps coming up and no check can catch it.

## Consequences

- The checks cannot tell whether a fact is true. Duplicates and contradictions that differ in wording depend on the agents (principle 4), and an agent that cannot settle one opens an issue for the user.
- A forgotten fact that comes back reworded cannot be blocked mechanically; only principle 2 covers it, and the eval tests it.
