# Changelog Colonization Casual

Jede Änderung gegenüber BTP (Basis: Commit 05be9857 vom 20.10.2026) mit Datei und altem → neuem Wert.

## Unveröffentlicht

- Projekt-Dokumentation unter `docs/casual/` und `CLAUDE.md` angelegt.
- GitHub Actions bauen jetzt auch auf dem Zweig `casual` einen Snapshot-Build.

### Version 0.1

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Spielgeschwindigkeit „Casual“ | `Assets/XML/GameInfo/CIV4GameSpeedInfo.xml` | – (schnellste Stufe `GAMESPEED_TAC_QUICK`: 450 Züge à 16 Monate, 75 %) | neue Stufe `GAMESPEED_CASUAL` am Listenende: 160 Züge à 24 Monate, Wachstum/Ausbildung/Bau/Gründerväter/Generäle 50 %, Lager 100 %, `iRevolutionTurns` 40 |
| Texte Spielgeschwindigkeit | `Assets/XML/Text/XML_AUTO_UTF8_GameSpeedInfo.xml` | – | `TXT_KEY_GAMESPEED_CASUAL`, `TXT_KEY_GAMESPEED_CASUAL_HELP` (Deutsch, Englisch; andere Sprachen Englisch) |
| Europa-Überfahrt Osten 1, Westen 2 | `Assets/XML/GameInfo/CIV4EuropeInfo.xml` | Osten 2, Westen 4, Norden 2, Süden 4 | unverändert. `CvPlayer::calculateEuropeTravelTime` multipliziert die Fahrtdauer mit `iGrowthPercent` der Spielgeschwindigkeit; auf „Casual“ (50 %) ergibt das Osten 1, Westen 2, Norden 1, Süden 2. |
| Schwierigkeit „Casual“ | `Assets/XML/GameInfo/CIV4HandicapInfo.xml` | – (leichteste Stufe `HANDICAP_PILGRIM`: 1000 Gold, keine Zusatzeinheiten) | neue Stufe `HANDICAP_CASUAL` als erste Stufe (Kopie von Pilger): `iGold` 2000, `iStartingWorkerUnits` 1, `iStartingExploreUnits` 1 |
| Texte Schwierigkeit | `Assets/XML/Text/XML_AUTO_UTF8_HandicapInfo.xml` | – | `TXT_KEY_HANDICAP_CASUAL`, `TXT_KEY_HANDICAP_CASUAL_HELP` |
| Option „Reduzierte Königsarmee“ standardmäßig an | `Assets/XML/GameInfo/CIV4GameOptionInfos.xml` `GAMEOPTION_REDUCED_REF` | `bDefault` 0 | `bDefault` 1 |
| Option „Beliebiger Anführer“ standardmäßig an und sichtbar | `Assets/XML/GameInfo/CIV4GameOptionInfos.xml` `GAMEOPTION_LEAD_ANY_CIV` | `bDefault` 0, `bVisible` 0 | `bDefault` 1, `bVisible` 1 |
| Fairer Start | `Assets/XML/Civilizations/CIV4CivilizationInfos.xml` `FreeUnitClasses` der acht Kolonialnationen | England: Karavelle, Kolonist (Dragoner), Prediger · Frankreich: Karavelle, Jäger, Missionar · Spanien: Caravela Redonda, Konquistador, Kolonist, Missionar · Niederlande: Fleute, Zimmermann, Kolonist (Dragoner) · Portugal: Karacke, Späher, `UNIT_FISHERMAN` (fehlerhafter Klassenname) · Dänemark: Karavelle, Fischer, Kolonist (Dragoner) · Schweden: Karavelle, Bauer, Kolonist (Dragoner) · Russland: Karavelle, Jäger, Handelsexperte | alle: Caravela Redonda (3 Laderaum, 5 Züge), Kolonist als Dragoner, Kolonist als Siedler, dazu je eine Spezialeinheit: England Prediger, Frankreich Jäger, Spanien berittener Konquistador, Niederlande Zimmermann, Portugal Späher, Dänemark Fischer, Schweden Bauer, Russland Handelsexperte. Traits unverändert. |
| Getrennte Märkte | `Assets/XML/GlobalDefinesAlt.xml` `EUROPE_MARKET_CORRELATION_PERCENT` | 25 | 0 (Handel eines Spielers verändert nur noch die Preise seines eigenen Königs) |
| Kolonialexperten in Europa käuflich | `Assets/XML/Units/CIV4UnitInfos.xml`: Tabak-, Baumwoll-, Indigo-, Zucker-, Kaffee-, Roter-Pfeffer-Pflanzer, Koka- und Ahornsirup-Sammler, Robbenjäger, Fallensteller | `iEuropeCost` -1, `iEuropeCostIncrease` 0 (nur Port Royal, 1500) | `iEuropeCost` 1200, `iEuropeCostIncrease` 200 (wie Pelzhändler und andere Handwerker-Experten). Auf „Casual“ halbiert die Spielgeschwindigkeit den Preis auf 600. Einwanderungsgewicht bleibt 0. |
| Lernen durch Arbeit | `Assets/XML/GlobalDefinesAlt.xml` `LBD_PRE_ROUNDS_EXPERT`, `LBD_PRE_ROUNDS_FREE` | 30, 30 | 20, 20. `CvCity::doLbD` multipliziert beide mit `iTrainPercent`; auf „Casual“ (50 %) sind es damit 10 Runden, auf Normal 20. |
| Texte | `Assets/XML/Text/XML_AUTO_UTF8_HandicapInfo.xml` `TXT_KEY_HANDICAP_PILGRIM` | „Pilgrim (Easiest)“ / „Pilger (am leichtesten)“ | „Pilgrim (Very Easy)“ / „Pilger (sehr leicht)“, weil jetzt „Casual“ die leichteste Stufe ist. Texte für die Optionen „Freie Wahl des Anführers“ und „Kleineres Königliches Expeditionskorps“ waren in BTP schon vorhanden. |

### Version 0.2

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Neue Spieloptionen | `Assets/XML/GameInfo/CIV4GameOptionInfos.xml`, Texte in `Assets/XML/Text/XML_AUTO_UTF8_GameOptionInfo.xml` | – | `GAMEOPTION_REVEAL_MAP` („Aufgedeckte Karte“), `GAMEOPTION_NATIVES_INLAND` („Ureinwohner im Landesinneren“), `GAMEOPTION_FAIR_START` („Fairer Start“) am Listenende, alle `bDefault` 1, `bVisible` 1. Die Wirkung steckt in der DLL (folgende Zeilen). |
| Aufgedeckte Karte | `Project Files/DLLSources/CvGame.cpp` `setInitialItems` | Karte zu Beginn verdeckt | Mit `GAMEOPTION_REVEAL_MAP` deckt `CvMap::setRevealedPlots` nach dem Platzieren aller Einheiten und Dörfer die ganze Karte für jedes Kolonialteam auf (auch Besitzer, Dörfer, Ressourcen). Die Gründerväter-Punkte für Erkundung, die das Aufdecken sonst je Feld vergibt, werden für diesen Schritt zurückgerechnet. Läuft beim Spielstart auf allen Rechnern gleich, kein Zufall. |
| Ureinwohner im Landesinneren | `Project Files/DLLSources/CvPlayerAI.cpp` `AI_foundValue`, `AI_foundValueNative`, `AI_createNativeCities` | Dörfer und Startplätze der Ureinwohner auch an der Küste | Mit `GAMEOPTION_NATIVES_INLAND`: Startplätze von Ureinwohnern an der Küste zählen nur ein Zehntel; Dörfer nie direkt am Meer (Seen zählen nicht), Dörfer bis zwei Felder vom Meer nur ein Viertel so attraktiv. Findet ein Volk so gar keinen Dorfplatz, gründet es nach den alten Regeln. |
| Fairer Start als Option | `Project Files/DLLSources/CvPlayer.cpp` `initFreeUnits`; `Assets/XML/Civilizations/CIV4CivilizationInfos.xml` | 0.1: Startausstattung fest im XML | XML wieder auf BTP-Stand (mit zwei Korrekturen: Portugal `UNIT_FISHERMAN` → `UNITCLASS_FISHERMAN`; Russland: Handelsexperte vor Jäger). Mit `GAMEOPTION_FAIR_START` bekommt jede Kolonialnation Caravela Redonda, Kolonist als Dragoner, Kolonist als Siedler und die erste Landeinheit ihrer BTP-Liste, die kein Kolonist ist (England Prediger, Frankreich Jäger, Spanien berittener Konquistador, Niederlande Zimmermann, Portugal Späher, Dänemark Fischer, Schweden Bauer, Russland Handelsexperte). Ohne Option gilt die BTP-Ausstattung. Ersetzt die 0.1-Zeile „Fairer Start“. |
| Frühere Unabhängigkeit | `REBEL_PERCENT_FOR_REVOLUTION` (Grundspiel `Assets/XML/GlobalDefines.xml`; in BTP fest einkompiliert über `Project Files/bin/xml_enum_gen.pl`) | 50 | unverändert 50: Die Unabhängigkeit ist schon ab 50 % Rebellen möglich, auf allen Geschwindigkeiten und Schwierigkeiten. `CvTeam::canDoRevolution` rechnet den Anteil über das ganze Team. Keine Änderung nötig. |
| CI | `.github/workflows/main.yml` | parallele Läufe | `concurrency` pro Workflow und Zweig, `cancel-in-progress: true` (verhindert, dass sich parallele Snapshot-Releases gegenseitig löschen) |
| Auswandererschiff | `Project Files/DLLSources/CvPlayer.cpp/.h` (`bookEmigrantShip`, `doEmigrantShip`, Erstattung in `loadUnitFromEurope` und `interceptEuropeUnits`), `CvEnums.h` + `CyEnumsInterface.cpp` (`PLAYER_ACTION_EMIGRANT_SHIP`), `CyPlayer*.cpp/.h`, `Assets/Python/Screens/CvEuropeScreen.py`, Texte in `Assets/XML/Text/CIV4GameText_Colonization_utf8.xml` | – (Einheiten in Europa brauchen ein eigenes Schiff) | Neuer Knopf im Europa-Bildschirm links neben „Kaufen“: Alle Wartenden am Kai fahren gegen eine Gebühr nach der Hauptkolonie (Hauptstadt, sonst erste Kolonie). Gebühr je Person 200 × Ausbildungs-% (Casual 100 Gold, Normal 200), Dauer 4 × Wachstums-%, mindestens 2 Runden (Casual 2, Normal 4). Gebuchte Einheiten tragen ein Segel-Symbol; wer doch auf ein eigenes Schiff geladen wird, bekommt die Gebühr zurück, ebenso bei der Unabhängigkeitserklärung. Die Buchung läuft als Spieleraktion über das Netz (mehrspielertauglich) und steckt im gespeicherten Reisezähler der Einheit (Spielstände bleiben kompatibel). KI nutzt das Schiff nicht. |
| Zusatzeinheiten der Schwierigkeit „Casual“ | `Project Files/DLLSources/CvPlayer.cpp` `initFreeUnits`, `addFreeUnit` | `iStartingWorkerUnits`/`iStartingExploreUnits` wirkten bei Kolonialnationen nie (BTP-Fehler: `addFreeUnitAI` sucht nur Einheiten, die eine Kolonie bauen kann); Landeinheiten ohne Platz auf dem Schiff wären im Meer gelandet | Kolonialnationen bekommen dafür direkt einen erfahrenen Pionier bzw. erfahrenen Späher. Ist das Startschiff voll, warten Landeinheiten am Kai in Europa (abholen per Schiff oder Auswandererschiff). Die KI-Zusatzeinheiten der schweren Stufen bleiben beim alten Weg. |
| CI-Build (dynamische DLL) | `Project Files/DLLSources/HardcodedEnumSetup.h` | `UNITCLASS_CARAVELA_REDONDA`, `UNITCLASS_PIONEER`, `UNITCLASS_SCOUT`, `PROFESSION_DRAGOON`, `PROFESSION_SETTLER` fehlten | eingetragen, damit auch die nicht-hartkodierte Debug-DLL (CI) kompiliert |

### Version 0.3

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| M10 Kurze Partie | – | – | bereits mit 0.1 umgesetzt (Spielgeschwindigkeit „Casual“, 160 Runden); keine weitere Änderung |
| M7 Kontext-Tooltips | `Project Files/DLLSources/CvGameTextMgr.cpp/.h` (`setYieldPriceHelp`, neu `setYieldUsageHelp`), Texte in `CIV4GameText_Colonization_utf8.xml` | Tooltip einer Ware zeigt nur Name und Preise | zusätzlich, aus den XML-Daten erzeugt: „Wird verarbeitet zu …“ (Berufe, die die Ware verbrauchen), „Ausrüstung für …“ (Berufe), Baumaterial für Gebäude/Einheiten, sonst „Handelsware“. Gilt im Kolonie- und Europa-Bildschirm und im Handelsfenster. |
| M1 Kolonie-Bilanz | `Project Files/DLLSources/CvGameTextMgr.cpp` (`setYieldHelp`), `Assets/Python/Screens/CvMainInterface.py`, Texte | Kolonie-Bildschirm zeigt Lager und Netto-Ertrag je Ware, aber keine Vorschau | Tooltip der Ware im Kolonie-Bildschirm: „Lager voll in n Runden (Lager/Platz)“, ab 2 Runden als Warnung; „Lager überfüllt: der Überschuss geht verloren“; bei Verbrauch „Vorrat reicht noch n Runden“. Der Netto-Ertrag unter dem Warensymbol wird orange statt grün, wenn das Lager in 2 Runden überläuft. Waren ohne Lagergrenze (Nahrung, Holz, Stein, Lehm) bekommen keine Lager-Vorschau. |
| M3 Besserer Europa-Bildschirm | `Assets/Python/Screens/CvEuropeScreen.py`, Texte | „Alle Güter verkaufen“ ohne Vorschau und ohne Rückfrage; keine Preisentwicklung | Tooltip von „Alle Güter verkaufen“ zeigt den Erlös zu heutigen Preisen und die Steuer. Ab 30 % Steuer fragt ein Dialog des Königs nach (Erlös, Anteil der Krone), Knopf „Verkaufen“. Verkaufspreise in der Warenleiste werden grün, wenn sie seit einer früheren Runde gestiegen sind, orange, wenn sie gefallen sind (nur Anzeige, gilt ab dem zweiten Besuch in einer neuen Runde, nicht gespeichert). Sammelverkauf gab es schon (Knopf am Schiff). |
| M9 Hotkeys | neu `docs/casual/TASTENKUERZEL.md` | – | Alle drei geforderten Kürzel gibt es schon in BTP (nächste Einheit `W`, Schiff entladen `Shift+U`, Kolonie wechseln `Pos1`/`Ende`); keine Spieländerung, nur ein Spickzettel aus den XML-Daten |
| Text Schwierigkeit „Casual“ | `Assets/XML/Text/XML_AUTO_UTF8_HandicapInfo.xml` `TXT_KEY_HANDICAP_CASUAL_HELP` (EN/DE) | „2000 Gold, ein zusätzlicher Späher und ein zusätzlicher Arbeiter“ | „rund 2000 Gold, dazu ein erfahrener Späher und ein erfahrener Pionier, die am Kai in Europa warten“ |

### Version 0.4

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Bildschirm 1440p | `Assets/Python/Screens/CvMainInterface.py` `SetGlobals` | Knöpfe 36/42/48 ab 1600x1024, keine größere Stufe | ab 1400 Pixel Höhe 44/52/60 |
| Bildschirm 32:9 | `CvMainInterface.py` `ASPECT_ADJUSTMENT`, `NUM_PLOT_LIST_BUTTONS` | Stadtausschnitt wächst mit der Breite; ≈ 64 Einheitenknöpfe pro Reihe auf 5120 | höchstens 16:9-Verhältnis; höchstens 30 Knöpfe, mittig |
| Fenstermodus | `docs/casual/SETUP-WINDOWS.md` | – | Anleitung Vollbild bzw. `ScreenHeight = 1360` |
| Königsarmee (Balance) | `Project Files/DLLSources/CvPlayer.cpp` `initFreeUnits`; Hilfetext `TXT_KEY_GAMEOPTION_REDUCED_REF_HELP` (EN/DE) | „Reduzierte Königsarmee“ senkt nur Mindestwert und Wachstum; Startarmee 30 Land- und 8 Seeeinheiten | zusätzlich Startarmee × `REDUCED_REF_PERCENT` (50 %) je Einheitentyp aufgerundet, z. B. 10 → 5 Linieninfanterie, 6 → 3 Artillerie |
| Rundenlimit | `XML_AUTO_UTF8_GameSpeedInfo.xml` `TXT_KEY_GAMESPEED_CASUAL_HELP` (EN/DE) | „160 Züge“ | „etwa 160 Züge … kein Zeitlimit“, Erklärung um mindestens 40 Züge |
| Siedlungsplan | `CvGame.cpp`/`.h` (`getCasualSiteRole`, Zeichnen in `updateColoredPlots`), `CvPlot.h` (`getFoundValueCached`), `CvGameTextMgr.cpp` `setPlotHelp`; Texte `TXT_KEY_CASUAL_SITE_*` (EN/DE) | nur Kreise für Siedler in Reichweite 4 | pro Spieler Hauptstadt (grünes Feld mit Zielkreuz) und 2 Nebenkolonien (grau), dauerhaft sichtbar, Tooltip mit Rolle, Erträgen und Küste; reine Anzeige, nicht gespeichert; aus mit Spieleroption „Keine Einheitenempfehlungen“ |
| Lagebild | neu `Assets/Python/Screens/CasualDashboard.py`; `CvMainInterface.py` (`updateCasualDashboard`, Klicks, Hilfe); Texte `TXT_KEY_CASUAL_DASH_*`, `_HINT_*`, `_KPI_*` (EN/DE) | – | klappbares Feld am linken Kartenrand: Unabhängigkeit (Rebellen, Glocken), Hinweise Kritisch/Warnung/Info mit Empfehlung, ✕ und „Bereinigen“, Klick springt zur Kolonie, Vergleich der Kolonialmächte (Kolonien, Bevölkerung, Rebellen, Gold, Armee); reine Anzeige |

### Version 0.5

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Erste Schritte | `Assets/Python/Screens/CasualDashboard.py` (`GUIDE_STEPS`, `guideDone`); Texte `TXT_KEY_CASUAL_GUIDE_*` (EN/DE) | – | Abschnitt im Lagebild: 7 Aufgaben (Kolonie, Kai, Ureinwohner, 4 Kolonisten, 2. und 3. Kolonie, Gründervater), nächste mit Tipp, hakt sich nach Spielstand ab, ✕ blendet aus; reine Anzeige |
| Was in BTP anders ist | `Assets/XML/BasicInfos/CIV4BasicInfos.xml` (`CONCEPT_CASUAL_BTP`), `XML_AUTO_UTF8_ConceptInfo.xml` (EN/DE); neu `docs/casual/BTP-UNTERSCHIEDE.md` | – | Zivilopädie-Seite unter Konzepte und Dokument: Waren, Ausrüstung, Märkte, Gesundheit, Lernen durch Arbeit, Ereignisse, was Casual dazugibt |

### Version 0.6

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Spiellänge S/M/L | `Assets/XML/GameInfo/CIV4GameSpeedInfo.xml` (neu `GAMESPEED_CASUAL_SHORT`, `_LONG` am Listenende); Texte EN/DE | eine Casual-Geschwindigkeit, 160 Züge | Casual S 110 Züge (Wachstum 50 %, sonst 35 %, Revolution 30), Casual M 160 (unverändert, heißt jetzt „Casual M“), Casual L 240 (alles 75 %, Revolution 60); alte Spielstände behalten ihre Geschwindigkeit |
| Lagebild: Armee und Hinweise | `CasualDashboard.py` (`armyStrength`, Hinweise `idle`, `arms`), Breite 44 % der Höhe (max. 640); Texte `TXT_KEY_CASUAL_DASH_ARMY`, `_HINT_IDLE*`, `_HINT_ARMS*` (EN/DE) | – | Zeile „Königsarmee: n Einheiten, eigene Kampfeinheiten: m“; Info „Einheiten ohne Befehl“; Info je Kolonie ab 50 Musketen oder 100 Pferden im Lager (lässt die Königsarmee wachsen) |
| Siedler-Kreise | `CvGame.cpp` `updateColoredPlots` | Kreis auf jedem lokal besten Gründungsplatz in Reichweite 4 | nur der beste Platz in Reichweite (solange Empfehlungen an sind) |
| Europa, Afrika, Port Royal auf 32:9 | `CvEuropeScreen.py`, `CvAfricaScreen.py`, `CvPortRoyalScreen.py` (`UI_W`) | Warenkästen und Ladesymbole aus voller Breite (5120 → riesig) | aus höchstens 16:9-Breite, Warenreihe mittig; auf 16:9 unverändert |

### Version 0.8

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Vorlage „Überschuss zur Hauptstadt“ (M4) | `CasualDashboard.py` (`g_routes`, `DASH_ROUTE`); Texte `TXT_KEY_CASUAL_HINT_ROUTE*`, `TXT_KEY_CASUAL_DASH_SETUP` (EN/DE) | Import/Export nur über Handelsrouten-Berater je Ware und Kolonie | Info je Nebenkolonie mit bis zu 3 Überschusswaren (ohne Nahrung, Pferde), die nicht exportiert werden; „einrichten“ setzt Export dort und Import in der Hauptstadt über die normalen Spielbefehle (`TASK_YIELD_EXPORT`/`_IMPORT`) |
| Übersicht guter Gründungsplätze | `CvGame.cpp` (`casualUpdateGoodSites`, Rolle `CASUAL_SITE_GOOD`, `casualCandidate`, `casualSiteValue`), `CvGameTextMgr.cpp`; Texte `TXT_KEY_CASUAL_SITE_GOOD*` (EN/DE) | nur der eigene Siedlungsplan (grün/grau) | in den ersten 5 Runden zusätzlich gelbe Kreise auf allen guten Plätzen der aufgedeckten Karte, egal wie weit (mind. 60 % des besten Werts, 4 Felder Abstand, höchstens 6 je Kolonialmacht, 12–40); Plätze auf ungesundem Gelände (BTP: z. B. Sumpf) fallen ganz aus dem Plan, Hügel +5; nur Anzeige, nicht gespeichert |
| Bauvorschlag und Feindwarnung | `CasualDashboard.py` (`suggestBuilding`, `g_builds`, `DASH_BUILD`, Hinweis `enemy`); Texte `TXT_KEY_CASUAL_HINT_SUGGEST*`, `_BUILT_SUGGEST`, `_ENEMY*`, `TXT_KEY_CASUAL_DASH_BUILD` (EN/DE) | „baut nichts“ ohne Vorschlag | „baut nichts; Vorschlag: X“ bzw. „X fertig nächste Runde, danach Y?“ mit „bauen“ (hängt per Spielbefehl `sendPushOrder` hinten an die Bauliste an); Vorschlag: erstes baubares aus Lager, Hafen, Sägewerk, Druckerei, Schule, Palisade, Lagererweiterung, Schmiede, Zeitung, sonst das billigste baubare Gebäude; kritischer Hinweis, wenn Feinde (auch wilde Tiere) bis 2 Felder an einer Kolonie stehen |
