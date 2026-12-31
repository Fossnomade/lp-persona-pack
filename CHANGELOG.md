# Changelog

## 0.3.0 - 2026-12-31

- German edition in `de/`: agents, skills, templates and manifests, as its own plugin `lp-persona-pack-de` in the same marketplace.
- German exports for OpenCode and other chat tools, in the `de/` subfolders of `exports/`.
- `tools/check_pack.py` checks both editions and fails when they no longer match.
- All texts have one line per paragraph now, and `tools/check_pack.py` rejects hard line breaks.

## 0.2.0 - 2026-12-31

- `exports/`: the personas as OpenCode agents and as self-contained plain prompts, generated from `agents/` and `skills/` by `tools/build_exports.py`. CI fails when they are stale.
- Fixed: the README recommended the manifests in `personas/` as system prompts, but they had no crisis path. They carry it now, and the README points to `exports/prompts/` instead.
- `tools/check_pack.py` now enforces the crisis path and the read-only tools of every agent.
- Tests for both tools, run in CI.

## 0.1.0 - 2026-12-27

First release.

- Agents: `nyx`, `vaporfoss`, `cyber-zen` (read-only).
- Skills: `day-reset`, `scope-check`, `session-brief`, `after-action-review`, `daily-reflection`, `public-safe-takeaway`.
- Persona manifests and family map in `personas/`.
- `tools/check_pack.py`: structure and privacy check, run in CI.
- Contributor docs: `CONTRIBUTING.md` (the crisis path is a hard requirement), `CODE_OF_CONDUCT.md`, `SECURITY.md`, issue forms and a pull request template.
