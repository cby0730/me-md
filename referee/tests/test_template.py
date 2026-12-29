import subprocess
from pathlib import Path

from conftest import TEMPLATE

from referee import check_main


def fresh_vault(path: Path) -> Path:
    """A Vault as GitHub creates it from the template: one commit of the template's files."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=TEMPLATE,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split("\0")[:-1]
    for name in listed:
        if (TEMPLATE / name).is_file():
            (path / name).parent.mkdir(parents=True, exist_ok=True)
            (path / name).write_bytes((TEMPLATE / name).read_bytes())
    subprocess.run(
        ["git", "init", "--quiet", "--initial-branch", "main"], cwd=path, check=True
    )
    subprocess.run(["git", "add", "--all"], cwd=path, check=True)
    subprocess.run(
        ["git", "commit", "--quiet", "--message", "Initial commit"],
        cwd=path,
        check=True,
    )
    return path


def test_template_is_a_green_vault_with_its_index(tmp_path: Path) -> None:
    vault = fresh_vault(tmp_path / "vault")

    problems, index = check_main(vault)

    assert problems == []
    assert (vault / "INDEX.md").read_text() == index
    assert "| self/profile.md | profile | self |  |  |" in index


def test_template_has_what_a_new_vault_needs(tmp_path: Path) -> None:
    vault = fresh_vault(tmp_path / "vault")

    for name in [
        "README.md",
        "LICENSE",
        "AGENTS.md",
        "GLOSSARY.md",
        "INDEX.md",
        ".gitattributes",
        "self/profile.md",
        "skills/me-md/SKILL.md",
    ]:
        assert (vault / name).is_file(), name
