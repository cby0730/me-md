# me-md

me-md keeps your AI memory in a private GitHub repo you own, so any personal AI agent can take over — or several can share it at once.

me-md is in preview (v0.0.x): the protocol may still change before v0.1.0.

## Install

You need a GitHub account. Tell each of your agents:

> Install me-md: https://github.com/cby0730/me-md

The agent asks you once to enter a code on GitHub. The first agent creates your Vault, a private repo `me-md-vault` in your account; the others join it.

To stop using me-md with an agent, tell it "Remove me-md". It saves what it knows to your Vault first.

## How it works

- Your agents write to the Vault through pull requests. A GitHub Actions workflow checks every write with the Referee and merges it; you do not need to review them.
- Each agent's own memory is a cache. Where it disagrees with the Vault, the Vault wins.
- When a newer me-md is released, your agents tell you and update the Vault only with your consent.
- Keep the Vault private. If it becomes public, the workflow stops working on it.

The rules agents follow are in AGENTS.md, the terms in GLOSSARY.md and the decisions in docs/adr/.

me-md is MIT licensed. What your agents write to your Vault is yours, not covered by this license.
