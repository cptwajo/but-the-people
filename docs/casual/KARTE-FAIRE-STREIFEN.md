# Karte „Faire Streifen“ (Casual)

Ein Kartenskript für faire Partien unter Freunden. Jede Partie ist neu gewürfelt, aber für alle Kolonialmächte gleich.

## So ist die Karte gebaut

- **Ein Streifen pro Kolonialmacht.** Das Skript würfelt einen Landstreifen und kopiert ihn für jede Nation: gleiche Küste, gleiches Gelände, gleiche Wälder, Flüsse, Ressourcen und Gerüchte (verlorene Städte).
- **Europa im Osten**, für alle gleich weit: von den Kolonieplätzen 7 Felder bis zur Europa-Zone.
- **Drei vorbereitete Küstenplätze** pro Streifen. Jeder Platz hat
  - flaches, fruchtbares Land (Grasland oder fruchtbare Ebene) direkt am Meer,
  - drei Meeresfelder davor (Hafen, Fisch),
  - daneben 2 fruchtbare Ebenen und 2 Grasland ohne Wald, dazu einen bewaldeten Hügel (erst Holz, später Erz),
  - eine Nahrungsressource im Wasser und eine an Land (wo das Gelände es erlaubt),
  - keinen Sumpf und keine Berge in der Nähe.
- **Nord-Süd verbunden:** Die Karte hat oben und unten keinen Rand. Jede Nation hat zwei Nachbarn, niemand sitzt in einer Ecke.
- Zwischen den Streifen liegt eine Meerenge (3 Felder). Im Westen verbindet eine schmale Landbrücke die Streifen.
- **Ureinwohner im Westen:** Jeder Streifen hat sein eigenes Ureinwohner-Land. Dörfer entstehen nur dort, nicht auf den Kolonieplätzen, und ohne Würfel: Jeder Streifen hat dieselben Dörfer an denselben Stellen zum Ausbilden und Handeln.

## Einstellungen für die Partie

- **Benutzerdefiniertes Spiel** (im Mehrspieler: Neues Spiel), Karte **Casual_Faire_Streifen**.
- **Streifengröße** (Kartenoption): Klein, Mittel, Groß (Standard) oder Riesig. Sie bestimmt, wie viel Land jede Nation bekommt.
- **Größe** (die normale Kartengröße) bestimmt hier nur, wie viele Ureinwohner-Stämme das Spiel anlegt. Das Spiel füllt die offenen KI-Plätze zuerst mit Ureinwohnern, der Rest sind Kolonialmächte:

| Größe | Stämme | Plätze offen lassen (Menschen + KI) | ergibt |
|---|---|---|---|
| Winzig | 3 | 6 | 3 Kolonialmächte, je 1 Stamm |
| Klein | 4 | 8 (einen Platz schließen) | 4 Kolonialmächte, je 1 Stamm |
| Klein | 4 | 6 | 2 Kolonialmächte, je 2 Stämme |
| Groß | 9 | 12 | 3 Kolonialmächte, je 3 Stämme |
| Riesig | 12 | 16 | 4 Kolonialmächte, je 3 Stämme |

- Fair ist es, wenn die Zahl der Stämme durch die Zahl der Kolonialmächte teilbar ist. Für vier Spieler: **Größe Klein, 8 Plätze offen, Streifengröße Groß**.
- Die Kartenoption „Kolonialmächte (falls nicht erkannt)“ gilt nur, wenn das Spiel die Zahl beim Kartenbau nicht kennt.
- Empfohlen dazu: Option **Ureinwohner im Landesinneren** und **Fairer Start**.

## Was nicht ganz gleich sein kann

- Welcher Stamm wo lebt, entscheidet das Spiel. Stämme unterscheiden sich (Lehrberufe, Laune).
- Wer in welchem Streifen startet, wird ausgelost.
- Spätere Ereignisse und Würfe im Spiel sind für jeden anders.

## Im Spiel getestet

- Klein mit 4 Kolonialmächten und 4 Stämmen, Streifen Groß: alle Streifen gleich, je 12 Dörfer an denselben Stellen, alle Schiffe 3 Felder vor dem mittleren Platz.
- Winzig mit 3 + 3, Streifen Riesig: je 16 Dörfer, alle gleich.
- Normal mit 5 Kolonialmächten und 7 Stämmen: Land gleich, Dörfer verschieden (7 lässt sich nicht auf 5 verteilen).

## Prüfen

Das Skript schreibt beim Kartenbau in `PythonDbg.log` (Ordner `Eigene Dateien\My Games\civilization iv colonization\Logs`):

- „0 plots differ between the bands“: alle Streifen sind gleich;
- je Platz die Nahrung im Umkreis und die Entfernung nach Europa;
- wie viele Felder für Dörfer frei sind.
