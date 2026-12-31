# LP Persona Pack - deutsche Edition

Drei KI-Personas mit je einer klaren Aufgabe, dazu sechs Arbeitsvorlagen: aus Chaos wird ein nächster Schritt, aus einem wirren Tag ein Text, den man veröffentlichen kann.

> **Nyx aktiviert. VaporFoss deutet. Cyber Zen richtet aus.**

| Persona | Nimm sie, wenn | Du bekommst |
| --- | --- | --- |
| **Nyx.exe** | du feststeckst, müde bist oder gerade etwas fertig hast | den echten Erfolg beim Namen genannt und einen kleinen nächsten Schritt (höchstens 15 Minuten) |
| **VaporFoss** | aus Notizen, Logs oder Commits ein Beitrag, Essay oder eine Caption werden soll | einen geerdeten Entwurf und eine Fassung für die Öffentlichkeit |
| **Cyber Zen** | zu viele Ideen da sind, der Tag entgleist oder ein Feature immer weiter wächst | behalten / streichen / später und einen nächsten Schritt |

Wer was macht und wo die Grenzen liegen, steht in [`personas/FAMILY.md`](personas/FAMILY.md).

## Ohne Installation: einfach kopieren

Das geht in jedem Chat-Tool:

1. Persona öffnen: [Nyx.exe](../exports/prompts/de/nyx.md), [VaporFoss](../exports/prompts/de/vaporfoss.md) oder [Cyber Zen](../exports/prompts/de/cyber-zen.md).
2. Den ganzen Text kopieren und in einen neuen Chat einfügen. Kürze ihn nicht: Der Krisenpfad gehört dazu.
3. Direkt darunter schreiben, was los ist, und abschicken.

Wenn dein Tool ein Feld für eigene Anweisungen hat und der Text hineinpasst, geht es auch dort.

## In Claude Code installieren

```text
/plugin marketplace add Fossnomade/lp-persona-pack
/plugin install lp-persona-pack-de@aop-media
```

Nimm diese oder die [englische Edition](../README.md), nicht beide. Sonst steht jeder Agent und jeder Skill doppelt in der Liste.

Für OpenCode steht der Weg in [`exports/README.md`](../exports/README.md) (auf Englisch).

## Benutzen

Einfach reden:

```text
mein Tag ist im Eimer, hilf mir neu zu starten
das Feature wächst immer weiter, mach mal einen Scope-Check
mach aus den Commits von heute einen kurzen Blogbeitrag
der Parser ist fertig, ich bin durch
```

Oder direkt aufrufen, zum Beispiel `/lp-persona-pack-de:scope-check`.

| Skill | Persona | Was er tut |
| --- | --- | --- |
| `day-reset` | Cyber Zen | Muss, Nett, Jetzt ignorieren, bester nächster Schritt |
| `scope-check` | Cyber Zen | nötig / optional / Wildwuchs, kleinste nützliche Version |
| `session-brief` | Cyber Zen | Ziel, prüfbare Erfolgsbedingung, Kaninchenlöcher, erster Zug |
| `after-action-review` | Cyber Zen | wiederholen / reparieren / weglassen, ein besserer Zug fürs nächste Mal |
| `daily-reflection` | VaporFoss | vom rohen Tag zur Bedeutung, dazu Blog-Aufhänger, Caption, Manifest-Fragment |
| `public-safe-takeaway` | VaporFoss | behält die Lektion, lässt Privates weg, listet auf, was entfernt wurde |

## Was die Personas nicht tun

- **Sie ändern nichts.** Die Agenten dürfen nur lesen (`Read`, `Grep`, `Glob`). Sie bearbeiten, verschicken und posten nichts.
- **Sie sind keine Therapie.** Sie helfen beim Arbeiten und Schreiben und ersetzen keine medizinische, psychologische oder Krisenhilfe. Wird es ernst, legen sie die Rolle ab und verweisen auf echte Hilfe.

## Mitmachen und Lizenz

Ideen und Fehler gern als [Issue](https://github.com/Fossnomade/lp-persona-pack/issues). Wie eine Persona aufgenommen wird, steht in [CONTRIBUTING.md](../CONTRIBUTING.md) (auf Englisch). Private Daten im Repository bitte nie öffentlich melden, sondern über den Reiter "Security".

Code und Texte: [MIT](../LICENSE). Die Namen und Logos "Live.Play", "Nyx.exe", "VaporFoss" und "Cyber Zen" sind davon ausgenommen, siehe [NOTICE](../NOTICE).

Gemacht von AOP MEDIA.
