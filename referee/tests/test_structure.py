import pytest
from conftest import COOKING, FATHER, Vault

from referee import check_pull_request


@pytest.mark.parametrize(
    "branch", ["muse", "Muse/default", "muse/default/extra", "muse/HEAD"]
)
def test_branch_must_be_an_agent_id(vault: Vault, branch: str) -> None:
    base = vault.main
    head = vault.commit({"people/father.md": FATHER + "\n"}, "agent")

    assert check_pull_request(vault.path, base, head, branch) == [
        (
            f"branch {branch} is not an agent-id <platform>/<name> in lowercase kebab-case"
            " → push to a branch named after your agent-id"
        )
    ]


def test_branch_must_be_registered_on_main(vault: Vault) -> None:
    base = vault.main
    head = vault.commit({"people/father.md": FATHER + "\n"}, "grok/default")

    assert check_pull_request(vault.path, base, head, "grok/default") == [
        "branch grok/default is not a registered agent → add agents/grok/default.md in this pull request"
    ]


def test_branch_may_register_itself(vault: Vault) -> None:
    base = vault.main
    head = vault.commit({"agents/grok/default.md": "Grok on X.\n"}, "grok/default")

    assert check_pull_request(vault.path, base, head, "grok/default") == []


def test_platform_me_md_is_reserved(vault: Vault) -> None:
    base = vault.main
    head = vault.commit({"agents/me-md/default.md": "Me.\n"}, "me-md/default")

    assert check_pull_request(vault.path, base, head, "me-md/default") == [
        "branch me-md/default uses the reserved platform me-md → use your platform's name"
    ]


@pytest.mark.parametrize(
    "path",
    [
        "AGENTS.md",
        "INDEX.md",
        ".gitattributes",
        ".github/workflows/me-md.yml",
        "referee/src/referee/checks.py",
        "skills/me-md/SKILL.md",
        "agents/grok/default.md",
        "people.md",
    ],
)
def test_branch_may_change_only_memory_skills_and_its_registration(
    vault: Vault, path: str
) -> None:
    base = vault.main
    text = (
        "---\nname: me-md\ndescription: Memory.\n---\n"
        if path.startswith("skills/")
        else "x\n"
    )
    head = vault.commit({path: text}, "muse/default")

    assert check_pull_request(vault.path, base, head, "muse/default") == [
        (
            f"{path}:1 an agent may change only memory folders, skills/<name>/ and agents/muse/default.md"
            " → undo this change"
        )
    ]


def test_branch_may_change_user_skills_and_its_registration(vault: Vault) -> None:
    base = vault.main
    head = vault.commit(
        {
            "skills/cooking/SKILL.md": COOKING,
            "agents/muse/default.md": "Muse, renamed.\n",
        },
        "muse/default",
    )

    assert check_pull_request(vault.path, base, head, "muse/default") == []


def test_registration_has_no_frontmatter(vault: Vault) -> None:
    base = vault.main
    head = vault.commit(
        {"agents/muse/default.md": "---\nid: muse/default\n---\nMuse on Meta AI.\n"},
        "muse/default",
    )

    assert check_pull_request(vault.path, base, head, "muse/default") == [
        "agents/muse/default.md:1 registration has frontmatter → remove it; the path is the agent-id"
    ]


@pytest.mark.parametrize(
    "path",
    ["people/photo.jpg", "people/family/mom.md", "notes/todo.txt"],
)
def test_entity_folders_hold_only_id_md_files(vault: Vault, path: str) -> None:
    base = vault.main
    head = vault.commit({path: b"\x89PNG\r\n\x1a\n\x00\xff"}, "muse/default")

    assert check_pull_request(vault.path, base, head, "muse/default") == [
        f"{path}:1 memory folders hold only <folder>/<id>.md → move or delete it"
    ]


def test_journal_holds_only_day_files(vault: Vault) -> None:
    base = vault.main
    head = vault.commit({"journal/2026/photo.jpg": b"\x89PNG\x00\xff"}, "muse/default")

    assert check_pull_request(vault.path, base, head, "muse/default") == [
        (
            "journal/2026/photo.jpg:1 journal file is not named journal/YYYY/YYYY-MM-DD.md"
            " → rename it"
        )
    ]
