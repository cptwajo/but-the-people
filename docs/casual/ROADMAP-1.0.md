# Weg zu Version 1.0

> Aktueller Plan nach der ersten Partie zu viert: `PLAN-1.0.md`. Dieses Dokument ist die frühere Analyse.

Stand: 13.12.2026, nach Beta `v0.2.0-beta` und 0.3. Analyse und Vorschläge; was davon umgesetzt wird, entscheidet das Team. Quellen im Code sind mit Datei:Zeile angegeben (Abkürzungen am Ende). Zahlen mit „≈“ sind Schätzungen, die im Spiel geprüft werden müssen.

## Kurzfassung

| Thema | Befund | Vorschlag | Aufwand |
| --- | --- | --- | --- |
| Bildschirm 2560x1440 / 5120x1440 | Fenster 2560x1440 ist höher als der nutzbare Desktop; die Oberfläche wächst über 1600x1024 nicht mehr mit und streckt sich auf 32:9 über die ganze Breite | Sofort: Vollbild oder Fenster 2560x1360. In der Mod: neue Größenstufe ab 1440 Pixel Höhe, Leiste auf 16:9 begrenzen und mittig | klein bis mittel, nur Python |
| Neuling | Es gibt kein echtes Tutorial (Option vorhanden, aber ohne Inhalte) | Geführte ersten 10 Runden als abschaltbare Spieleroption, Hinweise pro Runde | mittel, Python + Texte |
| Gute Stadtplätze | Das Spiel markiert schon Plätze in Reichweite 4 eines Siedlers, nach derselben Bewertung wie die KI | „Siedlungsplan“: pro Spieler eine Hauptstadt (grün) und 2 Nebenkolonien (grau), die sich ergänzen; einmal beim Start berechnet, dauerhaft sichtbar | mittel, C++ |
| Züge verbessern | Viele Popups, kein Überblick, was zum Sieg fehlt | Rundenübersicht (M2), Unabhängigkeits-Anzeige, Kolonie-Schwerpunkte | mittel |
| Spiellänge S/M/L | Eine Geschwindigkeit mit 160 Runden | Drei Casual-Geschwindigkeiten (≈110 / 160 / 240 Runden) | klein (XML), aber mit zwei Fallen |
| Königsarmee | „Kleineres Königliches Expeditionskorps“ halbiert nur das Minimum; die Startarmee hat trotzdem 30 Landeinheiten pro König | Eigene, kleinere Startarmee für Casual | klein (XML) |
| Rundenlimit | 160 Runden sind nur Kalender; der Zeitsieg ist standardmäßig aus | Entscheiden: Zeitsieg an oder Hinweis im Text | klein |
| Sprachen | Alle 28 neuen oder geänderten Texte haben Englisch und Deutsch | Bei jedem neuen Text beibehalten | – |

## 1. Die Wirtschaft durchgerechnet

Rechnung für **einen Spieler**, Spielgeschwindigkeit Casual (160 Runden), Schwierigkeit Casual, drei Kolonien. Im Koop hat **jeder Spieler seinen eigenen König** mit eigener Armee und eigenem Markt; die Rechnung gilt also viermal.

### Was zum Sieg nötig ist

- **Unabhängigkeit erklären:** 50 % Rebellen (`REBEL_PERCENT_FOR_REVOLUTION`, ENUM:635, geprüft in T:2956). Die Stimmung einer Kolonie läuft gegen „Netto-Glocken × 25“ und wird über 10 × Wachstum% Runden geglättet, auf Casual also 5 Runden (C:9822–9843). **Faustregel: 2 Netto-Glocken pro Kolonist und Runde.**
- **Sieg:** Der König hat keine Landeinheiten mehr auf der Karte und keine Schiffe oder keine Landeinheiten mehr in Europa (P:18886–18933).
- **Startarmee des Königs** (jede Königsnation gleich, z. B. CIV:1039–1200): 10 Linieninfanterie, 4 leichte Infanterie, 2 Dragoner, 4 Kavallerie, 6 Artillerie, 4 Hessen (30 Landeinheiten), 8 Schiffe.
- **Die Königsarmee wächst**, solange euer Militärwert seinen um mehr als 10 % übersteigt (P:12149–12192). In den Wert gehen ein: Bevölkerung, Landeinheiten und **gelagerte Musketen, Kanonen, Pulver und Pferde** (+10 % je 50 Musketen pro Kolonie, +5 % je 50 Pferde), dazu der Rebellenanteil (P:11621–11746).

### Bedarf bis zum Sieg (pro Spieler, Schätzung)

Annahme: bei der Erklärung etwa 30 Kolonisten in drei Kolonien (Hauptstadt 15, Nebenkolonien je 7–8) und eine Feldarmee außerhalb der Städte. Soldaten außerhalb der Kolonien zählen nicht zur Bevölkerung, brauchen also keine Glocken.

| Bedarf | Menge | Herleitung |
| --- | --- | --- |
| **Glocken** | ≈ 60 pro Runde | 30 Kolonisten × 2. Hauptstadt ≈ 30 (3 erfahrene Staatsmänner mit Druckerei +50 % und Zeitung +75 %), Nebenkolonien je ≈ 15 (2 Staatsmänner im Rathaus). Ausstoß pro Staatsmann im Spiel prüfen. |
| **Nahrung** | ≈ 70 pro Runde ab Spielmitte | 30 Kolonisten × 2 = 60, dazu Überschuss für Wachstum: ein neuer Kolonist braucht auf Casual 100 Nahrung (GDA:41, P:16346) |
| **Hämmer (aus Holz)** | ≈ 1250 insgesamt | Hauptstadt ≈ 750 (Docks, Sägewerk, Schule, Druckerei, Zeitung, Palisade bis Festung, Lagerhaus und Ausbau, zwei Werkstätten Stufe 2, Waffenkammer und Magazin), Nebenkolonien je ≈ 250. Alle Baukosten auf Casual halbiert (P:6515). Entspricht ≈ 10–12 Holz pro Runde über 110 Runden. |
| **Werkzeuge** | ≈ 800 insgesamt | ≈ 300 für Gebäude, ≈ 100 für Pioniere, ≈ 400 als Vorstufe für Musketen (Büchsenmacher: Werkzeug → Musketen). ≈ 10 pro Runde ab Runde 40. |
| **Armee** | 12 Dragoner, 4 leichte Artillerie, 4 Milizen | Ausrüstung auf Casual halbiert (P:19268): Dragoner 25 Pferde + 25 Musketen + 10 Pulver, Artillerie 25 Kanonen + 25 Pulver, Miliz 25 Musketen + 10 Pulver |
| → Musketen | ≈ 400 | 12 × 25 + 4 × 25 |
| → Pferde | ≈ 300 | 12 × 25 |
| → Pulver | ≈ 260 | 12 × 10 + 4 × 25 + 4 × 10 |
| → Kanonen | ≈ 100 | 4 × 25 |
| **Gold** | ≈ 10.000–15.000 | Experten (Staatsmänner, Handwerker; auf Casual ≈ 600 statt 1200), Einwanderer und Auswandererschiff, Teile der Armee in Europa kaufen (Musketen ≈ 12–14, Pferde ≈ 8–10 Gold pro Stück) |

### Woher das Gold kommt

Eine verarbeitete Ware reicht. Beispiel Zigarren: Tabakladen (Stufe 2) mit 3 Tabakhändlern ≈ 18 Zigarren pro Runde (6 × 3, BLD), Europapreis 9–11 (YLD:2720). Brutto ≈ 160–180 Gold pro Runde, nach Steuer (0–40 %) ≈ 120. Von Runde 30 bis 120 sind das **≈ 11.000 Gold**, dazu Rohwaren und Pelze.

Der Preis fällt erst nach rund 1500 verkauften Zigarren um 1 Gold (Schwelle, YLD; auf Casual ohne Verdopplung, P:19392) und erholt sich jede Runde. Die Märkte der Spieler sind getrennt (`EUROPE_MARKET_CORRELATION_PERCENT` 0). **Vorschlag im Koop:** Jeder Spieler wählt eine andere Hauptware (Zigarren, Rum, Stoff, Mäntel), dann hat jeder ein klares Profil.

### Symbiotische Kolonien (Rollen)

| Kolonie | Lage | Aufgabe | Liefert an |
| --- | --- | --- | --- |
| **Hauptstadt** (grün) | Küste mit Europazugang, viel Nahrung | Hafen, Verarbeitung der Hauptware, Glocken (Druckerei, Zeitung), Schule, Lager, Festung | Europa: Hauptware; Nebenkolonien: Werkzeug, Fertigwaren |
| **Nebenkolonie A** (grau) | 3–5 Felder entfernt, Wald und Hügel | Holz, Erz → Werkzeug → Musketen; Pferdezucht | Hauptstadt: Werkzeug, Musketen, Pferde |
| **Nebenkolonie B** (grau) | 3–5 Felder entfernt, fruchtbares Land | Rohstoff der Hauptware (z. B. Tabak), Nahrungsüberschuss | Hauptstadt: Rohstoff, Nahrung (Wagenzug, 200 pro Fahrt) |

### Transport und Lager

- **Schiff:** Die Caravela Redonda fasst 3 × 100 (UNI:61731). Eine Europafahrt hin und zurück dauert auf Casual ≈ 4–5 Runden. Das ergibt ≈ 60–75 Einheiten pro Runde und reicht für ≈ 25 pro Runde (Hauptware hin, Werkzeug und Pferde zurück). Ein zweites Schiff (Handelsschiff, 4 Plätze) lohnt sich, wenn mehr Waren hinzukommen oder viele Siedler gebracht werden.
- **Lager:** Eine gemeinsame Grenze für alle Handelswaren je Kolonie: 300 zu Beginn, Lagerhaus 900, Ausbau 1500, zweiter Ausbau 2100 (BLD:674–910). Was darüber liegt, verliert jede Runde 50 % des Überschusses (GDA:53/57, C:7627). Zwischen zwei Europafahrten sammeln sich in der Hauptstadt ≈ 100 Hauptware plus Rohstoff an; **Lagerhaus früh, Ausbau zur Spielmitte**. Die Lagerwarnung aus M1 zeigt den Zeitpunkt.
- **Waffen nicht horten:** Gelagerte Musketen und Pferde vergrößern die Königsarmee. Waffen spät herstellen oder kaufen (ab ≈ Runde 110) und direkt ausrüsten.

### Zeitplan einer Partie (Casual, 160 Runden)

| Runden | Phase |
| --- | --- |
| 1–10 | Landung, Hauptstadt am grünen Platz, Späher und Pionier vom Kai holen |
| 10–40 | Nebenkolonien A und B, Lagerhaus, erste Experten (Hauptware) |
| 40–100 | Verarbeitung Stufe 2, Schule, Staatsmänner, Druckerei und Zeitung |
| 100–120 | 50 % Rebellen, Waffen herstellen, Festung |
| 120–130 | Unabhängigkeit erklären (verlängert die Partie um mindestens 40 Runden, T:2986–2995) |
| 130–160 | Abwehr in Wellen, Sieg |

## 2. Sind die bisherigen Maßnahmen zu Ende gedacht?

| Maßnahme | Wirkung im Zusammenspiel | Bewertung |
| --- | --- | --- |
| Wachstum 50 % | Halbiert auch die Preisschwellen in Europa (P:19392) und die Handelsschwelle für Steuererhöhungen (P:18387). Pro verkaufter Menge fallen die Preise doppelt so schnell wie auf Normal, die Steuer steigt früher. | Vertretbar, weil die Partie kürzer ist. Beobachten; falls Preise zu schnell fallen: Preisschwellen-Faktor der Schwierigkeit Casual von 200 auf 400. |
| Ausbildung 50 % | Halbiert Europapreise der Einheiten, Ausrüstung aller Berufe (P:19268), Schulkosten, Auswandererschiff-Gebühr | Gewollt. Folge: Armee ist billig; die Königsarmee zählt aber Einheitenstärke, nicht Ausrüstung. |
| Bau 50 % | Gebäude halb so teuer | Gewollt. Holz pro Runde bleibt gleich, also kommen Gebäude früher. |
| Lager 100 % | Unverändert | Passt: Produktion pro Runde ist nicht skaliert, Lagerbedarf daher wie in BTP |
| Europa 1/2 Runden | Ergibt sich aus Wachstum 50 % × XML 2/4 | **Falle bei kürzeren Geschwindigkeiten:** Wachstum 35 % ergäbe 0 Runden. |
| 160 Runden | Nur Kalender: Der Zeitsieg ist aus (`bDefault` 0), Herrschaftssieg an. Nach der Erklärung mindestens 40 Runden Verlängerung | **Offen:** Soll das Spiel nach 160 Runden enden? Sonst den Hilfetext anpassen („etwa 160 Runden“). |
| Kleineres Königliches Expeditionskorps | Halbiert nur das Minimum (P:11597–11610, ≈ 178 Wert auf einer 40×64-Karte); die Startarmee mit 30 Landeinheiten liegt schon darüber | **Wirkt kaum.** Für 3–4 Stunden eine kleinere Casual-Startarmee festlegen (z. B. 6 Linieninfanterie, 2 leichte, 2 Kavallerie, 3 Artillerie, 2 Hessen). |
| Gründerväter | Geschwindigkeit 50 % × Schwierigkeit 60 % = 30 % der Normalkosten | Viele Gründerväter; prüfen, ob das Spiel zu leicht wird |
| Getrennte Märkte | Jeder Spieler hat eigene Preise | Gewollt; Koop-Absprache „eine Hauptware pro Spieler“ empfehlen |
| Experten 1200 Gold | Auf Casual 600 (Ausbildung 50 %) | Günstig; passt zu Casual |
| Lernen durch Arbeit | 10 Runden auf Casual | Gewollt |
| Auswandererschiff | Gebühr 100, 2 Runden auf Casual | Skaliert mit der Geschwindigkeit |
| Aufgedeckte Karte | Gründerväter-Punkte werden neutralisiert | Erledigt |
| Ureinwohner im Landesinneren | Rückfall, falls ein Volk sonst kein Dorf bekäme | Erledigt |

## 3. Spiellänge S/M/L innerhalb von Casual

Annahme: Koop zu viert mit gleichzeitigen Zügen, im Schnitt 1–1,5 Minuten pro Runde.

| Variante | Runden | Wachstum | Ausbildung, Bau, Gründerväter | Monate pro Runde | Spielzeit |
| --- | --- | --- | --- | --- | --- |
| Casual S | 110 | 50 % | 35 % | 36 | 2–3 Stunden |
| Casual M (heute) | 160 | 50 % | 50 % | 24 | 3–4 Stunden |
| Casual L | 240 | 75 % | 75 % | 16 | 4–6 Stunden |

- **Umsetzung:** zwei weitere Einträge in `CIV4GameSpeedInfo.xml` am Listenende (Indizes alter Spielstände bleiben), Texte EN/DE, DLL neu bauen (Enums werden erzeugt). Etwa eine Stunde Arbeit plus Test.
- **Falle 1:** Wachstum unter 50 % würde die Ostfahrt nach Europa auf 0 Runden drücken. Deshalb bei S Wachstum 50 % lassen und nur Ausbildung, Bau und Gründerväter senken; oder in C++ mindestens 1 Runde erzwingen.
- **Falle 2:** Die Wellen der Königsarmee kommen in festen Abständen (alle 5 Runden, HC) und werden nicht skaliert. Für S passt das, für L eventuell auf 8 Runden erhöhen. *Umgesetzt in 0.22:* Casual L alle 8 Runden, S und M weiter alle 5 (`casualWaveTurns` in `CvPlayerAI.cpp`).
- Rebellenglättung, Lernen durch Arbeit, Auswandererschiff und Preise skalieren automatisch mit.

## 4. Bessere Züge (Lehren aus Civ VI und VII)

| Idee | Vorbild | Umsetzung hier | Ebene |
| --- | --- | --- | --- |
| **Siedlungsplan** (siehe 5) | Civ VI Siedler-Linse, Civ VII Siedlungsempfehlung | Hauptstadt grün, Nebenkolonien grau, dauerhaft | C++ |
| **Rundenübersicht** statt Popup-Flut (M2) | Civ VI Benachrichtigungsleiste | Liste rechts: untätige Einheiten, Schiffe in Europa, Lager läuft über, Hunger, Bau fertig, Gründervater wählbar; Klick springt hin | Python, etwas C++ |
| **„Was blockiert die Runde?“** | Civ VI Rundenknopf („Einheit braucht Befehle“) | Text am Rundenende-Knopf | Python |
| **Unabhängigkeits-Fortschritt** | Civ VI Siegübersicht | Rebellen % je Kolonie, Glocken pro Runde, benötigte Glocken, eigene Stärke gegen Königsarmee | Python |
| **Kolonie-Schwerpunkt** | Civ VI Gouverneure, Civ VII Spezialisierung | Schalter „Nahrung / Produktion / Hauptware / Glocken“, steuert die vorhandene Bürger-Automatik (`CvCityAI::AI_assignWorkingPlots`) | C++ |
| **Bauvorschlag** | Civ VI Produktionsempfehlung | Stern am empfohlenen Gebäude im Bauauswahlmenü | Python |
| **Handelsrouten-Vorlagen** (M4) | Civ VI Händler-Ziele | „Überschuss nach Europa“, „Rohstoff zur Hauptstadt“ mit einem Klick | Python, C++ |
| **Tooltips erklären alles** | Civ VI/VII | Erledigt für Waren (M7) und Lager (M1); seit 0.22 auch für Rathaus, Kirche und Schule (Plätze und Zweck); offen: Berufe | C++ |
| **Weniger Klicks in Europa** | – | Sammelkauf „Schiff auffüllen“, letzte Ladung wiederholen | Python |

## 5. Siedlungsplan: nur lohnende Plätze markieren

**Vorhanden:** `CvGame::updateColoredPlots` (G:1465–1695) zeichnet bei gewähltem Siedler Kreise auf Felder in Reichweite 4, wo `isBestAdjacentFound` gilt (bester Wert unter den Nachbarn), nach `CvPlayerAI::AI_foundValue` (CvPlayerAI.cpp:1459–2287). Die Werte werden auch für Menschen berechnet (`AI_updateFoundValues`, CvPlayerAI.cpp:557–612) und sind nach Python exportiert (`CyPlot.getFoundValue`, `CyPlayer.AI_foundValue`). Nachteil: viele Kreise, nur in der Nähe, keine Rollen.

**Vorschlag:**

1. **Einmal beim Spielstart** (nach dem Aufdecken der Karte, in `CvGame::setInitialItems`) für jeden Spieler nacheinander einen Plan berechnen, deterministisch und damit mehrspielersicher:
   - Hauptstadt = höchster `AI_foundValue` mit Europazugang an der Küste, mindestens 8 Felder von den Plänen der Mitspieler entfernt.
   - Zwei Nebenkolonien im Abstand 3–5 von der Hauptstadt, die sich ergänzen: A mit dem höchsten Anteil Holz, Erz und Hügel im Radius, B mit dem höchsten Anteil Nahrung und Plantagenware. Ein drittes Ersatzfeld, falls ein Platz belegt wird.
2. **Speichern** als kleine Liste pro Spieler (neues Speicherfeld, bricht alte Spielstände; ab dann neue Partien).
3. **Zeichnen** in `updateColoredPlots`, immer (nicht nur mit Siedler): Hauptstadt mit grüner Füllung (`fillAreaBorderPlot` mit `COLOR_GREEN`, Beispiel G:1521–1523), Nebenkolonien grau (`COLOR_LIGHT_GREY`), Kreis bleibt, bis dort eine Kolonie steht. Abschaltbar als Spieleroption.
4. **Tooltip am Feld:** „Geplante Hauptstadt: Hafen, Zigarren, Glocken“ bzw. „Nebenkolonie: Holz und Erz für Werkzeug“.
5. Die vielen bestehenden Kreise für Siedler auf „nur bester Platz in Reichweite“ reduzieren.

Aufwand: mittel (ein bis zwei Arbeitstage C++ und Test).

## 6. Neueinsteiger: die ersten 10 Runden führen

**Vorhanden:** Startfenster (`CvEventManager.py:386–397`), einzelne Hinweise in `CvAdvisorUtils.py`, Ladebildschirm-Tipps (`CIV4Hints.xml`), Colopädie. Die Spieleroption `PLAYEROPTION_TUTORIAL` existiert, aber kein Ereignis nutzt sie (BTP schaltet sie in `CvRandomEventInterface.py:33` ab).

**Vorschlag „Einstiegshilfe“** (Spieleroption, nur beim Neuling an; reine Anzeige, daher mehrspielersicher):

| Runde | Hinweis |
| --- | --- |
| 1 | Ziel der Partie in drei Sätzen; Schiff zum grünen Platz segeln |
| 2 | Kolonie gründen; Kolonie-Bildschirm erklären (Felder, Gebäude, Lager) |
| 3 | Zweiten Kolonisten einsetzen; was Nahrung, Holz, Hämmer sind |
| 4 | Schiff nach Europa; Späher und Pionier vom Kai holen |
| 5 | In Europa: Waren verkaufen, Auswandererschiff, Experten |
| 6 | Pionier: Straße und Rodung; Späher: Dörfer besuchen |
| 7 | Erste Bauaufträge (Lagerhaus, Docks) |
| 8 | Glocken und Rebellen: warum sie wichtig sind |
| 9 | Zweite Kolonie am grauen Platz planen |
| 10 | Spickzettel Tastenkürzel, wo es Hilfe gibt (Tooltips, Colopädie) |

Umsetzung: `onBeginPlayerTurn` in `CvEventManager.py` (Zeile 424, leer) zeigt für den aktiven Spieler mit Option ein Hinweisfenster; Texte EN/DE. Aufwand: mittel (vor allem Texte).

Für die drei erfahrenen Spieler (Original-Colonization, neu bei BTP): Eine Seite „Was in BTP anders ist“ (63 Waren, Lagergrenze gemeinsam, Gebäudestufen, Inlandsmarkt, Afrika und Port Royal, Lernen durch Arbeit) als Datei und im Startfenster verlinkt.

## 7. Bildschirme 27 bis 49 Zoll (2560x1440, 5120x1440)

### Befund

- **Fenstermodus:** In der aktiven INI steht `FullScreen = 0`, `ScreenWidth = 0`, `ScreenHeight = 0`. Das Spiel öffnet ein Fenster mit 2560x1440 auf einem 1440 Pixel hohen Bildschirm; Titelleiste und Taskleiste schieben die untere Leiste aus dem Bild.
- **Größen wachsen nicht mit:** `SetGlobals` in `CvMainInterface.py` (322–505) rechnet die Lage zwar prozentual, aber Knöpfe (36/42/48 Pixel) und Schrift (`<font=4>` als Maximum, 542–546) bleiben ab 1600x1024 gleich. Auf 1440 Pixel Höhe wirkt alles klein.
- **32:9:** Leiste, Warentabelle, Ladefläche und Einheitenliste ziehen sich über 5120 Pixel (870–1034, ≈ 64 Einheitenknöpfe pro Reihe). `ASPECT_ADJUSTMENT` (429–433) geht von 4:3 aus und macht den Stadtausschnitt so hoch, dass für Transporte und Garnison nur ≈ 150 statt ≈ 270 Pixel bleiben.
- **Europa-Bildschirm:** Warenkästen und Ladesymbole sind Bruchteile der Breite (`CvEuropeScreen.py:189–222`) und werden auf 5120 riesig; ein Teil der Rechnung ist Ganzzahl-Division.
- **Schrift:** Die Schriftgrößen stehen im Grundspiel (`Resource\Themes\Civ4\Civ4Theme_Common.thm:378–394`, 12/14/16/22 Pixel), nicht in der Mod.
- In BTP gibt es keine Stelle, die Breitbild, 2560 oder 4K berücksichtigt; weder eine Skalierungsoption noch Schriftwahl.

### Sofort (ohne Code)

- **27 Zoll, 2560x1440:** Im Spiel unter Optionen → Grafik Vollbild einschalten, oder in `Dokumente\My Games\civilization iv colonization\CivilizationIV.ini` `FullScreen = 1`. Wer Fenster will: `ScreenWidth = 2560`, `ScreenHeight = 1360`.
- **49 Zoll, 5120x1440:** Vollbild mit 5120x1440 (dann greifen die Mod-Änderungen unten) oder Fenster 2560x1360 mittig, bis die Mod angepasst ist.

### In der Mod (nächste Version, nur Python)

1. **Größenstufe ab 1440 Pixel Höhe** in `SetGlobals` (409–423): Knöpfe 44/52/60 statt 36/42/48; besser alles an der Höhe ausrichten (`UI = yResolution / 1080.0`).
2. **Leiste auf 16:9 begrenzen und mittig setzen:** `HUD_WIDTH = min(xResolution, yResolution * 16 / 9)`, `HUD_X = (xResolution - HUD_WIDTH) / 2`; anwenden auf Warentabelle und Ladefläche (870–980), Einheitenliste (1031–1035, `NUM_PLOT_LIST_BUTTONS` begrenzen), Beraterleiste (687–690), Kolonie-Panels (573–612). Auf 32:9 bleiben links und rechts die Karte sichtbar. *Gebaut in 0.23 (greift ab 1,8:1), auf einem echten 32:9-Monitor noch nicht gesehen.*
3. **`ASPECT_ADJUSTMENT` bei 16:9 deckeln** (429), damit Transporte und Garnison Platz behalten.
4. **Europa und Afrika:** Breite für `BOX_W` und `CARGO_ICON_SIZE` auf `YResolution * 16 / 9` begrenzen und zentrieren; `BOX_H` (202) mit Gleitkomma rechnen.
5. **Schrift größer:** nur über die Theme-Datei des Grundspiels (Size3 16→20, Size4 22→26). Das betrifft alle Mods; als optionale Anleitung mit Sicherung anbieten, nicht automatisch. *Stand 0.22:* In der Mod gibt es keinen Weg zu größerer Schrift (keine Option, keine eigene Theme-Datei; die Bildschirme wählen nur zwischen den festen Stufen 1–4). Die Größen stehen allein in der Grundspiel-Datei oben; eine Änderung dort ist nicht im Spiel geprüft, deshalb keine Anleitung für Spieler.

Testen auf beiden Auflösungen: 2560x1440 Vollbild und 5120x1440 Vollbild, jeweils Karte, Kolonie-Bildschirm, Europa.

## 8. Vorschlag für die Reihenfolge bis 1.0

| Version | Inhalt | Warum jetzt |
| --- | --- | --- |
| 0.4 (umgesetzt) | Bildschirme 2560/5120, Casual-Königsarmee, Rundenlimit; vorgezogen: Siedlungsplan mit Tooltip und Lagebild (siehe `KONZEPT-0.4.md`) | Wunsch des Teams |
| 0.5 (umgesetzt) | Erste Schritte im Lagebild, „Was in BTP anders ist“ (Zivilopädie und `BTP-UNTERSCHIEDE.md`) | Neuling in der Runde |
| 0.6 (umgesetzt) | Spiellänge S/M/L (vorgezogen), nur bester Siedler-Kreis, Lagebild: Königsarmee gegen eigene Armee, Einheiten ohne Befehl, gelagerte Waffen; Markt-Bildschirme auf 32:9. Offen: Rollen aus Hauptware | Rückmeldungen aus der ersten Partie |
| 0.7 | Erste Koop-Partie zu viert auswerten: Balance M, Wellen der Königsarmee bei L, Rollen im Siedlungsplan | Erst spielen, dann nachschärfen |
| 0.8 (teilweise) | Rundenübersicht: im Lagebild aufgegangen; Vorlage „Überschuss zur Hauptstadt“ (M4), Bauvorschlag, Feindwarnung und Übersicht guter Gründungsplätze (erste 5 Runden) umgesetzt; Kolonie-Schwerpunkt gibt es in BTP schon (Schwerpunkte im Kolonie-Bildschirm). Offen: Sammelkauf in Europa (ändert BTP-Kernbildschirm) | Weniger Klicks pro Runde |
| 0.9 | Silber zurück, Warenset Casual, Kronaufträge, Marktzyklen (bisher 0.4 im PLAN) | Große Umbauten erst, wenn die Grundlage stabil ist |
| 1.0 | Zwei vollständige Koop-Partien zu viert ohne Synchronisationsfehler, Balance aus den Partien, Release | Abnahme |

Diese Reihenfolge weicht vom PLAN ab (dort war 0.4 das Warenset). Sie ist ein Vorschlag; das Team entscheidet.

## Abkürzungen der Quellen

GDA `Assets/XML/GlobalDefinesAlt.xml` · ENUM `Project Files/bin/xml_enum_gen.pl` · HC `Assets/XML/GameInfo/CIV4HandicapInfo.xml` · BLD `Assets/XML/Buildings/CIV4BuildingInfos.xml` · YLD `Assets/XML/Terrain/CIV4YieldInfos.xml` · UNI `Assets/XML/Units/CIV4UnitInfos.xml` · CIV `Assets/XML/Civilizations/CIV4CivilizationInfos.xml` · P/C/G/T `Project Files/DLLSources/CvPlayer.cpp`, `CvCity.cpp`, `CvGame.cpp`, `CvTeam.cpp`
