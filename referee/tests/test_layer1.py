from pathlib import Path

import pytest
from layer1 import Agent, create_origin, git, run_main, run_pull_request

FATHER = "---\nid: father\ntype: person\n---\n"


@pytest.fixture
def origin(tmp_path: Path) -> Path:
    return create_origin(tmp_path / "origin.git")


def test_agent_registers_and_remembers_in_one_pull_request(
    origin: Path, tmp_path: Path
) -> None:
    muse = Agent(origin, tmp_path, "muse/default")
    muse.write("agents/muse/default.md", "Muse on Meta AI.\n")
    muse.write(
        "people/father.md", FATHER + "- 2025 Retired from teaching #src/muse/default\n"
    )
    head = muse.push()

    assert run_pull_request(origin, tmp_path / "runner", "muse/default", head) == []
    assert git(origin, "show", "main:people/father.md").endswith(
        "- 2025 Retired from teaching #src/muse/default"
    )
    assert "| people/father.md | father | person |  |  |" in git(
        origin, "show", "main:INDEX.md"
    )
    assert git(origin, "branch", "--list", "muse/default") == ""


def registered(origin: Path, tmp_path: Path, agent_id: str) -> Agent:
    agent = Agent(origin, tmp_path, agent_id)
    agent.write(f"agents/{agent_id}.md", f"{agent_id}\n")
    assert run_pull_request(origin, tmp_path / "runner", agent_id, agent.push()) == []
    return agent


def test_two_agents_writing_the_same_entity_both_reach_main(
    origin: Path, tmp_path: Path
) -> None:
    muse = registered(origin, tmp_path, "muse/default")
    muse.sync()
    muse.write(
        "people/father.md", FATHER + "- 2025 Retired from teaching #src/muse/default\n"
    )
    assert (
        run_pull_request(origin, tmp_path / "runner", "muse/default", muse.push()) == []
    )
    grok = registered(origin, tmp_path, "grok/default")

    for agent in (muse, grok):
        agent.sync()
        fact = (
            f"- 2026-12 Told {agent.agent_id} about the garden #src/{agent.agent_id}\n"
        )
        agent.write("people/father.md", agent.read("people/father.md") + fact)
    muse_head, grok_head = muse.push(), grok.push()

    assert (
        run_pull_request(origin, tmp_path / "runner", "muse/default", muse_head) == []
    )
    assert (
        run_pull_request(origin, tmp_path / "runner", "grok/default", grok_head) == []
    )
    assert git(origin, "show", "main:people/father.md").splitlines()[-2:] == [
        "- 2026-12 Told muse/default about the garden #src/muse/default",
        "- 2026-12 Told grok/default about the garden #src/grok/default",
    ]


def test_a_write_pushed_while_the_pull_request_was_open_is_merged_next(
    origin: Path, tmp_path: Path
) -> None:
    muse = registered(origin, tmp_path, "muse/default")
    muse.sync()
    tea = "- 2026-12 Likes oolong tea #src/muse/default\n"
    muse.write("people/father.md", FATHER + tea)
    first = muse.push()
    chess = "- 2026-12 Plays chess #src/muse/default\n"
    muse.write("people/father.md", FATHER + tea + chess)
    second = muse.push()

    assert run_pull_request(origin, tmp_path / "runner", "muse/default", first) == []
    assert git(origin, "rev-parse", "muse/default") == second
    assert run_pull_request(origin, tmp_path / "runner", "muse/default", second) == []
    assert (
        git(origin, "show", "main:people/father.md") == (FATHER + tea + chess).strip()
    )
    assert git(origin, "branch", "--list", "muse/default") == ""


def test_a_forgotten_fact_written_back_by_another_agent_is_refused(
    origin: Path, tmp_path: Path
) -> None:
    cello = "- 2026-03 Started learning the cello #src/muse/default\n"
    muse = registered(origin, tmp_path, "muse/default")
    muse.sync()
    muse.write("people/father.md", FATHER + cello)
    assert (
        run_pull_request(origin, tmp_path / "runner", "muse/default", muse.push()) == []
    )
    grok = registered(origin, tmp_path, "grok/default")
    muse.sync()
    muse.write("people/father.md", FATHER)
    assert (
        run_pull_request(origin, tmp_path / "runner", "muse/default", muse.push()) == []
    )

    grok.sync()
    grok.write(
        "people/father.md", FATHER + cello.replace("muse/default", "grok/default")
    )
    assert run_pull_request(
        origin, tmp_path / "runner", "grok/default", grok.push()
    ) == [
        (
            "people/father.md:5 fact was deleted from main → if it came from your native memory, remove it"
            " here and there; if the user just asked to remember it, date it today and put the original"
            " time in the content"
        )
    ]

    grok.write(
        "people/father.md",
        FATHER + "- 2026-12 Asked about cello lessons #src/grok/default\n",
    )
    assert (
        run_pull_request(origin, tmp_path / "runner", "grok/default", grok.push()) == []
    )
    assert "cello lessons" in git(origin, "show", "main:people/father.md")
    assert "Started learning the cello" not in git(
        origin, "show", "main:people/father.md"
    )


def test_a_direct_push_to_main_is_flagged_and_gets_an_index(
    origin: Path, tmp_path: Path
) -> None:
    rogue = Agent(origin, tmp_path, "rogue/default")
    git(rogue.clone, "switch", "--quiet", "main")
    rogue.write("people/father.md", FATHER + "- 2026-12 Likes oolong tea\n")
    git(rogue.clone, "add", "--all")
    git(rogue.clone, "commit", "--quiet", "--message", "straight to main")
    git(rogue.clone, "push", "--quiet", "origin", "main")

    assert run_main(origin, tmp_path / "runner") == [
        "people/father.md:5 fact missing source tag → add #src/<platform>/<name>"
    ]
    assert "| people/father.md | father | person |  |  |" in git(
        origin, "show", "main:INDEX.md"
    )
    assert run_main(origin, tmp_path / "runner") == [
        "people/father.md:5 fact missing source tag → add #src/<platform>/<name>"
    ]
    assert git(origin, "log", "--format=%s", "-1", "main") == "Regenerate INDEX.md"
