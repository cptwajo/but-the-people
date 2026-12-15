# Plan für Version 1.0

Stand: 14.12.2026, nach der ersten Partie zu viert (Version 0.8.1). Grundlage sind die Rückmeldungen aus dieser Partie, die Entscheidungen von wajo vom selben Abend und eine vollständige Bestandsaufnahme der Spieldateien (Waren, Berufe, Einheiten, Gebäude, Märkte, Karte, Code). Dieser Plan ersetzt die Abschnitte zur Warenzahl in `PLAN.md` und `ROADMAP-1.0.md`.

## Leitbild

**Casual „But the People“: so einfach wie das Original-Colonization, mit den schönen Dingen aus BTP.**

- Eine Koop-Partie zu viert dauert einen Spieleabend und läuft ohne „Out of Sync“ bis zur Unabhängigkeit.
- **Bauen geht nur mit Hämmern (aus Holz) und Werkzeug.** Für Gebäude, Schiffe und alles in der Stadt braucht es nichts anderes.
- **Einfache Rohwaren und Silber** sind das Geld der ersten Kolonien: Zucker, Tabak, Baumwolle, Felle und Silber anbauen oder abbauen, verladen, in Europa verkaufen.
- **Afrika und Port Royal bleiben** als zusätzliche Märkte. Afrika ist der Ort, an dem man alle Feld-Experten kaufen kann.
- **Keine Störungen ohne Spaß:** kein Wetter auf der Karte, keine wilden Tiere, keine kriegerischen Ureinwohner, keine brennende Stadt ohne Erklärung.
- Gilt **in jedem Spiel** der Mod, nicht nur auf der Schwierigkeit Casual.

## Entscheidungen vom 14.12. (wajo)

| Frage | Entscheidung |
| --- | --- |
| Silber | bleibt, unbedingt |
| Einfache Rohwaren | bleiben, unbedingt |
| Kanonen | bleiben, einfach herzustellen |
| Afrika und Port Royal | bleiben mit Handel und Kauf; dort fällt nur weg, was es nicht mehr gibt |
| Wilde Tiere, Wetter | in jedem Spiel weg |
| Ureinwohner | in jedem Spiel friedlich, Kriegsstämme raus |
| Fische | Hauptstadt-Platz der Streifenkarte hat immer mindestens 2 Fische |
| Experten kaufen | Afrika: alle Berufe, die Stadtfelder bearbeiten. Europa: davon nur Holzfäller, Bauer und Fischer |
| Ketten | Was wegfällt, darf nirgends mehr erzeugt, verarbeitet, gehandelt, gekauft oder verkauft werden |
| Umfang | Nicht ganz Original: etwa 25 Waren und 40 Berufe, Bier und Brot ja, aber **keine zusätzlichen Rohwaren** (keine Gerste, kein Vieh). Etwas mehr Tiefe als das Original, in Summe flüssig spielbar |

Was danach noch offen war, hat Claude in der Nacht selbst entschieden; diese Punkte sind mit **(Claude)** markiert und können geändert werden.

## Versionen

| Version | Inhalt | Test |
| --- | --- | --- |
| **0.9** | Synchronisation, Wetter, Tiere, Ureinwohner, Unruhe, Streifenkarte mit 2 Fischen | Partie zu viert |
| **0.10** | Neue Wirtschaft (24 statt 63 Waren, etwa 40 statt 101 Berufe): Waren, Berufe, Gebäude, Schiffe, Märkte, Namen | Partie zu viert |
| **1.0** | Nur Fehlerbehebung nach einer ganzen Partie bis zur Unabhängigkeit | Partie zu viert |

---

## A. Synchronisation (Blocker, 0.9)

**Befund:**
- In der Partie vom 14.12. lief zweimal nur Jochens Rechner auseinander. Die Desync-Logs der anderen drei Rechner sind gleich (zwei byte-gleich, einer nur in anderer Sprache).
- Jochens Dateien sind identisch mit dem Paket 0.8.1, `CustomAssets` ist leer. Die Ursache liegt im Spiel, nicht in seiner Installation.
- Der Unterschied entstand bei der Rundenauswertung von 1501 auf 1504. Unter anderem stand bei Jochen ein Pionier von wajo auf einem anderen Feld und hatte schon eine Farm gebaut, und ein anderer Einwanderer kam aus Europa.
- Jochen war nach der ersten Meldung neu beigetreten, also hatte er einen frisch geladenen Spielstand, die anderen nicht.

**Wahrscheinlichste Ursache:** Werte, die nicht im Spielstand gespeichert werden (Zwischenspeicher). Wer neu lädt, hat sie leer oder anders als die, die durchgespielt haben. Automatisierte Einheiten (Pioniere) und die Einwanderung lesen solche Werte.

**Maßnahmen:**
1. Die Casual-Änderungen der DLL auf alles prüfen, was Zustände nur auf einem Rechner ändert (Bildschirm, aktiver Spieler) oder nicht gespeichert wird. Gefundenes beheben.
2. Die Spielfunktionen, die in der Partie liefen (automatische Pioniere, Einwanderung), auf ungespeicherte Zwischenspeicher prüfen.
3. Nach dem Laden eines Spielstands alle bekannten Zwischenspeicher auf allen Rechnern gleich neu aufbauen. *Stand 0.23:* Wegsuche, Haltung der Ureinwohner, Ranglisten der Kolonien und Kulturwerte werden jetzt auf allen Rechnern gleich beim Rundenwechsel erneuert. Noch nicht: die Regeln nach einem Wechsel zwischen Mensch und KI.
4. Anleitung `MEHRSPIELER.md`: Bei der roten Meldung sofort speichern, alle laden den Stand neu (nicht nur einer). Für die Fehlersuche `RandLog = 1` in der INI.

**Erfolg:** In der Testpartie zu 0.9 gibt es in zwei Stunden keine Meldung; wenn doch, liefern die Zufallsprotokolle die Stelle.

## B. Kein Wetter (0.9)

- Wegfallen: Günstige Brise, Ungünstige Winde, Gewittersturm, Tornado, Nebel, Sandsturm, Schneesturm. Das sind Kartenfelder, die jede Runde zufällig entstehen.
- Umsetzung: in `CIV4FeatureInfos.xml` bei diesen sieben `bGeneratedEveryRound` = 0 und `iAppearance` = 0. Das Ereignis „steife Brise“ (`EVENTTRIGGER_TAILWIND`) bekommt Gewicht 0.
- Prüfen: Nach 30 Runden steht auf der Karte keines dieser Felder.

## C. Keine wilden Tiere (0.9)

- Die Optionen „Keine wilden Tiere an Land“ und „im Wasser“ sind standardmäßig an.
- Zusätzlich setzen alle Schwierigkeiten `iAIAnimalLandNumTurnsNoSpawn` und `iAIAnimalSeaNumTurnsNoSpawn` auf 9999. Dann kommen auch keine Tiere, wenn jemand die Option abwählt. Nötig, weil das Spiel sonst trotz 0 % gelegentlich ein Tier setzt.
- Prüfen: Nach 30 Runden gibt es keine Einheit des Spielers „Wilde Tiere“.

## D. Friedliche Ureinwohner (0.9)

**Befund:** 31 Stämme. 9 haben die Eigenschaft „Plünderer“, einige ziehen schnell in den Krieg oder sind von Grund auf misstrauisch. Alle Anführer überfallen ab der Stimmung „verärgert“. Das Spiel kann denselben Stamm mehrfach vergeben; in der Partie waren alle 4 Stämme Tupi.

**Maßnahmen:**
1. **Kriegsstämme raus** (nicht mehr wählbar, `bAIPlayable` = 0, auch nicht für Spieler): Tupi, Apachen, Shuar, Huronen, Kariben, Machiparo, Mixteken, Comanchen, Toromona (Plünderer), dazu Azteken und Tarasken (schnell im Krieg) sowie Irokesen und Omagua (misstrauisch). Es bleiben 18 Stämme, genug für jede Kartengröße bis „Groß“. **(Claude)**
2. **Keine Überfälle:** Bei allen Anführern `NativeRaidAttitudeThreshold` auf „keine“. Handel, Lernen, Missionen, Geschenke bleiben.
3. **Jeder Stamm nur einmal:** Die DLL ersetzt beim Spielstart doppelte Stämme durch einen noch nicht vergebenen. Den Code dafür gibt es schon für Szenarien; er läuft künftig immer.
4. Prüfen: 20 Karten mit 8 Stämmen erzeugen, kein Stamm doppelt, keiner aus der Liste.

## E. Brennende Stadt und Unruhe (0.9)

**Befund:** Feuer und Rauch zeigt das Spiel, solange eine Stadt „besetzt“ ist. Ohne Krieg passiert das durch:
- **Unruhe:** ab 6 Einwohnern, wenn die Unzufriedenheit die Zufriedenheit um 5 übersteigt; dann 3 Runden ohne Produktion.
- **Kriminalität:** Wenn man die Kriminalität nicht bezahlen kann, 1–2 Runden ohne Produktion.
- **Fehlende Verteidiger:** ab 5 Einwohnern ohne Soldat in der Stadt.

wajos Hauptstadt hatte 13 Einwohner: Unruhe ist sehr wahrscheinlich.

**Maßnahmen (in jedem Spiel):** **(Claude)**
1. Unruhe erst ab 10 Einwohnern und einem Überhang von 8, Dauer 1 Runde statt 3.
2. Kriminalität erst ab 12 Einwohnern.
3. Unruhe wegen fehlender Verteidiger erst ab 8 Einwohnern.
4. Das Lagebild zeigt jede Kolonie in Unruhe mit Grund und Abhilfe („Town1: Unruhe, Unzufriedenheit 9 gegen Zufriedenheit 3 – Kirche, Taverne, Bier“).

## F. Streifenkarte (0.9)

**Befund:** Bei „Groß“ ist das Kolonistenland 22 Felder breit, das Land der Ureinwohner 18. Die Dörfer liegen tief im Westen. Am Hauptstadt-Platz wird höchstens ein Fisch gesetzt, und nur im ersten Ring.

**Maßnahmen:**
1. **Mindestens 2 Fische** im Stadtradius (2 Felder) des Hauptstadt-Platzes, auf Küstenfeldern, damit ein Fischer sie ohne Boot bearbeiten kann. Für die zwei anderen Plätze mindestens 1 Fisch.
2. **Kleinere Streifen:** Kolonistenland 10 bis 14 Felder breit, Land der Ureinwohner 8 bis 12. Neue Größen (Höhe, Kolonisten, Ureinwohner): Klein (16, 10, 8), Mittel (20, 12, 10), Groß (24, 14, 12). „Riesig“ entfällt. **(Claude)**
3. **Erstes Dorf nah:** Das nächste Dorf liegt höchstens 6 Felder von einem der drei Plätze entfernt. *Gebaut in 0.23: genau 6 Felder in jedem Streifen.*
4. Standard ist „Mittel“, die Fairness (alle Streifen gleich) bleibt.
5. Prüfen: Testlauf mit 200 Karten wie bisher (alle Streifen gleich), dazu Zählung der Fische und der Entfernung zum ersten Dorf.

---

## G. Neue Wirtschaft (0.10)

### G1. Waren

Heute 63 Waren. Künftig **24 Waren**: die 16 aus dem Original-Colonization, dazu Bier und Brot aus Nahrung, Kanonen, zwei zweite Verarbeitungsstufen (Möbel, Festkleidung) und drei **Kombinationswaren**, die zwei Fertigwaren verbinden, wie die Polster- und Lederketten in BTP. **Keine Rohware kommt hinzu.** **(Claude, auf Grundlage von wajos Rahmen)**

| Ware | Herkunft | Verarbeitet zu | Gebäude | Wofür |
| --- | --- | --- | --- | --- |
| Nahrung | Bauer, Fischer | Bier, Brot | Brauerei, Bäckerei | Wachstum |
| Bier | Brauer (aus Nahrung) | – | Brauerei | Zufriedenheit, Verkauf |
| Brot (Backwaren) | Bäcker (aus Nahrung) | – | Bäckerei | Zufriedenheit, Verkauf |
| Holz | Holzfäller | Hämmer, Möbel | Zimmerei, Tischlerei | **Bauen** |
| Möbel | Tischler (aus Holz) | – | Tischlerei | Verkauf, Binnenmarkt |
| Erz | Bergmann | Werkzeug | Schmiede | – |
| Werkzeug | Schmied | Musketen, Kanonen | Waffenkammer | **Bauen**, Pioniere |
| Musketen | Büchsenmacher (aus Werkzeug) | – | Waffenkammer | Soldaten |
| Kanonen | Kanonengießer (aus Werkzeug) | – | Waffenkammer | Artillerie |
| Pferde | Pferdezüchter | – | Stall | Dragoner, Späher |
| Silber | Silberschürfer | – | – | Verkauf |
| Zucker | Zuckerpflanzer | Rum | Brennerei | Verkauf |
| Rum | Brenner | – | Brennerei | Verkauf |
| Tabak | Tabakpflanzer | Zigarren | Tabakladen | Verkauf |
| Zigarren | Tabakhändler | – | Tabakladen | Verkauf |
| Baumwolle | Baumwollpflanzer | Stoff | Weberei | Verkauf |
| Stoff | Weber | Festkleidung | Weberei, Schneiderei | Verkauf |
| Festkleidung | Schneider (aus Stoff) | – | Schneiderei | Verkauf, Binnenmarkt |
| Felle | Jäger, Robbenjäger | Mäntel | Kürschnerei | Verkauf |
| Mäntel | Kürschner | – | Kürschnerei | Verkauf |
| Handelswaren | nur Kauf in Europa | – | – | Handel mit Ureinwohnern |
| **Gepolsterte Möbel** | Polsterer: Möbel + Stoff | – | Polsterei | teurer Verkauf |
| **Silberwaren** | Silberschmied: Silber + Werkzeug | – | Silberschmiede | teurer Verkauf |
| **Gefütterte Mäntel** | Polsterer: Mäntel + Stoff | – | Polsterei | teurer Verkauf |

Dazu wie bisher die Werte, die keine Waren sind: Hämmer, Glocken, Kreuze, Bildung, Kultur, Gesundheit, Zufriedenheit, Recht.

**Warum so:** Jede Rohware hat genau eine Verarbeitung, zwei davon eine zweite Stufe (Holz → Möbel, Stoff → Festkleidung). Die drei Kombinationswaren lohnen sich, wenn zwei Kolonien zusammenarbeiten: Die eine webt Stoff, die andere macht Möbel oder Mäntel, eine dritte polstert. Das passt zum Koop. Nahrung hat mit Bier und Brot einen Grund zum Überschuss. Wer neu ist, verkauft Rohwaren; wer optimiert, baut Ketten.

**Technik:** Die Liste der Waren ist in der DLL fest eingebaut; Waren werden deshalb nicht gelöscht, sondern **stillgelegt** (siehe G7).
- **Silber** ist die heutige Ware „Gold“ (`YIELD_GOLD`), umbenannt. Die Bodenschätze Gold werden zu Silber. **(Claude)**
- **Kombinationswaren** nutzen vorhandene Waren aus BTP: Gepolsterte Möbel (`YIELD_PADDED_FURNITURE`, heute aus Edelholz und Daunen), Gefütterte Mäntel (`YIELD_PADDED_LEATHER_COATS`, heute Gepolsterte Ledermäntel aus Häuten und Daunen), Silberwaren (`YIELD_LUXURY_GOODS`, heute von niemandem hergestellt). Die Gebäude sind die heutige Polsterei und das heutige Gewürzhandelshaus (umbenannt). **(Claude)**
- **Handelswaren** ist die heutige Ware „Haushaltswaren“ (`YIELD_HOUSEHOLD_GOODS`), umbenannt. Nur in Europa zu kaufen, Ureinwohner wollen sie. **(Claude)**
- **Musketen und Kanonen** werden künftig aus Werkzeug hergestellt (heute aus Erz und Kohle), wie im Original.
- **Bier und Brot** werden aus Nahrung gebraut und gebacken (heute aus Gerste, Brot auch aus Nahrung und Salz). Gerste fällt weg.

**Wegfallend (39 Waren):** Gerste, Edelholz, Steine, Lehm, Hanf, Kohle, Edelsteine, Hühner, Schafe, Rinder, Segeltuch, Schwarzpulver, Kaffeebohnen, Indigo, Wolle, Häute, Daunen, Edelpelz, Rohsalz, Pfeffer, Trauben, Oliven, Walspeck, Kokablätter, Ahornsirup, Alltagskleidung, Kaffee, Käse, Gefärbter Stoff, Gefärbtes Wolltuch, Wolltuch, Leder, Edelmäntel, Salz, Gewürze, Wein, Olivenöl, Walöl, Feldarbeiter-Werkzeug.

### G2. Bauen: nur Hämmer und Werkzeug

- **Gebäude:** Heute kosten fast alle Ausbaustufen auch Steine und Lehm, Palast und Kathedrale auch Gold. Künftig nur Hämmer und Werkzeug. Umrechnung: Steine und Lehm werden zur Hälfte zu Hämmern (20 Steine + 20 Lehm → +20 Hämmer), Gold zu Werkzeug. **(Claude)**
- **Einheiten und Schiffe:** heute auch Holz, Segeltuch, Kanonen, Schwarzpulver, Musketen, Rinder. Künftig nur Hämmer und Werkzeug (Schiffe: Segeltuch, Holz, Kanonen, Schwarzpulver, Musketen werden zu Hämmern und Werkzeug umgerechnet).
- **Hämmer** stellt die Zimmerei aus Holz her, wie bisher.

### G3. Berufe

Heute 101. Künftig etwa 40.

| Art | Berufe |
| --- | --- |
| Stadtfelder (11) | Bauer, Fischer, Holzfäller, Bergmann, Silberschürfer, Zuckerpflanzer, Tabakpflanzer, Baumwollpflanzer, Jäger, Robbenjäger, Pferdezüchter |
| Gebäude (14) | Zimmermann, Tischler, Schmied, Büchsenmacher, Kanonengießer, Brauer, Bäcker, Brenner, Tabakhändler, Weber, Schneider, Kürschner, Polsterer, Silberschmied |
| Stadt (bleiben wie heute) | Staatsmann, Prediger, Lehrer, Schüler, Heiler, Richter, Unterhalter |
| Außerhalb | Kolonist, Siedler, Pionier, Späher, Missionar, Händler, Soldat, Dragoner, Artillerie, Seemann-Berufe, Ureinwohner-Berufe |

- **Wegfallend:** alle Erzeuger und Verarbeiter der wegfallenden Waren (Steinbrecher, Lehmstecher, Kohlenbauer, Edelsteinsucher, Perlentaucher, Indigo-, Hanf-, Oliven-, Kaffee-, Pfeffer-, Koka-, Ahornsirup-Sammler, Traubenleser, Salzbergmann, Salzsieder, Schäfer, Hühnerzüchter, Rinderzüchter, Fallensteller, Edelholzfäller, Gerste-Bauer, Gerber, Färber, Winzer, Ölmüller, Röster, Gewürzhändler, Metzger, Melker, Segelmacher, Walölkocher, Feuerwerker) und die Prostituierte. **(Claude)**
- **Nationale Experten** (Jarnsmed, Timmerman, Dansk Fisker, Sibirischer Holzfäller, Escavador, Französischer Kürschner, Kolonialer Brenner, Russischer Priester) entfallen; die Nationen bekommen den allgemeinen Experten.

### G4. Experten kaufen: Europa und Afrika

**Afrika** verkauft alle Experten, die Stadtfelder bearbeiten:

| Experte | Afrika | Europa | Heute |
| --- | --- | --- | --- |
| Bauer | 600 | 800 | nur Europa |
| Fischer | 600 | 800 | nur Europa |
| Holzfäller | 600 | 800 | nur Europa |
| Bergmann | 800 | – | Europa 800 |
| Silberschürfer | 1000 | – | Europa 900 |
| Zucker-, Tabak-, Baumwollpflanzer | 1000 | – | Europa 1200, teils Afrika/Port Royal 1500 |
| Jäger, Robbenjäger | 800 | – | Europa |
| Pferdezüchter | 1000 | – | Europa 1200 |

**(Claude, Preise)**

- Europa verkauft weiter: Kolonist, Schuldknecht, Handwerker der verbleibenden Gebäude, Staatsmann, Prediger, Pionier, Siedler-Experte, Soldaten, Artillerie, Arzt, Richter, Unterhalter.
- Die Feld-Experten außer Bauer, Fischer und Holzfäller kommen nicht mehr als Einwanderer nach Europa (Gewicht 0), sonst wäre der Kauf in Afrika nur ein Umweg.
- Port Royal und Afrika behalten ihre übrigen Angebote (Mestizen, Mulatten, Freibeuter usw.).
- `PLAN.md` sah vor, diese Experten in Europa zu verkaufen. Das ist durch die Afrika-Regel ersetzt.

### G5. Schiffe

| Schiff | Laderaum | Kauf | Bau (Hämmer / Werkzeug) | Zweck |
| --- | --- | --- | --- | --- |
| Karavelle | 2 | Europa, Afrika | 100 / 40 | Anfang |
| Caravela Redonda | 3 | Europa | 140 / 50 | Startschiff „Fairer Start“ |
| Handelsschiff | 4 | Europa | 160 / 60 | Handel |
| Galeone | 6 | Europa | 240 / 100 | Handel, Schätze |
| Freibeuter | 2 | Europa | 160 / 80 | Kaperfahrt, Port Royal |
| Fregatte | 2 | Europa | 240 / 120 | Kriegsschiff |
| Sklavenbark | 5 | Afrika | – (seit 0.22 auch in den Dateien gesperrt) | Port Royal (bleibt, weil Afrika bleibt) |
| Piratenschiffe, Schmugglerschiff | | Port Royal | – | bleiben |

**(Claude, Kosten)**

- **Wegfallend** (nicht mehr kaufbar oder baubar): kleines und großes Küstenschiff, Fleute, Karacke, Brigantine, Westindienfahrer, Schaluppe, Schoner, Korvette, Marinebrigg, Linienschiff, Koloniales Kriegsschiff, **Fischerboot, Walfangboot**.
- Die Einheiten bleiben in den Dateien, weil DLL und Ereignisse sie mit Namen kennen. Sie sind nur nicht mehr zu bekommen. Mit „Fairer Start“ beginnt jede Kolonialnation mit der Caravela Redonda (`CvPlayer.cpp`); ohne die Option gelten die Startschiffe der Nationen, wobei Fleute und Karacke durch die Karavelle ersetzt sind.
- Fischer arbeiten Küstenfelder direkt von der Stadt aus, ohne Boot.
- Die Schiffe des Königs bleiben unverändert.

### G6. Gebäude

Wegfallend (nicht mehr baubar), weil ihre Waren wegfallen:
- Färberei, Gerberei, Weingut, Walölsiederei, Feuerwerker, Ölmühle, Rösterei, Metzgerei.

Bleiben, mit Kosten nur in Hämmern und Werkzeug:
- Rathaus-Reihe, Zimmerei-Reihe, Schmiede-Reihe, Waffenkammer-Reihe, Brauerei, Bäckerei, Brennerei, Tabakladen, Weberei, Schneiderei, Tischlerei, Kürschnerei, Polsterei, Silberschmiede, Hafen-Reihe, Lager-Reihe mit Zollhaus, Schule-Reihe, Kirche-Reihe, Befestigung-Reihe, Druckerei-Reihe, Stall-Reihe, Markt-Reihe, Taverne, Arzt, Gericht, Gefängnis, Brunnen, Friedhof, Kornkammer, Mühlen.

Fehler in den Dateien, die dabei behoben werden:
- Zitadelle und Große Bastion haben zweimal Steine als Kosten.
- Die Kornkammer verweist auf `BUILDING_TOWNHALL` statt `BUILDINGCLASS_TOWNHALL`.

### G7. Stilllegen: Prüfliste je wegfallender Ware

Für jede der 39 Waren muss alles Folgende zutreffen. Ein Prüfskript (`casual-tools/economy_check.py`) prüft das automatisch und läuft vor jeder Version.

| Nr. | Wo | Prüfung |
| --- | --- | --- |
| 1 | Gelände, Geländemerkmale, Flüsse, Bodenschätze, Modernisierungen | erzeugt die Ware nicht (`Yields`, `YieldChanges`, `RiverYieldIncreases`) |
| 2 | Berufe | kein verfügbarer Beruf erzeugt oder verbraucht sie |
| 3 | Gebäude | keine Kosten, kein Lager, keine Ertragsänderung |
| 4 | Einheiten | keine Baukosten, keine Ausrüstung |
| 5 | Europa, Afrika, Port Royal | alle Kauf- und Verkaufspreise 0 (damit unhandelbar) |
| 6 | Ureinwohner | `iNativeBuyPrice` und `iNativeSellPrice` = -1; kein Dorf erzeugt sie |
| 7 | Binnenmarkt | keine Einheit fragt sie nach (`YieldDemands`) |
| 8 | Ereignisse und Aufträge der Krone | kein Ereignis verlangt oder schenkt sie |
| 9 | Eigenschaften, Zivics, Schwerpunkte | keine Boni |
| 10 | Bildschirme (Python) | Europa, Afrika, Port Royal, Kolonie, Berater zeigen sie nicht |
| 11 | Handel zwischen Spielern | nicht anbietbar |
| 12 | Waldrodung | bringt nur noch Holz (heute teils Steine) |

Für 10 und 11 und für die Preiskopplungen der DLL (Rohware zieht Preis der Fertigware mit) braucht es Python- und C++-Änderungen. Das Gerüst: eine Funktion „Ware ist im Spiel“ in der DLL, die alle diese Stellen abfragen.

### G8. Befehle

**Erledigt in 0.10:** In der Befehlsleiste stehen nur noch „Gehe zu“ und „Straße bauen bis“. „Gehe zu (alle dieses Typs)“, „Gehe zu (alle)“, „Landstraße bauen bis“ und „Pflasterstraße bauen bis“ sind ausgeblendet, die Tastenkürzel gehen weiter. Pionier-Aufträge ohne Nutzen (Steinbruch, Lehmgrube, Saline, Weinberg, Sammelstelle, Pflanzerlager, Wüste bewässern, 9× Aufforsten) sind gesperrt.

- „Gehe zu“: heute mehrere Varianten (Weg über Straße, über Landstraße, gefährliche und direkte Wege). Künftig ein Befehl „Gehe zu“; die Varianten verschwinden aus der Befehlsleiste.
- Segelziele Europa, Afrika und Port Royal bleiben (Entscheidung vom 14.12.).

### G9. Namen Deutsch und Englisch

**Erledigt in 0.10:** Tabelle in `NAMEN.md`, 25 Namen korrigiert (`casual-tools/names_apply.py`). „Truppentransporter“ heißt jetzt „Conestoga-Wagen“, weil „Planwagen“ schon vergeben ist.

Nach dem Umbau werden alle verbleibenden Namen von Waren, Berufen, Einheiten, Gebäuden und Schiffen in einer Tabelle Deutsch/Englisch geprüft (`docs/casual/NAMEN.md`). Bereits gefundene Fehler:

| Englisch | Deutsch heute | Neu |
| --- | --- | --- |
| Colonist (Beruf) | Siedler | Kolonist |
| Conestoga | Truppentransporter | Planwagen |
| Merchantman | Westindienfahrer | Handelsschiff |
| Cowboy / Rancher | Züchter (Rinder) / Züchter (Pferde) | entfällt / Pferdezüchter |
| Coat Maker (Fur) | Pelzhändler | Kürschner |
| Salt Panner | NEED_TRANSLATION | entfällt |
| Schooner | Schooner | entfällt |
| Native | Indianer | Ureinwohner |
| French Furrier | Französischer Furrier | entfällt |
| Royal Frigates | KöniglicheFregatten | Königliche Fregatten |
| Alligator | (leer) | entfällt (Tiere) |
| Great Warrior | Großer Krieger | prüfen |
| Renowned Medic | Ausgebildeter Arzt | Angesehener Arzt |
| Steinbrecher / Steinbrucharbeiter | | entfällt |

„Zimmermeister“ für „Master Carpenter“ ist richtiges Deutsch; falls ein anderer Name gemeint war, bitte melden.

---

## J. Noch komplexer als das Grundspiel

Übersicht und Vorschläge in `KOMPLEXITAET.md` (Stadtwerte Gesundheit/Zufriedenheit/Verbrechen, 4. und 5. Ausbaustufen, Flucht und Aufstand, sechs Landtransporte, Nachfrage-Ereignisse). **Freigegeben am 15.12. und umgesetzt in 0.10** (Abschnitt „Umsetzung“ dort).

## J. Noch komplexer als das Grundspiel

Übersicht und Vorschläge in `KOMPLEXITAET.md` (Stadtwerte Gesundheit/Zufriedenheit/Verbrechen, 4. und 5. Ausbaustufen, Flucht und Aufstand, sechs Landtransporte, Nachfrage-Ereignisse). **Freigegeben am 15.12. und umgesetzt in 0.10** (Abschnitt „Umsetzung“ dort).

## H. Was bleibt wie es ist

- Fairer Start, getrennte Märkte, Aufgedeckte Karte, Lagebild, Siedlungsplan, Geschwindigkeiten S/M/L, Auswandererschiff, Updater.
- Unabhängigkeit und Königsarmee (eigener Plan in `ROADMAP-1.0.md`).

## I. Risiken

| Risiko | Umgang |
| --- | --- |
| Die KI rechnet mit Waren, die es nicht mehr gibt (Steine, Kanonen aus Kohle) | KI-Teile der DLL anpassen, die die Prüfliste trifft; KI-Kolonien gibt es bei euch kaum (nur Ureinwohner und König) |
| Ereignisse verlangen weggefallene Waren | Ereignisse mit solchen Waren abschalten (Prüfliste Nr. 8) |
| Spielstände von 0.9 laufen mit 0.10 nicht | in den Versionshinweisen sagen; Partie mit 0.10 neu beginnen |
| Synchronisation nicht gefunden | 0.10 wartet nicht darauf; Testpartien mit Speichern alle 30 Minuten |
