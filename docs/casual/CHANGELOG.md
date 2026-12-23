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
| Option „Kleineres Königliches Expeditionskorps“ standardmäßig an | `Assets/XML/GameInfo/CIV4GameOptionInfos.xml` `GAMEOPTION_REDUCED_REF` | `bDefault` 0 | `bDefault` 1 |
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
| Königsarmee (Balance) | `Project Files/DLLSources/CvPlayer.cpp` `initFreeUnits`; Hilfetext `TXT_KEY_GAMEOPTION_REDUCED_REF_HELP` (EN/DE) | „Kleineres Königliches Expeditionskorps“ senkt nur Mindestwert und Wachstum; Startarmee 30 Land- und 8 Seeeinheiten | zusätzlich Startarmee × `REDUCED_REF_PERCENT` (50 %) je Einheitentyp aufgerundet, z. B. 10 → 5 Linieninfanterie, 6 → 3 Artillerie |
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
| Lieferung zur Hauptstadt robuster; Lagebild nach Audit | `CasualDashboard.py` (`ROUTE_SKIP_YIELDS`, `ROUTE_KEEP`, `waitingOnDocks`, `enemyNear`, `collectKpis`); Texte `TXT_KEY_CASUAL_HINT_ROUTE_REC` (EN/DE) | „einrichten“ exportierte alles bis 0 und auch Bauholz/Stein, konnte mit einem Export der Hauptstadt einen Kreis bilden; Feindwarnung auch bei wilden Tieren; gebuchte Auswanderer zählten als „wartend am Kai“; Gold und Armee aller Mitspieler sichtbar | ohne Nahrung, Pferde, Bauholz, Stein und ohne Waren, die die Hauptstadt selbst exportiert; setzt in der Lieferkolonie 20 als Grundvorrat (nur wenn keiner gesetzt war); Hinweis verschwindet sofort; Feindwarnung nur bei sichtbaren Kriegsgegnern, keine Tiere; Kai zählt nur ungebuchte Einheiten; Gold/Armee von nicht getroffenen Nationen als „?“ |
| DLL-Fixes nach Audit | `CvGame.cpp` (`casualResetSitePlan` in `CvGame::reset`, `casualCandidate` nur aufgedeckte Felder, `getFoundValueCached` in `updateColoredPlots`), `CvPlayer.cpp` (`bookEmigrantShip`) | Plan-Markierungen auch unter dem Nebel; nach neuem Spiel auf gleicher Kartengröße Plan des alten Spiels möglich; Siedler-Kreis berechnete Gründungswerte (vom KI genutzt) nur auf einem Rechner; Auswandererschiff buchte jede Landeinheit | nur aufgedeckte Felder; Plan wird bei jedem Spielstart/Laden geleert; nur gelesen; nur Personen (`isFound`) |
| Hauptstadt-Vorschlag auf großen Karten | `CvGame.cpp` (`casualUpdateSitePlan`, Rückfall nach der Gründungswert-Suche) | Hauptstadt nur, wenn BTP-Gründungswert > 0; auf einer riesigen Karte mit Land weit vom Schiff war der Wert zu Spielbeginn 0, kein grünes Feld | gibt es kein Feld mit Gründungswert, bewertet der Plan aufgedeckte Küstenfelder mit der Ertragsbewertung der gelben Kreise (Nahrung für den ersten Kolonisten nötig, Entfernung zum Start gewichtet) |
| Ratgeber im Lagebild (wie KI und erfahrene Spieler entscheiden) | `CasualDashboard.py` (`misplacedExpert`, `missingMaterials`, `hasDefender`, `nearestTeacher`, `hasFreeColonistOnMap`, Glocken-Summe); Texte `TXT_KEY_CASUAL_HINT_EXPERT*`, `_MATERIAL*`, `_DEFENCE*`, `_BELLS*`, `_TEACH*` (EN/DE) | – | fünf neue Hinweise: Experte außerhalb seines Berufs; Bauauftrag ohne nötige Waren (Warnung ab 2 Runden vor Fertigstellung); Kolonie ohne Soldat (ab Runde 25, wie die KI); keine Freiheitsglocken (ab Runde 15); nächstes besuchtes Dorf, das einen Beruf lehrt (nur solange ein freier Kolonist auf der Karte steht) |
| Spieler-Doku | neu `docs/casual/WAS-IST-NEU.md`, `docs/casual/INSTALLATION.md`; Verweise in `MEHRSPIELER.md`, `TESTPARTIE.md` | – | „Was ist neu“ (Original → BTP → Casual) und Schritt-für-Schritt-Anleitung für Mitspieler (Download, Entpacken, setup.bat, Mod laden, Radmin VPN, LAN-Spiel, Fehlerhilfe); Menünamen aus den Spieltexten übernommen |
| Lagebild schlanker | `CasualDashboard.py` (`draw`, `g_bKpiExpanded`, `g_iBackground`, `DASH_BG`, `DASH_KPI_TOGGLE`); Texte `TXT_KEY_CASUAL_DASH_BG*`, `TXT_KEY_CASUAL_KPI_TOGGLE_HELP`, geändert `TXT_KEY_CASUAL_KPI_TITLE`, `TXT_KEY_CASUAL_DASH_TOGGLE_HELP` (EN/DE) | Titel „- Lagebild“, Pergament-Hintergrund, Unabhängigkeit und Königsarmee oben, Vergleich immer offen, Ratschlag als zweite Zeile; zugeklappte Zeile ließ sich ohne Hintergrund nicht wieder aufklappen | Titel „Lagebild“ mit `[-]` rechts, zugeklappt `[+] Lagebild: … kritisch, … Warnung, … Info` auf eigenem Feld (klickbar); Knopf „Hintergrund“ wechselt Pergament / durchscheinend (Standard) / ohne; Abschnitt „Vergleich und Unabhängigkeit“ ganz unten, standardmäßig zugeklappt; zugeklappt ist das Lagebild schmal (30 % statt 44 % der Höhe), jeder Hinweis eine Zeile, Ratschlag im Tooltip |
| Karte „Faire Streifen“ | neu `PrivateMaps/Casual_Faire_Streifen.py`; `CvPlayerAI.cpp` (`AI_createNativeCities`: fragt das Kartenskript per `getNativeVillagePlots`); Texte `TXT_KEY_MAP_CASUAL_FAIR_STRIPS_DESCR`, `_NATIONS` (EN/DE); neu `docs/casual/KARTE-FAIRE-STREIFEN.md` | keine faire Karte; Ureinwohner-Dörfer überall erlaubt | Kartenskript: ein gewürfelter Streifen je Kolonialmacht, kopiert (Gelände, Flüsse, Wälder, Ressourcen, Gerüchte), Nord-Süd verbunden, drei vorbereitete Küstenplätze mit Nahrung, Wald, Hügel, Europa für alle 7 Felder entfernt; Dörfer nur im Ureinwohnerland und nur dort, wo das Stammesgebiet in allen Streifen sicher gleich ausfällt. Ohne die Funktion im Kartenskript bleibt alles wie bisher |
| Faire Streifen: Dörfer gleich, Größe wählbar | `CvPlayerAI.cpp` (`s_bNativeVillagesByMap`, `AI_foundValueNative`); `PrivateMaps/Casual_Faire_Streifen.py` (Option Streifengröße, Plätze, `tidySites`); Texte `TXT_KEY_MAP_CASUAL_FAIR_STRIPS_SIZE*` (EN/DE) | Dörfer je Streifen verschieden (Würfel 0-300 je Feld); Streifengröße hing an der Kartengröße; Kolonieplätze mit 8-17 Nahrung | wenn das Kartenskript die Dorf-Felder nennt, kein Würfel bei der Dorfwahl: gleiche Dörfer an gleichen Stellen; eigene Option Streifengröße (Klein/Mittel/Groß/Riesig), die Kartengröße bestimmt nur die Stammeszahl; Plätze: 2 fruchtbare Ebenen, 2 Grasland ohne Wald, bewaldeter Hügel, 14-17 Nahrung |
| Faire Streifen: 4+8 und Nationen | `docs/casual/KARTE-FAIRE-STREIFEN.md`, `docs/casual/MEHRSPIELER.md` | nur 4+4 beschrieben | Einstellung für 4 Spieler mit 8 Stämmen (Größe Groß, 12 Plätze); Bewertung der Nationen und Anführer für friedliches Koop-Spiel |
| Feste Versionen zum Herunterladen | `.github/workflows/main.yml` (Job `build-version`, Tags `casual-v*`), `.github/workflows/build.yml` (Zip-Name, Schritt `version release`); `INSTALLATION.md`, `MEHRSPIELER.md`, `ENTWICKLUNG.md`, `TESTPARTIE.md` | nur `casual-snapshot`, das bei jedem Push ersetzt wird | Tag `casual-v<Version>` baut `ButThePeople-casual-v<Version>.zip` als bleibendes Release; Anleitungen nennen die Version statt der Commit-Nummer |
| Updater im Paket | neu `Casual-Update.bat`, `Casual-Update.ps1`; `.github/workflows/build.yml` (`casual-version.txt` ins Zip); `.gitignore`; `INSTALLATION.md`, `ENTWICKLUNG.md` | Update nur von Hand | Doppelklick auf `Casual-Update.bat`: neueste feste Version laden, alten Ordner als `ButThePeople-v<Version>` sichern (nur die letzte), Hilfs-DLLs kopieren, Spiel starten; `-Version` für eine bestimmte Version |
| Ordner tauschen für die Partie | neu `Project Files/casual-tools/Casual-Tausch.bat`, `Casual-Tausch.ps1`; `MEHRSPIELER.md`, `casual-tools/README.md` | Git-Ordner von Hand umbenennen und Paket entpacken | Doppelklick schaltet zwischen Git-Ordner und Paket der neuesten festen Version um; Paket bleibt als `ButThePeople-paket` für das nächste Mal |

### Version 0.9

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Kein Wetter | `CIV4FeatureInfos.xml` (VENT_FAV, VENT_DEF, STORM, TORNADO, FOG, SANDSTORM, BLIZZARD); `CIV4EventTriggerInfos.xml` (TAILWIND) | Wetterfelder entstehen jede Runde (iAppearance 50-500, bGeneratedEveryRound 1); Ereignis „steife Brise“ Gewicht 200 | iAppearance 0, iGrowth 0, bGeneratedEveryRound 0, iDisappearance 10000 (alte Felder verschwinden); Ereignis Gewicht 0 |
| Keine wilden Tiere | `CIV4GameOptionInfos.xml` (NO_WILD_LAND/SEA_ANIMALS); `CIV4HandicapInfo.xml` (alle Stufen) | Optionen aus; Tiere ab Runde 5 | Optionen standardmäßig an; iAIAnimalLand/SeaNumTurnsNoSpawn 9999, also auch ohne Option keine Tiere |
| Friedliche Ureinwohner | `CIV4LeaderHeadInfos.xml` (31 Anführer); `CIV4CivilizationInfos.xml` (13 Stämme); `CvTeam.cpp` (`casualNativeWarBlocked` in `canDeclareWar`, `declareWarNoRevolution`); `CvGame.cpp` (`init`) | Überfälle ab „verärgert“; 31 Stämme wählbar, auch doppelt (4× Tupi); Ureinwohner erklären Kolonien den Krieg | NativeRaidAttitudeThreshold NONE (keine Überfälle); Tupi, Apachen, Shuar, Huronen, Kariben, Machiparo, Mixteken, Comanchen, Toromona, Azteken, Tarasken, Irokesen, Omagua nicht mehr wählbar (bAIPlayable 0); Ureinwohner erklären Kolonien nie den Krieg; doppelte oder gesperrte Stämme werden beim Start durch freie ersetzt |
| Weniger Unruhe | `GlobalDefinesAlt.xml` | Unruhe ab Überhang 5, Chance 10 je Punkt, 3 Runden; Kriminalität ab 9 Einwohnern; Unruhe ohne Verteidiger ab 5 Einwohnern | Überhang 8, Chance 5, 1 Runde; Kriminalität ab 12; ohne Verteidiger ab 8 |
| Streifenkarte kleiner, Fische | `PrivateMaps/Casual_Faire_Streifen.py` (BAND_SIZES, DEFAULT_SIZE, feedSites) | Streifen Klein/Mittel/Groß/Riesig = Kolonistenland 12/18/22/26, Standard Groß; höchstens 1 Meeresnahrung im ersten Ring | Klein/Mittel/Groß = 7/9/11 (Ureinwohnerland 8/10/12), Standard Mittel; Hauptstadtplatz mindestens 2 Meeresnahrung (Fisch zuerst) im Stadtradius, andere Plätze 1. Test: 90 Karten, alle Streifen gleich, nächstes Dorf 7/9/11 Felder statt bis 22 |
| Lagebild: Unruhe erklärt | `Assets/Python/Screens/CasualDashboard.py` (`collectItems`); Texte `TXT_KEY_CASUAL_HINT_UNREST`, `_UNHAPPY`, `_UNREST_REC` (EN/DE) | Kolonie brennt ohne Erklärung | Lagebild meldet Stillstand durch Unruhe mit Restrunden, Unzufriedenheit und Zufriedenheit, warnt ab 8 Einwohnern bei Überhang 5, nennt Abhilfe |
| OOS-Anleitung | `docs/casual/MEHRSPIELER.md`; `CivilizationIV.ini` des Gastgebers (RandLog) | nur der betroffene Spieler lädt neu; RandLog 0 | alle laden neu; LoggingEnabled, SynchLog und RandLog 1 bei allen; Desync-Logs aller Rechner schicken |

### Version 0.10

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| 39 Waren stillgelegt | `Terrain/CIV4YieldInfos.xml` | Preise in Europa/Afrika/Port Royal > 0, Ureinwohner handeln sie | alle Kauf-/Verkaufspreise 0, `iNativeBuyPrice`/`iNativeSellPrice` -1 (unhandelbar). Bleiben 24 Waren (PLAN-1.0.md G1). Erzeugt mit `casual-tools/economy_apply.py`, geprüft mit `economy_check.py` (0 offene Fälle) |
| Erträge stillgelegter Waren | Gelände, Merkmale, Modernisierungen, Bodenschätze, Eigenschaften, Zivics, Schwerpunkte, Erfolge, Ereignisse, Einheiten (Binnenmarkt) | Erträge/Boni/Nachfrage für die 39 Waren | entfernt; 28 Bodenschätze nur mit solchen Waren werden nicht mehr verteilt (`iPlacementOrder` -1, `iConstAppearance` 0) |
| Berufe | `Units/CIV4ProfessionInfos.xml`, `CivEffects/CIV4CivEffectsInfos.xml` | 101 Berufe | 44 Berufe über `CIV_EFFECT_DEFAULT_ALL` gesperrt (`iAllow` -50). Brauer, Bäcker: Nahrung; Tischler: Holz; Büchsenmacher, Kanonengießer: Werkzeug; Schneider: Stoff → Festkleidung; Polsterer: Möbel+Stoff bzw. Mäntel+Stoff; Gewürzhändler → Silberschmied: Silber+Werkzeug → Silberwaren; Artillerie ohne Schießpulver |
| Gebäude | `Buildings/CIV4BuildingInfos.xml` | Kosten in Hämmern, Werkzeug, Steinen, Lehm, Gold | nur Hämmer und Werkzeug (Steine/Lehm zur Hälfte als Hämmer, Gold als Werkzeug); 23 Gebäudeklassen (Färberei, Gerberei, Weingut, Walöl, Feuerwerker, Ölmühle, Rösterei, Metzgerei) gesperrt; Kornkammer verweist auf `BUILDINGCLASS_TOWNHALL` statt `BUILDING_TOWNHALL` |
| Schiffe | `Units/CIV4UnitInfos.xml` | viele Schiffe kauf- und baubar | Karavelle 100/40, Caravela Redonda 140/50, Handelsschiff 160/60, Galeone 240/100, Freibeuter 160/80, Fregatte 240/120 (Hämmer/Werkzeug); 14 Schiffe inkl. Fischer- und Walfangboot weder kauf- noch baubar (Startschiffe der Nationen bleiben) |
| Experten kaufen | `Units/CIV4UnitInfos.xml` | Feld-Experten in Europa 800–1200, teils Port Royal | Afrika: Bauer, Fischer, Holzfäller 600; Bergmann, Jäger, Robbenjäger 800; Silberschürfer, Pflanzer, Pferdezüchter 1000. Europa nur noch Bauer, Fischer, Holzfäller; andere Feld-Experten Einwanderung 0, Port Royal -1. 27 Experten stillgelegter Ketten gesperrt |
| Nationale Experten | `Civilizations/CIV4CivilizationInfos.xml` | Jarnsmed, Timmerman, Dansk Fisker, Sibirischer Holzfäller, Escavador, Französischer Kürschner, Kolonialer Brenner, Russischer Priester | allgemeine Experten; Ureinwohner lehren keine gesperrten Experten |
| Geschenke und Ereignisse | `GameInfo/CIV4FatherInfos.xml`, `Events/CIV4EventInfos.xml`, `Events/CIV4EventTriggerInfos.xml`, `Civilizations/CIV4TraitInfos.xml` | Väter/Ereignisse schenken gesperrte Einheiten; 120 Auslöser mit stillgelegten Waren; Väter-Boni auf gesperrte Werkstätten | 92 Geschenke auf nächstliegende Einheit; 120 Auslöser `iWeight`/`iPercentGamesActive` 0; Boni von 8 Vätern auf Waffenkammer, Brennerei, Tabakladen, Weberei, Kürschnerei, Brauerei, Bäckerei, Silberschmiede umgelenkt |
| Namen | `Text/CIV4GameText_Colonization_utf8.xml` und Beschreibungen | Gold, Haushaltswaren, Luxusgüter, Gefütterte Ledermäntel, Gewürzhändler/-haus | Silber, Handelswaren, Silberwaren, Gefütterte Mäntel, Silberschmied, Haus des Silberschmieds/Silberschmiede/Silbermanufaktur (14 neue Texte) |
| Markt-Bildschirme | `Python/Screens/CvEuropeScreen.py`, `CvAfricaScreen.py`, `CvPortRoyalScreen.py` | alle Frachtwaren gelistet | nur Waren mit Europa-Preis > 0 |
| Kolonieplätze bei Radius 2 | `PrivateMaps/Casual_Faire_Streifen.py` | Plätze im Abstand Streifenland/3 (klein: 4 Reihen, Nachbarstädte teilen sich Felder); kleiner Streifen 16 Reihen; Landnahrung inkl. `BONUS_CATTLE` | Abstand mindestens 5 Reihen um die Streifenmitte; kleiner Streifen 18 Reihen; ohne Rinder |
| Unruhe in unverteidigten Städten | `Assets/XML/GlobalDefinesAlt.xml` `CHANCE_UNREST` | 200 (je Runde 20 % Chance auf 2 Runden Unruhe ab Größe 5, in 0.9 ab 8) | 0 (die Bürgerwehr-Chance bleibt) |
| Katastrophen aus | `Assets/XML/Events/CIV4EventTriggerInfos.xml` | Wald-, Nadelwald-, Dschungelbrand, Vulkan, Tornado, harter Winter, Grubenunglück, verdorbenes Getreide, brennende Kornkammer, verseuchter Brunnen, Bauernräuber, Überfälle (Silbermine, Fähre, Landtransport, Händler, Bär, Wal, Wegelagerer), Piraten, verlorenes Schiff, Pöbel, Ungeziefer, Pferdediebe | `iWeight` 0, `iPercentGamesActive` 0 (27 Auslöser). Ereignisse mit echter Wahl bleiben. |
| Assets/XML/CivEffects/CIV4CivEffectsInfos.xml | Pionier-Aufträge | alle erlaubt | 16 gesperrt: Steinbruch, Lehmgrube, Saline, Weinberg, Sammelstelle, Pflanzerlager, Wüste bewässern, 9× Aufforsten |
| Assets/XML/Interface/CIV4InterfaceModeInfos.xml | Befehlsleiste | 3× Gehe zu, 3× Straße bauen bis | je 1 (übrige nur noch per Tastenkürzel) |
| Assets/XML/Text/*.xml | Namen | z. B. Bäcker (Gerste), Westindienfahrer, Indianer, Lederwarenfabrik | Bäcker, Handelsschiff, Ureinwohner, Polstermanufaktur (25 Namen, NAMEN.md) |
| Assets/XML/GlobalDefinesAlt.xml | MIN_POP_NEG_HEALTH, MIN_POP_NEG_HAPPINESS | 3, 3 | 8, 8 |
| Assets/XML/GlobalDefinesAlt.xml | LBD_CHANCE_ESCAPE, LBD_CHANCE_REVOLT und 4 Modifikatoren | 5, 3, 3/2/2/2 | alle 0 |
| Project Files/DLLSources/CvCity.cpp | Flucht und Aufstand bei Chance 0 | gelang bei Würfel 0 | nie |
| Assets/XML/GlobalDefinesAlt.xml | ENABLE_DOMESTIC_DEMAND_EVENTS | 1 | 0 |
| Assets/XML/CivEffects/CIV4CivEffectsInfos.xml | DEFAULT_EUROPEAN: Gebäude und Landtransporte | alle erlaubt | 12 Gebäude (4./5. Stufen) und Treck, Postkutsche, Conestoga-Wagen, Fuhrwerk gesperrt |
| Assets/XML/Buildings/CIV4BuildingInfos.xml | Statue des Gouverneurs braucht | Überregionaler Kolonialmarkt | Städtischer Markt |
| Assets/XML/GameInfo/CIV4FatherInfos.xml, Events/CIV4EventInfos.xml | Geschenkte Landtransporte | Treck, Postkutsche | Planwagen |
| Assets/XML/CivEffects/CIV4CivEffectsInfos.xml, GameInfo/CIV4FatherInfos.xml | Treck (4 Plätze) | gesperrt, Geschenk Planwagen | wieder baubar, Geschenk Treck |

### Version 0.11

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Project Files/DLLSources/CasualEconomy.cpp/.h (neu) | Gewinnmodell | – | Warenwert (Mitte der Europa-Preise, Rohware = max(eigener Preis, 70 % der Fertigware)), Feldwert mit Experte und bester Modernisierung, Platzwert, vier Rollen, Mindestwald 5/9 |
| Project Files/DLLSources/CvGame.cpp, CvGameTextMgr.cpp | Siedlungsplan | 3×3-Wertung, Rollen Werkstatt/Versorger | Plan nach Gewinnmodell: Hafenstadt + 2 Plätze nach Zugewinn (vorhandene Ware halb, fehlende Rolle +50 %), Abstand ≥ 5; Tooltip mit Rolle, Kette, Gewinn, Wald |
| Project Files/DLLSources/Cy*.cpp | Python-Zugang | – | getCasualSite*, getCasualRole, getCasualSuggestedRole, getCasualForestPlots u. a. |
| Project Files/DLLSources/CvCity.cpp | setProductionAutomated: Bauliste leeren | nur auf dem eigenen Rechner (Synchronisationsfehler) | auf allen Rechnern |
| Assets/XML/GameInfo/CIV4EmphasizeInfo.xml, Text/CIV4GameText_Casual_Roles.xml | Stadtrollen | – | 4 Rollen-Schwerpunkte (Hafen-, Wald-, Pflanzer-, Jäger- und Bergstadt), im Kolonie-Bildschirm unsichtbar |
| Assets/XML/CivEffects/CIV4CivEffectsInfos.xml | Aufforsten | gesperrt (0.10) | für Menschen wieder erlaubt |
| Assets/Python/Screens/CasualDashboard.py, Text/CIV4GameText_Casual_Lagebild.xml | Lagebild Einstieg | 7 erste Schritte | ein nächster Schritt mit „zeig mir wo“, Checkliste mit 12 Punkten für Zug 1–20 |

### Version 0.12

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Project Files/DLLSources/CvCityAI.cpp | Bürger-Automatik (Mensch, Stadt mit Rolle) | Wertung wie KI: Nahrung wie jede Ware, 1 Erz reicht dem Schmied | Nahrung nie negativ (Nachlauf), Experte im Beruf +50 %, Rollenware ×1,5, Lager > 90 % ×0,5, Verarbeiter anteilig nach Eingangsware (ab 90 % voll) |
| Project Files/DLLSources/CvCityAI.cpp | Bauliste-Automatik (Mensch, Stadt mit Rolle) | KI-Reihenfolge mit Einheiten | Wagen falls < 1 je 2 Rollenstädte, Rollen-Gebäude in Reihenfolge, Rathaus, Lager, ab Größe 8 Arzt/Taverne/Brunnen; keine weiteren Einheiten; Werkzeug zu 90 % nötig |
| Project Files/DLLSources/CvCityAI.cpp, CvPlayerAI.cpp | Pionier-Automatik (Mensch) | kein Waldschutz, kein Aufforsten, Preisgewichte nur bei Spielstart | Mindestwald 5 (Waldstadt 9), Roden nur darüber und bei 1,5-fachem Feldwert, Sonderfelder zuerst, Aufforsten unter dem Minimum, Straße zur Hauptstadt, Preisgewichte jede Runde; break→continue an großen Flüssen |
| Project Files/DLLSources/CvSelectionGroupAI.cpp | Transport-Vollautomatik (Mensch, Route mit Rollenstadt) | jede Entfernung, jede Menge | Wagen höchstens 12 Felder, Laden erst ab halber Ladung (Werkzeug und Waffen immer) |
| Assets/Python/Screens/CasualDashboard.py, Text/CIV4GameText_Casual_Lagebild.xml | Lagebild | Hinweise und Einstieg | Plan-Karte je Kolonie (Rolle, vier Bausteine, Voraussetzungen, „Plan bestätigen“, „alle bestätigen“), bis zu drei Entscheidungen, „Ladung für Europa bereit“ |
| Project Files/DLLSources/CyGame*.cpp | Python-Zugang | – | isCasualSiteCapital („zeig mir wo“ trifft sicher den Hauptstadtplatz) |
| Project Files/DLLSources/CvCityAI.cpp, Assets/Python/Screens/CasualDashboard.py | Funde der Prüfung von 0.12 | Bauliste konnte auf einem Gebäude ohne Werkzeug hängen bleiben; mehrere Pioniere konnten gemeinsam unter den Mindestwald roden; Plan-Karte meldete Verbindung auch über 12 Felder | Gebäude mit fertigen Hämmern ohne Werkzeug wird übersprungen, 90 % nur bei eigener Werkzeugherstellung; geplante Rodungen zählen mit; Verbindung über 12 Felder ohne Küste gilt als fehlend |
| Project Files/DLLSources/CvCityAI.cpp | Bürger-Automatik: Nahrung | nur ≥ 0 | bis zur Zielgröße (16/10) Überschuss +2, ohne den einzigen Zimmermann, Staatsmann oder Holzfäller abzuziehen |
| Project Files/DLLSources/CasualEconomy.cpp, CvGame.cpp, CvGameTextMgr.cpp | Siedlungsplan | Kombinationswaren unbeachtet; auf der Streifen-Karte Plätze im Nachbarstreifen möglich; Hauptstadtsuche bis zu vier Durchläufe je Runde | Platz, der eine Kombinationsware vervollständigt (z. B. Silberwaren) +25 %; nur eigener Streifen; höchstens zwei Durchläufe, „kein Platz“ wird 5 Runden gemerkt |
| Project Files/DLLSources/CvSelectionGroupAI.cpp | Transportregeln | nur Vollautomatik | auch von Hand zugewiesene Routen (12-Felder-Regel entfällt, wenn alle Routen des Wagens zu weit sind); Ladung ohne Ziel wird in der eigenen Stadt abgeladen |
| Assets/Python/Screens/CasualDashboard.py, Text/CIV4GameText_Casual_Lagebild.xml | Plan-Karten | abgewählter Baustein blieb an; Einfuhr ohne Schwelle; „keine Verbindung“ auch bei zu weitem Weg | Abwählen schaltet Bürger, Bauliste, Abtransport, Nachschub wirklich ab; Nachschub über Zubringerdienst (unter 50 anfordern, bis 100 füllen); eigener Text für Kolonien über 12 Felder; veraltete Stadt-IDs abgefangen |
| Project Files/DLLSources/CvCityAI.cpp | Bürgerwertung in Rollenstädten (Fund Durchgang) | Zimmermann und Verarbeiter rechnerisch ≤ 0, Werkzeug 10 | alle Waren in Gold×100, Eingang zum Marktpreis; eigener Schritt besetzt Holzfäller, Zimmerleute (90 % Holzdeckung) und ab Größe 6 einen Staatsmann; Werkzeug bleibt, solange Gebäude es brauchen |
| Project Files/DLLSources/CvCityAI.cpp, CasualEconomy.cpp | Bauliste (Fund Durchgang) | Reihenfolge scheiterte an Voraussetzungen (Rathaus, Sägewerk); Wagen nur Planwagen gezählt | fehlende Voraussetzung wird zuerst gebaut; alle Landtransporter zählen, Wagen erst ab Größe 3; 20 Werkzeug Reserve in kleinen Städten; Waffenschmiede zuletzt |
| Project Files/DLLSources/CvCityAI.cpp | Pioniere (Fund Durchgang) | Waldregel ab Größe 1, Aufforsten vor Straße/Farm; Ziel 24× je Durchlauf berechnet | ab Größe 3, Nahrung und Straße zur Hauptstadt zuerst; einmal je Durchlauf |
| Project Files/DLLSources/CasualVersion.h (neu), CvGame.cpp, CyGame* | DLL-Versionsprüfung | keine | CASUAL_DLL_BUILD 1200 in der Sync-Prüfsumme (abweichende DLL fällt in Runde 1 auf), im Lagebild als „Build 1200“ |
| Assets/XML/GlobalDefinesAlt.xml, Project Files/DLLSources/CvPlayer.cpp | Königskrieg / Kirchenkrieg / Piraten | BASE_CHANCE_EUROPE_WARS 50, BASE_CHANCE_CHURCH_WAR 50, BASE_CHANCE_PIRATES 20; 0 hätte trotzdem ausgelöst | alle 0, Abbruch bei Chance ≤ 0; Königskrieg nie gegen Menschen |
| Project Files/DLLSources/CvPlayer.cpp, casual-tools/economy_apply.py | Fairer Start | Spezialeinheit mit eigenem Beruf (5 Nationen mit zweitem Gründer, 3 ohne); NL Fleute, PT Karacke | jede Nation: Spezialeinheit als ausgerüsteter Siedlungsgründer (Spanien: Missionar); Startschiff Karavelle |
| PrivateMaps/Casual_Faire_Streifen.py | Wald an vorbereiteten Plätzen | 1 Waldfeld garantiert | mindestens 5 im Radius 2, in jedem Streifen gleich (81 Testkarten fehlerfrei) |
| Assets/XML/Events/CIV4EventInfos.xml, Assets/Python/Screens/CvRevolutionAdvisor.py | Reste gestrichener Waren | Ereignis „zweite Kolonie“ gab Segeltuch; Berater zeigte Schwarzpulver | entfernt |
| Project Files/DLLSources/CvGame.cpp, CvCity.cpp, CasualEconomy.cpp | Technik | gelbe Kreise ohne Streifen-Regel; Plan für alle Spieler; Tabellen träge befüllt; Desync-Log ohne Rollen/Handelsflaggen | Streifen-Regel; Plan nur bis zum aktiven Spieler; initTables() bei Start und Laden; Log erweitert |
| Assets/Python/Screens/CasualDashboard.py, Text/CIV4GameText_Casual_Lagebild.xml | Lagebild (Funde Durchgang) | Haken sprangen zurück; Späher-Schritt zeigte ins Leere; Ausfuhr nur beim Bestätigen; Lager je Ware; Europa-Wert mit Planpreisen | Haken bleiben; Späher aus Europa holen; neuer Vorschlag bei neuen Waren; Gesamtlager; echter Verkaufspreis je Schiffsladung nach Steuer; Werkzeugbedarf je Plan; Knopfname der Vollautomatik; Build-Nummer |
| Project Files/casual-tools/economy_check.py | Prüfumfang | nur Waren | auch Einheiten, Gebäude, Berufe, Aufträge in Ereignissen, Gründervätern, Starteinheiten und Python-Ereignissen |
| Assets/Python/Screens/CasualDashboard.py, Text/CIV4GameText_Casual_Lagebild.xml | Entscheidung „Nächste Stadt“ | nur Ort, Rolle, Gewinn | dazu: was für den Siedlungsgründer gebraucht wird (30 Nahrung, 30 Holz, 20 Pferde, 20 Werkzeug aus den Spieldaten), welche Kolonie am nächsten dran ist, was dort fehlt und was Pferde/Werkzeug in Europa kosten |
| Project Files/DLLSources/CvGameAI.cpp, CvCityAI.cpp | Funde der Schlussprüfung | initTables() lief beim Laden nie (falsche read-Funktion); voller Holzvorrat zog alle in die Zimmerei | Aufruf in CvGameAI::read; nur ein Zehntel des Vorrats zählt |

### Version 0.13

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Spielstart: Ladefehler | economy_apply.py, CIV4UnitInfos.xml (Tabak-/Zuckerpflanzer) | iAfricaCost vor iPortRoyalCost → Spiel bricht mit „XML Load Error“ ab | Reihenfolge laut Schema (Europa, Port Royal, Afrika) |
| Späher und Pionier an Bord | CvPlayer.cpp (initFreeUnits) | bei Fairem Start am Dock in Europa | fahren ausgerüstet auf dem Startschiff mit (Schiff +2 Laderaum) |
| Preisabstände | CIV4YieldInfos.xml (über economy_apply.py price_gaps) | Silber 39,5, Silberwaren 16, Polstermöbel 15, gefütterte Mäntel 17, Musketen 11 | Silber 12, Silberwaren 37, Polstermöbel 38, Mäntel 38, Musketen 12,5; jede Kette ≥ +50 % |
| Gebäude- und Einheitensperren | CvPlayer.cpp (canConstruct, canTrain) | CivEffect-Sperren wurden nie geprüft, 36 gestrichene Gebäude baubar | gesperrte Gebäude/Einheiten nicht mehr baubar |
| Königsangriff | CvPlayerAI.cpp | alle Könige greifen den ersten Spieler des Teams an | jeder König greift seine eigene Kolonie an |
| Siedlungsplan | CasualEconomy.cpp, CvGame.cpp, CyGame* | Hafen an Flussufer möglich; Plan erscheint bei verdeckter Karte spät und springt; Ureinwohner-Felder zählen mit; Teamplätze blockieren sich | Hafen braucht Hochseeküste; Plan ab Landsicht, stabil; fremde Felder ausgenommen und im Tooltip genannt; nächster Startplatz entscheidet, höchstens 3 Plätze |
| Befestigung | CvCityAI.cpp (AI_casualChooseProduction) | Rollenstädte bauen nie Befestigungen | bei Unabhängigkeit oder Feind in 3 Feldern zuerst Palisade/Fort/Festung |
| Gebäude ohne Arbeiter | CIV4BuildingInfos.xml (über economy_apply.py) | Markt, Hafen, Stall (8 Gebäude) mit 2–4 unbesetzbaren Plätzen; Silbermanufaktur ohne Bonus | iMaxWorkers 0; Silbermanufaktur +50 % Silberwaren |
| Frachtnamen | CIV4UnitInfos.xml | 17 Frachteinheiten mit alten Namen | Name der Ware |
| Voreinstellungen | GlobalDefinesAlt.xml, CIV4VictoryInfo.xml, CIV4GameOptionInfos.xml, FaireWeatherTweakEx.py | STANDARD_GAMESPEED GAMESPEED_TAC_NORMAL; Vorherrschaft an; Radius-Option sichtbar | GAMESPEED_CASUAL; Vorherrschaft aus; Radius-Option verborgen, immer 2 |
| Schatzfunde Casual | CIV4HandicapInfo.xml | 27 von 116 feindlich, 12 mit Tieren | 12 feindlich, keine Tiere |
| Gründerväter | CIV4TraitInfos.xml (über economy_apply.py) | 21 Väter mit leerem oder gesperrtem Bonus | Ersatzbonus, Liste in NAMEN.md |
| Warenleisten | CvMainInterface.py, CvTradeRoutesAdvisor.py, CvDomesticAdvisor.py, CvEventManager.py, CvPedia*.py | 63 Waren, 39 leere Kästchen; Zivilopädie listet Gestrichenes | nur die 24 handelbaren Waren; Listen gefiltert |
| Lagebild | CasualDashboard.py, CIV4GameText_Casual_*.xml | – | Schritt „erst Land ansteuern“, Hinweis auf fremde Felder, Hinweis bei Nicht-Casual-Einstellung |
| Streifenkarte | Casual_Faire_Streifen.py | – | Warnung bei zusätzlicher KI-Kolonialmacht, robuste Stammverteilung |
| Build-Nummer | CasualVersion.h | 1200 | 1210 |
| Hilfetexte | Assets/XML/Text (21 Dateien, über names_apply.py) | 244 Texte nennen gestrichene Waren, Gebäude, Einheiten; Klassennamen veraltet; fehlende deutsche Texte | auf aktuelle Ketten umgeschrieben, Namen angeglichen, Deutsch ergänzt |

### Version 0.14

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Silberschmiedemeister | CIV4UnitInfos.xml (über economy_apply.py, EXPERT_MODIFIERS) | UNIT_SPICE_TRADER ohne YieldModifiers (Gewürz-Bonus mit der Ware gestrichen) | Silberwaren +100 % wie die anderen Meister; übrige Experten geprüft, Polsterermeister (Mäntel) und Schreinermeister (Möbel, Polstermöbel) stimmen mit Beruf und Gebäude überein |
| Silbervorkommen | CIV4BonusInfos.xml (über economy_apply.py, BONUS_PLACEMENT) | BONUS_GOLD iTilesPer 20 | 10 (etwa doppelt so viele auf Hügeln und Bergen) |
| Silber je Streifen | Casual_Faire_Streifen.py (ensureSilver) | Silber nur, wenn der Würfel eins in Streifen 0 legt | mindestens ein Silbervorkommen je Streifen, gleiche Stelle in allen Streifen (Kartenwürfel) |
| Silber-Texte | names_apply.py, economy_apply.py (TEXTS) | Silber „in Bergen und Hügeln“, Vorkommen hieß „Goldvorkommen“ | Silber aus Silbervorkommen auf Hügeln/Bergen, Kauf bei Ureinwohnern und in Europa; Bonus heißt „Silbervorkommen“ |
| Festliche Kleidung | CIV4YieldInfos.xml (über economy_apply.py, PRICE_GAPS) | Europa 8/30/29/30, Afrika und Port Royal 28/29/28/29 (+195 % auf Stoff) | Europa 8/21/19/21, Afrika und Port Royal 19/20/19/20 (+100 %, +95 %, +129 %) |
| Nahrung Afrika/Port Royal | CIV4YieldInfos.xml (über economy_apply.py, PRICE_GAPS) | 5/6/5/6 | 2/3/2/3 |
| Holz Afrika/Port Royal | CIV4YieldInfos.xml (über economy_apply.py, PRICE_GAPS) | 4/5/4/5 | 2/3/2/3 |
| Handelswaren bei Ureinwohnern | CIV4YieldInfos.xml (über economy_apply.py, NATIVE_PRICE_GAPS) | iNativeBuyPrice 9 (Europa verkauft für etwa 15) | 18; Hilfetext: nur aus Europa, für den Dorfhandel |
| Startfenster | CIV4EventTriggerInfos.xml, CIV4AchieveInfos.xml (über economy_apply.py, flavour_off) | Auftrag Pazifik (EVENTTRIGGER_PACIFIC 100 %/-1), ACHIEVE_ATLANTIC und ACHIEVE_LANDFALL aktiv | Auftrag aus (0/0), beide Errungenschaften bActive 0; GAMEOPTION_NO_EVENTS bleibt aus, Schwur der ersten Kolonie bleibt |
| Schema-Reihenfolge | CIV4CivEffectsInfos.xml (über economy_apply.py, schema_order) | CIV_EFFECT_TRAIT_JUAN_DE_PAREJA: iNumUnitsOnDockChange vor iLearningByDoingModifier | Reihenfolge laut Schema; neues Prüfwerkzeug schemacheck.py |
| Lagebild Hintergrund und Höhe | CasualDashboard.py | Hintergrund „durchscheinend“; Höhe bis zum Rand der unteren Leiste | Hintergrund „Pergament“; Feld endet bei 55 % der Bildschirmhöhe, Checkliste klappt zu, wenn kein Platz |
| Lagebild Inseln | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml | „Wagen bauen“ und „zweite Kolonie auf grauem Feld“ auch ohne Landweg | Wagen-Schritt abgehakt als „Schiffsroute statt Wagen“ (getCasualSameAreaCities < 2); zweite Kolonie: Kolonist per Schiff zum grauen Feld |
| Mehrspieler-Blatt | MEHRSPIELER.md | – | Hinweis: Einrichtung merkt sich die letzte Partie (Vorherrschaft abhaken); Zeile „Keine Ereignisse: aus“ |
| Lagebild Waffenhinweis | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml | „Gelagerte Musketen und Pferde lassen die Königsarmee wachsen“ auch mit kleinerem Expeditionskorps | mit `GAMEOPTION_REDUCED_REF` Empfehlung `TXT_KEY_CASUAL_HINT_ARMS_REC_KEEP`: Waffen für den Krieg behalten (50 Musketen je Soldat, 50 Pferde je Dragoner) |
| Vergleichstabelle Rebellen und Armee | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml | jede Zeile zeigt den Rebellenanteil des Teams; Spalte „Armee“ = `getPower()`; Zeilen „Unabhängigkeit: Rebellen x % von 50 %“, „Königsarmee/eigene Kampfeinheiten“ | Rebellen je Spieler (Mittel der Kolonien nach Einwohnern, `CyCity.getRebelPercent`); Spalte „Armee/König“ = bewaffnete Landeinheiten / Landeinheiten des eigenen Königs; Zeile „Team: Rebellen x % (nötig: 50 %)“; Tooltip erklärt die Spalten |
| Lagebild Abschnitt Unabhängigkeit | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml | – | ab 30 % Team-Rebellen und im Krieg: Musketen (50 je fehlendem Soldaten), Pferde, Artillerie, je Kolonie Soldaten (Ziel max(2, Einwohner/3)) und Befestigung, „zeig mir wo“ je Lücke; ab 40 % vor der Erklärung fünf Zeilen Folgen (Europa/Afrika verloren, Handel endet, eigener König mit etwa 17 Landeinheiten, alle Könige schlagen ohne Zeitlimit, keine Hilfe von außen). Aufklappbar. |
| Entscheidung „beladen und segeln“ | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml | nur „Ladung für Europa bereit“ (Hauptstadt ab 300 Gold) | Hafenkolonie über 80 % Lager oder ab 500 Gold Ladung (nach Steuer) mit untätigem eigenem Schiff im Hafen oder bis 2 Felder: Vorschlag mit Knopf „Schiff wählen“ (wählt und zeigt das Schiff, kein Fahrbefehl); sonst wo das nächste Schiff ist bzw. dass alle in Europa sind. Ersetzt dann die Hauptstadt-Ladungszeile. |
| Wald-Mindestzahl auf der Plan-Karte | CasualDashboard.py | eigene Konstanten 5/9 | `CyCity.getCasualMinForest()` (DLL-Regel: 5 oder 9, höchstens die Hälfte der Landfelder); ältere DLL: 5/9 |
| Mehrspieler-Blatt | MEHRSPIELER.md, WAS-IST-NEU.md | – | Abschnitt „Unabhängigkeit: was vorher zu tun ist“; Neuerungen 0.14 ergänzt |
| Fischerei in allen Küstenstädten | CasualEconomy.cpp, CvCityAI.cpp | Landungssteg/Hafen nur in der Hafenstadt | jede Küstenstadt mit ≥ 2 nutzbaren Wasserfeldern |
| Wagen pro Landmasse | CvCityAI.cpp, CyGame (getCasualSameAreaCities) | ein Wagen je 2 Rollenstädte, auch auf Inseln | nur Städte derselben Landmasse zählen |
| Siedlungsplan über Inseln | CvGame.cpp | nur Landmasse der Hauptstadt | bei < 2 Plätzen auch Hafenplätze auf Nachbarinseln |
| Mindestwald | CasualEconomy.cpp (cityMinForestPlots) | fest 5 bzw. 9 | höchstens die Hälfte der Landfelder der Stadt |
| Zweite Verarbeitungsstufe | CasualEconomy.cpp (Baulisten) | Schneider, Markt, Bäcker, Polsterer in keiner Liste | Schneider in Baumwollstädten; Markt, Bäcker (und Polsterer bei Zulieferung) im Hafen |
| Kein Rundenlimit nach Erklärung | CvTeam.cpp (doRevolution) | ohne Limit setzte die Erklärung ein 40-Runden-Limit, Spiel endete ohne Sieger | kein Limit, wenn die Partie keines hat |
| Erste Landungswelle | CvPlayerAI.cpp | 10 % von 5 Schiffen = 0 Schiffe | mindestens ein Schiff |
| Verteidigung der Rollenstädte | CvCityAI.cpp (AI_casualDefenceThreat) | Befestigung nur bei Erklärung oder Feind in 3 Feldern | Feind in 5 Feldern oder beladenes Schiff in 6; eine Artillerie; Musketen/Pferde nach Erklärung vorrangig |
| Staatsmänner | CvCityAI.cpp, CasualEconomy.cpp | einer ab Größe 6 | ab Größe 4, je 6 Einwohner einer mehr bis 50 %; Druckerei und Zeitung in jeder Liste |
| Build-Nummer | CasualVersion.h | 1210 | 1230 |

### Version 0.15

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Lagebild abgesichert | CvMainInterface.py | Import und Aufrufe von CasualDashboard ungeschützt: ein Fehler stört Hauptoberfläche, Tooltips und Klicks | Import und jeder Aufruf in try/except, Fehler nur im Python-Log |
| Import/Export-Fenster | CvDLLButtonPopup.cpp | alle 63 Waren (gefiltert nur im Kurzmodus) | für das Volk gesperrte Waren fehlen, außer die Kolonie lagert sie oder hat eine Einstellung dafür; Aufbau und Auslesen nutzen dieselbe Prüfung |
| Zollhaus-, Binnenmarkt- und Stadtfeld-Fenster | CvDLLButtonPopup.cpp | gesperrte Waren gelistet | dieselbe Prüfung wie Import/Export (Stadtfeld: nur wenn nicht schon gewählt) |
| Gebäudesymbole im Koloniebildschirm | CvMainInterface.py | zweiter Beruf ohne Sperrprüfung (Weber Wollstoff, Schneider Alltagskleidung, Silberschmiede Salz ...) | gesperrte Berufe übersprungen |
| Berater: Gebäudeseite | DomesticAdvisorTable.py | Spalte für jedes Sondergebäude, auch Walöl und entfernte | Sondergebäude ohne verbliebenes Gebäude haben keine Spalte |
| Zivilopädie Berufe | CvPediaProfession.py | Walfang-Test mit Listenposition, Markierung in falscher Zeile | Test mit Berufs-ID, Markierung nach sichtbarer Zeile |
| Zivilopädie Geländeverbesserungen | CvPediaScreen.py, CvPediaMain.py, CvPediaImprovement.py | Steinbruch, Lehmgrube, Saline, Weinberg, Sammelposten gelistet | ausgeblendet samt ihren Ausbaustufen; Hütten und Karten-Verbesserungen bleiben |
| Warenleiste | CvMainInterface.py | nur beim Start der Oberfläche aufgebaut | beim Öffnen einer Kolonie neu aufgebaut, wenn sich die Warenliste geändert hat |
| Warenleiste Abschlussstücke | CvMainInterface.py | bei 25 oder 26 Waren Abschluss an falscher Stelle | Abschluss an der letzten Spalte jeder Zeile |
| Europa-Preisgedächtnis | CvEuropeScreen.py, CvEventManager.py | nie geleert | bei Spielstart und Laden geleert |
| Lagerprognose | CvMainInterface.py, CvDomesticAdvisor.py | gesperrte Berufe mitgezählt | übersprungen |
| Build-Nummer | CasualVersion.h | 1230 | 1240 |
| Steuer-Unzufriedenheit | GlobalDefinesAlt.xml | TAX_DIVISOR_UNHAPPINESS 5 (20 % Steuer = 4 Unzufriedene) | 20 (20 % Steuer = 1, 40 % = 2) |
| Diebstahl von Einwanderern | GlobalDefinesAlt.xml | BASE_CHANCE_STEALING_IMMIGRANT 100 | -1 (aus; 0 ließe 0,1 % je Runde) |
| Kirchenforderung | GlobalDefinesAlt.xml | BASE_CHURCH_DEMAND 600 | unverändert: 0 ergäbe einen negativen Zufallsbereich und negative Preise |
| Zollhaus | economy_apply.py, CIV4BuildingInfos.xml | 550 Hämmer, 200 Eisenwaren, braucht Große Lagerhauserweiterung | 300 Hämmer, 100 Eisenwaren, braucht Lagerhauserweiterung (Schiffswerft und Palast weiter nötig) |
| Lagebild: Zollhaus-Hinweis | CasualDashboard.py | - | Hauptstadt mit Lagerhauserweiterung und vollem Lager: „Zollhaus bauen“ |
| Schiffsboni von Gründervätern und Eigenschaften | economy_apply.py (TRAIT_SHIP), CIV4TraitInfos.xml | 38 Einträge auf entfernte Schiffe (Bermúdez, Kuskow, de Grasse, Raleigh, Menéndez, Seefahrer, Admiral) | auf Karavelle, Handelsschiff, Galeone, Fregatte umgelegt oder entfernt |
| Prüfung Schiffsboni | economy_check.py | - | Prüfung 8: Bewegung/Stärke einer Eigenschaft auf entfernte oder gesperrte Einheitenklasse |
| Doppelte Text-Tags | Assets/XML/Text (11 Dateien), dupcheck.py | 12 Tags doppelt mit verschiedenem Text, einer davon nie definiert | veraltete Kopien entfernt; TXT_KEY_ERROR_XML_UNSIGNED_NEGATIVE_NUMBER angelegt; neues Werkzeug dupcheck.py |
| Hilfetexte | names_apply.py | Pedia: rund 60 Waren, Zufriedenheit ohne Schwellen; Erste Schritte: Soldat schließt sich an; Häuptling-Knopf falsch benannt | 24 Waren, ab 8/12/16 Einwohnern; zweiter Siedlungsgründer mit B, Soldat bleibt Wache; Knopftexte wie im Spiel |
| Schwierigkeit Casual, Lager, Wälder | names_apply.py | Späher und Pionier immer am Kai; Lager „verdirbt“ ohne Menge; Option Wälder unklar | mit Fairem Start auf dem Startschiff; Hälfte des Überschusses je Runde, Erweiterungen verkaufen; Option nur für Forts, Mindestwald 5/9 gilt immer |
| Gründerväter-Texte | names_apply.py | Gregório, Sor Juana, Bermúdez, Kuskow, de Grasse, Raleigh, Cook, Jolliet, Carter nannten alte Boni; Recht, Schießpulver-Einheiten | Texte nach den XML-Werten; Justiz, Einheiten mit Schusswaffen |
| Begriffe | names_apply.py (TERMS), Casual-Dokumente | Werkzeug, Musketen, Stadt gemischt | Eisenwaren, Schusswaffen, Kolonie in allen Casual-Texten |
| Tippfehler und Namen | names_apply.py | angzeigt, Hemispheren, erobertert, läger, Caravela Redonda, Ihrer, Iguana, Llamas, Shrimps, Buschland roden englisch | korrigiert |
| Spielgeschwindigkeiten | names_apply.py, WAS-IST-NEU.md, MEHRSPIELER.md, TESTPARTIE.md | verschiedene Angaben | S 110 Runden (ein Abend), M 160 (langer Abend), L 240 (zwei Abende), kein Rundenlimit |
| Lagebild: kurze Zeilen | CasualDashboard.py, names_apply.py | Hinweise und Entscheidungen bis über 100 Zeichen, abgeschnitten | eine Zeile bis etwa 34 Zeichen, ganzer Satz im Tooltip; Experte aus Afrika mit Afrika-Preis |
| Dokumente | SCHNELLSTART.md (neu), INSTALLATION.md, TASTENKUERZEL.md, NAMEN.md | - | Schnellstart-Seite; LAN-Abend ohne Radmin; Einheiten-Befehle; Schiffsboni und Plurale |

### Version 0.16

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Mehrspieler: Fenster Import/Export und Zollhaus | CvDLLButtonPopup.cpp | beim OK wurde neu entschieden, welche Waren-Zeilen es gibt (u. a. nach Lagerbestand); änderte sich der Bestand bei offenem Fenster, gingen Änderungen verloren oder es wurden falsche Werte geschickt | beim OK zählen genau die Zeilen, die das Fenster wirklich hatte |
| Automatik: Artillerie nach der Befestigung | CvCityAI.cpp | gezählt nur auf dem Koloniefeld: jede ausgerückte Artillerie ließ die Kolonie eine neue bauen, ohne Ende | höchstens eine je Rollen-Kolonie: eigene Artillerie im Landgebiet plus in Bau gegen die Rollen-Kolonien dort |
| Prüfsumme der Installation | Casual-Pruefsumme.bat, Casual-Pruefsumme.ps1 (neu), MEHRSPIELER.md | - | 8 Zeichen über DLL, XML, Python, PrivateMaps (Zeilenenden egal); Checkliste für den Gastgeber, Desync-Logs vergleichen |
| DLL-Build | CasualVersion.h | 1240 | 1250 |
| Warenleiste im Kolonie-Bildschirm | CvMainInterface.py | änderte sich die Warenliste (Altspielstand, Hotseat), wurde die Leiste an Ort und Stelle neu aufgebaut: doppelte Kästen | kein Umbau mehr im laufenden Spiel; die Leiste wird beim nächsten Laden eines Spielstands neu angelegt |
| Lagebild-Fehler im Log | CvMainInterface.py | ein Fehler im Lagebild schrieb bei jedem Neuzeichnen einen Traceback | jeder unterschiedliche Fehler nur einmal |
| Lagebild: Erste Schritte | CasualDashboard.py | Lagebild höchstens 55 % der Bildschirmhöhe; die Checkliste klappte sich bei Platzmangel selbst zu | unter 2 Kolonien oder unter 6 von 12 Haken bis 70 % (höchstens bis zum freien Bereich), Checkliste klappt nie von selbst zu; Plan, Entscheidungen und Hinweise weichen zuerst |
| Siedlungsplan auf anderen Karten | CvGame.cpp | Land ging an den nächsten Startpunkt jeder Kolonialmacht, auch der KI: Hauptstadt-Vorschlag eines Menschen konnte fehlen | nur Startpunkte menschlicher Spieler; findet ein Mensch so keinen Hauptstadtplatz, gilt die Regel für ihn nicht (Streifenkarte unverändert) |
| Gebäude ohne Arbeiter | CvCity.cpp | Division durch die Berufsleistung, die 0 sein kann | bei Leistung 0 übersprungen; sonst gleiches Ergebnis |
| Silber auf der Streifenkarte | Casual_Faire_Streifen.py | vorhandenes Silber zählte nur auf Hügeln und Bergen | Silber auf jedem Feld von Streifen 0 zählt, bevor eins dazukommt |
| Zollhaus-Text | XML_AUTO_UTF8_BuildingInfo.xml | Englisch: Voraussetzung Große Lagerhauserweiterung; Lagerhauserweiterung fehlte in beiden Sprachen | Lagerhauserweiterung, Regierungspalast und Schiffswerft |
| Name der Spieloption | MEHRSPIELER.md, BTP-UNTERSCHIEDE.md, WAS-IST-NEU.md, TESTPARTIE.md, XML_AUTO_UTF8_ConceptInfo.xml | Keine Ereignisse / No Events | Keine Zufallsereignisse / No Random Events |
| Mehrspieler-Blatt: Unabhängigkeit, Prüfsumme | MEHRSPIELER.md | Automatik baut Palisade, Fort und Artillerie; Lage der Prüfsummen-Skripte unklar | Befestigung und Artillerie erst nach der Erklärung oder bei Feind bis 5 Felder an Land / beladenem Feindschiff bis 6 Felder auf See; Soldaten stellen die Spieler; .bat und .ps1 beide im Mod-Ordner |
| DLL-Build | CasualVersion.h | 1250 | 1260 |

### Version 0.17

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Gründen nach dem Landen | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml | Erster Schritt sagte nur „dann drück B“; nach dem Landen hat der Kolonist keine Bewegung mehr (Landen kostet alle Bewegungspunkte, Gründen braucht noch welche), B wirkte scheinbar nicht | steht ein gründungsfähiger Kolonist ohne Bewegung auf dem grünen Feld: „Dein Kolonist steht richtig. Beende die Runde (Enter), dann drück B.“; sonst Zusatz „Nach dem Landen geht das erst in der nächsten Runde.“ |
| Tutorial-Fenster im Kolonie-Bildschirm | CvAdvisorUtils.py | beim ersten Öffnen „Siedlungsbildschirm …“ im kleinen Fensterbereich, OK-Knopf nicht erreichbar, Import/Export-Fenster öffneten sich dahinter nicht | Fenster entfällt (das Lagebild erklärt die Kolonie); die Meldung „gesehen“ an alle Rechner wird wie bisher geschickt |
| Lagebild und Feld-Tooltip | CasualDashboard.py | in den ersten Runden bis 70 % der Bildschirmhöhe, der Feld-Tooltip (wächst ab etwa 68 % nach oben) lag darüber | höchstens 60 % |
| Hinweis Spieloptionen | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml | Hinweis der ersten 5 Runden nur für Schwierigkeit und Tempo | auch „Optionen nicht wie empfohlen: …“, wenn Fairer Start, Aufgedeckte Karte, Ureinwohner im Landesinneren, Kleineres Königliches Expeditionskorps oder Keine Wilden Tiere an Land / im Wasser aus sind oder Keine Zufallsereignisse an ist (nur gelesen) |
| Liste „Schwerpunkt setzen“ | CvMainInterface.py, names_apply.py, CIV4GameText_Colonization_utf8.xml | je Ware nur Symbol und „Neutral“ | Symbol, Warenname und Zustand („neutral“, „bevorzugt“, „gemieden“); Waren ohne Schwerpunkt-Wirkung und die Rollen waren schon ausgeblendet |
| DLL-Build | CasualVersion.h | 1260 | 1270 |
| Staatsmänner der Automatik | CvCityAI.cpp | weitere Staatsmänner (1 je 6 Einwohner) nur bis 50 % Rebellen der Kolonie; das Team blieb knapp unter den 50 % für die Erklärung hängen | bis 60 % |
| Hinweis Rebellen 30–49 % | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml | nur die Überschrift „Team X % von 50 %“ | „Rebellen im Team X % von 50 %: mehr Glocken nötig (Weiser Staatsmann in Europa: N Gold)“ mit dem aktuellen Europapreis; Tooltip: Staatsmann ins Rathaus, Druckerpresse/Zeitung, größeres Rathaus, Experte aus Europa |
| Waffen- und Pferdezahlen | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml, MEHRSPIELER.md | fest 50 Schusswaffen je Soldat und 50 Pferde je Dragoner (auf Casual S wirklich 17, auf M 25) | Zahlen des Spieltempos aus getYieldEquipmentAmount (Soldat = Koloniale Miliz, Dragoner); Texte nehmen die Zahl als Argument, Doku: „je nach Spieltempo, das Lagebild zeigt die Zahl“ |
| Kleineres Königliches Expeditionskorps | GlobalDefinesAlt.xml (REDUCED_REF_PERCENT), names_apply.py, XML_AUTO_UTF8_GameOptionInfo.xml | 50 %: je König 15 kämpfende Landeinheiten (5 Linieninfanterie, 2 leichte Infanterie, 1 Dragoner, 2 Kavallerie, 3 Artillerie, 2 Hessen) + General, 5 Schiffe | 30 %: 12 (3/2/1/2/2/2) + General, 4 Schiffe; wirkt nur mit der Option (und auf die Wachstumsschwelle der Königsarmee von KI-Kolonialmächten); Hilfetext „30 Prozent, etwa 12 Landeinheiten“ |
| Verteidigungs-Checkliste | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml, MEHRSPIELER.md | nur Soldaten je Kolonie, Artillerie „N“; Königsheer zählte den General mit | „Bewaffnete: X von Y (Königsheer: Z Landeinheiten)“ ab 30 % Rebellen, Y = Z × 1,25 (ab 65 % Rebellen × 1); Artillerie „N von 2“; Tooltip: Küstenkolonie mit Fort/Festung, 2 Artillerie, ein Drittel Dragoner; General zählt nicht mehr |
| Boykott | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml, MEHRSPIELER.md | boykottierte Waren fielen stillschweigend aus allen Europa-Werten | Hinweis „X ist in Europa boykottiert (Aufheben: N Gold)“ (Preis wie im Europa-Bildschirm); Tooltip: Zollhaus, Wagenzug an Ureinwohner, Freibeuter nach Port Royal, Aufheben in Europa (Afrika ist mitboykottiert) |
| Hinweis Spieloptionen: Siegbedingungen | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml, MEHRSPIELER.md | nur Spieloptionen | auch Zeitsieg (Punktesieg nach Rundenlimit) oder Vorherrschaft an bzw. Unabhängigkeit aus (isVictoryValid, nur gelesen); Einstellungsblatt nennt den Zeitsieg |
| Hinweis langsames Wachstum | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml | – (Nahrungsspeicher fest 100, Automatik zielt auf +2: ein Kolonist in 50 Runden) | ab Runde 30, wenn keine Kolonie in 25 Runden wächst: Wachstum kommt aus Einwanderung, Kauf, Ureinwohnern; Automatik unverändert |
| Hinweis kein Schiff | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml | – | ohne hochseetaugliches Schiff und mit weniger Gold als das billigste Schiff: Gold vom Mitspieler (Diplomatie), Waren per Wagen an Ureinwohner, Karavelle im Trockendock bauen |
| DLL-Build | CasualVersion.h | 1270 | 1280 |

### Version 0.18

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Königsheer im Lagebild nach der Erklärung | `Assets/Python/Screens/CasualDashboard.py` `armyStrength` | zählte nur Einheiten in der Einheitenliste des Königs; das Landheer entsteht bei der Erklärung in Europa (`CvTeam` `initEuropeUnit`) und fehlte, die Zeile zeigte 0 und wurde grau | zählt auch die Einheiten des Königs in Europa (`getNumEuropeUnits`/`getEuropeUnit`), ohne General (`canAttack`) |
| Wachstumshinweis | `CasualDashboard.py` `collectLateHints`, `TXT_KEY_CASUAL_HINT_SLOW_GROWTH_REC` | „100 Nahrung auf den Casual-Tempi“ (Casual L: 150) | nennt den echten Nahrungsbedarf der Kolonien (`growthThreshold`, kleinster Wert) und die Runden bei +2 |
| Kurze Hinweiszeilen mit der Zahl vorn | `CasualDashboard.py`, `CIV4GameText_Casual_Lagebild.xml` | Staatsmann-Preis, Boykottkosten, Gold/Schiffspreis, Königsheer fielen in der schmalen Ansicht hinter „..“ weg | neue Kurztexte `*_SHORT` („1234 Gold: Staatsmann (Rebellen 35%/50%)“, „Bewaffnete 8/15 (König 12)“), der ganze Satz steht im Tooltip (`TXT_KEY_CASUAL_INDEP_ARMY_FULL`) |
| Platzmangel im Unabhängigkeitsabschnitt | `CasualDashboard.py` `draw` | die letzten Zeilen fielen weg, auch Kolonie-Zeilen | erst graue Zeilen (nichts zu tun), dann die Zeilen der Erklärung, dann übrige Zeilen von unten; Kolonie-Zeilen zuletzt |
| Options-Hinweis | `CasualDashboard.py`, `TXT_KEY_CASUAL_HINT_OPTIONS(_LIST/_REC)` | „Optionen nicht wie empfohlen: Punk..“; Industrialisierungssieg nicht geprüft | „Optionen prüfen (n)“, Liste im Tooltip; `VICTORY_PRODUCTION` muss aus sein (`VICTORY_SCORE` ist im Einrichtungsbildschirm nicht wählbar) |
| Gründungsschritt nach dem Landen | `CasualDashboard.py` `siteUnitState`, `Assets/Python/Screens/CvMainInterface.py` `redraw` | „Dein Kolonist steht richtig …“ erschien nicht: das Lagebild wurde nach Einheitenzügen nicht neu gezeichnet | ohne eigene Kolonie zeichnet es auch bei Einheitenzügen/Ausladen neu; steht nur eine Einheit auf dem grünen Feld, die nicht gründen kann (Pionier, Späher, Soldat), nennt es sie und den Beruf Siedlungsgründer (`TXT_KEY_CASUAL_LAGE_FOUND_WRONG_DO`) |
| Hauptstadt-Vorschlag bleibt stehen | `Project Files/DLLSources/CvGame.cpp` `casualPlanForPlayer` | ein später gefundener Platz mit 20 % mehr Wert (oder Meeresnahrung) ersetzte das grüne Feld, auch während der Kolonist hinlief | das grüne Feld wechselt nur, wenn dort keine Kolonie mehr gegründet werden kann (Stadt, `canFound`, Kolonie in der Nähe, von einem früheren Spieler beansprucht); `CASUAL_PLAN_SWITCH_PERCENT` entfernt |
| Lagebild in den ersten Runden | `CasualDashboard.py` `DASH_BOTTOM_PCT_START`, `draw` | 60 % (2560x1440: Unterkante 845 px, 59 %) | 52 %; reicht der Platz nicht, fallen erst die „Warum“-Zeilen, dann abgehakte Checklisten-Einträge weg, die Checkliste bleibt offen |
| Stimmungsfenster der ersten Runden | `Assets/XML/Events/CIV4AchieveInfos.xml` über `Project Files/casual-tools/economy_apply.py` `ACHIEVES_OFF` | „Richtfest“ (`ACHIEVE_FOUNDING`) und „Religiöse Rettung für die Wilden“ (`ACHIEVE_FIRST_CHRISTIAN_MISSIONARY`, `ACHIEVE_FIRST_RUSSIAN_MISSIONARY`) `bActive` 1 | `bActive` 0 (Errungenschaften, nur Einzelspieler-Fenster, geben nichts) |
| Schwerpunkt-Liste FR/IT/ES | `Assets/XML/Text/CIV4GameText_Colonization_utf8.xml` `TXT_KEY_EMPHASIZED`, `_DEEMPHASIZED`, `_EMPHASIS_NEUTRAL` | nur Symbol | mit Warenname `%s2` wie EN/DE |
| Dokumentation | `docs/casual/WAS-IST-NEU.md`, `TESTPARTIE.md`, `BTP-UNTERSCHIEDE.md` | „halbiert“, „50 je Soldat“, 17 Landeinheiten | 30 % (etwa 12 Landeinheiten je König), Ausrüstung je Tempo (17 auf Casual S, 25 auf Casual) |
| DLL-Build | `Project Files/DLLSources/CasualVersion.h` `CASUAL_DLL_BUILD` | 1280 | 1290 |

### Version 0.19

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Junge Kolonie ohne Rolle: Bürger | Project Files/DLLSources/CvCityAI.cpp (AI_assignWorkingPlots, AI_citizenProfessionValue), CasualVersion.h | alte Bewertung (Glocke ≈ 13,75, Nahrung 5): der einzige Bürger ging nach dem Gemeindehaus als Staatsmann ins Rathaus, kein Nahrungs- oder Holzfeld | menschliche Städte unter Größe 4: Staatsmann nur als letzte Wahl; Städte ohne Rolle unter Größe 4 bekommen die Regeln 1 und 5 (Nahrung bis +2, Holzfäller, Zimmermann); ab Größe 4 ohne Rolle wie bisher; Build 1300 |

### Version 0.20

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Erste Bürger (Größe 2–3) | CvCityAI.cpp/.h (AI_casualSmallColonyLumber, AI_casualBasicNeedsFollowUp, AI_assignWorkingPlots) | menschliche Kolonie ohne Rolle unter 4: Holzfäller nur bei unter 30 Holz und ohne Holzproduktion; Rest vom Optimierer, oft Bauer + Zimmermann oder Holzfäller + Bauer mit leerem Zimmermann | ab Größe 2 immer Holzfäller + Zimmermann, Nahrungsarbeiter wechseln nur, wenn die Nahrung ≥ 0 bleibt; nur ein freier Bürger: Wechsel Holz/Zimmermann mit Hysterese |
| Größe 1 Holz/Zimmermann | CvCityAI.cpp (AI_casualSmallColonyLumber) | Holzfäller unter 30 Holz, Zimmermann ab 30: Wechsel um die Schwelle alle paar Runden | Zimmermann ab 30 Holz, zurück zum Holz erst, wenn der Vorrat nicht mehr für eine Runde des Zimmermanns reicht |
| Experten in kleinen Kolonien | CvCityAI.cpp (AI_casualPickCitizen) | Holzfäller/Zimmermann-Schritte nahmen auch Experten aus ihrem Beruf (z. B. Fischer) | Kolonien ohne Rolle lassen Experten in ihrem Beruf; Rollenstädte unverändert |
| Staatsmann-Wert unter Größe 4 | CvCityAI.cpp (AI_citizenProfessionValue) | Staatsmann immer mit Wert 1 | erfahrener Staatsmann behält seinen normalen Wert |
| Gezeigter Hauptstadtplatz | CvGame.cpp (Siedlungsplan) | Halteregel des grünen Felds für alle Spieler (Speicher je Rechner verschieden) | Halteregel nur für den aktiven Spieler, andere Spieler bekommen die frische Wahl; nur Anzeige |
| Lagebild Unabhängigkeit | CasualDashboard.py | bei Platzmangel konnte die Überschrift „Verteidigung“ vor den Kolonie-Zeilen wegfallen | Kolonie-Zeilen fallen zuerst weg, die Überschrift zuletzt |
| Lagebild Versklavte | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml (TXT_KEY_CASUAL_HINT_SLAVES, _REC) | kein Hinweis | eine Info-Zeile je Spieler mit der Zahl der Versklavten in den Kolonien und ihren Folgen |
| Errungenschaft protestantischer Missionar | CIV4AchieveInfos.xml (über economy_apply.py, ACHIEVES_OFF) | ACHIEVE_FIRST_CHRISTIAN_MISSIONARY_PROT bActive 1 | bActive 0 (wie die anderen fünf) |
| Doku | MEHRSPIELER.md, SCHNELLSTART.md, ENTWURF-1.0.md, UMSETZUNG-1.0.md, WAS-IST-NEU.md | König landet „bei seinen Kolonien“; alter Optionshinweis; Gut zu wissen ohne Versklavte, Schwur, Kirchenspende, erste Bürger | König landet an jeder Küstenkolonie des Teams; „Optionen prüfen (n)“ mit der Liste der geprüften Optionen; neue Punkte in Gut zu wissen; Nachträge zu 0.19/0.20 |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1300 | 1310 |
| Lagebild: Schritte „Bürger auf Nahrung und Holz“ und „Zimmermann“ | Assets/XML/Text/CIV4GameText_Casual_Lagebild.xml | Anleitung, Bürger von Hand zu setzen | Kolonisten suchen sich ihre Arbeit selbst; zweiter Siedlungsgründer mit B in die Kolonie |

### Version 0.21

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Rebellenanteil des Teams | CvTeam.cpp (getRebelPercent) | geteilt durch alle Kolonisten, auch Soldaten, Pioniere und Einheiten in Europa | geteilt durch die Einwohner der Kolonien, je Kolonie höchstens 100 % |
| Baufenster: Einheiten | CvDLLButtonPopup.cpp (launchProductionPopup) | „empfohlen“ auch ohne nötige Waren oder bei über 15 Runden | dann keine Empfehlung, weiter wählbar |
| Baufenster: Gebäude | CvCityAI.cpp (AI_bestBuildingThreshold, nur bAsync) | „empfohlen“ auch ohne nötige Waren | dann keine Empfehlung, weiter wählbar |
| Zimmermann ohne Schwerpunkt | CvCityAI.cpp (AI_assignWorkingPlots) | Grundregel nur unter Größe 4 | für jede Größe menschlicher Kolonien |
| Zimmermann aus Holzfällern | CvCityAI.cpp (AI_casualPickCitizen) | ohne freien Bürger kein Zimmermann, auch bei mehreren Holzfällern | ab zwei Holzfällern wird einer Zimmermann (kein Experte, nicht gesperrt) |
| Nahrung bei Mangel | CvCityAI.cpp (AI_casualFoodFollowUp) | der Bürger mit dem kleinsten Wert geht aufs Feld, auch der einzige Zimmermann | einziger Zimmermann oder Staatsmann geht zuletzt |
| Lagebild Unabhängigkeit | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml (TXT_KEY_CASUAL_INDEP_READY) | „+0 Kolonien mit Lücken“; Überschrift ohne Inhalt | „Kolonien bereit: n“; leere Überschrift entfällt |
| Hinweise zur Erklärung | CIV4GameText_Casual_Lagebild.xml, CIV4GameText_Colonization_utf8.xml (TXT_KEY_CASUAL_HINT_REVOLUTION_REC) | verweist auf den Kontinentalkongress | Revolutionsberater (F3), „Revolution starten“ |
| Lagebild: Schritt „Zimmermann“ | CIV4GameText_Casual_Lagebild.xml (CARPENTER_DO) | ohne Bedingung | nennt, wann der Zimmermann von selbst anfängt |
| Doku | MEHRSPIELER.md, SCHNELLSTART.md, WAS-IST-NEU.md | alter Rebellenanteil, falscher Bildschirm | angepasst |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1310 | 1350 |

### Version 0.22

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Staatsmänner-Hinweis | CasualDashboard.py (collectStatesmen), CvTeam (getCasualTurnsToRebels), CvCity (getCasualStatesmenWaiting, getCasualStatesmanFreeSlots, getCasualBellsFull) | kein Hinweis | Lagebild nennt wartende Experten, freie Plätze und die Runden bis 50 % Rebellen nach dem Wechsel; nur Anzeige |

### Version 0.23

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Aufträge der Krone | CasualDynamics.cpp/.h (neu), GAMEOPTION_CROWN_ORDERS | nicht vorhanden | gemeinsamer Auftrag aller Menschen: Verkäufe minus Einkäufe einer selbst hergestellten Ware in fester Frist; Belohnung 200–1200 Gold je Spieler oder ein Experte, sonst Steuer; ab der Hälfte straffrei |
| Marktzyklen | CasualDynamics.cpp, CvPlayer.cpp (getYieldBasePrice, getYieldBuyPrice, getYieldSellPrice), GAMEOPTION_MARKET_CYCLES | nicht vorhanden | Preisereignis in Europa, 3 Runden vorher angekündigt; Grundpreis und Binnenmarkt bleiben unberührt |
| Silberrausch | CasualDynamics.cpp, GAMEOPTION_SILVER_RUSH | Silbervorkommen unerschöpflich | am Anfang Zusatzertrag, danach leer; nicht für Vorkommen, die auch Erz geben |
| Gemeinsame Meilensteine | CasualDynamics.cpp, GAMEOPTION_MILESTONES | nicht vorhanden | 7 Ziele mit Belohnung für alle menschlichen Spieler |
| Spielstand | CvGameSavegame.cpp, CvGame.h | – | Zustand der vier Systeme wird gespeichert; Spielstände aus 0.22 laden mit leerem Zustand |
| Lagebild | CasualDashboard.py (collectDynamics), CyGame (getCasualDynamics), CIV4GameText_Casual_Dynamics.xml | – | Zeilen für Auftrag, Markt, Silber und nächstes Ziel; Optionsprüfung erweitert |
| Automatischer Verkauf in Europa | CvSelectionGroupAI.cpp, CvSelectionGroup.cpp, CvUnitAI.cpp, CvUnit.cpp, CvEuropeScreen.py, CIV4GameText_Casual_AutoEurope.xml | automatisierte Schiffe menschlicher Spieler fahren nicht nach Europa | mit Route Kolonie → Europa laden, fahren, verkaufen, zurückkehren; Stopp-Knopf im Europa-Bildschirm |
| Einfache Wirtschaft | CasualEconomy.cpp/.h, CvInfos.cpp, CvPlayer.cpp, CvCityAI.cpp, CvGameTextMgr.cpp, CvMainInterface.py, CIV4GameText_Casual_Simple.xml, GAMEOPTION_SIMPLE_ECONOMY (aus) | 24 Waren | an: Silberwaren, Polstermöbel, gefütterte Mäntel und festliche Kleidung kann niemand herstellen |
| Bekannte Küste | CvGame.cpp (casualRevealKnownCoast), GAMEOPTION_KNOWN_COAST (aus) | – | an: Meer und Küstenland zu Beginn aufgedeckt, nur das Gelände; die grünen Kreise zeigen nur noch Fundstellen, die das Team gesehen hat |
| Erstes Dorf | Casual_Faire_Streifen.py, CvPlayerAI.cpp (AI_createNativeCities) | 7, 9 oder 11 Felder entfernt | 6 Felder in jedem Streifen; wird als zweites Dorf des Stammes gegründet |
| Karte ein zweites Mal erzeugen | Casual_Faire_Streifen.py (getGridSize) | Startplätze und Dörfer der vorigen Karte blieben im Speicher | werden geleert |
| Leiste auf 32:9 | CvMainInterface.py (HUD_WIDTH, HUD_X) | über die ganze Breite | auf 16:9 begrenzt und mittig, ab 1,8:1 |
| Zwischenspeicher | CvGame.cpp, CvPlayerAI.cpp, CvCity.cpp, CvPlayer.cpp, CvUnit.cpp | Wegsuche, Haltung, Ranglisten und Kulturwerte konnten nach dem Laden von den anderen Rechnern abweichen | werden auf allen Rechnern beim Rundenwechsel gleich erneuert |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1370 | 1400 |

### Version 0.24

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Silberrausch | CasualDynamics.cpp/.h (doSilver), CIV4GameText_Casual_Dynamics.xml | Vorkommen leer nach 240–360 Silber, mit Experten oft vor der Hälfte der Partie | leer nach 60–80 % der geplanten Runden (S: 66–88, M: 96–128, L: 144–192), mindestens 30 Runden nach Abbaubeginn; +50 % in den ersten 20 Runden; Warnung 12 Runden vorher (Werte für M); Spielstandformat 2, Format 1 lädt weiter |
| Automatisches Laden für Europa | CvSelectionGroupAI.cpp | wählte nach Menge | wählt nach heutigem Europapreis je Laderaum; die Ware des Kronauftrags zuerst; kleine Ladung erlaubt, wenn sie den Auftrag erfüllt |
| Kronauftrag über Silber | CasualDynamics.cpp (orderTurns) | rechnete mit voller Förderung bis zum Ende der Frist | nur solange ein Vorkommen der Spieler noch reicht |
| Beförderung und Automatik | CvUnit.cpp (setPromotionReady) | eine bereitstehende Beförderung schaltete die Automatik ab, das Schiff wartete beladen in Europa | Schiffe und Wagen mit festen Routen fahren weiter, die Beförderung bleibt wählbar |
| Abholen in Nebenkolonien | CasualDashboard.py (shippedOn) | aus, sobald die Hauptstadt die Ware ausführt, auch nur nach Europa | nur aus, wenn eine andere eigene Kolonie die Ware einführt |
| Segel- und Ladehinweise | CasualDashboard.py, CyCity (hasCasualEuropeShip), CySelectionGroup (hasCasualEuropeRoute) | automatische Schiffe wurden mitgezählt | Kolonien und Schiffe mit automatischer Europaroute bleiben außen vor; Kronauftrag und angekündigter Preis stehen dabei |
| Hinweise zu Silber und Arbeitsplätzen | CasualDashboard.py (idleWorkers, silverTurns, cityPlan) | keine Meldung bei erschöpftem Feld oder leerer Werkstatt | Meldung für stillstehende Arbeiter; kein Rat zu Silberexperten ab 25 Runden vor dem Ende; neuer Rollenvorschlag, wenn eine Bergstadt nichts mehr abbaut |
| Einfache Wirtschaft | CasualDashboard.py (professionOff), CvPlayer.cpp (getEuropeUnitBuyPrice) | Nachschub für abgeschaltete Berufe, gesperrte Experten in Europa käuflich | beides aus |
| Siedlungsplan | CasualEconomy.cpp (evaluateSite) | rechnete mit unentdeckten Feldern | nur mit Feldern, die das Team gesehen hat |
| Texte | CIV4GameText_Casual_Dynamics.xml, CIV4GameText_Casual_Lagebild.xml | – | Optionsprüfung nennt die vier neuen Systeme, erste Ladung erklärt die Route, Auftrag zeigt den eigenen Bestand |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1400 | 1450 |

### Version 0.25

Nur Mehrspieler: Ursachen für „Out of Sync“ (OOS) behoben. Regeln und Werte sind unverändert. Alle Spieler brauchen diese Version.

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Beitreten und Laden | CvPlayer.cpp (verifyImmigration) | beim Laden würfelte der beitretende Rechner Auswanderer für Kirche und wilde Tiere aus, die anderen nicht: OOS sofort | nur noch für Spieler mit König |
| Eigener Platz beim Beitreten | CvPlayer.cpp (casualCheckHumanCaches, casualRefreshCityCaches), CvPlayerCivEffect.cpp, CvGame.cpp, CvCity.cpp (casualRebuildThresholds, casualUpdatePlotYields, casualRefreshStorageLossCache) | der eigene Platz gilt beim Laden kurz als KI; Boni, Lagergrenzen und Felderträge blieben auf KI-Werten | werden neu berechnet, sobald der Platz als Mensch gilt, und bei jedem Rundenwechsel auf allen Rechnern |
| Nummern von Ereignissen, Kolonien, Einheiten | CvSavegame.h, CvIdVector.h, CvPlayerSavegame.cpp, CvGameSavegame.cpp | war eine Liste beim Speichern leer, fehlte ihr Nummernzähler; der Beitretende vergab andere Nummern und seine Antwort auf ein Ereignis kam bei den anderen nicht an | Zähler wird immer gespeichert; Spielstände aus 0.24 laden weiter |
| Baufenster | CvCityAI.cpp (AI_hasCoastalRoute), CvGameCoreUtils.cpp | die Empfehlung im Baufenster legte für die Frage „Küstenroute zu einer anderen Kolonie?“ eine versteckte Einheit an, nur auf dem Rechner mit dem Fenster; danach bekam jede neue Einheit dort eine andere Nummer | Suche über die Wasserfelder ohne Einheit |
| Bürgerverteilung | CvPlayerAI.cpp (AI_assignWorkingPlots) | alle Kolonien eines Spielers gleichzeitig auf mehreren Prozessorkernen; verließ dabei ein Bürger eine Kolonie, hing das Ergebnis vom Zeitablauf des Rechners ab | Kolonien nacheinander |
| Wegsuche, Einheitenleiste | KmodPathFinder.cpp/.h, CvDLLWidgetData.cpp | alte Wegdaten bei zufällig gleicher Speicheradresse möglich; Klick in der Stadtansicht konnte eine Einheit nur lokal einziehen lassen | Vergleich mit Nummer der Gruppe; Klick ohne Wirkung |
| Reihenfolge der Einheiten | CvIdVector.h, CvPlayer.h | Reihenfolge hing von der Vorgeschichte des Rechners ab (hash_map) | nach Nummer (std::map) |
| Stadtansicht und Tooltips | CvCity.cpp/.h, CyCity.cpp, CvGameTextMgr.cpp, CvDLLWidgetData.cpp, CvMainInterface.py | schrieben Zufriedenheit, Ordnung und Kriminalität nur auf dem eigenen Rechner in die Kolonie | rechnen nur noch für die Anzeige; die Kolonie aktualisiert ihre Werte beim Rundenwechsel |
| Rang einer Kolonie | CvCity.cpp (findYieldRateRank, findPopulationRank) | Zwischenspeicher, den die Bauauswahl auf einem Rechner füllte | ohne Zwischenspeicher |
| Haltung und Nachbarschaft | CvPlayerAI.cpp, CvCityAI.cpp | Anzeige füllte Zwischenspeicher der KI | nur noch die gemeinsame Berechnung |
| Feilschen mit Häuptling und König | CvPlayer.cpp (applyBargainOutcome) | Handelsverbot und Haltung zuerst nur auf dem eigenen Rechner | auf allen Rechnern mit der Netznachricht |
| Lehrer in der Kolonie | CvUnit.cpp | Liste des Spielers am Bildschirm | Liste des Besitzers |
| Kleinere Ladewerte | CvPlot.cpp, CvPlotSavegame.cpp, CvPlayerAISavegame.cpp | drei Werte nach dem Laden unbestimmt | fester Anfangswert |
| Ereignisse der KI | CvPlayer.cpp (initTriggeredData) | griff nach dem Ereignis auf schon gelöschten Speicher zu: zufällig viele Würfe je Rechner, auch Absturz möglich | Würfe vor dem Auslösen |
| Alter der KI-Entscheidung | CvUnitAISavegame.cpp (m_iLastAIChangeTurn) | Wert 0 wurde nach dem Laden zur aktuellen Runde | bleibt 0 |
| Staatsform „Recht auf Waffen“ | CvPlayer.cpp (changeProfessionCombatChange) | Einheiten in Afrika und Port Royal bekamen den Bonus erst nach dem Laden | sofort |
| Ereignisliste | CvPlayer.cpp (initTriggeredData) | verworfene Ereignisse blieben für immer in der Liste | werden gelöscht |
| Prüfsumme je Runde | CvGame.cpp, CvRandom.cpp/.h | Teile der Prüfsumme hoben sich auf, Abweichungen fielen spät auf | jede Abweichung fällt innerhalb weniger Sekunden auf |
| Flugschreiber | CasualSyncTrace.cpp/.h | – | beim ersten OOS schreibt jeder Rechner „Sync trace player N slice S.txt“ in den Mod-Ordner: die letzten 65 536 gemeinsamen Ereignisse |
| Zustandsprotokoll | CvDLLButtonPopup.cpp, CvSavegame.cpp | nur während eines OOS; ein Logname für alle | jederzeit mit Strg+Umschalt+N → „Generate OOS debug log“; Datei „GameStateDump player N.log“ je Spieler |
| Zweite Ware eines Berufs | CvInfos.cpp (getYieldsProduced, getYieldsConsumed) | Berufe mit nur einer Ware: die Frage nach der zweiten las zufälligen Speicher, auf jedem Rechner etwas anderes. Folge: andere Bürgerverteilung und Bauwahl (Automatik und KI), OOS meist erst Dutzende Runden später. Fehler aus BTP/WTP | Antwort „keine Ware“ |
| Kolonie aufgeben oder zerstören | CvPlayer.cpp (disband) | las Feld, Besitzer und Name aus der schon gelöschten Kolonie: Absturz oder OOS. Fehler aus BTP/WTP | Werte vor dem Löschen merken |
| Wegsuche | CvGame.cpp (update), CvSelectionGroup.cpp (continueMission), KmodPathFinder.cpp | Wegdaten, die nur die Anzeige eines Spielers gesucht hatte, konnten in den Spielzug geraten | werden vorher verworfen |
| Mehrere Prozessorkerne | ThreadOverview.h | MULTICORE an: Ergebnis hing von der Reihenfolge der Rechenfäden ab | aus |
| Unterschiedliche Spielsprache | CvPlayer.cpp (isCityNameValid), CvGame.cpp (isDestroyedCityName), CvUnit.cpp | Namen von Kolonien und Generälen wurden als übersetzter Text verglichen und gespeichert | Vergleich über den Textschlüssel |
| Steuererhöhung abgelehnt | CvPlayer.cpp (DIPLOEVENT_REFUSE_TAX_RATE) | traf den ersten Spieler mit diesem König | trifft den Spieler, der abgelehnt hat |
| Bürgertausch der KI | CvCityAI.cpp (AI_swapUnits) | konnte endlos laufen (Spiel hängt) | bricht ab und stellt die alte Verteilung her |
| Negativer Lagerbestand | CvCity.cpp (setYieldStored) | Meldungsfenster hielt die Partie für alle an | im Netzspiel kein Fenster, Bestand 0 |
| Einheiten ohne Feld, leere Einheitenart | CvUnit.cpp (canDefend, writeDesyncLog), CvPlayer.cpp (addRevolutionEuropeUnit) | Absturz möglich | abgefangen |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1450 | 1461 |

### Version 0.26

Anlass: Testpartie vom 18.12.2026. Stabiler, aber ein OOS; das Spiel war zu lang und zu verschachtelt.

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Gesundheit, Justiz, Kriminalität | CasualEconomy.cpp (isYieldDisabled, isProfessionDisabled, isBuildingDisabled, isExpertDisabled), CvCity.cpp, CvInfos.cpp | ab Größe 8 bzw. 12 wirksam | in jeder Partie aus: Werte immer 0, keine Wirkung auf Wachstum, Zufriedenheit und Gold; Arztpraxis, zwei Krankenhäuser, Brunnen, Friedhof, vier Gerichte und Gefängnis nicht baubar; Berufe Heiler und Richter sowie Arzt und Richter als Einheit weg. Alte Spielstände laden; dort arbeitende Heiler und Richter werden neu eingeteilt, stehende Gebäude wirken nicht mehr |
| Bauzeit | CIV4GameSpeedInfo.xml `iConstructPercent` | S 35, M 50, L 75 | S 25, M 35, L 55 |
| Automatik: Reihenfolge | CvCityAI.cpp (AI_casualChooseHammerBase, AI_casualIsTooEarly), CasualEconomy.cpp (Baulisten der Rollen) | Bäckerei stand früh auf der Liste; ohne Rolle entschied nur die alte KI-Bewertung | erst Hämmer (Zimmerei, Lagerhaus, Stadthalle, Sägewerk), dann Eisenwaren (Dorfschmiede), dann Dorfmarkt, dann Waren; in Bergstädten mit Silber kommt der Silberschmied vorher; Bäckerei erst ab Größe 8 und mit Sägewerk |
| Automatik: Werkstätten ohne Rohstoff | CvCityAI.cpp (AI_casualIsIdleWorkshop) | baute eine Werkstatt nach der anderen | nur, wenn der Rohstoff erzeugt oder importiert wird oder 50 Stück lagern; vor Sägewerk und Schmiede gar keine außer Silber |
| Automatik: Werkzeugmacher | CvCityAI.cpp (AI_casualToolMakers) | Schmiede blieb oft leer | ab 4 Einwohnern gräbt einer Erz und einer schmiedet, solange weniger als 60 Eisenwaren lagern; Experten und gesperrte Bürger bleiben, wo sie sind |
| Automatik: Experten tauschen | CvCityAI.cpp (AI_casualSwapExperts, AI_casualExchangeJobs) | ein Viehzüchter zimmerte, während der Zimmermeister Holz schlug | Experte und Nichtexperte tauschen den Platz, wenn der Experte dadurch in seinem Beruf arbeitet; gesperrte Bürger und Schüler bleiben, die Nahrung sinkt nicht unter null |
| Automatik: viel Holz | CvCityAI.cpp (AI_casualSmallColonyLumber) | Holzfäller arbeitete bei vollem Lager weiter | ab 100 Holz hilft er als Zimmermann (Experten ausgenommen) |
| Baukosten später Stufen | CIV4BuildingInfos.xml | bis 1300 Hämmer und 450 Eisenwaren | was über 150 Hämmer und 50 Eisenwaren hinausgeht, kostet nur noch die Hälfte (106 Werte) |
| Stadthalle und Sägewerk | CIV4BuildingInfos.xml | 20 und 50 Eisenwaren | keine: beide stehen vor der Schmiede |
| Grenzen | CvGame.cpp (getCultureLevelThreshold) | Kulturstufen 100, 300, 1000, 10000, 100000 (mal Tempo) | für Kolonialmächte Faktor 0,8: 80, 240, 800, 8000, 80000 (mal Tempo); Ureinwohner unverändert |
| Lernen durch Arbeit | CvCity.cpp (casualReturnToWork) | der neue Experte stand danach vor der Stadt | bleibt an seinem Arbeitsplatz (nur menschliche Spieler) |
| Wachstum | CvCity.cpp (doGrowth) | der neue Kolonist stand vor der Stadt | zieht ein, wenn mindestens ein Bürger automatisch arbeitet und die Kolonie mindestens 2 Nahrung Überschuss hat |
| Lagebild: Erste Schritte | CasualDashboard.py, CIV4GameText_Casual_Lagebild.xml | „Fischer oder Bauer kaufen“, „Lagerhaus bauen“ | „Zimmermeister und Holzfäller kaufen“ (Schritt 5), „Sägewerk und Dorfschmiede bauen“ (Schritt 6); Bauvorschläge in derselben Reihenfolge wie die Automatik |
| Automatik: College und Universität | CasualEconomy.cpp (isUniversityCity) | nie (Rollen) oder in jeder Kolonie (ohne Rolle) | in einer Kolonie je Spieler: der am weitesten fortgeschrittenen |
| Automatischer Späher | CvUnitAI.cpp (AI_casualVisitVillage) | erkundete Felder, Dörfer nur zufällig am Weg | geht zum nächsten bekannten Dorf ohne Häuptlingsgespräch, spricht, geht weiter; danach Erkundung |
| Eigenschaften und Gründerväter | CIV4TraitInfos.xml, CIV4FatherInfos.xml | Boni auf Gesundheit und Justiz | Genügsam: Nahrung +1 statt Gesundheit +2; Kultiviert: Justiz +2 und +25 % entfallen; Landwirtschaftlich: kein Brunnen; Rush und Monardes: Bildung +25 %; Kissam: zwei Staatsmänner, Glocken +1/+2/+3 in Stadthalle, Rathaus und Regierungspalast; Rush: Staatsmann statt Arzt |
| Ereignisse | CIV4EventInfos.xml, CvRandomEventInterface.py, XML_AUTO_UTF8_EventInfo.xml | fünf Ereignisse schenkten Arzt oder Richter, zwei kosteten Gesundheit, eines brauchte einen Richter | Staatsmann, Prediger oder Bauer; kranke Einwanderer kosten 40 (vorher 10), kranke Ureinwohner 20 Nahrung; „Freiheit oder Tod“ braucht einen Staatsmann |
| Erfolge | CIV4AchieveInfos.xml | fünf Erfolge für Arzt, Arztpraxis, Richter, Justiz | `bActive` 0 |
| Anzeigen | CvMainInterface.py, CvDomesticAdvisor.py, HappinessAdvisor.py, CvPediaScreen.py, CvGameTextMgr.cpp, Texte | Spalten, Zeilen und Colopädie-Einträge zu Gesundheit, Justiz, Kriminalität | entfernt |
| Fehlende deutsche Texte | CIV4GameText_WTP_utf8.xml, CIV4GameText_Colonization_utf8.xml, XML_AUTO_UTF8_MissionInfo.xml | drei Meldungen englisch (Späher fertig, fester Steuersatz, Landstraße bauen) | deutsch |
| OOS: Schatz im Dorf | CvPlayer.cpp (doGoody) | Schatz erkannt über die Einstellung `TREASURE_UNITCLASS`, die nur in einer Datei des Grundspiels stand | erkannt an der Einheit selbst |
| OOS: Grunddaten | 17 Dateien aus dem Grundspiel nach `Assets/XML` (GlobalDefines.xml, Kalender, Haltung, Klima, Spieloptionen und andere), ButThePeople.ini `NoCustomAssets` 0 | kamen von jedem Rechner selbst | liegen der Mod bei; `NoCustomAssets` 1 (die Datei liegt jetzt im Repo und im Paket, vorher legte das Spiel sie auf jedem Rechner selbst an) und zählt in `Casual-Pruefsumme` mit |
| OOS: Zwischenspeicher | CvXMLLoadUtilitySet.cpp | XML-Daten konnten aus einem alten Zwischenspeicher kommen | werden immer frisch gelesen |
| OOS: Prüfzahl | CasualEconomy.cpp (dataFingerprint), CvGame.cpp | unterschiedliche Einstellungen fielen erst auf, wenn sie wirkten | Teil der Prüfsumme: fällt in Runde 1 auf |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1461 | 1480 |

### Version 0.27

Anlass: Rückmeldung nach der Testpartie vom 18.12.2026. Durch die schnelleren Grenzen gibt es viel mehr Felder, die Wege zu den Ureinwohnern sind zu weit, Pioniere zu langsam. Alle Werte gelten nur für die Kolonialmächte (Spieler, KI-Kolonien und ihre Könige, `CasualEconomy::isFastPlayer`); Ureinwohner und Wildtiere bleiben unverändert.

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Bewegung an Land | CvPlot.cpp (movementCost, neu movementCostRaw), CasualEconomy.cpp (movementPercent) | ein Feld kostet die vollen Bewegungspunkte des Geländes | 60 %: Kolonisten, Schuldknechte, Siedler, Schätze, Wagen, Missionare, Späher, Pioniere und Soldaten kommen etwa 1,7-mal so weit (Kolonist auf Ebene: 5 Felder in 3 Runden statt 3) |
| Bewegung auf See | wie oben | volle Kosten | 80 %: Schiffe kommen an der Küste etwa 1,25-mal so weit; die Überfahrt nach Europa bleibt, wie sie ist |
| Ein- und Aussteigen | CvPlot.cpp (movementCost) | Aussteigen und Einsteigen kosten alle Bewegungspunkte | unverändert (ohne Rabatt) |
| Wegsuche | KmodPathFinder.cpp (SetSettings) | Schätzwert je Feld für volle Kosten | mit demselben Faktor gesenkt, damit die Wegsuche weiter den kürzesten Weg findet |
| Bauzeit der Pioniere | CvUnit.cpp (workRate) | Arbeitsleistung 100 je Runde | 100/60, aufgerundet: Farm 3 statt 5 Runden, Farm im Wald 5 statt 8, Straße auf Hügeln 2 statt 3 |
| Goldkosten von Verbesserungen | CvPlayer.cpp (getBuildCost) | 20 bis 40 Gold (Sonderbauten 100 bis 500) | die Hälfte |
| Lernen bei Ureinwohnern | CvUnit.cpp (getLearnTime) | 6 bis 8 Runden mal Tempo | mal 0,8, gerundet, mindestens 1 |
| Lernen durch Arbeit | CvCity.cpp (doLbD) | Vorlauf 20 Runden mal Tempo, Grundchance 30 von 1000 je Runde | Vorlauf mal 0,8, Chancen mal 1,25 (nur positive Werte); im Mittel rund ein Fünftel schneller Experte |
| Wachstum | CvPlayer.cpp (getGrowthThreshold) | 200 Nahrung mal Tempo (Casual M: 100) | mal 0,7 (Casual M: 70) |
| Rebellen | CvCity.cpp (doRebelSentiment), CvTeam.cpp (getCasualTurnsToRebels) | 50 % Rebellen bei 2 Glocken je Einwohner | Glocken zählen 1,2-fach: 1,67 Glocken je Einwohner |
| Missionen | CvPlayer.cpp (missionaryThreshold) | 2000 Punkte mal Tempo je Bekehrtem (Missionar: 40 Runden) | die Hälfte (20 Runden, mit Experte 10) |
| Kaufpreise | CvPlayer.cpp (getEuropeUnitBuyPrice, getAfricaUnitBuyPrice, getPortRoyalUnitBuyPrice) | Preis steigt mit jedem Kauf im ganzen Team | Anstieg geteilt durch die Zahl der Spieler im Team; zu viert steigt der Preis so schnell wie allein |
| Einfache Wirtschaft in der Stadtansicht | CyEnumsInterface.cpp | Python kannte die Option nicht, die Stadtansicht zeigte die abgeschalteten Waren trotzdem | Option für Python sichtbar |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1480 | 1490 |

### Version 0.28

Anlass: Rückmeldung zur Testpartie vom 21.12.2026: Silber ließ sich nirgends abbauen, die Streifen der Karte waren zu breit. Die Werte bei Gelände und Ressourcen wirken auch in laufenden Partien; Platzierung und Karte nur auf neuen Karten. Keine Einträge in den XML-Dateien hinzugefügt oder verschoben, Spielstände bleiben ladbar.

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Silber aus Bergen | CIV4YieldInfos.xml (YIELD_GOLD iPeakChange) | 0: Berge gaben kein Silber, Silber nur auf Vorkommen und Erzgestein | 1: jeder Berg gibt dem Schürfer (Silber) 1 Silber (am Fluss 2), dem Erfahrenen Schürfer 3 mehr |
| Wald und andere Geländemerkmale | CIV4FeatureInfos.xml (YieldChanges YIELD_GOLD) | -1 Silber (Salzpfanne -2): Erzgestein im Wald gab 0, der Beruf wurde gar nicht angeboten | 0 |
| Häufigkeit der Vorkommen | CIV4BonusInfos.xml (iConstAppearance), economy_apply.py | Silbervorkommen 10, Erzgestein 10 (etwa 1 % der geeigneten Felder) | 25 und 20 (gesetzt werden etwa 2,2- und 1,6-mal so viele) |
| Computergegner bauen Minen auf Silber | CvPlot.cpp (canHaveImprovement) | Mine passte nur, wenn sie selbst den Ertrag der Ressource erhöht (bei Silber nur über den Bonus): die KI baute nie eine Mine auf ein Silbervorkommen | zählt auch der Mehrertrag der Verbesserung auf dieser Ressource |
| Karte Faire Streifen: Silber | PrivateMaps/Casual_Faire_Streifen.py (buildTemplate, tidySites, ensureSilver) | Silber irgendwo im Streifen, oft weit weg | ein Hügel mit Silbervorkommen zwei Felder landeinwärts vom Hauptstadtplatz, in jedem Streifen gleich |
| Karte Faire Streifen: Größe | wie oben (BAND_SIZES, NUM_SITES, Platzierung der Stämme) | 3 Küstenplätze; 18/20/24 Reihen, Kolonistenland 7/9/11, Ureinwohnerland 8/10/12 | 2 Küstenplätze; 14/15/17 Reihen, Kolonistenland 6/6/7, Ureinwohnerland 12/13/16, Stämme nebeneinander; erstes Dorf weiter 6 Felder vom Platz |
| Texte | Zivilopädie Silber und Silbervorkommen; Gold (Ertrag) heißt weiter Silber | | beschreiben Berge, Vorkommen, Mine, Wald |
| Textfehler | XML_AUTO_UTF8_YieldInfo.xml, XML_AUTO_UTF8_ImprovementInfo.xml | „Hetzprediger“; Evangelist verlinkt auf den Jesuitenmissionar | „Mitreißender Prediger“; Link auf den Evangelisten |
| Zivilopädie | CvPediaScreen.py | 14 gestrichene Schiffe (Küstenschiffe, Fluyt, Karacke, ... Fischer- und Walfangboot) standen noch drin | ausgeblendet |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1490 | 1491 |

### Version 0.29

Anlass: Rückmeldung zur Partie vom 21.12.2026 auf der neuen Karte: keine grauen Felder für Stadt 2 und 3, Dörfer im Weg, schwacher Startplatz, wilde Tiere trotz Option, Galeone nimmt keine Personen, Gründervater-Schiffe nicht gefunden. Kartenänderungen wirken nur auf neuen Karten; Galeone, Tierhöhlen und Meldung auch in laufenden Partien. Keine Einträge im Spielstand.

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Siedlungsplan auf Faire Streifen | PrivateMaps/Casual_Faire_Streifen.py (computeStarts) | Schiffe starteten in der Reihe des Hauptstadtplatzes, mit zwei Plätzen dem unteren: die Streifengrenze der DLL (`casualInOwnStripe`, nächster Start) lief durchs Land des Nachbarn (32 bis 80 Landfelder je Karte falsch zugeteilt), die Nachbarn belegten sich die Plätze gegenseitig, oft kein graues Feld | Start 3 Felder vor der Küste des Hauptstadtplatzes, in der Reihe, die ihm am nächsten liegt und deren Grenze noch in die Meerenge fällt (Zeile < Band/2 + Meerenge; 2 bis 3 Reihen zur Mitte hin): 0 Felder falsch |
| Dörfer am Kolonistenland | wie oben (getNativeVillagePlots, NATIVE_GAP) | Dörfer bis direkt an den Rand des Kolonistenlands: Dorfgebiet und Stadtabstand nahmen den Platz der zweiten Kolonie | normale Dörfer mindestens 2 Spalten weiter westlich, die Stammeszentren entsprechend (das erste Dorf bleibt 6 Felder vor dem Hauptstadtplatz); Sicherheitsrand schon ab 6 statt 12 sicheren Feldern je Stamm. Mit 1 Stamm je Streifen: Dörfer je Streifen klein 4,9, mittel 5,8, groß 8,8 (vorher 4,9 / 5,4 / 7,2); mit 2 Stämmen sind die Streifen jetzt in allen Größen gleich (vorher Klein und Mittel oft nicht). Mit 3 Stämmen je Streifen bleiben die Dörfer wie vorher ungleich |
| Startausstattung | wie oben (ensureStartKit, feedSites) | 2 Meeresnahrung (auch Krabbe/Garnele), Landnahrung, 5 Waldfelder; sonst Zufall | im Radius des Hauptstadtplatzes immer 2 Fische, Landnahrung, Bauholz, Eisen am Hügel (sonst Erzgestein), Hirsch (sonst Dickhornschaf) für Pelze und genau eins von Tabak und Zuckerrohr (meist Tabak, Zuckerrohr nur auf Savanne); passt das Gelände nicht, wird ein Feld im äußeren Ring Grasland bzw. Wald, in allen Streifen gleich |
| Wilde Tiere | CvPlot.cpp (doTurn), CvMapGenerator.cpp (addGoodies) | Tierhöhlen (IMPROVEMENT_GOODY_HUT7) setzten jede Runde Tiere davor, auch mit „Keine wilden Tiere an Land“ | mit der Option keine Tierhöhlen auf neuen Karten; vorhandene verschwinden in der nächsten Runde, ohne Tiere zu erzeugen; schon erschienene Tiere bleiben |
| Galeone | CvUnit.cpp (canLoadUnit), CvGameTextMgr.cpp, Text TXT_KEY_UNIT_IS_TREASURE_SHIP | als Schatzschiff nur Güter und Schätze | lädt auch Personen und alle anderen Einheiten; bleibt das einzige Schiff für Schätze |
| Gründervater-Einheiten | CvPlayer.cpp (processFatherOnce), CIV4GameText_Casual_Dynamics.xml | Schiffe erschienen ohne Hinweis, Galeone und Sklavenbark (kein Flachwasser) oft auf See vor der Küste oder in Europa | Meldung je Schiff an menschliche Spieler: „ist hier“ mit Pfeil auf das Feld bzw. „wartet im Hafen in Europa“ (im Unabhängigkeitskrieg: Port Royal) |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1491 | 1492 |

### Version 0.30

Anlass: Rückmeldung zur Partie vom 21.12.2026: Schiffe sollen alles laden, Fehlermeldung im Europa-Bildschirm mit zwei Schätzen, Heimatstadt fehlt als Ziel, Ausbildung zu langsam für die kurze Partie.

| Änderung | Datei | Alter Wert | Neuer Wert |
| --- | --- | --- | --- |
| Schiffe laden alles | CvUnit.cpp (canLoadUnit, specialCargo, getUpgradeCity) | Sklavenbarke nur Waren und Sklaven, Kriegsschiffe nur Waren und Truppen, Kaperschiff, Piratenschiff und Schmugglerschiff nur Waren | jedes Schiff menschlicher Spieler lädt jede Landeinheit, für die Frachtplätze frei sind (Person 1, Wagen 3 bis 6); Ausnahme Schätze. Computergegner wie bisher; Walfang- und Fischerboote nur Waren |
| Freibeuter (Einheit) | CvUnit.cpp (canLoadUnit) | nur auf Schiffe ohne Flagge | unverändert, verhindert einen Trick bei Seeangriffen |
| Beute | CvUnit.cpp (specialCargo) | Kaper- und Piratenschiffe erbeuteten nur Waren | mit freiem Frachtplatz auch Einheiten (nur menschliche Spieler) |
| Schätze | CvUnit.cpp (canLoadUnit) | nur auf Schiffen mit 6 Plätzen (Galeone; mit Laderaum-Bonus auch andere) | für menschliche Spieler nur noch die Galeone, 3 Plätze je Schatz |
| Mörser | CIV4UnitInfos.xml (UNIT_MORTAR, iBerthSize) | brauchte 2 freie Plätze, belegte aber nur 1 | 1 |
| Verkaufsknopf mit Schätzen | CvEuropeScreen.py (getSellAllEstimate) | Fehler „unidentifiable C++ exception“: für einen Schatz wurde der Preis einer Ware gesucht | der Schatz zählt mit seinem Goldwert |
| Heimatstadt als Ziel | CasualSail.py (neu), CvEuropeScreen.py, CvAfricaScreen.py, CvPortRoyalScreen.py, CvEventManager.py | waren im Hafen nicht genug Ankerplätze für das Schiff frei, fehlte die Stadt in der Liste (nur „Neue Welt“) | die Stadt steht auch bei vollem Hafen da, mit Hinweis; jedes Schiff fährt erst vor die Stadt und läuft ein, wenn bei der Ankunft Platz ist (sonst bleibt es davor stehen und wartet auf Befehle). Start auf der Seite mit dem kürzesten Seeweg |
| Ausbildung | GlobalDefinesAlt.xml (EDUCATION_THRESHOLD) | 60; Casual M: Schule 10, College 8, Universität 5, Große Universität 4 Runden | 36; 6, 5, 3 und 3 Runden (ohne Boni) |
| Texte | XML_AUTO_UTF8_UnitInfo.xml, XML_AUTO_UTF8_ConceptInfo.xml, Hinweise, CvGameTextMgr.cpp | „nur Waren“, „nur Waren und Sklaven“ usw. | an die neuen Regeln angepasst |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1492 | 1493 |

### Version 0.40 (Build 1500): weniger Einheiten

Anlass: Rückmeldung zur Partie vom 21.12.2026 und der abgestimmte Plan „höchstens zwei Einheiten je Art“. Viele Personen und Soldaten unterschieden sich nur in kleinen Zahlen. **Neue Partie nötig:** Spielstände aus 0.30 und älter enthalten entfernte Einheiten.

| Änderung | Datei | Alter Wert | Neuer Wert |
| --- | --- | --- | --- |
| Sklaven | units_apply.py (alle XML-Dateien der Spieldaten) | Versklavter Afrikaner, Versklavter Ureinwohner | eine Einheit „Sklave“; freigelassen wird er Freier Kolonist |
| Einfache Leute | wie oben | Freigelassener, gescheiterter Missionar, gescheiterter Händler, Vorbereiteter Siedler; Mestize, Mulatte; Kriegsgefangener | Freier Kolonist; Schuldknecht; Sträfling |
| Missionare | wie oben, CvPlayer.cpp | 7 Einheiten (Missionare nach Konfession, Prediger, Priester, Bischof) | eine Einheit „Erfahrener Missionar“: Mission +100 %, Kreuze +100 % |
| Staatsleute, Händler, Späher, Zimmerleute | wie oben | Adliger, Gouverneur, Auswanderer (Emigrant); zweiter Händler; Explorador; Exzentrischer Architekt | Staatsmann; Erfahrener Händler; Späher; Zimmermeister |
| Soldaten | wie oben, CvPlayer.cpp, CvUnit.cpp, CvCity.cpp | 18 Einheiten | Erfahrener Infanterist, Erfahrener Dragoner, Erfahrener Artillerist |
| Soldatenberufe | CIV4ProfessionInfos.xml, CIV4CivEffectsInfos.xml | Stadtwache, Kolonialmiliz, Linieninfanterie, Dragoner, Schwere Kavallerie, leichte und schwere Artillerie | Infanterist, Dragoner, Artillerist |
| Aufständische | CIV4UnitClassInfos.xml (DefaultUnit) | Revoltierender Sklave, Revoltierender Versklavter Ureinwohner, Revoltierender Kriegsgefangener, Kleinkrimineller | Revoltierender Sklave, Kleinkrimineller |
| Truppen des Königs | wie oben | Hellebardenträger, leichte Infanterie, Linieninfanterie, Dragoner, Kavallerie, Artillerie | Königliche Infanterie, Königlicher Dragoner, Königliche Artillerie |
| Anführer | CvUnit.cpp, GlobalDefinesAlt.xml (LIEUTENANT_…, CAPTAIN_CHANCE_PER_…) | zusätzlich Tapferer Leutnant und Fähiger Kapitän, 10 % je Kampf | nur Großer General und Großer Admiral |
| Status „Privilegiert“ | CIV4UnitInfos.xml | eigener Status ohne Wirkung | „Frei“ |
| Miliz bei Bedrohung | CvPlayer.cpp (checkForMilitiaOrUnrest) | eigene Einheit Miliz | Freier Kolonist, als Infanterist ausgerüstet; die Schusswaffen kommen aus dem Lager der Kolonie, soweit vorhanden |
| Eingreifen fremder Mächte im Indianerkrieg | CvPlayer.cpp (DIPLOEVENT_COLONIAL_INTERVENTION_NATIVE_WAR) | Ureinwohner bekamen Söldner und Waldläufer | bewaffnete Krieger des eigenen Stamms |
| Gründerväter, Eigenschaften, Ereignisse, Ruinen, Erfolge, Startausrüstung | CIV4FatherInfos.xml, CIV4TraitInfos.xml, CIV4EventInfos.xml, CIV4EventTriggerInfos.xml, CIV4GoodyInfo.xml, CIV4AchieveInfos.xml, CIV4CivilizationInfos.xml | nannten entfernte Einheiten | nennen die Einheit, die sie ersetzt; gleichbedeutende Auswahlen in Ereignissen entfallen |
| Kampfbonus für Erfahrene Infanteristen | CIV4TraitInfos.xml (iCombatModifier), XML_AUTO_UTF8_FatherInfo.xml | nach dem Zusammenlegen +10 % je Gründervater (Powhatan, Revere, Valdivia, Steuben, Lincoln, Blackbeard, Velázquez, von der Groeben), zusammen +80 % | +5 % je Gründervater, zusammen höchstens +40 % |
| Doppelte Zeilen bei Gründervätern | CIV4FatherInfos.xml | Astor, Bakewell, Penn, Gates, De La Warr und Krusenstern: zwei Zeilen „1 Einheit“, das Spiel las nur eine | 2 Einheiten wie im Text |
| Siedlungsgründer | CIV4ProfessionInfos.xml (PROFESSION_SETTLER, iMovesChange) | normale Bewegung | +1 Bewegung |
| Schätze | CIV4UnitInfos.xml (UNIT_TREASURE, iBerthSize) | 3 Plätze, 2 Schätze je Galeone | 2 Plätze, 3 Schätze je Galeone |
| Landstraße bis zum Ziel | CIV4InterfaceModeInfos.xml, CvSelectionGroup.cpp (groupRouteTo, isRouteGoldMissing) | Knopf ausgeblendet; ohne Gold lief der Pionier weiter und ließ Lücken, das Zielfeld selbst blieb ohne Straße | Knopf wieder da (`Strg`+`Shift`+`R`): der Pionier baut bis zum gewählten Feld durch; fehlt Gold, hält er an und meldet es |
| Preise | CIV4UnitInfos.xml | – | Missionar in Europa 2000 (+200); Port Royal: Infanterist 1200 (+300), Sklave 150, Schuldknecht 300 (auch Afrika) |
| Angebote (Bischof, Waldläufer, Mörser, Kontinentalgarde) | CvPlayer.cpp (checkForBishop, checkForRangers, checkForMortar, checkForContinentalGuard) | Obergrenze nach Zahl der jeweiligen Sondereinheit | bringen Missionar, Infanteristen und Artilleristen; Obergrenze nach Zahl der Kolonien |
| Preise der Angebote | GlobalDefinesAlt.xml | Kontinentalgarde, Mörser, Adliger, Bischof 3000; Waldläufer 1800 | Infanteristen 1500, Artillerist 2200, Staatsmann und Missionar 2000 |
| Preise in Ereignissen | CIV4EventInfos.xml, CIV4EventTriggerInfos.xml | Architekt 5000, Gouverneur 4000, Waldläufer und Miliz 400 bis 500 | Zimmermeister 1500, Staatsmann 2000, Infanterist 800; „Erfahrene Händler treffen sich“ und der zweite Sklavenverkauf sind abgeschaltet (brachten nichts mehr) |
| Computergegner kaufen Verteidiger | CvPlayerAI.cpp (AI_updateNextBuyUnit) | Stadtwache und leichte Artillerie | Erfahrene Infanteristen und Dragoner |
| Absturz bei Einwanderern | CvPlayer.cpp (getRandomForeignImmigrantClassTypeID) | Prüfung auf NULL statt NO_UNIT | richtig geprüft |
| Zivilopädie | CvPediaScreen.py | – | entfernte Einheiten und Berufe ausgeblendet |
| Texte | Assets/XML/Text | – | Deutsch und Englisch an die neuen Einheiten angepasst |
| Prüfung | casual-tools/units_check.py (neu) | – | meldet jede Stelle, die noch auf eine entfernte Einheit zeigt |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1493 | 1500 |
| Updater | Casual-Update.ps1 | neueste Version nach Nummer: 0.30 galt als neuer als 0.4 | nach Veröffentlichungsdatum. Zuerst als 0.4 veröffentlicht, wegen der Nummer durch 0.40 ersetzt (gleicher Spielstand) |

### Version 0.41 (Build 1510): S, M und L gleich, vier faire Karten

Casual M ist der Maßstab und unverändert, bis auf die genannten Fehlerbehebungen. „Skaliert“ heißt: Wert × 35/50 auf Casual S und × 75/50 auf Casual L.

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Wachstum auf Casual S | CIV4GameSpeedInfo.xml | iGrowthPercent 50 | 35 |
| Startgold | CvPlayer.cpp, CasualEconomy::scaleToSpeed (neu) | überall 2000 | S 1400, M 2000, L 3000 |
| Lernen durch Arbeit | CvCity.cpp (doLbD) | Grundchance je Runde überall gleich | S × 100/70, L × 100/150: gleicher Anteil der Partie |
| Kronaufträge | CasualDynamics.cpp | Mindest- und Höchstmenge, Gold fest | skaliert |
| Meilensteine | CasualDynamics.cpp, Texte | Gold und Werkzeuge fest | skaliert, der Text nennt die Zahl des Spieltempos |
| Lagebild | CasualDashboard.py (speedTurns) | feste Runden für Hinweise und Checkliste, „Wachstum langsam“ ab 25 Runden | skaliert |
| Fahrt nach Europa | CvPlayer.cpp, Europa-, Afrika-, Port-Royal-Bildschirm | konnte auf Casual S auf 0 Runden fallen | mindestens 1 Runde vor den Boni; nur Cabral macht daraus eine Sofortfahrt |
| Aufstand durch Ereignis | CvCity.cpp | 2 Runden wurden auf Casual S zu 0 | mindestens 1 Runde |
| Gründerväter auf den fairen Karten | CvTeam.cpp | Kosten nach Kartengröße | immer wie Größe Klein (120 %), weil die Größe dort nur die Spielerzahl angibt |
| Plätze voreinstellen | CvInitCore.cpp/.h, CvInfos.cpp | von Hand | auf Karten „Casual_…“: 2, 3 oder 4 Kolonialmächte, je zwei Stämme als KI, Rest geschlossen. Neu belegt wird nur, wenn Karte oder Größe wechselt; beim Wechsel auf eine andere Karte kommen die alten Plätze zurück |
| Gemeinsames Team | CvInitCore.cpp | jeder in eigener Fraktion | alle Menschen in Fraktion 1, auch wer später beitritt; danach frei wählbar |
| Hinweisfenster | CvDLLButtonPopup.cpp | „keine KI-Kolonialmächte“ bei jeder Koop-Partie | auf den fairen Karten unterdrückt |
| Gemeinsames Kartenmodul | Assets/Python/CasualMapCore.py (neu) | Code im Streifen-Skript | alle vier Karten; Prüfung auf Gleichheit und auf Wege per Schiff in PythonDbg.log („Casual map …“) |
| Faire Streifen | PrivateMaps/Casual_Faire_Streifen.py | Optionen Streifengröße und Kolonialmächte | entfallen; immer 15 Reihen je Nation, höchstens 4 Nationen |
| Kleeblatt, Vier Inseln | Casual_Kleeblatt.py, Casual_Inseln.py (neu) | – | 62 × 44 Felder, vier gespiegelte Stücke, Europa im Westen und Osten |
| Flussland | Casual_Flussland.py (neu) | – | 37 × 15 Felder je Nation, drei Plätze, Kanäle 1 Feld breit |
| Dorfplätze | CvPlayerAI.cpp (AI_createNativeCities) | bei gleich guten Feldern gewinnt das erste der Karte | auf den fairen Karten die Reihenfolge der Vorlage, sonst stünden Dörfer auf gespiegelten Stücken verschieden |
| Absturz in der Einheitenschleife | CvPlayerAI.cpp (AI_unitUpdate) | las die nächste Gruppe auch, wenn sie gerade aufgelöst worden war (Absturz, mögliches OOS) | sucht sie über ihre Nummer neu |
| Build | CasualVersion.h | CASUAL_DLL_BUILD 1500 | 1510 |
| Rechenzeit der Wegsuche | CvInitCore.cpp (getWBMapScript) | bei jeder Frage „ist dieser Spieler spielbar?“ ein neuer Text und ein Aufruf der EXE, im Profil rund 70 % der Zeit einer späten Runde | Kartennamen ohne Punkt sind kein Szenario, Antwort ohne Text; Ergebnis gleich |

### Version 0.42 (Build 1520): vier neue Karten, zwei Varianten

An den Spielregeln und an der DLL ändert sich nichts; nur die Buildnummer steigt, damit gemischte Versionen in Runde 1 auffallen.

| Punkt | Datei | Alt | Neu |
| --- | --- | --- | --- |
| Vier neue Karten | PrivateMaps/Casual_Gebirge.py, Casual_Karibik.py, Casual_Landenge.py, Casual_Binnenmeer.py (neu), Assets/Python/CasualMapCore.py | vier faire Karten | acht; gleiche Regeln für Größe, Plätze, Startausstattung und Stämme |
| Kartenoption „Variante“ | CasualMapCore.py (getNumCustomMapOptions …) | – | Fair (Voreinstellung) oder Zufall, auf allen acht Karten |
| Variante Zufall | CasualMapCore.py (buildRandomPieces, matchRivers, dressRandomPieces, layRandomBonuses, balanceFood, layRandomGoodies) | – | eigenes Land je Nation; je Zone gleich viele Hügel, Berge, Wälder und Ressourcen, je Nation gleich viele Flusskanten und Gerüchte, gleiche Nahrung an den Plätzen; je Nation eine andere Leitware. Vergleich im Log („parts: …“) |
| Dörfer in der Variante Zufall | CasualMapCore.py (villageSpots, openVillageSpots, villageSite, getNativeVillagePlots) | – | Dorfplätze um die Stammeszentren sind in jedem Stück Land gleich gut; erlaubt ist ein Platz nur, wenn ihn das Spiel bei allen Nationen gleich bewertet |
| Flussenden | CasualMapCore.py (removeDeadRivers) | Flüsse konnten an der Naht zweier Stücke auf trockenem Land enden | solche Flusskanten fallen weg: auf den vier neuen Karten und überall bei Zufall; Fair auf den alten Karten bleibt wie in 0.41 |
| Europa im Westen | CasualMapCore.py (europeAt) | nur EUROPE_EAST | auf der Landenge zusätzlich EUROPE_WEST (Fahrt doppelt so lange) |
| Erz am Hauptstadtplatz | CasualMapCore.py (ensureStartKit) | fehlte auf seltenen Karten (Kleeblatt), wenn ein zweites Silbervorkommen den einzigen freien Hügel belegte | das zweite Silber weicht dem Erz |
| Texte | CIV4GameText_Colonization_utf8.xml | – | vier Kartenbeschreibungen, „Variante“, „Fair“, „Zufall“ (Deutsch, Englisch; andere Sprachen Englisch) |
| Buildnummer | CasualVersion.h | 1510 | 1520 |
