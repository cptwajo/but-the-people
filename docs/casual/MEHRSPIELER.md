# Mehrspieler: gleiche Version und Verbindung

Kurzanleitung für eine Online-Partie mit Colonization Casual (Zweig `casual`). Schritt für Schritt für Mitspieler: `INSTALLATION.md`. Die ersten Handgriffe und Tasten auf einer Seite: `SCHNELLSTART.md`.

## 1. Alle brauchen dieselbe Version

Colonization prüft im Mehrspieler die Spieldateien. Schon kleine Unterschiede (andere DLL, andere Python-Datei) führen zu „Out of Sync“ oder verhindern den Beitritt. Deshalb nutzen **alle**, auch der Gastgeber, dasselbe Paket:

1. GitHub-Seite des Projekts → **Releases** → Eintrag **„Colonization Casual casual-v<Version>“** (Tag `casual-v<Version>`, z. B. `casual-v0.8`).
2. Die Datei `ButThePeople-casual-v<Version>.zip` herunterladen. Die Version muss bei allen gleich sein.
3. Spiel beenden. Im Ordner `…\Sid Meier's Civilization IV Colonization\Mods\` einen vorhandenen Ordner `ButThePeople` umbenennen (z. B. in `ButThePeople-alt`). Das Zip dort entpacken, sodass `Mods\ButThePeople\Assets\CvGameCoreDLL.dll` existiert.
4. Einmal `setup.bat` im Mod-Ordner ausführen, falls das Spiel beim Start fehlende DLLs meldet.
5. Spiel starten, Mod **But the People** laden.

**Gleiche DLL-Version prüfen:** Das Lagebild zeigt oben die Nummer der DLL, z. B. „Build 1200“. Sie muss auf allen vier Rechnern gleich sein. Seit Build 1200 steckt die Nummer in der Prüfsumme, die das Spiel jede Runde vergleicht: Läuft ein Rechner mit einer anderen DLL, meldet das Spiel schon in der ersten Runde „Out of Sync“ statt erst Stunden später.

Feste Versionen bleiben erhalten. Daneben gibt es den Snapshot `casual-snapshot`: Er wird bei jedem Push auf `casual` neu gebaut und ersetzt den alten. Er ist nur zum Ausprobieren gedacht, für Partien die feste Version nehmen.

**Für den Entwickler-Rechner (Git-Ordner):** Der selbst gebaute Stand ist nicht byte-gleich mit dem Paket (eigene DLL, Zeilenenden). Deshalb vor der Partie tauschen: Spiel beenden, `Project Files\casual-tools\Casual-Tausch.bat` doppelklicken.

- **Partie-Modus:** Der Git-Ordner heißt dann `ButThePeople-dev`, unter `ButThePeople` liegt das Paket der neuesten festen Version (beim ersten Mal wird es geladen, 1,2 GB).
- **Zurück:** dieselbe Datei, jetzt in `Mods\ButThePeople-dev\Project Files\casual-tools\`, noch einmal doppelklicken. Das Paket bleibt als `ButThePeople-paket` liegen; beim nächsten Mal wird es nur neu geladen, wenn es eine neuere Version gibt.
- Eine bestimmte Version: `Casual-Tausch.bat -Version 0.8.1`. Nur anzeigen: `Casual-Tausch.bat -Mode Status`.
- Klappt das Umbenennen nicht, hat ein Programm eine Datei aus dem Ordner offen (Editor, Explorer, Konsole, Claude). Schließen und neu starten.

## Vor dem Spiel: Prüfsumme vergleichen

Jeder doppelklickt `Casual-Pruefsumme.bat` im Mod-Ordner (`Mods\ButThePeople\`); daneben liegt `Casual-Pruefsumme.ps1`, die die Rechnung macht (beide gehören zusammen in den Mod-Ordner). Das Fenster zeigt groß „Prüfsumme dieser Installation: XXXXXXXX – muss bei allen vier Rechnern gleich sein“. Die acht Zeichen müssen bei allen vier gleich sein, sonst die Version neu entpacken (Abschnitt 1).

- In die Summe gehen `Assets\CvGameCoreDLL.dll`, `Assets\XML`, `Assets\Python` (ohne `*.pyc`) und `PrivateMaps`. Zeilenenden zählen nicht: Git legt Textdateien je nach Rechner mit CRLF oder LF ab, darum rechnet das Skript bei `*.xml`, `*.py`, `*.txt`, `*.ini` (und `*.bat`, `*.ColonizationWBSave`) mit LF.
- Das Skript liest nur, es ändert nichts und geht nicht ins Netz. Gibt es `Project Files`, zeigt es zusätzlich die DLL-Build-Nummer aus `CasualVersion.h`.

### Checkliste für den Gastgeber

1. Alle vier: Prüfsumme vergleichen (siehe oben).
2. Bei allen Logging in `CivilizationIV.ini` an: `LoggingEnabled = 1`, `SynchLog = 1`, `RandLog = 1`.
3. Einstellungsblatt (Abschnitt 3) Zeile für Zeile durchgehen; Simultanrunden ankreuzen.
4. Nachsehen, dass alle Menschen in Fraktion 1 stehen (seit 0.41 von selbst); die Schwierigkeit Casual stellt jeder selbst ein.
5. Erste Runde beenden: Kommt kein OOS, sind die DLLs gleich.
6. Alle 10 Runden speichern, Name mit Rundennummer (z. B. `Koop-R040`).
7. Bei OOS: sofort speichern, Esc → „Generate OOS debug log“, dann von allen die Desync-Logs und den Ordner `Logs` einsammeln.
8. Danach laden alle neu.
9. Fällt jemand raus, übernimmt die KI: nach der Rückkehr Bauliste und Rollen im Lagebild prüfen.
10. Vor der Unabhängigkeit: Schiffe heimholen, Musketen und Soldaten in die Kolonien.

## 2. Verbindung

Das Mehrspieler-Menü von Colonization hat nur **LAN-Spiele**, **Internet-Spiele**, **Heißer Stuhl** und **Per E-Mail spielen** (im Spiel nachgesehen). Eine „Direkte IP-Verbindung“ wie in Civ IV gibt es **nicht**; eine IP oder Webadresse lässt sich nirgends eingeben, eine Portfreigabe allein reicht also nicht.

- **Virtuelles LAN (empfohlen):** Alle installieren dasselbe Programm für ein virtuelles Netz, z. B. Radmin VPN oder ZeroTier, und treten demselben Netz bei. Dann im Spiel **LAN-Spiele**: einer erstellt, die anderen sehen das Spiel in der Liste. Das Programm muss Broadcasts weiterleiten (Radmin VPN und ZeroTier tun das; Tailscale nicht).
- **Internet-Spiele:** Die Lobby öffnet sich; ob darüber noch Spiele zustande kommen, ist ungetestet (der alte GameSpy-Dienst wurde 2014 abgeschaltet).

Bei Problemen: Windows-Firewall für `Colonization.exe` erlauben (privates Netz).

## 3. Spiel einrichten

- Gastgeber: **LAN-Spiele → Neues Spiel**, eine der fairen Karten wählen, dann die Größe nach der Zahl der Spieler. Die Plätze belegt das Spiel seit 0.41 selbst. Für die ganze Partie gilt das Einstellungsblatt unten.
- Empfohlen: Spielgeschwindigkeit **Casual M** (etwa 160 Runden, ein langer Abend; S etwa 110 Runden für einen Abend, L etwa 240 Runden für zwei Abende), Option **Kleineres Königliches Expeditionskorps**. Siehe `TESTPARTIE.md`.
- Für faire Bedingungen: **Casual_Faire_Streifen**, **Casual_Kleeblatt**, **Casual_Inseln** oder **Casual_Flussland**. Zu zweit Größe **Klein**, zu dritt **Standard**, zu viert **Groß**; jede Nation hat dann zwei Stämme. Welche Karte was bietet, steht in `KARTE-FAIRE-STREIFEN.md`.
- **Simultanrunden sind nicht voreingestellt:** Der Gastgeber muss sie unter den Mehrspieler-Optionen **selbst ankreuzen**. Dann ziehen alle gleichzeitig; wer fertig ist, beendet die Runde, und die Runde endet, wenn alle fertig sind.
- Für Koop stehen alle Menschen in **demselben Team** (Fraktion 1). Auf den fairen Karten stellt das Spiel das seit 0.41 selbst ein, auch für alle, die später beitreten; auf anderen Karten von Hand, siehe nächster Abschnitt.
- Der Zeitsieg („Punktesieg nach Rundenlimit“) ist standardmäßig aus. Dann gibt es kein Rundenlimit: Die Partie läuft auch nach der letzten geplanten Runde der Spielgeschwindigkeit weiter, bis jemand die Unabhängigkeit gewinnt. Ist er angekreuzt, endet die Partie am Rundenlimit hart, auch mitten im Unabhängigkeitskrieg. Das Lagebild nennt in den ersten Runden abweichende Optionen und Siegbedingungen („Optionen prüfen (n)“, die Liste steht im Tooltip).

### Einstellungen für die LAN (4 Spieler, Koop)

Der Gastgeber geht das Blatt vor dem Start Zeile für Zeile durch; die Schwierigkeit stellt jeder Spieler selbst ein.

**Achtung: Der Einrichtungsbildschirm merkt sich die Auswahl der letzten Partie**, nicht die Voreinstellungen der Mod. In einer echten Partie war so noch der alte Haken bei **„Vorherrschaft“** gesetzt. Jede Zeile prüfen, auch wenn sie schon richtig aussieht, und überzählige Haken (Vorherrschaft, Zeitsieg) **selbst entfernen**.

| Einstellung | Wert |
| --- | --- |
| Karte | eine der acht „Casual_…“-Karten (Übersicht in `KARTE-FAIRE-STREIFEN.md`) |
| Variante | *Fair* (alle dasselbe Land) oder *Zufall* (gleichwertiges, anderes Land) |
| Größe | nach Spielern: 2 = **Klein**, 3 = **Standard**, 4 = **Groß** |
| Plätze der Spieler | belegt das Spiel selbst: 2, 3 oder 4 mal **Offen**, alle in **Fraktion 1** |
| Plätze der Stämme | belegt das Spiel selbst: 4, 6 oder 8 mal **KI**, zwei Stämme je Nation |
| Übrige Plätze | **Geschlossen**, ebenfalls von selbst. Ein weiterer offener oder KI-Platz bringt die gleiche Verteilung durcheinander |
| Spielgeschwindigkeit | **Casual M (mittel)**; nie die alte Voreinstellung stehen lassen |
| Schwierigkeit | **Jeder Spieler** stellt selbst **„Casual (am leichtesten)“** ein. Wer auf „Kundschafter (Ausgewogen)“ bleibt, startet mit 0 Gold, ohne erfahrenen Späher und Pionier und mit einer doppelt so großen Königsarmee |
| Fairer Start | an |
| Aufgedeckte Karte | an |
| Ureinwohner im Landesinneren | an |
| Kleineres Königliches Expeditionskorps | an |
| Keine Wilden Tiere an Land / im Wasser | an |
| Kronaufträge, Marktschwankungen, Silberrausch, Gemeinsame Meilensteine (neu in 0.23) | an; jede einzeln abschaltbar. Wer am ersten Abend nichts Neues will, schaltet alle vier aus |
| Bekannte Küste, Einfache Wirtschaft (neu in 0.23) | aus |
| Siegbedingungen | nur **Unabhängigkeit**; die Haken bei **Vorherrschaft**, **Industrialisierung** (prüft das Lagebild seit 0.18) und **Punktesieg nach Rundenlimit** (Zeitsieg) entfernen, falls sie von einer früheren Partie noch gesetzt sind. Der Zeitsieg beendet die Partie hart am Rundenlimit |
| Keine Zufallsereignisse | **aus** (Ereignisse bleiben an: das Casual-Design nutzt sie, etwa die Wagenhilfe zur zweiten Kolonie und die Aufträge der Krone; die Stimmungsfenster der ersten Runden sind seit 0.14 abgeschaltet) |
| Simultanrunden (Mehrspieler-Optionen) | vom Gastgeber **ankreuzen**, nicht voreingestellt |
| KI übernehmen (Mehrspieler-Optionen) | an |
| Version | „Build …“ oben im Lagebild ist auf allen vier Rechnern gleich |

Das Lagebild („Optionen prüfen (n)“) prüft genau diese Zeilen: Fairer Start, Aufgedeckte Karte, Ureinwohner im Landesinneren, Kleineres Königliches Expeditionskorps, Keine Wilden Tiere an Land, Keine Wilden Tiere im Wasser (alle an), Keine Zufallsereignisse (aus) sowie die Siegbedingungen (nur Unabhängigkeit; Zeitsieg, Vorherrschaft und Industrialisierung aus). Karte, Größe, Plätze, Teams, Spielgeschwindigkeit, Schwierigkeit und die Mehrspieler-Optionen (Simultanrunden, KI übernehmen) prüft es nicht.

## Koop: alle vier in ein Team

Was „ein Team“ im Spiel bedeutet (so steht es im Code der DLL):

- **Rebellenanteil gemeinsam:** Der Anteil wird über alle Kolonien des Teams zusammen gerechnet (`CvTeam::getRebelPercent`). Die Unabhängigkeit ist möglich, sobald das ganze Team 50 % erreicht, nicht jeder einzeln. Seit 0.21 zählen dabei nur die Einwohner der Kolonien: Soldaten, Pioniere und Kolonisten außerhalb drücken den Anteil nicht mehr.
- **Eine Erklärung für alle:** Erklärt ein Spieler die Unabhängigkeit, erklären die Könige aller vier Spieler dem Team den Krieg, und alle Königsarmeen setzen über (`CvTeam::doRevolution`). Niemand kann zurückbleiben.
- **Gemeinsamer Sieg:** Der Unabhängigkeitssieg zählt für das Team. Er tritt ein, wenn alle Könige des Teams geschlagen sind (`CvTeam::checkIndependence`, `CvPlayer::checkIndependence`); dann haben alle vier gewonnen.
- Dazu teilen Teammitglieder Sicht und Diplomatie: Krieg und Frieden gelten für das ganze Team.

**Getrennte Teams** (jeder in seinem eigenen Team): Jeder sammelt seinen eigenen Rebellenanteil und erklärt allein die Unabhängigkeit. Wer als Erster seinen König besiegt, gewinnt die Partie; damit ist das Spiel für alle zu Ende, die anderen haben verloren.

**Empfehlung für Koop: alle vier in ein Team.**

## Unabhängigkeit: was vorher zu tun ist

Das Lagebild zeigt ab 30 % Rebellen im Team den Abschnitt „Unabhängigkeit“ (je Spieler seine eigene Verteidigung), ab 40 % auch die Folgen der Erklärung. Vor dem Klick auf „Revolution starten“ im Revolutionsberater (F3) sollten **alle vier**:

1. **Schiffe heimholen.** Alles, was in Europa oder Afrika ist oder dorthin segelt, geht bei der Erklärung verloren.
2. **Lager leeren oder verkaufen.** Danach gibt es keinen Europahandel mehr; Überlauf verdirbt, statt verkauft zu werden.
3. **Soldaten aufstellen.** Jeder Spieler hat seinen eigenen König mit etwa 12 Landeinheiten (kleineres Expeditionskorps, seit 0.17 30 % der vollen Armee). Ein König landet an **irgendeiner Küstenkolonie des Teams**, nicht nur bei dem Spieler, der erklärt hat, und nicht nur bei seinem eigenen: Jede Küstenkolonie braucht Verteidiger, und Soldaten teilt ihr untereinander auf. Je Kolonie mindestens 2 Soldaten oder einen je 3 Einwohner; ein Soldat ist ein Kolonist mit Schusswaffen, mit Pferden dazu ein Dragoner – wie viele, hängt vom Spieltempo ab, das Lagebild zeigt die Zahl. Insgesamt empfiehlt das Lagebild etwa 1,25 Bewaffnete je königlicher Landeinheit (ab 65 % Rebellen eine je Einheit): „Bewaffnete: X von Y (Königsheer: Z Landeinheiten)“. Die meisten gehören in die Küstenkolonien, in denen ein König landen kann, mit Fort oder Festung und 2 Artillerie; etwa ein Drittel als Dragoner für Gegenangriffe. Soldaten stellen die Spieler selbst auf. Kolonien auf Automatik bauen Befestigungen (Palisade, Fort) und Artillerie erst nach der Erklärung oder wenn ein Feind höchstens 5 Felder an Land oder ein beladenes feindliches Schiff höchstens 6 Felder auf See entfernt ist; nach der Erklärung stellen sie auch Schusswaffen und Pferde her.
4. **Boykott beachten.** Wer eine Steuererhöhung des Königs ablehnt, bekommt einen Boykott auf eine Ware: Sie lässt sich weder in Europa noch in Afrika verkaufen. Das Lagebild zeigt dann „X ist in Europa boykottiert (Aufheben: N Gold)“. Weiter verkaufen geht über ein Zollhaus (zum niedrigsten Preis), per Wagenzug an Ureinwohner oder mit einem Freibeuter in Port Royal; aufheben im Europa-Bildschirm durch Klick auf die boykottierte Ware.
5. **Absprechen, wer wem hilft.** Gewonnen ist erst, wenn die Landeinheiten aller vier Könige in Amerika geschlagen sind. Es gibt kein Zeitlimit; ein Team aus Menschen bekommt keine Hilfe von außen.

## 4. Was im Mehrspieler anders ist

- **Lagebild:** jeder sieht seine eigenen Hinweise. Gold und Armee/König von Nationen, die man noch nicht getroffen hat, stehen als „?“.
- **Siedlungsplan und gelbe Kreise:** nur Anzeige, jeder sieht nur Plätze auf Land, das er selbst schon gesehen hat. Die gelben Kreise (erste 5 Runden) helfen beim Absprechen, wer wo siedelt.
- **Knöpfe im Lagebild** („einrichten“, „bauen“) schicken normale Spielbefehle übers Netz; sie wirken bei allen gleich.
- **Speichern:** Der Gastgeber speichert (Strg+S). Laden: Gastgeber lädt über LAN-Spiele → Spiel laden, Mitspieler treten bei.

## 5. Wenn etwas schiefgeht

Ablauf für den Abend mit allen Schritten im Notfall: `TESTPLAN-MEHRSPIELER.md`.

- **„Out of Sync“ (OOS, rote Meldung „läuft nicht mehr synchron“):** Der Gastgeber speichert sofort, dann laden **alle** den Stand neu. Seit 0.25 sollte auch ein einzelner Neubeitritt funktionieren; hilft er nicht, alle neu laden. Für die Fehlersuche vorher bei **allen** in `CivilizationIV.ini` (Ordner `Dokumente\My Games\Civilization IV Colonization\`) `LoggingEnabled = 1`, `SynchLog = 1` und `RandLog = 1` setzen. Nach einer Meldung: Esc → „Generate OOS debug log“, dann von jedem Rechner den Ordner `Logs` und die Datei „Desync log for player N.txt“ schicken. Diese Datei liegt **im Mod-Ordner** (`…\Mods\ButThePeople\`), nicht im Log-Ordner. Sie enthält je Kolonie auch Rollen (Schwerpunkte), Import/Export, Lagerhaltung, Importgrenze, Zubringer-Einstellungen, automatische Produktion und die Länge der Bauliste.
- **Flugschreiber (seit 0.25):** Beim ersten OOS legt jeder Rechner von selbst die Datei „Sync trace player N slice S.txt“ in den Mod-Ordner. Bitte von allen einsammeln; die erste unterschiedliche Zeile zeigt, was die Rechner auseinandergebracht hat. Ein Eintrag je geladener Partie, alte Dateien dürfen gelöscht werden.
- **Zustand ohne OOS vergleichen (seit 0.25):** Strg+Umschalt+N → „Generate OOS debug log“ schreibt auf allen Rechnern im selben Moment den ganzen Spielzustand (Mod-Ordner und `Logs\GameStateDump player N.log`). Unterschiedlich sein darf nur „TalkingHeadMessageSave_Shown“.
- **Platz im Ladebildschirm wieder verlassen:** Geht ein Spieler zurück, nachdem er beim Laden einen bisherigen KI-Platz gewählt hat, sehen die Rechner diesen Platz verschieden und die Partie bleibt stehen. Dann bricht der Gastgeber ab und lädt neu. Wer einen KI-Platz übernehmen will, steigt besser ins laufende Spiel ein.
- **Desync-Logs auswerten:** Die vier Dateien „Desync log for player N.txt“ nebeneinanderlegen und vergleichen (z. B. mit einem Diff-Programm). Die erste Zeile, die sich unterscheidet, nennt das Objekt (Kolonie, Einheit, Spieler), bei dem die Rechner auseinanderlaufen; diese Zeile mit dem Spielstand zur Fehlersuche weitergeben.
- **OOS gleich in der ersten Runde:** Meist läuft ein Rechner mit einer anderen DLL. „Build …“ oben im Lagebild auf allen vier Rechnern vergleichen.
- **Beitritt geht nicht / andere Version:** Snapshot-Nummer vergleichen, beide Ordner neu entpacken.
- **Python-Fehler:** `PythonErr.log` im selben Log-Ordner.

## Stand der Tests

- Hotseat mit 2 Menschen und 1 KI auf einem Rechner: Spielerwechsel, Lagebild und Markierungen laufen, keine Python-Fehler.
- Testpartie mit mehreren Rechnern am 16.12.2026 (0.24): ein Spieler sofort OOS, die übrigen nach etwa zehn Minuten. Ursachen in 0.25 behoben.
- 0.25, drei Spielinstanzen auf einem Rechner (LAN): gemeinsam laden, verlassen und wieder beitreten, dritter Spieler steigt auf einem KI-Platz ein, danach mehrere Runden mit Bauwahl, Stadtansicht, Gründervater und Königsforderung. Kein OOS; der ganze Spielzustand war auf allen drei Instanzen gleich.
- 0.25 (Build 1461), Dauertests mit einer Prüf-DLL und 2 bis 3 Instanzen auf einem Rechner: rund 770 Runden mit zufälligen Befehlen, Zustand jede Runde gleich. Einmal brach die Verbindung ohne OOS ab (Ursache offen); dann wie in `TESTPLAN-MEHRSPIELER.md` wieder beitreten.
- Testpartie mit vier Rechnern am 18.12.2026 (0.25, Casual S): stabil bis Runde 27, dann ein OOS bei einem Spieler. Auswertung: Ein automatischer Späher betrat ein Dorf; drei Rechner fanden denselben Schatz, der vierte bekam aus denselben Würfeln Gold ohne Schatz. Er hielt also die Belohnung „Schatz“ für nicht möglich. Das passt zu abweichenden Grunddaten auf diesem Rechner (die Einstellung `TREASURE_UNITCLASS` stand bisher nur in einer Datei des Grundspiels, nicht in der Mod), **bewiesen ist es nicht**: Die eigenen Protokolle dieses Rechners fehlen.
- Gegenmaßnahmen in 0.26: Die Mod liefert diese Dateien selbst mit, der Ordner `CustomAssets` wird nicht mehr gelesen, XML-Zwischenspeicher werden nicht mehr benutzt, und eine Prüfzahl über alle Einstellungen geht in die Prüfsumme ein. Hat ein Rechner andere Daten, kommt die OOS-Meldung gleich in Runde 1 statt nach einer Stunde. Dann auf diesem Rechner den Mod-Ordner löschen, neu entpacken und `Casual-Pruefsumme` vergleichen.
- 0.26, Dauertests mit einer Prüf-DLL und 2 Instanzen auf einem Rechner: acht Läufe, zusammen rund 1030 verglichene Runden (zufällige Befehle und durchgehend automatisierte Partien, der längste Lauf 166 Runden). Dazu ein Lauf mit 3 Instanzen aus einem geladenen Spielstand, der dritte Spieler trat in die laufende Partie ein: 67 Runden. Spielzustand jede Runde gleich.
- 0.27, Dauertests mit einer Prüf-DLL und 2 Instanzen auf einem Rechner: zwei Läufe mit 168 und 177 Runden (automatisierte Partie und zufällige Befehle), Spielzustand jede Runde gleich.
- Mit mehreren echten Rechnern sind 0.26 und 0.27 **noch nicht getestet**. Ablauf dafür: `TESTPLAN-MEHRSPIELER.md`.
