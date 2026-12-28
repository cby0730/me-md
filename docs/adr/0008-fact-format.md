# A fact is one dated line tagged with the agent that wrote it

Every platform stores memory differently, but what they all have in common is a single dated statement about something. So a fact in the Vault is one line:

`- 2026-03 Started learning the cello [[ana-lima]] #src/grok/default`

- The date is when it was said or happened, not when it was written to the Vault, so an imported memory keeps its real date. It may be only `YYYY` or `YYYY-MM` when that is all that is known, except in a day's journal file, where it must be that day.
- The content is kept in the user's own words, in their language.
- `[[ana-lima]]` links to another entity's file, here a person.
- The agent-id tag `#src/<platform>/<name>` names the agent that wrote the line and must match the branch it arrived on (see 0002).

## Considered Options

- **The date the fact was learned, or the day it was imported when that is unknown.** A memory imported years later would look new, and a deleted fact written back with a new date would slip past the history check (see 0010).
- **A unique id on every fact** (an Obsidian block id such as `^f-7k2a`). It needs a rule for making ids and a check that they are unique, it can break under union merges, and nothing needs to point at a single fact.
- **An `updated:` field in each file's frontmatter.** Two agents writing the same file at once would both change it, and the union merge would keep both lines, leaving two `updated:` keys; git already records when each line changed.

## Consequences

- With no id, changing a fact means deleting its line and adding a new one.
- The Referee checks only that the date is well formed (and, in the journal, that it matches the file's day); whether it is right is up to the agent.
