# Plan für Version 0.42: vier neue Karten, jede Karte in zwei Varianten

Stand: 23.12.2026. **Gebaut als Version 0.42.** Abweichungen vom Vorschlag stehen am Ende. Grundlage ist casual-v0.41. Was es heute gibt, steht in `KARTE-FAIRE-STREIFEN.md`.

## Ziel

1. Vier neue Karten für 2 bis 4 Spieler. Mit Streifen, Kleeblatt, Inseln und Flussland sind es dann acht.
2. Jede Karte gibt es als **Fair** (alle Nationen haben genau dasselbe Land) und als **Zufall** (gleichwertiges, aber anderes Land).
3. An der Spielmechanik ändert sich nichts.

## 1. Was die Recherche ergab

| Fund | Folge für uns |
|---|---|
| Zu Mehrspielerkarten für Colonization gibt es im Forum fast keine Rückmeldungen. | Eine Rangliste „beliebteste Karte“ wäre erfunden. Wir stützen uns auf Lob und Kritik zu einzelnen Karten. |
| Gelobt: erfundene Karibik mit Inseln, die groß genug für Kolonien sind, dahinter Festland mit Gebirge und Pässen ([Thread](https://forums.civfanatics.com/threads/map-fictional-caribbean-style-scenario-map-for-wtp-mod.671053/)) | Vorlage für Karibik und Gebirge |
| Kritik: ein großer Kontinent mit winzigen, nutzlosen Inseln ([Thread](https://forums.civfanatics.com/threads/religion-and-revolution-maps-and-scenarios.447941/)) | Jede Heimatinsel trägt eine echte Kolonie. |
| Kritik: Karten zu groß für kurze Partien, zu viele Dörfer und Schätze ([Seite 2](https://forums.civfanatics.com/threads/mapscript-faireweather-py-for-colonization.293491/page-2), [Seite 3](https://forums.civfanatics.com/threads/mapscript-faireweather-py-for-colonization.293491/page-3)) | Größe und Zahl der Dörfer bleiben wie bei den heutigen Karten. |
| Kritik: Nahrung und Tabak geklumpt, Baumwolle und Zucker selten ([Seite 4](https://forums.civfanatics.com/threads/mapscript-faireweather-py-for-colonization.293491/page-4)) | In der Variante Zufall sind vier Leitwaren gleich häufig. |
| Faire Civ4-Karten geben jedem gleichwertiges Land ([Guide](https://civfanatics.com/civ4/map-scripts-guide)). Exakte Gleichheit finden manche langweilig. | Genau dafür sind die zwei Varianten da. |
| WTP hat 22 Kartendateien. Die zwölf untersuchten bilden echte oder große Kontinente ab, mit bis zu 3600 Landfeldern am Stück. | Als Datei nicht fair und zu groß. Wir übernehmen nur Ideen (West Indies, Central America, New England), keine Kartendaten. |

## 2. Die vier neuen Karten

| Karte | Land | Reiz | Vorbild |
|---|---|---|---|
| **Karibik** | je Nation eine Heimatinsel, eine zweite Insel und kleine Inselchen; im Westen Festland für alle | Schiffe zählen am meisten; Ausbau auf dem Festland | WTP „West Indies“ |
| **Landenge** | je Nation ein Landstück von Meer zu Meer, Hauptstadtplatz im Osten, zweiter Platz im Westen | zwei Ozeane, Wagenweg quer durchs Land; die Fahrt nach Europa dauert im Westen länger | WTP „Central America“ |
| **Gebirge** | schmale Küste, dahinter eine Bergkette mit zwei Pässen je Nation, dann Hochland | Pässe sichern, Straßen bauen, Silber im Hochland | WTP „New England“ |
| **Binnenmeer** | Ring aus Land, in der Mitte Meer mit Europa | alle Häfen liegen sich gegenüber, zu Lande ist jeder erreichbar | Civ4 „Inland Sea“ |

Der Prototyp (nur Landform, nicht im Spiel) ergibt:

| Karte | Größe bei 2 / 3 / 4 Spielern | Landfelder je Nation | Felder bis Europa (Hauptstadt / zweiter Platz) |
|---|---|---|---|
| Karibik | 36×36 / 36×54 / 36×72 | 271, davon rund 130 auf eigenen Inseln | 6 / 7, wird 7 / 7 |
| Landenge | 44×30 / 44×45 / 44×60 | 232 | 8 / 8, wird 7 / 7 |
| Gebirge | 37×30 / 37×45 / 37×60 | 297 mit Bergen | 7 / 7 |
| Binnenmeer | immer 54×44 | 395, wird auf etwa 300 verkleinert | 7 / 7 |

Zum Vergleich: Streifen haben rund 230 Landfelder je Nation, Inseln rund 270.

- **Karibik, Landenge, Gebirge** sind für 2, 3 und 4 Spieler genau gleich, weil die Karte oben und unten zusammenhängt.
- **Binnenmeer** hat wie Kleeblatt und Inseln immer vier Stücke. Zu dritt bleibt eines frei und liegt nicht für alle gleich nah.
- Die Hauptstadt bekommt überall dieselbe Startausstattung wie heute.

## 3. Die zwei Varianten

Auswahl im Raum über die Kartenoption **„Variante“**: *Fair* (Voreinstellung) oder *Zufall*. So bleiben es acht Einträge in der Kartenliste statt sechzehn.

**Fair:** wie heute. Das Land wird in jeder Partie neu gewürfelt und für jede Nation kopiert.

**Zufall:** Jede Nation bekommt dieselben Bausteine, aber anders verteilt.

| Genau gleich | Anders |
|---|---|
| Entfernung nach Europa, Lage der Stadtplätze, Schiffswege, Pässe | Küstenlinie zwischen den Plätzen |
| Nahrung und zwei Fische an der Hauptstadt, Silber, Erz, Holz | welche Nahrung (Mais, Weizen, Kartoffel, Bohnen) |
| Zahl der Hügel, Berge, Wälder, Vorkommen und Gerüchte | wo sie liegen |
| Zahl der Dörfer und Abstand des ersten Dorfs | Lage der übrigen Dörfer |
| Zahl der Vorkommen der Leitware | **Leitware: Tabak, Zuckerrohr, Baumwolle oder Pelze**, je Nation eine andere, mit passendem Gelände |

Höchstens 10 % Unterschied: Landfläche, fruchtbares Land, Flussfelder, Nahrung am zweiten Platz.

- **Warum nicht frei würfeln?** Geprüft mit 160 Inseln: Von 80 frei gewürfelten passten nie vier ausreichend zusammen (die Zahl der Hügel lag zwischen 23 und 55). Deshalb bekommt jede Nation denselben Vorrat, der nur gemischt wird.
- **Leitwaren:** Die Rohwaren kosten in Europa gleich viel (3 bis 4). Zigarren, Tuch und Mäntel kosten 8 bis 9, Rum 10 bis 11. Die Zuckernation bekommt dafür einen kleinen Ausgleich, dessen Höhe wir beim Bauen ausrechnen.

## 4. Technik und Risiken

- Alles steckt in `Assets/Python/CasualMapCore.py` und vier kleinen Skripten in `PrivateMaps`. Die DLL erkennt jede Karte mit „Casual_“ im Namen und belegt die Plätze von selbst; geplant ist keine DLL-Änderung.
- **Landenge:** Schiffe, die aus Europa kommen, müssen am richtigen Ozean auftauchen. Im Westen dauert die Fahrt doppelt so lange (4 statt 2 Grundrunden). Das zuerst im Spiel prüfen.
- **Binnenmeer:** Europa in der Mitte gab es noch nie. Prüfen: Ankunft der Schiffe, Landung der Königstruppen.
- **Karibik:** Ein Stamm lebt auf dem Festland und ist nur per Schiff erreichbar. Prüfen, ob die KI-Nation und der Siedlungsplan damit klarkommen.
- **Gebirge:** Die Pässe müssen in jeder Karte offen sein.
- **Zufall:** Die heutige Prüfung „0 Felder Unterschied“ gilt hier nicht mehr. An ihre Stelle tritt ein Vergleich der Vorräte je Nation, der ins Log schreibt.

## 5. Arbeitspakete

| Paket | Inhalt | Fertig, wenn |
|---|---|---|
| A | Option „Variante“ und Mischverfahren, zuerst auf Streifen und Inseln | Vorräte gleich, Grenze 10 % eingehalten; Fair bleibt Feld für Feld wie in 0.41 |
| B | Gebirge, dann Karibik | Prüfungen unten |
| C | Landenge, dann Binnenmeer | Prüfungen unten, Ankunft aus Europa im Spiel gesehen |
| D | Zufall auf allen acht Karten | Prüfungen unten |
| E | Texte Deutsch und Englisch, Anleitung, Änderungsliste | – |

**Prüfungen:** ohne Spiel 8 Karten × 2 Varianten × 2, 3 und 4 Nationen × 25 Würfe = 1200 Karten. Im Spiel jede neue Karte in beiden Varianten einmal starten und ansehen. Dann LAN-Dauertest mit drei Fenstern, 100 Runden je neuer Karte und mindestens zwei Läufe mit Zufall, ohne OOS.

## 6. So wurde es gebaut (Abweichungen)

- **Dörfer** liegen auch bei Zufall für alle an denselben Stellen. So bleibt der Weg zu den Ureinwohnern gleich. Dafür sind die möglichen Dorfplätze in jedem Stück Land flache Felder ohne Ressource. Offline nachgerechnet: gleich viele Dörfer in 384 von 384 Partien, in 2 davon liegt ein Dorf an anderer Stelle.
- **Erz** ist nicht je Nation verschieden, sondern folgt überall derselben Regel (Eisen am Hügel, sonst Erzgestein).
- **Zucker-Ausgleich:** Bei der Zuckernation ist nur jede zweite Handelsressource Zucker, bei den anderen sind zwei von drei die Leitware.
- **Nahrung an den Kolonieplätzen** ist bei Zufall gleich statt „höchstens 10 % Unterschied“ (in 5 von 384 Proben blieben 1 bis 3 Nahrung Unterschied).
- **Kartengrößen** (Breite × Höhe bei 2 / 3 / 4 Spielern): Karibik 37 × 36 / 54 / 72, Landenge 49 × 30 / 45 / 60, Gebirge 35 × 30 / 45 / 60, Binnenmeer immer 48 × 44.
