import json
import re
import subprocess
from datetime import date
from importlib import resources
from pathlib import Path
from typing import Any

import fastjsonschema
from ruamel.yaml import YAML
from ruamel.yaml.constructor import DuplicateKeyError
from ruamel.yaml.error import MarkedYAMLError
from skills_ref.errors import ParseError
from skills_ref.parser import parse_frontmatter
from skills_ref.validator import validate_metadata

from referee import git, tools

SCHEMA = json.loads(
    resources.files("referee").joinpath("entity.schema.json").read_text()
)
DIRECTORIES: dict[str, str] = SCHEMA["directories"]
TYPES = {directory: type_ for type_, directory in DIRECTORIES.items()}
ENTITY_DIRS = tuple(TYPES)
validate = fastjsonschema.compile(SCHEMA)
yaml = YAML(typ="safe", pure=True)

MEMORY_DIRS = ("self/", "people/", "orgs/", "workstreams/", "journal/", "notes/")
DATE = re.compile(r"- (\d{4}(?:-\d{2}(?:-\d{2})?)?) ")
UPDATE_BRANCH = "me-md/update"
VERSION = re.compile(r"(v\d+\.\d+\.\d+) ([0-9a-f]{40})\n?")
AGENT_ID = re.compile(r"[a-z0-9-]+/[a-z0-9-]+")
SOURCE = re.compile(r" #src/([a-z0-9-]+/[a-z0-9-]+)$")


HIDDEN = re.compile("<!--|[\u202a-\u202e\u2066-\u2069\U000e0000-\U000e007f]")
ENTITY_PATH = re.compile(r"[a-z]+/[^/]+\.md")
JOURNAL = re.compile(r"journal/(\d{4})/(\1-\d{2}-\d{2})\.md")
LINK = re.compile(r"\[\[([^\[\]]*)\]\]")

Problem = tuple[str, int, str]

FORGOTTEN = (
    "fact was deleted from main → if it came from your native memory, remove it here and there;"
    " if the user just asked to remember it, date it today and put the original time in the content"
)


def check_pull_request(
    repo: Path, base: str, head: str, branch: str, upstream: str | None = None
) -> list[str]:
    problems: list[Problem] = []
    if branch == UPDATE_BRANCH:
        check_template_update(repo, base, head, upstream, problems)
    else:
        check_agent_branch(repo, base, head, branch, problems)
    added = git.added_lines(repo, base, head)
    texts = check_tree(repo, head, branch, added, problems)
    forgotten = {
        SOURCE.sub("", line)
        for line in git.deleted_lines(repo, base, MEMORY_DIRS)
        if DATE.match(line)
    }
    for path, numbers in added.items():
        for number in numbers:
            line = texts[path][number - 1] if path in texts else ""
            if DATE.match(line) and SOURCE.sub("", line) in forgotten:
                problems.append((path, number, FORGOTTEN))
    for secret in find_secrets(repo, f"{base}..{head}"):
        problems.append(
            (
                secret["File"],
                secret["StartLine"],
                (
                    f"a secret ({secret['RuleID']}) is in commit {secret['Commit'][:7]}"
                    " → rewrite your branch without it and ask the user to revoke it"
                ),
            )
        )
    return formatted(problems)


def check_agent_branch(
    repo: Path, base: str, head: str, branch: str, problems: list[Problem]
) -> None:
    """A registered agent's branch changes only what agents may change."""
    if not AGENT_ID.fullmatch(branch):
        problems.append(
            (
                "",
                0,
                (
                    f"branch {branch} is not an agent-id <platform>/<name> in lowercase kebab-case"
                    " → push to a branch named after your agent-id"
                ),
            )
        )
    elif branch.startswith("me-md/"):
        problems.append(
            (
                "",
                0,
                f"branch {branch} uses the reserved platform me-md → use your platform's name",
            )
        )
    elif f"agents/{branch}.md" not in git.files(repo, head):
        problems.append(
            (
                "",
                0,
                (
                    f"branch {branch} is not a registered agent"
                    f" → add agents/{branch}.md in this pull request"
                ),
            )
        )
    for path in git.changed_paths(repo, base, head):
        if not may_change(path, branch):
            problems.append(
                (
                    path,
                    1,
                    (
                        f"an agent may change only memory folders, skills/<name>/ and agents/{branch}.md"
                        " → undo this change"
                    ),
                )
            )


def check_template_update(
    repo: Path, base: str, head: str, upstream: str | None, problems: list[Problem]
) -> None:
    """A template update makes the template files equal to the upstream release it names."""
    for path in git.changed_paths(repo, base, head):
        if not (is_template(path) or path == "ME_MD_VERSION"):
            problems.append(
                (
                    path,
                    1,
                    (
                        f"{UPDATE_BRANCH} may change only template files and ME_MD_VERSION"
                        " → undo this change"
                    ),
                )
            )
    text = (
        git.read(repo, head, "ME_MD_VERSION")
        if "ME_MD_VERSION" in git.files(repo, head)
        else ""
    )
    named = VERSION.fullmatch(text)
    if not named:
        problems.append(
            (
                "ME_MD_VERSION",
                1,
                "is not one line 'vMAJOR.MINOR.PATCH <40-hex commit SHA>' → fix it",
            )
        )
        return
    if upstream is None:
        problems.append(
            (
                "",
                0,
                "a template update needs the upstream repo → run the Referee with --upstream",
            )
        )
        return
    tag, sha = named[1], named[2]
    try:
        git.git(
            repo,
            "fetch",
            "--quiet",
            "--no-tags",
            str(upstream),
            f"+refs/tags/{tag}:refs/me-md/{tag}",
        )
    except subprocess.CalledProcessError:
        problems.append(
            ("ME_MD_VERSION", 1, f"upstream has no tag {tag} → name a released version")
        )
        return
    if git.git(repo, "rev-parse", f"refs/me-md/{tag}^{{commit}}").strip() != sha:
        problems.append(
            (
                "ME_MD_VERSION",
                1,
                f"upstream tag {tag} points to another commit → copy the tag's commit SHA",
            )
        )
        return
    if "ME_MD_VERSION" in git.files(repo, base):
        current = git.read(repo, base, "ME_MD_VERSION").split()[0]
        if release(tag) < release(current):
            problems.append(
                (
                    "ME_MD_VERSION",
                    1,
                    f"{tag} is older than main's {current} → name a newer release",
                )
            )
    released = {
        p: b for p, b in git.blobs(repo, f"refs/me-md/{tag}").items() if is_template(p)
    }
    ours = {p: b for p, b in git.blobs(repo, head).items() if is_template(p)}
    for path in sorted(released.keys() | ours.keys()):
        if path not in released:
            problems.append((path, 1, f"is not in upstream {tag} → delete it"))
        elif path not in ours:
            problems.append(
                (path, 1, f"is missing; upstream {tag} has it → add it from the tag")
            )
        elif released[path] != ours[path]:
            problems.append(
                (path, 1, f"differs from upstream {tag} → copy it from the tag")
            )


def is_template(path: str) -> bool:
    """Whether path belongs to the template rather than to the user."""
    user_skill = path.startswith("skills/") and not path.startswith("skills/me-md/")
    return not (
        path.startswith((*MEMORY_DIRS, "agents/"))
        or user_skill
        or path in ("INDEX.md", "ME_MD_VERSION")
    )


def release(tag: str) -> tuple[int, ...]:
    return tuple(int(part) for part in tag.removeprefix("v").split("."))


def find_secrets(repo: Path, log_opts: str) -> list[dict[str, Any]]:
    """gitleaks findings, with the secrets themselves redacted."""
    report = subprocess.run(
        [
            str(tools.gitleaks()),
            "git",
            "--log-opts",
            log_opts,
            "--redact",
            "--no-banner",
            "--exit-code",
            "0",
            "--report-format",
            "json",
            "--report-path",
            "-",
            str(repo),
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    findings: list[dict[str, Any]] = json.loads(report)
    return findings


def check_tree(
    repo: Path,
    commit: str,
    branch: str,
    added: dict[str, set[int]],
    problems: list[Problem],
) -> dict[str, list[str]]:
    """Check every file in commit; return the memory files' lines."""
    files = git.files(repo, commit)
    texts = {}
    for path in files:
        if path.startswith("journal/"):
            named = JOURNAL.fullmatch(path)
            if not (named and is_real_date(named[2])):
                problems.append(
                    (
                        path,
                        1,
                        "journal file is not named journal/YYYY/YYYY-MM-DD.md → rename it",
                    )
                )
                continue
        elif path.startswith(ENTITY_DIRS):
            if not ENTITY_PATH.fullmatch(path):
                problems.append(
                    (
                        path,
                        1,
                        "memory folders hold only <folder>/<id>.md → move or delete it",
                    )
                )
                continue
        else:
            continue
        texts[path] = git.read(repo, commit, path).splitlines()
    for path in files:
        if not path.startswith("agents/"):
            continue
        if not AGENT_ID.fullmatch(path.removeprefix("agents/").removesuffix(".md")):
            problems.append(
                (
                    path,
                    1,
                    "registration is not at agents/<platform>/<name>.md → move it",
                )
            )
        if git.read(repo, commit, path).startswith("---\n"):
            problems.append(
                (
                    path,
                    1,
                    "registration has frontmatter → remove it; the path is the agent-id",
                )
            )
    for skill in sorted(
        {
            path.split("/")[1]
            for path in files
            if path.count("/") >= 2 and path.startswith("skills/")
        }
    ):
        for error in check_skill(repo, commit, skill, files):
            problems.append(
                (
                    f"skills/{skill}/SKILL.md",
                    1,
                    f"{error} → fix it to follow the Agent Skills format",
                )
            )
    frontmatters = {}
    for path, lines in texts.items():
        if path.startswith(ENTITY_DIRS):
            frontmatter = check_frontmatter(path, lines, problems)
            if frontmatter:
                frontmatters[path] = frontmatter
    owners: dict[str, set[str]] = {}
    for path, frontmatter in frontmatters.items():
        for name in [frontmatter["id"], *frontmatter.get("aliases", [])]:
            owners.setdefault(name, set()).add(path)
    for paths in owners.values():
        for path in paths:
            for other in sorted(paths - {path}):
                problems.append(
                    (
                        path,
                        1,
                        f"an id or alias is also used by {other} → make it unique",
                    )
                )
    names = set(owners)
    for path, lines in texts.items():
        for number, line in enumerate(lines, 1):
            if HIDDEN.search(line):
                problems.append(
                    (
                        path,
                        number,
                        (
                            "line can hide text (HTML comment, bidi control or tag character)"
                            " → remove it"
                        ),
                    )
                )
        check_body(path, lines, branch, added.get(path, set()), names, problems)
    return texts


def formatted(problems: list[Problem]) -> list[str]:
    return [
        f"{path}:{line} {message}" if path else message
        for path, line, message in sorted(problems)
    ]


def check_frontmatter(
    path: str, lines: list[str], problems: list[Problem]
) -> dict[str, Any] | None:
    try:
        frontmatter: dict[str, Any] = validate(
            yaml.load("\n".join(lines[1 : body_start(lines) - 1]))
        )
    except DuplicateKeyError as error:
        problems.append(
            (
                path,
                error.problem_mark.line + 2,
                "frontmatter repeats a key → keep only one",
            )
        )
        return None
    except MarkedYAMLError as error:
        problems.append(
            (
                path,
                error.problem_mark.line + 2,
                "frontmatter is not valid YAML → fix the syntax",
            )
        )
        return None
    except fastjsonschema.JsonSchemaValueException as error:
        problems.append((path, 1, f"frontmatter{error.message.removeprefix('data')}"))
        return None
    name = path.rsplit("/", 1)[-1].removesuffix(".md")
    if frontmatter["id"] != name:
        problems.append(
            (
                path,
                1,
                f"id is not the file name → change id to {name} or rename the file",
            )
        )
    directory = path.split("/")[0] + "/"
    if DIRECTORIES[frontmatter["type"]] != directory:
        problems.append(
            (
                path,
                1,
                (
                    f"type {frontmatter['type']} belongs in {DIRECTORIES[frontmatter['type']]}"
                    f" → move the file or change type to {TYPES[directory]}"
                ),
            )
        )
    return frontmatter


def check_body(
    path: str,
    lines: list[str],
    branch: str,
    added: set[int],
    names: set[str],
    problems: list[Problem],
) -> None:
    journal = path.startswith("journal/")
    journal_day = path.rsplit("/", 1)[-1].removesuffix(".md") if journal else None
    start = 0 if journal else body_start(lines)
    seen: dict[str, int] = {}
    for number, line in enumerate(lines[start:], start + 1):
        if not line.strip():
            continue
        if not line.startswith("- "):
            problems.append(
                (
                    path,
                    number,
                    f"line is not a fact → write it as - YYYY-MM-DD content #src/{branch}",
                )
            )
            continue
        dated = DATE.match(line)
        if not dated:
            problems.append(
                (
                    path,
                    number,
                    "fact missing date → start it with YYYY, YYYY-MM or YYYY-MM-DD",
                )
            )
        elif not is_real_date(dated[1]):
            problems.append(
                (path, number, "fact date is not a real date → fix the month or day")
            )
        elif journal_day and dated[1] != journal_day:
            problems.append(
                (
                    path,
                    number,
                    (
                        f"fact date is not this journal's day → date it {journal_day}"
                        " or move it to another file"
                    ),
                )
            )
        source = SOURCE.search(line)
        if not source:
            problems.append(
                (path, number, f"fact missing source tag → add #src/{branch}")
            )
        elif source[1] != branch and number in added:
            problems.append(
                (
                    path,
                    number,
                    f"fact source tag is not this branch → change it to #src/{branch}",
                )
            )
        fact = SOURCE.sub("", line)
        if fact in seen:
            problems.append(
                (path, number, f"fact repeats line {seen[fact]} → delete one")
            )
        seen.setdefault(fact, number)
        if any(link not in names for link in LINK.findall(line)):
            problems.append(
                (
                    path,
                    number,
                    "a link matches no id or alias → fix the link or add the entity",
                )
            )


def check_skill(repo: Path, commit: str, skill: str, files: list[str]) -> list[str]:
    """The Agent Skills reference validator's errors for skills/<skill>/."""
    path = f"skills/{skill}/SKILL.md"
    if path not in files:
        return ["Missing required file: SKILL.md"]
    try:
        metadata, _ = parse_frontmatter(git.read(repo, commit, path))
    except ParseError as error:
        return [str(error)]
    errors: list[str] = validate_metadata(metadata, Path(skill))
    return errors


def may_change(path: str, branch: str) -> bool:
    if path.startswith(MEMORY_DIRS) or path == f"agents/{branch}.md":
        return True
    parts = path.split("/")
    return parts[0] == "skills" and len(parts) > 2 and parts[1] != "me-md"


def is_real_date(text: str) -> bool:
    try:
        date.fromisoformat((text + "-01-01")[:10])
    except ValueError:
        return False
    return True


def body_start(lines: list[str]) -> int:
    """Index of the first line after the frontmatter, or 0 when there is none."""
    if lines[:1] == ["---"] and "---" in lines[1:]:
        return lines.index("---", 1) + 1
    return 0
