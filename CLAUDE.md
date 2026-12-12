# Colonization Casual

Fork von **But The People (BTP)**, einer Mod für Civilization IV: Colonization. Ziel ist eine Casual-Variante für Koop-Partien zu viert, die 3–4 Stunden dauern.

Arbeitszweig: `casual`. Remotes: `origin` = cptwajo/but-the-people (Fork), `upstream` = But-The-People/but-the-people.

## Zuerst lesen

| Datei | Inhalt |
| --- | --- |
| `docs/casual/PLAN.md` | Vision, alle Design-Entscheidungen, Versionen 0.1–0.4 |
| `docs/casual/BETA.md` | Was „Beta“ heißt, Abnahme, Regeln für autonomes Arbeiten |
| `docs/casual/RESEARCH.md` | Befunde im Code mit Dateien und Ist-Werten, Quellen |
| `docs/casual/HISTORY.md` | Chronik der Entscheidungen |
| `docs/casual/SETUP-WINDOWS.md` | Einrichtung, DLL-Build, Logging |
| `docs/casual/NIGHTLOG.md` | Laufendes Arbeitsprotokoll |
| `docs/casual/CHANGELOG.md` | Jede Änderung gegenüber BTP, alter → neuer Wert |

## Feste Entscheidungen (nicht neu verhandeln)

- Koop zu viert, jede Nation anders, Anführer frei wählbar.
- 3–4 Stunden pro Partie, rund 160 Runden.
- Weniger Tiefgang als WTP/BTP, mehr Freiheit als das Original; Silber bleibt (kommt in 0.4 zurück).
- Option „Aufgedeckte Karte“ ist Pflicht.
- Partien mit und ohne Ureinwohner möglich; Ureinwohner sollen keine guten Küstenplätze blockieren.
- Kolonialexperten (Tabakpflanzer usw.) auch ohne Ureinwohner erreichbar.
- Faire Startschiffe und -einheiten; die Europapreise der Spieler beeinflussen sich nicht.

## Aufbau des Codes

- `Assets/XML/` – Regeln und Werte (GameInfo, Units, Civilizations, GlobalDefinesAlt.xml, Text)
- `Assets/Python/` – Bildschirme und Ereignisse
- `Project Files/DLLSources/` – C++-Spiellogik; Build mit `Project Files/Get Compiler.bat` und `perl compile.pl`, Ergebnis `Assets/CvGameCoreDLL.dll`. CI: `.github/workflows/build.yml`
- Waren und Spieloptionen sind als Enums im C++-Code fest verankert (`CvEnums.h`); neue Optionen oder Waren erfordern einen DLL-Build.

## Arbeitsregeln

- Kleine Commits, eine Änderung pro Commit; jede Änderung in `docs/casual/CHANGELOG.md` eintragen.
- Nur auf `casual` arbeiten. Kein Force-Push, keine Änderungen an `master`.
- XML nach jeder Änderung auf Wohlgeformtheit prüfen. Die Dateien sind ISO-8859-1 oder UTF-8: die Kodierung beibehalten und Tabs als Einrückung belassen.
- Mehrspieler-sicher programmieren: Zufall nur über `getSorenRandNum`, keine UI- oder zeitabhängige Spiellogik.
- Sprache mit dem Nutzer und in der Doku: Deutsch. Commit-Nachrichten auf Englisch.
