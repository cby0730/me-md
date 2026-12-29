import os
import subprocess
from pathlib import Path

import pytest
from conftest import TEMPLATE
from ruamel.yaml import YAML

WORKFLOW = TEMPLATE / ".github/workflows/me-md.yml"


def step(name: str) -> str:
    """The bash of one step of the Vault job, as the shell runs it."""
    jobs = YAML(typ="safe").load(WORKFLOW)["jobs"]
    script: str = next(s for s in jobs["vault"]["steps"] if s["name"] == name)["run"]
    return script


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def commit(repo: Path, files: dict[str, str], message: str) -> str:
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text)
    git(repo, "add", "--all")
    git(repo, "commit", "--quiet", "-m", message)
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def upstream(tmp_path: Path) -> Path:
    """Public me-md with releases v0.1.0 and v0.2.0, each with its own Referee."""
    repo = tmp_path / "me-md"
    git(tmp_path, "init", "--quiet", str(repo))
    for tag in ("v0.1.0", "v0.2.0"):
        commit(repo, {"referee/run": f"referee {tag}\n"}, tag)
        git(repo, "tag", tag)
    return repo


def get_referee(tmp_path: Path, versions: list[str]) -> Path:
    """Run the step on a Vault whose main had these ME_MD_VERSION contents in turn."""
    vault = tmp_path / "vault-origin"
    git(tmp_path, "init", "--quiet", "--initial-branch", "main", str(vault))
    for version in versions:
        commit(vault, {"ME_MD_VERSION": version}, "Update me-md")
    work = tmp_path / "runner"
    work.mkdir()
    git(work, "clone", "--quiet", str(vault), "vault")
    return work


def run(work: Path, upstream: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "bash",
            "--noprofile",
            "--norc",
            "-eo",
            "pipefail",
            "-c",
            step("Get the Referee"),
        ],
        cwd=work,
        env={**os.environ, "UPSTREAM": str(upstream)},
        capture_output=True,
        text=True,
        check=False,
    )


def release(upstream: Path, tag: str) -> str:
    return f"{tag} {git(upstream, 'rev-parse', tag)}\n"


def test_downloads_the_referee_of_the_recorded_release(
    tmp_path: Path, upstream: Path
) -> None:
    work = get_referee(tmp_path, [release(upstream, "v0.1.0")])

    result = run(work, upstream)

    assert result.returncode == 0, result.stdout + result.stderr
    assert (work / "referee/run").read_text() == "referee v0.1.0\n"


@pytest.mark.parametrize(
    ("version", "error"),
    [
        ("v0.1.0 " + "0" * 40 + "\n", "upstream tag v0.1.0 points to another commit"),
        ("v0.9.0 " + "0" * 40 + "\n", "upstream has no tag v0.9.0"),
        ("v0.1.0\n", "ME_MD_VERSION:1 is not one line"),
    ],
)
def test_refuses_a_version_upstream_does_not_vouch_for(
    tmp_path: Path, upstream: Path, version: str, error: str
) -> None:
    work = get_referee(tmp_path, [version])

    result = run(work, upstream)

    assert result.returncode == 1
    assert f"::error::{error}" in result.stdout
    assert not (work / "referee").exists()


def test_takes_the_newer_release_after_an_update(
    tmp_path: Path, upstream: Path
) -> None:
    work = get_referee(
        tmp_path, [release(upstream, "v0.1.0"), release(upstream, "v0.2.0")]
    )

    result = run(work, upstream)

    assert result.returncode == 0, result.stdout + result.stderr
    assert (work / "referee/run").read_text() == "referee v0.2.0\n"


def test_refuses_a_release_older_than_one_main_used(
    tmp_path: Path, upstream: Path
) -> None:
    work = get_referee(
        tmp_path, [release(upstream, "v0.2.0"), release(upstream, "v0.1.0")]
    )

    result = run(work, upstream)

    assert result.returncode == 1
    assert (
        "::error::ME_MD_VERSION:1 v0.1.0 is older than v0.2.0, which main used before"
        in result.stdout
    )
    assert not (work / "referee").exists()
