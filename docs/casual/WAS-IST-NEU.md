# Was ist neu? Colonization Casual (wajo) im Vergleich zum Original

Diese Mod besteht aus drei Schichten:

1. **Original-Colonization** (Sid Meier's Civilization IV: Colonization, 2008, Patch 1.01f).
2. **We the People (WTP)** und daraus **But the People (BTP)**: große Community-Mod mit mehr Waren, Gebäuden und Regeln; BTP ist die schlankere Fassung.
3. **Colonization Casual** von wajo (dieser Zweig `casual`): kürzere Partien, Hilfen für Einsteiger, Ratgeber und Mehrspieler-Tauglichkeit.

Im Spiel steht eine Kurzfassung in der Zivilopädie unter **Konzepte → Casual: Was in BTP anders ist**. Die vollständige Liste mit Dateien und alten/neuen Werten steht in `CHANGELOG.md`.

## 1. Was BTP gegenüber dem Original ändert

| Thema | Original | BTP |
| --- | --- | --- |
| Waren | 16 Handelswaren | rund 60; Rohstoffe werden in Gebäuden veredelt, oft in mehreren Stufen |
| Ausrüstung | Siedler brauchen nichts, Pioniere Werkzeug | Siedlungsgründer brauchen Nahrung, Holz, Pferde und Werkzeug; Pioniere Proviant und Werkzeug |
| Märkte | Europa, ein Preis für alle | jeder König eigene Preise; dazu Afrika, Port Royal und ein Binnenmarkt |
| Kolonien | Nahrung, Glocken, Kreuze | dazu Gesundheit, Zufriedenheit, Kriminalität und Ordnung |
| Experten | Schule, Ureinwohner, Europa | dazu Lernen durch Arbeit nach einigen Runden im Beruf |
| Ereignisse | wenige | über tausend; abschaltbar mit der Spieloption **Keine Ereignisse** |
| Karten | Kartenskripte des Originals | eigenes Skript **FaireWeatherTweakEx** mit vielen Einstellungen (Größe, Inseln, Landmasse, Flüsse) |

## 2. Was Casual dazugibt

### Kürzere, entspanntere Partien

- **Spielgeschwindigkeit Casual S / M / L:** etwa 110 / 160 / 240 Runden (ungefähr 2–3, 3–4 und 4–6 Stunden zu viert). Bau, Ausbildung und Gründerväter sind entsprechend schneller. Kein hartes Zeitlimit.
- **Schwierigkeit „Casual (am leichtesten)“:** rund 2000 Gold zu Beginn, dazu ein erfahrener Späher und ein erfahrener Pionier, die am Kai in Europa warten.
- **Kleineres Königliches Expeditionskorps** ist voreingestellt und halbiert auch die Startarmee des Königs.
- **Fairer Start (Option):** jede Kolonialnation startet mit Schiff, Dragoner, Siedlungsgründer und einer Spezialeinheit ihrer Nation; die Spezialeinheit kommt ebenfalls als ausgerüsteter Siedlungsgründer (Spanien: Missionar statt berittenem Konquistador, der keinen Beruf annehmen kann). Späher und Pionier der Schwierigkeit „Casual“ warten dann nicht am Kai, sondern fahren ausgerüstet auf dem Startschiff mit, das dafür dauerhaft 2 zusätzliche Laderäume bekommt.
- **Getrennte Märkte:** Was ein Spieler verkauft, drückt nur die Preise seines eigenen Königs.
- **Experten für die Felder:** Europa verkauft davon nur Bauer, Fischer und Holzfäller. Pflanzer (Tabak, Baumwolle, Zucker), Jäger, Bergleute, Schürfer und Pferdezüchter gibt es in **Afrika** (800–1000 Gold), bei den Ureinwohnern, in der Schule oder durch **Lernen durch Arbeit** (schneller als in BTP).
- **Ausrüstung kostet Waren:** Pionier 50 Werkzeug + 50 Proviant, Späher 50 Pferde + 20 Proviant, Siedlungsgründer 30 Nahrung, 30 Holz, 20 Pferde und 20 Werkzeug. Pferde vermehren sich erst, wenn eine Kolonie welche hat: Die ersten Pferde muss man kaufen.
- **Auswandererschiff:** Knopf im Europa-Bildschirm; alle Wartenden am Kai fahren gegen eine Gebühr (Casual 100 Gold je Person, 2 Runden) zur Hauptkolonie, ohne eigenes Schiff.
- Weitere Spieloptionen: **Aufgedeckte Karte**, **Ureinwohner im Landesinneren**.

### Faire Karte für Partien unter Freunden

- Kartenskript **Casual_Faire_Streifen**: jede Kolonialmacht bekommt einen gleichen Landstreifen mit drei vorbereiteten Küstenplätzen, gleichen Ressourcen und gleichem Weg nach Europa; Ureinwohner-Dörfer liegen im gemeinsamen Westen. Siehe `KARTE-FAIRE-STREIFEN.md`.

### Hilfen auf der Karte

- **Siedlungsplan (neu in 0.11):** grünes Feld = vorgeschlagene Hauptstadt (Hafenstadt mit Fisch und Nahrung), graue Kreise = zwei Nebenkolonien, die sie ergänzen (Waldstadt, Pflanzerstadt oder Jäger- und Bergstadt). Bewertet wird jedes Feld des Gebiets nach Gewinn: Ertrag mit Experte und Modernisierung mal Wert der Ware samt Verarbeitung (Tabak zählt als Zigarren). Der Tooltip nennt Rolle, Hauptware mit Kette, erwarteten Gewinn je Runde und die Waldfelder.
- **Gute Gründungsplätze (gelbe Kreise):** In den ersten 5 Runden alle guten Plätze auf dem bisher gesehenen Land, unabhängig von der Entfernung; auf der Karte „Faire Streifen“ nur im eigenen Streifen. Gedacht zum fairen Aufteilen im Mehrspieler. Kein Vorschlag auf ungesundem Gelände (Sumpf).
- Alles nur Anzeige; ausblenden unter **Optionen → Spiel → Keine Einheitenempfehlungen**.

### Lagebild (Feld links oben)

- **Bedienung:** `[-]` klappt es auf eine Zeile zu (die zählt weiter die Hinweise), `[+]` wieder auf. **„Hintergrund“** wechselt zwischen Pergament, durchscheinend und ohne.
- **Nächster Schritt und Checkliste (neu in 0.11):** oben steht genau ein nächster Schritt mit Knopf **„zeig mir wo“**; darunter eine Checkliste mit 12 Punkten für die ersten 20 Runden, die sich selbst abhakt und je Punkt erklärt, warum. Mit ✕ abschaltbar.
- **Hinweise** nach Dringlichkeit (Kritisch, Warnung, Info), mit ✕ einzeln ausblendbar:
  - Hunger, Wachstum, volles Lager, fehlende Rohstoffe, gehortete Waffen (lassen die Königsarmee wachsen), Einheiten ohne Befehl, Kolonisten am Kai in Europa, Feinde neben einer Kolonie.
  - **Bauvorschlag** mit Knopf **„bauen“**, wenn eine Kolonie nichts baut oder der Auftrag gleich fertig ist.
  - **Lieferung zur Hauptstadt** mit Knopf **„einrichten“**: Überschuss einer Nebenkolonie wird exportiert, die Hauptstadt importiert; ein automatisierter Wagenzug fährt.
  - **Ratgeber** (so entscheiden KI und erfahrene Spieler): Experte arbeitet außerhalb seines Berufs; Bauauftrag ohne die nötigen Waren; Kolonie ohne Soldat (ab Runde 25); keine Freiheitsglocken (ab Runde 15); ein Dorf in der Nähe lehrt einen Beruf.
- **Vergleich und Unabhängigkeit** ganz unten, anfangs zugeklappt: Kolonien, Bevölkerung, Rebellen, Gold und Armee der Kolonialmächte (Gold und Armee noch nicht getroffener Nationen als „?“), dazu Rebellenanteil, Glocken und Königsarmee gegen die eigene Armee. Zugeklappt ist das Lagebild schmal; den Ratschlag zu einem Hinweis zeigt dann der Tooltip.

### Bedienung

- **Tooltips:** Waren zeigen Verwendung und Preisentwicklung; die Kolonie-Bilanz zeigt eine Vorschau.
- **Europa-Bildschirm:** „Alle Güter verkaufen“ zeigt den Erlös vorher.
- **Große Bildschirme:** größere Knöpfe ab 1440 Pixel Höhe; 32:9-Bildschirme (5120x1440) bekommen einen sinnvollen Stadtausschnitt und Europa-Bildschirm.
- Spickzettel für Tastenkürzel: `TASTENKUERZEL.md`.

### Mehrspieler

- Alle Casual-Hilfen sind reine Anzeige oder schicken normale Spielbefehle übers Netz; sie verursachen kein „Out of Sync“.
- Jeder sieht nur seine eigenen Markierungen und nur Land, das er selbst gesehen hat.
- Fertiges Paket für alle Mitspieler: siehe `INSTALLATION.md`.

## 3. Was gleich bleibt

Regeln, Einheiten, Gründerväter, KI und Unabhängigkeitskrieg sind die von BTP. Casual ändert vor allem Tempo, Startbedingungen und Bedienung, nicht das Spielprinzip.
