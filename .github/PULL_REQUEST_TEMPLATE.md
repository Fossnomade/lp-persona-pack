## What this changes

<!-- One topic per pull request. If you are adding a persona, link the issue where its role was settled - new personas start as an issue, not here. -->

## Checks

- [ ] `python3 tools/check_pack.py` prints `clean`
- [ ] `python3 tools/build_exports.py` was run after changing an agent or skill
- [ ] `claude plugin validate --strict .` passes, and the same for `de`
- [ ] The German twin in `de/` was changed too, or this pull request says it still needs one
- [ ] Front matter has `name` and `description`; a skill's `name` matches its folder

## If this touches a persona or skill

- [ ] The persona keeps **one job** and says what it does not do (see `personas/FAMILY.md`)
- [ ] The crisis path is present and unchanged: on signals of health, safety or self-harm the persona drops its role, answers plainly and points to real help
- [ ] Agents stay read-only (`Read`, `Grep`, `Glob` - they never edit files)
- [ ] If it processes personal material, the public-safe pass is intact

## Privacy

- [ ] No real names, health, finance, legal, employer or authority details, addresses, home paths, account, chat or order IDs - in the diff *and* in the commit messages
- [ ] No `.pack-denylist` committed

<!-- Found private data already in the repository? Do not describe it here. Report it privately on the Security tab. -->
