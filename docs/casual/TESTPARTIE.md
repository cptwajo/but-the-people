# Testpartie Casual (Stand 0.15)

Kurzanleitung für eine Testpartie, allein oder zu mehreren. Ziel: sehen, ob die Casual-Hilfen das Spiel leichter machen, ohne zu stören.

## Vorbereiten

1. Spiel starten, Mod **But the People** laden (Branch `casual`, DLL aus dem letzten Build).
2. Einzelspieler oder Mehrspieler → **Spiel individuell anpassen**.
3. Empfohlene Einstellungen:
   - **Spielgeschwindigkeit:** Casual M (etwa 160 Runden, ein langer Abend). Für einen kürzeren Abend Casual S (etwa 110 Runden), für zwei Abende Casual L (etwa 240). Ein Rundenlimit gibt es nicht.
   - **Spieloptionen:** Kleineres Königliches Expeditionskorps an (verkleinert auch die Startarmee auf 30 %, etwa 12 Landeinheiten je König). Wer weniger Text will: Keine Zufallsereignisse.
   - **Karte:** klein oder Standard, 2–4 Kolonialmächte.
4. Im Mehrspieler: alle mit derselben festen Version `casual-v<Version>` aus den Releases, Anleitung für Mitspieler: `INSTALLATION.md`, Details: `MEHRSPIELER.md`.

## Worauf achten

### Runde 1–5: Gründungsplätze

- **Grünes Feld** = vorgeschlagene Hauptstadt, **graue Felder** = Nebenkolonien.
- **Gelbe Kreise** = alle guten Plätze der aufgedeckten Karte, egal wie weit. Damit könnt ihr die Plätze fair aufteilen (z. B. reihum wählen). Ab Runde 6 verschwinden sie.
- Maus auf ein Feld: Tooltip nennt Rolle, Grund und die drei stärksten Erträge.
- Fragen: Sind die Plätze sinnvoll? Fehlen gute Plätze, oder sind es zu viele/zu wenige Kreise?

### Lagebild (oben links)

- **Erste Schritte** (12 Aufgaben) hakt sich selbst ab.
- **Hinweise:** kritisch (rot), Warnung (orange), Info. Neu:
  - „X baut nichts; Vorschlag: …“ und „… fertig nächste Runde, danach …?“ mit **bauen**. Achtung: Solange das Spielfenster „Was wollt Ihr errichten?“ offen ist, reagiert das Lagebild nicht. Am besten „bauen“ eine Runde vor Fertigstellung klicken.
  - „Feinde in der Nähe“: sichtbare feindliche Einheiten bis 2 Felder an einer Kolonie (wilde Tiere zählen nicht, sie greifen Kolonien nicht an).
  - „Überschuss geht nicht zur Hauptstadt“ mit **einrichten** (setzt Export/Import, danach Wagenzug automatisieren).
- **Vergleich** der Kolonialmächte, **Königsarmee** gegen eigene Kampfeinheiten.
- Fragen: Welche Hinweise helfen, welche nerven? Stimmt der Bauvorschlag?

### Neu in 0.23

- **Auftrag der Krone, Markt, Silber, nächstes Ziel** stehen als Zeilen im Lagebild; Maus darauf zeigt die Regeln.
- **Automatischer Verkauf:** In der Kolonie Waren für die Ausfuhr markieren, Schiff wählen, Taste R, Route Kolonie → Europa ankreuzen. Fährt es von selbst, verkauft es, kommt es zurück?
- **Silber** (0.24): Läuft es zur angezeigten Runde aus, und passt der Zeitpunkt?
- Fragen: Sind die Aufträge zu schaffen? Ist die Belohnung zu groß oder zu klein? Bemerkt ihr die Marktänderungen rechtzeitig?
- **Mehrspieler:** Erscheint die rote Meldung „nicht synchron“, bitte Runde und letzte Aktion notieren und wie in `MEHRSPIELER.md` vorgehen.

## Danach

- Spielstand speichern (Strg+S) und bei Problemen mitschicken.
- Fehler: `Dokumente/My Games/Civilization IV Colonization/Logs/PythonErr.log` (sollte leer sein).
- Eindrücke kurz notieren: Was war hilfreich, was fehlte, was störte, wie lange hat die Partie gedauert?
