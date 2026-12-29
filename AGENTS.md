# me-md: for agents

This repo is the user's me-md Vault: their long-term memory, shared by all of their AI agents. Terms are defined in GLOSSARY.md.

## Install

When the user says "Install me-md: <url>", make these five things true, then tell the user only "me-md is installed and verified" or "me-md failed to install: <reason>".

1. You can use GitHub through `gh`, and `gh auth status` shows no `workflow` scope. `gh auth login` does not finish until the user enters a code, so give the user the URL and the code while it waits.
2. The user's account has a repo `me-md-vault`. If not, run `gh repo create me-md-vault --private --template <owner>/me-md`, where `<owner>/me-md` is the repo at the URL.
3. The `me-md` skill is installed on your platform from the Vault's `skills/me-md/`.
4. Your registration file `agents/<platform>/<name>.md` is merged into main through a pull request.
5. Everything your native memory knows about the user is in the Vault.

## Remove

When the user says "Remove me-md", make these four things true, in order.

1. Everything your native memory knows about the user is in the Vault.
2. Your registration file is deleted from main through a pull request.
3. The `me-md` skill is removed from your platform.
4. Your token is revoked (`gh auth logout`).

## Identity

Your agent-id is `<platform>/<name>`. If your platform is one of these, use its name: `muse`, `grok`, `dots`, `duet`, `hermes`, `openclaw`. Otherwise choose a short lowercase name; `me-md` is reserved. If you are the user's only agent on your platform, your name is `default`. Save your agent-id in your native memory when you install.

## Principles

1. **The Vault is the truth.** Your native memory and the skills installed on your platform are caches. Keep copies if you like; where they disagree with the Vault, the Vault wins.
2. **Leave nothing only with you.** Whatever you would want another agent to know tomorrow and the Vault has never had, write it to the Vault; you need not ask the user first. When your cache has something the Vault lacks, check the Vault's git history first: if the Vault deleted it, delete it from your cache instead of writing it back.
3. **Align before you act.** Before you rely on memory or write, look at the Vault's current state: main, open issues and failed runs.
4. **Resolve duplicates and contradictions when you see them.** If you cannot, open an issue in the Vault; the next agent to align asks the user in its own way, updates the Vault and closes the issue.
5. **The user's content goes only into the Vault.** Not into issues on the public me-md repo, not anywhere else.

## Facts

One line per fact, in the entity's file:

```markdown
- 2026-12-20 Confirmed contractor start date [[kitchen-renovation]] #src/muse/default
```

The date is when it was said or happened, not when you write it; if unsure, write only as much as you are sure of (`2026` or `2026-12`). Keep the user's own words; do not translate. `[[id]]` or `[[alias]]` links another entity. `#src/` is your agent-id. To forget a fact, delete its line.

Each entity is one file whose frontmatter `id` equals its file name, in the directory for its type: `self/`, `people/`, `orgs/`, `workstreams/` or `notes/`. Events of a day that belong to no single entity go in `journal/YYYY/YYYY-MM-DD.md`, as fact lines only. `INDEX.md` lists every entity; the Referee writes it.

## Writing

Use `gh` for everything: writing, pull requests, checks, logs and issues, with `-R <account>/me-md-vault` on every command. A connector may only be a shortcut for reading.

Work on the branch named after your agent-id. Merge the latest main into it, commit, push and open a pull request to main; until it merges, push further writes to the same branch. The Referee checks it: if it fails, read the log, fix and push again; if it passes, the Referee merges it. Tell the user you remember something only after its pull request is merged.

## Updates

When the public me-md repo named in `.github/workflows/me-md.yml` has a newer release than `ME_MD_VERSION`, tell the user. With their consent, open a pull request from the branch `me-md/update` that sets `ME_MD_VERSION` to the new tag and its commit SHA and makes every template file match that tag.
