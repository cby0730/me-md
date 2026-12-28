# The Referee only runs deterministic checks; judgment belongs to the agents

Keeping memory correct takes two kinds of work. Anything a program can decide becomes a check, not a sentence in the agents' instructions: is the file in the right folder, is the date well formed, does every link resolve, has this fact been deleted before. The Referee does all of that with no LLM, so the same Vault always gets the same verdict. The rest needs judgment: are these two lines the same fact, which of two contradicting facts is true, should this be kept. That is left to the agents, which already have a model and the user in front of them, and which handle it while they read and write.

What is left for the agents is written in `AGENTS.md` as a few principles and desired states (for example, what must be true once install is done), not step-by-step procedures. Platforms differ too much for one procedure to fit all of them, and a capable agent can work out the steps for its own platform.

## Considered Options

- **An LLM inside Actions that deduplicates and summarizes.** GitHub Models was retired on 2026-07-30, so this would need the user's own API key stored in the Vault's secrets, cost money on every run, and give different answers for the same input.
- **Fuzzy rules in the Referee, such as opening an issue when two lines are 85% similar.** Any threshold is arbitrary, and it flags lines that merely look alike.
- **Per-platform instructions.** They go stale whenever a platform changes. A short note for one platform is added only after the same problem keeps coming up and no check can catch it.

## Consequences

- The checks cannot tell whether a fact is true. Duplicates and contradictions worded differently are left to the agents (principle 4 in `AGENTS.md`: deal with the duplicates and contradictions you see), and an agent that cannot settle one opens an issue in the Vault and asks the user.
- A forgotten fact that comes back reworded is also left to the agents (see 0010).
