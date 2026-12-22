# Hilfsskripte für Colonization Casual

Python 3 (`C:\Users\<Name>\AppData\Local\Programs\Python\Python312\python.exe`). Alle Pfade relativ zum Mod-Ordner.

| Skript | Aufruf | Zweck |
| --- | --- | --- |
| `xmlcheck.py` | `python xmlcheck.py Assets/XML` | Alle XML-Dateien auf Wohlgeformtheit prüfen (erwartet: `0 bad`) |
| `addtext.py` | `python addtext.py Assets/XML/Text/CIV4GameText_Colonization_utf8.xml TXT_KEY_X "English" "Deutsch"` | Textblock anlegen; Französisch, Italienisch, Spanisch bekommen den englischen Text. Farben nur als `[COLOR_WARNING_TEXT]…[COLOR_REVERT]`, nie `<color>` (bricht das XML). |
| `clrow.py` | `python clrow.py docs/casual/CHANGELOG.md 0.3 "| Punkt | Datei | Alt | Neu |"` | Zeile im CHANGELOG-Abschnitt einer Version anhängen |
| `nl.py` | `python nl.py docs/casual/NIGHTLOG.md --dec "Frage|Entscheidung|Begründung" --log "Punkt|Ergebnis|Commit"` | Entscheidung bzw. Verlaufszeile mit Uhrzeit ins NIGHTLOG |
| `dupcheck.py` | `python dupcheck.py` (vom Mod-Ordner aus; `-v`: auch gleiche Doppel) | Text-Tags, die in mehreren Dateien unter `Assets/XML/Text` stehen; meldet „DIFFER“ und endet mit Fehler, wenn sich Englisch oder Deutsch der Kopien unterscheiden (welche Kopie das Spiel nimmt, hängt von der Ladereihenfolge ab) |
| `units_apply.py` | `python units_apply.py` (vom Mod-Ordner aus, nach `economy_apply.py`) | Legt Einheiten und Soldatenberufe zusammen (0.40); kann beliebig oft laufen |
| `units_check.py` | `python units_check.py` | Meldet jede Stelle in XML, Code und Texten, die noch auf eine entfernte Einheit zeigt (erwartet: `0 open problems`) |

C++-Dateien (Latin-1, CRLF) nicht mit `sed -i` aus Git Bash bearbeiten: das entfernt die CR. Besser ein kleines Python-Skript mit `io.open(p, encoding='latin-1', newline='')` und exaktem Suchen/Ersetzen mit `assert s.count(alt) == 1`.

- `Casual-Tausch.bat` / `Casual-Tausch.ps1`: tauscht auf dem Entwickler-Rechner den Git-Ordner gegen das Paket der neuesten festen Version und zurück (siehe `docs/casual/MEHRSPIELER.md`).
