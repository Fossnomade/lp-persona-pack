# Contributing

Thanks for wanting to build on this. The pack stays useful only if every addition keeps the same shape, so this document is short and the rules are hard.

## The one rule that is not negotiable

**Every persona needs a crisis path.**

If a persona can be talked to, it must drop its role when someone signals a real crisis (health, safety, self-harm), answer as a plain caring assistant and point to real help. The wording used across this pack is:

> If the user signals a real crisis (health, safety, self-harm), drop the persona, answer as a plain caring assistant and point to real help.

And in the German edition:

> Wenn jemand eine echte Krise signalisiert (Gesundheit, Sicherheit, Selbstverletzung), leg die Persona ab, antworte schlicht und fürsorglich als normaler Assistent und verweise auf echte Hilfe.

A persona without that line is not a missing feature. It is a risk, and the pull request will be closed. These are productivity and writing aids, never medical, psychological or crisis support - and a persona that stays in character at the wrong moment does damage that no amount of polish makes up for.

Skills that process personal material (reflections, journals, anything meant for publishing) carry the same line. Planning-only skills do not need it.

`tools/check_pack.py` looks for this wording in every agent, every manifest and every skill. A new skill that really only plans work is added to `PLANNING_ONLY_SKILLS` in that file, so the exception is visible in the review.

## One persona, one job

The family works because each persona owns one distinct job and refuses the others. Before proposing a new one, read [`personas/FAMILY.md`](personas/FAMILY.md) and answer three questions in the issue:

1. What is its single job, in one sentence?
2. What does it explicitly **not** do, and which existing persona does that instead?
3. What goes in, what comes out?

If the answer to 1 overlaps an existing persona, the better contribution is an improvement to that persona, not a new one. A pack of twelve blurry personas is worth less than three sharp ones.

New personas start as an issue, not as a pull request. That way the role is settled before anyone writes prose.

## Nothing private, ever

This repository must stay publishable. No real names of private people, no health, finance, legal, employer or authority details, no addresses, home paths, account, chat or order IDs.

`tools/check_pack.py` enforces the machine-checkable part and runs in CI on every push to `main` and every pull request. Run it before you open a PR:

```bash
python3 tools/check_pack.py
```

It also reads an optional `.pack-denylist` (one regex per line) for names and handles. That file is git-ignored on purpose: a list of private names must never be published itself. Keep your own local copy; never commit it.

The scanner cannot see everything. Screenshots, attachments and prose about real people are your responsibility.

## Before you open a pull request

```bash
python3 tools/build_exports.py       # regenerate exports/ after changing an agent or skill
python3 tools/check_pack.py          # structure, safety and privacy, must print "clean"
python3 -m unittest discover -s tests
claude plugin validate --strict .    # plugin manifest
claude plugin validate --strict de   # plugin manifest of the German edition
```

- Agents live in `agents/*.md`, skills in `skills/<name>/SKILL.md`. Each agent has a manifest in `personas/`, named in capitals: `cyber-zen` -> `CYBER_ZEN.md`.
- Never edit the generated files in `exports/opencode/` and `exports/prompts/`. An agent's text starts with "You are **Name**" ("Du bist **Name**" in `de/`), and a skill's title ends with that name in brackets - this is how a skill finds its persona's prompt.
- Front matter needs `name` and `description`; a skill's `name` must match its folder name.
- Agents are read-only. They use `Read`, `Grep` and `Glob` and never edit files. Keep it that way - people grant these agents access to their work.
- Write in English - source files, commit messages, issues and pull requests. The agents answer in whatever language the user writes in, but the project's own language is English so everyone can review it. The one exception is the German edition in `de/`.
- `de/` mirrors `agents/`, `personas/` and `skills/`: same files, same headings, same plugin version. `check_pack.py` fails when they differ. If you change an English file, change its German twin too. If you do not write German, say so in the pull request and the maintainer adds it before the merge.
- One line per paragraph and per list item, however long. No hard line breaks at 80 or 100 characters: your editor wraps the text, and `check_pack.py` rejects them.
- One topic per pull request.

## Tone

No hype, no pseudo-depth, no generic assistant voice. If a line could appear in any AI product, it does not belong here. Read an existing persona before writing a new one.

## License

By contributing you agree that your contribution is published under the [MIT](LICENSE) license. The names and logos "Live.Play", "Nyx.exe", "VaporFoss" and "Cyber Zen" are not covered by it - see [NOTICE](NOTICE). Do not add a persona that reuses those names for a different role.
