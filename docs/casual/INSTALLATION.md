# Installation und gemeinsame Partie (für Mitspieler)

Diese Anleitung ist für alle, die mit wajo eine Partie **Colonization Casual** spielen wollen. Dauer: etwa 20 Minuten, davon das meiste Herunterladen.

## Was du brauchst

- **Sid Meier's Civilization IV: Colonization** (Steam oder GOG), Stand **Patch 1.01f** (Steam und GOG haben ihn schon).
- Windows, etwa 3,5 GB freien Platz (1,3 GB Download, 2,1 GB entpackt).
- Nur für eine Partie über das Internet: das kostenlose Programm **Radmin VPN** (oder ZeroTier), siehe Schritt 6. Sitzt ihr zusammen im selben Netzwerk (LAN-Abend), braucht ihr es nicht.

## 1. Paket herunterladen

1. wajo nennt dir die Version, zum Beispiel `casual-v0.15`.
2. Seite öffnen: <https://github.com/cptwajo/but-the-people/releases> und den Eintrag **„Colonization Casual casual-v<Version>“** suchen (direkt: `https://github.com/cptwajo/but-the-people/releases/tag/casual-v<Version>`).
3. Unter **Assets** die Datei `ButThePeople-casual-v<Version>.zip` herunterladen (etwa 1,3 GB). **Nicht** „Source code“.
4. Alle spielen mit derselben Version, sonst klappt die Partie nicht. Ältere Versionen bleiben auf der Seite, eine laufende Partie kann also bei ihrer Version bleiben.

## 2. Spielordner finden

Gesucht ist der Ordner, in dem `Colonization.exe` liegt.

- **Steam:** In der Bibliothek Rechtsklick auf Colonization → **Verwalten → Lokale Dateien durchsuchen**.
- **GOG:** Im GOG-Galaxy-Menü des Spiels → **Installation verwalten → Ordner anzeigen**.

Darin gibt es (oder du legst an) einen Ordner **`Mods`**.

## 3. Entpacken

1. Gibt es schon `Mods\ButThePeople`, diesen Ordner umbenennen (z. B. `ButThePeople-alt`) oder löschen.
2. Das Zip so in `Mods` entpacken, dass am Ende diese Datei existiert:
   `…\Mods\ButThePeople\Assets\CvGameCoreDLL.dll`
   Liegt sie eine Ebene tiefer (`Mods\ButThePeople\ButThePeople\…`), den inneren Ordner eine Ebene nach oben schieben.

## 4. Einmal `setup.bat` ausführen

Im Ordner `Mods\ButThePeople` doppelt auf **`setup.bat`** klicken. Das Skript kopiert zwei Hilfs-DLLs neben `Colonization.exe` und meldet „Installation complete“. Warnt Windows (SmartScreen), auf **Weitere Informationen → Trotzdem ausführen** klicken.

## 5. Spiel mit der Mod starten

1. Colonization starten.
2. Im Hauptmenü **Erweitert → Mod laden** → **ButThePeople** wählen. Das Spiel startet neu und lädt die Mod (das dauert etwas).
3. Kurztest: **Einzelspieler → Eigenes Spiel**, Spielgeschwindigkeit „Casual S“ und Schwierigkeit „Casual“ sind auswählbar. Dann wieder zurück ins Hauptmenü.

## 6. Verbindung über das Internet (nur wenn ihr nicht zusammensitzt)

Beim LAN-Abend hängen alle Rechner im selben Netzwerk: Dann diesen Schritt überspringen, nur die Firewall-Frage (Punkt 4) mit **Zugriff zulassen** beantworten.

Die alte Internet-Lobby des Spiels gibt es nicht mehr. Am einfachsten ist ein **virtuelles LAN**:

1. **Radmin VPN** von <https://www.radmin-vpn.com> installieren (kostenlos).
2. **wajo** legt ein Netzwerk an (**Netzwerk → Neues Netzwerk erstellen**) und schickt dir Name und Passwort.
3. Du trittst bei (**Netzwerk → Einem bestehenden Netzwerk beitreten**). Ihr seht euch beide grün in der Liste.
4. Fragt Windows beim ersten Spielstart nach der Firewall: **Zugriff zulassen** (private Netzwerke).

Eine direkte Verbindung über IP-Adresse bietet Colonization nicht an (das Menü hat nur LAN, Internet, Heißer Stuhl und E-Mail). Deshalb braucht es das virtuelle LAN.

## 7. Partie starten

- **wajo (Gastgeber):** **Mehrspieler → LAN-Spiele → Neues Spiel**, Einstellungen nach dem Blatt „Einstellungen für die LAN (4 Spieler, Koop)“ in `MEHRSPIELER.md` (kurz: Karte „Casual_Faire_Streifen“, Streifengröße Mittel, Größe Klein, Casual M für einen langen Abend, Option „Kleineres Königliches Expeditionskorps“), Plätze für Mitspieler auf „Menschlich“, nicht gebrauchte Plätze auf „Geschlossen“. **Simultanrunden** unter den Mehrspieler-Optionen ankreuzen: Sie sind nicht voreingestellt.
- **Du:** **Mehrspieler → LAN-Spiele**, das Spiel von wajo erscheint in der Liste → beitreten, Nation wählen, Schwierigkeit **„Casual (am leichtesten)“** selbst einstellen, **Bereit**.
- Mit angekreuzten Simultanrunden zieht ihr gleichzeitig. Wer fertig ist, beendet die Runde; weiter geht es, wenn alle fertig sind.
- Speichern macht der Gastgeber (Strg+S). Zum Weiterspielen lädt er unter **Mehrspieler → LAN-Spiele → Spiel laden**, die anderen treten bei.

## 8. Im Spiel zurechtfinden

- **Lagebild** links oben: nächste Schritte, Hinweise nach Dringlichkeit und Ratschläge. Knöpfe wie „bauen“ und „einrichten“ erledigen den Vorschlag direkt. `[-]` klappt es auf eine Zeile zu, `[+]` wieder auf; „Hintergrund“ macht es durchscheinend oder unsichtbar.
- **Grünes Feld** = Vorschlag für die Hauptstadt, **graue Kreise** = weitere Kolonien, **gelbe Kreise** (erste 5 Runden) = alle guten Plätze. Sprecht kurz ab, wer wohin siedelt.
- Die ersten Handgriffe und Tasten auf einer Seite: `SCHNELLSTART.md`.
- Was die Mod gegenüber dem Original ändert: `WAS-IST-NEU.md`.

## 9. Neue Version

wajo sagt Bescheid, wenn es eine neue Version gibt (zum Beispiel `casual-v0.16`).

**Automatisch (ab Version 0.8.1):** Spiel beenden, im Ordner `Mods\ButThePeople` doppelt auf **`Casual-Update.bat`** klicken. Das Fenster zeigt die installierte und die neueste Version und fragt, ob es aktualisieren soll. Es lädt das Paket, sichert die alte Version als `Mods\ButThePeople-v0.8` (nur die letzte Sicherung bleibt), entpackt die neue, kopiert die Hilfs-DLLs wie `setup.bat` und kann danach das Spiel starten.

- Eine bestimmte Version, z. B. zurück zu 0.8.1: Eingabeaufforderung im Mod-Ordner öffnen und `Casual-Update.bat -Version 0.8.1` eingeben.
- Startet das Spiel danach ohne Mod: im Hauptmenü **Erweitert → Mod laden → ButThePeople**.
- Der Updater braucht etwa 4 GB freien Platz, solange er arbeitet.

**Von Hand:** Spiel beenden, alten Ordner `Mods\ButThePeople` löschen oder umbenennen (z. B. `ButThePeople-0.8`), Schritte 1 bis 4 mit der neuen Version wiederholen. Version 0.8 hat noch keinen Updater: Von 0.8 auf 0.8.1 also einmal von Hand.

- Alle wechseln zusammen, am besten zwischen zwei Spielabenden.
- Spielstände einer älteren Version lassen sich meist weiter laden, aber nur, wenn **alle** dieselbe neue Version haben. wajo sagt dazu, ob ein Spielstand mitkommt.
- Zurück zur alten Version: deren Zip liegt weiter auf der Seite.

## Wenn etwas nicht klappt

| Problem | Lösung |
| --- | --- |
| Mod fehlt in „Mod laden“ | Ordner prüfen: `Mods\ButThePeople\Assets\CvGameCoreDLL.dll` muss existieren. |
| Fehler über fehlende DLL beim Start | `setup.bat` (Schritt 4) noch einmal ausführen. |
| Spiel von wajo nicht in der LAN-Liste | Im selben Raum: alle im selben Netzwerk (nicht Gast-WLAN)? Über das Internet: Radmin VPN: beide grün im selben Netz? Firewall für `Colonization.exe` erlaubt? Ein Neustart des Spiels hilft oft. |
| Beitritt abgelehnt oder „Out of Sync“ | Version vergleichen, gleiches Zip neu entpacken. Bei „Out of Sync“ mitten im Spiel: speichern, neu laden. |
| Etwas anderes | Ordner `Dokumente\My Games\Civilization IV Colonization\Logs` (vor allem `PythonErr.log`) an wajo schicken. |

Weitere Details für den Gastgeber: `MEHRSPIELER.md`.
