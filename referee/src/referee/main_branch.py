from pathlib import Path

from referee.checks import Problem, check_tree, formatted
from referee.index import render_index


def check_main(repo: Path) -> tuple[list[str], str]:
    """Problems on main, and the INDEX.md that main should have."""
    problems: list[Problem] = []
    check_tree(repo, "main", "<platform>/<name>", {}, problems)
    return formatted(problems), render_index(repo, "main")
