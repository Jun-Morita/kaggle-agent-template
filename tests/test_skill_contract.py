from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

SKILLS = Path(".claude/skills")
NVIDIA = SKILLS / "nvidia-kaggle-skill"
ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "metadata",
    "compatibility",
}


def read_skill(directory: Path) -> tuple[dict[str, object], str]:
    _, frontmatter, body = (directory / "SKILL.md").read_text(encoding="utf-8").split("---", 2)
    return yaml.safe_load(frontmatter), body


@pytest.mark.parametrize("name", ["nvidia-kaggle-skill", "kaggle-knowledge-research", "pdf"])
def test_skill_discovery_metadata(name: str) -> None:
    directory = SKILLS / name
    assert (Path(".agents/skills") / name / "SKILL.md").samefile(directory / "SKILL.md")
    metadata, body = read_skill(directory)
    assert metadata["name"] == name
    description = metadata["description"]
    serialized_metadata = json.dumps(metadata)

    assert set(metadata) <= ALLOWED_FRONTMATTER_KEYS
    assert len(name) <= 64
    assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)
    assert isinstance(description, str) and 0 < len(description.strip()) <= 1024
    if directory == NVIDIA:
        assert "Use " in description and "Not " in description
    assert "<" not in serialized_metadata and ">" not in serialized_metadata
    compatibility = metadata.get("compatibility", "")
    assert isinstance(compatibility, str) and len(compatibility) <= 500
    assert len(body.splitlines()) <= 500
    assert not (directory / "README.md").exists()


def test_linked_workflows_exist() -> None:
    _, body = read_skill(NVIDIA)
    linked_files = re.findall(r"`\./([^`]+\.md)`", body)

    assert linked_files
    assert all((NVIDIA / path).is_file() for path in linked_files)


def test_submission_history_components_exist() -> None:
    submission_workflow = (NVIDIA / "submission.md").read_text(encoding="utf-8")

    assert (NVIDIA / "scripts/submission_history.py").is_file()
    assert (NVIDIA / "scripts/submission_log.py").is_file()
    assert "submission_history.py" in submission_workflow


def test_evals_cover_triggering_and_non_triggering_queries() -> None:
    evals = json.loads((NVIDIA / "evals/evals.json").read_text(encoding="utf-8"))
    ids = [case["id"] for case in evals]

    assert len(ids) == len(set(ids))
    assert any(case["expected_skill"] == NVIDIA.name for case in evals)
    assert any(case["expected_skill"] is None for case in evals)


def test_instructions_are_shared_across_agents() -> None:
    claude_md = Path("CLAUDE.md").read_text(encoding="utf-8")

    assert Path("AGENTS.md").is_file()
    assert claude_md.splitlines()[0] == "@AGENTS.md"
