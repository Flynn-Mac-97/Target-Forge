"""Validate the cross-platform Target Forge distribution without third-party packages."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "target-forge"
SKILL_MD = SKILL / "SKILL.md"


def fail(message: str) -> None:
    raise AssertionError(message)


def load_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        fail(f"Invalid JSON in {path.relative_to(ROOT)}: {exc}")


def frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not match:
        fail("SKILL.md must begin with YAML frontmatter")
    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            fail(f"Malformed frontmatter line: {line}")
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip('"\'')
    return values


def run(*args: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        [sys.executable, *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        fail(
            f"Command failed: {' '.join(args)}\n"
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result


def validate_skill() -> None:
    text = SKILL_MD.read_text(encoding="utf-8")
    metadata = frontmatter(text)
    if set(metadata) != {"name", "description"}:
        fail("SKILL.md frontmatter must contain only name and description")
    if metadata["name"] != "target-forge":
        fail("Skill name must match its target-forge directory")
    if not metadata["description"] or len(metadata["description"]) > 200:
        fail("Skill description must be 1-200 characters for Claude compatibility")

    for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
        if "://" in link or link.startswith("#"):
            continue
        target = (SKILL / link).resolve()
        if not target.is_relative_to(SKILL.resolve()) or not target.exists():
            fail(f"Broken or unsafe SKILL.md link: {link}")

    for relative in (
        "agents/openai.yaml",
        "references/p2-contract.schema.json",
        "references/p2-valid-example.json",
        "scripts/lint_contract.py",
        "scripts/render_contract.py",
    ):
        if not (SKILL / relative).is_file():
            fail(f"Missing required skill file: {relative}")

    load_json(SKILL / "references" / "p2-contract.schema.json")
    load_json(SKILL / "references" / "p2-valid-example.json")


def validate_plugin() -> None:
    plugin = load_json(ROOT / ".codex-plugin" / "plugin.json")
    if not isinstance(plugin, dict):
        fail("plugin.json must contain an object")
    if plugin.get("name") != "target-forge" or plugin.get("skills") != "./skills/":
        fail("Codex plugin manifest is not wired to Target Forge")
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(plugin.get("version", ""))):
        fail("Plugin version must use semantic versioning")

    marketplace = load_json(ROOT / ".agents" / "plugins" / "marketplace.json")
    if not isinstance(marketplace, dict) or marketplace.get("name") != "target-forge":
        fail("Marketplace must be named target-forge")
    entries = marketplace.get("plugins")
    if not isinstance(entries, list) or len(entries) != 1:
        fail("Marketplace must expose exactly one plugin")
    source = entries[0].get("source", {})
    if source.get("source") != "url" or source.get("url") != "https://github.com/Flynn-Mac-97/Target-Forge.git":
        fail("Marketplace source must point to this GitHub repository")


def validate_behavior_and_archive() -> None:
    render = SKILL / "scripts" / "render_contract.py"
    lint = SKILL / "scripts" / "lint_contract.py"
    example = SKILL / "references" / "p2-valid-example.json"

    with tempfile.TemporaryDirectory(prefix="target-forge-") as temp:
        rendered = Path(temp) / "contract.md"
        run(str(render), str(example), str(rendered))
        run(str(lint), "--strict", str(rendered))

    run(str(ROOT / "tools" / "build_release.py"))
    archive_path = ROOT / "dist" / "target-forge-claude.zip"
    with ZipFile(archive_path) as archive:
        names = archive.namelist()
        if "target-forge/SKILL.md" not in names:
            fail("Claude archive must contain target-forge/SKILL.md")
        if any(not name.startswith("target-forge/") for name in names):
            fail("Every Claude archive entry must live under target-forge/")
        if any("__pycache__" in name or name.endswith((".pyc", ".pyo")) for name in names):
            fail("Claude archive contains generated Python files")


def main() -> int:
    validate_skill()
    validate_plugin()
    validate_behavior_and_archive()
    print("Target Forge distribution is valid.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
