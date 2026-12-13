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
