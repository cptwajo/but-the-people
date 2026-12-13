# Karte „Faire Streifen“ (Casual)

Ein Kartenskript für faire Partien unter Freunden. Jede Partie ist neu gewürfelt, aber für alle Kolonialmächte gleich.

## So ist die Karte gebaut

- **Ein Streifen pro Kolonialmacht.** Das Skript würfelt einen Landstreifen und kopiert ihn für jede Nation: gleiche Küste, gleiches Gelände, gleiche Wälder, Flüsse, Ressourcen und Gerüchte (verlorene Städte).
- **Europa im Osten**, für alle gleich weit: von den Kolonieplätzen 7 Felder bis zur Europa-Zone.
- **Drei vorbereitete Küstenplätze** pro Streifen. Jeder Platz hat
  - flaches, fruchtbares Land (Grasland oder fruchtbare Ebene) direkt am Meer,
  - drei Meeresfelder davor (Hafen, Fisch),
  - einen Hügel, ein bis zwei Waldfelder und gutes Ackerland im Umkreis,
  - eine Nahrungsressource im Wasser und eine an Land (wo das Gelände es erlaubt),
  - keinen Sumpf und keine Berge in der Nähe.
- **Nord-Süd verbunden:** Die Karte hat oben und unten keinen Rand. Jede Nation hat zwei Nachbarn, niemand sitzt in einer Ecke.
- Zwischen den Streifen liegt eine Meerenge (3 Felder). Im Westen verbindet eine schmale Landbrücke die Streifen.
- **Ureinwohner im Westen:** Jeder Streifen hat sein eigenes Ureinwohner-Land. Dörfer entstehen nur dort, nicht auf den Kolonieplätzen. So hat jeder dieselben Dörfer in gleicher Entfernung zum Ausbilden und Handeln.

## Einstellungen für die Partie

- **Benutzerdefiniertes Spiel** (im Mehrspieler: Neues Spiel), Karte **Casual_Faire_Streifen**.
- **Kartengröße** bestimmt die Streifengröße: Winzig bis Gigantisch.
- **Anzahl Ureinwohner = Anzahl Kolonialmächte** (oder genau doppelt so viele). Dann sind auch die Dörfer in allen Streifen gleich. Bei einer anderen Zahl teilen sich die Stämme nicht gleichmäßig auf, und die Dörfer unterscheiden sich.
- Die Zahl der Streifen richtet sich nach der Zahl der Kolonialmächte. Die Kartenoption „Kolonialmächte (falls nicht erkannt)“ gilt nur, wenn das Spiel die Zahl beim Kartenbau nicht kennt.
- Empfohlen dazu: Option **Ureinwohner im Landesinneren** und **Fairer Start**.

## Was nicht ganz gleich sein kann

- Welcher Stamm wo lebt, entscheidet das Spiel. Stämme unterscheiden sich (Lehrberufe, Laune).
- Wer in welchem Streifen startet, wird ausgelost.
- Spätere Ereignisse und Würfe im Spiel sind für jeden anders.

## Prüfen

Das Skript schreibt beim Kartenbau in `PythonDbg.log` (Ordner `Eigene Dateien\My Games\civilization iv colonization\Logs`):

- „0 plots differ between the bands“: alle Streifen sind gleich;
- je Platz die Nahrung im Umkreis und die Entfernung nach Europa;
- wie viele Felder für Dörfer frei sind.
