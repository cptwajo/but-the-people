# Beta-Definition und Nachtlauf

## Was „Beta“ heißt

Die Beta ist erreicht, wenn **Version 0.1 und 0.2 vollständig** umgesetzt sind und alle Punkte unten abgehakt sind. Version 0.3 und 0.4 gehören nicht zur Beta. Was danach noch Zeit hat, geht in 0.3 in dieser Reihenfolge: M10, M7, M1, M3, M9.

### Version 0.1 – nur XML

- [ ] **Spielgeschwindigkeit „Casual“:** 160 Runden; Wachstum, Ausbildung, Bau und Gründerväter bei 50 %. Vorher prüfen, wo Spielgeschwindigkeiten referenziert werden (Kommentar in `CIV4GameSpeedInfo.xml`, `CultureLevelInfos`, Texte, C++). Ist eine neue Stufe zu riskant, `GAMESPEED_TAC_QUICK` umbauen und umbenennen.
- [ ] **Europa-Überfahrt:** Osten 1, Westen 2 Runden (`CIV4EuropeInfo.xml`).
- [ ] **Schwierigkeit „Casual“:** 2000 Gold, je ein zusätzlicher Späher und Arbeiter. Dieselbe Abwägung wie bei der Spielgeschwindigkeit; notfalls `HANDICAP_PILGRIM` anpassen.
- [ ] **Standardwerte der Optionen:** `GAMEOPTION_REDUCED_REF` und `GAMEOPTION_LEAD_ANY_CIV` auf `bDefault` 1.
- [ ] **Fairer Start:** Alle acht Kolonialnationen bekommen Caravela Redonda, 2 Kolonisten und eine nationstypische Spezialeinheit (`CIV4CivilizationInfos.xml`). Nationseigenschaften (Traits) bleiben.
- [ ] **Getrennte Märkte:** `EUROPE_MARKET_CORRELATION_PERCENT` = 0.
- [ ] **Kolonialexperten käuflich:** In `CIV4UnitInfos.xml` alle Experten mit `iEuropeCost` -1, die Rohstoffe anbauen oder sammeln, auf 1200 Gold setzen, mit passendem `iEuropeCostIncrease`. Nicht anfassen: Sklaven, Ureinwohner, Kriminelle und Spezialeinheiten.
- [ ] **Lernen durch Arbeit:** `LBD_PRE_ROUNDS_FREE` = 10 (auch `LBD_PRE_ROUNDS_EXPERT` prüfen).
- [ ] **Texte:** Neue Bezeichnungen und Hilfetexte auf Deutsch und Englisch in den Text-XMLs.

### Version 0.2 – C++ und Python

- [ ] **Spieloption „Aufgedeckte Karte“:** Enum in `CvEnums.h`, XML-Eintrag, Aufdecken beim Spielstart für alle Teams (C++ in `CvGame` oder Python über `CyPlot.setRevealed`). Muss im Mehrspielermodus synchron sein.
- [ ] **Spieloption „Ureinwohner im Landesinneren“:** Bei der Startplatz-Suche für Ureinwohner Küstenfelder stark abwerten (`CvPlayer::findStartingPlot` und gegebenenfalls `AI_foundValue`).
- [ ] **Spieloption „Fairer Start“:** schaltet die Startausstattung aus 0.1 um. Ist die Option aus, gilt die BTP-Startausstattung. Falls zu aufwendig: Startausstattung fest lassen und das in den Notizen vermerken.
- [ ] **Frühere Unabhängigkeit:** Rebellen-Schwelle finden und für Casual auf 50 % setzen, abhängig von Spielgeschwindigkeit oder Schwierigkeit.
- [ ] **Auswandererschiff:** In Europa gekaufte oder rekrutierte Einheiten werden gegen eine Gebühr nach einigen Runden in der Hauptkolonie abgesetzt (Muster: Reinforcements des Königs). Ist das in der Nacht nicht stabil zu bauen, verschieben und dokumentieren.

### Abnahme für die Beta

- [ ] Alle XML-Dateien sind wohlgeformt (z. B. mit Python `xml.etree` prüfen).
- [ ] Die DLL kompiliert ohne Fehler, lokal oder per GitHub Actions.
- [ ] Das Spiel lädt die Mod ohne XML- oder Python-Fehler. Prüfen in `PythonErr.log` und `XMLErr.log`, nachdem in der Colonization-INI das Logging aktiviert wurde.
- [ ] Eine neue Partie mit den Optionen „Casual“, „Aufgedeckte Karte“ und „Ureinwohner im Landesinneren“ startet; 10 Runden lassen sich spielen; Speichern und Laden funktioniert.
- [ ] `docs/casual/CHANGELOG.md` listet jede Änderung mit Datei und altem → neuem Wert.
- [ ] Git-Tag `v0.2.0-beta` auf `casual` gesetzt und gepusht; Release mit gebauter Mod (ZIP inklusive DLL) auf GitHub.

## Regeln für den Nachtlauf

- **Nicht anhalten, nicht nachfragen.** Bei offenen Entscheidungen den einfachsten Weg nehmen, der zur Vision passt (`PLAN.md`), und ihn in `NIGHTLOG.md` unter „Entscheidungen“ festhalten.
- **Blockiert?** Ursache und Versuche in `NIGHTLOG.md` notieren, dann mit dem nächsten Punkt weitermachen. Am Ende einen zweiten Versuch machen.
- **Kleine Schritte:** eine Änderung pro Commit, aussagekräftige Commit-Nachricht. Nach jedem abgeschlossenen Punkt auf `origin casual` pushen.
- **Nie:** Force-Push, Änderungen an `master`, Upstream-Merges, Löschen fremder Dateien, Einträge in Spielerprofilen außerhalb des Spielordners (Ausnahme: Logging in der Colonization-INI).
- **Mehrspieler-Sicherheit:** In Spiellogik nur `getSorenRandNum`, keine lokalen Zufallszahlen, keine Zeit- oder UI-abhängige Logik.
- **Protokoll:** Nach jedem Punkt einen Eintrag in `NIGHTLOG.md` (Uhrzeit, Punkt, Ergebnis, Commit).
- **Ende:** Wenn die Beta-Abnahme steht, den Release erstellen, `NIGHTLOG.md` mit einer Zusammenfassung für den Morgen abschließen und erst dann aufhören.
