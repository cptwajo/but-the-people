# Colonization Casual – Plan

Stand: 12.12.2026. Exportiert aus dem Planungsdokument in Claude Docs; neue Entscheidungen werden hier gepflegt.

## Vision

Eine Koop-Partie zu viert, jeder mit eigener Nation und frei gewähltem Anführer, dauert von der Landung bis zur Unabhängigkeit 3 bis 4 Stunden, also einen Spieleabend. Das Spiel bietet mehr Wege als das Original-Colonization, aber nur einen Bruchteil der Warenketten großer Mods: rund 25 Waren statt 16 im Original und 63 in BTP. Silber bleibt im Spiel.

Fünf Grundsätze leiten jede Entscheidung:

- **Kurz:** rund 160 Runden, im Schnitt etwa eine Minute pro Runde.
- **Überschaubar:** Jede Ware hat eine klare Kette und einen Grund, sie herzustellen.
- **Frei:** Experten, Handelswege und der Weg zur Unabhängigkeit hängen nicht an den Ureinwohnern oder an einer einzigen Strategie.
- **Lebendig:** Aufträge der Krone, Marktschwankungen und Ereignisse verlangen alle paar Runden eine echte Entscheidung.
- **Koop zuerst:** Ihr spielt zu viert gegen die Krone, nicht gegeneinander, und alle starten unter gleichen Bedingungen.

## Unser Spielablauf heute

Die meiste Zeit geht heute für Erkunden, Pendeln nach Europa und fehlende Experten drauf, nicht für Entscheidungen.

| Schritt heute | Was bremst | Lösung in der Mod |
| --- | --- | --- |
| Ganze Karte erkunden, dann neu laden | Eine Partie wird zweimal begonnen; das Erkunden kostet Zeit ohne Spannung | Startoption „Aufgedeckte Karte“: Die ganze Karte ist von Beginn an sichtbar, ihr plant die Gründungsorte gemeinsam. Wer mehr Entdeckung will, wählt „Bekannte Küste“ oder spielt ohne Option. |
| Ohne Ureinwohner spielen | Experten für Tabak, Baumwolle, Zucker, Indigo, Kaffee sowie Fallensteller gibt es in BTP **nicht in Europa zu kaufen**, sie lernen ihr Handwerk nur bei Ureinwohnern | Vier Wege zu diesen Experten, die mit und ohne Ureinwohner funktionieren (siehe „Ureinwohner: beide Wege“). |
| Gründungsort ansteuern, zurück nach Europa, Siedler holen, wieder zurück | Viele Runden reines Hin- und Herfahren | „Auswandererschiff“: In Europa gekaufte oder rekrutierte Siedler werden gegen eine Gebühr automatisch in eine gewählte Hafenkolonie gebracht. Die Überfahrt nach Osten dauert 1 statt 2 Runden. |
| 2–3 Städte pro Spieler, Reichtum, Universitäten | Funktioniert, dauert aber lange | Bleibt der Kern. Wachstum und Bauzeiten werden mit der neuen Spielgeschwindigkeit verkürzt. |
| Weise Staatsmänner und Soldaten kaufen, ausbilden | Das Endspiel zieht sich bis zur Revolution | Die Unabhängigkeit ist früher möglich, die königliche Armee ist kleiner (BTP hat dafür schon die Option „Kleineres Königliches Expeditionskorps“), der Krieg läuft in wenigen festen Wellen. |

## Faire Bedingungen für vier Spieler

Heute startet Portugal mit einem Schiff mit 4 Laderaum, fünf andere Nationen nur mit 2. Außerdem beeinflussen sich die Europapreise der Spieler gegenseitig.

| Nation | Startschiff | Laderaum | Züge | Weitere Starteinheiten |
| --- | --- | --- | --- | --- |
| Portugal | Karacke | 4 | 4 | Späher |
| Spanien | Caravela Redonda | 3 | 5 | Konquistador, Kolonist, Missionar |
| Niederlande | Fleute | 3 | 4 | Zimmermann, Kolonist |
| England | Karavelle | 2 | 5 | Kolonist, Prediger |
| Frankreich | Karavelle | 2 | 5 | Jäger, Missionar |
| Dänemark | Karavelle | 2 | 5 | Fischer, Kolonist |
| Schweden | Karavelle | 2 | 5 | Bauer, Kolonist |
| Russland | Karavelle | 2 | 5 | Jäger, Handelsexperte |

Die Maßnahmen:

- **Fairer Start** (Standard: an): Alle Nationen starten mit demselben Schiff mit 3 Laderaum und 5 Zügen (Caravela Redonda), zwei Kolonisten und einer nationstypischen Spezialeinheit. Datei: `Assets/XML/Civilizations/CIV4CivilizationInfos.xml`.
- **Getrennte Märkte:** Jede Nation hat in BTP schon einen eigenen König mit eigenen Preisen. Verkauft ein Spieler, wirken aber 25 % der Menge auf die Preise der anderen (`CvGame::changeYieldBoughtTotal`). `EUROPE_MARKET_CORRELATION_PERCENT` in `Assets/XML/GlobalDefinesAlt.xml` geht von 25 auf 0.
- **Freie Anführerwahl:** `GAMEOPTION_LEAD_ANY_CIV` existiert; wird standardmäßig eingeschaltet.
- **Aufgedeckte Karte:** Neue Spieloption. Spieloptionen sind in `Project Files/DLLSources/CvEnums.h` als feste Liste hinterlegt → kleiner C++-Eingriff plus Python (`CyPlot.setRevealed` ist nach Python exportiert).

## Ureinwohner: beide Wege

Beide Spielweisen bleiben wählbar: mit oder ohne Ureinwohner. Mit Ureinwohnern sorgt die neue Option „Ureinwohner im Landesinneren“ dafür, dass ihre Dörfer nicht mehr die besten Küstenplätze besetzen (C++, Startplatz-Suche `CvPlayer::findStartingPlot` in `CvPlayer.cpp`).

Tabakpflanzer und die anderen Kolonialexperten kommen auf vier Wegen:

| Weg | Mit Ureinwohnern | Ohne Ureinwohner | Umsetzung |
| --- | --- | --- | --- |
| Bei Ureinwohnern lernen | ja | – | vorhanden |
| In Europa kaufen | ja | ja | Heute `iEuropeCost` = -1. Neuer Preis z. B. 1200 Gold wie beim Pelzhändler; `Assets/XML/Units/CIV4UnitInfos.xml` |
| Lernen durch Arbeit | ja | ja | In BTP vorhanden (`LBD_*` in `GlobalDefinesAlt.xml`): Ein freier Kolonist wird nach mindestens 30 Runden im Beruf mit wachsender Chance zum Experten. Für Casual auf 10 Runden senken (`LBD_PRE_ROUNDS_FREE`) |
| In der Schule ausbilden | ja | ja | Ob Kolonialexperten lehren dürfen, in `CIV4UnitInfos.xml` prüfen (`iTeachLevel`) |

Betroffene Experten mit `iEuropeCost` = -1: Tabak-, Baumwoll-, Indigo-, Zucker-, Kaffee-, Roter-Pfeffer-Pflanzer, Koka- und Ahornsirup-Sammler, Robbenjäger, Fallensteller.

## Partien in 3–4 Stunden

Ziel sind rund 160 Runden statt der 225 auf BTPs schnellster Geschwindigkeit. Die Minuten pro Runde sind eine Schätzung und werden in der ersten Testpartie gemessen.

| Spielphase | Runden | Minuten pro Runde (Schätzung) | Zeit |
| --- | --- | --- | --- |
| Landung und erste Kolonien | 1–40 | 0,5 | ca. 20 min |
| Ausbau auf 2–3 Kolonien pro Spieler | 41–110 | 1 | ca. 70 min |
| Wohlstand, Universität, Staatsmänner | 111–140 | 1,5 | ca. 45 min |
| Revolution und Unabhängigkeitskrieg | 141–160 | 2,5 | ca. 50 min |

| Stellschraube | Heute in BTP | Vorschlag | Datei |
| --- | --- | --- | --- |
| Spielgeschwindigkeit „Casual“ | Schnellste Stufe `GAMESPEED_TAC_QUICK`: 225 Runden, 75 % | 160 Runden; Wachstum, Ausbildung, Bau, Gründerväter 50 %; 2 Jahre pro Runde | `CIV4GameSpeedInfo.xml` |
| Kartengröße | 7 Größen von 22×36 bis Gigantisch | „Standard“ (40×64) für 4 Spieler | `CIV4WorldInfo.xml` |
| Überfahrt nach Europa | Osten 2, Westen 4 Runden | Osten 1, Westen 2 | `CIV4EuropeInfo.xml` |
| Startbedingungen | Leichteste Stufe `HANDICAP_PILGRIM`: 1000 Gold | Stufe „Casual“: 2000 Gold, je ein zusätzlicher Späher und Arbeiter | `CIV4HandicapInfo.xml` |
| Königliche Armee | `GAMEOPTION_REDUCED_REF` aus | standardmäßig an; Angriffswellen kleiner | `CIV4GameOptionInfos.xml`, `CIV4HandicapInfo.xml` |
| Schwelle zur Unabhängigkeit | noch nicht gefunden (vermutlich C++) | früher erreichbar, z. B. 50 % Rebellen | prüfen |

Hinweis: Neue Spielgeschwindigkeiten oder Schwierigkeitsstufen könnten im C++-Code oder in anderen XML-Dateien referenziert sein (z. B. `CultureLevelInfos` laut Kommentar in `CIV4GameSpeedInfo.xml`). Alternativ die vorhandene Stufe `GAMESPEED_TAC_QUICK` bzw. `HANDICAP_PILGRIM` direkt anpassen.

## Mehr Dynamik

BTP bringt schon 467 Ereignis-Auslöser aus We The People mit; darauf bauen sechs Systeme auf.

| System | Wie es sich anfühlt | Umsetzung |
| --- | --- | --- |
| Aufträge der Krone | „Liefert 100 Zucker in 10 Runden“: Belohnung Gold, Experte oder Steuersenkung; bei Scheitern steigt die Steuer | BTP kennt Aufträge pro Ware; häufiger auslösen, als Koop-Aufträge formulieren (XML, Python) |
| Marktzyklen | Eine Ware boomt oder bricht ein, angekündigt 3 Runden vorher | Preisereignisse in Europa, Ankündigung in der Rundenübersicht (XML, Python, etwas C++) |
| Silberrausch | Silberminen bringen schnell Geld, erschöpfen sich, drücken den Preis | Silber aus WTP zurückholen, Erschöpfung und Preisverfall (XML, C++) |
| Gemeinsame Meilensteine | „Erste Universität“, „1000 Glocken“: Bonus für alle Spieler | Errungenschaften (`CIV4AchieveInfos.xml`) um Koop-Belohnungen erweitern |
| Ereignisse mit Wahl | Sturm, Missernte, Flüchtlinge, Schmuggler | Aus den 467 Auslösern auswählen, Häufigkeit in der Spielmitte erhöhen (XML) |
| Rivalen und Piraten | KI-Kolonialmacht konkurriert; Piraten ab der Ausbauphase | Vorhandene KI und Piraten, Schwierigkeitsstufe (XML) |

**Stand 0.24 (16.12.2026):** Silber endet nach 60–80 % der geplanten Runden, automatische Schiffe laden nach Auftrag und Preis, Lagebild berücksichtigt die neuen Systeme. **Stand 0.23 (16.12.2026):** Gebaut, jeweils als Spieloption: Kronaufträge, Marktschwankungen, Silberrausch, gemeinsame Meilensteine (voreingestellt an), „Bekannte Küste“ und „Einfache Wirtschaft“ (voreingestellt aus). Dazu automatischer Verkauf in Europa, Leiste auf 32:9 begrenzt, erstes Dorf 6 Felder entfernt und mehrere Zwischenspeicher an Rundenwechsel und Laden angeglichen. Noch offen: Test mit 4 Rechnern, Anzeige auf einem echten 32:9-Monitor, Regeln nach einem Wechsel zwischen Mensch und KI mitten in der Partie (siehe NIGHTLOG).

## Warenset Casual

24 Waren in 11 Ketten: die 16 des Originals plus acht aus BTP. Silber kommt aus We The People zurück.

| Kette | Waren | Herkunft |
| --- | --- | --- |
| Versorgung | Nahrung | Original |
| Bau | Holz, Stein | Original, BTP |
| Rüstung | Erz → Werkzeug → Musketen, Kanonen | Original, Kanonen aus BTP |
| Tiere | Pferde | Original |
| Zucker | Zucker → Rum | Original |
| Tabak | Tabak → Zigarren | Original |
| Baumwolle | Baumwolle → Stoff | Original |
| Pelze | Pelze → Mäntel | Original |
| Genuss | Kaffeebohnen → Kaffee, Trauben → Wein | BTP |
| Walfang | Walspeck → Walöl | BTP |
| Schätze und Handel | Silber, Haushaltswaren | Silber aus WTP, Haushaltswaren aus BTP |

Die Waren sind im C++-Code namentlich verankert: 32 Quelldateien verweisen direkt auf einzelne Waren. Das Streichen weiterer 40 Waren ist der aufwendigste Umbau; schrittweise, Kette für Kette.

## Versionen der Mod

| Version | Inhalt | Ebene |
| --- | --- | --- |
| 0.1 | Spielgeschwindigkeit „Casual“, Europa-Überfahrt 1/2 Runden, Schwierigkeit „Casual“, „Kleineres Königliches Expeditionskorps“ und beliebiger Anführer standardmäßig an, gleiche Startschiffe und -einheiten, getrennte Märkte, Kolonialexperten in Europa käuflich, Lernen durch Arbeit nach 10 Runden | XML |
| 0.2 | Optionen „Aufgedeckte Karte“, „Ureinwohner im Landesinneren“, „Fairer Start“ abschaltbar; frühere Unabhängigkeit; Auswandererschiff | C++, Python |
| 0.3 | Komfort: Kolonie-Bilanz, Europa-Bildschirm, Rundenübersicht, Routen-Vorlagen | Python, C++ |
| 0.4 | Silber zurück, Warenset Casual, Kronaufträge, Marktzyklen | C++, XML |

## Komfort-Maßnahmen (Katalog)

| Nr. | Maßnahme | Was sich ändert | Ebene | Priorität |
| --- | --- | --- | --- | --- |
| M1 | Kolonie-Bilanz | Netto-Ertrag je Ware pro Runde im Kolonie-Bildschirm, Warnung „Lager voll in n Runden“ | Python | zuerst |
| M2 | Rundenübersicht | Eine Liste „Das braucht diese Runde deine Aufmerksamkeit“ statt vieler Popups | Python, etwas C++ | planen |
| M3 | Besserer Europa-Bildschirm | Sammelverkauf, Preisverlauf, Rückfrage bei hohen Zöllen | Python | zuerst |
| M4 | Handelsrouten-Vorlagen | „Überschuss nach Europa“ mit einem Klick | Python, C++ | planen |
| M5 | Kolonie-Statthalter | Automatische Einteilung nach Schwerpunkt, abschaltbar | C++ (`CvCityAI.cpp`) | planen |
| M6 | Komplexitätsstufe | Option „Einfache Wirtschaft“ (an/aus statt drei Stufen) | XML, C++ | gebaut in 0.23 |
| M7 | Kontext-Tooltips | Jede Ware erklärt, wofür sie gebraucht wird | XML, Python | zuerst |
| M8 | Einstiegshilfe | Hinweise in den ersten 20 Runden | Python | zurückstellen |
| M9 | Hotkeys | Nächste untätige Einheit, Schiff entladen, Kolonie wechseln | Python | nebenbei |
| M10 | Kurze Partie | Spielgeschwindigkeit „Casual“ | XML | zuerst |

Dateinamen (`CvMainInterface.py`, `CvEuropeScreen.py` usw.) stammen aus dem Original-Colonization und sind im BTP-Code noch zu bestätigen.

## Risiken und offene Fragen

| Risiko | Folge | Gegenmaßnahme |
| --- | --- | --- |
| BTP wird nicht weiterentwickelt | WTP-Updates selbst übernehmen | Änderungen klein halten; Fallback WTP 4.2.1 |
| DLL-Build scheitert | 0.2 und später blockiert | GitHub Actions baut die DLL (siehe `.github/workflows`); lokal `Project Files/Get Compiler.bat` + `perl compile.pl` |
| Spielstände brechen | Laufende Partien verloren | Neue Spielzustände gebündelt pro Version |
| Mehrspieler-Desync | Partie zu viert bricht ab | Nur deterministische Logik (Spiel-Zufallszahlen), keine lokalen Zufälle in Python |

Offen: Rebellen-Schwelle für die Unabhängigkeit; Lehrbarkeit der Kolonialexperten; Lizenz von WTP/BTP für eine Veröffentlichung.
