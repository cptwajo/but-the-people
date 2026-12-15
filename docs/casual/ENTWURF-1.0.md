# Entwurf Version 1.0 (LAN am 21./22.12.2026)

Stand 15.12.2026. Grundlage: Gespräch mit wajo am 15.12., Code-Recherche (KI-Stadtgründung, Stadtführung, Pioniere, Transport) und Community-Guides. Dateiangaben beziehen sich auf `Project Files/DLLSources`.

## 1. Absicht

Ein Colonization, das sich „rund“ anfühlt: Casual, aber vielschichtiger als das Grundspiel. Der Spieler trifft die großen Entscheidungen (wo siedeln, welche Stadt macht was, wann Unabhängigkeit), das Spiel erledigt die Fleißarbeit nach nachvollziehbaren Regeln. Vier Spieler im Koop gegen den König, einer davon kompletter Neuling.

**Größter Hebel:** ein gemeinsames Regelwerk („Gewinnmodell“), das (a) die Stadtplätze vorschlägt, (b) im Lagebild Entscheidungen durch das ganze Spiel begründet und (c) die Automatik steuert. Ein Regelwerk, drei Anwendungen – so widersprechen sich Vorschlag und Automatik nie.

## 2. Ziele, Nicht-Ziele, Anti-Ziele

**Ziele**
1. Stadtplätze, die zusammen eine Wirtschaft ergeben und nach Gewinn über alle Felder des Gebiets gewählt sind.
2. Städte lassen sich komplett automatisieren: Bürger, Bauliste, Abtransport, Nachschub – einzeln oder als Paket. Plan einmal bestätigen, dann läuft die Stadt, bis sich die Lage ändert.
3. Automatische Pioniere, die Sonderfelder zuerst erschließen, einen Mindestwald je Stadt erhalten und aufforsten.
4. Lagebild führt den Neuling durch die ersten 20 Züge (ein nächster Schritt + Checkliste) und begründet danach laufend die nächste sinnvolle Entscheidung.
5. Mehrspieler bleibt synchron.

**Nicht-Ziele für 1.0**
- Keine Änderung am Verhalten der Computergegner, Ureinwohner und des Königs.
- Keine neuen Waren, Gebäude oder Einheiten.
- Kein Umbau des Kolonie-Bildschirms.
- Kein automatischer Einkauf in Europa (nur Verkauf). Kann nach der LAN kommen.

**Anti-Ziele** (wäre ein Fehlschlag, auch wenn es technisch läuft)
- Automatik, die überrascht: Wald kahl, Bürger verhungern, Wagen fahren 25 Züge quer über die Karte.
- Bestätigen in jeder Runde (Mikromanagement durch die Hintertür).
- Synchronisationsfehler auf der LAN.

## 3. Was heute ist (Befund)

| Bereich | Befund | Quelle |
| --- | --- | --- |
| Stadtplätze der KI | Bewertet jeden Platz einzeln nach Natur-Ertrag × Preis, ohne Experten, Modernisierung oder Verarbeitung; kennt keine Ergänzung zwischen Plätzen; zieht stark zur ersten Stadt | `CvPlayerAI::AI_foundValue` (CvPlayerAI.cpp:1459) |
| Siedlungsplan heute | Hauptstadt = bester Küstenplatz nahe Start; 2 Nebenplätze in 5–7 Feldern, einer nach Holz+Erz, einer nach Nahrung; Wertung nur 3×3 Felder, keine Handelswaren-Kette. Wird je Rechner für die Anzeige berechnet, nicht gespeichert | CvGame.cpp:1509–1994 |
| Bürger-Automatik | Wertet jeden Beruf nach Ertrag × Preis. Schwächen: Nahrung zählt wie jede Ware (Verhungern möglich); 1 Erz im Lager reicht, damit der Schmied als voll produktiv gilt; **die Schwerpunkt-Knöpfe wirken nicht**; Experten werden nur indirekt richtig gesetzt | `AI_citizenProfessionValue` (CvCityAI.cpp:3858), `AI_estimateYieldValue` (:4425) |
| Bauliste-Automatik | Feste Reihenfolge, baut für Menschen ungefragt Wagen und Küstenschiffe; Werkzeugkosten kaum beachtet. **Fehler:** Schalter mit Alt+Shift+Strg leert die Bauliste nur auf dem eigenen Rechner → Synchronisationsfehler | `AI_chooseProduction` (CvCityAI.cpp:440), `setProductionAutomated` (CvCity.cpp:3948) |
| Pionier-Automatik | Rodet fast nie (Rodungswert wird meist auf 0 gesetzt, Sonderfelder unter Wald sind für Automatik gesperrt); Option „Wälder stehen lassen“ wirkt nur bei Forts; Aufforsten kennt die Bewertung nicht; die Preisgewichte menschlicher Spieler stammen vom Spielstart | `AI_bestPlotBuild` (CvCityAI.cpp:5346), `CvUnit::canBuild` (CvUnit.cpp:7918) |
| Transport-Automatik | Fährt für Menschen nur, was der Spieler vorher je Stadt als Ein-/Ausfuhr markiert hat; ohne Markierung passiert nichts. Schiffe verkaufen in Europa nicht selbst (seit 0.23 mit Route Kolonie → Europa doch). Community-Kritik: holt Ware von weit her, Mini-Ladungen | `CvSelectionGroupAI::AI_tradeRoutes` (CvSelectionGroupAI.cpp:909), CvUnitAI.cpp:418 |
| Schwerpunkt-Liste | Rund 80 Einträge für Waren, die es nicht mehr gibt | `CIV4EmphasizeInfo.xml` |

## 4. Wege (Approaches)

| Weg | Idee | Abwägung |
| --- | --- | --- |
| **1 – gewählt** | Auf vorhandenen, synchronisierten Schaltern aufbauen (Bürger automatisch, Bauliste automatisch, Ein-/Ausfuhr, automatische Wagen) und die Regeln dahinter verbessern | Wenig neue Angriffsfläche für Synchronisationsfehler, in einer Woche machbar; an die alte Struktur gebunden |
| 2 | Neuer Statthalter in der DLL, ersetzt die alte Automatik | Sauberste Lösung, aber viel neue Spiellogik bei nur zwei Testabenden |
| 3 | Nur Vorschläge im Lagebild, keine neue Automatik | Kein Risiko, verfehlt aber den Hauptwunsch |

wajo hat am 15.12. Weg 1 gewählt.

## 5. Das Gewinnmodell (gemeinsames Regelwerk)

Eine neue Datei `CasualEconomy.cpp/.h` mit reinen Rechenfunktionen (lesen nur Spielzustand, ändern nichts, kein Zufall).

**5.1 Wert eines Feldes.** Für jede Rohware: Ertrag mit Experte und bester erlaubter Modernisierung (`CvPlot::calculatePotentialYield`, Schleife über die erlaubten Modernisierungen). Wert in Gold = Ertrag × Wert der Ware.

**5.2 Wert einer Ware.** Feste Tabelle aus der Mitte der Preisspanne je Ware in den Spieldateien (`iBuyLowInit`/`iBuyHighInit`), nicht die laufenden oder die je Spieler ausgewürfelten Startpreise – so bleibt die Bewertung stabil und auf allen Rechnern gleich. Rohwaren mit Verarbeitung bekommen den Preis der Fertigware abzüglich eines Abschlags für den Arbeiter im Gebäude:
- Tabak → Zigarren, Zucker → Rum, Baumwolle → Stoff (→ Festkleidung), Felle → Mäntel, Erz → Werkzeug (→ Musketen), Holz → Hämmer und Möbel, Silber → Silberwaren (mit Werkzeug).
- Nahrung hat keinen Verkaufswert, sondern einen Wachstumswert: Jede 2 Nahrung tragen einen weiteren Bürger; ihr Wert ist der Durchschnittsgewinn eines Bürgers.
- Kombinationswaren zählen als Aufschlag, wenn beide Vorprodukte im Plan eines Spielers vorkommen.

**Preisabstände (wajo, 15.12.: „Silberschmiede wieder rein“).** Jede Verarbeitungsstufe muss sich lohnen: Die Fertigware bringt mindestens das 1,5-Fache, besser etwa das Doppelte der Vorprodukte, die eine Einheit verbraucht (1 Einheit je Vorprodukt, Silberwaren also 1 Silber + 1 Werkzeug). Gerechnet mit der Mitte der Startpreise (`iBuyLowInit`/`iBuyHighInit`) in Europa, Afrika und Port Royal; `economy_check.py` meldet jede Stufe unter +50 %. Bisher war Silber roh dreimal so viel wert wie Silberwaren, und die Polsterwaren brachten weniger als ihre zwei Vorprodukte – niemand verarbeitete sie. Geändert (`economy_apply.py`, `price_gaps`), Europa, Mitte der Startpreise:

| Ware | vorher | nachher | Stufe | Abstand vorher → nachher |
| --- | --- | --- | --- | --- |
| Silber | 39,5 (Spanne 10–40) | 12 (6–13) | – | – |
| Silberwaren | 16 (15–17) | 37 (18–38) | Silber + Werkzeug (12 + 6,5) | −65 % → +100 % |
| Gepolsterte Möbel | 15 (9–16) | 38 (19–39) | Möbel + Stoff (10 + 10) | −25 % → +90 % |
| Gefütterte Mäntel | 17 (8–18) | 38 (19–39) | Mäntel + Stoff (10 + 10) | −15 % → +90 % |
| Musketen | 11 (6–12) | 12,5 (6–13) | Werkzeug (6,5) | +69 % → +92 % |

Afrika und Port Royal wurden für dieselben Waren gleichsinnig gesetzt (Silber 11,5/12,5; Silberwaren 39; Polstermöbel 37/38; Mäntel 36); die Ureinwohner verkaufen Silber für 6 statt 20. Unverändert, weil schon über +100 %: Erz → Werkzeug (+117 %), Werkzeug → Kanonen (+131 %), Tabak/Zucker/Baumwolle/Felle → Zigarren/Rum/Stoff/Mäntel (je +122 %), Stoff → Festkleidung (+195 %), Holz → Möbel (+567 %), Nahrung → Bier/Backwaren (+467/+600 %). Pferde und Handelswaren haben keine Kette. Werkzeug bleibt bei 6,5, damit Kaufen billig bleibt.

**5.3 Wert eines Stadtplatzes.** Die Stadt besetzt ihre besten Felder im Radius 2, solange die Nahrung reicht (2 je Bürger), bis zur Zielgröße (Hauptstadt 16, Nebenstadt 10). Platzwert = Summe der Feldwerte dieser Besetzung. Harte Bedingungen: gründbar (`canFound`), mindestens 1 Waldfeld, Stadtfeld nicht auf einem Bodenschatz; Hauptstadt zusätzlich Küste mit Hochseezugang und ≥ 2 Meeresnahrung.

**5.4 Rolle eines Platzes.** Ergibt sich aus der Besetzung: die Ware mit dem größten Gewinnanteil. Vier Rollen:

| Rolle | Kennzeichen | Bauliste (Reihenfolge) |
| --- | --- | --- |
| **Hafenstadt** (Hauptstadt) | Küste, Fisch, Nahrung; kann riesig werden | Zimmerei, Landungssteg, Lager, Hafen, Rathaus-Stufen, Schule, Kirche, Trockendock, Verarbeiter der eingehenden Waren, Druckerei |
| **Waldstadt** | ≥ 10 Waldfelder, gern Erz | Zimmerei, Sägewerk, Schmiede, Lager, Tischlerei, Waffenkammer, Wagnerei |
| **Pflanzerstadt** | Tabak, Zucker oder Baumwolle, gern Erz | Zimmerei, Lager, Verarbeiter der Hauptware (Haus → Laden → Fabrik), Markt |
| **Jäger-/Bergstadt** | Felle, Silber oder viel Erz | Zimmerei, Lager, Kürschnerei bzw. Schmiede/Silberschmiede |

**5.5 Plan je Spieler.** Gebiet = alle Landfelder der eigenen Landmasse im Umkreis von 12 Feldern um den Startplatz, auf der Streifenkarte der eigene Streifen. Auswahl von 3 Plätzen (Hauptstadt + 2), danach optional ein 4. und 5.:
1. Hauptstadt = Platz mit dem höchsten Hafenstadt-Wert.
2. Jeder weitere Platz = der mit dem größten **Zugewinn** für den Gesamtplan. Zugewinn = eigener Platzwert, wobei eine Ware, die der Plan schon reichlich hat, nur noch zur Hälfte zählt, und eine Rolle, die noch fehlt (zuerst Waldstadt, dann Pflanzer- oder Bergstadt), einen Aufschlag bekommt.
3. Abstand: keine gemeinsamen Arbeitsfelder (≥ 5 Felder Abstand bei Radius 2), höchstens 8 Felder von der Hauptstadt oder Küste (Transport), Plätze anderer Spieler sind tabu.
Gleichstand entscheidet der Feldindex. Kein Zufall.

**5.7 Grundsatz 90 % (wajo, 15.12.).** Kein Bedarf wird zu 100 % gedeckt, wenn die letzten Prozente etwas Wertvolleres blockieren: Eine Deckung von etwa 90 % gilt überall als erfüllt (Pareto: mit wenig Aufwand das meiste erreichen). **Einzige Ausnahme ist Nahrung** – sie wird immer voll gedeckt. Das gilt für:
- Mindestwald (5 statt 6 Felder),
- Eingangswaren der Verarbeiter (ein Gebäude gilt als versorgt, wenn 90 % des Bedarfs aus Vorrat und Zulauf kommen; die Automatik zieht dafür keinen Bürger von einer wertvolleren Ware ab),
- Nachschub- und Lagerschwellen (aufgefüllt wird bis 90 % des Solls),
- Bauliste (ein Gebäude wird begonnen, wenn 90 % des Werkzeugs da oder im Zulauf sind),
- die Bewertung der Stadtplätze (ein Platz, der eine Rolle zu 90 % erfüllt, gilt als gleichwertig; dann entscheidet der Gewinn).

**5.6 Wo gerechnet wird.** Der Plan ist reine Anzeige und wird wie bisher je Rechner berechnet (kein Spielzustand, kein Speichern nötig). Die Rolle einer **bestehenden** Stadt dagegen ist Spielzustand: Sie wird beim Bestätigen des Plans über einen vorhandenen, synchronisierten Auftrag gesetzt (siehe 6.1).

## 6. Automatik

### 6.1 Plan bestätigen (Lagebild)

Je Stadt zeigt das Lagebild eine Karte:

```
Neu-Amsterdam (Größe 6) – Vorschlag: Pflanzerstadt (Tabak → Zigarren)
  [x] Bürger verteilen      [x] Bauliste      [x] Überschuss abholen   [ ] Nachschub
  Fehlt: 1 Planwagen für den Abtransport → in Neu-Amsterdam bauen (80 Hämmer, 20 Werkzeug)
  Nächste Bauten: Lager, Haus des Tabakhändlers, Tabakladen
  [ Plan bestätigen ]   [ Rolle ändern ▾ ]   [ alle Städte bestätigen ]
```

- Bestätigen sendet nur vorhandene Aufträge (`CyMessageControl().sendDoTask`): Rolle (`TASK_SET_EMPHASIZE` mit einem der vier neuen Rollen-Schwerpunkte), Bürger automatisch (`TASK_SET_ALL_CITIZENS_AUTOMATED`), Bauliste automatisch (`TASK_SET_AUTOMATED_PRODUCTION`), Ein-/Ausfuhr und Schwellen (`TASK_YIELD_TRADEROUTE`).
- Die vier Rollen sind einzelne Schalter; beim Bestätigen werden die drei anderen ausgeschaltet. Im Kolonie-Bildschirm sind sie nicht sichtbar; „alle Schwerpunkte löschen“ dort setzt auch die Rolle zurück (dann kommt ein neuer Vorschlag).
- Die Rolle ist damit gespeichert und auf allen Rechnern gleich. **Ohne bestätigte Rolle verhält sich eine Stadt exakt wie bisher** – das ist zugleich der Notschalter für die LAN.
- Neuer Vorschlag erscheint nur bei einem Anlass: neues Gebäude der Rolle möglich, Lager einer Ware über 80 %, Nahrung negativ, Feind in Sicht, Voraussetzung weggefallen (Wagen verloren). Sonst bleibt die Karte grün („läuft“).
- Fehlt eine Voraussetzung, steht sie mit dem Weg dorthin auf der Karte; der betroffene Baustein bleibt aus, die übrigen laufen.

### 6.2 Bürger (nur Städte mit Rolle)

Eingriff in `AI_citizenProfessionValue` / `AI_estimateYieldValue`:
1. **Nahrung zuerst:** Keine Besetzung mit negativer Nahrung, solange eine mit ≥ 0 möglich ist. Bis zur Zielgröße wird ein Überschuss von +2 angestrebt. Umsetzung in `AI_assignWorkingPlots` als Nachlauf: Ist die Nahrung nach der Verteilung negativ, wird der Bürger mit dem geringsten Wert auf das beste freie Nahrungsfeld gesetzt, bis sie ≥ 0 ist oder kein Feld mehr frei ist.
2. **Experten an ihren Platz:** Ein Experte in seinem Beruf bekommt einen festen Vorrang vor jedem Nicht-Experten an derselben Stelle.
3. **Rolle:** Waren der Rolle zählen 1,5-fach, Waren mit vollem Lager (> 90 %) 0,5-fach.
4. **Eingangswaren ehrlich rechnen:** Ein Verarbeiter zählt nur so viel, wie Vorrat + laufende Erzeugung hergeben (behebt den „1 Erz“-Fehler).
5. **Grundversorgung:** mindestens 1 Zimmermann, solange gebaut wird und Holz da ist; 1 Staatsmann ab Größe 6.
6. Von Hand gesetzte Bürger bleiben gesperrt wie bisher und werden nicht angefasst.

### 6.3 Bauliste (nur Städte mit Rolle und Schalter „Bauliste“)

Am Anfang von `AI_chooseProduction`: die Bauliste der Rolle (5.4) der Reihe nach; gebaut wird das erste Gebäude, das möglich ist und dessen Werkzeugbedarf im Lager oder im Zulauf ist. Danach die allgemeinen Gebäude nach Größe (Rathaus-Stufe, Lager-Stufe, ab Größe 8 Arzt, Taverne, Brunnen). Wagen oder Schiff nur, wenn der Transport-Baustein einen als fehlend meldet. Keine Einheiten sonst. Der Synchronisationsfehler in `setProductionAutomated` wird behoben (Leeren der Bauliste auf allen Rechnern).

### 6.4 Abtransport und Nachschub

- Beim Bestätigen setzt das Lagebild je Stadt Ausfuhr für Überschuss (alles über Eigenbedarf + 50) und Einfuhr für fehlende Eingangswaren der Rolle (Schwelle 50, Deckel 100) sowie Werkzeug für die Bauliste. Die Nabe entsteht durch Ausfuhr in der Nebenstadt und Einfuhr in der Hauptstadt (die Aufträge kennen kein Ziel). Gesendet wird mit `TASK_YIELD_EXPORT/IMPORT/LEVEL`, wie es das Lagebild schon tut.
- Wagen/Treck und Schiffe mit „Vollautomatik“ bedienen diese Markierungen mit der vorhandenen Logik. Zwei Ergänzungen in `AI_tradeRoutes`, nur für Routen, deren Quell- oder Zielstadt eine bestätigte Rolle hat: Ziele weiter als 12 Felder Luftlinie (Land) werden nicht angefahren; geladen wird erst ab einer halben Ladung, außer bei Werkzeug und Waffen.
- **Europa (entschieden und gebaut in 0.23: Schiffe mit einer Route Kolonie → Europa fahren, verkaufen und kehren selbst zurück; der folgende Vorschlag ist überholt):** Für 1.0 fährt kein Schiff von selbst nach Europa. Das Lagebild meldet „Hauptstadt: Ladung für Europa bereit (Wert ≈ X Gold)“; der Spieler schickt das Schiff mit dem vorhandenen Befehl. Selbstfahren und Selbstverkaufen brauchen neue Logik an drei Stellen der Einheiten-KI (Routen-Sperre in `AI_tradeRoutes` ≈ :970, Verkauf ohne Einkauf, Bedingung in CvUnitAI.cpp:418) und sind das größte Synchronisations-Risiko; deshalb erst nach der LAN.
- Voraussetzungen, die das Lagebild meldet: mindestens 1 Wagen je 2 Nebenstädte, Straße oder Küste zwischen Stadt und Hauptstadt, 1 Schiff für Europa.

### 6.5 Pioniere

**Holzbedarf einer großen Stadt** (aus den Spieldateien): 4 Zimmerleute in der Wagnerei verbrauchen 28 Holz je Runde, als Experten 56; die Möbelfabrik weitere 24 (Experten 48). Ein Holzfäller-Experte schlägt auf einem Waldfeld 7 Holz, mit Holzfällerlager 10. Volle Deckung der Hämmer einer voll ausgebauten Stadt mit Experten wären 6 Waldfelder (60 ≥ 56), mit Möbelkette 10. Nach dem 90-%-Grundsatz (siehe 5.7) reichen 5 Felder (50 von 56 = 89 %) bzw. 9; das sechste Feld bleibt für wertvollere Waren frei.

Die Waldregel gilt für alle automatischen Pioniere menschlicher Spieler (der Automatik-Befehl des Pioniers ist hier der Schalter); von Hand gesteuerte Pioniere sind nie betroffen.

**Regel Mindestwald:** Hafen- und Pflanzerstadt 5 Waldfelder, Waldstadt 9, Jäger-/Bergstadt 5; Stadt ohne Rolle 5. Gezählt werden Felder im Radius mit Holzertrag ≥ 3.

Eingriff in `AI_bestPlotBuild` (bei CvCityAI.cpp:5513), nur für menschliche Spieler:
1. Liegt die Stadt **über** dem Mindestwald: Roden ist erlaubt, und zwar zuerst auf Sonderfeldern (Bodenschatz unter Wald: Tabak, Zucker, Baumwolle, Erz, Silber) – hoher Festwert –, danach nur dort, wo der Feldwert laut Gewinnmodell ohne Wald um mindestens die Hälfte höher ist.
2. Liegt sie **auf oder unter** dem Mindestwald: kein Auftrag, der Wald entfernt (auch keine Farm oder Plantage auf Wald). Das Lagebild meldet „Sonderfeld X bleibt ungenutzt – zu wenig Wald; manuell roden oder erst aufforsten“.
3. Unter dem Mindestwald: Aufforsten bekommt Wert auf dem Feld mit dem geringsten Gewinn. Die Aufforst-Aufträge werden wieder erlaubt (Sperre vom 15.12. zurück).
4. Die Sperre in `CvUnit::canBuild` (:7918) bleibt: Sie schützt nur Bodenschätze, die den Wald brauchen (z. B. Felle). Bodenschätze, die auch ohne Wald gelten, darf die Automatik schon heute freilegen.
5. Die Preisgewichte menschlicher Spieler werden wie bei der KI jede Runde aktualisiert.
6. Straßen: wie bisher, zusätzlich Vorrang für die Verbindung Nebenstadt → Hauptstadt.

## 7. Lagebild

1. **Oben: der eine nächste Schritt** – ein Satz, Knopf „zeig mir wo“ (zentriert die Karte), verschwindet, wenn erledigt. Abschaltbar.
2. **Checkliste Anfangsphase** (aufklappbar, Züge 1–20), jeder Punkt mit einem Satz „warum“:
   Hauptstadt am grünen Platz gründen · Bürger auf Nahrung und Holz · Zimmerei bauen · Späher zu den Dörfern (Schätze, Ausbildung) · Kolonisten in Dörfern zu Experten ausbilden lassen · erste Ladung in Europa verkaufen · Fischer oder Bauer kaufen (Europa) · zweite Stadt am grauen Platz · Pionier: Straße und erstes Sonderfeld · Lager bauen · Plan der Hauptstadt bestätigen · Wagen bauen.
3. **Städte:** die Plan-Karten aus 6.1.
4. **Entscheidungen im weiteren Spiel**, je ein Satz mit Begründung aus dem Gewinnmodell, höchstens drei gleichzeitig: nächste Stadt (Platz, Rolle, erwarteter Gewinn) · lohnendster Experten-Kauf (Afrika/Europa, „bringt +X Gold je Runde“) · lohnendste Kette, die noch fehlt · Lager läuft über · Stand zur Unabhängigkeit (vorhanden) · Verteidigung gegen die Königsarmee (vorhanden).
5. Alle neuen Texte Deutsch und Englisch.

## 8. Aufräumen

- Schwerpunkt-Liste: Einträge weggefallener Waren entfernen bzw. ausblenden; vier Rollen-Schwerpunkte neu.
- Aufforsten wieder erlaubt: Die Sperre vom 15.12. in `DEFAULT_ALL` wird zurückgenommen; die KI bleibt über `DEFAULT_AI` gesperrt wie im Original.
- Schwerpunkt-Einträge werden ausgeblendet, nicht gelöscht (Spielstände).
- Jede XML-Änderung an Typen braucht eine neu gebaute DLL, die auf allen vier Rechnern gleich ist (Update vor jedem Testabend).
- Offene Punkte aus dem Test von 0.9/0.10.

## 9. Synchronisation

- Alle neuen Regeln laufen im Rundenwechsel der DLL auf synchronem Spielzustand, ohne Zufall; wo Zufall nötig ist, nur `getSorenRandNum`.
- Python sendet ausschließlich vorhandene Aufträge (`sendDoTask`). Keine neuen Netzwerknachrichten.
- Der Siedlungsplan bleibt reine Anzeige und speist nie den Spielzustand.
- Bekannter Fehler in `setProductionAutomated` wird behoben.
- An beiden Testabenden laufen die Zufallsprotokolle mit; Speichern alle 30 Minuten.
- Notschalter: Städte ohne bestätigte Rolle und ihre Routen verhalten sich wie in 0.10; Pioniere ohne Automatik-Befehl ebenso. *Nachtrag 15.12.2026:* Seit 0.19 bekommen menschliche Kolonien ohne Rolle unter 4 Einwohnern die Schritte für Nahrung und Holz (Holzfäller, Zimmermann, Nahrung zuerst); seit 0.20 ab 2 Einwohnern immer Holzfäller und Zimmermann, Experten bleiben in ihrem Beruf; seit 0.21 gilt das in jeder Größe, nicht nur unter 4 Einwohnern.
- Alle neuen Zweige prüfen `isHuman()`; Computergegner, Ureinwohner und König bleiben unverändert.
- **Streichreihenfolge**, falls Freitag nicht alles fertig wird: zuerst Nachschub, dann Abtransport-Ergänzungen, dann Bauliste. Bürger, Pioniere und Stadtplätze haben Vorrang.

## 10. Zeitplan

| Termin | Lieferung |
| --- | --- |
| Mi 16.12. Testabend 1 | Version 0.11: Gewinnmodell + neue Stadtplätze, Lagebild (nächster Schritt, Checkliste), Schwerpunkt-Liste, Aufforsten zurück, Fehler in `setProductionAutomated`. Dazu erster Test von 0.9/0.10 im Mehrspieler. |
| Fr 18.12. Testabend 2 | Version 0.12: Plan bestätigen, Bürger, Bauliste, Transport, Pioniere; Fehler aus Mittwoch. |
| Sa/So | Nur Fehler und Balance. |
| Mo 21.12. | Version 1.0. |

## 11. Abnahme (im Spiel zu prüfen)

1. Streifenkarte, 4 Spieler: Jeder Plan enthält Hafenstadt, Waldstadt und eine Pflanzer- oder Bergstadt; kein Platz teilt Felder mit einem anderen.
2. Eine Stadt mit bestätigtem Plan läuft 30 Runden ohne Eingriff: nie negative Nahrung, Experten in ihrem Beruf, Bauliste folgt der Rolle, Lager läuft nicht über, solange ein Wagen da ist.
3. Zwei automatische Pioniere, 30 Runden: Jede Stadt hat danach mindestens ihren Mindestwald (5, Waldstadt 9); Sonderfelder über dem Mindestwald sind erschlossen.
4. Der Neuling gründet in Zug 1–2 und hat bis Zug 20 die Checkliste ohne Hilfe von außen erledigt.
5. Zwei Testabende ohne Synchronisationsfehler.

## 12. Dem Erbauer überlassen

- Genaue Zahlen der Warentabelle (aus den Startpreisen ableiten) und der Aufschläge; nach Testabend 1 nachstellen.
- Darstellung der Plan-Karten im vorhandenen Stil des Lagebilds.
- Ob der 4./5. Platz gleich oder erst ab 3 Städten gezeigt wird.
