"""Tests for tools/: python3 -m unittest discover -s tests"""
from __future__ import annotations

import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, REPO / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_pack = load("check_pack")
build_exports = load("build_exports")


class PackCopy(unittest.TestCase):
    """Every test breaks its own copy of the real pack."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in ("agents", "personas", "skills", "exports"):
            shutil.copytree(REPO / name, self.root / name)
        self.addCleanup(setattr, check_pack, "ROOT", check_pack.ROOT)
        check_pack.ROOT = self.root

    def replace(self, name: str, old: str, new: str):
        path = self.root / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")


class SafetyCheck(PackCopy):
    def test_the_real_pack_is_safe(self):
        self.assertEqual(check_pack.check_safety(), [])

    def test_agent_without_crisis_path(self):
        self.replace("agents/nyx.md", "point to real help", "carry on")
        self.assertEqual(
            check_pack.check_safety(), ["agents/nyx.md:1: crisis path missing or reworded"]
        )

    def test_manifest_without_crisis_path(self):
        self.replace("personas/CYBER_ZEN.md", "drop the persona", "stay calm")
        self.assertEqual(
            check_pack.check_safety(), ["personas/CYBER_ZEN.md:1: crisis path missing or reworded"]
        )

    def test_new_skill_needs_the_crisis_path_by_default(self):
        folder = self.root / "skills" / "mood-journal"
        folder.mkdir()
        (folder / "SKILL.md").write_text("---\nname: mood-journal\n---\n\nText.\n", encoding="utf-8")
        self.assertEqual(
            check_pack.check_safety(),
            ["skills/mood-journal/SKILL.md:1: crisis path missing or reworded"],
        )

    def test_agent_with_a_writing_tool(self):
        self.replace("agents/nyx.md", "tools: Read, Grep, Glob", "tools: Read, Edit, Bash")
        self.assertEqual(
            check_pack.check_safety(), ["agents/nyx.md:1: agent is not read-only: Bash, Edit"]
        )

    def test_agent_without_tools_field(self):
        self.replace("agents/nyx.md", "tools: Read, Grep, Glob\n", "")
        self.assertEqual(len(check_pack.check_safety()), 1)
        self.assertIn("'tools' missing", check_pack.check_safety()[0])

    def test_agent_without_manifest(self):
        (self.root / "personas" / "NYX.md").unlink()
        self.assertEqual(
            check_pack.check_safety(), ["agents/nyx.md:1: manifest personas/NYX.md missing"]
        )


class Exports(PackCopy):
    def test_committed_exports_are_current(self):
        self.assertEqual(build_exports.stale(REPO, build_exports.build(REPO)), [])

    def test_every_prompt_carries_the_crisis_path(self):
        files = build_exports.build(self.root)
        self.assertEqual(len(files), 6)
        for name, content in files.items():
            with self.subTest(name):
                self.assertIn(check_pack.CRISIS_PATH, " ".join(content.split()))

    def test_every_skill_lands_in_exactly_one_prompt(self):
        files = build_exports.build(self.root)
        prompts = [text for name, text in files.items() if name.startswith("exports/prompts/")]
        for skill in sorted(path.name for path in (self.root / "skills").iterdir()):
            with self.subTest(skill):
                self.assertEqual(sum(f"(`{skill}`)\n" in text for text in prompts), 1)

    def test_every_prompt_names_all_personas_for_the_hand_off(self):
        files = build_exports.build(self.root)
        for name in ("nyx", "vaporfoss", "cyber-zen"):
            with self.subTest(name):
                self.assertIn(
                    "Cyber Zen, Nyx.exe and VaporFoss are separate prompts.",
                    files[f"exports/prompts/{name}.md"],
                )

    def test_opencode_denies_first_and_protects_env_files_last(self):
        text = build_exports.build(self.root)["exports/opencode/agents/nyx.md"]
        order = [text.index(rule) for rule in ('"*": deny', '"*": allow', '"*.env": deny')]
        self.assertEqual(order, sorted(order))

    def test_changed_source_makes_exports_stale(self):
        self.replace("agents/nyx.md", "Six lines or fewer", "Five lines or fewer")
        self.assertEqual(
            build_exports.stale(self.root, build_exports.build(self.root)),
            [
                "exports/opencode/agents/nyx.md: differs from its source",
                "exports/prompts/nyx.md: differs from its source",
            ],
        )

    def test_removed_agent_is_reported_and_cleaned_up(self):
        (self.root / "agents" / "nyx.md").unlink()
        files = build_exports.build(self.root)
        self.assertEqual(
            build_exports.stale(self.root, files),
            [
                # The other prompts name every persona, so they change as well.
                "exports/prompts/cyber-zen.md: differs from its source",
                "exports/prompts/vaporfoss.md: differs from its source",
                "exports/opencode/agents/nyx.md: has no source any more",
                "exports/prompts/nyx.md: has no source any more",
            ],
        )
        build_exports.write(self.root, files)
        self.assertFalse((self.root / "exports" / "prompts" / "nyx.md").exists())
        self.assertTrue((self.root / "exports" / "README.md").exists())
        self.assertEqual(build_exports.stale(self.root, files), [])

    def test_skill_of_an_unknown_persona_is_refused(self):
        self.replace("skills/day-reset/SKILL.md", "(Cyber Zen)", "(Cyber Zorn)")
        with self.assertRaisesRegex(build_exports.SourceError, "Cyber Zorn"):
            build_exports.build(self.root)


if __name__ == "__main__":
    unittest.main()
