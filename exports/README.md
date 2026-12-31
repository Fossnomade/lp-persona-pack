# Exports

The same three personas for tools other than Claude Code. Everything in the subfolders is generated from [`agents/`](../agents/) and [`skills/`](../skills/), the German files in the `de/` subfolders from [`de/`](../de/). Edit those, then run `python3 tools/build_exports.py`. CI fails when an export no longer matches its source.

## Any chat tool: `prompts/`

One self-contained prompt per persona, with its templates included: [Nyx.exe](prompts/nyx.md), [VaporFoss](prompts/vaporfoss.md), [Cyber Zen](prompts/cyber-zen.md). In German: [Nyx.exe](prompts/de/nyx.md), [VaporFoss](prompts/de/vaporfoss.md), [Cyber Zen](prompts/de/cyber-zen.md).

Copy the whole file into the system prompt or the custom instructions of your tool. If the field is too short, paste it as the first message of a new chat instead. Do not cut the text to make it fit: the crisis path is part of it.

## OpenCode: `opencode/agents/`

From a clone of this repository, for all your projects:

```bash
mkdir -p ~/.config/opencode/agents ~/.config/opencode/skills
cp -i exports/opencode/agents/*.md ~/.config/opencode/agents/
cp -ri skills/* ~/.config/opencode/skills/
```

For a single project, use `.opencode/agents` and `.opencode/skills` in that project instead. The skills need no conversion. For the German edition, copy `exports/opencode/agents/de/*.md` and `de/skills/*` instead.

Then pick a persona as your agent, or mention it: `@cyber-zen triage this`.

The agents may only read, grep and glob, and `.env` files stay closed to them. To see what your version makes of these rules, run `opencode debug agents` (OpenCode 2) or `opencode debug agent nyx` (OpenCode 1). Checked with OpenCode 1.18.34 and 2.6.7.
