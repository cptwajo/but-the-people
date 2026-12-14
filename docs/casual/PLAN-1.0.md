# Plan für Version 1.0

Stand: 14.12.2026, nach der ersten Mehrspieler-Partie zu viert (Version 0.8.1). Grundlage: die Rückmeldungen aus dieser Partie und eine Bestandsaufnahme der Spieldateien. Was hier steht, ist ein Vorschlag; die mit **Entscheidung** markierten Punkte legt das Team fest.

Ziel von 1.0: **Eine Partie zu viert läuft ohne „Out of Sync“ bis zur Unabhängigkeit, ist deutlich einfacher als BTP und hat keine Störungen, die keinen Spaß machen.**

## Übersicht

| Nr. | Thema | Befund | Vorschlag | Aufwand | Version |
| --- | --- | --- | --- | --- | --- |
| 0 | „Läuft nicht mehr synchron“ | Nur Jochens Rechner weicht ab, bei identischen Dateien | Ursache mit Zufallszahlen-Log finden und beheben | mittel bis groß | 0.9 |
| 1 | Zu viele Waren und Berufe | 63 Waren, 101 Berufe, 74 Experten | Nah am Original-Colonization: etwa 18 Waren, Bauen nur mit Hämmern (aus Holz) und Werkzeug (Liste unten) | groß | 0.10 |
| 1c | Europa-Handel und Schiffe zu kompliziert | Viele Schiffstypen, Fischer- und Walboote, Segeltuch für Schiffe | Schiffe wie im Original, ohne Boote; Europa-Handel mit weniger Waren und Knöpfen | mittel bis groß | 0.10 |
| 1b | Zu viele Befehle | Mehrere Arten von „Gehe zu“, drei Ziele zum Segeln | Ein „Gehe zu“, ein Segelziel Europa | mittel | 0.10 |
| 2 | „Brise“, „Gewitter“ | Wandernde Kartenfelder, die jede Runde neu entstehen | Ganz abschalten | klein | 0.9 |
| 3 | Brennende Stadt | Die Stadt steht unter „Besetzung“: Unruhe, Kriminalität oder Kulturaufstand | Ursache im Lagebild anzeigen, auf Casual Unruhe und Kriminalität entschärfen | mittel | 0.9 |
| 4 | Kriegerische Ureinwohner | 9 Stämme sind „Plünderer“; alle 4 Stämme waren Tupi, der aggressivste | Nur friedliche Stämme, keine Überfälle auf Casual | klein bis mittel | 0.9 |
| 5 | Wilde Tiere | Die Optionen gibt es, sie sind aber aus | Tiere ganz entfernen | klein | 0.9 |
| 6 | Streifenkarte zu groß | Bei „Groß“ 32 Runden bis zum ersten Dorf | Kleinere Streifen, Dörfer nah an den Kolonien | mittel | 0.9 |
| 7 | Falsche Namen | Mindestens 18 Fehler in Deutsch und Englisch | Alle Namen der verbleibenden Einheiten, Berufe und Waren prüfen | mittel | 0.10 |

**Reihenfolge:** 0.9 bringt die Synchronisation und alle schnellen Punkte (2 bis 6) und wird zu viert getestet. 0.10 bringt den großen Umbau der Wirtschaft (1, 1b, 7). 1.0 ist eine ganze Testpartie bis zur Unabhängigkeit ohne neue Funktionen.

## 0. Synchronisation (Blocker)

**Befund aus der Partie vom 14.12.:**
- Die Desync-Logs der vier Rechner: wajo und der zweite Spieler mit deutschem Spiel sind byte-gleich, der Spieler mit englischem Spiel hat dieselben Werte. **Nur Jochens Rechner weicht ab**, und das zweimal.
- Jochens Dateien sind identisch mit dem Paket 0.8.1 (DLL, XML, Python, Kartenskripte), `CustomAssets` ist leer. Die Ursache liegt also im Spiel selbst, nicht in seiner Installation.
- Er lief direkt bei der Rundenauswertung von 1501 auf 1504 auseinander. Danach unterscheiden sich unter anderem: Landbesitz und eine Farm bei wajo, Gold, die Position eines Pioniers und der Einwanderer aus Europa bei einem anderen Spieler.

**Vorgehen:**
1. Auf allen vier Rechnern in `CivilizationIV.ini` zusätzlich `RandLog = 1` setzen. Dann schreibt jeder Rechner jeden Zufallswurf mit Grund ins Log.
2. Partie vom Desync-Spielstand laden und spielen, bis die Meldung kommt. Der erste Wurf, der sich zwischen Jochen und den anderen unterscheidet, zeigt die Stelle im Code.
3. Typische Ursachen in WTP/BTP: Zwischenspeicher, die nur ein Rechner füllt (zum Beispiel weil nur er einen Bildschirm öffnet), Code, der vom angezeigten Spieler abhängt, nicht gespeicherte Werte nach dem Wiederbeitritt. Das wird gezielt geprüft, auch im Casual-Code.
4. Bis zur Lösung gilt: Bei der roten Meldung speichern und neu laden, oder den betroffenen Spieler neu beitreten lassen.

## 1. Weniger Waren, weniger Berufe

**Befund:** 63 Waren (dazu 10 Werte wie Hämmer und Glocken), 101 Berufe, 74 Experten einschließlich nationaler Varianten. Viele Waren hängen in Ketten aneinander (Baumwolle → Stoff → gefärbter Stoff → Festkleidung).

**Wichtig für die Umsetzung:** Waren sind im C++-Code fest verdrahtet. Sie zu löschen würde die DLL an vielen Stellen brechen. Stattdessen werden sie **stillgelegt**: Kein Feld und kein Beruf erzeugt sie mehr, kein Gebäude verarbeitet sie, sie erscheinen nicht mehr in Europa, im Kolonie-Bildschirm und in den Beratern. Für den Spieler sind sie damit weg. Spielstände von 0.9 sind danach nicht mehr nutzbar.

**Leitlinie (wajo, 14.12.):** deutlich näher am Original-Colonization. Gebäude, Schiffe und alles in der Stadt werden nur mit **Hämmern (aus Holz) und Werkzeug** gebaut. Alles andere, was heute zum Bauen nötig ist, fällt weg, ebenso die Ketten dahinter.

**Vorschlag, was bleibt (etwa 18 Waren, wie im Original plus Bier und Brot):**

| Bereich | Bleibt | Fällt weg |
| --- | --- | --- |
| Nahrung | Nahrung (auch aus Fisch), Gerste → Bier und Backwaren („Bier und Brot“) | Käse, Salz, Rohsalz, Geflügel, Daunen |
| Bauen | Holz → Hämmer, Erz → Werkzeug | Steine, Lehm, Kohle, Hanf, Segeltuch, alle weiteren Baustoffe |
| Militär | Werkzeug → Musketen, Pferde | Schwarzpulver, Kanonen als Ware |
| Handelsware | Zucker → Rum, Tabak → Zigarren, Baumwolle → Stoff, Felle → Mäntel, Silber, Handelswaren (nur aus Europa, für Ureinwohner) | Kaffee, Pfeffer/Gewürze, Wein, Oliven/Öl, Wal, Edelholz/Möbel, Indigo und alle gefärbten Stoffe und Kleider, Wolle, Edelpelz, Häute/Leder, Gold/Edelsteine, Koka, Ahornsirup, Luxusgüter |
| Vieh | Pferde | Schafe, Rinder, Hühner und ihre Züchter |
| Sonstiges | – | Feldarbeiter-Werkzeug, Haushaltswaren |

- Ergebnis: von 63 auf etwa 18 Waren, weit mehr als ein Drittel weniger. Berufe und Gebäude schrumpfen mit.
- **Berufe:** pro verbleibender Ware ein Erzeuger und ein Verarbeiter, dazu die festen (Staatsmann, Prediger, Lehrer, Pionier, Späher, Soldat, Dragoner). Das sind etwa 30 statt 101. Nationale Experten-Varianten fallen weg.
- **Gebäude:** Baukosten nur noch in Hämmern und Werkzeug. Gebäudereihen für weggefallene Waren werden entfernt.
- **Entscheidung:** Ist die Liste so richtig? Insbesondere: Silber behalten? Kanonen (Artillerie) als baubare Einheit aus Hämmern und Werkzeug behalten?

### 1c. Europa-Handel und Schiffe

- **Schiffe wie im Original:** Karavelle, Handelsschiff, Galeone, Freibeuter, Fregatte. Fischer- und Walboote sowie die vielen nationalen und Zwischen-Typen fallen weg. Fisch gibt es wie im Original über den Fischer an der Küste.
- **Schiffsbau** nur mit Hämmern und Werkzeug (kein Segeltuch, kein Hanf).
- **Europa-Handel:** Mit etwa 18 Waren wird der Markt-Bildschirm übersichtlich. Dazu: kaufen und verkaufen mit einem Klick pro Ladung, Afrika und Port Royal entfallen (siehe 1b).

### 1b. Befehle und Ziele

- **Gehe zu:** Es gibt „Gehe zu“, „Route zu“, „Route über Straße“, „Route über Landstraße“, dazu Schalter für gefährliche und direkte Wege. Vorschlag: nur noch ein „Gehe zu“, die Wegwahl entscheidet das Spiel.
- **Segeln:** Europa, Afrika und Port Royal haben jeweils eigene Befehle und Automatik. **Entscheidung:** Afrika und Port Royal ganz entfernen? Das spart Befehle, Bildschirme und Waren.

## 2. Keine „Brise“ und kein „Gewitter“

- Das sind Kartenfelder, die jede Runde zufällig entstehen und wandern: Günstige Brise, Ungünstige Winde, Gewittersturm (schadet Schiffen), Tornado, Nebel, Sandsturm, Schneesturm.
- Abschalten in `CIV4FeatureInfos.xml` (`bGeneratedEveryRound` = 0). Zusätzlich das Ereignis „steife Brise“ abschalten.
- Eine Spieloption dafür gibt es nicht; es wird einfach aus.

## 3. Warum brennt die Stadt?

- Rauch und Feuer zeigt das Spiel, solange eine Stadt „besetzt“ ist. Das passiert bei Eroberung, Kulturaufstand, **Unruhe durch Unzufriedenheit** und **Kriminalität**. Im Spiel vom 14.12. war es wajos Hauptstadt, also wohl Unruhe oder Kriminalität.
- Vorschlag:
  1. Das Lagebild nennt die Ursache und was hilft („Town1 in Unruhe: Unzufriedenheit 4, Zufriedenheit 2 – Bier oder Kirche“).
  2. Auf Casual Unruhe und Kriminalität so entschärfen, dass sie erst bei großen Kolonien auftreten.
- Vor der Umsetzung wird mit dem Desync-Spielstand geprüft, welche Ursache es genau war.

## 4. Friedliche Ureinwohner

- 9 von 31 Stämmen haben die Eigenschaft „Plünderer“: Tupi, Apachen, Shuar, Huronen, Kariben, Machiparo, Mixteken, Comanchen und Toromona. Dazu sind einige von Grund auf misstrauisch.
- Auf der Karte waren alle 4 Stämme Tupi, ausgerechnet der aggressivste Stamm. Wahrscheinlich nimmt das Spiel beim Auffüllen der Plätze den ersten passenden Stamm in der Liste. Das wird geprüft.
- Vorschlag:
  1. Die kriegerischen Stämme stehen auf Casual nicht mehr zur Wahl.
  2. Jeder Stamm kommt nur einmal vor.
  3. Ureinwohner überfallen auf Casual keine Kolonien mehr. Handel, Lernen und Missionen bleiben.

## 5. Keine wilden Tiere

- Die Optionen „Keine wilden Tiere an Land“ und „im Wasser“ gibt es, sie sind aber aus.
- Vorschlag: Tiere ganz entfernen, nicht nur abschaltbar. Damit fallen auch Warnungen und Schäden durch Tiere weg.

## 6. Kleinere Streifenkarte

- Bei Streifengröße „Groß“ liegen die Dörfer am Westrand, die Kolonien an der Ostküste. Das sind über 20 Felder, auf Casual S mit 32 Runden bis zum ersten Dorf.
- Vorschlag:
  1. Kolonie-Land 8 bis 12 Felder breit.
  2. Das erste Dorf höchstens 5 bis 6 Felder von den vorbereiteten Plätzen entfernt.
  3. Die Größen „Groß“ und „Riesig“ entfallen, Standard ist „Klein“.
- Die Fairness bleibt: Alle Streifen sind gleich, und die Dörfer stehen an denselben Stellen.

## 7. Namen in Deutsch und Englisch

Schon gefunden (Auswahl):

| Englisch | Deutsch heute | Problem |
| --- | --- | --- |
| Colonist (Beruf) | Siedler | verwechselbar mit Settler |
| Conestoga | Truppentransporter | falsche Bedeutung |
| Merchantman | Westindienfahrer | verwechselbar mit West Indiaman |
| Cowboy / Rancher | Züchter (Rinder) / Züchter (Pferde) | uneinheitlich |
| Coat Maker (Fur) | Pelzhändler | falscher Beruf |
| Salt Panner | NEED_TRANSLATION | fehlt |
| Schooner | Schooner | nicht übersetzt (Schoner) |
| Native | Indianer | sonst überall „Ureinwohner“ |
| French Furrier | Französischer Furrier | Kürschner |
| Royal Frigates | KöniglicheFregatten | Leerzeichen fehlt |
| Alligator | (leer) | fehlt |

Dazu kommen Fehler bei Einzahl und Mehrzahl sowie verschiedene Namen für dieselbe Sache (Steinbrecher und Steinbrucharbeiter).

„Zimmermeister“ für Master Carpenter ist korrektes Deutsch. Falls etwas anderes gemeint war: **Entscheidung** bitte mit Beispiel.

Vorgehen: Nach dem Umbau aus Punkt 1 werden alle verbleibenden Namen von Einheiten, Berufen, Waren und Gebäuden in einer Tabelle Deutsch/Englisch geprüft. Das sind dann deutlich weniger.

## Entscheidungen für das Team

1. Ist die Warenliste in Punkt 1 richtig (Silber, Kanonen als Einheit)?
2. Afrika und Port Royal entfernen?
3. Sollen Tiere, Wetter und kriegerische Stämme nur auf Casual wegfallen oder in jedem Spiel? Vorschlag: in jedem Spiel, denn die Mod ist „Casual“.
4. Ein Beispiel für den falschen Berufsnamen, der mit „Zimmermeister“ gemeint war.
