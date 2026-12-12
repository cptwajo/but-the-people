# Start-Prompt für den Nachtlauf auf dem Windows-PC

## Vorher (5 Minuten, durch einen Menschen)

1. `SETUP-WINDOWS.md` Schritt 1 und 2 erledigen: Werkzeuge installieren, `gh auth login`, Repository nach `Mods\ButThePeople` klonen.
2. Windows-Energieoptionen: Ruhezustand und Standby auf „Nie“.
3. Die Claude-Desktop-App öffnen und eine Code-Sitzung im Ordner `Mods\ButThePeople` starten.
4. In den Einstellungen „Keep awake“ einschalten. Den Berechtigungsmodus so wählen, dass Claude ohne Rückfragen Dateien bearbeiten und Befehle ausführen darf.
5. Wenn Claude im Spiel testen soll: Computer-Nutzung für die App „Colonization“ freigeben.

## Prompt (komplett einfügen)

```text
Du arbeitest heute Nacht autonom an "Colonization Casual", einem Fork der Civ4-Colonization-Mod "But The People". Das Repository ist dieser Ordner (Zweig casual); er liegt als Mod-Ordner im Spiel.

Lies zuerst CLAUDE.md und dann vollständig docs/casual/PLAN.md, BETA.md, RESEARCH.md und SETUP-WINDOWS.md. Die Entscheidungen dort sind verbindlich.

Auftrag: Arbeite ohne Pause und ohne Rückfragen, bis die Beta laut docs/casual/BETA.md erreicht ist, also Version 0.1 und 0.2 umgesetzt und alle Abnahmepunkte erfüllt sind. Hält dich etwas auf, entscheide selbst im Sinne der Vision, dokumentiere die Entscheidung in docs/casual/NIGHTLOG.md und mach weiter.

Reihenfolge:
1. Umgebung prüfen und herstellen (SETUP-WINDOWS.md Schritte 3 bis 5): DLL besorgen oder lokal bauen, setup.bat ausführen, Logging einschalten. Prüfe, ob die Mod im Spiel lädt. Wenn du das Spiel starten und bedienen kannst (Computer-Nutzung), tu es; wenn nicht, prüfe nach jedem Schritt so gründlich wie möglich ohne Spiel (XML wohlgeformt, alle referenzierten Typen existieren, DLL kompiliert, Python ohne Syntaxfehler) und notiere, was ein Mensch morgen im Spiel testen muss.
2. Lege vor jeder Änderung eine Aufgabenliste an. Arbeite dann die Version 0.1 aus BETA.md Punkt für Punkt ab: ein Commit pro Punkt, Eintrag in CHANGELOG.md (Datei, alter Wert, neuer Wert) und NIGHTLOG.md, danach git push origin casual.
3. Dann Version 0.2 genauso. Für C++: lokal mit "Project Files\Get Compiler.bat" und "perl compile.pl" bauen. Prüfe nach jedem Push auch den GitHub-Actions-Build (gh run list / gh run view) und behebe Build-Fehler sofort.
4. Prüfe dein Ergebnis kritisch, bevor du einen Punkt abhakst: Entdecke Seiteneffekte, die ein anderer Teil des Codes erwartet (z. B. referenzierte Spielgeschwindigkeiten, Schwierigkeitsstufen, Texte, Mehrspieler-Synchronität). Nutze bei größeren C++-Änderungen einen Subagenten für ein unabhängiges Review.
5. Wenn alle Beta-Punkte erfüllt sind: Tag v0.2.0-beta setzen und pushen, ein GitHub-Release mit dem gebauten Mod-ZIP (inklusive Assets\CvGameCoreDLL.dll) erstellen, die Zusammenfassung oben in NIGHTLOG.md schreiben (was fertig ist, was ungetestet ist, was ein Mensch im Spiel prüfen muss, Anleitung für die anderen drei Spieler zum Installieren der Beta).
6. Ist danach noch Zeit, mach mit Version 0.3 weiter in der Reihenfolge aus BETA.md, mit denselben Regeln.

Grenzen: Nur auf dem Zweig casual, kein Force-Push, nichts an master, keine Merges von upstream, nichts außerhalb des Spielordners ändern außer der Logging-Einstellung in der Colonization-INI. Arbeite nicht an Version 0.4 (Warenset, Silber).
```

## Morgens

Zuerst `docs/casual/NIGHTLOG.md` lesen, dann die dort genannten Punkte im Spiel testen. Rückmeldungen am besten als GitHub-Issues im Fork anlegen.
