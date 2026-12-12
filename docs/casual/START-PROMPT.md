# Start-Prompt für den Nachtlauf auf dem Windows-PC

Der Prompt erledigt auch die komplette Einrichtung. Vorher braucht es nur drei Handgriffe:

1. Die Claude-Desktop-App auf dem PC öffnen und eine Code-Sitzung in einem beliebigen Ordner starten, z. B. `C:\Users\<Name>\Documents`.
2. In der App „Keep awake“ einschalten und einen Berechtigungsmodus ohne Rückfragen wählen.
3. Den Prompt unten einfügen. Bei `gh auth login` und bei der Freigabe der Computer-Nutzung einmal im Browser bzw. Dialog bestätigen.

## Prompt

```text
Du richtest heute Nacht auf diesem Windows-PC das Projekt "Colonization Casual" ein und arbeitest danach autonom bis zur Beta. Das Projekt ist ein Fork der Civ4-Colonization-Mod "But The People": https://github.com/cptwajo/but-the-people (Zweig casual). Arbeite ohne Pause. Frag mich nur, wenn etwas zwingend meine Hand braucht (Browser-Login, Administrator-Bestätigung, Freigabe der Computer-Nutzung); danach machst du sofort weiter.

TEIL A – Einrichtung
1. Werkzeuge prüfen und fehlende per winget installieren: Git (Git.Git), GitHub CLI (GitHub.cli), Strawberry Perl (StrawberryPerl.StrawberryPerl), Python 3 (Python.Python.3.12). PATH danach in der Sitzung aktualisieren.
2. GitHub-Anmeldung prüfen (gh auth status). Fehlt sie, starte "gh auth login --web --git-protocol https" und bitte mich, im Browser zu bestätigen.
3. Spielordner von "Sid Meier's Civilization IV Colonization" finden: Steam-Bibliotheken über die Registry (HKCU\Software\Valve\Steam -> SteamPath) und steamapps\libraryfolders.vdf auswerten; sonst Standardpfad C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Colonization. Prüfe, dass Colonization.exe dort liegt, und ermittle die Version (Dateiversion; erwartet 1.01f). Weicht sie ab, notiere es und mach trotzdem weiter.
4. Im Spielordner den Ordner Mods anlegen, falls er fehlt. Fehlen Schreibrechte, gib dem aktuellen Benutzer Schreibrechte auf Mods (icacls, notfalls mit Administrator-Bestätigung durch mich).
5. git clone -b casual https://github.com/cptwajo/but-the-people.git "<Spielordner>\Mods\ButThePeople" und darin: git remote add upstream https://github.com/But-The-People/but-the-people.git. Setze für dieses Repo user.name "cptwajo" und user.email "130223556+cptwajo@users.noreply.github.com". Ab jetzt arbeitest du in diesem Ordner (absolute Pfade verwenden).
6. Lies CLAUDE.md und vollständig docs/casual/PLAN.md, BETA.md, RESEARCH.md und SETUP-WINDOWS.md. Die Entscheidungen dort sind verbindlich.
7. DLL beschaffen laut SETUP-WINDOWS.md Schritt 3. Bevorzugt: lokal bauen ("Project Files\Get Compiler.bat" mit NONINTERACTIVE=1, dann perl compile.pl). Klappt das nicht, das ZIP vom Release casual-snapshot laden (gh release download casual-snapshot -R cptwajo/but-the-people) und Assets\CvGameCoreDLL.dll daraus übernehmen. Danach setup.bat ausführen (kopiert tbb.dll und tbbmalloc.dll neben Colonization.exe).
8. Logging einschalten: In Dokumente\My Games\ die INI von Civ4 Colonization finden und LoggingEnabled = 1 sowie SyncLog = 1 setzen.
9. Standby und Ruhezustand im Netzbetrieb abschalten: powercfg /change standby-timeout-ac 0 und powercfg /change hibernate-timeout-ac 0.
10. Funktionstest: Wenn Computer-Nutzung verfügbar ist, lass sie dir für "Colonization" freigeben, starte das Spiel, lade die Mod ButThePeople (Erweitert -> Mod laden), starte eine Partie, spiele 3 Runden, speichere und lade. Prüfe danach PythonErr.log und XMLErr.log. Ohne Computer-Nutzung: prüfe so gründlich wie möglich ohne Spiel und notiere, was ein Mensch testen muss.
11. Trage die Einrichtung in docs/casual/NIGHTLOG.md ein (Pfade, Versionen, Probleme), committe und pushe auf origin casual.

TEIL B – Arbeit bis zur Beta
Auftrag: Arbeite ohne Pause und ohne Rückfragen, bis die Beta laut docs/casual/BETA.md erreicht ist, also Version 0.1 und 0.2 umgesetzt und alle Abnahmepunkte erfüllt sind. Hält dich etwas auf, entscheide selbst im Sinne der Vision, dokumentiere die Entscheidung in NIGHTLOG.md und mach weiter.
1. Lege eine Aufgabenliste an. Arbeite Version 0.1 aus BETA.md Punkt für Punkt ab: ein Commit pro Punkt, Eintrag in docs/casual/CHANGELOG.md (Datei, alter Wert, neuer Wert) und NIGHTLOG.md, danach git push origin casual. Prüfe nach jeder XML-Änderung die Wohlgeformtheit mit Python und behalte Kodierung und Tabs bei.
2. Dann Version 0.2 genauso. C++ lokal bauen; nach jedem Push zusätzlich den GitHub-Actions-Build prüfen (gh run list / gh run view --log-failed) und Fehler sofort beheben. Nach jedem erfolgreichen Build die neue DLL in Assets\ übernehmen und im Spiel testen, wenn möglich.
3. Prüfe jeden Punkt kritisch, bevor du ihn abhakst: Seiteneffekte in anderen Teilen des Codes (referenzierte Spielgeschwindigkeiten, Schwierigkeitsstufen, Texte, Mehrspieler-Synchronität mit getSorenRandNum). Lass größere C++-Änderungen von einem Subagenten unabhängig reviewen.
4. Wenn alle Beta-Punkte erfüllt sind: Tag v0.2.0-beta setzen und pushen, GitHub-Release mit dem gebauten Mod-ZIP (inklusive Assets\CvGameCoreDLL.dll) erstellen. Oben in NIGHTLOG.md die Zusammenfassung schreiben: was fertig ist, was ungetestet ist, was ein Mensch im Spiel prüfen muss, und eine Installationsanleitung der Beta für die anderen drei Spieler.
5. Ist danach noch Zeit, mach mit Version 0.3 weiter in der Reihenfolge aus BETA.md, mit denselben Regeln.

Grenzen: Nur auf dem Zweig casual, kein Force-Push, nichts an master, keine Merges von upstream. Außerhalb des Repos änderst du nur: Installationen aus Teil A, Rechte auf den Ordner Mods, die DLLs neben Colonization.exe (setup.bat), die Logging-Einstellung der Colonization-INI und die Energieoptionen. Keine Arbeit an Version 0.4 (Warenset, Silber).
```

## Morgens

Zuerst `docs/casual/NIGHTLOG.md` lesen und die dort genannten Punkte im Spiel testen. Rückmeldungen als GitHub-Issues im Fork anlegen.
