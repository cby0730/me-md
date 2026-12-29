import os
import subprocess
from pathlib import Path

IDENTITY = {
    f"GIT_{role}_{field}": value
    for role in ("AUTHOR", "COMMITTER")
    for field, value in (
        ("NAME", "github-actions[bot]"),
        ("EMAIL", "41898282+github-actions[bot]@users.noreply.github.com"),
    )
}


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout


def commit_as_referee(repo: Path, *args: str) -> str:
    """Run a committing git command as the Referee, whatever the caller's identity."""
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
        env={**os.environ, **IDENTITY},
    ).stdout


def files(repo: Path, commit: str) -> list[str]:
    return git(repo, "ls-tree", "-r", "--name-only", "-z", commit).split("\0")[:-1]


def read(repo: Path, commit: str, path: str) -> str:
    return git(repo, "show", f"{commit}:{path}")


def added_lines(repo: Path, base: str, head: str) -> dict[str, set[int]]:
    """Line numbers in head that the branch added since it left base."""
    added: dict[str, set[int]] = {}
    path = ""
    number = 0
    diff = git(repo, "diff", "--unified=0", "--no-renames", f"{base}...{head}")
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line.removeprefix("+++ b/")
        elif line.startswith("@@ "):
            number = int(line.split("+")[1].split(",")[0].split(" ")[0])
        elif line.startswith("+"):
            added.setdefault(path, set()).add(number)
            number += 1
    return added


def changed_paths(repo: Path, base: str, head: str) -> list[str]:
    """Paths the branch added, changed or deleted since it left base."""
    diff = git(repo, "diff", "--name-only", "--no-renames", "-z", f"{base}...{head}")
    return diff.split("\0")[:-1]


def deleted_lines(repo: Path, commit: str, paths: tuple[str, ...]) -> set[str]:
    """Every line ever deleted under paths along the first-parent history of commit."""
    deleted = set()
    in_hunk = False
    log = git(
        repo,
        "log",
        "--first-parent",
        "--patch",
        "--unified=0",
        "--no-renames",
        "--diff-merges=first-parent",
        "--format=",
        commit,
        "--",
        *paths,
    )
    for line in log.splitlines():
        if line.startswith("diff --git "):
            in_hunk = False
        elif line.startswith("@@ "):
            in_hunk = True
        elif in_hunk and line.startswith("-"):
            deleted.add(line[1:])
    return deleted


def blobs(repo: Path, commit: str) -> dict[str, str]:
    """Each file's blob id in commit; equal ids mean byte-equal contents."""
    tree = git(repo, "ls-tree", "-r", "-z", commit).split("\0")[:-1]
    return {
        entry.split("\t", 1)[1]: entry.split("\t", 1)[0].split()[2] for entry in tree
    }
