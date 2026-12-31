#!/usr/bin/env python3
"""Structure and privacy check for the LP Persona Pack.

Exit 0: clean. Exit 1: findings (printed as file:line: reason).

Checks:
- every agent (agents/*.md) and skill (skills/*/SKILL.md) has front matter with
  `name` and `description`, and a skill's name matches its folder;
- every agent is read-only, and every agent has a manifest in personas/;
- the crisis path (see CONTRIBUTING.md) stands word for word in every agent, in its
  manifest and in every skill that is not listed as planning-only;
- the German edition in de/ passes the same checks and matches the English one: the same
  files, the same number of headings, the same plugin version;
- Markdown has one line per paragraph and list item, no hard wraps;
- no text file contains private material: home paths, mail addresses outside an
  allow list, Telegram chat IDs, bot tokens, private keys, API keys.

Extra private patterns (names, handles) can live in a local `.pack-denylist`
file, one regex per line. That file is git-ignored on purpose: a list of private
names must never be published itself. Set PACK_DENYLIST to use another path.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SELF = Path(__file__).resolve()
SKIP_DIRS = {".git", "__pycache__", ".venv", "node_modules"}
TEXT_SUFFIXES = {".md", ".json", ".yml", ".yaml", ".py", ".txt", ".toml", ""}

PRIVATE_PATTERNS = [
    (re.compile(r"/home/[a-z_][a-z0-9_-]*"), "home path"),
    (re.compile(r"/Users/[A-Za-z]"), "home path"),
    (re.compile(r"-100\d{9,}"), "Telegram chat ID"),
    (re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"), "Telegram bot token"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"\b(sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{30,}|glpat-[A-Za-z0-9_-]{20,})"), "API key"),
    (re.compile(r"(?i)\b(oauth|token|secret|password)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}"), "credential"),
]
MAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
MAIL_ALLOWED = re.compile(r"@(users\.noreply\.github\.com|example\.(com|org))$")
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)

READ_ONLY_TOOLS = {"Read", "Grep", "Glob"}
# The crisis path of every edition, by the folder the edition lives in.
CRISIS_PATH = {
    "": (
        "If the user signals a real crisis (health, safety, self-harm), drop the persona, "
        "answer as a plain caring assistant and point to real help."
    ),
    "de": (
        "Wenn jemand eine echte Krise signalisiert (Gesundheit, Sicherheit, Selbstverletzung), "
        "leg die Persona ab, antworte schlicht und fürsorglich als normaler Assistent und "
        "verweise auf echte Hilfe."
    ),
}
TRANSLATED = ("agents/*.md", "personas/*.md", "skills/*/SKILL.md")
HEADING = re.compile(r"^#+ ", re.M)
# A line that starts something new: list item, heading, table row, code fence, comment, rule.
BLOCK_START = re.compile(r"\s*([-*+] |\d+\.( |$)|#+ |\||```|<!--|---$)")
# Skills that only plan work. Every other skill needs the crisis path, so a new one has to
# carry it or be added here on purpose, visible in the review.
PLANNING_ONLY_SKILLS = {"after-action-review", "day-reset", "scope-check", "session-brief"}


def load_denylist() -> list[tuple[re.Pattern[str], str]]:
    path = Path(os.environ.get("PACK_DENYLIST", ROOT / ".pack-denylist"))
    if not path.is_file():
        return []
    patterns = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            patterns.append((re.compile(line, re.I), "denylist entry"))
    return patterns


def text_files() -> list[Path]:
    files = []
    for path in sorted(ROOT.rglob("*")):
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.is_file() and path.suffix in TEXT_SUFFIXES and path.resolve() != SELF:
            if path.name == ".pack-denylist":
                continue
            files.append(path)
    return files


def front_matter(path: Path) -> dict[str, str] | None:
    match = FRONT_MATTER.match(path.read_text(encoding="utf-8"))
    if not match:
        return None
    fields = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep and not line.startswith(" "):
            fields[key.strip()] = value.strip()
    return fields


def check_structure(edition: str) -> list[str]:
    problems = []
    base = ROOT / edition
    agents = sorted((base / "agents").glob("*.md"))
    skills = sorted((base / "skills").glob("*/SKILL.md"))
    if not agents:
        problems.append(f"{(base / 'agents').relative_to(ROOT)}/: no agent found")
    if not skills:
        problems.append(f"{(base / 'skills').relative_to(ROOT)}/: no skill found")
    for path in agents + skills:
        rel = path.relative_to(ROOT)
        fields = front_matter(path)
        if fields is None:
            problems.append(f"{rel}:1: front matter missing")
            continue
        for key in ("name", "description"):
            if not fields.get(key):
                problems.append(f"{rel}:1: front matter field '{key}' missing")
        if path.name == "SKILL.md" and fields.get("name") != path.parent.name:
            problems.append(f"{rel}:1: name '{fields.get('name')}' != folder '{path.parent.name}'")
    return problems


def has_crisis_path(path: Path, edition: str) -> bool:
    return CRISIS_PATH[edition] in " ".join(path.read_text(encoding="utf-8").split())


def check_safety(edition: str) -> list[str]:
    problems = []
    needs_crisis_path = []
    base = ROOT / edition
    for path in sorted((base / "agents").glob("*.md")):
        rel = path.relative_to(ROOT)
        needs_crisis_path.append(path)
        # Claude Code gives an agent without a `tools` field every tool there is.
        tools = {tool.strip() for tool in (front_matter(path) or {}).get("tools", "").split(",")}
        if tools == {""}:
            problems.append(f"{rel}:1: front matter field 'tools' missing, the agent could edit files")
        elif tools - READ_ONLY_TOOLS:
            extra = ", ".join(sorted(tools - READ_ONLY_TOOLS))
            problems.append(f"{rel}:1: agent is not read-only: {extra}")
        manifest = base / "personas" / (path.stem.upper().replace("-", "_") + ".md")
        if manifest.is_file():
            needs_crisis_path.append(manifest)
        else:
            problems.append(f"{rel}:1: manifest {manifest.relative_to(ROOT)} missing")
    for path in sorted((base / "skills").glob("*/SKILL.md")):
        if path.parent.name not in PLANNING_ONLY_SKILLS:
            needs_crisis_path.append(path)
    for path in needs_crisis_path:
        if not has_crisis_path(path, edition):
            problems.append(f"{path.relative_to(ROOT)}:1: crisis path missing or reworded")
    return problems


def plugin_version(edition: str) -> str:
    path = ROOT / edition / ".claude-plugin" / "plugin.json"
    return json.loads(path.read_text(encoding="utf-8"))["version"]


def check_translation(edition: str) -> list[str]:
    """Compare an edition with the English one. Catches gaps, not a stale sentence."""
    problems = []
    for pattern in TRANSLATED:
        english = {path.relative_to(ROOT): path for path in ROOT.glob(pattern)}
        translated = {path.relative_to(ROOT / edition): path for path in (ROOT / edition).glob(pattern)}
        for rel in sorted(english.keys() - translated.keys()):
            problems.append(f"{edition}/{rel}: missing, {rel} has no translation")
        for rel in sorted(translated.keys() - english.keys()):
            problems.append(f"{edition}/{rel}: has no English original")
        for rel in sorted(english.keys() & translated.keys()):
            counts = [
                len(HEADING.findall(path.read_text(encoding="utf-8")))
                for path in (english[rel], translated[rel])
            ]
            if counts[0] != counts[1]:
                problems.append(f"{edition}/{rel}:1: {counts[1]} headings, the original has {counts[0]}")
    if plugin_version(edition) != plugin_version(""):
        problems.append(
            f"{edition}/.claude-plugin/plugin.json: version {plugin_version(edition)}, "
            f"the English edition has {plugin_version('')}"
        )
    return problems


def wrapped_lines(text: str) -> list[int]:
    """Line numbers that continue the paragraph, list item or quote of the line before."""
    front = FRONT_MATTER.match(text)
    skipped = front.group(0).count("\n") if front else 0
    found = []
    in_code = False
    before = ""  # the line this one could continue, empty if there is none
    for number, line in enumerate(text.splitlines()[skipped:], skipped + 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            before = ""
            continue
        if in_code or not line.strip():
            before = ""
            continue
        same_quote = line.startswith("> ") and before.startswith("> ")
        starts_block = BLOCK_START.match(line) or line.startswith(">")
        if before and (same_quote or not starts_block):
            found.append(number)
        # A heading or table row ends by itself, two spaces or a backslash are a wanted break.
        ends_here = re.match(r"#+ |\|", line) or line.endswith(("  ", "\\"))
        before = "" if ends_here else line
    return found


def check_wrapping() -> list[str]:
    return [
        f"{path.relative_to(ROOT)}:{number}: hard line break inside a paragraph"
        for path in text_files()
        if path.suffix == ".md"
        for number in wrapped_lines(path.read_text(encoding="utf-8"))
    ]


def check_privacy() -> list[str]:
    patterns = PRIVATE_PATTERNS + load_denylist()
    problems = []
    for path in text_files():
        rel = path.relative_to(ROOT)
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(lines, 1):
            for pattern, reason in patterns:
                if pattern.search(line):
                    problems.append(f"{rel}:{number}: {reason}")
            for mail in MAIL.findall(line):
                if not MAIL_ALLOWED.search(mail):
                    problems.append(f"{rel}:{number}: mail address")
    return problems


def main() -> int:
    problems = []
    for edition in CRISIS_PATH:
        problems += check_structure(edition) + check_safety(edition)
        if edition:
            problems += check_translation(edition)
    problems += check_wrapping() + check_privacy()
    for problem in problems:
        print(problem)
    if problems:
        print(f"check_pack: {len(problems)} finding(s)")
        return 1
    print(f"check_pack: clean ({len(text_files())} files checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
