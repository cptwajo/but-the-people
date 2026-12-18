# Was ist nach 0.10 noch komplexer als das Grundspiel?

Stand 15.12., nach dem Warenumbau. Vergleich mit dem Original-Colonization (2008). „Vorschlag“ ist Claudes Empfehlung für Casual. **wajo hat am 15.12. alle fünf freigegeben; umgesetzt in 0.10** (Abschnitt „Umsetzung“ unten).

## Zahlen

| Bereich | Grundspiel | Casual 0.10 | Vorschlag |
| --- | --- | --- | --- |
| Waren | 16 | 24 | bleibt |
| Berufe (verfügbar) | ca. 25 | 57 (davon 20 Militär und Ureinwohner) | bleibt |
| Gebäude (baubar) | ca. 45 | 109 (davon 10 nur Ureinwohner) | **4. und 5. Stufen streichen** (siehe 2.) |
| Gründerväter | 25 | 113 | bleibt (Auswahl schadet nicht) |
| Pionier-Aufträge | 3 (Straße, Pflügen, Roden) | 27 (16 in 0.10 gesperrt; seit 0.11 nur noch 7, weil die 9 Aufforst-Aufträge wieder erlaubt sind) | bleibt |
| Landtransporte | 1 (Wagenzug) | 6 | **auf 2 kürzen** (siehe 4.) |
| Gesellschaftsformen (Zivics) | keine | 10 | bleibt |

## Die großen Brocken

### 1. Drei Stadtwerte, die es im Grundspiel nicht gibt
- **Gesundheit**: Ab Größe 3 sinkt sie; Arztpraxis, Krankenhäuser, Brunnen, Friedhof und Heiler halten dagegen. Bei schlechter Gesundheit werden Bürger krank.
- **Zufriedenheit**: Ab Größe 3 entsteht Unzufriedenheit; Taverne, Saloon, Theater, Oper und Unterhalter halten dagegen. Zu viel Unzufriedenheit gibt Unruhe (Stadt brennt, Produktion steht).
- **Verbrechen und Justiz**: Ab Größe 12; vier Gerichte, Gefängnis und Richter halten dagegen. Verbrechen kostet Gold.

**Stand 0.26: Gesundheit sowie Verbrechen und Justiz sind ganz abgeschaltet** (Wunsch von wajo nach der Testpartie vom 18.12.2026); Zufriedenheit bleibt. Der ursprüngliche Vorschlag für 0.10 war:

**Entschärfen statt streichen.** Gesundheit und Unzufriedenheit erst ab Größe 8 (heute 3), Verbrechen bleibt ab 12. Kleine und mittlere Städte spielen sich dann wie im Grundspiel; wer groß baut, braucht die Gebäude. Nur zwei Werte in `GlobalDefinesAlt.xml`, leicht rückgängig zu machen.

### 2. Vierte und fünfte Ausbaustufen
Große Eisenwarenfabrik, Großes Zeughaus, Holzmanufaktur, Kathedrale + Kathedrale des Erzbischofs, Elitehochschule, Marinehafen, Zitadelle + Große Bastion, Zentrales Zollamt, Überregionaler Kolonialmarkt, Pferdewechselstation. Im Grundspiel endet jede Reihe nach drei Stufen.

**Vorschlag:** diese 12 Gebäude sperren (wie die Gebäude der weggefallenen Waren). Gründerväter, die darauf Boni geben, verlieren dann nur diesen Bonus.

### 3. Lernen durch Arbeit mit Flucht und Aufstand
Schuldknechte und Kleinkriminelle können fliehen (5 %), Versklavte sich auflehnen (3 %). Für Casual eher Ärger als Spaß.

**Vorschlag:** Flucht und Aufstand auf 0; das Aufsteigen zum Experten durch Arbeit bleibt.

### 4. Sechs Landtransporte
Ochsenkarren, Planwagen, Treck, Postkutsche, Conestoga-Wagen, Fuhrwerk. Im Grundspiel gibt es nur den Wagenzug.

**Vorschlag:** Ochsenkarren (Anfang) und Planwagen (später) behalten, die anderen vier nicht mehr baubar.

### 5. Binnenmarkt mit Nachfrage-Ereignissen
Eigene Städte kaufen Waren; dazu Ereignisse, die Nachfrage und Preis schwanken lassen.

**Vorschlag:** Binnenmarkt behalten (er macht Fertigwaren ohne Schiff verkaufbar), Nachfrage-Ereignisse aus.

## Was bleibt, weil es Spaß macht
Afrika und Port Royal, Kombinationswaren, Gründerväter, Zivics, Militär-Varianten (spielen erst bei der Unabhängigkeit eine Rolle), drei Straßenarten.

## Umsetzung (0.10)

| Nr. | Was | Wo |
| --- | --- | --- |
| 1 | Gesundheit und Unzufriedenheit durch Einwohner erst ab Größe 8 (vorher 3). Feste und Unruhe aus Unzufriedenheit prüft das Spiel erst ab Größe 16 (doppelter Wert, so in der DLL). Arztpraxis, Krankenhäuser, Brunnen, Friedhof, Taverne bis Oper und die Gerichte bleiben baubar; sie kosten nur Hämmer und Werkzeug und ihre Berufe (Heiler, Unterhalter, Richter) brauchen keine Waren. Die Taverne braucht kein Bier. | `GlobalDefinesAlt.xml` |
| 2 | 12 Gebäude für Europäer gesperrt; die Statue des Gouverneurs braucht jetzt den Städtischen Markt statt des Überregionalen | `CIV_EFFECT_DEFAULT_EUROPEAN`, `economy_apply.py` slim() |
| 3 | Flucht und Aufstand: alle Chancen 0, dazu in der DLL „Chance 0 heißt nie“ (vorher gelang es bei Würfel 0 trotzdem) | `GlobalDefinesAlt.xml`, `CvCity.cpp` |
| 4 | Postkutsche, Conestoga-Wagen, Fuhrwerk für Europäer gesperrt. Es bleiben drei Wagen: Ochsenkarren (2 Plätze, 1 Feld, Anfang), Planwagen (2 Plätze, 2 Felder), Treck (4 Plätze, 2 Felder, braucht Sägewerk; auf Wunsch von wajo). Gründervater James Lancaster schenkt Planwagen statt Postkutsche, den Treck wie bisher. Lager (3 Stufen + Zollhaus) und Häfen (Landungssteg bis Werft) bleiben; nur der Marinehafen (5. Stufe) ist gesperrt, die Werft baut alle Schiffe und bietet 20 Liegeplätze. | `CIV_EFFECT_DEFAULT_EUROPEAN`, `CIV4FatherInfos.xml`, `CIV4EventInfos.xml` |
| 5 | Nachfrage-Ereignisse im Binnenmarkt aus | `GlobalDefinesAlt.xml` |

Die Ureinwohner sind nicht betroffen: Ihre Gebäude Dorfwall und Chickee hängen an denselben Klassen wie Große Bastion und Zentrales Zollamt, deshalb die Sperre nur für europäische Spieler.
