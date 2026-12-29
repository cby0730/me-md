from conftest import FATHER, Vault

from referee import check_main, check_pull_request

TOKEN = "ghp_" + "R7xK2mQ9vL4pZ8nW3tY6bC1dF5gH0jS2aE4u"


def test_secret_in_a_branch_commit_is_reported_without_quoting_it(vault: Vault) -> None:
    base = vault.main
    head = vault.commit(
        {
            "people/father.md": FATHER
            + f"- 2026-12 Shared token {TOKEN} #src/muse/default\n"
        },
        "muse/default",
    )

    problems = check_pull_request(vault.path, base, head, "muse/default")

    assert problems == [
        (
            f"people/father.md:7 a secret (github-pat) is in commit {head[:7]}"
            " → rewrite your branch without it and ask the user to revoke it"
        )
    ]
    assert TOKEN not in "".join(problems)


def test_secret_anywhere_in_main_history_is_reported(vault: Vault) -> None:
    leaked = vault.commit(
        {
            "notes/setup.md": f"---\nid: setup\ntype: note\n---\n- 2026-12 Token {TOKEN} #src/muse/default\n"
        }
    )
    vault.commit({"notes/setup.md": "---\nid: setup\ntype: note\n---\n"})

    problems, _ = check_main(vault.path)

    assert problems == [
        (
            f"notes/setup.md:5 a secret (github-pat) is in commit {leaked[:7]}"
            " → ask the user to revoke it and decide whether to rewrite the Vault's history"
        )
    ]
