# Entwicklerhandbuch Colonization Casual

Stand: 13.12.2026 (nach Beta `v0.2.0-beta` und 0.3). Alles, was eine neue Session wissen muss, um ohne Umwege weiterzuarbeiten: Pfade, Build, CI, Testen im Spiel, Stolperfallen.

## Pfade und Werkzeuge (Rechner des Teams)

| Was | Wo |
| --- | --- |
| Spiel | `D:\spiele\steam\steamapps\common\civilization iv colonization\Colonization.exe` |
| Mod (Repo, Zweig `casual`) | `…\civilization iv colonization\Mods\ButThePeople` |
| Compiler-Klon | `…\civilization iv colonization\Mods\Compiler` (erscheint im Spiel unter „Mod laden“, ignorieren) |
| Aktive INI | `Dokumente\My Games\civilization iv colonization\CivilizationIV.ini` (nicht die unter „Sid Meier's …“) |
| Logs | `Dokumente\My Games\civilization iv colonization\Logs` (`PythonErr.log`, `xml.log`; `XMLErr.log` nur bei Fehlern) |
| Spielstände | `Dokumente\My Games\civilization iv colonization\Saves\single` |
| Python 3 | `C:\Users\joerg\AppData\Local\Programs\Python\Python312\python.exe` |
| Perl | `C:\Strawberry\perl\bin` (Strawberry Perl, für `compile.pl`) |
| GitHub CLI | `C:\Program Files\GitHub CLI\gh.exe`, angemeldet als `cptwajo` |
| Hilfsskripte | `Project Files/casual-tools/` (XML prüfen, Texte anlegen, CHANGELOG/NIGHTLOG), siehe README dort |

Der Bildschirm ist ein 49-Zoll-Monitor mit 5120x1440. Das Spiel läuft im Fenstermodus mit 2560x1440 und liegt in der Mitte (Bildschirmfoto-Koordinaten: Spielfenster etwa x 393–1176 bei einem Rahmen von 1568x441).

## DLL bauen

```bash
cd "…/Mods/ButThePeople/Project Files"
export PATH="/c/Strawberry/perl/bin:/c/Strawberry/c/bin:$PATH" NONINTERACTIVE=1 NO_FASTDEP=1
perl compile.pl            # FinalRelease, HARDCODED: die DLL fürs Spielen, ca. 3 Minuten (inkrementell 1–3 Minuten)
DEBUGBUILD=1 perl compile.pl   # dynamische Assert-DLL wie in der CI-Stufe build-debug
```

- `compile.pl` erzeugt vorher die Enums und Konstanten aus dem XML neu und kopiert die DLL nach `Assets/CvGameCoreDLL.dll` (git-ignoriert). Nach `DEBUGBUILD=1` liegt die Debug-DLL in Assets: danach wieder normal bauen.
- **Das Spiel sperrt die DLL.** Vor dem Bauen das Spiel beenden (`Stop-Process -Name Colonization`).
- **Während eines Builds keine C++-Dateien ändern.**
- **HARDCODED-Build:** Viele XML-Werte (GlobalDefines, Enums für Waren, Einheitenklassen, Berufe, Spieloptionen) werden in die DLL einkompiliert. Nach XML-Änderungen an Typen oder Defines immer neu bauen, sonst passen XML und DLL nicht zusammen.
- **Neue Enum-Konstante im Code** (z. B. `UNITCLASS_SCOUT`, `PROFESSION_DRAGOON`): zusätzlich in `Project Files/DLLSources/HardcodedEnumSetup.h` eintragen. Sonst baut die lokale HARDCODED-DLL, aber die dynamische CI-DLL scheitert (so geschehen bei „Fairer Start“).
- **Neue Spieleraktion:** Enum in `CvEnums.h` vor `NUM_PLAYER_ACTION_TYPES`, `.value` in `CyEnumsInterface.cpp`, `case` in `CvPlayer::doAction`. Aus Python mit `CyMessageControl().sendPlayerAction(...)`; das ist mehrspielersicher.

## Kodierung der Dateien

| Dateien | Kodierung, Zeilenende |
| --- | --- |
| C++ (`*.cpp`, `*.h`) | Latin-1, CRLF |
| Python-Bildschirme | Latin-1, CRLF im Arbeitsverzeichnis (Git speichert LF) |
| Text-XML (`*_utf8.xml`) | UTF-8, LF |
| Übrige XML | ISO-8859-1 oder UTF-8, Tabs; Kodierung beibehalten |

- **`sed -i` aus Git Bash entfernt CR.** C++ und Python deshalb mit kleinen Python-Skripten ändern: `io.open(p, encoding='latin-1', newline='')`, exaktes Ersetzen mit `assert s.count(alt) == 1`, Zeilenende beim Schreiben wiederherstellen.
- **Farben in Texten** nur mit `[COLOR_WARNING_TEXT]…[COLOR_REVERT]` (auch `COLOR_NEGATIVE_TEXT`, `COLOR_POSITIVE_TEXT`, `COLOR_HIGHLIGHT_TEXT`). `<color=…>` im XML bricht die Datei. In Python-Strings ist `<color=r,g,b>` erlaubt.
- **Neue Texte** immer Englisch und Deutsch (`casual-tools/addtext.py`); Französisch, Italienisch und Spanisch bekommen den englischen Text.
- **Python ist 2.4/2.7-Stil** (`dict.has_key`, Ganzzahldivision mit `/`).

## Begriffe im Code, die in die Irre führen

- **Europapreise aus Sicht des Königs:** `playerEurope.getYieldBuyPrice(y)` ist der Preis, den der **Spieler beim Verkaufen bekommt**; `getYieldSellPrice(y)` zahlt der Spieler beim Kaufen. Die Warenleiste zeigt „Verkauf/Kauf“.
- **Lagergrenze:** Nahrung, Holz, Stein und Lehm haben `bIgnoredForStorageCapacity` = 1 und zählen nicht gegen das Lager.
- **Gebäude kosten Hämmer** (Holz wird zu Hämmern verarbeitet), keine Holz-Baukosten; Holz steckt in Einheiten (Schiffe, Wagen).
- **Kai-Einheiten in Europa** (`m_aEuropeUnits`) nutzen `m_iUnitTravelTimer` nicht; das Auswandererschiff verwendet ihn als Buchung.
- **Karte aufdecken gibt Gründerväter-Punkte** (`CvPlot::setRevealed`); beim Aufdecken werden sie deshalb zurückgesetzt.
- **`addFreeUnitAI`** findet nur Einheiten, die eine Kolonie bauen kann; Kolonisten-Experten muss man direkt erzeugen.

## GitHub Actions (CI)

- Workflow `.github/workflows/main.yml` ruft `build.yml` zweimal auf: `build-debug` (dynamische Assert-DLL, ca. 7 Minuten) und `build-snapshot` (Release-DLL plus ZIP, ca. 12–13 Minuten). Ein Lauf dauert also **10–14 Minuten**.
- `concurrency` pro Zweig mit `cancel-in-progress`: Ein neuer Push bricht den laufenden Lauf ab. Abgebrochene Läufe („cancelled“) sind normal; entscheidend ist der letzte Lauf.
- Jeder erfolgreiche Lauf legt ein Vorab-Release `casual-…` mit ZIP an (automatisch, nicht das Beta-Release).
- **Feste Version:** Tag `casual-v<Version>` setzen und pushen, z. B. `git tag casual-v0.9` und `git push origin casual-v0.9`. Der Job `build-version` baut `ButThePeople-casual-v0.9.zip` und legt ein Release mit diesem Namen an, das bestehen bleibt. Debug- und Snapshot-Build laufen für Tags nicht. Die Version im CHANGELOG vorher abschließen.
- Ins Paket schreibt die CI `casual-version.txt` (Tag-Name bzw. Zweig-Typ-Commit). Der Updater `Casual-Update.bat`/`Casual-Update.ps1` liest sie, sucht auf GitHub das höchste Release `casual-v*` mit `ButThePeople-<Tag>.zip` und tauscht den Ordner. In einem Ordner mit `.git` verweigert er das Update.
- Prüfen: `gh run list -R cptwajo/but-the-people -b casual -L 5`, Fehler: `gh run view <id> --log-failed`.

## Testen im Spiel

### Empfohlener Ablauf

**Erst mehrere Punkte bauen, dann gemeinsam testen.** Ein Testzyklus kostet 10–15 Minuten (Spiel starten 70 s, Partie anlegen 60 s, Bildschirme öffnen, Runden spielen), der DLL-Build 3 Minuten, die CI 10–14 Minuten. Deshalb:

1. Mehrere zusammengehörige Punkte umsetzen, je Punkt ein Commit (noch nicht pushen ist erlaubt).
2. Lokal einmal bauen (`perl compile.pl`), XML prüfen.
3. Eine Testpartie: alle neuen Punkte nacheinander prüfen, dabei speichern und laden.
4. Logs prüfen, dann pushen. Die CI läuft als Absicherung für die dynamische DLL nebenher.
5. Python-Änderungen brauchen keinen Build, aber einen Neustart des Spiels (siehe unten).

### Testspielstände

- `beta_turn11` (Runde 11, keine Kolonie) und `wajo n. Chr.-1casual_02_test494` (eine Kolonie, Schiff auf See) in `Saves\single`.
- Für Europa-Tests: in Europa eine Schaluppe kaufen (1250 Gold auf Casual) und Waren aufladen.

### Bedienung per Bildschirmsteuerung (computer use)

| Aufgabe | Weg |
| --- | --- |
| Spiel starten | `Start-Process Colonization.exe` mit Arbeitsverzeichnis Spielordner, 70 s warten. Die Mod lädt automatisch (`Mod = Mods\ButThePeople\` in der INI). |
| Neue Partie | Einzelspieler (783,227) → Zufallskarte (783,269); Einstellungen bleiben gespeichert; Start (1150,439); 60 s warten; `Enter` schließt den Startdialog |
| Spiel laden | Einzelspieler → „Spiel laden“ (783,242) → Doppelklick auf den Eintrag |
| Europa | Knopf oben (742,24) oder `F2`; verlassen oben rechts (1155,17) |
| Runde beenden | **Erst auf die Karte klicken (z. B. 950,300), dann `Shift`+`Enter`.** Ohne Klick fehlt nach Popups der Fokus. |
| Ereignis-Panel rechts | „OK“ unten im Panel (1109,166) |
| Speichern | `Strg`+`S`, Namensfeld (560,368), dreifach klicken, Name tippen, `Enter` |
| Tooltip lesen | Maus auf das Ziel, kurz versetzt nochmals bewegen, 3 s warten, dann Ausschnitt vergrößern (zoom) |
| Spiel beenden | `Stop-Process -Name Colonization` (für Builds) oder Menü → „Zurück zum Hauptmenü“ |

Koordinaten gelten für den 1568x441-Rahmen der Bildschirmfotos.

### Stolperfallen beim Testen

- **Bildschirmschoner:** Er startet nach 5 Minuten ohne Eingabe (`scrnsave.scr`, nicht kennwortgeschützt: `ScreenSaverIsSecure = 0`). Dann scheitern Bildschirmfotos („empty capture 0x0“) und Klicks („blocked by UIPI“). Abhilfe: `Stop-Process -Id <PID von scrnsave.scr>`; nur wenn `ScreenSaverIsSecure` 0 ist. Die Schoner-Einstellungen nicht ändern (gehört nicht zu den erlaubten Systemänderungen). Monitor-Abschaltung im Netzbetrieb steht auf 0 (`powercfg /change monitor-timeout-ac 0`).
- **Spiel gestartet, während der Schoner lief:** Fehlermeldung „Initialize Renderer failed … Invalid 3D device type“. Spiel beenden und neu starten.
- **`Esc` auf der Karte** öffnet das Spielmenü; ein folgendes `Enter` wählt „Verlassen“ und **gibt die Partie auf**. Nie `Esc` + `Enter`.
- **Python-Dateien bei laufendem Spiel ändern:** Das Spiel lädt sie neu, der neue Bildschirm hat keine Attribute (`… has no attribute 'player'`), und jede Mausbewegung wirft eine Fehlermeldung. Spiel vor Python-Änderungen beenden oder danach neu starten.
- **Logs nicht löschen:** Löschen im Logs-Ordner blockiert die Sicherheitsprüfung des Werkzeugs. Größe 0 im Verzeichnis heißt nur, dass Windows die Größe erst beim Schließen schreibt; Inhalt direkt lesen.
- **Die vier Figuren rechts im Europa-Bildschirm** sind Dekoration; echte Kai-Einheiten stehen auf dem Steg.
- **„Rücksichtslose“ Popups** wie „Schiffe in Europa warten auf Eure Befehle“ blockieren den Europa-Knopf, bis man eine Option wählt.

## Release bauen

```bash
git archive --format=zip -9 --prefix=Assets/ --add-file=Assets/CvGameCoreDLL.dll --prefix= \
  -o ButThePeople-casual-vX.Y.Z.zip HEAD -- . ':!Project Files' ':!.github' ':!.gitignore' ':!.gitattributes' ':!.editorconfig'
gh release create vX.Y.Z -R cptwajo/but-the-people --verify-tag --prerelease --title "…" --notes-file notes.md ButThePeople-casual-vX.Y.Z.zip
```

- `--prefix=Assets/` **vor** `--add-file`, sonst landet die DLL im ZIP-Wurzelverzeichnis. Danach mit Python `zipfile` prüfen, dass `Assets/CvGameCoreDLL.dll` drin ist.
- Das ZIP ist rund 1,26 GB; Packen dauert 2–3 Minuten (im Hintergrund laufen lassen), Hochladen rund 10 Minuten. GitHub erlaubt bis 2 GB pro Datei.
- Vorher die **Release-DLL** bauen (nicht die Debug-DLL) und den Tag auf den Commit setzen, dessen CI grün ist.

## Regeln aus dem Auftrag (gelten weiter)

- Nur auf `casual`; kein Force-Push, nichts an `master`, keine Merges von `upstream`.
- Außerhalb des Repos nur: Installationen, Rechte auf `Mods`, DLLs neben `Colonization.exe`, Logging in der INI, Energieoptionen.
- Spiellogik nur mit `getSorenRandNum`; reine Anzeige (Tooltips, Farben) darf pro Rechner verschieden sein.
- Ein Commit pro Punkt, Eintrag in `CHANGELOG.md` (Datei, alt → neu) und `NIGHTLOG.md`; Commit-Nachrichten Englisch mit `Co-Authored-By`-Zeile, Doku Deutsch.
