# Colonization Casual

Fork von **But The People (BTP)**, einer Mod für Civilization IV: Colonization. Ziel ist eine Casual-Variante für Koop-Partien zu viert, die 3–4 Stunden dauern.

Arbeitszweig: `casual`. Remotes: `origin` = cptwajo/but-the-people (Fork), `upstream` = But-The-People/but-the-people.

## Stand (13.12.2026)

- **Beta 0.2 veröffentlicht:** Tag `v0.2.0-beta`, Release mit ZIP inklusive DLL. Enthält 0.1 (Spielgeschwindigkeit, Schwierigkeit Casual, fairer Start, getrennte Märkte, aufgedeckte Karte, Ureinwohner im Landesinneren) und 0.2 (Experten in Europa, Lernen durch Arbeit, Auswandererschiff, Kai-Starteinheiten).
- **0.3 auf `casual`, noch ohne Release:** M10, M7 (Warenverwendung im Tooltip), M1 (Lagerprognose), M3 (Alles verkaufen mit Bestätigung, Preisfarben), M9 (Tastenkürzel). Im Spiel noch nicht gesehen: Lagerzeile M1, Preisfarben M3; Mehrspieler ungetestet.
- **0.4 auf `casual`, noch ohne Release** (`docs/casual/KONZEPT-0.4.md`): größere Knöpfe ab 1400 Pixel Höhe und 32:9-Begrenzung, Siedlungsplan (Hauptstadt grün, Nebenkolonien grau, Tooltip), Lagebild am linken Kartenrand (`Assets/Python/Screens/CasualDashboard.py`), halbe Start-Königsarmee mit „Reduzierte Königsarmee“, Hilfetext ohne Zeitlimit.
- **0.5 auf `casual`:** „Erste Schritte“ (7 Aufgaben) im Lagebild, Zivilopädie-Konzept „Casual: Was in BTP anders ist“ (`docs/casual/BTP-UNTERSCHIEDE.md`). Neue Zivilopädie-Konzepte ändern ein beim Build erzeugtes Enum: DLL neu bauen.
- **0.6 auf `casual`:** Spiellängen Casual S/M/L (`GAMESPEED_CASUAL_SHORT`/`_LONG` am Listenende), Lagebild mit Königsarmee, untätigen Einheiten, gelagerten Waffen; nur bester Siedler-Kreis; Markt-Bildschirme auf 16:9 begrenzt.
- **0.8 teilweise:** Lagebild-Hinweis „Überschuss geht nicht nach Hauptstadt“ mit „einrichten“ (Export/Import per `sendDoTask`, im Spiel noch nicht ausgelöst); Bauvorschlag mit „bauen“ (`sendPushOrder`), Feindwarnung; gelbe Kreise auf allen guten Gründungsplätzen in den ersten 5 Runden (`casualUpdateGoodSites`, nur Anzeige). Das Auswahlfenster „Was wollt Ihr errichten?“ sperrt Klicks ins Lagebild. Testanleitung: `docs/casual/TESTPARTIE.md`. Audit 0.8 (unabhängiger Prüfer): kein Desync-Risiko; Fixes für Lieferung, Feindwarnung, Nebel-Leck, Plan-Reset. Mehrspieler: alle nutzen das Paket `casual-snapshot` aus den Releases (`docs/casual/MEHRSPIELER.md`); der Git-Ordner ist nicht byte-gleich. Hotseat getestet, Online noch nicht. Danach: Hauptstadt-Rückfall für große Karten (Riesig getestet); Ratgeber-Hinweise (Experte, Material, Soldat, Glocken, lehrendes Dorf; im Spiel ohne Kolonie nicht gesehen, Testaufbau ok). Spieler-Doku: `docs/casual/WAS-IST-NEU.md`, `docs/casual/INSTALLATION.md`. Testfalle: Weltenbauer-Kolonisten sind „Siedler“ ohne Ausrüstung und können nicht gründen.
- **Nächste Schritte (ROADMAP-1.0, Abschnitt 8):** Koop-Partie auswerten (0.7); 0.8 Handelsrouten-Vorlagen und Kolonie-Schwerpunkt ändern Spielbefehle (Mehrspieler-Test nötig); 0.9 Silber und Warenset brechen Spielstände und Balance (Team-Entscheidung).

## Zuerst lesen

| Datei | Inhalt |
| --- | --- |
| `docs/casual/ENTWICKLUNG.md` | **Zuerst:** Pfade, Build, CI-Dauer, Testablauf im Spiel, alle Stolperfallen (Bildschirmschoner, Python-Neuladen, `Esc`+`Enter` gibt auf, CRLF, ZIP-Präfix) |
| `docs/casual/KONZEPT-0.4.md` | Entscheidungen zu Siedlungsplan und Lagebild (reine Anzeige, nicht gespeichert) |
| `docs/casual/ROADMAP-1.0.md` | Wirtschaftsrechnung bis zum Sieg, Prüfung der Maßnahmen, S/M/L, Siedlungsplan, Einstiegshilfe, Bildschirm-Plan, Reihenfolge bis 1.0 |
| `docs/casual/PLAN.md` | Vision, alle Design-Entscheidungen, Versionen 0.1–0.4 |
| `docs/casual/BETA.md` | Was „Beta“ heißt, Abnahme, Regeln für autonomes Arbeiten |
| `docs/casual/RESEARCH.md` | Befunde im Code mit Dateien und Ist-Werten, Quellen |
| `docs/casual/HISTORY.md` | Chronik der Entscheidungen |
| `docs/casual/SETUP-WINDOWS.md` | Einrichtung, DLL-Build, Logging |
| `docs/casual/NIGHTLOG.md` | Laufendes Arbeitsprotokoll |
| `docs/casual/CHANGELOG.md` | Jede Änderung gegenüber BTP, alter → neuer Wert |
| `docs/casual/TASTENKUERZEL.md` | Spickzettel Tastenkürzel für Spieler |
| `Project Files/casual-tools/` | Hilfsskripte: XML prüfen, Texte EN/DE anlegen, CHANGELOG/NIGHTLOG-Zeilen |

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
- Neue Enum-Konstanten im Code auch in `Project Files/DLLSources/HardcodedEnumSetup.h` eintragen, sonst scheitert die CI-Stufe `build-debug`.

## Bauen und testen in Kürze

- DLL: `perl compile.pl` in `Project Files` (≈ 3 Minuten; Spiel vorher beenden, es sperrt die DLL). CI pro Push 10–14 Minuten.
- Erst mehrere Punkte umsetzen, einmal bauen, dann in einer Testpartie gemeinsam prüfen. Python-Änderungen brauchen keinen Build, aber einen Neustart des Spiels.
- Bildschirmschoner nach 5 Minuten macht Bildschirmfotos leer und blockiert Klicks: Prozess `scrnsave.scr` beenden. Details in `ENTWICKLUNG.md`.

## Arbeitsregeln

- Kleine Commits, eine Änderung pro Commit; jede Änderung in `docs/casual/CHANGELOG.md` eintragen.
- Nur auf `casual` arbeiten. Kein Force-Push, keine Änderungen an `master`.
- XML nach jeder Änderung auf Wohlgeformtheit prüfen. Die Dateien sind ISO-8859-1 oder UTF-8: die Kodierung beibehalten und Tabs als Einrückung belassen.
- Mehrspieler-sicher programmieren: Zufall nur über `getSorenRandNum`, keine UI- oder zeitabhängige Spiellogik.
- Sprache mit dem Nutzer und in der Doku: Deutsch. Commit-Nachrichten auf Englisch, mit `Co-Authored-By`-Zeile.
- Jeder neue Spieltext auf Englisch und Deutsch (`casual-tools/addtext.py`).
- Außerhalb des Repos nur: Installationen, Rechte auf `Mods`, DLLs neben `Colonization.exe`, Logging in der INI, Energieoptionen. Keine Merges von `upstream`. Fremde Dateien nie löschen.
