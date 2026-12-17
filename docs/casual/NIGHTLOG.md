# Nachtlauf-Protokoll

## Zusammenfassung für den Morgen

Stand 13.12.2026 vormittags: **Beta `v0.2.0-beta` ist fertig**, getaggt und als GitHub-Release mit ZIP (inklusive DLL) veröffentlicht.

### Fertig

- **0.1 (XML):** Spielgeschwindigkeit „Casual“ (160 Runden, 50 %), Europa-Überfahrt 1/2 Runden (über die Geschwindigkeit), Schwierigkeit „Casual“ (2000 Gold, erfahrener Pionier und Späher), Standardwerte für „Kleineres Königliches Expeditionskorps“ und „beliebiger Anführer“, getrennte Märkte, zehn Kolonialexperten für 1200 Gold in Europa, Lernen durch Arbeit nach 10 Runden, Texte DE/EN.
- **0.2 (C++/Python):** Spieloptionen „Aufgedeckte Karte“, „Ureinwohner im Landesinneren“ und „Fairer Start“ (alle standardmäßig an), Auswandererschiff (Knopf im Europa-Bildschirm), Unabhängigkeit ab 50 % Rebellen (war schon so, nur dokumentiert).
- **Nebenbei behoben:** Zusatzeinheiten der Schwierigkeit wurden in BTP nie erzeugt; CI-Debug-Build war seit „Fairer Start“ rot (fehlende Enum-Einträge); CI-Läufe überschrieben sich gegenseitig.
- **Geprüft:** alle XML wohlgeformt; DLL baut lokal (Release und Debug) und auf GitHub; Abnahme im Spiel (11 Runden, Speichern, Laden, keine Python- oder XML-Fehler). Einzelheiten in den Tabellen unten und in `CHANGELOG.md`.

### Danach: 0.3 (nicht Teil der Beta, nur auf dem Zweig `casual`, noch kein Release)

- **M10** Kurze Partie: schon durch die Casual-Geschwindigkeit erfüllt.
- **M7** Waren-Tooltips: Jede Ware sagt, wozu sie dient (verarbeitet zu, Ausrüstung für, Baumaterial, Handelsware). Im Spiel geprüft.
- **M1** Kolonie-Bilanz: Tooltip „Lager voll in n Runden“ bzw. „Vorrat reicht noch n Runden“, Ertrag wird orange vor dem Überlaufen. Lagerzeile im Spiel noch nicht gesehen (Testkolonie hatte keine passende Ware).
- **M3** Europa: Erlös-Vorschau bei „Alle Güter verkaufen“, Rückfrage ab 30 % Steuer, Preisfarben (grün gestiegen, orange gefallen). Vorschau und Rückfrage im Spiel geprüft.
- **M9** Tastenkürzel: gab es schon; Spickzettel `docs/casual/TASTENKUERZEL.md`.
- Für 0.3 gibt es noch keinen Tag. Vorschlag: nach einem Mehrspieler-Test `v0.3.0-beta` taggen.

### Nicht getestet

- **Mehrspieler.** Alles läuft über synchronisierte Wege (Kartenaufdeckung beim Start in C++, Auswandererschiff als Spieleraktion, nur `getSorenRandNum`), aber kein echtes Netzwerkspiel.
- Ganze Partie bis zur Unabhängigkeit, Rundenlimit 160, Königsarmee.
- Andere Spielgeschwindigkeiten und Schwierigkeiten außer Casual (nur im Code geprüft).
- Option „Fairer Start“ **aus** (BTP-Startausstattung) und „Ureinwohner im Landesinneren“ **aus**.
- Kauf der Kolonialexperten in Europa und Lernen durch Arbeit über die vollen 10 Runden.

### Bitte von Hand testen

1. **Mehrspieler mit allen vier:** Partie über „Mehrspieler“ starten (Casual/Casual, alle drei Optionen an). Nach ein paar Runden auf Synchronisationsfehler („OOS“) achten, besonders nach dem Klick auf das Auswandererschiff.
2. **Auswandererschiff:** In Europa Einheit kaufen, unten rechts das runde Schiffssymbol links neben dem Geldsack-Knopf anklicken (Gebühr 100 Gold auf Casual), nach 2 Runden steht die Einheit in der Hauptkolonie. Abbruch: Einheit vorher selbst auf ein Schiff laden, die Gebühr kommt zurück.
3. **Start:** Pionier und Späher warten am Kai in Europa (das Startschiff ist voll); mit dem Schiff abholen oder per Auswandererschiff schicken.
4. **Europa-Experten:** z. B. Tabakpflanzer kaufen, Preis 1200 und Anstieg prüfen.

### Installation für die anderen drei

1. Colonization (Steam) muss installiert sein.
2. Auf GitHub unter **Releases** die Version `v0.2.0-beta` öffnen und die ZIP-Datei herunterladen: https://github.com/cptwajo/but-the-people/releases/tag/v0.2.0-beta
3. Im Spielordner (Steam: Rechtsklick auf das Spiel → Verwalten → Lokale Dateien durchsuchen) im Unterordner `Mods` einen Ordner `ButThePeople` anlegen und den **Inhalt** der ZIP dort hinein entpacken. Danach muss es `Mods\ButThePeople\Assets\CvGameCoreDLL.dll` geben. Eine ältere Version vorher löschen.
4. Einmal `setup.bat` im Ordner `ButThePeople` doppelklicken (kopiert zwei DLLs neben `Colonization.exe`; am Ende eine Taste drücken).
5. Spiel starten → **Erweitert → Mod laden → ButThePeople**. Das Spiel startet neu und lädt künftig direkt die Mod.
6. Für Mehrspieler müssen alle **genau dieselbe** Version haben.

## Einrichtung (13.12.2026)

| Punkt | Ergebnis |
| --- | --- |
| Werkzeuge | Git und GitHub CLI vorhanden; Strawberry Perl 5.42.3.1 und Python 3.12.10 per winget installiert |
| GitHub | angemeldet als `cptwajo` (Keyring, Protokoll https) |
| Spielordner | `D:\spiele\steam\steamapps\common\civilization iv colonization` (Steam-Bibliothek `D:\spiele\steam`; der Ordner heißt nicht „Sid Meier's …“) |
| Spielversion | `Colonization.exe` Dateiversion 1.0.0.1 (121000), Build 29.05.2014. Das ist der Steam-Stand von Patch 1.01f (init.log meldet „CIV Version: 101“). |
| Mods | Ordner war vorhanden und beschreibbar, keine Rechteänderung nötig |
| Repo | `…\Mods\ButThePeople`, Zweig `casual`, Remote `upstream` gesetzt, Autor `cptwajo` |
| Compiler | `…\Mods\Compiler` (Klon von We-the-People-civ4col-mod/Compiler). Taucht im Spiel unter „Mod laden“ als Eintrag „Compiler“ auf; einfach ignorieren. |
| DLL | lokal gebaut mit `perl compile.pl` (Release, ca. 3 Minuten), 5,2 MB |
| setup.bat | Inhalt direkt ausgeführt: `tbb.dll`, `tbbmalloc.dll` neben `Colonization.exe` kopiert (die Batch-Datei wartet am Ende auf eine Taste) |
| Logging | `Dokumente\My Games\civilization iv colonization\CivilizationIV.ini`: `LoggingEnabled = 1`, `SynchLog = 1` (der Schlüssel heißt hier `SynchLog`). Dieselben Werte auch in der älteren INI unter `My Games\Sid Meier's Civilization IV Colonization`. Logs: `…\civilization iv colonization\Logs` |
| Energie | Standby und Ruhezustand im Netzbetrieb auf 0 |
| Funktionstest | Mod über „Erweitert → Mod laden“ geladen. Das Spiel verlangt danach einen Neustart und trägt `Mod = Mods\ButThePeople\` in die INI ein (startet also künftig direkt mit der Mod). Schnellstart-Partie (Schweden, Schnell, Winzig) gestartet, 3 Runden beendet (Januar 1492 → September 1494), gespeichert, geladen. `PythonErr.log` leer, kein `XMLErr.log`, keine Fehler in `xml.log`. |

Hinweise:

- Die Kommandozeile `mod=` wird vom Steam-Exe nicht zuverlässig ausgewertet; Laden über das Menü funktioniert.
- Strg+S öffnet den Speichern-Dialog (kein Schnellspeichern ohne Dialog).

## Entscheidungen

| Uhrzeit | Frage | Entscheidung | Begründung |
| --- | --- | --- | --- |
| 09:15 | `setup.bat` endet mit `pause` | Die beiden Kopierbefehle direkt ausgeführt | gleiche Wirkung, kein hängender Prozess |
| 09:17 | Neue Spielgeschwindigkeit oder GAMESPEED_TAC_QUICK umbauen? | Neue Stufe GAMESPEED_CASUAL am Listenende | Kein XML hat Listen pro Geschwindigkeit; die Enums werden beim DLL-Build aus dem XML erzeugt; ans Ende angehängt, damit sich die Indizes alter Spielstände nicht verschieben. Hinweis: Die DLL ist ein HARDCODED-Build, XML und DLL müssen zusammenpassen. |
| 09:17 | Was heißt 160 Runden? | 160 Züge Rundenlimit, 40 Züge Verlängerung nach Erklärung der Unabhängigkeit (iRevolutionTurns) | In BTP ist das Rundenlimit die Summe von iTurnsPerIncrement (Schnell: 450), iRevolutionTurns (Schnell: 225) ist die Verlängerung nach der Revolution. RESEARCH.md nennt 225 irrtümlich als Rundenzahl. |
| 09:17 | Ausbildung 50 % halbiert auch Europapreise | so belassen, im Hilfetext erwähnt | iTrainPercent skaliert Einheitenpreise in Europa und Schulkosten; Casual soll leichter sein |
| 09:18 | Europa-Überfahrt: XML auf 1/2 setzen? | Nein, CIV4EuropeInfo.xml bleibt bei 2/4 | Die Fahrtdauer wird mit iGrowthPercent skaliert. Mit Casual (50 %) ergibt sich genau Osten 1/Westen 2. Zusätzlich 1/2 im XML würde Osten auf 0 Runden drücken (sofortige Ankunft) und die anderen Geschwindigkeiten verändern. |
| 09:19 | Schwierigkeit: neue Stufe oder Pilger anpassen? | Neue Stufe HANDICAP_CASUAL als erste in der Liste | Nur GlobalDefinesAlt referenziert Stufen per Name; als erste Stufe steht sie in der Auswahl oben und hat den kleinsten Punktefaktor. Alte BTP-Spielstände passen ohnehin nicht zur neuen DLL. |
| 09:20 | LEAD_ANY_CIV ist in BTP unsichtbar | zusätzlich bVisible 1 | Die Spieler sollen die Option sehen und notfalls abschalten können; der C++-Code (CvGameCoreUtils.cpp) wertet sie normal aus |
| 09:20 | Welche Spezialeinheit pro Nation, welche Ausrüstung für die zwei Kolonisten? | je eine der bisherigen BTP-Starteinheiten (Tabelle im CHANGELOG); Kolonisten: einer als Dragoner, einer als Siedler | Die meisten Nationen starten in BTP mit einem Dragoner-Kolonisten; so hat jede Nation dieselbe Verteidigung. Frankreich und Russland hatten beide einen Jäger, Russland bekommt deshalb den Handelsexperten. |
| 09:21 | GlobalDefines im HARDCODED-Build | DLL nach XML-Änderungen immer neu bauen | Viele Defines werden beim Build als Konstanten in die DLL übernommen (AutoXmlEnum.h); eine alte DLL ignoriert den neuen XML-Wert |
| 09:21 | Lehrbarkeit der Kolonialexperten (offene Frage aus PLAN.md) | geklärt, keine Änderung | Alle zehn haben iTeachLevel 2, sind also in Schulen ab Stufe 2 ausbildbar. Damit gibt es mit dem Europa-Kauf und Lernen durch Arbeit vier Wege. |
| 09:22 | LBD: BETA.md nennt LBD_PRE_ROUNDS_FREE = 10 | LBD_PRE_ROUNDS_EXPERT und LBD_PRE_ROUNDS_FREE je 20 | Der Kolonist-zum-Experten-Vorlauf ist LBD_PRE_ROUNDS_EXPERT (FREE gilt für Diener/Kriminelle zum freien Kolonisten). Beide werden mit iTrainPercent skaliert; 20 ergibt auf Casual die gewünschten 10 Runden. Nebenbefund: chance_increase_* wird in BTP durch eine Ganzzahl-Division zu 0 (Ausdruck x / train_percent / 100), die Chance steigt also nicht mit der Zeit; nicht geändert. |
| 09:34 | Wie wird die Karte aufgedeckt? | In C++ (CvGame::setInitialItems) statt Python | läuft beim Start deterministisch auf allen Rechnern; Erkundungspunkte für Gründerväter werden neutralisiert, sonst gäbe es in Runde 1 mehrere Gründerväter |
| 09:35 | Frühere Unabhängigkeit: Schwelle senken? | Nein, bleibt 50 % | BETA.md verlangt 50 %; das ist bereits der Wert in allen Stufen (Vanilla-Define, in BTP fest einkompiliert). Ein eigener Casual-Wert müsste in C++ von der Schwierigkeit abhängen und brächte nichts. |
| 10:04 | Wie wird das Auswandererschiff gebaut? | Ein Knopf im Europa-Bildschirm schickt alle Wartenden; Buchung im Reisezähler der Einheit, Abarbeitung in CvPlayer::doTurn | einfachster stabiler Weg: kein neues Speicherfeld, kein neuer Einheitentyp, kein Schiff auf der Karte; Gebühr und Dauer skalieren mit der Spielgeschwindigkeit |
| 10:16 | Wo landen Späher und Arbeiter der Casual-Schwierigkeit? | Erfahrener Pionier und erfahrener Späher am Kai in Europa | BTP erzeugte sie nie (Fehler in addFreeUnitAI), und das Startschiff ist mit 3 Einheiten voll. Am Kai können sie mit dem eigenen Schiff oder dem Auswandererschiff (je 100 Gold) geholt werden. |
| 10:54 | M7: 73 Waren-Texte von Hand schreiben? | Nein, Verwendung aus den XML-Daten erzeugen | passt automatisch zu jedem Warenset (auch 0.4), keine Pflege von 73 Texten in zwei Sprachen; reine Anzeige, kein Einfluss auf die Spiellogik oder den Mehrspieler |
| 11:03 | M1: Netto-Ertrag je Ware anzeigen? | nicht nötig, BTP zeigt ihn schon unter jedem Warensymbol; ergänzt nur die Lager-Vorschau | keine doppelte Anzeige; Vorschau im Tooltip, Warnfarbe direkt am Ertrag |
| 11:13 | M3: Preisverlauf speichern? | Nein, nur im Speicher des Bildschirms (pro Sitzung) | Ein gespeicherter Verlauf bräuchte ein neues Spielstandfeld in C++; die Anzeige ist reine Oberfläche und darf im Mehrspieler auf jedem Rechner anders sein. Nach dem Laden sieht man die Farben erst ab der nächsten Runde. |
| 11:13 | M3: Ab welchem Steuersatz nachfragen? | 30 % | darunter stört die Rückfrage mehr als sie nützt; Wert steht als SELL_ALL_CONFIRM_TAX oben in CvEuropeScreen.py |
| 11:14 | M9: neue Tastenkürzel anlegen? | Nein, Spickzettel statt neuer Kürzel | Die drei Kürzel aus PLAN.md existieren schon; neue Belegungen würden mit vorhandenen kollidieren (U, L, Pos1 sind vergeben) |
| 11:47 | Reihenfolge bis 1.0 | Vorschlag in ROADMAP-1.0 Abschnitt 8 (0.4 Bildschirme statt Warenset) | Wunsch des Teams nach Bildschirm-Optimierung; Neuling braucht lesbare Oberfläche; Entscheidung liegt beim Team |
| 12:30 | Lagebild und Siedlungsplan spielkritisch? | Nein: reine Anzeige, nichts gespeichert, mehrspielersicher | Vision des Teams umsetzen ohne Balance- oder Spielstand-Risiko |
| 12:30 | Königsarmee kleiner | Mit Option Kleineres Königliches Expeditionskorps startet der König mit der Hälfte (je Typ aufgerundet) | Balance, nicht spielkritisch; leicht rückgängig |
| 12:30 | Rundenlimit | Kein Zeitsieg, Hilfetext sagt etwa 160 Züge | Partie soll nicht mitten im Krieg enden |
| 12:30 | Lagebild-Ort | Linker Kartenrand unter der oberen Leiste | Rechts überdecken Ereignisfenster das Lagebild (im Test gesehen) |
| 12:30 | Empfehlung per Tooltip? | Zweite Zeile unter jedem Hinweis | Tooltips auf Text-Widgets erscheinen im Hauptbildschirm nicht; ohne Hover ohnehin besser für Neulinge |
| 14:31 | Casual S kürzer ohne Wachstum unter 50 % | Wachstum bleibt 50, nur Ausbildung/Bau/Gründerväter 35 | Sonst Europafahrt 0 Runden (Falle aus ROADMAP Abschnitt 3) |
| 14:31 | Wellen der Königsarmee bei L | Unverändert alle 5 Runden | Erst nach einer L-Partie entscheiden |
| 14:50 | Kolonie-Schwerpunkt (M5) | Nicht neu gebaut | BTP hat schon Ertrags-Schwerpunkte im Kolonie-Bildschirm (EmphasizeTable, CIV4EmphasizeInfo) |
| 14:50 | Handelsrouten-Vorlage über Spielbefehle | sendDoTask statt direkter Änderung | Läuft über das Netzwerk, damit mehrspielersicher |
| 15:37 | Wie viele Runden? | 5 (Zählung ab Spielstart, getElapsedGameTurns) | obere Grenze des Wunsches; danach bleibt nur der eigene Plan, damit die Karte ruhig wird |
| 15:37 | Sammelkauf in Europa? | nicht gebaut | Europa-Bildschirm ist BTP-Kernbildschirm, Kauf ändert Spielstand; Risiko vor der Testpartie zu hoch |
| 17:09 | Kleineres Königliches Expeditionskorps wird durch NBMOD aufgefüllt? | nicht geändert | NBMOD füllt nur bis zum schon reduzierten Zielwert auf; die Option senkt die Armee also, wo die XML-Liste über dem Ziel liegt, sonst bleibt der Zielwert. Balance-Frage, nicht vor der Testpartie ändern |
| 17:09 | Wie kommen Mitspieler an dieselbe Version? | CI-Paket casual-snapshot für alle | CI baut bei jedem Push ein Zip aus dem Commit; lokale Builds und Git-Arbeitskopien unterscheiden sich in DLL und Zeilenenden |
| 17:51 | Dorf-Hinweis dauerhaft? | nur solange ein freier Kolonist auf der Karte steht | Dörfer lehren in BTP immer wieder (nur langsamer); ohne Bedingung stünde der Hinweis die ganze Partie da |
| 18:03 | Standard-Hintergrund | durchscheinend | Wunsch nach Transparenz; Pergament und ohne bleiben per Klick wählbar |
| 18:22 | Streifen statt Kleeblatt | Streifen mit Europa im Osten, Karte Nord-Süd verbunden | Europa Ost/West/Nord/Süd hat verschiedene Fahrzeiten; nur gleiche Richtung ist fair, und ohne Rand hat jeder zwei Nachbarn |
| 18:22 | Dörfer nur auf sicherem Stammesgebiet | DLL fragt das Kartenskript, Skript erlaubt nur Felder mit sicherem Stamm | Das Spiel verteilt Stammesgebiet mit Würfel; nur so werden die Dörfer in allen Streifen gleich |
| 19:04 | Würfel bei Dorfwahl | nur bei Kartenskript mit Dorf-Feldern weglassen | sonst ändert sich nichts an anderen Karten; gleiche Dörfer sind der Zweck der Karte |
| 19:18 | 8 Stämme | Streifengröße Groß oder Riesig empfehlen | bei Klein wenig Platz für 2 Stämme je Streifen |
| 19:53 | Release-Aktion für Versionen | softprops/action-gh-release statt automatic-releases | die alte Aktion legt einen eigenen Tag an und überschreibt; softprops hängt das Zip an den vorhandenen Tag |
| 20:07 | Adresse des Gastgebers | nicht im Paket | das Repo ist öffentlich; die Auflösung der Adresse bleibt privat |
| 19:26 | Ort des Skripts | im Git-Ordner unter Project Files | wandert beim Tausch mit und ist so in beiden Zuständen auffindbar; nicht im Spielpaket |
| 22:51 | Waren kürzen | stilllegen statt löschen | Waren sind im C++ fest verdrahtet; Löschen bricht die DLL |
| 23:27 | Schiffe nicht per CivEffect gesperrt | König und Startschiffe (Fleute, Karacke) nutzen sie weiter; neue Schiffe nur über gesperrte Bauvoraussetzung und Kaufpreis -1 verhindert. | Claude | 0.10 |
| 23:31 | Katastrophe = Ereignis ohne gute Wahl | Ereignisse, bei denen der Spieler wählen kann (z. B. Abenteurer, Kirche), bleiben; nur erzwungene Schäden sind aus. | Claude | 0.10 |
| 08:05 | Truppentransporter | Conestoga-Wagen statt Planwagen | Planwagen ist schon der Name des Wagenzugs | Claude |
| 08:27 | Sperre der Ausbaustufen | DEFAULT_EUROPEAN statt DEFAULT_ALL | Ureinwohner nutzen die Klassen GREAT_BASTION und CUSTOM_OFFICE für Dorfwall und Chickee | Claude |
| 09:00 | Marinehafen | bleibt gesperrt | Werft baut alle Schiffe, 20 Liegeplätze reichen für Casual | Claude |
| 10:16 | Silber | zählt mit Rohpreis | roh mehr wert als Silberwaren laut Preistabelle | Agent/Claude |
| 10:40 | Build-Prüfung | gc.getInfoTypeForString mit festem Text ist im Build verboten; YieldTypes.YIELD_TOOLS benutzt | python_enum_check.pl bricht sonst den Bau ab | Claude |
| 11:26 | Kombinationsbonus | 25 % | Entwurf 5.2 lässt die Zahl offen; maßvoll gewählt | Agent/Claude |
| 11:54 | Piraten | aus | feindliche Fregatte ohne Dialog passt nicht zu Koop-Casual | Claude, wajo kann widersprechen |
| 11:54 | Fairer Start | jede Nation zweiter Gründer | gleich und großzügig statt wegnehmen | Claude, wajo kann widersprechen |
| 13:11 | Sperren im DLL erzwingen | canConstruct/canTrain prüfen CivEffect | sonst sind gestrichene Gebäude baubar | gilt für alle Spieler |
| 15:10 | Keine automatische Garnison | Soldaten stellen die Spieler selbst auf | Bürger während der Zuteilung aus der Stadt zu nehmen ist riskant | Lagebild zeigt Verteidigungs-Checkliste |
| 15:39 | Spannungs-Vorschläge nicht umgesetzt | Piraten, Europa-Kriege, Nachfrage-Ereignisse bleiben aus | widerspricht der bisherigen Linie | Sklavenhandel: Frage an den Nutzer |
| 16:54 | Warenleiste nicht im laufenden Bildschirm neu aufbauen | nur beim Laden eines Spiels | gleichnamige Widgets lassen sich nicht sicher löschen | gestrichene Ware im Lager erscheint erst nach dem Laden |
| 17:44 | Königsheer über REDUCED_REF_PERCENT 30 verkleinert | statt Einheitenstärken zu ändern | trifft nur neue Spiele mit der Option, kein Eingriff in Kämpfe | Landeziele der Könige und Nahrungsregel unverändert |
| 18:08 | Hauptstadt-Vorschlag wechselt nur, wenn dort nicht mehr gegründet werden kann | statt bei 20 % besserem Platz | der Vorschlag sprang zwischen zwei Runden | CvGame.cpp |
| 18:26 | Kolonien unter Größe 4 ohne Rolle bekommen die Nahrungs- und Holz-Schritte | weicht von 'ohne Rolle exakt wie bisher' ab | ein Bürger als Staatsmann bei Größe 1 lässt die Kolonie stehen | nur Menschen, ab Größe 4 unverändert |
| 19:13 | Sklavenhandel bleibt aktiv (Nutzerentscheid) | abschalten | keine Aufstände in Casual; Kosten sind Rebellenanteil und Unzufriedenheit | Hinweis im Lagebild und im Schnellstart |
| 20:21 | Regel für Experten bei Größe 1 und 2 nicht geändert | Fischer automatisch fischen lassen | Regel funktioniert, Eingriff in die Spiellogik kurz vor dem Testabend | Hinweis im Lagebild bleibt |
| 21:40 | Rebellenanteil des Teams | nur Einwohner der Kolonien zählen | alle Kolonisten zählen wie in BTP | sonst verhindert genau die empfohlene Armee die Erklärung |
| 22:18 | Große Systeme aus PLAN.md (Kronaufträge im Koop, Marktzyklen, Silberrausch, gemeinsame Meilensteine) | nicht in 0.22 gebaut | Neue Spielregeln mit Einfluss auf den Gleichlauf am Abend vor der ersten Testpartie; Entscheidung offen | PLAN.md |
| 23:37 | Wechsel Mensch/KI | Regeln nicht neu aufbauen | Der Neuaufbau der Spielerregeln bei laufender Partie löschte im Code fast alle Boni des Spielers (Prüfbefund). Entfernt; wie bisher wird erst beim Laden neu aufgebaut. Offen für später. | CvGame.cpp |
| 08:14 | Kleine Randfälle bleiben | 1. zweites Schiff lädt für denselben Auftrag eine kleine Menge, 2. feste 3 Runden Fahrzeit, 3. keine Silberaufträge, wenn nur KI-Vorkommen erfasst sind | nicht geändert | selten, ohne Folgen für die Synchronität; der getestete Build bleibt unverändert |

## Verlauf

| Uhrzeit | Punkt | Ergebnis | Commit |
| --- | --- | --- | --- |
| 09:15 | Einrichtung Teil A | fertig, Funktionstest bestanden | siehe nächster Commit |
| 09:17 | 0.1 Spielgeschwindigkeit Casual | fertig, XML wohlgeformt | (dieser Commit) |
| 09:18 | 0.1 Europa-Überfahrt | erfüllt über Spielgeschwindigkeit Casual, keine Dateiänderung | (dieser Commit) |
| 09:19 | 0.1 Schwierigkeit Casual | fertig, XML wohlgeformt; Verladen der Zusatzeinheiten noch im Spiel zu prüfen | (dieser Commit) |
| 09:20 | 0.1 Standardwerte der Optionen | fertig | (dieser Commit) |
| 09:20 | 0.1 Fairer Start | fertig, XML wohlgeformt; nebenbei Portugals fehlerhafter Eintrag UNIT_FISHERMAN entfernt | (dieser Commit) |
| 09:21 | 0.1 Getrennte Märkte | fertig | (dieser Commit) |
| 09:21 | 0.1 Kolonialexperten käuflich | fertig, 10 Einheiten, XML wohlgeformt | (dieser Commit) |
| 09:22 | 0.1 Lernen durch Arbeit | fertig | (dieser Commit) |
| 09:22 | 0.1 Texte | fertig: Casual-Geschwindigkeit, Casual-Schwierigkeit (DE/EN), Pilger umbenannt | (dieser Commit) |
| 09:29 | 0.2 Spieloptionen (XML) | drei Optionen und Texte angelegt, XML wohlgeformt | (dieser Commit) |
| 09:34 | 0.2 Aufgedeckte Karte | C++ fertig, lokal gebaut; Review-Fund (Gründerväter-Punkte durch Aufdecken) behoben | (dieser Commit) |
| 09:34 | 0.2 Ureinwohner im Landesinneren | C++ fertig, lokal gebaut; Review: Rückfall eingebaut, falls ein Volk sonst kein Dorf bekäme | (dieser Commit) |
| 09:34 | 0.2 Fairer Start als Option | C++ fertig, XML zurück auf BTP plus zwei Korrekturen | (dieser Commit) |
| 09:35 | 0.2 Frühere Unabhängigkeit | geprüft: Schwelle ist schon 50 %, nur dokumentiert | (dieser Commit) |
| 09:36 | CI-Prüfung | Kompilieren auf GitHub klappt; mehrere Läufe scheiterten nur beim Hochladen, weil parallele Läufe dasselbe Snapshot-Release löschten. Workflow läuft jetzt pro Zweig nacheinander, ältere Läufe werden abgebrochen. | (dieser Commit) |
| 10:04 | 0.2 Auswandererschiff | gebaut, unabhängiges Review ohne Blocker (Verbesserungen übernommen); im Spiel getestet: Buchung kostet 100 Gold auf Casual, Meldung erscheint, Kolonist steht nach 2 Runden in der Hauptkolonie | (dieser Commit) |
| 10:16 | 0.1/0.2 Startausstattung Casual | Fehler gefunden und behoben; im Spiel geprüft: Pionier und Späher stehen am Kai in Europa | (dieser Commit) |
| 10:25 | CI rot seit Fairer Start | Ursache: neue Enum-Konstanten nur in der hartkodierten DLL bekannt; in HardcodedEnumSetup.h eingetragen, Debug-Build lokal erfolgreich | (dieser Commit) |
| 10:28 | Abnahme im Spiel | Neue Partie (Casual/Casual, alle drei Optionen an): 11 Runden gespielt (1492–1512), gespeichert, geladen, weitergespielt; PythonErr.log leer, kein XMLErr.log | – |
| 10:54 | 0.3 M10 Kurze Partie | schon durch 0.1 erfüllt, nur dokumentiert | (dieser Commit) |
| 10:54 | 0.3 M7 Kontext-Tooltips | gebaut, im Spiel geprüft (Nahrung: Proviant/Siedlungsgründer; Holz: Werkzeuge, Produktion, Schwarzpulver, Baumaterial; Olivenöl: Handelsware) | (dieser Commit) |
| 11:03 | 0.3 M1 Kolonie-Bilanz | gebaut; im Spiel nur teilweise geprüft (Tooltips erscheinen, die Testkolonie produziert aber nur Waren ohne Lagergrenze, die Lagerzeile selbst ist noch ungesehen) | (dieser Commit) |
| 11:13 | 0.3 M3 Europa-Bildschirm | gebaut; im Spiel geprüft (Erlös-Tooltip 200 Gold für 100 Holz, Rückfrage-Dialog mit Testschwelle 0 %, Verkauf danach korrekt); Preisfarben nicht sichtbar geprüft, weil sich in der Testrunde kein Preis änderte. Hinweis: Ändert man Python-Dateien bei laufendem Spiel, lädt das Spiel sie neu und wirft Fehler, bis der Europa-Bildschirm neu geöffnet wird (BTP-Verhalten) | (dieser Commit) |
| 11:14 | 0.3 M9 Hotkeys | schon vorhanden, Spickzettel TASTENKUERZEL.md geschrieben | (dieser Commit) |
| 11:47 | Doku für neue Sessions | ENTWICKLUNG.md, ROADMAP-1.0.md, CLAUDE.md aktualisiert, Hilfsskripte im Repo | siehe Commits |
| 12:30 | 0.4 Bildschirm | Größere Knöpfe ab 1400 Pixel, 32:9 begrenzt; Kolonie-Bildschirm auf 2560x1440 geprüft | siehe Commit |
| 12:30 | 0.4 Königsarmee | Neue Partie: Revolutionsberater zeigt 2 Hessen, 5 Linien-, 2 leichte Infanterie, 2 Kavallerie, 1 Dragoner, 3 Artillerie | siehe Commit |
| 12:30 | 0.4 Siedlungsplan | Im Spiel gesehen: grünes Hauptstadtfeld, zwei graue Nebenkolonien, Tooltip Hauptstadt und Werkstatt. Fehler gefunden und behoben: Spielwert ist im Landesinneren vor der ersten Kolonie 0, Nebenkolonien jetzt nach Erträgen; Kreise waren mit Goody-Kreisen verwechselbar, jetzt Feldfüllung | siehe Commit |
| 12:30 | 0.4 Lagebild | Im Spiel geprüft: Hinweis Kai, ✕, Zuklappen, Aufklappen, Bau-fertig-Hinweis nach Kauf, Klick springt zur Kolonie, im Kolonie-Bildschirm ausgeblendet; keine Python-Fehler. Nicht gesehen: Hunger, Lager, Rohstoff, Unabhängigkeit | siehe Commit |
| 12:58 | 0.5 Erste Schritte | Neue Partie: 0 von 7, Tipp zur ersten Kolonie. Spielstand mit Kolonie: 2 von 7, nächste Aufgabe Ureinwohner. ✕ blendet die Liste aus | siehe Commit |
| 12:58 | 0.5 BTP-Seite | Neues Konzept erhöht die Zahl der ConceptTypes; die DLL muss neu gebaut werden (Enum wird beim Build erzeugt), sonst Fehlermeldung beim Start. Mit neuer DLL startet das Spiel ohne Meldung. Seite im Fenstermodus nicht aufgerufen: Kategorie-Leiste liegt unter der Taskleiste | siehe Commit |
| 14:31 | 0.6 S/M/L | Liste zeigt Casual M (mittel), S (kurz), L (lang); Partie auf S startet ohne Fehler, Europa-Bildschirm ok | siehe Commit |
| 14:31 | 0.6 Lagebild | Neue Partie: Königsarmee 17 gegen 1, Hinweis Einheiten ohne Befehl. Tipp lief über den Rand: Feld breiter, Texte kürzer | siehe Commit |
| 14:31 | 0.6 Siedler-Kreise | Gebaut, im Spiel nicht gesehen: Startschiff lag mehr als 4 Felder vor der Küste, Ereignisfenster störten | siehe Commit |
| 14:50 | 0.8 Vorlage | Gebaut; Python lädt fehlerfrei, im Spiel nicht ausgelöst: kein Spielstand mit zwei Kolonien, Testpartie durch Ereignisfenster blockiert | siehe Commit |
| 15:37 | Übersicht guter Gründungsplätze | Wunsch: in den ersten 3–5 Runden alle guten Plätze zeigen, damit man sie fair aufteilen kann. Gelbe Kreise auf der ganzen aufgedeckten Karte bis Runde 5; im Spiel geprüft (Tooltip „Guter Gründungsplatz“). Beim Test lag ein Platz auf Sumpf, BTP warnt dort vor ungesundem Gelände; solche Plätze sind jetzt ausgeschlossen. | CvGame.cpp |
| 15:37 | Bauvorschlag und Feindwarnung | Bauvorschlag im Lagebild, im Spiel geprüft („São Salvador baut nichts; Vorschlag: Landungssteg“). Das Auswahlfenster des Spiels sperrt das Lagebild, solange es offen ist; nützlich ist „bauen“ daher vor allem eine Runde vor Fertigstellung (Bauliste füllen, bevor das Fenster kommt). Feindwarnung schlug im Test bei einem Tier neben der neuen Kolonie an. | CasualDashboard.py |
| 15:38 | Testanleitung | docs/casual/TESTPARTIE.md für die Testpartie des Nutzers; BTP-Unterschiede, ROADMAP und CLAUDE.md auf Stand 0.8. BTP-Prüfskripte (xml_validation, CPP_line_checker, python_enum_check) laufen ohne Fehler. | docs/casual |
| 17:09 | Audit 0.8 | Unabhängiger Prüfer über den gesamten Casual-Code: kein Desync-Risiko gefunden (Plan-Cache nur in Anzeige, keine Zufallszahlen, Befehle über sendDoTask/sendPushOrder). Behoben: Lieferung (Grundvorrat, Baustoffe, Kreis), Feindwarnung bei Tieren, Kai-Zählung, Nebel-Leck der Plan-Markierungen, Plan aus altem Spiel nach Neustart, Anzeige schrieb Gründungswerte (jetzt nur gelesen), Auswandererschiff buchte auch Artillerie/Wagen. Hotseat mit 2 Menschen getestet: Lagebild wechselt den Spieler, fremde Werte „?“, PythonErr.log leer. | CasualDashboard.py, CvGame.cpp, CvPlayer.cpp |
| 17:09 | Mehrspieler-Anleitung | docs/casual/MEHRSPIELER.md: gleiche Version über das CI-Paket casual-snapshot (auch der Gastgeber, Git-Ordner umbenennen), Verbindung über virtuelles LAN oder direkte IP (UDP 2056), OOS-Vorgehen. | docs/casual |
| 17:23 | Kartentest | BTP hat nur das Kartenskript FaireWeatherTweakEx; Unterschiede über Größe, Landverteilung, Landmasse, Klima. Bisher nur Winzig getestet. Riesig + Viele Inseln: gelbe Kreise ja, grünes Hauptstadtfeld fehlte (BTP-Gründungswert 0 zu Spielbeginn). Rückfall eingebaut; Riesig + Wenige Inseln danach mit Hauptstadt, Tooltip korrekt, Runde mit 5 Nationen unter 10 s, PythonErr.log leer. | CvGame.cpp |
| 17:51 | Ratgeber | Fünf Hinweise nach Spiellogik und KI-Regeln (Experte im falschen Beruf, fehlende Baumaterialien, Kolonie ohne Soldat, keine Glocken, lehrendes Dorf). Geprüft: BTP-Checker (Enum-Prüfung verlangte UnitClassTypes statt getInfoTypeForString), Testaufbau mit nachgebauten Spielobjekten, 2 Runden im Spiel ohne Python-Fehler. Nicht im Spiel gesehen: eine Kolonie zu gründen gelang im Test nicht (Weltenbauer-Kolonisten sind Siedler ohne Ausrüstung, die KI besetzte die Plätze). | CasualDashboard.py |
| 17:53 | Spieler-Doku | WAS-IST-NEU.md und INSTALLATION.md. Fakten aus CHANGELOG geprüft (Startausstattung Casual, Auswandererschiff), Menünamen aus den Spieltexten (LAN-Spiele, Direkte IP-Verbindung, Mod laden). Paketgröße 1,3 GB, entpackt 2,1 GB. | docs/casual |
| 18:03 | Lagebild schlanker | Auf Wunsch: durchscheinend, schmal, Vergleich und Unabhängigkeit unten und zuklappbar. Im Spiel geprüft: alle drei Hintergründe, Vergleich auf/zu, Zu- und Aufklappen, Tooltip mit Ratschlag, Rundenwechsel ohne Python-Fehler. Gefunden und behoben: die zugeklappte Zeile nahm keine Klicks an (nur Text ohne Feld dahinter). | CasualDashboard.py |
| 18:22 | Karte Faire Streifen | Kartenskript gebaut und offline mit nachgebauten Spielobjekten geprüft: 7 Größen x 3 Würfe, jeweils 0 abweichende Felder zwischen den Streifen, Plätze mit 18-21 Nahrung im Umkreis, Dorf-Felder in allen Streifen gleich (bei Stämmen = Vielfaches der Nationen). Test im Spiel stand aus: Bildschirm gesperrt, keine Eingabe möglich. | PrivateMaps/Casual_Faire_Streifen.py |
| 19:04 | Faire Streifen im Spiel getestet | Drei Partien gestartet. Gefunden: Dorfwahl würfelt 0-300 je Feld, daher Dörfer verschieden trotz gleichem Land; die Kartengröße legt die Stammeszahl fest (Winzig 3, Klein 4, Normal 7). Behoben: kein Würfel, wenn das Kartenskript die Dorf-Felder nennt; Streifengröße als eigene Option. Ergebnis: Klein 4+4 je 12 Dörfer, Winzig 3+3 je 16 Dörfer, jeweils in allen Streifen an denselben Stellen; PythonErr.log leer. | CvPlayerAI.cpp, Casual_Faire_Streifen.py |
| 19:18 | Faire Streifen 4+8 getestet | Im Spiel Groß mit 4 Kolonialmächten und 8 Stämmen: je 10 Dörfer, in allen Streifen an denselben Stellen, PythonErr.log leer. Ohne Spiel 200 Karten (4 Streifengrößen, 4+4 und 4+8): immer 0 Abweichungen. Streifengröße Klein lässt bei 8 Stämmen nur 23 Dorf-Felder je Stamm. | KARTE-FAIRE-STREIFEN.md |
| 19:53 | Feste Versionsnummern | Tags casual-v* bauen ein bleibendes Release mit eigenem Zip-Namen. Snapshot bleibt zum Ausprobieren. Erste feste Version casual-v0.8. | main.yml, build.yml, INSTALLATION.md |
| 20:07 | Updater im Paket | Casual-Update.bat/.ps1 getestet in einem Testordner: echter Download von casual-v0.8 (1,2 GB), Ordnertausch mit Sicherung ButThePeople-v0.7, Hilfs-DLLs kopiert; danach 'kein Update nötig'; Git-Ordner und unbekannte Version werden abgelehnt. Erste Version mit Updater: casual-v0.8.1. | Casual-Update.ps1, build.yml |
| 19:26 | Tausch-Skript für den Entwickler-Rechner | Casual-Tausch in einem Testordner geprüft: Partie (Download 0.8.1), erneut Partie (nichts zu tun), Entwicklung, Partie ohne Download, zurück. Git-Ordner jeweils unversehrt. | Casual-Tausch.ps1 |
| 21:41 | Direkte IP gibt es nicht | Im Spiel nachgesehen: Mehrspieler-Menü hat nur LAN-Spiele, Internet-Spiele, Heißer Stuhl, Per E-Mail spielen; die LAN-Lobby hat kein Feld für eine IP. Anleitungen korrigiert: virtuelles LAN (Radmin VPN, ZeroTier) ist der Weg. | INSTALLATION.md, MEHRSPIELER.md |
| 22:51 | OOS-Analyse und Plan 1.0 | Desync-Logs der Partie vom 14.12.: nur Jochens Rechner weicht ab (ab Rundenwechsel 1501→1504), seine Dateien sind identisch mit 0.8.1. Plan für 1.0 aus den Rückmeldungen der Partie angelegt. | PLAN-1.0.md |
| 23:05 | Plan 1.0 vervollständigt | Bestandsaufnahme aller Waren, Berufe, Einheiten, Gebäude, Märkte und der Karte; Entscheidungen von wajo eingearbeitet (21 Waren, Afrika-Experten, 2 Fische, Tiere/Wetter/Kriegsstämme weg); offene Punkte selbst entschieden und markiert. | PLAN-1.0.md |
| 23:27 | 0.9 umgesetzt | Wetter, wilde Tiere, Kriegsstämme raus; Ureinwohner erklären keinen Krieg (DLL); Stämme je Partie eindeutig; weniger Unruhe; Streifenkarte S/M/L mit 2 Fischen an der Hauptstadt; Dashboard erklärt Unruhe. DLL gebaut, nicht im Spiel getestet (Bildschirm gesperrt). | Commits 142e949f, 2d5f7c11 |
| 23:27 | 0.10 Wirtschaft: 24 Waren | Umbau nach PLAN-1.0.md G1–G7 per wiederholbarem Skript economy_apply.py; stilllegen statt löschen (DLL kennt die Warenliste fest). economy_check.py 0 offene Fälle, XML wohlgeformt. Nicht im Spiel getestet. | economy_apply.py, economy_check.py, 18 XML, 3 Python |
| 23:31 | Brand in der Stadt geprüft | Spielstand vom 14.12. (Spieler 0): Hauptstadt in Runde 8 mit Unruhe-Zähler 2 bei Zufriedenheit 4 > Unzufriedenheit 2, Gold vorhanden. Damit scheiden Unzufriedenheit, Kriminalität und Hunger aus. Passend: unverteidigte Stadt ab Größe 5 (20 % je Runde, genau 2 Runden), seltener eine Ablehnung gegenüber der Kirche (Hauptstadt, 2 Runden) oder das Ereignis „Abenteurer“ (Verbrecher annehmen). | GameStateDump.log, CvPlayer::checkForMilitiaOrUnrest |
| 23:31 | Katastrophen aus, Radius geprüft | CHANCE_UNREST 0; 27 Katastrophen-Auslöser aus. Stadtradius wächst nicht (fest 2); Streifenkarte: Plätze ≥5 Reihen auseinander, kleiner Streifen 18 Reihen, keine Rinder mehr. 90 Testkarten fehlerfrei. | GlobalDefinesAlt.xml, CIV4EventTriggerInfos.xml, Casual_Faire_Streifen.py |
| 08:05 | 0.10 fertig gebaut | Pionier-Aufträge ohne Nutzen gesperrt, Befehlsleiste auf ein Gehe zu gekürzt, 25 Namen korrigiert, NAMEN.md und KOMPLEXITAET.md geschrieben. economy_check 0 offene Fälle, xmlcheck 0 Fehler. | CivEffects, InterfaceModeInfos, Text/*, PLAN-1.0.md |
| 08:27 | Weniger Tiefe (KOMPLEXITAET.md 1-5) | wajo hat alle fünf Vorschläge freigegeben. Stadtwerte ab Größe 8, 12 Ausbaustufen und 4 Landtransporte für Europäer gesperrt, Flucht/Aufstand aus (DLL-Schutz für Chance 0), Nachfrage-Ereignisse aus. Arzt, Krankenhaus, Taverne, Gerichte geprüft: nur Hämmer und Werkzeug, Berufe ohne Warenbedarf. DLL neu gebaut, weil die Defines in der DLL fest einkompiliert werden. | GlobalDefinesAlt, CivEffects, CvCity.cpp, FatherInfos, EventInfos, BuildingInfos |
| 09:00 | Treck zurück | wajo wünscht einen Wagen mit 4 Plätzen; Treck (4 Plätze, braucht Sägewerk) wieder erlaubt. | CivEffects, FatherInfos, economy_apply.py |
| 10:16 | 0.11 gebaut (Aufgaben 1–3 aus UMSETZUNG-1.0.md) | Drei Opus-Agenten parallel. DLL gebaut. Prüfskripte fehlerfrei, Python nur per Durchsicht auf 2.4 geprüft. Nicht umgesetzt: Aufschlag für Kombinationswaren, eigene Streifen-Regel. Nichts im Spiel getestet. | siehe CHANGELOG 0.11 |
| 10:40 | 0.12 gebaut (Aufgaben 4–8 aus UMSETZUNG-1.0.md) | Drei Opus-Agenten parallel, dazu unabhängige Prüfung von 0.11 (kein Sync-/Absturzfund, drei Kleinigkeiten). DLL-Bau samt Python-Prüfung fehlerfrei. Abweichungen: Nahrungsüberschuss +2 nicht umgesetzt (nur ≥ 0); Transportregeln nur bei Vollautomatik; Ein-/Ausfuhr kennt keine Einfuhrschwelle 50, gesetzt wird der Sollbestand 90. Nichts im Spiel getestet. | siehe CHANGELOG 0.12 |
| 10:51 | Prüfung 0.12 | Unabhängiger Agent: kein Sync-, Absturz- oder Hängerfund; KI, Ureinwohner, König unverändert. Drei Logikfunde behoben, DLL neu gebaut. | CvCityAI.cpp, CasualDashboard.py |
| 11:26 | Fehlende Entwurfspunkte eingebaut | Vier Opus-Agenten: Nahrung +2, Kombinationswaren, Streifen-Regel, Transport auf Handrouten, Plan-Karten-Lücken. DLL-Bau fehlerfrei. Nichts im Spiel getestet. | siehe CHANGELOG 0.12 |
| 11:54 | Partie im Code durchgegangen (4 Spieler, 4 Stämme) | Vier Opus-Agenten: Runden 1–20, Runden 20–100, Ureinwohner/König/Spielende, Mehrspieler-Zug. Kein Sync-/Absturzfund; rund 30 Logik- und Bedienfunde, von drei Agenten behoben. DLL gebaut, Prüfskripte fehlerfrei, 81 Testkarten fehlerfrei. Nichts im Spiel getestet. | siehe CHANGELOG 0.12 |
| 12:06 | Schlussprüfung und Siedlungsgründer-Zeile | Unabhängige Prüfung des Korrektur-Commits: kein Sync-/Absturzfund, ein bestätigter Fehler (Tabellen beim Laden) behoben. Lagebild nennt jetzt, was für die nächste Kolonie fehlt (Wunsch wajo). DLL neu gebaut. | CvGameAI.cpp, CvCityAI.cpp, CasualDashboard.py |
| 13:11 | Runde 2: Prüfungen aller Gebäude, Waren, Optionen, zweite Partie; erster Start im Spiel | Sechs Opus-Prüfungen und vier Korrektur-Agenten. Erster echter Spielstart fand einen Ladefehler (Elementreihenfolge bei zwei Pflanzern, seit 0.10), behoben. Danach Hauptmenü, Spielstart auf der Streifenkarte, Koloniegründung, Kolonie-Bildschirm und alle 16 Schaltflächen der Leiste ohne Python-Fehler. Hilfetexte noch in Arbeit. | siehe CHANGELOG 0.13 |
| 15:10 | Prüfrunden A und B | Runde A (Inselkarte, alle Ketten und Gebäude) und Runde B (große Karte bis Kriegsende) mit Opus; Funde behoben, DLL Build 1230. Wichtigster Fund: verstecktes 40-Runden-Limit nach der Unabhängigkeitserklärung. Automatische Garnison bewusst nicht gebaut (Risiko). | siehe CHANGELOG 0.14 |
| 15:39 | Prüfrunden C und D | Runde C (alle Bildschirme im Code) und Runde D (Texte, halb entfernte Mechaniken) mit Opus; Funde behoben, DLL Build 1240. Kontrollstart im Spiel scheiterte am Renderer des Rechners (Invalid 3D device type), nicht an der Mod. | siehe CHANGELOG 0.15 |
| 16:54 | Prüfrunden E und F | Runde E (Mehrspieler) ohne bestätigte OOS-Quelle; Runde F (Schlussprüfung des Diffs) ohne Absturz- oder Ladefehler. Funde behoben, Prüfsummen-Werkzeug im Mod-Ordner, Build 1260. | siehe CHANGELOG 0.16 |
| 17:44 | Spielsitzung und Prüfrunde G | Build 1260 im Spiel geprüft (Gründung, Kolonie-Bildschirm, Import, Berater, Colopädie, Europa, Afrika; kein Python-Fehler). Sechs Funde daraus und die Funde der Runde G (spätes Spiel, Unabhängigkeit; Rechenmodell) behoben. Build 1280; lädt fehlerfrei, im Spiel noch nicht gesehen (Renderer-Fehler bei ausgeschaltetem Bildschirm). | siehe CHANGELOG 0.17 |
| 18:08 | Zweite Spielsitzung und Prüfung von 0.17 | Build 1280 im Spiel: Gründungstext, Kolonie-Bildschirm ohne Hilfe-Fenster, Schwerpunkt-Liste, Options-Warnung bestätigt; kein Python-Fehler. Funde (grünes Feld sprang, Warte-Schritt erschien nicht, Pionier ohne Rückmeldung, abgeschnittene Hinweise, Königsheer im Krieg zu niedrig gezählt) behoben. Build 1290 lädt fehlerfrei, im Spiel noch nicht gesehen. | siehe CHANGELOG 0.18 |
| 18:26 | Dritte Spielsitzung | Build 1290 im Spiel: stabiles grünes Feld, Hinweise bei falscher und richtiger Einheit, kürzeres Lagebild bestätigt; neun Runden ohne Python-Fehler. Fund: einziger Bürger wurde Staatsmann, weil die Casual-Regeln ohne Rolle nicht liefen. Behoben, Build 1300; im Spiel noch nicht gesehen. | CvCityAI.cpp |
| 19:13 | Vierte Spielsitzung und Runde 0.20 | Build 1300 im Spiel: erster Bürger Zimmermann, bei Größe 2 blieb die Zimmerei ohne Holz leer. Zwei Opus-Prüfungen (Commits 0.18/0.19; Sklaven, Afrika, frühe Ereignisse): kein Absturz- oder Sync-Risiko. Behoben: Bürgerregel unter Größe 4 mit Hysterese und Expertenschutz, grünes Feld der Mitspieler, Sklaven-Hinweis im Lagebild, sechstes Erfolgsfenster aus, Doku. Build 1310, im Spiel noch nicht gesehen. | CvCityAI.cpp, CvGame.cpp, CasualDashboard.py, docs |
| 20:21 | Fünfte Spielsitzung | Build 1310 im Spiel: Größe 1 Holzfäller, Größe 2 Holzfäller und Zimmermann (+6 Produktion, Holz +1, Nahrung +2), über drei Runden stabil, kein Staatsmann, Python-Protokoll leer. Zwei Anleitungstexte im Lagebild rieten noch zum Setzen von Hand; korrigiert. Ein Experte (Fischer) als Gründer arbeitet als Holzfäller; das Lagebild weist darauf hin. | CIV4GameText_Casual_Lagebild.xml |
| 21:40 | Sechste Spielsitzung: Größe 3–5 und Unabhängigkeitskrieg | Mit einem Testaufbau (nicht im Repo) drei Kolonien bis zur Erklärung und acht Runden Krieg gespielt. Bestätigt: Erklärung bei 58 %, Verfassungswahl, Königsflotte kommt nach rund vier Runden, landet und greift an. Blocker gefunden: Soldaten drückten den Rebellenanteil von 58 auf 25 %. Dazu fehlte kleinen Kolonien ohne Schwerpunkt ab Größe 4 der Zimmermann. Beides behoben und im Spiel nachgeprüft (Build 1350). Python-Protokoll leer. Offen: Sieg im Krieg, Mehrspieler. | siehe CHANGELOG 0.21 |
| 22:18 | Planabgleich und Runde 0.22 | Alle Pläne gegen den Code geprüft: rund 40 Punkte gebaut, nicht alles. Nachgebaut: siehe CHANGELOG 0.22. Build 1370 im Spiel: Staatsmänner-Hinweis (Vorhersage für 50 % über vier Runden stimmig: 21, 31, 41, 49 %, noch eine Runde; den Schritt auf 50 % selbst nicht mehr abgewartet), „Rathaus ist voll“, Ladung wiederholen (3700 - 2300 = 1400 Gold), Gebäudehinweis Regierungspalast. Fund dabei: Namen mit Akzent brachen die Ereignisbehandlung ab; behoben und im Spiel bestätigt. Nicht im Spiel gesehen: Zeile zum Sonderfeld, Wellenabstand auf Casual L, Sklavenbarke, alles im Mehrspieler. | siehe CHANGELOG 0.22 |
| 23:37 | Runde 0.23: alle offenen Planpunkte | Gebaut: Kronaufträge, Marktschwankungen, Silberrausch, Meilensteine, automatischer Verkauf in Europa, Bekannte Küste, Einfache Wirtschaft, 32:9-Leiste, Dorf in 6 Feldern, Zwischenspeicher. Drei unabhängige Prüfungen, ihre Befunde behoben (siehe CHANGELOG 0.23). Im Spiel gesehen (Testaufbau nicht im Repo, Build 1390): Schiffe laden, fahren, verkaufen und kehren von selbst zurück; Kronauftrag 150 Tabak in zwei Fahrten erfüllt, 560 Gold erhalten; Tabakpreis bei Überangebot 5 → 3, bei Nachfrage 5 → 8; Meilensteine Kolonien und Einwohner; Speichern und Laden erhält Auftrag, Markt und Silber. Build 1400: normaler Start auf Faire Streifen. Bekannte Küste im Spiel gesehen, dabei verrieten grüne Kreise verborgene Fundstellen (behoben, danach nicht erneut angesehen). Python-Protokoll durchgehend leer. Nicht im Spiel gesehen: verfehlter Auftrag, leeres Silbervorkommen, Schiffsgruppen und Rückruf auf Route, Regeln der Einfachen Wirtschaft in einer Kolonie, 32:9, Mehrspieler. | siehe CHANGELOG 0.23 |
| 08:14 | Version 0.24 (Build 1450) | Silber endet nach 60–80 % der geplanten Runden; automatische Schiffe laden nach Kronauftrag und Preis; Lücken im Lagebild geschlossen. Zwei Opus-Prüfungen: freigegeben. Im Spiel getestet (Testkarte ab Runde 82): Silberende mit Warnung, erfüllter und verfehlter Kronauftrag, automatischer Verkauf, Einfache Wirtschaft, Tooltips der sechs Optionen, Speichern und Laden. Dabei gefunden und behoben: Beförderung schaltete die Automatik ab; Silberanzeige zählte eine Runde zu wenig; Kronauftrag über fast leeres Silber. Nicht getestet: mehrere Rechner, Laden eines Spielstands aus 0.23 | CasualDynamics.cpp, CvSelectionGroupAI.cpp, CvUnit.cpp, CasualDashboard.py |
| 00:45 | Version 0.25 (Build 1460): OOS im Mehrspieler | Logs und Spielstände der Testpartie ausgewertet, mit zwei und drei Spielinstanzen nachgestellt. Flugschreiber und Zustandsvergleich gebaut; damit und mit Opus-Prüfungen sieben Ursachen gefunden und behoben: Auswanderer beim Laden ausgewürfelt, Stadtansicht schreibt in die Kolonie, KI-Werte nach dem Beitritt, fehlender Nummernzähler leerer Listen (Antwort auf Ereignis ging verloren), Reihenfolge der Einheiten, versteckte Einheit durch das Baufenster, Bürgerverteilung auf mehreren Prozessorkernen. Letzter Test: drei Spieler, einer steigt spät ein, mehrere Runden ohne OOS, Zustand auf allen Instanzen gleich. Nicht getestet: mehrere echte Rechner, späte Partie mit Krieg | siehe CHANGELOG 0.25 |
| 05:30 | 0.25 (Build 1461): Dauertests gegen OOS | Prüf-DLL (nicht im Repo) spielt mit 2 bis 3 Instanzen selbst, füllt neuen Speicher auf jeder Instanz anders, schickt zufällige Spielerbefehle und vergleicht jede Runde den ganzen Spielzustand. Gefunden und behoben: Lesen hinter dem Ende der Warenliste eines Berufs (wichtigste verbliebene OOS-Quelle), Zugriff auf gelöschte Kolonie (Absturz) und weitere, siehe CHANGELOG. Neun Läufe mit zusammen rund 770 Runden ohne Abweichung im gemeinsamen Zustand (zwei davon endeten mit dem Absturz der gelöschten Kolonie, nach der Korrektur keiner mehr), darunter Wiedereinstieg in die laufende Partie, dritter Spieler steigt ein, Europahandel, Team aus zwei Menschen. In einem Lauf trennten sich beide Instanzen in Runde 45 ohne OOS (eine Netznachricht kam nie an); die Wiederholung lief 91 Runden durch, Ursache offen. Die fertige DLL zusätzlich mit drei Instanzen kurz gespielt. Nicht getestet: mehrere echte Rechner, unterschiedliche Spielsprachen | siehe CHANGELOG 0.25 |
