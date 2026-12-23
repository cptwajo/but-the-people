# Faire Karten (Casual)

Acht Kartenskripte für faire Partien unter Freunden (vier seit 0.41, vier neue seit 0.42). Jede Karte gibt es in zwei Varianten, Auswahl im Raum über **„Variante“**:

- **Fair (gleiches Land)**, Voreinstellung: Das Skript baut in jeder Partie ein neues Stück Land und kopiert es für jede Nation, mit gleicher Küste, gleichem Gelände, gleichen Wäldern, Flüssen, Ressourcen und Gerüchten (verlorene Städte).
- **Zufall (ähnliches Land)**, seit 0.42: Jede Nation bekommt anderes Land aus denselben Bausteinen. Siehe „Die Variante Zufall“.

| Karte | Form | Kolonieplätze je Nation | Europa |
|---|---|---|---|
| **Casual_Faire_Streifen** | gleiche Landstreifen übereinander, im Westen verbunden | 2 an der Küste | im Osten |
| **Casual_Kleeblatt** | vier Blätter, die Stiele treffen sich in der Mitte (Landweg) | 2 an der Außenküste | im Westen und im Osten |
| **Casual_Inseln** | vier rundliche Inseln, dazwischen Meer: zum Nachbarn nur per Schiff | 2 an der Außenküste | im Westen und im Osten |
| **Casual_Flussland** | je Nation ein Flussnetz mit Kanälen, ein Feld breit | 3, alle per Schiff erreichbar: 1 an der Küste, 2 im Landesinneren | im Osten |
| **Casual_Gebirge** (0.42) | schmale Küste, dahinter eine Bergkette mit zwei Pässen je Nation, dann Hochland mit weiterem Silber | 2 an der Küste | im Osten |
| **Casual_Karibik** (0.42) | je Nation eine Heimatinsel, eine zweite Insel und Inselchen; im Westen Festland für alle | 1 auf jeder der beiden Inseln | im Osten |
| **Casual_Landenge** (0.42) | Land von Meer zu Meer, Ureinwohner in der Mitte | Hauptstadtplatz im Osten, zweiter Platz im Westen | im Osten; im Westen auch, aber doppelt so lange Fahrt |
| **Casual_Binnenmeer** (0.42) | Ring aus Land um ein Meer, jeder Nachbar auch zu Lande erreichbar | 2 am Binnenmeer | in der Kartenmitte |

## Die Variante Zufall

| Für alle gleich | Je Nation anders |
|---|---|
| Lage der Kolonieplätze, Weg nach Europa, Pässe | Küstenlinie zwischen den Plätzen |
| Startausstattung am Hauptstadtplatz, Nahrung an den Plätzen (selten 1 bis 3 Unterschied) | welche Nahrungsressource (Mais, Weizen, Kartoffeln, Bohnen) |
| Zahl der Hügel, Berge, Wälder, Flusskanten, Ressourcen und Gerüchte | wo sie liegen |
| Zahl der Dörfer und ihre Plätze | – |
| Zahl der Handelsressourcen | **Leitware:** Tabak, Baumwolle, Zucker oder Pelze, mit passendem Gelände |

- Die Landfläche weicht um höchstens 8 von rund 230 bis 340 Feldern ab.
- **Leitware:** Zwei von drei Handelsressourcen außerhalb der Hauptstadt sind die Leitware der Nation, der Rest mischt sich aus den anderen. Bei Zucker ist es nur jede zweite, weil Rum in Europa etwa 2 Gold mehr bringt als Zigarren, Tuch und Mäntel.
- Die Pelz-Nation hat am Hauptstadtplatz zwei Pelzvorkommen (Hirsch) statt Pelz und Handelsressource.
- Hat ein Gerücht bei einer Nation keinen Platz, fällt es bei allen weg.
- Direkt neben den Kolonieplätzen liegt bei niemandem ein Gerücht.

## Die Größe bestimmt die Zahl der Spieler

| Größe | Kolonialmächte | Stämme | belegte Plätze |
|---|---|---|---|
| Winzig, **Klein** | 2 | 4 | 6 |
| **Standard** | 3 | 6 | 9 |
| **Groß** und darüber | 4 | 8 | 12 |

- **Das Spiel belegt die Plätze selbst** (seit 0.41), sobald Karte oder Größe gewählt ist: vorn die Plätze für Menschen („Offen“), dahinter die KI-Plätze für die Stämme, der Rest ist geschlossen. Alle Menschen stehen in **Fraktion 1**, auch wer später beitritt. Ändern geht weiter von Hand; erst ein Wechsel der Karte oder der Größe belegt neu.
- Jede Nation hat immer gleich viel eigenes Land und **zwei Stämme**, egal ob zwei, drei oder vier spielen.
- **Eigene Teams:** Wer beitritt, kommt immer in Fraktion 1, auch wenn der Gastgeber selbst eine andere gewählt hat. Verteilt die Fraktionen deshalb erst, wenn alle im Raum sind.
- **Zurück auf eine normale Karte:** Öffnet sich der Raum gleich mit einer fairen Karte, bleiben beim Wechsel auf eine andere Karte die KI-Plätze und geschlossenen Plätze stehen. Prüft dann die Plätze von Hand.
- **Fehlt ein Mitspieler**, kann der Gastgeber dessen Platz auf „KI“ stellen: Die KI spielt dann als Kolonialmacht mit. Sie steht wie die Menschen in Fraktion 1, ist also Teammitglied. Soll sie Gegner sein, gebt ihr eine andere Fraktion.
- Einen freien Platz ohne Mitspieler schließt das Spiel beim Start. Dann gibt es eine Kolonialmacht weniger; ihre beiden Stämme verteilen sich reihum auf die anderen.
- Wechselt der Gastgeber auf eine andere Karte, stehen die Plätze wieder wie vorher.
- **Kleeblatt, Inseln und Binnenmeer haben immer vier Stücke Land.** Zu dritt bleibt eines frei, zu zweit bleiben zwei frei: dort gibt es weder Stämme noch Silber noch Startausstattung. Zu dritt liegt das freie Stück nicht für alle gleich nah.
- Mehr als vier Kolonialmächte gehen auf diesen Karten nicht mehr. Die Kartenoptionen „Streifengröße“ und „Kolonialmächte“ sind entfallen; ein Streifen ist immer 15 Reihen hoch (bis 0.40 „Mittel“).

## So ist das Land gebaut

Gilt für beide Varianten, wenn nichts anderes dabeisteht.

- **Europa ist für alle gleich weit:** von den Kolonieplätzen an der Küste 7 Felder, von den beiden Plätzen im Flussland 14. Afrika und Port Royal erreicht man aus jeder Europa-Zone. Die Fahrzeit ist überall gleich, außer an der Westküste der Landenge: dort dauert sie für jede Nation doppelt so lange.
- **Vorbereitete Plätze**, mindestens 6 Reihen auseinander; vor dem Hauptstadtplatz starten die Schiffe. Jeder Platz hat
  - flaches, fruchtbares Land (Grasland oder fruchtbare Ebene) direkt am Wasser,
  - daneben 2 fruchtbare Ebenen und 2 Grasland ohne Wald, dazu einen bewaldeten Hügel (erst Holz, später Erz),
  - mindestens 5 Waldfelder im Umkreis von 2 Feldern (der Hügel zählt mit),
  - eine Nahrungsressource im Wasser und eine an Land (wo das Gelände es erlaubt),
  - keinen Sumpf und keine Berge in der Nähe.
- **Silber am Hauptstadtplatz** (seit 0.28): Am Hauptstadtplatz liegt im Stadtradius, zwei Felder landeinwärts, immer ein Hügel mit Silbervorkommen. Jede Nation kann also mit ihrer ersten Stadt Silber schürfen.
- **Startausstattung am Hauptstadtplatz** (seit 0.29): Im Stadtradius liegen immer 2 Fische, eine Nahrungsressource an Land, Holz (Bauholz-Ressource im Wald), Erz (Eisen am Hügel, sonst Erzgestein), Pelze (Hirsch im Wald, sonst Dickhornschaf) und genau eine Handelsressource: Tabak oder Zuckerrohr, nie beides (Zuckerrohr braucht Savanne, daher meist Tabak). In der Variante Zufall ist es die Leitware der Nation. Wo das Gelände nicht passt, macht die Karte ein Feld im äußeren Ring passend (Grasland, Wald), bei allen Nationen gleich.
- **Ureinwohner im Hinterland:** Jede Nation hat ihre beiden Stämme mit eigenem Land hinter sich. Dörfer entstehen ohne Würfel, bei allen an denselben Stellen: das erste Dorf 6 Felder von einem Kolonieplatz, die anderen mindestens 2 Spalten vom Kolonistenland entfernt.
- **Streifen und Flussland** haben oben und unten keinen Rand: Niemand sitzt in einer Ecke. Das gilt auch für Gebirge, Karibik und Landenge. **Kleeblatt, Inseln und Binnenmeer** sind an beiden Mittelachsen gespiegelt.
- **Flussland:** Die Kanäle sind Küstengewässer, dort fährt jedes Schiff. Im Westen bleibt das Land zusammenhängend, Wagen kommen also überall hin.
- **Gebirge:** Die Kette ist geschlossen bis auf zwei Pässe je Nation, Reihe 6 und 12 des Streifens, auf Höhe der beiden Kolonieplätze. Im Hochland liegt mindestens ein weiteres Silbervorkommen.
- **Karibik:** Ein Stamm lebt auf der Heimatinsel, der andere auf dem Festland, also nur per Schiff erreichbar.
- **Landenge:** Der Siedlungsplan sucht nur im Umkreis von 12 Feldern um die Hauptstadt und schlägt den Platz an der Westküste deshalb nicht vor. Im Unabhängigkeitskrieg können die Königstruppen aus beiden Meeren kommen, bei allen Nationen gleich.
- **Arbeitsradius:** Städte bewirtschaften immer 2 Felder rund um sich (24 Felder). Die vorbereiteten Plätze liegen so weit auseinander, dass sich Nachbarstädte kein Feld teilen.

## Einstellungen für die Partie

- **Benutzerdefiniertes Spiel** (im Mehrspieler: Neues Spiel), Karte wählen, dann die Größe nach der Zahl der Spieler. Das ganze Einstellungsblatt für die Koop-Partie steht in `MEHRSPIELER.md`.
- Die Spielgeschwindigkeit (Casual S, M oder L) hat mit der Größe nichts zu tun: Auf jeder Karte spielt sich S wie M, nur kürzer, und L wie M, nur länger.
- Seit 0.9 kommt jeder Stamm nur einmal vor, und es gibt nur friedliche Stämme (18 von 31).
- Im Einzelspieler besetzt das Spiel die übrigen Kolonialmächte und die Stämme mit der KI. Es füllt KI-Plätze zuerst mit Ureinwohnern, der Rest sind Kolonialmächte.
- Passen Kolonialmächte und Stämme nicht zusammen, bricht das Skript nicht ab: Die Stämme gehen reihum an die Nationen. In `PythonDbg.log` steht dann eine Zeile „WARNING …“. Alle Zeilen der Karte beginnen dort mit „Casual map“.
- Empfohlen dazu: Option **Ureinwohner im Landesinneren** und **Fairer Start**.

## Was nicht ganz gleich sein kann

- Welcher Stamm wo lebt, entscheidet das Spiel. Stämme unterscheiden sich (Lehrberufe, Laune).
- Wer auf welchem Stück Land startet, wird ausgelost.
- Spätere Ereignisse und Würfe im Spiel sind für jeden anders.

## Im Spiel getestet

Stand 0.42 (Build 1520), Casual S, drei Fenster auf einem PC im LAN-Modus, wie bei 0.41 mit einer Prüf-DLL:

| Karte | Variante | Größe | Kolonialmächte | Runden | Abweichungen |
| --- | --- | --- | --- | --- | --- |
| Karibik | Zufall | Groß | 3 Menschen, 1 KI | 101 | keine |
| Landenge (noch 3 Felder schmaler) | Zufall | Groß | 3 Menschen | 101 | keine |
| Binnenmeer | Zufall | Standard | 3 Menschen | 101 | keine |
| Gebirge | Zufall | Standard | 3 Menschen | 136 | keine |
| Landenge | Fair | Standard | 3 Menschen | 101 | keine |

- Die ersten drei Läufe nutzten Zwischenstände der Karten. Danach kamen gleiche Dorfplätze bei Zufall, die breitere Landenge und andere Stammeszentren am Binnenmeer dazu. Gebirge und Landenge (Fair) liefen mit dem Endstand.
- Karibik, Gebirge und Binnenmeer in Fair mit dem Endstand nur gestartet: alle Stücke gleich, Dörfer jeder Nation an gleicher Stelle, keine Python-Fehler.
- Ohne Spiel gerechnet: 1200 Karten (8 Karten × 2 Varianten × 2, 3 und 4 Nationen × 25 Zufallswerte), 1199 ohne Beanstandung. Auf einer Landenge (Zufall) hatte ein Hauptstadtplatz 3 statt 4 Waldfelder. Fair auf den vier alten Karten ist gleich wie in 0.41, außer auf 3 von 120 Karten, auf denen das Erz fehlte.
- Dorfwahl des Spiels nachgerechnet: bei Zufall gleich viele Dörfer je Nation in 384 von 384 Partien, in 2 davon ein Dorf an anderer Stelle.
- Nicht geprüft: mehrere echte PCs, ganze Partien, der Unabhängigkeitskrieg auf den neuen Karten, Zufall auf den vier alten Karten im Spiel.

Stand 0.41 (Build 1510), Casual S, drei Fenster auf einem PC im LAN-Modus. Eine Prüf-DLL spielt selbst, schickt zufällige Spielerbefehle und vergleicht jede Runde den ganzen Spielzustand der drei Fenster.

| Karte | Größe | Kolonialmächte | Runden | Abweichungen |
| --- | --- | --- | --- | --- |
| Flussland | Standard | 3 Menschen | 105 | keine |
| Kleeblatt | Groß | 3 Menschen, 1 KI | 105 | keine |
| Kleeblatt | Groß | 3 Menschen, 1 KI | 124, mit Wiedereinstieg in Runde 109 | keine |
| Vier Inseln | Standard | 3 Menschen | 106 | keine |
| Faire Streifen | Groß | 3 Menschen, 1 KI | 106 | keine |

- Start in jeder Partie: Plätze und Fraktion 1 richtig belegt, alle Dörfer auf allen drei Fenstern gleich, jede Nation mit gleich vielen Dörfern an gleicher Stelle.
- Ein erster Lauf auf Flussland stürzte in Runde 36 ab. Der Fehler steckte auch in 0.40 und ist behoben (CHANGELOG, „Absturz in der Einheitenschleife“).
- Ohne Spiel gerechnet: 300 Karten (4 Karten × 2, 3 und 4 Nationen × 25 Zufallswerte), alle mit gleichen Startbedingungen und Schiffswegen zu jedem Stadtplatz.
- Nicht geprüft: mehrere echte PCs, Casual M und L über eine ganze Partie, der Unabhängigkeitskrieg auf den neuen Karten.

Ältere Prüfungen der Karte „Faire Streifen“ (bis 0.40):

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

- Variante Fair: „0 plots differ between the pieces“, alle Stücke sind gleich;
- Variante Zufall: Zeilen „parts: …“ mit dem Vorrat jeder Nation (Land, Hügel, Wälder, Ressourcen, Nahrung an den Plätzen). Liegt etwas mehr als 10 % auseinander, steht dort „WARNING“;
- je Platz die Nahrung im Umkreis und die Entfernung nach Europa;
- wie viele Felder für Dörfer frei sind.
