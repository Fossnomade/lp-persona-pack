#!/usr/bin/env python3
"""Structure and privacy check for the LP Persona Pack.

Exit 0: clean. Exit 1: findings (printed as file:line: reason).

Checks:
- every agent (agents/*.md) and skill (skills/*/SKILL.md) has front matter with
  `name` and `description`, and a skill's name matches its folder;
- every agent is read-only, and every agent has a manifest in personas/;
- the crisis path (see CONTRIBUTING.md) stands word for word in every agent, in its
  manifest and in every skill that is not listed as planning-only;
- no text file contains private material: home paths, mail addresses outside an
  allow list, Telegram chat IDs, bot tokens, private keys, API keys.

Extra private patterns (names, handles) can live in a local `.pack-denylist`
file, one regex per line. That file is git-ignored on purpose: a list of private
names must never be published itself. Set PACK_DENYLIST to use another path.
"""
from __future__ import annotations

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
CRISIS_PATH = (
    "If the user signals a real crisis (health, safety, self-harm), drop the persona, "
    "answer as a plain caring assistant and point to real help."
)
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


def check_structure() -> list[str]:
    problems = []
    agents = sorted((ROOT / "agents").glob("*.md"))
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if not agents:
        problems.append("agents/: no agent found")
    if not skills:
        problems.append("skills/: no skill found")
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


def has_crisis_path(path: Path) -> bool:
    return CRISIS_PATH in " ".join(path.read_text(encoding="utf-8").split())


def check_safety() -> list[str]:
    problems = []
    needs_crisis_path = []
    for path in sorted((ROOT / "agents").glob("*.md")):
        rel = path.relative_to(ROOT)
        needs_crisis_path.append(path)
        # Claude Code gives an agent without a `tools` field every tool there is.
        tools = {tool.strip() for tool in (front_matter(path) or {}).get("tools", "").split(",")}
        if tools == {""}:
            problems.append(f"{rel}:1: front matter field 'tools' missing, the agent could edit files")
        elif tools - READ_ONLY_TOOLS:
            extra = ", ".join(sorted(tools - READ_ONLY_TOOLS))
            problems.append(f"{rel}:1: agent is not read-only: {extra}")
        manifest = ROOT / "personas" / (path.stem.upper().replace("-", "_") + ".md")
        if manifest.is_file():
            needs_crisis_path.append(manifest)
        else:
            problems.append(f"{rel}:1: manifest {manifest.relative_to(ROOT)} missing")
    for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
        if path.parent.name not in PLANNING_ONLY_SKILLS:
            needs_crisis_path.append(path)
    for path in needs_crisis_path:
        if not has_crisis_path(path):
            problems.append(f"{path.relative_to(ROOT)}:1: crisis path missing or reworded")
    return problems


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
    problems = check_structure() + check_safety() + check_privacy()
    for problem in problems:
        print(problem)
    if problems:
        print(f"check_pack: {len(problems)} finding(s)")
        return 1
    print(f"check_pack: clean ({len(text_files())} files checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
