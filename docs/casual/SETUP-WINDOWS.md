# Einrichtung auf dem Windows-PC

Ziel: Das Repository liegt direkt als Mod-Ordner im Spiel. Claude Code arbeitet dort, und jede Änderung ist sofort im Spiel testbar.

## 1. Voraussetzungen

- [ ] Civ IV: Colonization (Steam) mit dem offiziellen **Patch 1.01f**. Für Steam-Nutzer zusätzlich: https://forums.civfanatics.com/threads/important-for-all-steam-users-follow-these-instructions-to-play-wtp-without-bugs.674675/
- [ ] Git für Windows: https://git-scm.com/download/win
- [ ] GitHub CLI (`winget install GitHub.cli`), danach `gh auth login`
- [ ] Strawberry Perl, nötig für den lokalen DLL-Build: https://strawberryperl.com
- [ ] Python 3, zum Prüfen der XML-Dateien (`winget install Python.Python.3.12`)
- [ ] Claude-Desktop-App mit Claude Code

## 2. Repository als Mod-Ordner klonen

Der Spielordner liegt bei Steam standardmäßig hier (anpassen, falls anders):

```
C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Colonization
```

Unter `Program Files` braucht das Schreiben Administratorrechte. Die PowerShell also als Administrator starten oder Schreibrechte für den Ordner `Mods` vergeben.

```powershell
cd "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Colonization"
mkdir Mods -ErrorAction SilentlyContinue
git clone -b casual https://github.com/cptwajo/but-the-people.git Mods\ButThePeople
cd Mods\ButThePeople
git remote add upstream https://github.com/But-The-People/but-the-people.git
```

Den Ordnernamen `ButThePeople` vorerst beibehalten.

## 3. Die Spiellogik-DLL besorgen

Im Repository fehlt die kompilierte `Assets\CvGameCoreDLL.dll`. Es gibt drei Wege, sie zu bekommen:

1. **Automatischer Build des Forks:** Nach jedem Push baut GitHub Actions die DLL. Das ZIP vom Release `casual-snapshot` herunterladen und daraus `Assets\CvGameCoreDLL.dll` kopieren:
   ```powershell
   gh release download casual-snapshot -R cptwajo/but-the-people -p "*.zip" -D $env:TEMP\btp
   ```
2. **Lokal bauen** (so wie es der Workflow `.github/workflows/build.yml` macht):
   ```powershell
   cd "Project Files"
   $env:NONINTERACTIVE = "1"
   & ".\Get Compiler.bat"
   perl compile.pl
   ```
   Danach liegt die DLL in `Assets\CvGameCoreDLL.dll`.
3. **Fallback:** das Upstream-Snapshot-ZIP von https://github.com/But-The-People/but-the-people/releases/tag/master-snapshot. Es passt aber nur, solange noch kein C++ geändert wurde.

Danach `setup.bat` im Mod-Ordner ausführen. Das Skript kopiert `tbb.dll` und `tbbmalloc.dll` neben die `Colonization.exe`.

## 4. Logging einschalten

In `Dokumente\My Games\Sid Meier's Civilization IV Colonization\CivilizationIV.ini` (der Dateiname kann abweichen) setzen:

```
LoggingEnabled = 1
SyncLog = 1
```

Die Logs landen dann unter `...\Logs\` (`PythonErr.log`, `XMLErr.log` usw.).

## 5. Funktionstest

- [ ] Colonization starten → „Erweitert“ → „Mod laden“ → `ButThePeople`
- [ ] Eine neue Partie starten, 5 Runden spielen, speichern und laden
- [ ] Logs auf Fehler prüfen

## 6. Claude Code starten

Den Start-Prompt aus `docs/casual/START-PROMPT.md` in einer Claude-Code-Sitzung einfügen. Er erledigt diese Einrichtung selbst.

## Bildschirm 2560x1440 und 5120x1440

Das Spiel liest die Auflösung aus `Dokumente\My Games\civilization iv colonization\CivilizationIV.ini` (nicht aus dem Ordner „Sid Meier's …“), bevor die Mod geladen wird. Die Mod kann den Fenstermodus deshalb nicht selbst richten.

| Bildschirm | Empfehlung |
| --- | --- |
| 27 Zoll, 2560x1440 | Vollbild: `FullScreen = 1` (oder im Spiel Optionen → Grafik). Wer Fenster will: `FullScreen = 0`, `ScreenWidth = 2560`, `ScreenHeight = 1360`, damit Titel- und Taskleiste die untere Leiste nicht verdecken. |
| 49 Zoll, 5120x1440 | Vollbild mit `ScreenWidth = 5120`, `ScreenHeight = 1440`; ab 0.4 sind Stadtansicht und Einheitenleiste für 32:9 begrenzt. Oder Fenster 2560x1360. |

`ScreenWidth = 0` und `ScreenHeight = 0` bedeuten „Desktop-Auflösung“: Im Fenstermodus ist das Fenster dann genauso hoch wie der Bildschirm, und die Steuerung unten liegt hinter der Taskleiste.

Ab Version 0.4 vergrößert die Mod auf Bildschirmen mit mindestens 1400 Pixel Höhe die Knöpfe (44/52/60 statt 36/42/48 Pixel).
