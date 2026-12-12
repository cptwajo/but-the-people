# Recherche: Colonization-Landschaft

Stand: 12.12.2026.

## Rechtslage

- **Sid Meier's Colonization (1994)** ist nicht gemeinfrei. Die Rechte liegen bei Take-Two/2K. „Abandonware“-Angebote sind nicht legal.
- **FreeCol** (freecol.org) ist ein freier Nachbau (GPL, Java) mit eigenem Code und eigener Grafik.
- **Civilization IV: Colonization (2008)** ist kommerziell. Firaxis hat das SDK veröffentlicht, also den C++-Quellcode der Spiellogik-DLL. Darauf bauen alle großen Mods auf. Wer die Mods spielen will, braucht das Originalspiel. Der Mac-Port ist 32-Bit und läuft auf aktuellem macOS nicht; gespielt wird daher unter Windows.

## Mods für Civ IV: Colonization

| Mod | Stand | Charakter |
| --- | --- | --- |
| We The People (WTP) | aktiv, Release 4.2.1 | Mega-Mod, Nachfolger von Religion and Revolution |
| Religion and Revolution (RaR) | eingestellt, 2.7 | Vorgänger von WTP |
| The Authentic Colonization (TAC) | alt | nah am Original-Spielgefühl, Basis von RaR |
| Age of Discovery II | abgeschlossen, 1.12 (2009) | Piraten, Tortuga, Ereignisse |
| **But The People (BTP)** | aktiv seit Juni 2025; Master-Snapshot vom 20.10.2026 | Abspaltung von WTP mit 26 Waren weniger; **unsere Basis** |

Was die großen Mods ändern:

- **TAC:** Rebellion und Unabhängigkeit ausgebaut, bessere KI, mehr Tiefe beim Europahandel.
- **RaR:** viele Waren und Produktionsketten, Religion, Ereignisse, Handel mit Afrika und Port Royal, Söldner, Festungen.
- **WTP 4.1/4.2:** neue Gelände und Ressourcen, Kriegsgefangene, Einwanderung neu, Schifffahrt eingeschränkt, 44 neue Ereignisse (4.2), Binnenmarkt folgt Europapreisen, Export-Berater, wählbare Bewegungsregeln.
- **BTP:** entfernt u. a. Silber, Ziegen, Flachs, Milch, Kakao, Reis, Seile, Gummi; Ziel ist Wartbarkeit und weniger Ballast.

## Befunde im BTP-Code (Commit 05be9857, 20.10.2026)

| Thema | Stelle | Ist-Wert |
| --- | --- | --- |
| Spielgeschwindigkeiten | `Assets/XML/GameInfo/CIV4GameSpeedInfo.xml` | Normal 300, Schnell 225, Episch 600 Runden; Buildup-Modus |
| Europa-Überfahrt | `Assets/XML/GameInfo/CIV4EuropeInfo.xml` | Osten 2, Westen 4, Norden 2, Süden 4 Runden |
| Leichteste Schwierigkeit | `CIV4HandicapInfo.xml` `HANDICAP_PILGRIM` | 1000 Gold, keine zusätzlichen Starteinheiten |
| Marktkopplung | `GlobalDefinesAlt.xml` `EUROPE_MARKET_CORRELATION_PERCENT` | 25 |
| Preislogik | `CvPlayer::doPrices`, `CvGame::changeYieldBoughtTotal` | jeder König eigene Preise, Kopplung über obigen Wert |
| Lernen durch Arbeit | `GlobalDefinesAlt.xml` `LBD_*` | Vorlauf 30 Runden, Grundchance 30 |
| Spieloptionen | `CIV4GameOptionInfos.xml`; Enum in `CvEnums.h` | 20 Optionen, u. a. `LEAD_ANY_CIV`, `REDUCED_REF`, `NO_EVENTS` (alle aus) |
| Kartengrößen | `CIV4WorldInfo.xml` | Tiny 22×36 bis Gigantic; Standard 40×64 |
| Waren | `Assets/XML/Terrain/CIV4YieldInfos.xml` | 73 Einträge, davon 63 Handelswaren; in 32 C++-Dateien referenziert |
| Ereignisse | `Assets/XML/Events/` | 467 Auslöser, 1164 Ereignisse |
| Spielerlimit | `CvDefines.h` `MAX_PLAYERS` | 49 (Europäer, Ureinwohner, Könige, Tiere, Kirche) |
| Build | `.github/workflows/build.yml` | Windows-Runner, Compiler aus `We-the-People-civ4col-mod/Compiler`, Strawberry Perl, `perl compile.pl` |

## Quellen

- https://github.com/But-The-People/but-the-people
- https://forums.civfanatics.com/threads/but-the-people-reduced-complexity-fork.698674/
- https://github.com/We-the-People-civ4col-mod/Mod/releases
- https://github.com/We-the-People-civ4col-mod/Mod/wiki/How-to-play-the-development-version
- https://www.civfanatics.com/2023/10/23/colonization-new-release-of-megamod-we-the-people/
- https://www.moddb.com/downloads/religion-and-revolution-27
- https://www.moddb.com/mods/age-of-discovery-ii
- https://forums.civfanatics.com/threads/important-for-all-steam-users-follow-these-instructions-to-play-wtp-without-bugs.674675/
