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
| Ausrüstung | Siedler brauchen nichts, Pioniere Eisenwaren | Siedlungsgründer brauchen Nahrung, Holz, Pferde und Eisenwaren; Pioniere Proviant und Eisenwaren |
| Märkte | Europa, ein Preis für alle | jeder König eigene Preise; dazu Afrika, Port Royal und ein Binnenmarkt |
| Kolonien | Nahrung, Glocken, Kreuze | dazu Gesundheit, Zufriedenheit, Kriminalität und Justiz (in Casual seit 0.26 nur noch Zufriedenheit) |
| Experten | Schule, Ureinwohner, Europa | dazu Lernen durch Arbeit nach einigen Runden im Beruf |
| Ereignisse | wenige | über tausend; abschaltbar mit der Spieloption **Keine Zufallsereignisse** |
| Karten | Kartenskripte des Originals | eigenes Skript **FaireWeatherTweakEx** mit vielen Einstellungen (Größe, Inseln, Landmasse, Flüsse) |

## 2. Was Casual dazugibt

### Kürzere, entspanntere Partien

- **Spielgeschwindigkeit Casual S / M / L:** etwa 110 / 160 / 240 Runden. S für einen Abend (2–3 Stunden zu viert), M für einen langen Abend (3–4 Stunden), L für zwei Abende (4–6 Stunden). Bau, Ausbildung und Gründerväter sind entsprechend schneller. Es gibt kein Rundenlimit: Die Partie läuft weiter, bis die Unabhängigkeit gewonnen ist.
- **Schwierigkeit „Casual (am leichtesten)“:** rund 2000 Gold zu Beginn, dazu ein erfahrener Späher und ein erfahrener Pionier. Mit „Fairer Start“ fahren sie auf dem Startschiff mit, sonst warten sie am Kai in Europa.
- **Kleineres Königliches Expeditionskorps** ist voreingestellt und verkleinert auch die Startarmee des Königs auf 30 % (etwa 12 Landeinheiten je König).
- **Fairer Start (Option):** jede Kolonialnation startet mit Schiff, Dragoner, Siedlungsgründer und einer Spezialeinheit ihrer Nation; die Spezialeinheit kommt ebenfalls als ausgerüsteter Siedlungsgründer (Spanien: Missionar statt berittenem Konquistador, der keinen Beruf annehmen kann). Späher und Pionier der Schwierigkeit „Casual“ warten dann nicht am Kai, sondern fahren ausgerüstet auf dem Startschiff mit, das dafür dauerhaft 2 zusätzliche Laderäume bekommt.
- **Getrennte Märkte:** Was ein Spieler verkauft, drückt nur die Preise seines eigenen Königs.
- **Experten für die Felder:** Europa verkauft davon nur Bauer, Fischer und Holzfäller. Pflanzer (Tabak, Baumwolle, Zucker), Jäger, Bergleute, Schürfer und Pferdezüchter gibt es in **Afrika** (800–1000 Gold), bei den Ureinwohnern, in der Schule oder durch **Lernen durch Arbeit** (schneller als in BTP).
- **Ausrüstung kostet Waren:** Pionier 50 Eisenwaren + 50 Proviant, Späher 50 Pferde + 20 Proviant, Siedlungsgründer 30 Nahrung, 30 Holz, 20 Pferde und 20 Eisenwaren. Pferde vermehren sich erst, wenn eine Kolonie welche hat: Die ersten Pferde muss man kaufen.
- **Auswandererschiff:** Knopf im Europa-Bildschirm; alle Wartenden am Kai fahren gegen eine Gebühr (Casual 100 Gold je Person, 2 Runden) zur Hauptkolonie, ohne eigenes Schiff.
- Weitere Spieloptionen: **Aufgedeckte Karte**, **Ureinwohner im Landesinneren**.

### Faire Karten für Partien unter Freunden

- Acht Karten: **Casual_Faire_Streifen**, **Casual_Kleeblatt** (vier Blätter, in der Mitte verbunden), **Casual_Inseln** (vier rundliche Inseln), **Casual_Flussland** (Kanäle zu allen Kolonieplätzen), dazu seit 0.42 **Casual_Gebirge** (Bergkette mit Pässen), **Casual_Karibik** (zwei Inseln je Nation, gemeinsames Festland), **Casual_Landenge** (Land von Meer zu Meer) und **Casual_Binnenmeer** (Ring um ein Meer). Jede Kolonialmacht bekommt das gleiche Stück Land mit vorbereiteten Plätzen, gleichen Ressourcen, gleichem Weg nach Europa und zwei Stämmen im eigenen Hinterland. Siehe `KARTE-FAIRE-STREIFEN.md`.
- **Zwei Varianten** (seit 0.42), Auswahl im Raum: *Fair* gibt allen genau dasselbe Land, *Zufall* gibt jedem anderes, gleichwertiges Land mit eigener Leitware (Tabak, Baumwolle, Zucker oder Pelze).
- **Größe wählen genügt** (seit 0.41): Klein, Standard und Groß sind für 2, 3 und 4 Spieler. Das Spiel öffnet die passenden Plätze, setzt die Stämme und stellt alle Menschen in ein Team.

### Hilfen auf der Karte

- **Siedlungsplan (neu in 0.11):** grünes Feld = vorgeschlagene Hauptstadt (Hafenstadt mit Fisch und Nahrung), graue Kreise = zwei Nebenkolonien, die sie ergänzen (Waldstadt, Pflanzerstadt oder Jäger- und Bergstadt). Bewertet wird jedes Feld des Gebiets nach Gewinn: Ertrag mit Experte und Modernisierung mal Wert der Ware samt Verarbeitung (Tabak zählt als Zigarren). Der Tooltip nennt Rolle, Hauptware mit Kette, erwarteten Gewinn je Runde und die Waldfelder.
- **Gute Gründungsplätze (gelbe Kreise):** In den ersten 5 Runden alle guten Plätze auf dem bisher gesehenen Land, unabhängig von der Entfernung; auf den fairen Karten nur im eigenen Gebiet. Gedacht zum fairen Aufteilen im Mehrspieler. Kein Vorschlag auf ungesundem Gelände (Sumpf).
- Alles nur Anzeige; ausblenden unter **Optionen → Spiel → Keine Einheitenempfehlungen**.

### Lagebild (Feld links oben)

- **Bedienung:** `[-]` klappt es auf eine Zeile zu (die zählt weiter die Hinweise), `[+]` wieder auf. **„Hintergrund“** wechselt zwischen Pergament (Voreinstellung seit 0.14), durchscheinend und ohne.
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

### Neu in 0.14

- **Silberschmiedemeister** stellt wieder doppelt so viele Silberwaren her (sein Bonus hing an den gestrichenen Gewürzen). Die übrigen Meister waren in Ordnung; Polsterermeister füttert Mäntel, Polstermöbel macht der Schreinermeister.
- **Silber:** Silbervorkommen (früher „Goldvorkommen“ genannt) auf Hügeln und Bergen gibt es etwa doppelt so oft; die Streifenkarte legt in jeden Streifen mindestens eines, an derselben Stelle. Ein Fluss allein bringt kein Silber. Silber kann man auch bei den Ureinwohnern oder in Europa kaufen.
- **Preise:** Festliche Kleidung bringt in Europa 19–21 statt 29–30 (etwa doppelt so viel wie Stoff, wie bei den anderen zweiten Stufen). Afrika und Port Royal zahlen für Nahrung und Holz nur noch 2–3 statt 5–6 bzw. 4–5, Pflanzungen lohnen dort mehr als Fischüberschuss. Ureinwohner zahlen für Handelswaren bis zu 18 statt 9 (weniger, wenn ein Dorf schon viele hat); der Handel mit Waren aus Europa ist kein sicheres Verlustgeschäft mehr.
- **Weniger Fenster zum Start:** Die Stimmungsfenster „Ein Traum von Ruhm und Glorie“ und „Eine Neue Welt“ (Errungenschaften, nur Einzelspieler) und der Auftrag „Pazifik“ sind aus. Ereignisse bleiben an; der Schwur zur ersten Kolonie bleibt, er ist eine echte Wahl.
- **Lagebild:** Hintergrund jetzt voreingestellt; das Feld endet bei gut der halben Bildschirmhöhe, damit die Feldinfo unten links es nicht verdeckt (erst fallen Hinweise weg, dann klappt die Checkliste zu). Kolonien auf anderen Inseln: „Wagen bauen“ wird zu „Schiffsroute statt Wagen“ und abgehakt; gibt es auf dem eigenen Land kein graues Feld, sagt „Zweite Kolonie“, dass der Kolonist per Schiff hinfährt.
- **Unabhängigkeit im Lagebild:** Ab 30 % Rebellen im Team (und im Krieg) zeigt ein eigener Abschnitt die Verteidigung: Schusswaffen (je fehlendem Soldaten so viele, wie einer auf diesem Tempo braucht: 17 auf Casual S, 25 auf Casual; das Lagebild zeigt die Zahl), Pferde, Artillerie und je Kolonie Soldaten (mindestens 2 oder einer je 3 Einwohner) und Befestigung, mit „zeig mir wo“ je Lücke. Soldaten macht man selbst (Kolonist + Schusswaffen). Ab 40 % steht dort vor der Erklärung, was sie kostet: Schiffe und Waren in Europa/Afrika gehen verloren, der Europahandel endet, der eigene König landet mit etwa 12 Landeinheiten (seit 0.17, Option „Kleineres Königliches Expeditionskorps“: 30 %), alle Könige des Teams müssen geschlagen werden (ohne Zeitlimit), ein Team aus Menschen bekommt keine Hilfe von außen.
- **Vergleichstabelle:** Rebellen je Spieler (seine eigenen Kolonien), darunter der Teamwert mit „nötig: 50 %“; die Spalte „Armee/König“ zählt bewaffnete Landeinheiten gegen die Landeinheiten des eigenen Königs.
- **Gelagerte Waffen:** Mit der Option „Kleineres Königliches Expeditionskorps“ warnt das Lagebild nicht mehr, dass Schusswaffen und Pferde die Königsarmee wachsen lassen; es rät, sie für den Krieg zu behalten.
- **Ladung für Europa:** Ist das Lager einer Hafenkolonie über 80 % voll oder warten dort Waren für 500 Gold (nach Steuer), und liegt ein eigenes Schiff untätig im Hafen oder bis 2 Felder davor, schlägt das Lagebild „beladen und nach Europa segeln“ vor; „Schiff wählen“ wählt das Schiff und zeigt es. Die Fahrt selbst bleibt Handarbeit. Ist kein Schiff in der Nähe, steht dort, wo das nächste ist.
- **Wald-Mindestzahl** auf der Plan-Karte kommt jetzt aus der DLL (5, bei Holzstädten 9, höchstens die Hälfte der Landfelder), wie bei den Pionieren.

### Neu in 0.19 und 0.20

- **Erste Bürger:** Menschliche Kolonien ohne Rolle (bis 0.20 nur unter 4 Einwohnern, seit 0.21 in jeder Größe) setzen ihre Kolonisten selbst: ab 2 Einwohnern ein Holzfäller und ein Zimmermann, Nahrung nur, wenn sie sonst unter null fiele, der dritte auf das beste Feld (Nahrung zuerst). Mit einem Einwohner wechselt er zwischen Holz und Zimmermann erst bei 30 Holz und zurück, wenn das Holz nicht mehr für eine Runde reicht. Experten bleiben in ihrem Beruf. Staatsmänner erst ab 4 Einwohnern.
- **Errungenschaften:** Sechs Errungenschafts-Fenster sind aus (Atlantik, Landung, Gründung und die drei Fenster „erster Missionar“).
- **Versklavte:** Das Lagebild nennt ihre Zahl und was sie bedeuten (Unzufriedenheit, keine Glocken, keine Soldaten, Rebellenanteil).

### Neu in 0.21

- **Rebellenanteil des Teams:** Es zählen nur noch die Einwohner der Kolonien. Vorher drückte jeder Soldat, Pionier und Kolonist außerhalb den Anteil: Mit der empfohlenen Armee fiel er im Test von 58 % je Kolonie auf 25 % im Team, und die Unabhängigkeit blieb unerreichbar.
- **Baufenster:** „Empfohlen“ steht nicht mehr an Einheiten, für die der Kolonie Waren fehlen (Planwagen ohne Eisenwaren) oder die länger als 15 Runden dauern. Dasselbe gilt für Gebäude, denen Waren fehlen. Wählbar bleiben sie.
- **Zimmermann in kleinen Kolonien:** Eine Kolonie ohne Schwerpunkt behält ihren Zimmermann jetzt auch ab Größe 4. Vorher sammelten sich dort Holzfäller und Holz, aber niemand baute.

### Neu in 0.22

- **Staatsmänner sammeln, dann wechseln:** Arbeiten Weise Staatsmänner noch in anderen Berufen, zeigt das Lagebild unter „Unabhängigkeit“, wie viele warten, wie viele Plätze im Rathaus frei sind und in wie vielen Runden ihr nach dem Wechsel 50 % erreicht. Sind alle Rathäuser voll, steht das dort.
- **Europa, letzte Ladung wiederholen:** Über dem Verkaufsknopf eines Schiffs mit freiem Platz erscheint ein Knopf, sobald du für ein Schiff eingekauft hast. Ein Klick kauft dieselben Waren noch einmal; der Hinweis nennt Mengen und Preis.
- **Ungenutzte Sonderfelder:** Die Plan-Karte sagt, wenn ein Sonderfeld unter Wald bleibt, weil die Kolonie sonst zu wenig Wald hätte.
- **Rathaus, Kirche, Schule:** Der Hinweis am Gebäude nennt die Plätze und wofür sie gut sind.
- **Casual L:** Der König greift alle 8 statt alle 5 Runden an. Die anderen Geschwindigkeiten bleiben gleich.
- **Sklavenbarke:** Nur noch in Afrika zu kaufen, nicht mehr baubar.
- **Fehler behoben:** Kolonienamen mit Akzent oder Umlaut lösten beim Wachsen eine Fehlermeldung aus.

### Neu in 0.23

Vier neue Systeme für die Spielmitte. Alle gelten für alle menschlichen Spieler gemeinsam, sind beim Spielstart einzeln abschaltbar und stehen im Lagebild; die Maus auf der Zeile zeigt die Regeln.

- **Kronaufträge:** Der König verlangt eine Ware, die ihr herstellt, in einer Frist. Es zählt, was alle Spieler in Europa verkaufen, abzüglich eurer Einkäufe derselben Ware. Geschafft: jeder bekommt Gold oder einen erfahrenen Siedler. Verfehlt: etwas höhere Steuern; ab der halben Menge bleibt die Strafe aus.
- **Marktschwankungen:** Eine Ware wird in Europa für einige Runden teurer oder billiger. Die Ankündigung kommt 3 Runden vorher.
- **Silberrausch:** Ein bearbeitetes Silbervorkommen bringt am Anfang mehr und ist im letzten Teil der Partie leer (Zeitpunkt: siehe 0.24).
- **Gemeinsame Meilensteine:** Sieben Ziele (zum Beispiel zweite Kolonie, Handelsmenge, Freiheitsglocken) mit Belohnung für alle.

Außerdem:

- **Automatischer Verkauf in Europa:** Schiff wählen, Taste R, Route Kolonie → Europa ankreuzen. Das Schiff lädt die zur Ausfuhr markierten Waren, fährt, verkauft und kehrt zurück. Anhalten mit der Rücktaste auf der Karte oder dem Knopf im Europa-Bildschirm.
- **Option „Einfache Wirtschaft“** (voreingestellt aus): Silberwaren, Polstermöbel, gefütterte Mäntel und festliche Kleidung kann niemand herstellen; jede Rohware hat dann höchstens eine Verarbeitung. In der Preisliste in Europa stehen die vier Waren weiterhin.
- **Option „Bekannte Küste“** (voreingestellt aus): Meer und Küstenland sind von Anfang an aufgedeckt, Dörfer und Ruinen nicht. Wirkt nur, wenn „Aufgedeckte Karte“ aus ist.
- **Faire Streifen:** Das erste Dorf liegt in jedem Streifen genau 6 Felder entfernt.
- **Sehr breite Monitore (32:9):** Leisten und Knöpfe bleiben in der Mitte statt an den Rändern.

### Neu in 0.24

- **Silber** reicht jetzt bis weit in die Partie: Ein Vorkommen ist nach 60 bis 80 Prozent der geplanten Runden leer (Casual S etwa Runde 66–88, M 96–128, L 144–192), egal wie schnell ihr abbaut. Die ersten Runden bringen die Hälfte mehr. Das Lagebild zählt die Runden herunter und warnt vorher.
- **Automatische Schiffe** laden zuerst die Ware des Kronauftrags, danach die mit dem besten Preis.
- **Lagebild:** meldet stillstehende Werkstätten und erschöpfte Silberfelder, nennt beim Laden den laufenden Kronauftrag und angekündigte Preise und lässt automatische Schiffe in Ruhe.
- **Abholen aus Nebenkolonien** klappt jetzt auch, wenn die Hauptstadt die Ware nach Europa verkauft.

### Neu in 0.25

- **Mehrspieler:** Mehrere Ursachen für „Out of Sync“ sind behoben: beim Beitreten, beim Laden, bei Ereignissen, durch das Baufenster, durch die geöffnete Stadtansicht und bei der automatischen Bürgerverteilung. Alle müssen die neue Version installieren.

### Neu in 0.26

- **Gesundheit, Justiz und Kriminalität sind weg:** keine Arztpraxis, Krankenhäuser, Brunnen, Friedhöfe, Gerichte und Gefängnisse mehr, keine Heiler und Richter, keine Abzüge dadurch. Das sind zehn Gebäude weniger je Kolonie. Zufriedenheit bleibt.
- **Schneller bauen:** Gebäude kosten auf jeder Casual-Stufe rund 30 % weniger Hämmer, große Gebäude noch deutlich weniger (Rathaus, Universität, Fabriken). Stadthalle und Sägewerk brauchen keine Eisenwaren mehr.
- **Erst Hämmer, dann Eisenwaren, dann Waren:** In dieser Reihenfolge baut die Automatik (Zimmerei, Lagerhaus, Stadthalle, Sägewerk, Dorfschmiede, Dorfmarkt), schlägt das Lagebild vor und läuft „Erste Schritte“. Ausnahme ist Silber: Das lohnt sich sofort. Werkstätten ohne Rohstoff baut die Automatik nicht mehr, Proviant (Bäckerei) erst ab 8 Einwohnern.
- **Zuerst kaufen:** Zimmermeister und Erfahrenen Holzfäller. Das steht jetzt auch als Schritt im Lagebild.
- **Grenzen wachsen schneller:** Jede Erweiterung braucht ein Fünftel weniger Kultur als bisher. Kultur bringen Rathaus-Stufen, Markt, Kirche, Schule und Druckerpresse.
- **Experten an ihrem Platz:** Macht ein anderer die Arbeit eines Experten, tauscht die Automatik die beiden.
- **Niemand steht mehr vor dem Tor:** Wer durch Arbeit zum Experten wird, bleibt an seinem Platz. Neue Kolonisten ziehen von selbst ein, wenn das Spiel die Bürger verteilt und genug Nahrung da ist. Wer sie für eine neue Kolonie braucht, zieht sie wie gewohnt aus der Stadtansicht heraus.
- **College und Universität** baut die Automatik nur noch in einer Kolonie, dort aber wirklich.
- **Automatischer Späher:** geht zuerst gezielt in jedes bekannte Dorf und spricht mit dem Häuptling, danach erkundet er.
- **Mehrspieler:** Die Mod bringt alle spielentscheidenden Grunddaten selbst mit und liest keine alten Zwischenspeicher mehr. Hat ein Rechner trotzdem andere Daten, meldet das Spiel das sofort in der ersten Runde.

### Neu in 0.27

- **Schneller unterwegs:** Landeinheiten der Kolonialmächte kommen etwa 1,7-mal so weit wie bisher, Schiffe an der Küste etwa 1,25-mal. Das gilt für Kolonisten, Schuldknechte, Siedler, Schätze, Wagen, Missionare, Späher, Pioniere und Soldaten, auch für die Truppen des Königs. Der Weg zu den Ureinwohnern dauert damit rund 12 statt 20 Runden. Ein- und Aussteigen kostet weiter den ganzen Zug.
- **Pioniere:** bauen in 60 % der Zeit (Farm 3 statt 5 Runden, Farm im Wald 5 statt 8) und zahlen nur die Hälfte an Gold.
- **Lernen:** bei den Ureinwohnern und durch Arbeit in der Stadt rund ein Fünftel schneller.
- **Wachstum:** Ein neuer Einwohner braucht 70 statt 100 Nahrung (Casual M).
- **Unabhängigkeit:** Für 50 % Rebellen reichen 1,67 statt 2 Glocken je Einwohner.
- **Missionen:** bekehren doppelt so schnell.
- **Kaufpreise in Europa:** steigen nur noch mit den eigenen Käufen, nicht mit denen der Mitspieler im Team.
- Ureinwohner bleiben, wie sie sind.

### Neu in 0.42

**Neue Partie nötig**, damit die neuen Karten da sind. An den Spielregeln ändert sich nichts.

- **Vier neue Karten:** Gebirge, Karibik, Landenge und Binnenmeer, wie die alten für 2, 3 und 4 Spieler.
- **Variante „Fair“ oder „Zufall“** auf allen acht Karten. *Fair* ist voreingestellt und wie bisher. Bei *Zufall* hat jeder anderes Land mit gleich vielen Hügeln, Bergen, Wäldern, Flüssen und Ressourcen und einer eigenen Leitware.
- **Erz am Hauptstadtplatz:** Auf seltenen Kleeblatt-Karten fehlte es, jetzt ist es immer da.

### Neu in 0.41

**Neue Partie nötig**, alte Spielstände passen nicht mehr.

- **Drei neue faire Karten:** Kleeblatt, Vier Inseln und Flussland, dazu die angepassten Streifen. Klein, Standard und Groß sind auf allen vieren für 2, 3 und 4 Spieler.
- **Plätze und Team stellt das Spiel selbst ein**, sobald Karte und Größe gewählt sind. Wer beitritt, landet automatisch im Team des Gastgebers.
- **Casual S, M und L spielen sich gleich**, nur verschieden lang. M bleibt, wie es war. S und L sind angeglichen: Wachstum, Lernen durch Arbeit, Startgold, Belohnungen aus Kronaufträgen und Meilensteinen, Hinweise im Lagebild.
- **Absturz behoben:** Das Spiel konnte abstürzen, wenn eine automatische Einheit eine andere Gruppe auflöste, zum Beispiel beim Entladen.
- **Späte Runden rechnen schneller:** Bei rund 800 Einheiten dauerte das Rundenende im Test 4 statt 17 Sekunden (drei Fenster auf einem PC).

### Neu in 0.40

**Neue Partie nötig**, alte Spielstände passen nicht mehr.

- **Weniger Einheiten:** höchstens zwei je Art. Es gibt noch einen Sklaven, einen Missionar, einen Staatsmann und einen Händler. Soldaten sind Infanterist, Dragoner und Artillerist, jeweils auch als erfahrene Einheit. Die ganze Zuordnung steht in [NAMEN.md](NAMEN.md).
- **Gründerväter, Ereignisse und Ruinen** geben die neuen Einheiten; sechs Gründerväter bringen jetzt wirklich zwei Einheiten, wie es im Text steht.
- **Erfahrene Infanteristen:** Acht Gründerväter stärken sie, jeder um 5 %, zusammen höchstens 40 %.
- **Status „Privilegiert“** ist weg, er hatte keine Wirkung.
- **Galeone:** trägt 3 Schätze statt 2.
- **Siedlungsgründer:** 1 Feld mehr Bewegung.
- **Landstraße bis zum Ziel:** Pionier wählen, `Strg`+`Shift`+`R`, Ziel anklicken. Er baut den ganzen Weg allein. Fehlt Gold, hält er an und meldet es.

### Neu in 0.30

- **Schiffe laden Personen und Waren:** Das gilt für jedes Schiff, auch Sklavenbarke, Kriegsschiffe, Kaper- und Schmugglerschiff. Eine Person braucht 1 Frachtplatz. Schätze lädt weiter nur die Galeone.
- **Heimatstadt als Ziel:** Die Stadt steht in Europa, Afrika und Port Royal auch dann in der Zielliste, wenn ihr Hafen voll ist. Ist bei der Ankunft kein Ankerplatz frei, bleibt das Schiff vor der Stadt stehen.
- **Ausbildung schneller:** Schule 6 statt 10 Runden, College 5 statt 8, Universität 3 statt 5 (Casual M).
- **Fehler behoben:** Fehlermeldung am Verkaufsknopf, wenn ein Schiff Schätze geladen hat.

### Neu in 0.29

- **Karte Faire Streifen** (nur neue Karten): Die grauen Felder für die nächsten Kolonien erscheinen wieder; Dörfer stehen nicht mehr direkt am Kolonistenland. Der Hauptstadtplatz hat immer 2 Fische, Nahrung, Holz, Erz, Pelze und genau eins von Tabak und Zuckerrohr.
- **Keine wilden Tiere** mehr aus Tierhöhlen, wenn die Option an ist; Tiere, die schon herumlaufen, bleiben.
- **Galeone** lädt auch Personen.
- **Gründervater-Schiffe:** Eine Meldung sagt, wo sie angekommen sind (vor der Küste oder in Europa).

### Neu in 0.28

- **Silber:** Jeder Berg gibt 1 Silber, Wald nimmt kein Silber mehr weg, Silbervorkommen gibt es auf neuen Karten gut doppelt so oft, Erzgestein etwa anderthalbmal so oft. Die Computergegner bauen Minen auf Silbervorkommen.
- **Karte Faire Streifen:** Jede Nation hat ein Silbervorkommen im Radius der ersten Stadt. Die Streifen sind kleiner: zwei vorbereitete Küstenplätze, Platz für zwei bis drei Städte.
- **Zivilopädie:** gestrichene Schiffe ausgeblendet, Namen der Prediger und Missionare korrigiert.

## 3. Was gleich bleibt

Regeln, Gründerväter, KI und Unabhängigkeitskrieg sind im Kern die von BTP; die Zahl der Einheiten ist seit 0.40 kleiner. Casual ändert vor allem Tempo, Startbedingungen und Bedienung, nicht das Spielprinzip.
