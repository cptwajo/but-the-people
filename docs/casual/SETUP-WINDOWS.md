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

In der Claude-Desktop-App eine Code-Sitzung im Ordner `Mods\ButThePeople` öffnen und den Start-Prompt aus `docs/casual/START-PROMPT.md` einfügen.
