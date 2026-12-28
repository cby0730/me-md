import subprocess
import tempfile
from pathlib import Path

from referee import git
from referee.checks import check_pull_request
from referee.index import render_index


def merge_pull_request(
    repo: Path, base: str, head: str, branch: str, upstream: str | None = None
) -> str | list[str]:
    """Merge head into base and return the merge commit, or the problems that block it."""
    problems = check_pull_request(repo, base, head, branch, upstream)
    if problems:
        return problems
    with tempfile.TemporaryDirectory() as tmp:
        worktree = Path(tmp) / "merge"
        git.git(repo, "worktree", "add", "--detach", "--quiet", str(worktree), base)
        try:
            try:
                git.commit_as_referee(
                    worktree,
                    "merge",
                    "--no-ff",
                    "--quiet",
                    "-m",
                    f"Merge {branch}",
                    head,
                )
            except subprocess.CalledProcessError:
                return [
                    (
                        f"branch {branch} conflicts with main"
                        " → merge main into your branch, resolve it and push again"
                    )
                ]
            problems = check_pull_request(
                repo,
                base,
                git.git(worktree, "rev-parse", "HEAD").strip(),
                branch,
                upstream,
            )
            if problems:
                return problems
            (worktree / "INDEX.md").write_text(render_index(worktree, "HEAD"))
            git.git(worktree, "add", "INDEX.md")
            git.commit_as_referee(worktree, "commit", "--amend", "--no-edit", "--quiet")
            return git.git(worktree, "rev-parse", "HEAD").strip()
        finally:
            git.git(repo, "worktree", "remove", "--force", str(worktree))
