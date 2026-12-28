# Agents write through their own branch and a pull request, merged by the Referee

The Vault has no server (see 0001), yet several agents write to it at once and none of them should be able to break it by mistake. So each agent pushes to its own branch, named after its agent-id (`<platform>/<name>`), and opens a pull request to main. The Vault's workflow runs the Referee, the deterministic checker (see 0004), on the pull request. If the checks pass, the Referee merges the branch on the Actions runner rather than through GitHub's merge button, so that it can check the merged result again and regenerate `INDEX.md` in the same commit; then it pushes main and deletes the branch. No person reviews it. If the checks fail, the agent that opened the pull request reads the log and fixes it.

Before pushing, the agent merges the latest main into its branch and resolves any conflicts itself. Another pull request may still reach main between that push and the Referee's merge. To cover that gap, fact files use git's union merge driver, which keeps lines from both sides instead of stopping on a conflict, and the workflow merges one pull request at a time (a `concurrency` group with `queue: max`, because by default a waiting run is cancelled).

Two branches are exceptions to "one branch per registered agent": the pull request that adds an agent's own registration, and a template update on the reserved branch `me-md/update` (see 0004).

## Considered Options

- **Agents push straight to main.** Nothing is checked before it lands, and two agents writing at once collide.
- **An inbox folder plus a scheduled agent that consolidates it.** That needs an LLM inside Actions (see 0003) and a schedule, and the inbox becomes a second place where memory waits outside main.

## Consequences

- Free private repos cannot block direct pushes to main, so the Referee also checks main after every push and once a day, and the run fails when main is broken.
- There is no limit on how often an agent writes. Each agent has one branch, so it has at most one open pull request; while that is open, later writes are pushed to the same branch. Every run costs Actions minutes, billed per job and rounded up to a whole minute; a free account includes $12 a month, about 2,000 minutes on standard Linux runners.
- A fact counts as remembered only once its pull request is merged; the agent must not tell the user "remembered" before that.
- The Referee rejects a branch that does not belong to a registered agent, apart from the two exceptions above, and every fact a branch adds must carry that branch's agent-id tag (see 0008).
