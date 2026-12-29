import subprocess
from pathlib import Path

import pytest
from conftest import PROFILE, TEMPLATE, Vault

from referee import check_pull_request, merge_pull_request

ATTRIBUTES = (TEMPLATE / ".gitattributes").read_text()
V1 = {
    ".gitattributes": ATTRIBUTES,
    "AGENTS.md": "Principles v1.\n",
    "docs/old.md": "Old.\n",
    "self/profile.md": PROFILE,
}
V2 = {
    ".gitattributes": ATTRIBUTES,
    "AGENTS.md": "Principles v2.\n",
    "README.md": "Install me-md.\n",
    "self/profile.md": PROFILE,
}


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout.strip()


@pytest.fixture
def upstream(tmp_path: Path) -> Path:
    """Public me-md with releases v0.1.0 and v0.2.0."""
    path = tmp_path / "me-md"
    path.mkdir()
    git(path, "init", "--quiet", "--initial-branch", "main")
    for tag, files in (("v0.1.0", V1), ("v0.2.0", V2)):
        git(path, "rm", "-r", "--quiet", "--ignore-unmatch", ".")
        for name, text in files.items():
            (path / name).parent.mkdir(parents=True, exist_ok=True)
            (path / name).write_text(text)
        git(path, "add", "--all")
        git(path, "commit", "--quiet", "--message", tag)
        git(path, "tag", tag)
    return path


def version(upstream: Path, tag: str) -> str:
    return f"{tag} {git(upstream, 'rev-parse', tag + '^{commit}')}\n"


@pytest.fixture
def vault_v1(vault: Vault, upstream: Path) -> Vault:
    vault.commit({**V1, "ME_MD_VERSION": version(upstream, "v0.1.0")})
    return vault


def test_update_to_a_newer_release_passes(vault_v1: Vault, upstream: Path) -> None:
    base = vault_v1.main
    head = vault_v1.commit(
        {**V2, "docs/old.md": None, "ME_MD_VERSION": version(upstream, "v0.2.0")},
        "me-md/update",
    )

    assert (
        check_pull_request(
            vault_v1.path, base, head, "me-md/update", upstream=str(upstream)
        )
        == []
    )


def test_version_must_be_an_upstream_tag(vault_v1: Vault, upstream: Path) -> None:
    base = vault_v1.main
    sha = git(upstream, "rev-parse", "v0.2.0^{commit}")
    head = vault_v1.commit(
        {**V2, "docs/old.md": None, "ME_MD_VERSION": f"v0.3.0 {sha}\n"}, "me-md/update"
    )

    assert check_pull_request(
        vault_v1.path, base, head, "me-md/update", upstream=str(upstream)
    ) == ["ME_MD_VERSION:1 upstream has no tag v0.3.0 → name a released version"]


def test_tag_must_point_to_the_recorded_commit(vault_v1: Vault, upstream: Path) -> None:
    base = vault_v1.main
    other = git(upstream, "rev-parse", "v0.1.0^{commit}")
    head = vault_v1.commit(
        {**V2, "docs/old.md": None, "ME_MD_VERSION": f"v0.2.0 {other}\n"},
        "me-md/update",
    )

    assert check_pull_request(
        vault_v1.path, base, head, "me-md/update", upstream=str(upstream)
    ) == [
        "ME_MD_VERSION:1 upstream tag v0.2.0 points to another commit → copy the tag's commit SHA"
    ]


def test_version_must_not_go_back(vault: Vault, upstream: Path) -> None:
    vault.commit({**V2, "ME_MD_VERSION": version(upstream, "v0.2.0")})
    base = vault.main
    head = vault.commit(
        {**V1, "README.md": None, "ME_MD_VERSION": version(upstream, "v0.1.0")},
        "me-md/update",
    )

    assert check_pull_request(
        vault.path, base, head, "me-md/update", upstream=str(upstream)
    ) == ["ME_MD_VERSION:1 v0.1.0 is older than main's v0.2.0 → name a newer release"]


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        (
            {"AGENTS.md": "Principles v1.\n"},
            "AGENTS.md:1 differs from upstream v0.2.0 → copy it from the tag",
        ),
        (
            {"docs/old.md": "Old.\n"},
            "docs/old.md:1 is not in upstream v0.2.0 → delete it",
        ),
        (
            {"README.md": None},
            "README.md:1 is missing; upstream v0.2.0 has it → add it from the tag",
        ),
    ],
    ids=["differs", "left-behind", "missing"],
)
def test_template_files_must_equal_the_release(
    vault_v1: Vault, upstream: Path, change: dict[str, str | None], problem: str
) -> None:
    base = vault_v1.main
    head = vault_v1.commit(
        {
            **V2,
            "docs/old.md": None,
            "ME_MD_VERSION": version(upstream, "v0.2.0"),
            **change,
        },
        "me-md/update",
    )

    assert check_pull_request(
        vault_v1.path, base, head, "me-md/update", upstream=str(upstream)
    ) == [problem]


def test_update_changes_only_template_files(vault_v1: Vault, upstream: Path) -> None:
    base = vault_v1.main
    head = vault_v1.commit(
        {
            **V2,
            "docs/old.md": None,
            "ME_MD_VERSION": version(upstream, "v0.2.0"),
            "agents/muse/default.md": "Muse, renamed.\n",
        },
        "me-md/update",
    )

    assert check_pull_request(
        vault_v1.path, base, head, "me-md/update", upstream=str(upstream)
    ) == [
        (
            "agents/muse/default.md:1 me-md/update may change only template files and ME_MD_VERSION"
            " → undo this change"
        )
    ]


@pytest.mark.parametrize(
    "text", ["v0.2.0\n", "0.2.0 abc\n", None], ids=["no-sha", "bad-format", "absent"]
)
def test_version_file_must_name_a_tag_and_commit(
    vault_v1: Vault, upstream: Path, text: str | None
) -> None:
    base = vault_v1.main
    head = vault_v1.commit(
        {**V2, "docs/old.md": None, "ME_MD_VERSION": text}, "me-md/update"
    )

    assert check_pull_request(
        vault_v1.path, base, head, "me-md/update", upstream=str(upstream)
    ) == [
        "ME_MD_VERSION:1 is not one line 'vMAJOR.MINOR.PATCH <40-hex commit SHA>' → fix it"
    ]


def test_update_needs_the_upstream(vault_v1: Vault, upstream: Path) -> None:
    base = vault_v1.main
    head = vault_v1.commit(
        {**V2, "docs/old.md": None, "ME_MD_VERSION": version(upstream, "v0.2.0")},
        "me-md/update",
    )

    assert check_pull_request(vault_v1.path, base, head, "me-md/update") == [
        "a template update needs the upstream repo → run the Referee with --upstream"
    ]


def test_update_merges(vault_v1: Vault, upstream: Path) -> None:
    base = vault_v1.main
    head = vault_v1.commit(
        {**V2, "docs/old.md": None, "ME_MD_VERSION": version(upstream, "v0.2.0")},
        "me-md/update",
    )

    merged = merge_pull_request(
        vault_v1.path, base, head, "me-md/update", upstream=str(upstream)
    )

    assert isinstance(merged, str), merged
    assert vault_v1.git("show", f"{merged}:AGENTS.md") == "Principles v2."
