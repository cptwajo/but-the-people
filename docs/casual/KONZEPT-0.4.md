# Konzept Version 0.4: große Bildschirme, Siedlungsplan, Lagebild

Stand: 13.12.2026. Auftrag des Teams: „alles ohne Pause durchbauen“, Freigabe für sämtliche Änderungen; Entscheidungen trifft die Umsetzung selbst, außer sie sind spielkritisch. Dieses Dokument hält die Vision, die Entscheidungen und den Weg Ende zu Ende fest.

## Vision (Wunsch des Teams)

1. Die Oberfläche passt zu 27- bis 49-Zoll-Bildschirmen (2560x1440, 5120x1440); im Fenstermodus darf die Steuerung nicht verdeckt sein.
2. Lohnende Stadtplätze sind markiert: Hauptstadt grün, ein bis zwei Nebenkolonien grau, zusammen eine Wirtschaft, die sich ergänzt. Jeder Platz erklärt sich per Mouse-over.
3. Ein kleines, klappbares **Lagebild** zeigt den Fortschritt zur Unabhängigkeit, alles was gerade blockiert oder drängt (Kritisch, Warnung, Info) mit Empfehlung, und einen Vergleich der vier Spieler in den wichtigsten Kennzahlen. Hinweise lassen sich einzeln oder alle wegklicken und verschwinden von selbst, wenn sich die Lage im Spiel ändert. Das Lagebild verdeckt keine Bedienelemente.

## Entscheidungen

| Frage | Entscheidung | Begründung |
| --- | --- | --- |
| Spielkritisch? | Lagebild und Siedlungsplan sind **reine Anzeige**: Sie lesen den Spielzustand, ändern ihn nie. | Mehrspielersicher ohne Synchronisation; kein Einfluss auf Balance; keine Spielstand-Änderung |
| Wo rechnet der Siedlungsplan? | C++ (`CvGame.cpp`), aus den Gründungswerten, die das Spiel ohnehin jede Runde für jeden Spieler berechnet (`AI_updateFoundValues`). Nur lesen, nichts zwischenspeichern, was die KI benutzt. | Dieselbe Bewertung wie die KI; schnell; Tooltip auf der Karte geht nur in C++ (`setPlotHelp`) |
| Wird der Plan gespeichert? | Nein. Er wird bei Bedarf neu berechnet (neue Runde, neue Kolonie). | Alte und neue Spielstände bleiben kompatibel |
| Faire Verteilung | Spieler werden der Reihe nach geplant; Plätze anderer Spieler sind mindestens 7 Felder (Hauptstadt) bzw. 4 Felder (Nebenkolonie) entfernt. Die Hauptstadt liegt bevorzugt nahe der eigenen Startposition. | Keine zwei Spieler planen denselben Ort |
| Rollen | Hauptstadt (Küste, Europazugang); Nebenkolonie „Werkstatt“ (viel Holz, Erz, Stein); Nebenkolonie „Versorgung“ (viel Nahrung); sonst „Ergänzung“. Rolle und die drei stärksten Erträge stehen im Tooltip. | Spieler sehen, warum der Platz gut ist und was er der Hauptstadt liefert |
| Wann sichtbar | Immer auf der Karte (nicht im Kolonie-Bildschirm). Abschaltbar über die vorhandene Spieleroption „Keine Einheitenempfehlungen“. | Kein neues Optionsmenü nötig |
| Lagebild: Ort | Rechter Kartenrand unter der oberen Leiste, über der Punkteliste. Zugeklappt nur eine schmale Zeile mit der Zahl der Hinweise je Stufe. Im Kolonie-Bildschirm, in der Globusansicht und bei ausgeblendeter Oberfläche unsichtbar. | Verdeckt nur Karte, keine Bedienelemente |
| Lagebild: Bedienung | Kopfzeile klappt auf und zu; „Bereinigen“ blendet alle aktuellen Hinweise aus; ✕ je Hinweis; Klick auf einen Hinweis zeigt die Kolonie auf der Karte; Mouse-over zeigt die Empfehlung. | Wie Benachrichtigungen in Civ VI |
| Wann kommt ein Hinweis wieder? | Ein weggeklickter Hinweis bleibt weg, solange der Zustand besteht. Verschwindet der Zustand, wird auch das Wegklicken vergessen; tritt er später erneut auf, erscheint er neu. | „Aktionen im Spiel lassen Hinweise verschwinden“ |
| Speicherung des Zustands | Nur im Speicher des eigenen Rechners (Aufklappen, Weggeklicktes). Nach Neustart ist das Lagebild aufgeklappt und alles sichtbar. | Reine Anzeige, kein Spielstand-Feld |
| Kennzahlen im Vergleich | Kolonien, Bevölkerung, Rebellen %, Gold, Militärstärke; für alle Kolonialmächte, Menschen zuerst, maximal 5 Zeilen | Die fünf Zahlen, die über Sieg und Tempo entscheiden |
| Königsarmee | Mit der (standardmäßig aktiven) Option „Kleineres Königliches Expeditionskorps“ startet der König auch nur mit der Hälfte seiner Startarmee (aufgerundet je Einheitentyp). | **Balance-Entscheidung**, nicht spielbrechend; im CHANGELOG markiert und leicht rückgängig zu machen |
| Rundenlimit | Kein Zeitsieg; der Hilfetext sagt „etwa 160 Runden“. | Eine Partie soll nicht mitten im Unabhängigkeitskrieg abbrechen |
| Bildschirm | Neue Größenstufe ab 1400 Pixel Höhe; Stadtausschnitt höchstens im 16:9-Verhältnis; Einheitenliste höchstens 30 Knöpfe pro Reihe, mittig | Größere Bedienelemente auf 1440p; 32:9 bleibt bedienbar |
| Fenstermodus | Kann die Mod nicht lösen (das Fenster ist so hoch wie der Bildschirm). Anleitung in `SETUP-WINDOWS.md`: Vollbild oder `ScreenHeight = 1360`. | Die Fenstergröße setzt das Spiel vor dem Laden der Mod |

## Hinweise im Lagebild

| Stufe | Hinweis | Bedingung | Empfehlung (Mouse-over) |
| --- | --- | --- | --- |
| Kritisch | Hunger | Nahrung reicht höchstens noch 2 Runden | Bauer oder Fischer einsetzen, Nahrung liefern |
| Kritisch | Lager läuft über | Ware liegt schon über der Lagergrenze (die Hälfte des Überschusses verdirbt) | verkaufen, abtransportieren, Lagerhaus bauen |
| Warnung | Lager bald voll | Ware erreicht die Grenze in höchstens 3 Runden | wie oben, rechtzeitig |
| Warnung | Rohstoff geht aus | Eine Verarbeitung verbraucht mehr, als nachkommt; Vorrat reicht höchstens 2 Runden | Nachschub liefern oder Arbeiter umsetzen |
| Warnung | Kolonie baut nichts | kein Bauauftrag | Bauauftrag wählen |
| Warnung | Einheiten warten am Kai in Europa | mindestens eine Einheit am Kai | mit Schiff oder Auswandererschiff abholen |
| Info | Unabhängigkeit möglich | Rebellen ≥ 50 % | Armee bereitstellen, dann im Kontinentalkongress erklären |
| Info | Bau fertig | Bauauftrag fertig in der nächsten Runde | nächsten Auftrag planen |
| Info | Wachstum | neuer Kolonist in der nächsten Runde | Arbeitsplatz einplanen |

Kopfzeile: Rebellen in Prozent gegen das Ziel 50 % und Glocken pro Runde.

## Was es Ende zu Ende braucht

| Baustein | Dateien | Art |
| --- | --- | --- |
| Gründungswert nur lesen | `CvPlot.h` (`getFoundValueCached`) | C++ |
| Siedlungsplan berechnen | `CvGame.cpp`/`CvGame.h` (`getCasualSitePlan`, `getCasualSiteRole`) | C++ |
| Plätze zeichnen | `CvGame::updateColoredPlots` | C++ |
| Tooltip am Feld | `CvGameTextMgr::setPlotHelp` | C++ |
| Kleinere Startarmee | `CvPlayer::initFreeUnits` (Königsnation) | C++ |
| Lagebild | `CvMainInterface.py` (Aufbau, Aktualisierung bei Rundendaten, Klicks, Tooltips) | Python |
| Bildschirmgrößen | `CvMainInterface.py` `SetGlobals` | Python |
| Texte EN/DE | `CIV4GameText_Colonization_utf8.xml` | XML |
| Doku | `CHANGELOG.md`, `NIGHTLOG.md`, `SETUP-WINDOWS.md`, `ROADMAP-1.0.md` | Markdown |
| Test | eine Partie: Markierungen, Tooltip, Lagebild (Aufklappen, ✕, Bereinigen, Klick), Kolonie-Bildschirm, Speichern und Laden | im Spiel |

Nicht in 0.4: geführte erste 10 Runden, Spiellänge S/M/L, Rundenübersicht mit Sprung zu Einheiten (bleiben in der Roadmap).
