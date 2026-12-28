from pathlib import Path

from referee.checks import Problem, check_tree, find_secrets, formatted
from referee.index import render_index


def check_main(repo: Path) -> tuple[list[str], str]:
    """Problems on main, and the INDEX.md that main should have."""
    problems: list[Problem] = []
    check_tree(repo, "main", "<platform>/<name>", {}, problems)
    for secret in find_secrets(repo, "main"):
        problems.append(
            (
                secret["File"],
                secret["StartLine"],
                (
                    f"a secret ({secret['RuleID']}) is in commit {secret['Commit'][:7]}"
                    " → ask the user to revoke it and decide whether to rewrite the Vault's history"
                ),
            )
        )
    return formatted(problems), render_index(repo, "main")
