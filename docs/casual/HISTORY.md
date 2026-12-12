# Projekthistorie

Chronik der Entscheidungen. Neueste oben.

## 12.12.2026 – Projektstart (Planung auf dem Mac)

1. **Rechtslage geklärt:** Das Original von 1994 ist nicht frei. Als Basis kommt nur ein Civ-IV-Colonization-Mod (SDK offen) oder FreeCol infrage. Entscheidung: Civ-IV-Colonization-Mod.
2. **Mod-Landschaft recherchiert:** WTP ist der Standard, aber zu komplex für Gelegenheitsspieler. Entscheidung: **But The People** als Basis.
3. **Komfort-Plan erstellt:** zehn Maßnahmen M1–M10, priorisiert nach Nutzen und Aufwand, Roadmap in Phasen.
4. **Vision festgelegt:**
   - 3–4-Stunden-Partien, weniger Tiefgang als die großen Mods, mehr Freiheit als das Original, Silber bleibt.
   - Bisheriger Spielstil: Karte erkunden und neu laden; ohne Ureinwohner, wodurch Ernteexperten fehlen; Pendeln nach Europa für Siedler; 2–3 Städte pro Spieler; Universitäten; Staatsmänner und Soldaten kaufen.
5. **Anforderungen geschärft:**
   - Koop zu viert, jeder mit eigener Nation und frei gewähltem Anführer.
   - Die Option „Aufgedeckte Karte“ ist Pflicht.
   - Faire Startschiffe; Europapreise der Spieler unabhängig voneinander.
   - Ureinwohner wahlweise an oder aus; wenn an, nicht auf den besten Küstenplätzen.
   - Tabakpflanzer und Co. müssen auch ohne Ureinwohner erreichbar sein.
6. **Code-Analyse von BTP** (Commit 05be9857), Ergebnisse in `RESEARCH.md`:
   - Portugal startet mit 4 Laderaum, andere Nationen mit 2.
   - Märkte sind zu 25 % gekoppelt.
   - Kolonialexperten sind in Europa nicht käuflich.
   - Waren und Spieloptionen sind im C++-Code fest verankert.
7. **Versionsplan 0.1–0.4** beschlossen; Version 0.1 nur XML.
8. **Repository:** öffentlicher Fork `cptwajo/but-the-people`, Arbeitszweig `casual`, `upstream` = BTP. Gespielt und entwickelt wird ab jetzt auf dem Windows-Gaming-PC.
