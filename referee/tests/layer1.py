"""Layer 1: a bare repo stands in for GitHub, a script for the workflow shell."""

import subprocess
import sys
from pathlib import Path

from conftest import PROFILE, TEMPLATE


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout.strip()


def create_origin(path: Path) -> Path:
    """A bare repo holding a fresh Vault, as if created from the template."""
    seed = path.with_name(path.name + "-seed")
    seed.mkdir()
    git(seed, "init", "--quiet", "--initial-branch", "main")
    (seed / ".gitattributes").write_text((TEMPLATE / ".gitattributes").read_text())
    (seed / "self").mkdir()
    (seed / "self/profile.md").write_text(PROFILE)
    git(seed, "add", "--all")
    git(seed, "commit", "--quiet", "--message", "Create Vault from template")
    git(path.parent, "clone", "--quiet", "--bare", str(seed), str(path))
    return path


class Agent:
    """One agent with its own clone, working on the branch named after its agent-id."""

    def __init__(self, origin: Path, workdir: Path, agent_id: str) -> None:
        self.agent_id = agent_id
        self.clone = workdir / agent_id.replace("/", "-")
        git(workdir, "clone", "--quiet", str(origin), str(self.clone))
        git(self.clone, "switch", "--quiet", "--create", agent_id)

    def sync(self) -> None:
        """Merge the latest main into the branch, as every agent does before writing."""
        git(self.clone, "fetch", "--quiet", "--prune", "origin")
        git(self.clone, "merge", "--quiet", "--no-edit", "origin/main")

    def write(self, path: str, text: str) -> None:
        file = self.clone / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)

    def read(self, path: str) -> str:
        return (self.clone / path).read_text()

    def push(self) -> str:
        """Commit and push; return the head SHA that the pull request event carries."""
        git(self.clone, "add", "--all")
        git(self.clone, "commit", "--quiet", "--message", f"{self.agent_id} writes")
        git(self.clone, "push", "--quiet", "origin", self.agent_id)
        return git(self.clone, "rev-parse", "HEAD")


def referee(*args: str | Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "referee", *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )


def run_pull_request(origin: Path, runner: Path, branch: str, head: str) -> list[str]:
    """What the shell does for one pull request event; returns the problems, if any."""
    git(origin.parent, "clone", "--quiet", str(origin), str(runner))
    try:
        base = git(runner, "rev-parse", "origin/main")
        result = referee("merge", runner, base, head, branch)
        if result.returncode:
            return result.stdout.splitlines()
        merged = result.stdout.strip()
        git(runner, "push", "--quiet", "origin", f"{merged}:refs/heads/main")
        subprocess.run(
            [
                "git",
                "push",
                "--quiet",
                f"--force-with-lease=refs/heads/{branch}:{head}",
                "origin",
                f":refs/heads/{branch}",
            ],
            cwd=runner,
            capture_output=True,
            check=False,
        )
        return []
    finally:
        subprocess.run(["rm", "-rf", str(runner)], check=True)


def run_main(origin: Path, runner: Path) -> list[str]:
    """What the shell does on a push to main; commits INDEX.md when it changed."""
    git(origin.parent, "clone", "--quiet", str(origin), str(runner))
    try:
        result = referee("main", runner)
        if git(runner, "status", "--porcelain", "INDEX.md"):
            git(runner, "add", "INDEX.md")
            git(runner, "commit", "--quiet", "--message", "Regenerate INDEX.md")
            git(runner, "push", "--quiet", "origin", "main")
        return result.stdout.splitlines()
    finally:
        subprocess.run(["rm", "-rf", str(runner)], check=True)
