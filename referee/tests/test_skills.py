from conftest import COOKING, Vault

from referee import check_pull_request


def test_valid_user_skill_passes(vault: Vault) -> None:
    base = vault.main
    head = vault.commit({"skills/cooking/SKILL.md": COOKING}, "muse/default")

    assert check_pull_request(vault.path, base, head, "muse/default") == []


def test_skill_must_pass_skills_ref(vault: Vault) -> None:
    base = vault.main
    head = vault.commit(
        {"skills/cooking/SKILL.md": "---\nname: cooking\n---\nSteam rice.\n"},
        "muse/default",
    )

    assert check_pull_request(vault.path, base, head, "muse/default") == [
        (
            "skills/cooking/SKILL.md:1 Missing required field in frontmatter: description"
            " → fix it to follow the Agent Skills format"
        )
    ]


def test_skill_folder_needs_a_skill_md(vault: Vault) -> None:
    base = vault.main
    head = vault.commit({"skills/cooking/notes.md": "Steam rice.\n"}, "muse/default")

    assert check_pull_request(vault.path, base, head, "muse/default") == [
        (
            "skills/cooking/SKILL.md:1 Missing required file: SKILL.md"
            " → fix it to follow the Agent Skills format"
        )
    ]
