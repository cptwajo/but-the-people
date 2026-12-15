# Version 1.0 – Umsetzungsplan

> **Für Agenten:** Aufgabe für Aufgabe abarbeiten (superpowers:subagent-driven-development). Schritte mit `- [ ]`.

**Ziel:** Gewinnmodell, neue Stadtplätze, Neulings-Führung (0.11, Test Mi 16.12.) und Stadt-/Pionier-/Transport-Automatik mit „Plan bestätigen“ (0.12, Test Fr 18.12.).

**Architektur:** Ein neues, reines Rechenmodul `CasualEconomy` in der DLL liefert Warenwerte, Feldwerte, Platzwerte und Rollen. Siedlungsplan (Anzeige), Lagebild (Python) und die vorhandenen Automatik-Funktionen der DLL lesen daraus. Rollen einer Stadt werden als vier neue Schwerpunkt-Typen über den vorhandenen Auftrag `TASK_SET_EMPHASIZE` gesetzt.

**Technik:** C++ (VC++ 2003-Dialekt, kein C++11), Python 2.4 (kein `with`, kein `x if c else y`, keine f-Strings), Civ4-XML.

**Entwurf:** `docs/casual/ENTWURF-1.0.md` (maßgeblich; bei Widerspruch gilt der Entwurf).

## Globale Vorgaben

- Nur Zweig `casual`. Kein Force-Push, nichts an `master`, keine Merges.
- Spiellogik nur mit `GC.getGameINLINE().getSorenRandNum`; neue Regeln ohne Zufall. Keine neuen Netzwerknachrichten; Python sendet nur `CyMessageControl().sendDoTask`.
- Jeder neue Zweig in vorhandener KI-Logik steht hinter `isHuman()` (bzw. Besitzer ist Mensch) **und**, wo der Entwurf es sagt, hinter „Stadt hat Rolle“. Computergegner, Ureinwohner, König unverändert.
- Siedlungsplan ist Anzeige: schreibt nie Spielzustand.
- 90-%-Grundsatz (Entwurf 5.7): Bedarf gilt bei 90 % als gedeckt; Nahrung immer 100 %.
- Mindestwald: 5 Felder, Waldstadt 9. Waldfeld = Feld im Stadtradius mit Holz-Naturertrag ≥ 3.
- XML wohlgeformt, Kodierung, Tabs und Zeilenenden der Datei beibehalten. Texte immer Englisch und Deutsch (übrige Sprachen = Englisch).
- Code-Kommentare Englisch, mit `// Casual:` markiert. Doku Deutsch.
- Agenten committen und pushen **nicht** und bauen die DLL nur, wenn ihre Aufgabe es sagt (ein Bau zur Zeit). Jede Aufgabe meldet am Ende: geänderte Dateien, je Datei alt → neu in einem Satz (für CHANGELOG), offene Punkte.
- Werkzeuge: Python 3 `/c/Users/joerg/AppData/Local/Programs/Python/Python312/python.exe` mit `PYTHONUTF8=1`; `Project Files/casual-tools/xmlcheck.py Assets/XML`; `economy_apply.py .` (muss nach Änderungen dieselbe Ausgabe liefern, d. h. dauerhafte XML-Änderungen an Dateien, die es schreibt, gehören **in** das Skript); DLL-Bau: in `Project Files`: `export PATH="/c/Strawberry/perl/bin:/c/Strawberry/c/bin:$PATH" NONINTERACTIVE=1 NO_FASTDEP=1 && perl compile.pl` (≈ 7 min, Erfolg = letzte Zeile „Copying CvGameCoreDLL.dll“).

## Prüf-Schwerpunkte (was der Entwurf nicht ausdrücklich testet)

1. Karte ohne geeigneten Platz für eine Rolle (winzige Insel, nur Tundra): Plan zeigt weniger Plätze, kein Absturz, keine Endlosschleife.
2. Spieler ohne Stadt / Stadt ohne Küste / Stadt Größe 1: alle Funktionen liefern definierte Werte.
3. Alte Spielstände ohne Rollen-Schwerpunkt: Städte verhalten sich wie 0.10. *Nachtrag 15.12.2026:* Ausnahme seit 0.19: menschliche Kolonien ohne Rolle unter 4 Einwohnern (seit 0.21 in jeder Größe) bekommen die Schritte für Nahrung und Holz (`AI_casualBasicNeedsFollowUp`, seit 0.20 `AI_casualSmallColonyLumber`).
4. Zwei Rollen-Schalter gleichzeitig gesetzt (Klick im Kolonie-Bildschirm): niedrigster Rollenindex gilt.
5. Stadt verliert ihr letztes Nahrungsfeld (Feind, fremde Stadt): Bürger-Nachlauf endet (begrenzte Schleife).

---

*Stand 0.22:* Die Haken der Aufgaben 1–8 sind gegen den Code geprüft. Spätere Versionen haben einzelne Zahlen geändert (z. B. Staatsmann ab 4 statt 6 Einwohnern, Artillerie in der Bauliste); es gilt der Code.

## Aufgabe 1 (0.11): Aufräumen und Rollen-Schwerpunkte

**Dateien:** `Project Files/casual-tools/economy_apply.py`, `Assets/XML/CivEffects/CIV4CivEffectsInfos.xml` (über das Skript), `Assets/XML/GameInfo/CIV4EmphasizeInfo.xml`, neu `Assets/XML/Text/CIV4GameText_Casual_Roles.xml`, `Project Files/DLLSources/CvCity.cpp`, ggf. `Assets/Python/Screens/CvMainInterface.py` bzw. die Stelle, die die Schwerpunkt-Tabelle im Kolonie-Bildschirm füllt.

**Liefert:** Schwerpunkt-Typen `EMPHASIZE_CASUAL_ROLE_PORT`, `EMPHASIZE_CASUAL_ROLE_FOREST`, `EMPHASIZE_CASUAL_ROLE_PLANTATION`, `EMPHASIZE_CASUAL_ROLE_MINING` (ans Ende der Datei, ohne Ertragswirkung), Texte `TXT_KEY_CASUAL_ROLE_PORT|FOREST|PLANTATION|MINING` (Hafenstadt / Waldstadt / Pflanzerstadt / Jäger- und Bergstadt; Port City / Forest City / Plantation City / Hunting and Mining City).

- [x] `economy_apply.py`: die neun `REFORESTATION_*` aus `REMOVED_BUILDS` entfernen; Skript laufen lassen; prüfen, dass `DEFAULT_ALL` sie nicht mehr sperrt und `DEFAULT_AI` unverändert ist.
- [x] Vier Rollen-Schwerpunkte + Texte anlegen.
- [x] Kolonie-Bildschirm: Schwerpunkte stillgelegter Waren (Liste in `economy_apply.py`, `REMOVED`) und die vier Rollen nicht anzeigen. Einträge **nicht** löschen. Weg selbst wählen (Filter in der Anzeige bevorzugt); begründen.
- [x] `CvCity::setProductionAutomated` (CvCity.cpp ≈ 3948): `clearOrderQueue()` aus dem Block „aktiver Spieler und Stadt ausgewählt“ herausziehen, so dass es bei `bClear` auf allen Rechnern läuft; nur die Anzeige-Aktualisierung bleibt im Block.
- [x] `xmlcheck.py`, `economy_check.py` → 0 Fehler. Kein DLL-Bau.

## Aufgabe 2 (0.11): Gewinnmodell und neuer Siedlungsplan

**Dateien:** neu `Project Files/DLLSources/CasualEconomy.h/.cpp`; `CvGame.cpp` (Siedlungsplan ≈ 1509–1994, 2120–2280), `CvGameTextMgr.cpp` (≈ 3230–3282), ggf. `CvGame.h`.

**Liefert (für Aufgaben 4–8):**

```cpp
enum CasualRoleTypes { NO_CASUAL_ROLE = -1, CASUAL_ROLE_PORT, CASUAL_ROLE_FOREST, CASUAL_ROLE_PLANTATION, CASUAL_ROLE_MINING, NUM_CASUAL_ROLES };
namespace CasualEconomy
{
	int yieldValue(YieldTypes eYield);                       // gold per unit x100, fixed table, incl. processing (Entwurf 5.2)
	int plotValue(const CvPlot* pPlot, PlayerTypes ePlayer, YieldTypes* peBestYield, bool bKeepFeature); // best yield with expert + best allowed improvement, x100
	bool isForestPlot(const CvPlot* pPlot);                   // nature lumber >= 3 with feature
	int countForestPlots(const CvPlot* pCenter, PlayerTypes ePlayer);
	int minForestPlots(CasualRoleTypes eRole);                // 9 for FOREST, else 5
	int siteValue(const CvPlot* pCenter, PlayerTypes ePlayer, int iTargetPop, CasualRoleTypes* peRole, YieldTypes* peMainYield); // Entwurf 5.3/5.4; 0 = not a site
	CasualRoleTypes suggestRole(const CvCity* pCity, YieldTypes* peMainYield);
	CasualRoleTypes getCityRole(const CvCity* pCity);         // from the four emphasize flags, lowest index wins
	EmphasizeTypes roleEmphasize(CasualRoleTypes eRole);      // looked up by type string, cached
	int roleBuildingCount(CasualRoleTypes eRole, YieldTypes eMainYield);
	BuildingClassTypes roleBuilding(CasualRoleTypes eRole, YieldTypes eMainYield, int iIndex); // Entwurf 5.4, by type string
}
```

- [x] `CasualEconomy` schreiben. Warenwert: Mitte aus `iBuyLowInit`/`iBuyHighInit` der Ware (Europa); Rohware mit Kette = Wert der Fertigware × 70 %; Nahrung = Durchschnitt der drei besten Rohwaren-Werte ÷ 2; Holz wie Hämmer-Kette (fester Wert = Werkzeugwert ÷ 2). Zahlen als benannte Konstanten oben in der Datei.
- [x] `siteValue`: Bedingungen und Besetzung nach Entwurf 5.3 (Zielgröße 16 Hauptstadt, 10 sonst; 2 Nahrung je Bürger; Stadtfeld zählt mit).
- [x] Siedlungsplan neu nach Entwurf 5.5: Gebiet = Landfelder derselben Landmasse im Umkreis 12 um den Startplatz (bzw. Hauptstadt); 3 Plätze; Zugewinn-Regel (vorhandene Ware halb, fehlende Rolle +50 %, zuerst Waldstadt); Abstand ≥ 5, ≤ 8 von der Hauptstadt; Plätze früherer Spieler tabu; Gleichstand nach Feldindex. Vorhandene Datenstruktur, Auslöser (Runde/Städte-Hash), Farben und die Rollen-Anzeige weiterverwenden; alte Rollen WORKSHOP/SUPPLY/SUPPORT durch die vier neuen ersetzen. Rechenaufwand begrenzen (Kandidaten nur im Gebiet; Ergebnis je Feld zwischenspeichern, solange der Auslöser gleich ist).
- [x] Tooltip am Platz: Rolle, Hauptware mit Kette („Tabak → Zigarren“), erwarteter Gewinn je Runde bei Zielgröße, Waldfelder. Texte in neuer Datei `Assets/XML/Text/CIV4GameText_Casual_Plan.xml`.
- [x] Python-Zugang für Aufgaben 3 und 8 in `CyGame`/`CyCity`/`CyPlayer` (vorhandene Cy-Dateien, Muster dort): `CyGame.getCasualSiteCount(ePlayer)`, `getCasualSitePlot(ePlayer, i)` (vorhanden? dann erweitern), `getCasualSiteRole(ePlayer, i)`, `getCasualSiteMainYield(ePlayer, i)`, `getCasualSiteValue(ePlayer, i)`; `CyCity.getCasualRole()`, `getCasualSuggestedRole()`, `getCasualMainYield()`, `getCasualForestPlots()`, `getCasualMinForest()`, `getCasualRoleBuilding(i)`/`getCasualRoleBuildingCount()`.
- [x] DLL bauen (erst wenn Aufgabe 1 `CvCity.cpp` fertig gemeldet hat oder nach 20 min), eigene Fehler beheben, Erfolg melden.
- [x] Prüf-Schwerpunkte 1 und 2 im Code absichern (Grenzen, `NULL`, leere Listen).

## Aufgabe 3 (0.11): Lagebild – nächster Schritt und Checkliste

**Dateien:** `Assets/Python/Screens/CasualDashboard.py`, neu `Assets/XML/Text/CIV4GameText_Casual_Lagebild.xml`.

- [x] Vorhandene „Erste Schritte“ lesen und zu Entwurf 7.1/7.2 ausbauen: oben genau ein nächster Schritt (Satz + Knopf „zeig mir wo“, zentriert die Karte auf Feld/Einheit/Stadt), darunter aufklappbare Checkliste mit den 12 Punkten aus Entwurf 7.2, je Punkt Haken (aus dem Spielzustand erkannt, nichts gespeichert) und ein Satz „warum“. Abschaltbar wie die vorhandenen Lagebild-Teile.
- [x] Erkennung je Punkt nur über vorhandene Cy-Funktionen (Städte, Gebäude, Einheiten, Berufe, Gold, Anzahl Verkäufe sofern abfragbar – sonst Ersatzmerkmal wählen und nennen). Neue Cy-Funktionen aus Aufgabe 2 nur mit `hasattr`-Prüfung benutzen, damit das Lagebild auch mit alter DLL läuft.
- [x] Texte Englisch/Deutsch, für komplette Neulinge: kurze Sätze, keine Fachwörter ohne Erklärung.
- [x] Python-2.4-Syntax prüfen (`python -m py_compile` mit Python 3 reicht nicht – von Hand gegen die Regeln oben prüfen).

## Aufgabe 4 (0.12): Bürger-Regeln

**Dateien:** `CvCityAI.cpp` (`AI_assignWorkingPlots` ≈ 163, `AI_citizenProfessionValue` ≈ 3858, `AI_estimateYieldValue` ≈ 4425). **Nutzt:** `CasualEconomy::getCityRole`, `yieldValue`.

- [x] Nur wenn Besitzer Mensch und `getCityRole(this) != NO_CASUAL_ROLE`: Regeln 2–5 aus Entwurf 6.2 in der Bewertung (Experten-Vorrang als fester Aufschlag; Rollenware × 1,5 – Rollenwaren = Hauptware, ihre Fertigware und die Eingangswaren der Rollen-Gebäude; Lager > 90 % × 0,5; Eingangsware: Wert anteilig nach `min(100, (Vorrat + Erzeugung) × 100 / Bedarf)`, ab 90 % voll).
- [x] Nahrungs-Nachlauf in `AI_assignWorkingPlots` (Regel 1), Schleife höchstens Einwohnerzahl Durchläufe; gesperrte Bürger nie anfassen.
- [x] Bau (zusammen mit 5 und 6), keine Zufallsaufrufe hinzugefügt (der vorhandene Assert auf unveränderten Zufallszustand muss halten).

## Aufgabe 5 (0.12): Bauliste

**Dateien:** `CvCityAI.cpp` (`AI_chooseProduction` ≈ 440). **Nutzt:** `roleBuilding`, `roleBuildingCount`, `getCityRole`, `suggestRole`.

- [x] Für menschliche Stadt mit Rolle und automatischer Bauliste, vor der alten Reihenfolge: Entwurf 6.3. Werkzeugbedarf zu 90 % im Lager oder als Einfuhr markiert. Allgemeine Gebäude danach: nächste Rathaus-Stufe, nächste Lager-Stufe, ab Größe 8 `MEDICAL_OFFICE`, `TAVERN`, `VILLAGE_WELL`. Wagen (`UNITCLASS_WAGON_TRAIN`) nur, wenn der Spieler weniger als 1 Wagen je 2 Städte mit Rolle hat. Sonst nichts bauen lassen als Gebäude; ist nichts baubar, alte Logik **ohne** Einheiten.

## Aufgabe 6 (0.12): Pioniere

**Dateien:** `CvCityAI.cpp` (`AI_bestPlotBuild` ≈ 5346, Einstieg ≈ 5513), `CvPlayerAI.cpp` (`AI_doTurnPre` ≈ 240: Preisgewichte auch für Menschen aktualisieren – nur der Aufruf `AI_updateYieldValues`, sonst nichts aus dem KI-Teil). **Nutzt:** `countForestPlots`, `minForestPlots`, `isForestPlot`, `plotValue`.

- [x] Entwurf 6.5 Punkte 1–3, 5, 6 für menschliche Besitzer. Aufforsten: Aufträge mit Ergebnis-Geländemerkmal Wald bekommen Wert, wenn `countForestPlots < minForestPlots`, auf dem Feld mit kleinstem `plotValue`.
- [x] Fehler bei CvCityAI.cpp ≈ 5552 (`break` verlässt die ganze Schleife bei reiner Grafik-Route) zu `continue` korrigieren, falls bestätigt.

## Aufgabe 7 (0.12): Transport-Ergänzungen

**Dateien:** `CvSelectionGroupAI.cpp` (`AI_tradeRoutes` ≈ 909).

- [x] Entwurf 6.4, zweiter Punkt: nur für Routen, deren Quell- oder Zielstadt eine Rolle hat; 12 Felder Luftlinie (`stepDistance`) für Landtransporte; Laden erst ab halber Ladung außer Werkzeug, Musketen, Kanonen. Kein Europa.

## Aufgabe 8 (0.12): Lagebild – Plan-Karten und Entscheidungen

**Dateien:** `CasualDashboard.py`, `CIV4GameText_Casual_Lagebild.xml`. **Nutzt:** Cy-Funktionen aus Aufgabe 2, `sendDoTask` mit `TASK_SET_EMPHASIZE`, `TASK_SET_ALL_CITIZENS_AUTOMATED`, `TASK_SET_AUTOMATED_PRODUCTION`, `TASK_YIELD_EXPORT/IMPORT/LEVEL`.

- [x] Karten nach Entwurf 6.1 (vier Bausteine einzeln wählbar, „Plan bestätigen“, „Rolle ändern“, „alle Städte bestätigen“, Voraussetzungen mit Weg dorthin, Anlässe für neuen Vorschlag). Beim Bestätigen die drei anderen Rollen-Schalter ausschalten.
- [x] Ein-/Ausfuhr nach Entwurf 6.4 erster Punkt und 5.7 (Schwelle 50, Soll 100 → auffüllen bis 90).
- [x] Entscheidungen nach Entwurf 7.4 (höchstens drei), „Ladung für Europa bereit (Wert ≈ X)“.

## Abschluss je Version

- [ ] (je Version neu) `xmlcheck`, `economy_check`, `economy_apply` zweimal (gleiche Prüfsumme), DLL-Bau, Karten-Testlauf (90 Karten) → fehlerfrei.
- [ ] (je Version neu) CHANGELOG-Zeilen, NIGHTLOG, WAS-IST-NEU, Commit (Englisch), Push.
