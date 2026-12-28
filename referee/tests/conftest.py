import subprocess
from pathlib import Path

import pytest

TEMPLATE = Path(__file__).parents[2]

PROFILE = """---
id: profile
type: self
---
- 2026-01 Lives in Taipei #src/muse/default
"""

FATHER = """---
id: father
type: person
aliases: [Dad]
---
- 2025 Retired from teaching #src/muse/default
"""

COOKING = (
    "---\nname: cooking\ndescription: Recipes the user cooks often.\n---\nSteam rice.\n"
)


class Vault:
    def __init__(self, path: Path) -> None:
        self.path = path

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=self.path, check=True, capture_output=True, text=True
        ).stdout.strip()

    def commit(self, files: dict[str, str | bytes | None], branch: str = "main") -> str:
        """Commit file contents (None deletes) on branch, creating it from main."""
        if branch != "main":
            if not self.git("branch", "--list", branch):
                self.git("branch", branch, "main")
            self.git("switch", "--quiet", branch)
        for name, text in files.items():
            file = self.path / name
            if text is None:
                file.unlink(missing_ok=True)
                continue
            file.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(text, bytes):
                file.write_bytes(text)
            else:
                file.write_text(text)
        self.git("add", "--all")
        self.git("commit", "--quiet", "--message", "test")
        sha = self.git("rev-parse", "HEAD")
        if branch != "main":
            self.git("switch", "--quiet", "main")
        return sha

    @property
    def main(self) -> str:
        return self.git("rev-parse", "main")


@pytest.fixture(autouse=True)
def isolated_git(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.com")


@pytest.fixture
def vault(tmp_path: Path, isolated_git: None) -> Vault:
    path = tmp_path / "vault"
    path.mkdir()
    subprocess.run(
        ["git", "init", "--quiet", "--initial-branch", "main"], cwd=path, check=True
    )
    v = Vault(path)
    v.commit(
        {
            "self/profile.md": PROFILE,
            "people/father.md": FATHER,
            "agents/muse/default.md": "Muse on Meta AI.\n",
            ".gitattributes": (TEMPLATE / ".gitattributes").read_text(),
        }
    )
    return v
