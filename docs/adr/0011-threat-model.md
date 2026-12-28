# me-md guards against agents' mistakes, not against a malicious agent or release

Every check in me-md assumes agents mean well but make mistakes: a wrong folder, a bad date, a fact written back from a stale cache, a careless edit to the rules. It does not try to stop an agent that is malicious or has been taken over, for example by a prompt injection in a web page it read. Such an agent holds the user's `repo` token (see 0006). With it, the agent can disable the Vault's workflow, make the Vault public, add a webhook that copies every push elsewhere, or write false facts and harmful skills that every other agent then trusts. Stopping that would need a server or a person reviewing every write, which 0001 and 0002 rule out.

The same holds for me-md itself. Each Vault runs the Referee from the release it has accepted, with write access to the Vault, so a malicious release could read or change it. Pinning the commit SHA (see 0004) stops a release from being swapped after the user accepted it; it does not stop a bad release.

Every platform an agent runs on can read the whole Vault. There are no per-agent compartments, because every agent sharing the same memory is the point of me-md.

## Considered Options

- **The user approves every write.** The user becomes a reviewer for every fact, which defeats the point of agents remembering for them.

## Consequences

- Users should connect only agents and platforms they would trust with everything in the Vault.
- A user who wants to limit what the agents' tokens can reach can keep the Vault in a GitHub account used for nothing else.
- A disabled workflow cannot be noticed from inside the Vault: nothing runs, so nothing fails.
