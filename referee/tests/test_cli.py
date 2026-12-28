import subprocess
import sys
from pathlib import Path

from conftest import FATHER, Vault


def referee(*args: str | Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "referee", *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_pr_prints_problems_and_fails(vault: Vault) -> None:
    base = vault.main
    head = vault.commit(
        {"people/father.md": FATHER + "- 2026-12 Likes oolong tea\n"}, "muse/default"
    )

    result = referee("pr", vault.path, base, head, "muse/default")

    assert (result.returncode, result.stdout) == (
        1,
        "people/father.md:7 fact missing source tag → add #src/muse/default\n",
    )


def test_merge_prints_the_merge_commit(vault: Vault) -> None:
    base = vault.main
    head = vault.commit(
        {"people/father.md": FATHER + "- 2026-12 Likes oolong tea #src/muse/default\n"},
        "muse/default",
    )

    result = referee("merge", vault.path, base, head, "muse/default")

    assert result.returncode == 0, result.stdout + result.stderr
    assert vault.git("rev-parse", f"{result.stdout.strip()}^2") == head


def test_main_writes_the_index_into_the_working_tree(vault: Vault) -> None:
    result = referee("main", vault.path)

    assert (result.returncode, result.stdout) == (0, "")
    assert (
        "| people/father.md | father | person | Dad |  |"
        in (vault.path / "INDEX.md").read_text()
    )


def test_pr_passes_the_upstream_on(vault: Vault) -> None:
    base = vault.main
    head = vault.commit({"ME_MD_VERSION": "v0.1.0\n"}, "me-md/update")

    result = referee(
        "pr", "--upstream", "/nonexistent", vault.path, base, head, "me-md/update"
    )

    assert (result.returncode, result.stdout) == (
        1,
        "ME_MD_VERSION:1 is not one line 'vMAJOR.MINOR.PATCH <40-hex commit SHA>' → fix it\n",
    )
