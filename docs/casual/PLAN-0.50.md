# Plan für Version 0.50 (Arbeitstitel „0.5“)

Stand: 22.12.2026, Grundlage ist casual-v0.40. Das ist ein Plan, noch nichts davon ist im Spiel. (Der Abschnitt „0.5“ in `ROADMAP-1.0.md` ist älter, umgesetzt und hat hiermit nichts zu tun.)

**Zur Nummer:** Der Updater in 0.30 und 0.4 vergleicht Zahlen und hält 0.5 für älter als 0.40. Wer noch dort steht, bekäme 0.5 per Doppelklick nicht angeboten. **0.50** finden alle.

## Ziel

1. Eine Größe wählen genügt: Klein = 2, Standard = 3, Groß = 4 Kolonialmächte. Plätze, Stämme und Karte passen dann zusammen.
2. Vier faire Karten statt einer: Streifen, Kleeblatt, Vier Inseln, Flussland.
3. Casual S, M und L fühlen sich gleich gut an.

## 1. Wo wir stehen

### Stabilität

| Nachweis | Ergebnis |
|---|---|
| 0.4, LAN, 3 Instanzen auf einem PC | 93 + 123 Runden, kein OOS |
| 0.27, LAN auf einem PC | 168 + 177 Runden, kein OOS |
| 0.26, LAN auf einem PC | rund 1030 Runden, kein OOS |
| 0.25, vier echte PCs (18.12.) | ein OOS in Runde 27; Gegenmaßnahmen seit 0.26 |

Auf einem PC ist der Stand stabil. **Die Lücke:** Seit den Gegenmaßnahmen gibt es keine dokumentierte Prüfung mit mehreren echten PCs. 0.40 selbst ist seit der letzten Änderung (−5 % Kampfwerte) nur an Zahlen und Texten geprüft, nicht gespielt.

### Casual S, M und L

M passt am besten, L braucht zwei Korrekturen, S ist zu dünn. In Ordnung sind Gebäude, Gründerväter, Schule, Pioniere, Kultur, Einwanderungswellen, Markt, Steuern und die Armee des Königs (rund 12 Landeinheiten und 4 Schiffe je Spieler).

| Nr. | Befund | Änderung |
|---|---|---|
| 1 | Nahrung für einen neuen Bürger: S 70, M 70, L 105. S wächst also nicht schneller als M (Geburten je Partie rechnerisch 1,6 / 2,3 / 2,3). | S `iGrowthPercent` 50 → 35, nur zusammen mit Nr. 6 (der Wert steuert auch die Fahrzeit) |
| 2 | Lernen durch Arbeit dauert im Mittel 31 / 34 / 38 Runden, das sind 28 / 21 / 16 % der Partie. | Grundchance bei S × 50/35 |
| 3 | Der Bonus für das Lernen bei Experten rechnet sich durch Ganzzahl-Teilung immer auf 0 (`CvCity.cpp`, um 13470). | mit × 100 rechnen, Wirkung vorher durchrechnen |
| 4 | Startgold immer 2000, Einheitenpreise wachsen aber mit: reicht für 11 / 8 / 5 Kolonisten. | L 3000 |
| 5 | Gold aus Kronaufträgen und Meilensteinen ist fest (`CasualDynamics.cpp`). | mit der Spielgeschwindigkeit skalieren |
| 6 | Mit dem Gründervater Cabral kann die Fahrt nach Europa 0 Runden dauern. | mindestens 1 Runde (`CvPlayer::calculateEuropeTravelTime`) |
| 7 | Lagebild meldet auf L „Wachstum langsam“ ohne Grund (`CasualDashboard.py`). | Grenze 25 / 25 / 38 |
| 8 | Hinweise zu festen Runden (15, 25). | mitskalieren |

Nur eine echte Partie zeigt: in welcher Runde 50 % Rebellen erreicht werden, ob die Frist der Kronaufträge auf S reicht und ob der Krieg spannend und lang genug ist.

## 2. Plätze voreinstellen

**Es geht.** Ein Prototyp der DLL (nicht im Repo) hat am 22.12. im LAN-Raum mit zwei Fenstern gezeigt:

- Karte Casual, Größe Klein: Platz 1–2 für Menschen, 3–6 KI, ab 7 geschlossen. Der Mitspieler sieht dasselbe.
- Gestartet ergibt das 2 Kolonialmächte und 4 Stämme auf beiden Seiten; die Streifen unterscheiden sich in 0 Feldern. Gespielt wurde diese Partie nicht.
- Die Stämme müssen nicht einzeln gewählt werden: Die DLL füllt KI-Plätze zuerst mit Ureinwohnern, und seit 0.9 sind nur friedliche Stämme wählbar.

| Größe | Kolonialmächte | Stämme | Plätze |
|---|---|---|---|
| Winzig, Klein | 2 | 4 | 6 |
| Standard | 3 | 6 | 9 |
| Groß und darüber | 4 | 8 | 12 |

Noch zu lösen:

- **Wechsel der Größe im offenen Raum:** Die Gesamtzahl stimmte, aber neue Plätze standen auf „Offen“, und Platz 3 blieb KI. Ursache: Das Spiel ändert die Größe, ohne `setWorldSize` der DLL aufzurufen, ruft danach aber `setMapScriptName`. Dort muss die DLL prüfen, ob sich Karte **oder** Größe seit der letzten Belegung geändert hat. Eigene Änderungen des Gastgebers bleiben sonst erhalten.
- **KI als Kolonialmacht:** Der Gastgeber stellt einen offenen Platz auf KI. Muss eine Kolonialmacht ergeben, keinen weiteren Stamm. Noch nicht erprobt.
- **Gemeinsames Team:** Alle Menschen automatisch in Team 1. Noch nicht erprobt; klappt es nicht, bleibt es bei der Handeinstellung.
- **Hinweisfenster** „Keine KI-Kolonialmächte im Spiel“ auf Casual-Karten unterdrücken.
- Andere Karten behalten das normale Verhalten. Die Schwierigkeit stellt weiter jeder selbst ein.

## 3. Karten

**Regeln für alle vier:** Land je Spieler ist bei 2, 3 und 4 Spielern gleich groß, die Karte wächst mit. Jede Nation bekommt eine Kopie derselben Vorlage: zwei Küstenplätze, Silber und Startausstattung am Hauptstadtplatz, zwei Stämme mit eigenem Land. Europa ist für alle gleich weit. Wo Europa links und rechts liegt, bekommen beide Seiten den Typ `EUROPE_EAST`, denn nur die Himmelsrichtung bestimmt die Fahrzeit. Afrika und Port Royal erreicht man aus jeder Europa-Zone.

### Streifen (vorhanden, wird angeglichen)

Größe bestimmt die Zahl der Streifen (2 / 3 / 4). Die Kartenoptionen „Streifengröße“ und „Kolonialmächte“ entfallen, der Streifen ist immer 15 Reihen hoch (heutiges Mittel). Folge: Partien mit 5 bis 8 Kolonialmächten gehen auf dieser Karte nicht mehr.

### Kleeblatt

```
E ~ ####   #### ~ E     E = Europa/Afrika, links und rechts
E ~ #### ~ #### ~ E     # = Blatt
E ~    ## ##    ~ E     Stiele treffen sich in der Mitte (Landweg)
E ~    ## ##    ~ E
E ~ #### ~ #### ~ E
E ~ ####   #### ~ E
```

Vier gespiegelte Blätter, Häfen nach außen, Dörfer zur Mitte.

### Vier Inseln

Gleiche Anordnung, aber rundliche Inseln mit Wasser dazwischen und Strand ringsum. Dörfer liegen auf der eigenen Insel. Zwischen den Inseln geht alles nur per Schiff: Wagen verbinden nur die Städte auf derselben Insel.

### Kleeblatt und Inseln bei 2 und 3 Spielern

Es bleiben immer vier Blätter oder Inseln.

| Spieler | Aufteilung |
|---|---|
| 2 | jede Nation eine Seite: Heimat und ein zweites Blatt zum Ausbreiten |
| 3 | je ein Blatt; das vierte ist frei und gehört niemandem |
| 4 | je ein Blatt |

Bei 3 Spielern liegt das freie Blatt nicht für alle gleich nah: zwei sind Nachbarn, einer liegt schräg gegenüber. Es bekommt deshalb keine Startvorteile wie Silber. Bei 2 Spielern ist mehr Land da als bei 4, das ist die Ausnahme von der Regel oben.

### Flussland

```
#######~#####~~~ E      ~ = Kanal, 1 Feld breit, für alle Schiffe
##~~~~~~~~~~~~~~ E      S = Stadtplatz am Kanal
##S###~##S###~~~ E      # = Land, im Westen zusammenhängend
```

Je Nation ein Flusssystem, das sich nach Westen verzweigt und jeden vorgesehenen Stadtplatz erreicht. Zwei technische Vorgaben:

- Die Kanäle sind **Küstengewässer**, nicht das Gelände „Großer Fluss“: Karavelle, Galeone und die meisten Schiffe dürfen dort nicht fahren, und Hafengebäude brauchen Küste.
- Landeinheiten kommen nicht über Wasser. Die Kanäle enden deshalb vor dem Westrand; über das Land dort sind alle Teile verbunden. Das Skript prüft beides nach dem Bau: jedes Schiff kommt zu jedem Platz, jeder Wagen auch.

## 4. Arbeitspakete

| Paket | Inhalt | Fertig, wenn |
|---|---|---|
| A | S/M/L-Korrekturen aus Abschnitt 1 | Rechentabelle für S/M/L stimmt, Lagebild ohne Fehlalarm |
| B | Plätze voreinstellen (`CvInitCore`, `CvWorldInfo`), Hinweisfenster | alle Größen, Hin- und Herwechseln, zweiter Spieler sieht dasselbe, KI-Kolonialmacht klappt |
| C | Gemeinsames Modul aus dem Streifen-Skript; Streifen nach Größe; DLL kennt mehrere Casual-Karten (heute nur `CASUAL_STRIPE_MAP_SCRIPT`), Gebiet je Nation kommt vom Skript | Streifen wie bisher, 0 Felder Unterschied, Siedlungsplan stimmt |
| D | Vier Inseln (einfachste neue Form) | Prüfungen unten |
| E | Kleeblatt | Prüfungen unten |
| F | Flussland (schwierigste Karte, zuletzt) | Prüfungen unten |
| G | Doku, Anleitung, Lagebild-Prüfung der Optionen, Änderungsliste | Texte Deutsch und Englisch |

Vorher zu klären ist bei Paket C, ob das Spiel ein gemeinsames Modul im Ordner `PrivateMaps` findet und ob es dann selbst als Karte in der Auswahl steht; sonst liegt es unter `Assets/Python`.

**Prüfungen je neuer Karte:** 20 gewürfelte Karten je Größe; Vorlage in jedem Gebiet gleich (gespiegelt verglichen), Fahrzeit und Entfernung nach Europa gleich, beide Stadtplätze mit Startausstattung, Dörfer auf eigenem Land, alle Plätze per Schiff erreichbar. Dann ein Start im Spiel je Größe mit Blick auf die Karte.

**Stabilität vor der Veröffentlichung:** LAN-Dauertest mit 3 Fenstern, mindestens 100 Runden je Karte, ohne OOS, dazu Speichern, Laden und Neubeitritt. Danach eine Partie auf den vier echten PCs mit eingeschalteter OOS-Aufzeichnung. **Erst diese Partie schließt die Lücke aus Abschnitt 1**; sie geht schon mit 0.40.

## 5. Offene Entscheidungen

1. Nummer 0.50 statt 0.5 (Empfehlung: 0.50).
2. Alles in einer Version, oder zuerst A bis C als 0.50 und die drei neuen Karten als 0.51 (Empfehlung: zwei Schritte).
3. Freies viertes Blatt bei 3 Spielern in Ordnung (Empfehlung: ja), oder ein dreiblättriges Kleeblatt.
