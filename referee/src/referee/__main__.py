import argparse
import sys
from pathlib import Path

from referee import check_main, check_pull_request, merge_pull_request


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m referee")
    commands = parser.add_subparsers(dest="command", required=True)
    for command, help in (
        ("pr", "check a pull request"),
        ("merge", "check and merge a pull request"),
    ):
        sub = commands.add_parser(command, help=help)
        for name in ("repo", "base", "head", "branch"):
            sub.add_argument(name)
        sub.add_argument("--upstream", help="public me-md repo, for template updates")
    commands.add_parser("main", help="check main and write INDEX.md").add_argument(
        "repo"
    )
    args = parser.parse_args()
    if args.command == "main":
        problems, index = check_main(Path(args.repo))
        (Path(args.repo) / "INDEX.md").write_text(index)
    elif args.command == "pr":
        problems = check_pull_request(
            Path(args.repo), args.base, args.head, args.branch, args.upstream
        )
    else:
        merged = merge_pull_request(
            Path(args.repo), args.base, args.head, args.branch, args.upstream
        )
        if isinstance(merged, str):
            print(merged)
            return 0
        problems = merged
    for problem in problems:
        print(problem)
    return 1 if problems else 0


sys.exit(main())
