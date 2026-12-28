# Agents write through their own branch and a pull request, merged by Actions

The Vault has no server (0001), yet several agents write to it at once and none of them should be able to break it. So each agent pushes to its own branch, named after its agent-id (`<platform>/<name>`), and opens a pull request to main. A workflow checks the pull request. If the checks pass, the workflow merges the pull request on the runner, checks the merged result again, regenerates `INDEX.md` in the same commit, pushes main and deletes the branch. No person reviews it. If the checks fail, the agent that opened the pull request reads the log and fixes it.

Before pushing, the agent merges the latest main into its branch and resolves any conflicts itself. The workflow merges with a union strategy only to cover the gap between that moment and the merge, and it runs one merge at a time.

## Considered Options

- **Agents push straight to main.** Nothing is checked before it lands, and two agents writing at once collide. Free private repos cannot block direct pushes, so the workflow also checks main on every push and once a day, and turns red when main is broken.
- **An inbox folder plus a scheduled agent that consolidates it.** That needs an LLM inside Actions (see 0003) and a schedule, and the inbox becomes a second place where memory waits outside main.

## Consequences

- There is no limit on how often an agent writes. Each agent has one branch, so it has at most one open pull request; while that is open, later writes are pushed to the same branch. Every push still costs at least one Actions minute, and a free account has about 2,000 a month.
- A fact counts as remembered only once its pull request is merged; the agent should not tell the user "remembered" before that.
- The branch name is also the source tag on every fact the agent writes (see 0008), so a branch must belong to a registered agent.
