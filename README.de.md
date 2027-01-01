# persona-validation

[日本語](README.md) · [English](README.en.md) · **Deutsch**

Ein Skill, mit dem man viele realistische, quellenbasierte Personas erstellt und damit eine Web-App, einen Fragebogen, ein Spiel oder einen Online-Dienst prüft, bevor echte Nutzerinnen und Nutzer ihn sehen.

Schwester-Skills: [persona-builder](https://github.com/satosugarforwork44x-lang/persona-builder) (Design-Personas aus Nutzerforschung), [persona-tech](https://github.com/satosugarforwork44x-lang/persona-tech) (technische Werkzeuge), [persona-biz](https://github.com/satosugarforwork44x-lang/persona-biz) (Business Cases).

## Was es bringt

- **Viele Blickwinkel**: 150–350 Personas pro Lauf (mitgelieferte Vorlagen), jede mit 14 Feldern wie Persönlichkeit, Ehrlichkeit, Generation, Gerät und Selbstdarstellung im Netz
- **Weniger Tokens**: Bildschirme misst ein Skript, gelesen wird nur das Ergebnis. Bekannte Web-App 2048: 61.277 Zeichen Quelltext, 1.429 Zeichen Messung (etwa 2,3 %)
- **Wiederholbar**: Jeder Zufallswert hängt an der Persona-ID, gleiche Vorgabe ergibt gleiche Personen (für alle 9 Vorgaben zweimal geprüft). Auch die Seitenmessung stimmte überein

Wie gemessen wurde: [docs/EFFECTS.md](docs/EFFECTS.md) (gemessen am 2027-01-01)

## Was er macht

| Schritt | Inhalt |
|---|---|
| Produktprofil zuerst | Für wen das Produkt ist und für wen nicht (damit keine Personas angewendet werden, die es nie nutzen würden), Minderjährige, verwaltete Geräte, sensible Nutzung, Austausch zwischen Nutzenden, Geräteanteile |
| Personas erstellen | Rolle und Ziel, Persönlichkeit (Big Five als kontinuierliche Werte), Ehrlichkeit (sechs Stile), Selbstdarstellung im Netz, Generation, Kultur und Sprache, Gerät, Geduld, Lesegeschwindigkeit |
| Erwartungen zuerst festlegen | Was jede Person erhalten muss, was nicht erscheinen darf und ob das Produkt ihre Verzerrung erkennen kann |
| Mit dem echten Produkt durchspielen | Playwright antwortet wie jede Persona und prüft die Erwartungen (Smartphone- und Desktop-Breite) |
| Wege abschätzen | Verweildauer, Abbrüche und Zielerreichung per Monte-Carlo-Simulation mit belegten Annahmen |
| Missbrauch prüfen | Menschen, die das Produkt gegen andere einsetzen würden (kontrollierende Partner, wer Ergebnisse als Waffe nutzt, Belästigung, Identitätsbetrug u. a.), ihre Zielpersonen und die eigenen Dark Patterns des Produkts |
| Bildschirme prüfen (UI) | Personas erhalten ein Gerät (vom 320-px-Smartphone bis zu Tablet, Laptop und Desktop, hoch und quer), Schriftskalierung, Dunkelmodus, erzwungene Farben, In-App-Browser, Netz, verwaltetes Gerät, Farbsehen, Einhandbedienung, Alterssichtigkeit, reduzierte Bewegung und Stress; dann werden Bildschirme und Design-Entwürfe nach WCAG 2.2 geprüft (Kontrast, Zielgröße, Schriftgröße, Umbruch, Zielwörter auf dem ersten Bildschirm, Bedienelemente, die bei erzwungenen Farben verschwinden, Tastaturfokus, externe Anfragen, Ladezeit), nach Geräteklasse |
| Berichten | Annahmentabelle zuerst; Schätzungen werden als Schätzungen gekennzeichnet |

## Grundsätze

- Personas sind **Menschen zum Testen**, keine Werbeporträts.
- Die „tatsächliche Situation“ wird getrennt von den „Antworten“ geführt. So zeigt sich, ob das Produkt konsequentes Lügen oder Selbsttäuschung erkennen kann.
- Jede Zahl hat eine Quelle; alles ohne Quelle wird als Annahme gekennzeichnet.
- Keine Persona beruht auf einer realen Person (man selbst, Familie, Kolleginnen und Kollegen, Kundschaft oder Spielende).
- Persönlichkeit wird als kontinuierliche Dimensionen behandelt, nicht als Typen wie MBTI. Generation ist Kontext, kein Stereotyp.

## Verwendung

Um Rollen aus Nutzerforschung zu bilden, zuerst Design-Personas mit [persona-builder](https://github.com/satosugarforwork44x-lang/persona-builder) erstellen und mit `export_spec.py --target validation` exportieren. Jede Zielprüfung muss ein Marker sein, den der Adapter auf dem aktuellen Bildschirm der Persona ausliest (`references/persona_schema.md`, „Adapter markers“).

Als Skill: Diesen Repository-Ordner in Claude als Skill hinzufügen (`SKILL.md` ist der Einstieg).

Nur die Skripte:

```bash
pip install playwright && playwright install chromium
python3 scripts/check_docs.py      # README und SKILL stimmen mit dem Repository überein (Pfade, Anzahlen)
cd examples && ./selftest.sh        # alles an der Demo ausführen (Berichte in /tmp/pv-selftest)
```

Für das eigene Produkt:

1. Den passenden Produkttyp in `examples/presets/` wählen und `spec.json` schreiben (Rollen, Anteile, Persönlichkeitsverschiebungen, Sprachen, Erwartungen).
2. `python3 scripts/make_personas.py spec.json --edge edge.json -o personas.json`
3. Einen `adapter.py` für das Produkt schreiben (`examples/adapter_demo.py` dient als Vorlage).
4. `python3 scripts/run_personas.py personas.json adapter.py --base URL -o REPORT.md` (mit `--control` erneut ausführen: das Produkt wird absichtlich verfälscht, um zu sehen, ob die Erwartungen es bemerken)
5. `python3 scripts/measure_pages.py --base URL --routes "" page1 page2 --locale ja-JP --locale en-US -o pages.json`
6. `python3 scripts/journey_sim.py personas.json pages.json journey.json -o JOURNEY.md`
7. `python3 scripts/ui_audit.py personas.json --config ui.json -o UI.md` (funktioniert auch mit vorhandenen Persona-Dateien)

## Inhalt

| Pfad | Inhalt |
|---|---|
| `docs/EFFECTS.md` | Wie die Wirkung gemessen wurde, und die Ergebnisse |
| `SKILL.md` | Vorgehen und Regeln |
| `references/persona_schema.md` | Felder einer Persona; Rand-Personas, die von Hand zu schreiben sind |
| `references/personality.md` | Big Five, Sensation Seeking, Dunkle Triade, Motive, Vitalität |
| `references/honesty.md` | Sechs Ehrlichkeitsstile und ihre Bedeutung für das Produktdesign |
| `references/online.md` | Selbstdarstellung im Netz, Generation, Kultur und Sprache |
| `references/domains.md` | Ausgangspunkte nach Produkttyp (Fragebögen, Informationsseiten, Registrierung und Einstieg, Shops, soziale Netzwerke, Spiele, Lernen, öffentliche Beratungsangebote) |
| `references/profile.md` | Schritt 0: das Produktprofil |
| `references/devices.md` | Geräte, Ausrichtung, Eingabe, Systemeinstellungen, Browser (auch In-App), Netze, verwaltete Geräte (IT-Governance) |
| `references/misuse.md` | Missbrauchs-Personas und die eigenen Dark Patterns des Produkts |
| `references/ui.md` | UI-Ebene: Sehen, Berühren, Aufmerksamkeit, Lesen, Vertrauen; Schwellenwerte und Quellen |
| `references/assumptions.md` | Verhaltensannahmen und Quellen |
| `references/verification.md` | Den Lauf selbst prüfen: Vorhersagen zuerst, Kontrolllauf, Stichproben, stellvertretend getroffene Entscheidungen |
| `references/pitfalls.md` | Typische Fallen (Sprache des Headless-Browsers, Format gespeicherter Werte, Verschiebung der Zufallszahlen u. a.) |
| `references/bibliography.md` | Literaturverzeichnis (PDFs aus urheberrechtlichen Gründen nicht enthalten) |
| `examples/presets/` | Spezifikationsvorlagen für die acht Produkttypen oben |
| `examples/` | Kleine Demo zum Selbsttest (eine Spiel-Checkseite, nur weil sie kurz ist), Spezifikation, Adapter, Rand-Personas |
| `scripts/` | Erzeugen, Durchspielen, Messen und Schätzen (Python; Erzeugen und Schätzen nur mit der Standardbibliothek) |

## Als Claude-Skill installieren

```bash
python3 scripts/build_skill.py          # prüft SKILL.md und schreibt dist/persona-validation.skill
python3 scripts/build_skill.py --check  # nur prüfen
```

- **Claude (App)**: `dist/persona-validation.skill` als Skill hinzufügen, sofern Ihre Organisation Uploads erlaubt. Ein Skill gleichen Namens wird vollständig ersetzt.
- **Claude Code**: entpacken und den Ordner `persona-validation/` nach `~/.claude/skills/` (persönlich) oder in `.claude/skills/` eines Projekts legen.
- Geprüft wird: `name` aus Kleinbuchstaben, Ziffern und Bindestrichen, höchstens 64 Zeichen; `description` höchstens 1.024 Zeichen, ohne spitze Klammern. `.git`, `dist` und Caches werden nicht gepackt.

## Grenzen

- Personas ersetzen keine echten Nutzerinnen und Nutzer. Datenbasierte Personas sind verlässlicher als annahmenbasierte.
- Wer konsequent zu den eigenen Gunsten antwortet oder sich des eigenen Verhaltens nicht bewusst ist, lässt sich allein über Selbstauskunft nicht erkennen.
- Die Umrechnung von Persönlichkeit in Verhalten ist eine Annahme, solange keine Quelle die Effektgröße angibt.

## Lizenz

MIT (siehe `LICENSE`). Die in `references/bibliography.md` aufgeführten Arbeiten sind nicht enthalten.
