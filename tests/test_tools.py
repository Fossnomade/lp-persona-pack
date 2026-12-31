"""Tests for tools/: python3 -m unittest discover -s tests"""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, REPO / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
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
        for name in ("agents", "personas", "skills", "exports", "de", ".claude-plugin"):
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
        for edition in check_pack.CRISIS_PATH:
            with self.subTest(edition):
                self.assertEqual(check_pack.check_safety(edition), [])

    def test_german_agent_without_crisis_path(self):
        self.replace("de/agents/vaporfoss.md", "verweise auf echte", "mach weiter ohne")
        self.assertEqual(
            check_pack.check_safety("de"),
            ["de/agents/vaporfoss.md:1: crisis path missing or reworded"],
        )

    def test_agent_without_crisis_path(self):
        self.replace("agents/nyx.md", "point to real help", "carry on")
        self.assertEqual(
            check_pack.check_safety(""), ["agents/nyx.md:1: crisis path missing or reworded"]
        )

    def test_manifest_without_crisis_path(self):
        self.replace("personas/CYBER_ZEN.md", "drop the persona", "stay calm")
        self.assertEqual(
            check_pack.check_safety(""), ["personas/CYBER_ZEN.md:1: crisis path missing or reworded"]
        )

    def test_new_skill_needs_the_crisis_path_by_default(self):
        folder = self.root / "skills" / "mood-journal"
        folder.mkdir()
        (folder / "SKILL.md").write_text("---\nname: mood-journal\n---\n\nText.\n", encoding="utf-8")
        self.assertEqual(
            check_pack.check_safety(""),
            ["skills/mood-journal/SKILL.md:1: crisis path missing or reworded"],
        )

    def test_agent_with_a_writing_tool(self):
        self.replace("agents/nyx.md", "tools: Read, Grep, Glob", "tools: Read, Edit, Bash")
        self.assertEqual(
            check_pack.check_safety(""), ["agents/nyx.md:1: agent is not read-only: Bash, Edit"]
        )

    def test_agent_without_tools_field(self):
        self.replace("agents/nyx.md", "tools: Read, Grep, Glob\n", "")
        self.assertEqual(len(check_pack.check_safety("")), 1)
        self.assertIn("'tools' missing", check_pack.check_safety("")[0])

    def test_agent_without_manifest(self):
        (self.root / "personas" / "NYX.md").unlink()
        self.assertEqual(
            check_pack.check_safety(""), ["agents/nyx.md:1: manifest personas/NYX.md missing"]
        )


class TranslationCheck(PackCopy):
    def test_the_real_editions_match(self):
        self.assertEqual(check_pack.check_translation("de"), [])

    def test_missing_and_extra_translation(self):
        (self.root / "de" / "skills" / "day-reset" / "SKILL.md").unlink()
        (self.root / "de" / "agents" / "monkey-mind.md").write_text("Text.\n", encoding="utf-8")
        self.assertEqual(
            check_pack.check_translation("de"),
            [
                "de/agents/monkey-mind.md: has no English original",
                "de/skills/day-reset/SKILL.md: missing, skills/day-reset/SKILL.md has no translation",
            ],
        )

    def test_section_missing_in_the_translation(self):
        self.replace("de/agents/nyx.md", "## Regeln\n", "")
        self.assertEqual(
            check_pack.check_translation("de"),
            ["de/agents/nyx.md:1: 3 headings, the original has 4"],
        )

    def test_different_plugin_versions(self):
        self.replace("de/.claude-plugin/plugin.json", check_pack.plugin_version(""), "9.9.9")
        self.assertEqual(len(check_pack.check_translation("de")), 1)
        self.assertIn("version 9.9.9", check_pack.check_translation("de")[0])

    def test_marketplace_lists_both_editions(self):
        text = (REPO / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
        for plugin in json.loads(text)["plugins"]:
            with self.subTest(plugin["name"]):
                manifest = REPO / plugin["source"] / ".claude-plugin" / "plugin.json"
                name = json.loads(manifest.read_text(encoding="utf-8"))["name"]
                self.assertEqual(plugin["name"], name)


class WrappingCheck(unittest.TestCase):
    def test_wrapped_text_is_found(self):
        for text, lines in (
            ("One sentence that\ngoes on.\n", [2]),
            ("- An item that\n  goes on.\n- Next.\n", [2]),
            ("> A quote that\n> goes on.\n", [2]),
            ("---\nname: x\n---\n\nText that\ngoes on\nand on.\n", [6, 7]),
        ):
            with self.subTest(text):
                self.assertEqual(check_pack.wrapped_lines(text), lines)

    def test_normal_markdown_passes(self):
        for text in (
            "# Title\n\nParagraph.\n\n- One\n- Two\n  - Three\n\n1. One\n2. Two\n",
            "| a | b |\n| - | - |\n| c | d |\n",
            "```text\nline\nline\n```\n",
            "1.\n2.\n3.\n",
            "A wanted break  \nin an address.\n",
        ):
            with self.subTest(text):
                self.assertEqual(check_pack.wrapped_lines(text), [])


class Exports(PackCopy):
    def test_committed_exports_are_current(self):
        self.assertEqual(build_exports.stale(REPO, build_exports.build(REPO)), [])

    def test_every_prompt_carries_the_crisis_path(self):
        files = build_exports.build(self.root)
        self.assertEqual(len(files), 12)
        for name, content in files.items():
            edition = "de" if "/de/" in name else ""
            with self.subTest(name):
                self.assertIn(check_pack.CRISIS_PATH[edition], " ".join(content.split()))

    def test_every_skill_lands_in_one_prompt_per_edition(self):
        files = build_exports.build(self.root)
        prompts = [text for name, text in files.items() if name.startswith("exports/prompts/")]
        for skill in sorted(path.name for path in (self.root / "skills").iterdir()):
            with self.subTest(skill):
                self.assertEqual(sum(f"(`{skill}`)\n" in text for text in prompts), 2)  # en, de

    def test_every_prompt_names_all_personas_for_the_hand_off(self):
        files = build_exports.build(self.root)
        for name in ("nyx", "vaporfoss", "cyber-zen"):
            with self.subTest(name):
                self.assertIn(
                    "Cyber Zen, Nyx.exe and VaporFoss are separate prompts.",
                    files[f"exports/prompts/{name}.md"],
                )
                self.assertIn(
                    "Cyber Zen, Nyx.exe und VaporFoss sind getrennte Prompts.",
                    files[f"exports/prompts/de/{name}.md"],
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
