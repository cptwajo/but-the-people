# Testabend Mehrspieler: Ablauf und Notfallplan

Für die Probe vor der LAN. Ziel: zwei Stunden mit allen Rechnern ohne „Out of Sync“ (OOS). Einstellungen und Hintergründe: `MEHRSPIELER.md`.

## Am Tag vorher, jeder für sich (15 Minuten)

1. Spiel beenden, im Ordner `Mods\ButThePeople` **`Casual-Update.bat`** doppelklicken, auf die neueste Version aktualisieren.
2. **`Casual-Pruefsumme.bat`** doppelklicken und die acht Zeichen in die Gruppe schreiben. Alle müssen dieselben haben. Abweichung: Mod-Ordner löschen, Paket neu entpacken.
3. In `Dokumente\My Games\Civilization IV Colonization\CivilizationIV.ini` setzen: `LoggingEnabled = 1`, `SynchLog = 1`, `RandLog = 1`.
4. Im Ordner `Dokumente\My Games\Civilization IV Colonization\` müssen `CustomAssets` und `Mods` leer sein. Dateien darin ändern das Spiel nur auf diesem Rechner.
5. Spiel einmal starten und eine Einzelpartie bis Runde 2 spielen. Oben im Lagebild muss **Build 1461** stehen (oder die Nummer der veröffentlichten Version, bei allen gleich).
6. In Steam keine Beta-Version des Spiels eingestellt haben. Andere große Downloads am Abend aus.

## Start (20 Minuten)

1. Alle: PC neu starten, Spiel über Steam starten, Mod laden.
2. Jeder nimmt einen **eigenen Spielernamen** (kein Name doppelt) und eine eigene Nation.
3. **Neue Partie** beginnen, keinen Spielstand einer älteren Version laden.
4. Gastgeber geht das Einstellungsblatt in `MEHRSPIELER.md` durch. Gastgeber ist der Rechner mit der stabilsten Leitung, am besten per Kabel.
5. Das Fenster „Warnung! Spieler …: LoggingEnabled=1“ zu Beginn ist harmlos und kommt von Schritt 3 des Vortags; schließen.
6. Erst starten, wenn alle im Raum und auf „Bereit“ sind. Niemand verlässt seinen Platz im Einrichtungsbildschirm wieder; passiert es doch, Raum neu öffnen.

## Prüfpunkte

| Wann | Was | Gut ist |
| --- | --- | --- |
| Runde 2 | Runde beenden | keine OOS-Meldung: alle haben dieselbe DLL |
| Runde 10 | Gastgeber speichert (`Test-R010`). Ein Spieler drückt Strg+Umschalt+N → „Generate OOS debug log“ | keine OOS-Meldung |
| Runde 20 | Ein Spieler beendet das Spiel mit Absicht und tritt über **LAN-Spiele** der laufenden Partie wieder bei. Die anderen wählen im Fenster **„Weiter warten“** | er ist nach etwa einer Minute wieder auf seinem Platz, keine OOS-Meldung |
| danach alle 10 Runden | speichern mit Rundennummer | – |
| nach 2 Stunden | Gastgeber speichert, alle beenden, Partie gemeinsam neu laden, drei Runden spielen | keine OOS-Meldung |

Bewusst ausprobieren, weil hier früher Fehler lagen: Stadtansicht offen lassen, während andere ziehen; in Europa einkaufen und verkaufen; Ereignisse beantworten; mit Häuptling und König feilschen; eine Kolonie aufgeben.

## Wenn „Out of Sync“ erscheint

Der Reihe nach, höchstens fünf Minuten:

1. **Alle hören auf zu klicken.** Runde und letzte Aktion notieren.
2. Gastgeber speichert (`OOS-R0xx`).
3. Alle beenden das Spiel. Jeder packt die Dateien „Sync trace player … .txt“ und „Desync log … .txt“ aus `Mods\ButThePeople` und den Ordner `Logs` in ein Zip. Ohne die Dateien **aller** Rechner lässt sich die Ursache kaum finden.
4. Gastgeber lädt `OOS-R0xx`, alle treten bei, weiterspielen. Der Stand des Gastgebers gilt.
5. Kommt die Meldung innerhalb weniger Runden wieder: den Stand von vor zehn Runden laden. Kommt sie auch dort: Prüfsumme aller Rechner vergleichen.

## Wenn das Spiel stehen bleibt und „Warten auf erneute Spielverbindung“ meldet

Das ist kein OOS, sondern eine abgebrochene Verbindung; in den Tests kam es einmal vor. Der Gastgeber wählt „Weiter warten“. Der andere beendet sein Spiel, startet neu und tritt über LAN-Spiele wieder bei. Klappt das nicht: Gastgeber speichert im selben Fenster, alle laden neu.

## Wenn ein Spiel abstürzt

Die anderen wählen „Weiter warten“. Der Abgestürzte startet neu und tritt über LAN-Spiele wieder bei. Danach liegt ein Bericht in `%LOCALAPPDATA%\CrashDumps` (`Colonization.exe.….dmp`); diese Datei aufheben.

## Entscheidung für die LAN

- **Dabei:** keine OOS-Meldung, oder eine einzige, die nach dem Neuladen nicht wiederkommt.
- **Nicht dabei:** OOS kommt nach dem Neuladen zurück. Dann die Dateien aus Schritt 3 weitergeben.
