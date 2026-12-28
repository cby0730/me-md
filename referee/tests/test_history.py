from conftest import FATHER, Vault

from referee import check_pull_request

FORGOTTEN = (
    "fact was deleted from main → if it came from your native memory, remove it here and there;"
    " if the user just asked to remember it, date it today and put the original time in the content"
)


def test_fact_deleted_from_main_cannot_come_back(vault: Vault) -> None:
    vault.commit({"agents/grok/default.md": "Grok.\n"})
    vault.commit(
        {
            "people/father.md": FATHER
            + "- 2026-03 Started learning the cello #src/muse/default\n"
        }
    )
    vault.commit({"people/father.md": FATHER})
    base = vault.main
    head = vault.commit(
        {
            "people/father.md": FATHER
            + "- 2026-03 Started learning the cello #src/grok/default\n"
        },
        "grok/default",
    )

    assert check_pull_request(vault.path, base, head, "grok/default") == [
        f"people/father.md:7 {FORGOTTEN}"
    ]


def test_only_facts_count_as_forgotten(vault: Vault) -> None:
    with_summary = FATHER.replace(
        "aliases: [Dad]\n", "aliases: [Dad]\nsummary: Retired teacher\n"
    )
    vault.commit({"people/father.md": with_summary + "\n"})
    vault.commit({"people/father.md": FATHER})
    base = vault.main
    head = vault.commit({"people/father.md": with_summary + "\n"}, "muse/default")

    assert check_pull_request(vault.path, base, head, "muse/default") == []


def test_fact_deleted_in_a_merge_commit_cannot_come_back(vault: Vault) -> None:
    cello = "- 2026-03 Started learning the cello #src/muse/default\n"
    vault.commit({"people/father.md": FATHER + cello})
    vault.commit({"self/profile.md": "---\nid: profile\ntype: self\n---\n"}, "side")
    vault.git("merge", "--no-ff", "--no-commit", "side")
    (vault.path / "people/father.md").write_text(FATHER)
    vault.git(
        "commit", "--all", "--quiet", "--message", "merge side, dropping the cello"
    )
    base = vault.main
    head = vault.commit({"people/father.md": FATHER + cello}, "muse/default")

    assert check_pull_request(vault.path, base, head, "muse/default") == [
        f"people/father.md:7 {FORGOTTEN}"
    ]


def test_line_dropped_inside_a_branch_before_merging_was_never_on_main(
    vault: Vault,
) -> None:
    cello = "- 2026-03 Started learning the cello #src/muse/default\n"
    vault.commit({"people/father.md": FATHER + cello}, "muse/default")
    vault.commit({"people/father.md": FATHER}, "muse/default")
    vault.git(
        "merge", "--no-ff", "--quiet", "--message", "Merge muse/default", "muse/default"
    )
    vault.git("branch", "--delete", "--force", "muse/default")
    base = vault.main
    head = vault.commit({"people/father.md": FATHER + cello}, "muse/default")

    assert check_pull_request(vault.path, base, head, "muse/default") == []
