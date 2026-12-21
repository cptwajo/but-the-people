# Karte „Faire Streifen“ (Casual)

Ein Kartenskript für faire Partien unter Freunden. Jede Partie ist neu gewürfelt, aber für alle Kolonialmächte gleich.

## So ist die Karte gebaut

- **Ein Streifen pro Kolonialmacht.** Das Skript würfelt einen Landstreifen und kopiert ihn für jede Nation: gleiche Küste, gleiches Gelände, gleiche Wälder, Flüsse, Ressourcen und Gerüchte (verlorene Städte).
- **Europa im Osten**, für alle gleich weit: von den Kolonieplätzen 7 Felder bis zur Europa-Zone.
- **Zwei vorbereitete Küstenplätze** pro Streifen (bis 0.27 drei), 6 Reihen auseinander (Groß 7); vor einem davon starten die Schiffe (Hauptstadtplatz; seit 0.29 zwei bis drei Reihen zur Streifenmitte hin versetzt). Jeder Platz hat
  - flaches, fruchtbares Land (Grasland oder fruchtbare Ebene) direkt am Meer,
  - drei Meeresfelder davor (Hafen, Fisch),
  - daneben 2 fruchtbare Ebenen und 2 Grasland ohne Wald, dazu einen bewaldeten Hügel (erst Holz, später Erz),
  - mindestens 5 Waldfelder im Umkreis von 2 Feldern (der Hügel zählt mit; fehlender Wald kommt auf den äußeren Ring, nie auf ein Feld mit Ressource), in jedem Streifen gleich,
  - eine Nahrungsressource im Wasser und eine an Land (wo das Gelände es erlaubt),
  - keinen Sumpf und keine Berge in der Nähe.
- **Silber am Hauptstadtplatz** (seit 0.28): Am Hauptstadtplatz liegt im Stadtradius, zwei Felder landeinwärts, immer ein Hügel mit Silbervorkommen. Jede Nation kann also mit ihrer ersten Stadt Silber schürfen.
- **Startausstattung am Hauptstadtplatz** (seit 0.29): Im Stadtradius liegen immer 2 Fische, eine Nahrungsressource an Land, Holz (Bauholz-Ressource im Wald), Erz (Eisen am Hügel, sonst Erzgestein), Pelze (Hirsch im Wald, sonst Dickhornschaf) und genau eine Handelsressource: Tabak oder Zuckerrohr, nie beides (Zuckerrohr braucht Savanne, daher meist Tabak). Wo das Gelände nicht passt, macht die Karte ein Feld im äußeren Ring passend (Grasland, Wald), in allen Streifen gleich.
- **Grenzen** (seit 0.29): Die Schiffe starten vor dem Hauptstadtplatz, aber zwei bis drei Reihen zur Streifenmitte hin. So liegt die Grenze zum Nachbarn für den Siedlungsplan in der Meerenge (vorher im Land des Nachbarn: dort fehlten die grauen Felder). Normale Dörfer bleiben mindestens 2 Spalten vom Kolonistenland weg; nur das erste Dorf steht 6 Felder vor dem Hauptstadtplatz.
- **Nord-Süd verbunden:** Die Karte hat oben und unten keinen Rand. Jede Nation hat zwei Nachbarn, niemand sitzt in einer Ecke.
- Zwischen den Streifen liegt eine Meerenge (3 Felder). Im Westen verbindet eine schmale Landbrücke die Streifen.
- **Ureinwohner im Westen:** Jeder Streifen hat sein eigenes Ureinwohner-Land. Dörfer entstehen nur dort, nicht auf den Kolonieplätzen, und ohne Würfel: Jeder Streifen hat dieselben Dörfer an denselben Stellen zum Ausbilden und Handeln.

## Einstellungen für die Partie

- **Benutzerdefiniertes Spiel** (im Mehrspieler: Neues Spiel), Karte **Casual_Faire_Streifen**.
- **Streifengröße** (Kartenoption): Klein, Mittel (Standard) oder Groß. Sie bestimmt, wie viel Land jede Nation bekommt: Streifen 14, 15 oder 17 Reihen hoch, Kolonistenland 6, 6 oder 7 Felder breit (bis 0.27: 18/20/24 Reihen, 7/9/11 Felder; seit 0.28 Platz für zwei Küstenstädte und eine dritte versetzt oder im Hinterland), dahinter das Land der Ureinwohner (12, 13 oder 16, bis 0.27: 8, 10 oder 12; seit 0.28 stehen die Stämme nebeneinander). Das erste Dorf liegt in jedem Streifen genau 6 Felder vom nächsten Kolonieplatz entfernt (seit 0.23; vorher je nach Größe 7, 9 oder 11).
- **Arbeitsradius:** Städte bewirtschaften immer 2 Felder rund um sich (24 Felder), auch große Städte nicht mehr. Die Spieloption dafür ist fest eingeschaltet und im Einrichtungsbildschirm nicht mehr zu sehen; auch das Kartenskript FaireWeatherTweakEx bietet keinen eigenen Radius mehr an. Die vorbereiteten Plätze liegen deshalb mindestens 5 Reihen auseinander (seit 0.28 6 oder 7), damit sich Nachbarstädte kein Feld teilen. Rinder liegen nicht mehr als Nahrung an den Plätzen, weil es die Ware nicht mehr gibt.
- **Fische:** Der Hauptstadtplatz hat im Stadtradius 2 Fische (seit 0.29; Krabben oder Garnelen nur, wenn kein Fisch passt); der andere Platz mindestens 1 Meeresnahrung. Ein Fischer bearbeitet sie direkt von der Kolonie aus.
- **Größe** (die normale Kartengröße) bestimmt hier nur, wie viele Ureinwohner-Stämme das Spiel anlegt. Das Spiel füllt die offenen KI-Plätze zuerst mit Ureinwohnern, der Rest sind Kolonialmächte:

| Größe | Stämme | Plätze offen lassen (Menschen + KI) | ergibt |
|---|---|---|---|
| Winzig | 3 | 6 | 3 Kolonialmächte, je 1 Stamm |
| Klein | 4 | 8 (einen Platz schließen) | 4 Kolonialmächte, je 1 Stamm |
| Klein | 4 | 6 | 2 Kolonialmächte, je 2 Stämme |
| Groß | 9 | 12 (4 Menschen + 8 KI) | 4 Kolonialmächte, je 2 Stämme |
| Groß | 9 | 12 (3 Menschen + 9 KI) | 3 Kolonialmächte, je 3 Stämme |
| Riesig | 12 | 16 | 4 Kolonialmächte, je 3 Stämme |

- Fair ist es, wenn die Zahl der Stämme durch die Zahl der Kolonialmächte teilbar ist. Für vier Spieler:
  - mit 4 Stämmen: **Größe Klein, 8 Plätze offen (Platz 9 schließen), Streifengröße Mittel**. Das ganze Einstellungsblatt für die Koop-Partie zu viert steht in `MEHRSPIELER.md` („Einstellungen für die LAN (4 Spieler, Koop)“);
  - mit 8 Stämmen: **Größe Groß, 12 Plätze offen, Streifengröße Mittel oder Groß**. Bei Streifengröße Klein haben 2 Stämme je Streifen wenig Platz (etwa 4 Dörfer je Streifen).
- Seit 0.9 kommt jeder Stamm nur einmal vor, und es gibt nur friedliche Stämme (18 von 31).
- Menschen sind immer Kolonialmächte. Im Einzelspieler zum Ausprobieren: einem KI-Platz eine Nation geben, dann wird er Kolonialmacht.
- Die Kartenoption „Kolonialmächte (falls nicht erkannt)“ gilt nur, wenn das Spiel die Zahl beim Kartenbau nicht kennt.
- Bleibt ein Platz offen, den niemand nehmen soll, macht das Spiel daraus eine KI-Kolonialmacht. Dann gibt es einen Streifen mehr, und die Stämme lassen sich nicht mehr gleich verteilen. Das Skript bricht nicht ab: Stamm 1 kommt in Streifen 1, Stamm 2 in Streifen 2 usw., reihum; jeder Streifen hat gleich viele Stämme oder einen weniger. In `PythonDbg.log` steht dann eine Zeile „WARNING … colonial nations … bands … tribes“.
- Empfohlen dazu: Option **Ureinwohner im Landesinneren** und **Fairer Start**.

## Was nicht ganz gleich sein kann

- Welcher Stamm wo lebt, entscheidet das Spiel. Stämme unterscheiden sich (Lehrberufe, Laune).
- Wer in welchem Streifen startet, wird ausgelost.
- Spätere Ereignisse und Würfe im Spiel sind für jeden anders.

## Im Spiel getestet

- Klein mit 4 Kolonialmächten und 4 Stämmen, Streifen Groß: alle Streifen gleich, je 12 Dörfer an denselben Stellen, alle Schiffe 3 Felder vor dem mittleren Platz (Stand vor 0.28).
- Winzig mit 3 + 3, Streifen Riesig: je 16 Dörfer, alle gleich.
- Groß mit 4 Kolonialmächten und 8 Stämmen, Streifen Groß: je 10 Dörfer (2 Stämme) an denselben Stellen.
- Ohne Spiel 200 Karten erzeugt (alle Streifengrößen, 4+4 und 4+8): jedes Mal alle Streifen gleich, auch die Felder für Dörfer.
- 0.10, ohne Spiel 90 Karten (Klein/Mittel/Groß, 2/4/8 Nationen, 8 Stämme): Plätze in Reihe 5/10/15, 5/11/17 und 6/13/20, keine Überschneidung bei Radius 2; Hauptstadt immer mit mindestens 2 Meeresnahrung.
- 0.9, ohne Spiel 90 Karten (Klein/Mittel/Groß, 4+4 und 4+8): alle Streifen gleich, Hauptstadtplatz immer mit mindestens 2 Meeresnahrung, nächstes Dorf-Feld 7/9/11 Felder entfernt. Die Größenangaben oben (Groß, Riesig) gelten für Tests vor 0.9.
- 0.23, ohne Spiel 171 Karten (Klein/Mittel/Groß, 2 bis 4 Kolonialmächte, 2 bis 12 Stämme): nächstes Dorf überall 6 Felder entfernt, Gelände aller Streifen gleich. Bei ungleich verteilten Stämmen kann die Zahl der übrigen Dörfer je Streifen abweichen, wie bisher.
- Normal mit 5 Kolonialmächten und 7 Stämmen: Land gleich, Dörfer verschieden (7 lässt sich nicht auf 5 verteilen).

## Nationen und Anführer bei friedlichem Spiel

Bei Koop ohne Krieg bis zur Unabhängigkeit zählen Einwanderung, Wachstum, Produktion und Freiheitsglocken. Kampfboni zählen erst im Unabhängigkeitskrieg.

- **Stark:** England (Einwanderung schneller, Kreuze +20 %), Niederlande (Handel, Lager +25 %), Frankreich (Lernen bei Ureinwohnern doppelt so schnell, Land halb so teuer: auf dieser Karte viel wert).
- **Mittel:** Schweden (Nahrung +10 %), Dänemark (Schiffe +1 Bewegung).
- **Schwach:** Spanien (Kampf gegen Ureinwohner), Russland (Verhältnis zum König, Festungen), Portugal (Kundschafter, nur am Anfang).
- **Starke Anführer:** Penn (Glocken +25 %, Hämmer und Werkzeug +30 %), van der Donck (Glocken +25 %, Bildung +25 %), Stuyvesant, Rising, Egede und Printz.
- **Schwache Anführer:** Cortés, Ermak, De Sá und Munk. Ihre Stärken liegen im Krieg und auf See.
- „Entschlossen“ (Frontenac, Bolívar) hilft im Unabhängigkeitskrieg: +100 % Kampf als Rebellen.
- Ist **Freie Wahl des Anführers** an, kann jeder Penn oder van der Donck nehmen. Für Gleichstand gibt es zwei Wege: alle wählen „Zufällig“, oder jeder nimmt eine starke Nation mit einem mittleren Anführer.

## Prüfen

Das Skript schreibt beim Kartenbau in `PythonDbg.log` (Ordner `Eigene Dateien\My Games\civilization iv colonization\Logs`):

- „0 plots differ between the bands“: alle Streifen sind gleich;
- je Platz die Nahrung im Umkreis und die Entfernung nach Europa;
- wie viele Felder für Dörfer frei sind.
