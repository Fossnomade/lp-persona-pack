# LP Persona Pack

Three focused AI personas for [Claude Code](https://claude.com/claude-code) - and six working templates that turn chaos into a next step, and a messy day into words worth publishing.

> **Nyx activates. VaporFoss interprets. Cyber Zen aligns.**

**Deutsch?** Es gibt eine eigene deutsche Edition: [de/README.md](de/README.md).

| Persona | Use it when | You get |
| --- | --- | --- |
| **Nyx.exe** | you are stuck, tired, or just finished something | the real win named, one tiny next win (15 min or less) |
| **VaporFoss** | notes, logs or commits should become a post, an essay or a caption | a grounded draft and a public-safe version |
| **Cyber Zen** | too many ideas, a day out of control, a feature that keeps growing | keep / cut / later, and one next step |

No hype bot, no pseudo-depth, no generic assistant. Each persona has one job and hard boundaries (see [`personas/FAMILY.md`](personas/FAMILY.md)).

**Works in your language.** Each persona answers in the language you write in. For German there is a full edition with German instructions, triggers and templates in [`de/`](de/).

## What is inside

**Agents** (Claude Code subagents, read-only - they never edit your files):

- `nyx` - momentum buddy and cheerleader
- `vaporfoss` - co-author, philosopher, artist
- `cyber-zen` - calm operator-mentor

**Skills** (templates Claude runs for you):

| Skill | Persona | What it does |
| --- | --- | --- |
| `day-reset` | Cyber Zen | must-do, nice-to-have, ignore-for-now, best next step |
| `scope-check` | Cyber Zen | required / optional / scope creep, smallest useful version |
| `session-brief` | Cyber Zen | goal, checkable success condition, rabbit holes, opening move |
| `after-action-review` | Cyber Zen | repeat / fix / remove, one better move next time |
| `daily-reflection` | VaporFoss | raw day to meaning to blog hook, caption, manifesto fragment |
| `public-safe-takeaway` | VaporFoss | keeps the lesson, drops private details, lists what it removed |

**Manifests** in [`personas/`](personas/) - the long-form identity of each persona.

**Exports** in [`exports/`](exports/) - the same personas for OpenCode, and as plain prompts for any other chat tool.

## Install

In Claude Code:

```text
/plugin marketplace add Fossnomade/lp-persona-pack
/plugin install lp-persona-pack@aop-media
```

For the German edition, install `lp-persona-pack-de@aop-media` instead. Pick one of the two: with both, every agent and skill shows up twice.

Or try it from a local clone without installing:

```bash
git clone https://github.com/Fossnomade/lp-persona-pack
claude --plugin-dir ./lp-persona-pack
```

### Without Claude Code

- **Any chat tool:** copy one file from [`exports/prompts/`](exports/prompts/) into the system prompt or custom instructions. The persona's templates are included. German versions are in [`exports/prompts/de/`](exports/prompts/de/).
- **OpenCode:** copy the agents and skills into your OpenCode folder, see [`exports/README.md`](exports/README.md).

## Use

Just talk - Claude picks the matching skill or agent from your words:

```text
my day is a mess, help me reset
this feature keeps growing, scope check please
turn today's commits into a short blog post
I finished the parser, I'm fried
```

Or call them directly: `/lp-persona-pack:scope-check`, or "ask cyber-zen to triage this".

## Privacy by design

- Agents only read (`Read`, `Grep`, `Glob`); nothing is edited, sent or posted. CI rejects an agent with any other tool.
- VaporFoss runs a public-safe pass before anything is meant for publishing and lists what it removed. You decide what goes out.
- `tools/check_pack.py` blocks private paths, IDs and tokens from entering this repository (it runs in CI on every push to main and on every pull request).

## Not a therapist

These personas are productivity and writing aids, not medical, psychological or crisis support. In a crisis, every agent drops its persona and points to real help. CI rejects a persona without that rule.

## Roadmap

- [x] OpenCode and plain-prompt exports generated from the same source
- [ ] Nyx.exe as a standalone Telegram/Twitch bot (separate repo)
- [ ] Orbiting archetypes: Monkey Mind, Punk Philosopher, Tropical Infinity
- [x] German source edition (personas and skills)

## Contributing

Issues and pull requests are welcome - see [CONTRIBUTING.md](CONTRIBUTING.md) for how a persona gets accepted. The short version: every persona needs a crisis path, keeps one job, and `python3 tools/check_pack.py` has to print `clean` before you open a PR. New personas start as an issue, not as a pull request.

Security and privacy findings go through the Security tab, never a public issue ([SECURITY.md](SECURITY.md)). How we treat each other: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## License

Code and texts: [MIT](LICENSE). The names and logos "Live.Play", "Nyx.exe", "VaporFoss" and "Cyber Zen" are not covered by the license - see [NOTICE](NOTICE).

Made by AOP MEDIA.
