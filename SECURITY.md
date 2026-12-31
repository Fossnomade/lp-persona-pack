# Security Policy

## What counts as a security issue here

This pack ships Markdown and two small Python scripts. It has no server, no network calls and no
user accounts, so the interesting risks are different from a normal repository:

- **Private data in the repository or its history** - a home path, a real name, a chat ID, a
  token. `tools/check_pack.py` catches the machine-checkable part, but it is not perfect.
- **A persona or skill that leaks private material into a draft meant for publishing**, or a
  weakened public-safe pass.
- **A missing or broken crisis path** in a persona (see [CONTRIBUTING.md](CONTRIBUTING.md)).
  This is treated as a security issue, not a bug.
- **Prompt injection** that makes an agent act outside its read-only role.
- A vulnerability in `tools/check_pack.py` itself, for example a pattern that silently fails
  to match.

## Reporting

**Do not open a public issue for any of these.** A public report about leaked private data
spreads exactly what should stay contained.

Use GitHub's private vulnerability reporting on the **Security** tab of this repository
(*Report a vulnerability*). Only the maintainer can read it.

Please include what you found, where, and how to reproduce it. If the finding contains someone
else's private data, describe it - do not paste it.

## What happens next

This is a one-person project, so no response-time promise would be honest. Expect a first
reply within a few days. Confirmed findings are fixed in the open once the sensitive part is
contained, and you get credit in `CHANGELOG.md` unless you prefer not to be named.

## Supported versions

The latest commit on `main` is the supported version. There are no backports.
