# me-md

Lets a person keep their long-term memory in one private GitHub repo that any of their AI agents can take over or stay aligned with, without being tied to any one vendor.

## Language

**me-md**:
The protocol and its public template repo. The template holds only rules and an empty skeleton, never anyone's data. It is also where the **Referee** comes from.
_Avoid_: life-memory

**Vault**:
A person's private repo created from the **me-md** template; the single source of truth for their long-term memory. When the user says "read me-md", they mean their own **Vault**.
_Avoid_: fork, memory store, me-md repo

**Platform**:
A service that provides personal AI agents, such as Grok Bot, ChatGPT dots, Meta Muse, Claude Duet, Hermes or OpenClaw. One **Platform** may host many **Agents**.
_Avoid_: bot, assistant, product

**Agent**:
One AI individual with its own **Native memory**, such as each Grok Bot, each dot, or the user's Muse. A sub-agent without its own memory is not an **Agent**; it acts under its parent **Agent**'s identity.
_Avoid_: bot, assistant, sub-bot

**agent-id**:
An **Agent**'s fixed identity in the **Vault**, made of its **Platform** and a name. Every **Fact** it writes carries this identity.
_Avoid_: bot id, source

**Fact**:
One line of memory in the **Vault**: a date (when it was said or happened, not when it was written; it may be only a year or a month), the content in its original words, and the **agent-id** that wrote it.
_Avoid_: memory entry, memory item

**Entity**:
What a **Fact** is about, one file each: the user, a person, an organization, something in progress, or a note.
_Avoid_: topic, category

**Registration**:
An **Agent** being recorded in the **Vault**, which shows it is installed and able to write.
_Avoid_: onboarding, sign-up

**Alignment**:
An **Agent** looking at the **Vault**'s current state, including unresolved questions and failures, before it relies on memory or writes.
_Avoid_: sync, pull

**Referee**:
The deterministic program that checks and merges every write into the **Vault**, at the **me-md** version the user has chosen. It never judges meaning; it only decides whether a write follows the rules.
_Avoid_: validator, tools, CI

**Template update**:
Moving a **Vault** to a newer **me-md** version, with the user's consent.
_Avoid_: sync, upgrade

**Native memory**:
An AI assistant's own built-in memory, such as MEMORY.md or saved memories. It is not a source of truth; where it disagrees with the **Vault**, the **Vault** wins. Skill copies installed on a **Platform** relate to the **Vault**'s skills the same way.
_Avoid_: bot memory
