# ClaudeCode-Plugin

**[EN](README.md)** | **[FR](README.fr.md)** | **[ES](README.es.md)**

Einsatzbereite Claude Code Plugins: Memory, Code-Review, Dev-Workflow, Sicherheitsvorkehrungen. Gebaut aus Monaten täglicher Nutzung.

> Du verfolgst externe Bibliotheken, CVEs und mehr? Entdecke [LibTracker](https://app.libtracker.io/).

![Demo](assets/demo.gif)

## Installation

```bash
/plugin marketplace add joey-barbier/ClaudeCode-Plugin
```

Dann `/plugin` → **Discover** Tab zum Durchsuchen, oder installiere Plugins einzeln unten.

## Plugin-Katalog

| Plugin | Funktion | Komponenten |
|---|---|---|
| **[horka-mentor](#horka-mentor)** | Padagogische KI fur Junior-Devs: bewertet, lehrt, baut Schritt fur Schritt, verfolgt Fortschritt | 2 Skills |
| **[horka-setup](#horka-setup)** | Personalisierte `CLAUDE.md` + Architektur-Docs + Design System Extraktor | 3 Skills |
| **[horka-memory](#horka-memory)** | Persistente Projekt-Memory zwischen Sitzungen, mit Übergabe pro Aufgabe zwischen Entwicklern | 3 Skills + Hooks |
| **[horka-review](#horka-review)** | Antagonist + Tech Lead Code Review | Agent + 2 Skills + Hook |
| **[horka-dev-workflow](#horka-dev-workflow)** | Dev-Methodik + Git-Sicherheit | Agent + 2 Skills + Hook |
| **[horka-analytics](#horka-analytics)** | SaaS Tracking / Funnel Experte | Agent |
| **[horka-skill-eval](#horka-skill-eval)** | Skill-Qualitätsprüfer | Skill |
| **[horka-agent-forge](#horka-agent-forge)** | Skill-Fabrik mit verpflichtenden Qualitätsgates | Skill |
| **[horka-project-index](#horka-project-index)** | Globaler Projektindex: löst generische Befehle zum richtigen Projekt/Workspace auf | Skill + Skript |
| **[horka-research-plan](#horka-research-plan)** | Das richtige Modell und der richtige Aufwand pro Agentenrolle → Multi-Agenten-Recherche, die Tokens spart und in einem belegten Aktionsplan endet (Doc-Style-Seite); Code-Variante für eine Migration mit vielen Agenten (blinde Tester vor Implementierern, grüner Integrations-Branch an einem Gate, getrennte Validierungs-Threads); jeder Lauf ist ein Aufgabengraph auf einem Live-Board mit Token-Auswertung pro Aufgabe und Modell; belastbare Prüfungen: das Produkt vor jedem Push end-to-end ausgeführt, Differenztests alt gegen neu, Urteile an einen Commit gebunden | skill |
| **[horka-harness-audit](#horka-harness-audit)** | Was hält deine Regeln wirklich? Ein Scan, der nichts verändert (Regeln, deine eigenen Hooks laufen gegen riskante Befehle, die nie ausgeführt werden, CI, Branch-Schutz), dann eine Stufe von 0 bis 3 für Entwurf, Erkennung und Durchsetzung, auf einer HTML-Seite, die am Ende geöffnet wird | skill + scripts |
| **[horka-played](#horka-played)** | `/played` wie in WoW: dein Claude-Code-Tokenverbrauch pro Tag, Maschine und Modell, mit teilbarer Karte und Story-PNG | skill + scripts |

---

## Erste Schritte

### 1. Claude konfigurieren — `horka-setup`

```bash
claude plugin install horka-setup
```

- `/horka-setup:horka-claude-setup` — interaktiver Fragebogen → personalisierte `CLAUDE.md`
- `/horka-setup:horka-init-docs` — generiert Architektur-Docs aus deiner Codebase (ARCHITECTURE, CONVENTIONS, WORKFLOW_PATTERNS...)
- `/horka-setup:horka-ds-extractor` — extrahiert das Design System eines Frontend-Projekts in Markdown (Tokens, Komponenten, Layout, Style Guide)

### 2. Gib Claude ein Gedächtnis — `horka-memory`

```bash
claude plugin install horka-memory
```

Meldet bei Sitzungsbeginn die Projekt-Memory und, auf einem Basis-Branch, wie viele Commits sie hinter dem Code liegt. `/horka-memory:horka-memory-restore` initialisiert ein neues Projekt — scannt deine Codebase und erstellt PROJECT_STATE, ARCHITECTURE, DECISIONS, NEXT_STEPS, COMMANDS Dateien. Auf einem Aufgaben-Branch führt `/horka-memory:horka-memory-save` eine Aufgabendatei (Haltepunkt, nächste Schritte, Prüfbefehl) in `.claude/memory/in-progress/`, damit ein anderer Entwickler die Arbeit allein aus dem Repository übernehmen kann. `/horka-memory:horka-memory-close` übernimmt, was bleiben soll, und entfernt die Aufgabendatei vor dem Merge.

### 3. Wähle die Tools unten

Jedes Plugin funktioniert unabhängig.

---

## horka-mentor

**Padagogische KI fur Junior-Entwickler.** Begleitet dich beim Coden, statt fur dich zu coden. Erfordert den [Context7](https://github.com/upstash/context7) MCP-Server.

```bash
claude plugin install horka-mentor
```

| Komponente | Ausloser | Funktion |
|---|---|---|
| `/horka-mentor:horka-mentor` | "mentor", "mentor learn", "mentor build" | Bewertet dein Verstandnis, lehrt Konzepte, baut Schritt fur Schritt. Zwei Modi: learn (vollstandig Sokratisch) und build (zusammen coden — Standard) |
| `/horka-mentor:horka-mentor-quiz` | "mentor quiz", "teste-moi", "revision" | Quiz mit verteilter Wiederholung uber behandelte Themen (T+1, T+3, T+7, T+14, T+30) |
| Proaktiver Modus | auto (wenn aktiviert) | Erkennt unbekannte grundlegende Konzepte in deinen Anfragen — max 2 pro Sitzung, uberspringbar |

**Hauptmerkmale:** Verfolgung pro Thema (unknown/learning/understood/confident), Anti-Gaming (nur offene Fragen), direktiver Modus fur sicherheitskritische Themen, Cross-Stack-Ubersetzung fur Devs, die einen neuen Stack lernen.

---

## horka-review

**Komplettes Code-Review-Toolkit.** Zwei Durchgange: der Antagonist findet Fehler, dann validiert der Tech Lead.

```bash
claude plugin install horka-review
```

| Komponente | Ausloser | Funktion |
|---|---|---|
| `/horka-review:antagonist-reviewer` | "roast", "critique", "find flaws" | Gnadenloser Fehlerfinder — null Komplimente, Output BLOCKED/WARNINGS/WASTE |
| `/horka-review:horka-review-changes` | "review changes", "code review" | Strukturiertes Tech-Lead-Review in isoliertem Kontext |
| Agent `review-pr` | "review PR" / Pre-Push | Vollstandige Durchsicht: Architektur + Sicherheit + Qualitat |
| Review-Guard-Hook | auto | Blockiert Push zum Default-Branch (außer in `~/.claude/allow-push-default-branch` gelisteten Repos), erzwingt Review-Reihenfolge auf Feature Branches |

**Review-Reihenfolge:** Antagonist (Fehler finden) → Fix → Tech Lead (validieren) → Push/PR

---

## horka-dev-workflow

**Strukturierte Dev-Methodik + Git-Sicherheit.**

```bash
claude plugin install horka-dev-workflow
```

| Komponente | Auslöser | Funktion |
|---|---|---|
| Agent `dev-methodology` | komplexe Implementierungen | Koordiniert mehrschichtige Änderungen in richtiger Reihenfolge |
| `/horka-dev-workflow:horka-git-new-feature` | Befehl | Bereitet Git vor: main → pull → gemergte löschen → neuer `feature/` Branch |
| `/horka-dev-workflow:horka-mvp-time-guardian` | Befehl | Erkennt Schleifen, schlägt schnellste Lösung vor |
| Git-Sicherheits-Hook | auto | Blockiert Force Push, Hard Reset, Checkout ., Clean, Branch -D |

---

## horka-analytics

**SaaS-Analytics-Experte.** Aktiviert sich automatisch bei Tracking / Funnel / Konvertierungs-Themen. Entwirft was zu messen ist, Implementierung und Dashboards.

```bash
claude plugin install horka-analytics
```

---

## horka-skill-eval

**Skill-Qualitätsprüfer** gegen Anthropics offizielle Best Practices.

```bash
claude plugin install horka-skill-eval
```

| Komponente | Auslöser | Funktion |
|---|---|---|
| `/horka-skill-eval:horka-skill-evaluate` | Befehl | Bewertet 5 Kategorien auf 100, schlägt Korrekturen vor, bewertet vor/nach |

---

## horka-research-plan

**Das richtige Modell, der richtige Aufwand, im richtigen Moment, auf jeder Ebene.** Jede Teilaufgabe geht an die günstigste Stufe, die sie schafft (die stärkste urteilt, die Expertenstufe recherchiert oder programmiert, die Generalistenstufe validiert und führt zusammen, die günstigste sucht nach), und jeder Agent gibt die Regel an seine eigenen Sub-Agenten weiter. Zwei Modi: **Recherche**, die in einem belegten Aktionsplan endet (eine Doc-Style-Seite, jede Zahl mit URL und Datum), und **Code**, eine Migration oder Neuschreibung mit vielen Agenten (blinde Tester vor Implementierern, grüner Integrations-Branch an einem Gate, getrennte Validierungs-Threads).

**Wie Modell und Aufwand gewählt werden:** Sechs Ja/Nein-Fragen geben jeder Aufgabe eine Route, ein Modell, einen Aufwand und eine Prüfung. Die Experten-Stufe produziert mit mittlerem Aufwand, die Prüfung sichert die Qualität (ein Gate, ein Peer, ein Reviewer eine Stufe höher oder Sie), und nur eine misslungene Ausführung wird eine Aufwandsstufe höher neu gestartet. Jeder Lauf schreibt Routing-Traces; alle paar Wochen liefert "calibre le routage" pro Route die Erfolgsquote im ersten Durchgang und die Neustartquoten und schlägt genau eine Änderung der Voreinstellung vor.

Jeder Lauf ist ein **Aufgabengraph auf einem Live-Board** mit Token-Auswertung pro Aufgabe und Modell. **[Animiertes Beispiel-Board ansehen](https://raw.githack.com/joey-barbier/ClaudeCode-Plugin/main/plugins/horka-research-plan/examples/task-graph-demo.html)**. Die Verifikation folgt der Praxis des Claude-Code-Teams: das Produkt läuft vor jedem Push end-to-end, Migrationen werden alt gegen neu verglichen, Urteile sind an einen Commit gebunden, und nach drei roten Runden entscheidet der Nutzer.

```bash
claude plugin install horka-research-plan
```

| Komponente | Auslöser | Funktion |
|---|---|---|
| `/horka-research-plan:horka-research-plan` | "full check and a plan", "belegter Plan", "migriere X nach Y mit vielen Agenten", "welches Modell für welche Aufgabe", "calibre le routage" | Bemisst den Lauf (kurze oder volle Spur), schreibt den Aufgabengraphen, startet nach dem Graphen mit Modell-Routing, lässt durch Dritte validieren, liefert die Seite oder den grünen Branch, danach schreibt eine Retrospektive eine Lessons-Datei neu, die der nächste Lauf zuerst liest |

**Drei Regeln:** keine Zahl und kein Verhalten aus dem Gedächtnis · kein Agent bewertet seine eigene Arbeit · nichts wird ohne Go des Nutzers erstellt oder geplant. Details: [Plugin-README](plugins/horka-research-plan/README.md).

---

## horka-played

**`/played` für Claude Code, wie in World of Warcraft**: wie viele Tokens du verbraucht hast. Liest deine lokalen Transcripts (standardmäßig 30 Tage), führt deine anderen Maschinen zusammen und öffnet eine Doc-Style-Seite.

```bash
claude plugin install horka-played
```

| Komponente | Auslöser | Macht |
|---|---|---|
| `/horka-played:played` | "/played", "how many tokens did I use", "wie viele Tokens habe ich verbraucht" | Summen, pro Tag / Maschine / Modell, Anteil der Subagenten, Rekordtag, Zeitraumwahl (letzter Tag, 7 Tage, freier Bereich, −1/+1 Tag), teilbare Karte und Story-PNG 1080×1920 |

Nur lesend, keine geschätzte Zahl. Mehrere Maschinen: auf jeder ausführen und `~/.claude/played/<label>.json` auf die Maschine kopieren, auf der du die Seite öffnest. Cloud-Sitzungen speichern ihren Verbrauch am Ende jedes Turns selbst (claude.ai-Projekt-Threads, Plugin-Hook) und werden ab der Installation gezählt.

---

## horka-harness-audit

**Was hält deine Regeln wirklich?** Ein Audit deiner Arbeitsweise mit KI-Agenten: Für jede Regel und jede Prüfung wird festgestellt, ob ein Satz, ein Skript, ein Hook, die CI oder die Plattform sie hält.

```bash
claude plugin install horka-harness-audit
```

| Komponente | Auslöser | Funktion |
|---|---|---|
| `/horka-harness-audit:horka-harness-audit` | "audit my harness", "do my guardrails hold", "prüfe mein Harness", "auf welcher Stufe bin ich" | Zwei oder drei Fragen, ein Scan von etwa 30 Sekunden, der nichts verändert, dann eine HTML-Seite, die am Ende geöffnet wird: eine Stufe von 0 bis 3 auf drei Achsen (Entwurf, Erkennung, Durchsetzung), was hält, was nicht hält, und die nächsten Schritte, der günstigste zuerst |

Der Scan prüft deine Berechtigungsregeln und startet deine eigenen PreToolUse-Hooks gegen eine Reihe riskanter Befehle (die Befehle werden nie ausgeführt, aber ein Hook, der protokolliert, protokolliert sie; Hooks, die ein gescanntes Repository definiert, werden nicht gestartet), liest die CI-Abhängigkeiten und über `gh` den Branch-Schutz und Merges trotz roter Prüfungen. Details: [Plugin-README](plugins/horka-harness-audit/README.md).

---

## Wie Plugins funktionieren

| Typ | Verhalten | Beispiel |
|---|---|---|
| **Agents** | Autonom — Claude aktiviert sie bei Relevanz | `review-pr` bei "review PR" |
| **Skills** | Befehle, die du eingibst | `/horka-memory:horka-memory-restore` |
| **Hooks** | Stille Wächter im Hintergrund | Blockiert `git push --force` |

## Fragen?

Ich streame live auf Twitch während ich mit Claude Code baue. Komm Fragen stellen, Plugins in Aktion sehen oder neue vorschlagen.

**[twitch.tv/horka_tv](https://twitch.tv/horka_tv)**

## Lizenz

MIT — kostenlos zu verwenden, zu modifizieren und zu teilen.
