# names_apply.py [MOD_ROOT]
# Casual 1.0 (plan G9): fixes names and help texts that still talk about goods, professions, units or
# buildings that are gone, or that are wrong German.
# Changes only the text inside <English> / <German> of the listed tags, in whatever file under
# Assets/XML/Text holds them (a missing <German> is added after <English>). Repeatable: a second run
# changes nothing.
#   FIX:      tag -> (English or None, German or None): whole text
#   SECTION:  tag -> (English or None, German or None): only the part after "Strategy :" / "Strategie :"
#             up to "Background :" / "Hintergrund :" (the historical background stays)
#   SUB:      tag -> [(lang 'EN'/'DE', old, new), ...]: replace a passage; skipped once it is done
#   ADD:      tag -> (English, German): new text in CIV4GameText_Colonization_utf8.xml if no file has the tag
import sys, os, re, glob

root = sys.argv[1] if len(sys.argv) > 1 else '.'
text_dir = os.path.join(root, 'Assets', 'XML', 'Text')

# Casual 0.40: units and professions were merged after this script (units_apply.py). Its texts still name
# light artillery, town guards and preachers, so a rerun would bring them back.
if '--force' not in sys.argv:
	sys.exit('names_apply.py is history since 0.40: it would bring back texts about removed units (--force to run it anyway)')

# tag: (English or None to keep, German or None to keep)
FIX = {
	'TXT_KEY_PROFESSION_GOLD_MINER': ('Miner (Silver):Miners (Silver)', 'Schürfer (Silber):Schürfer (Silber)'),
	'TXT_KEY_PROFESSION_FESTIVE_CLOTHES_TAILOR': (None, 'Schneider (Festliche Kleidung):Schneider (Festliche Kleidung)'),
	'TXT_KEY_PROFESSION_BAKER_BARLEY': ('Baker:Bakers', 'Bäcker:Bäcker'),
	'TXT_KEY_PROFESSION_LEATHER_PADDER_COATS_DOWNS': ('Upholsterer (Coats):Upholsterers (Coats)', 'Polsterer (Mäntel):Polsterer (Mäntel)'),
	'TXT_KEY_PROFESSION_PADDED_FURNITURE_MAKER_DOWNS': ('Upholsterer (Furniture):Upholsterers (Furniture)', 'Polsterer (Möbel):Polsterer (Möbel)'),
	'TXT_KEY_PROFESSION_FUR_TRADER': (None, 'Kürschner:Kürschner'),
	'TXT_KEY_PROFESSION_RANCHER': ('Horse Breeder:Horse Breeders', 'Pferdezüchter:Pferdezüchter'),
	'TXT_KEY_PROFESSION_COLONIST': (None, 'Kolonist:Kolonisten'),
	'TXT_KEY_UNIT_FUR_TRADER': ('Master Furrier:Master Furriers', 'Kürschnermeister:Kürschnermeister'),
	'TXT_KEY_UNIT_LEATHER_TAYLOR': ('Master Upholsterer:Master Upholsterers', 'Polsterermeister:Polsterermeister'),
	'TXT_KEY_UNIT_SPICE_TRADER': ('Master Silversmith:Master Silversmiths', 'Silberschmiedemeister:Silberschmiedemeister'),
	'TXT_KEY_UNIT_RANCHER': ('Expert Horse Breeder:Expert Horse Breeders', 'Erfahrener Pferdezüchter:Erfahrene Pferdezüchter'),
	'TXT_KEY_UNIT_DOCTOR': (None, 'Angesehener Arzt:Angesehene Ärzte'),
	'TXT_KEY_UNIT_NATIVE': (None, 'Ureinwohner:Ureinwohner'),
	'TXT_KEY_UNIT_CARRIER': (None, 'Conestoga-Wagen:Conestoga-Wagen'),
	'TXT_KEY_UNIT_CARAVEL': (None, 'Karavelle:Karavellen'),
	'TXT_KEY_UNIT_MERCHANTMAN': (None, 'Handelsschiff:Handelsschiffe'),
	'TXT_KEY_BUILDING_TOBACCONIST_HOUSE': ("Tobacconist's House", 'Haus des Tabakhändlers'),
	'TXT_KEY_BUILDING_TOBACCONIST_SHOP': ("Tobacconist's Shop", 'Tabakladen'),
	'TXT_KEY_BUILDING_CIGAR_FACTORY': ('Cigar Factory', 'Zigarrenfabrik'),
	'TXT_KEY_BUILDING_HORSE_MARKET': ('Grand Horse Market', 'Großer Pferdemarkt'),
	'TXT_KEY_BUILDING_MINSTER': (None, 'Kathedrale des Erzbischofs'),
	'TXT_KEY_BUILDING_LEATHER_PADDER_HOUSE': ("Upholsterer's House", 'Haus des Polsterers'),
	'TXT_KEY_BUILDING_LEATHER_PADDER_SHOP': ('Upholstery', 'Polsterei'),
	'TXT_KEY_BUILDING_LEATHER_PADDER_FACTORY': ('Upholstery Works', 'Polstermanufaktur'),
}


SECTION = {}
SUB = {}
ADD = {}

# ---------------------------------------------------------------- help texts after the 0.10 economy (24 goods)
# Strategy part of the Civilopedia entries of goods; the background stays.
SECTION = {
	'TXT_KEY_YIELD_BAKERY_GOODS_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Provisions[COLOR_REVERT] are baked from [LINK=YIELD_FOOD]food[\LINK] by colonists in the [LINK=PROFESSION_BAKER_BARLEY]baker[\LINK] profession in the [LINK=BUILDING_BAKER_HOUSE]baker's house[\LINK] or one of its upgrades. [LINK=UNIT_BAKER]Master bakers[\LINK] bake twice as much.[NEWLINE][NEWLINE]On normal game speed pioneers and missionaries need 50 provisions, scouts and town guards 20.",
		r"[COLOR_HIGHLIGHT_TEXT]Proviant[COLOR_REVERT] backt ein Kolonist im Beruf [LINK=PROFESSION_BAKER_BARLEY]Bäcker[\LINK] im [LINK=BUILDING_BAKER_HOUSE]Haus des Bäckers[\LINK] oder dessen Ausbaustufen aus [LINK=YIELD_FOOD]Nahrung[\LINK]. [LINK=UNIT_BAKER]Bäckermeister[\LINK] backen doppelt so viel.[NEWLINE][NEWLINE]Bei normaler Spielgeschwindigkeit brauchen Pioniere und Missionare je 50 Proviant, Späher und Stadtwachen je 20."),
	'TXT_KEY_YIELD_BEER_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Beer[COLOR_REVERT] is brewed from [LINK=YIELD_FOOD]food[\LINK] by colonists in the [LINK=PROFESSION_BREWER]brewer[\LINK] profession in the [LINK=BUILDING_BREWERS_HOUSE]brewer's house[\LINK] or one of its upgrades. [LINK=UNIT_BREWER]Master brewers[\LINK], who can be hired in Europe, brew twice as much.",
		r"[COLOR_HIGHLIGHT_TEXT]Bier[COLOR_REVERT] braut ein Kolonist im Beruf [LINK=PROFESSION_BREWER]Bierbrauer[\LINK] im [LINK=BUILDING_BREWERS_HOUSE]Haus des Brauers[\LINK] oder dessen Ausbaustufen aus [LINK=YIELD_FOOD]Nahrung[\LINK]. [LINK=UNIT_BREWER]Braumeister[\LINK], die man in Europa anwerben kann, brauen doppelt so viel."),
	'TXT_KEY_YIELD_CANNONS_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Cannons[COLOR_REVERT] are cast from [LINK=YIELD_TOOLS]tools[\LINK] by colonists in the [LINK=PROFESSION_CANNONSMITH]cannonsmith[\LINK] profession in the [LINK=BUILDING_ARMORY]armoury[\LINK] or one of its upgrades. [LINK=UNIT_GUNSMITH]Master gunsmiths[\LINK] make twice as many.[NEWLINE][NEWLINE]Cannons equip [LINK=PROFESSION_LIGHT_ARTILLERY]artillery[\LINK], the strongest units against settlements. Buildings and ships no longer need cannons: they cost only production and tools.[PARAGRAPH:2]For more information, see [LINK=CONCEPT_GUNS]Guns and Cannons[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Kanonen[COLOR_REVERT] gießt ein Kolonist im Beruf [LINK=PROFESSION_CANNONSMITH]Stückgießer[\LINK] in der [LINK=BUILDING_ARMORY]Waffenkammer[\LINK] oder deren Ausbaustufen aus [LINK=YIELD_TOOLS]Eisenwaren[\LINK]. [LINK=UNIT_GUNSMITH]Büchsenmeister[\LINK] schaffen doppelt so viel.[NEWLINE][NEWLINE]Kanonen rüsten [LINK=PROFESSION_LIGHT_ARTILLERY]Artillerie[\LINK] aus, die stärkste Truppe gegen Siedlungen. Gebäude und Schiffe brauchen keine Kanonen mehr; sie kosten nur Produktion und Eisenwaren.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_GUNS]Schusswaffen und Kanonen[\LINK]."),
	'TXT_KEY_YIELD_CLOTH_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Cloth[COLOR_REVERT] is woven from [LINK=YIELD_COTTON]cotton[\LINK] by colonists in the [LINK=PROFESSION_WEAVER]weaver[\LINK] profession in the [LINK=BUILDING_WEAVERS_HOUSE]weaver's house[\LINK] or one of its upgrades. [LINK=UNIT_WEAVER]Master weavers[\LINK], who can be hired in Europe, weave twice as much.[NEWLINE][NEWLINE]Cloth sells well on its own and is the raw material for [LINK=YIELD_FESTIVE_CLOTHES]formal clothes[\LINK]; together with [LINK=YIELD_COATS]coats[\LINK] it makes [LINK=YIELD_PADDED_LEATHER_COATS]lined coats[\LINK], together with [LINK=YIELD_FURNITURE]furniture[\LINK] it makes [LINK=YIELD_PADDED_FURNITURE]upholstered furniture[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Stoffe[COLOR_REVERT] webt ein Kolonist im Beruf [LINK=PROFESSION_WEAVER]Weber[\LINK] im [LINK=BUILDING_WEAVERS_HOUSE]Haus des Webers[\LINK] oder dessen Ausbaustufen aus [LINK=YIELD_COTTON]Baumwolle[\LINK]. [LINK=UNIT_WEAVER]Meister-Weber[\LINK], die man in Europa anwerben kann, weben doppelt so viel.[NEWLINE][NEWLINE]Stoffe verkaufen sich gut und sind der Rohstoff für [LINK=YIELD_FESTIVE_CLOTHES]Festliche Kleidung[\LINK]; mit [LINK=YIELD_COATS]Pelzmänteln[\LINK] werden daraus [LINK=YIELD_PADDED_LEATHER_COATS]Gefütterte Mäntel[\LINK], mit [LINK=YIELD_FURNITURE]Möbeln[\LINK] werden daraus [LINK=YIELD_PADDED_FURNITURE]Polstermöbel[\LINK]."),
	'TXT_KEY_YIELD_COTTON_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Cotton[COLOR_REVERT] is grown by colonists in the [LINK=PROFESSION_COTTON_PLANTER]cotton planter[\LINK] profession on flat [LINK=TERRAIN_PLAINS]prairie[\LINK]. Plots with the [LINK=BONUS_COTTON]cotton[\LINK] bonus and a [LINK=IMPROVEMENT_PLANTATION]plantation[\LINK] give the most. [LINK=UNIT_COTTON_PLANTER]Expert cotton planters[\LINK] can be trained in Native villages.[NEWLINE][NEWLINE]Cotton is woven into [LINK=YIELD_CLOTH]cloth[\LINK], which in turn becomes [LINK=YIELD_FESTIVE_CLOTHES]formal clothes[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Baumwolle[COLOR_REVERT] baut ein Kolonist im Beruf [LINK=PROFESSION_COTTON_PLANTER]Baumwollpflanzer[\LINK] im Flachland der [LINK=TERRAIN_PLAINS]Prärie[\LINK] an. Felder mit der Bonusressource [LINK=BONUS_COTTON]Baumwolle[\LINK] und einer [LINK=IMPROVEMENT_PLANTATION]Plantage[\LINK] bringen am meisten. [LINK=UNIT_COTTON_PLANTER]Erfahrene Baumwollpflanzer[\LINK] bilden die Ureinwohner aus.[NEWLINE][NEWLINE]Aus Baumwolle werden [LINK=YIELD_CLOTH]Stoffe[\LINK] gewebt und daraus [LINK=YIELD_FESTIVE_CLOTHES]Festliche Kleidung[\LINK]."),
	'TXT_KEY_YIELD_FESTIVE_CLOTHES_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Formal clothes[COLOR_REVERT] are made from [LINK=YIELD_CLOTH]cloth[\LINK] by colonists in the [LINK=PROFESSION_FESTIVE_CLOTHES_TAILOR]tailor[\LINK] profession in the [LINK=BUILDING_TAILOR_HOUSE]tailor's house[\LINK] or one of its upgrades. [LINK=UNIT_CLOTH_TAYLOR]Master tailors[\LINK], who can be hired in Europe, make twice as much.",
		r"[COLOR_HIGHLIGHT_TEXT]Festliche Kleidung[COLOR_REVERT] näht ein Kolonist im Beruf [LINK=PROFESSION_FESTIVE_CLOTHES_TAILOR]Schneider[\LINK] im [LINK=BUILDING_TAILOR_HOUSE]Haus des Schneiders[\LINK] oder dessen Ausbaustufen aus [LINK=YIELD_CLOTH]Stoffen[\LINK]. [LINK=UNIT_CLOTH_TAYLOR]Schneidermeister[\LINK], die man in Europa anwerben kann, schaffen doppelt so viel."),
	'TXT_KEY_YIELD_HORSES_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Horses[COLOR_REVERT] are bred on open or lightly wooded flatland ([LINK=TERRAIN_SAVANNAH]savanna[\LINK], [LINK=TERRAIN_GRASS]grassland[\LINK], [LINK=TERRAIN_PLAINS_FERTILE]plains[\LINK], [LINK=TERRAIN_PLAINS]prairie[\LINK]) by colonists in the [LINK=PROFESSION_RANCHER]horse breeder[\LINK] profession; plots with the [LINK=BONUS_HORSES]horses[\LINK] bonus are best. [LINK=IMPROVEMENT_PASTURE]Pastures[\LINK] and [LINK=UNIT_RANCHER]expert horse breeders[\LINK] raise the output; [LINK=BUILDING_STABLE]stables[\LINK] (+20%), [LINK=BUILDING_RANCH]large stables[\LINK] (+25%) and the [LINK=BUILDING_HORSE_MARKET]Grand Horse Market[\LINK] (+50%) add to it.[NEWLINE][NEWLINE]Horses equip [LINK=PROFESSION_SCOUT]scouts[\LINK], [LINK=PROFESSION_DRAGOON]dragoons[\LINK], cavalry and [LINK=PROFESSION_SETTLER]settlers[\LINK].[NEWLINE][NEWLINE][COLOR_HIGHLIGHT_TEXT]NOTE:[COLOR_REVERT] Horses can only be bred in a colony that already has some horses. Otherwise bring a few from Europe or another colony first.[PARAGRAPH:2]For more information, see [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Breeding Horses[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Pferde[COLOR_REVERT] züchtet ein Kolonist im Beruf [LINK=PROFESSION_RANCHER]Pferdezüchter[\LINK] auf offenem oder leicht bewachsenem Flachland ([LINK=TERRAIN_SAVANNAH]Savanne[\LINK], [LINK=TERRAIN_GRASS]Grasland[\LINK], [LINK=TERRAIN_PLAINS_FERTILE]Ebene[\LINK], [LINK=TERRAIN_PLAINS]Prärie[\LINK]); Felder mit der Bonusressource [LINK=BONUS_HORSES]Pferde[\LINK] sind am besten. [LINK=IMPROVEMENT_PASTURE]Ranches[\LINK] und [LINK=UNIT_RANCHER]Erfahrene Pferdezüchter[\LINK] erhöhen den Ertrag; [LINK=BUILDING_STABLE]Stallungen[\LINK] (+20 %), [LINK=BUILDING_RANCH]Große Stallungen[\LINK] (+25 %) und der [LINK=BUILDING_HORSE_MARKET]Große Pferdemarkt[\LINK] (+50 %) legen noch etwas drauf.[NEWLINE][NEWLINE]Pferde brauchen [LINK=PROFESSION_SCOUT]Späher[\LINK], [LINK=PROFESSION_DRAGOON]Dragoner[\LINK], Kavallerie und [LINK=PROFESSION_SETTLER]Siedlungsgründer[\LINK] als Ausrüstung.[NEWLINE][NEWLINE][COLOR_HIGHLIGHT_TEXT]HINWEIS:[COLOR_REVERT] Pferde vermehren sich nur in einer Kolonie, in der schon einige Pferde sind. Sonst zuerst ein paar aus Europa oder einer anderen Kolonie holen.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Pferdezucht[\LINK]."),
	'TXT_KEY_YIELD_LUMBER_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Lumber[COLOR_REVERT] is cut on any plot with trees by colonists in the [LINK=PROFESSION_LUMBERJACK]lumberjack[\LINK] profession. [LINK=IMPROVEMENT_LODGE]Lodges[\LINK], [LINK=IMPROVEMENT_LUMBERJACK_CAMP]lumberjack camps[\LINK] and [LINK=UNIT_LUMBERJACK]expert lumberjacks[\LINK] raise the output. A [LINK=PROFESSION_PIONEER]pioneer[\LINK] who clears a forest also brings some lumber to the nearest colony.[NEWLINE][NEWLINE]Carpenters turn lumber into [LINK=YIELD_HAMMERS]production[\LINK] for buildings and units, and furniture makers turn it into [LINK=YIELD_FURNITURE]furniture[\LINK]. Settlers also need some lumber.",
		r"[COLOR_HIGHLIGHT_TEXT]Holz[COLOR_REVERT] schlägt ein Kolonist im Beruf [LINK=PROFESSION_LUMBERJACK]Holzfäller[\LINK] auf jedem Feld mit Bäumen. [LINK=IMPROVEMENT_LODGE]Holzfällerhütten[\LINK], [LINK=IMPROVEMENT_LUMBERJACK_CAMP]Holzfällercamps[\LINK] und [LINK=UNIT_LUMBERJACK]Erfahrene Holzfäller[\LINK] erhöhen den Ertrag. Ein [LINK=PROFESSION_PIONEER]Pionier[\LINK], der Wald rodet, bringt der nächsten Kolonie ebenfalls etwas Holz.[NEWLINE][NEWLINE]Zimmerleute machen aus Holz [LINK=YIELD_HAMMERS]Produktion[\LINK] für Gebäude und Einheiten, Möbelschreiner machen daraus [LINK=YIELD_FURNITURE]Möbel[\LINK]. Auch Siedlungsgründer brauchen etwas Holz."),
	'TXT_KEY_YIELD_MUSKETS_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Guns[COLOR_REVERT] are made from [LINK=YIELD_TOOLS]tools[\LINK] by colonists in the [LINK=PROFESSION_GUNSMITH]gunsmith[\LINK] profession in the [LINK=BUILDING_ARMORY]armoury[\LINK] or one of its upgrades. [LINK=UNIT_GUNSMITH]Master gunsmiths[\LINK], who can be hired in Europe, make twice as many.[NEWLINE][NEWLINE]All strong military professions need guns: militia, line infantry, dragoons and cavalry.[NEWLINE][NEWLINE]Guns are expensive in Europe, and Natives pay even more for them. But armed Natives raid much harder, so think about whom you sell them to![PARAGRAPH:2]For more information, see [LINK=CONCEPT_GUNS]Guns and Cannons[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Schusswaffen[COLOR_REVERT] fertigt ein Kolonist im Beruf [LINK=PROFESSION_GUNSMITH]Büchsenmacher[\LINK] in der [LINK=BUILDING_ARMORY]Waffenkammer[\LINK] oder deren Ausbaustufen aus [LINK=YIELD_TOOLS]Eisenwaren[\LINK]. [LINK=UNIT_GUNSMITH]Büchsenmeister[\LINK], die man in Europa anwerben kann, schaffen doppelt so viel.[NEWLINE][NEWLINE]Alle starken Militärberufe brauchen Schusswaffen: Miliz, Linieninfanterie, Dragoner und Kavallerie.[NEWLINE][NEWLINE]In Europa sind Schusswaffen teuer, und die Ureinwohner zahlen noch mehr dafür. Bewaffnete Ureinwohner überfallen aber auch viel härter; überlegen Sie also, wem Sie Waffen verkaufen.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_GUNS]Schusswaffen und Kanonen[\LINK]."),
	'TXT_KEY_YIELD_PADDED_FURNITURE_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Upholstered furniture[COLOR_REVERT] is made from [LINK=YIELD_FURNITURE]furniture[\LINK] and [LINK=YIELD_CLOTH]cloth[\LINK] by colonists in the [LINK=PROFESSION_PADDED_FURNITURE_MAKER_DOWNS]upholsterer (furniture)[\LINK] profession in the [LINK=BUILDING_FURNITURE_MAKERS_HOUSE]cabinetmaker's house[\LINK] or one of its upgrades. [LINK=UNIT_FURNITURE_MAKER]Master cabinetmakers[\LINK] make twice as much.",
		r"[COLOR_HIGHLIGHT_TEXT]Polstermöbel[COLOR_REVERT] fertigt ein Kolonist im Beruf [LINK=PROFESSION_PADDED_FURNITURE_MAKER_DOWNS]Polsterer (Möbel)[\LINK] im [LINK=BUILDING_FURNITURE_MAKERS_HOUSE]Haus des Möbelmachers[\LINK] oder dessen Ausbaustufen aus [LINK=YIELD_FURNITURE]Möbeln[\LINK] und [LINK=YIELD_CLOTH]Stoffen[\LINK]. [LINK=UNIT_FURNITURE_MAKER]Schreinermeister[\LINK] schaffen doppelt so viel."),
	'TXT_KEY_YIELD_TOOLS_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Tools[COLOR_REVERT] are made from [LINK=YIELD_ORE]ore[\LINK] by colonists in the [LINK=PROFESSION_BLACKSMITH]toolsmith[\LINK] profession in the [LINK=BUILDING_BLACKSMITH_HOUSE]blacksmith's house[\LINK] or one of its upgrades. [LINK=UNIT_BLACKSMITH]Master blacksmiths[\LINK], who can be hired in Europe, make twice as many.[NEWLINE][NEWLINE]Tools are the key good of the colonies: buildings, ships and wagons cost only production and tools, [LINK=PROFESSION_PIONEER]pioneers[\LINK] and settlers need them, gunsmiths and cannonsmiths turn them into [LINK=YIELD_MUSKETS]guns[\LINK] and [LINK=YIELD_CANNONS]cannons[\LINK], and silversmiths need them for [LINK=YIELD_LUXURY_GOODS]silverware[\LINK].[PARAGRAPH:2]For more information, see [LINK=CONCEPT_TOOLS]Tools[\LINK]",
		r"[COLOR_HIGHLIGHT_TEXT]Eisenwaren[COLOR_REVERT] schmiedet ein Kolonist im Beruf [LINK=PROFESSION_BLACKSMITH]Werkzeugschmied[\LINK] in der [LINK=BUILDING_BLACKSMITH_HOUSE]Dorfschmiede[\LINK] oder deren Ausbaustufen aus [LINK=YIELD_ORE]Eisenerz[\LINK]. [LINK=UNIT_BLACKSMITH]Meister-Schmiede[\LINK], die man in Europa anwerben kann, schaffen doppelt so viel.[NEWLINE][NEWLINE]Eisenwaren sind die wichtigste Ware der Kolonien: Gebäude, Schiffe und Wagen kosten nur Produktion und Eisenwaren, [LINK=PROFESSION_PIONEER]Pioniere[\LINK] und Siedlungsgründer brauchen sie, Büchsenmacher und Stückgießer machen daraus [LINK=YIELD_MUSKETS]Schusswaffen[\LINK] und [LINK=YIELD_CANNONS]Kanonen[\LINK], und Silberschmiede brauchen sie für [LINK=YIELD_LUXURY_GOODS]Silberwaren[\LINK].[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_TOOLS]Eisenwaren[\LINK]"),
	# improvements and features: only the strategy part
	'TXT_KEY_IMPROVEMENT_FARM_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Farms[COLOR_REVERT] can be built on all flat, unvegetated [LINK=TERRAIN_GRASS]grassland[\LINK], [LINK=TERRAIN_PLAINS]prairie[\LINK], [LINK=TERRAIN_SAVANNAH]savannah[\LINK] and [LINK=TERRAIN_MARSH]marsh[\LINK] terrain. They increase the production of [LINK=YIELD_FOOD]food[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Bauernhöfe[COLOR_REVERT] können auf allem flachen, unbewachsenen [LINK=TERRAIN_GRASS]Grasland[\LINK], [LINK=TERRAIN_PLAINS]Prärie[\LINK]-, [LINK=TERRAIN_SAVANNAH]Savannen[\LINK]- und [LINK=TERRAIN_MARSH]Sumpf[\LINK]gelände gebaut werden. Sie erhöhen den Ertrag an [LINK=YIELD_FOOD]Nahrung[\LINK]."),
	'TXT_KEY_IMPROVEMENT_LARGE_FARM_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Large farms[COLOR_REVERT] are the upgrades of [LINK=IMPROVEMENT_FARM]farms[\LINK]. They increase the production of [LINK=YIELD_FOOD]food[\LINK] even more.",
		r"[COLOR_HIGHLIGHT_TEXT]Große Farmen[COLOR_REVERT] sind die Ausbaustufe des [LINK=IMPROVEMENT_FARM]Bauernhofs[\LINK]. Sie erhöhen den Ertrag an [LINK=YIELD_FOOD]Nahrung[\LINK] noch weiter."),
	'TXT_KEY_IMPROVEMENT_PASTURE_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Pastures[COLOR_REVERT] can be built on unvegetated terrain that is either flat or hilly, where [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]horses[\LINK] can be bred. They increase the production of [LINK=YIELD_HORSES]horses[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Ranches[COLOR_REVERT] können auf unbewachsenem flachem oder hügeligem Gelände gebaut werden, wo [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Pferde[\LINK] gezüchtet werden können. Sie erhöhen den Ertrag an [LINK=YIELD_HORSES]Pferden[\LINK]."),
	'TXT_KEY_IMPROVEMENT_LARGE_PASTURE_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Large pastures[COLOR_REVERT] are the upgrades of [LINK=IMPROVEMENT_PASTURE]pastures[\LINK]. They increase the production of [LINK=YIELD_HORSES]horses[\LINK] even more.",
		r"[COLOR_HIGHLIGHT_TEXT]Große Ranches[COLOR_REVERT] sind die Ausbaustufe der [LINK=IMPROVEMENT_PASTURE]Ranch[\LINK]. Sie erhöhen den Ertrag an [LINK=YIELD_HORSES]Pferden[\LINK] noch weiter."),
	'TXT_KEY_IMPROVEMENT_PLANTATION_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Plantations[COLOR_REVERT] can be built on all flat [LINK=TERRAIN_GRASS]grassland[\LINK], [LINK=TERRAIN_PLAINS]prairie[\LINK], [LINK=TERRAIN_SAVANNAH]savannah[\LINK] and [LINK=TERRAIN_MARSH]marsh[\LINK] terrain. They greatly increase the production of [LINK=YIELD_COTTON]cotton[\LINK], [LINK=YIELD_SUGAR]sugar[\LINK] and [LINK=YIELD_TOBACCO]tobacco[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Plantagen[COLOR_REVERT] können auf allem flachen [LINK=TERRAIN_GRASS]Grasland[\LINK], [LINK=TERRAIN_PLAINS]Prärie[\LINK]-, [LINK=TERRAIN_SAVANNAH]Savannen[\LINK]- und [LINK=TERRAIN_MARSH]Sumpf[\LINK]gelände gebaut werden. Sie erhöhen den Ertrag an [LINK=YIELD_COTTON]Baumwolle[\LINK], [LINK=YIELD_SUGAR]Zucker[\LINK] und [LINK=YIELD_TOBACCO]Tabak[\LINK] deutlich."),
	'TXT_KEY_IMPROVEMENT_LARGE_PLANTATION_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Large plantations[COLOR_REVERT] are the upgrades of [LINK=IMPROVEMENT_PLANTATION]plantations[\LINK]. They increase the production of [LINK=YIELD_COTTON]cotton[\LINK], [LINK=YIELD_SUGAR]sugar[\LINK] and [LINK=YIELD_TOBACCO]tobacco[\LINK] even more.",
		r"[COLOR_HIGHLIGHT_TEXT]Große Plantagen[COLOR_REVERT] sind die Ausbaustufe der [LINK=IMPROVEMENT_PLANTATION]Plantage[\LINK]. Sie erhöhen den Ertrag an [LINK=YIELD_COTTON]Baumwolle[\LINK], [LINK=YIELD_SUGAR]Zucker[\LINK] und [LINK=YIELD_TOBACCO]Tabak[\LINK] noch weiter."),
	'TXT_KEY_IMPROVEMENT_LODGE_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Lodges[COLOR_REVERT] can be built in [LINK=FEATURE_FOREST]forests[\LINK], [LINK=FEATURE_LIGHT_FOREST]light forests[\LINK], [LINK=FEATURE_FOREST_TUNDRA]taiga[\LINK] and [LINK=FEATURE_JUNGLE]jungle[\LINK]. They increase the production of [LINK=YIELD_LUMBER]lumber[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Holzfällerhütten[COLOR_REVERT] können in [LINK=FEATURE_FOREST]Laubwald[\LINK], [LINK=FEATURE_LIGHT_FOREST]Buschland[\LINK], [LINK=FEATURE_FOREST_TUNDRA]Nordwald[\LINK] und [LINK=FEATURE_JUNGLE]Dschungel[\LINK] gebaut werden. Sie erhöhen den Ertrag an [LINK=YIELD_LUMBER]Holz[\LINK]."),
	'TXT_KEY_IMPROVEMENT_LUMBERJACK_CAMP_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Lumberjack camps[COLOR_REVERT] are the upgrades of [LINK=IMPROVEMENT_LODGE]lodges[\LINK] in [LINK=FEATURE_FOREST]forests[\LINK], [LINK=FEATURE_LIGHT_FOREST]light forests[\LINK], [LINK=FEATURE_FOREST_TUNDRA]taiga[\LINK] and [LINK=FEATURE_JUNGLE]jungle[\LINK]. They increase the production of [LINK=YIELD_LUMBER]lumber[\LINK] even more.",
		r"[COLOR_HIGHLIGHT_TEXT]Holzfällercamps[COLOR_REVERT] sind die Ausbaustufe der [LINK=IMPROVEMENT_LODGE]Holzfällerhütte[\LINK] in [LINK=FEATURE_FOREST]Laubwald[\LINK], [LINK=FEATURE_LIGHT_FOREST]Buschland[\LINK], [LINK=FEATURE_FOREST_TUNDRA]Nordwald[\LINK] und [LINK=FEATURE_JUNGLE]Dschungel[\LINK]. Sie erhöhen den Ertrag an [LINK=YIELD_LUMBER]Holz[\LINK] noch weiter."),
	'TXT_KEY_IMPROVEMENT_MINE_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Mines[COLOR_REVERT] can be built on all unvegetated hills and peaks, as well as on [LINK=TERRAIN_DESERT]desert[\LINK] terrain. They increase the production of [LINK=YIELD_ORE]ore[\LINK] and [LINK=YIELD_GOLD]silver[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Minen[COLOR_REVERT] können auf allen unbewachsenen Hügeln und Bergen sowie in der [LINK=TERRAIN_DESERT]Wüste[\LINK] gebaut werden. Sie erhöhen den Ertrag an [LINK=YIELD_ORE]Eisenerz[\LINK] und [LINK=YIELD_GOLD]Silber[\LINK]."),
	'TXT_KEY_IMPROVEMENT_DEEP_MINE_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Large mines[COLOR_REVERT] are the upgrades of [LINK=IMPROVEMENT_MINE]mines[\LINK]. They increase the production of [LINK=YIELD_ORE]ore[\LINK] and [LINK=YIELD_GOLD]silver[\LINK] even more.",
		r"[COLOR_HIGHLIGHT_TEXT]Große Minen[COLOR_REVERT] sind die Ausbaustufe der [LINK=IMPROVEMENT_MINE]Mine[\LINK]. Sie erhöhen den Ertrag an [LINK=YIELD_ORE]Eisenerz[\LINK] und [LINK=YIELD_GOLD]Silber[\LINK] noch weiter."),
	'TXT_KEY_IMPROVEMENT_TRAPPER_HUT_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Trapper huts[COLOR_REVERT] can be built in [LINK=FEATURE_FOREST]forests[\LINK], [LINK=FEATURE_LIGHT_FOREST]light forests[\LINK] and [LINK=FEATURE_FOREST_TUNDRA]taiga[\LINK], on [LINK=TERRAIN_TUNDRA]tundra[\LINK] and [LINK=TERRAIN_SNOW]permafrost[\LINK], and on plots with the [LINK=BONUS_BISON]bison[\LINK] bonus. They increase the production of [LINK=YIELD_FUR]fur[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Jagdhütten[COLOR_REVERT] können in [LINK=FEATURE_FOREST]Laubwald[\LINK], [LINK=FEATURE_LIGHT_FOREST]Buschland[\LINK] und [LINK=FEATURE_FOREST_TUNDRA]Nordwald[\LINK], auf [LINK=TERRAIN_TUNDRA]Tundra[\LINK] und [LINK=TERRAIN_SNOW]Permafrost[\LINK] sowie auf Feldern mit der Bonusressource [LINK=BONUS_BISON]Bison[\LINK] gebaut werden. Sie erhöhen den Ertrag an [LINK=YIELD_FUR]Fellen[\LINK]."),
	'TXT_KEY_IMPROVEMENT_TRAPPER_CAMP_PEDIA': (
		r"[COLOR_HIGHLIGHT_TEXT]Trapper camps[COLOR_REVERT] are the upgrades of [LINK=IMPROVEMENT_TRAPPER_HUT]trapper huts[\LINK]. They increase the production of [LINK=YIELD_FUR]fur[\LINK] even more.",
		r"[COLOR_HIGHLIGHT_TEXT]Trappercamps[COLOR_REVERT] sind die Ausbaustufe der [LINK=IMPROVEMENT_TRAPPER_HUT]Jagdhütte[\LINK]. Sie erhöhen den Ertrag an [LINK=YIELD_FUR]Fellen[\LINK] noch weiter."),
}


# Strategy texts of the workshops: one text per chain, the same for every level
def chain(tags, en, de):
	for t in tags:
		FIX['TXT_KEY_BUILDING_%s_STRATEGY' % t] = (en, de)

chain(('BAKER_HOUSE', 'BAKER_SHOP', 'BAKERY'),
	r"The [LINK=BUILDING_BAKER_HOUSE]baker's house[\LINK], the [LINK=BUILDING_BAKER_SHOP]baker's shop[\LINK] and the [LINK=BUILDING_BAKERY]bakery[\LINK] are the workshops of the [LINK=PROFESSION_BAKER_BARLEY]bakers[\LINK], who bake [LINK=YIELD_BAKERY_GOODS]provisions[\LINK] from [LINK=YIELD_FOOD]food[\LINK]. Each level offers more workplaces, and the bakery adds 50% to the output. [LINK=UNIT_BAKER]Master bakers[\LINK] bake twice as much.",
	r"[LINK=BUILDING_BAKER_HOUSE]Haus des Bäckers[\LINK], [LINK=BUILDING_BAKER_SHOP]Bäckerladen[\LINK] und [LINK=BUILDING_BAKERY]Bäckerei[\LINK] sind die Werkstätten der [LINK=PROFESSION_BAKER_BARLEY]Bäcker[\LINK], die aus [LINK=YIELD_FOOD]Nahrung[\LINK] [LINK=YIELD_BAKERY_GOODS]Proviant[\LINK] backen. Jede Stufe bietet mehr Arbeitsplätze, die Bäckerei legt 50 % auf die Erzeugung drauf. [LINK=UNIT_BAKER]Bäckermeister[\LINK] backen doppelt so viel.")
chain(('BREWERS_HOUSE', 'BREWERY', 'BEER_FACTORY'),
	r"The [LINK=BUILDING_BREWERS_HOUSE]brewer's house[\LINK], the [LINK=BUILDING_BREWERY]brewery[\LINK] and the [LINK=BUILDING_BEER_FACTORY]beer factory[\LINK] are the workshops of the [LINK=PROFESSION_BREWER]brewers[\LINK], who brew [LINK=YIELD_BEER]beer[\LINK] from [LINK=YIELD_FOOD]food[\LINK]. Each level offers more workplaces, and the beer factory adds 50% to the output. [LINK=UNIT_BREWER]Master brewers[\LINK] brew twice as much.",
	r"[LINK=BUILDING_BREWERS_HOUSE]Haus des Brauers[\LINK], [LINK=BUILDING_BREWERY]Brauerei[\LINK] und [LINK=BUILDING_BEER_FACTORY]Bierfabrik[\LINK] sind die Werkstätten der [LINK=PROFESSION_BREWER]Bierbrauer[\LINK], die aus [LINK=YIELD_FOOD]Nahrung[\LINK] [LINK=YIELD_BEER]Bier[\LINK] brauen. Jede Stufe bietet mehr Arbeitsplätze, die Bierfabrik legt 50 % auf die Erzeugung drauf. [LINK=UNIT_BREWER]Braumeister[\LINK] brauen doppelt so viel.")
chain(('FURNITURE_MAKERS_HOUSE', 'FURNITURY', 'FURNITURE_FACTORY'),
	r"The [LINK=BUILDING_FURNITURE_MAKERS_HOUSE]cabinetmaker's house[\LINK], the [LINK=BUILDING_FURNITURY]cabinetmaker's shop[\LINK] and the [LINK=BUILDING_FURNITURE_FACTORY]furniture factory[\LINK] are the workshops for furniture. [LINK=PROFESSION_FURNITURE_MAKER]Furniture makers[\LINK] make [LINK=YIELD_FURNITURE]furniture[\LINK] from [LINK=YIELD_LUMBER]lumber[\LINK]; [LINK=PROFESSION_PADDED_FURNITURE_MAKER_DOWNS]upholsterers (furniture)[\LINK] make [LINK=YIELD_PADDED_FURNITURE]upholstered furniture[\LINK] from furniture and [LINK=YIELD_CLOTH]cloth[\LINK]. Each level offers more workplaces, and the furniture factory adds 50% to both. [LINK=UNIT_FURNITURE_MAKER]Master cabinetmakers[\LINK] make twice as much.",
	r"[LINK=BUILDING_FURNITURE_MAKERS_HOUSE]Haus des Möbelmachers[\LINK], [LINK=BUILDING_FURNITURY]Möbelschreinerei[\LINK] und [LINK=BUILDING_FURNITURE_FACTORY]Möbelfabrik[\LINK] sind die Werkstätten für Möbel. [LINK=PROFESSION_FURNITURE_MAKER]Möbelschreiner[\LINK] machen aus [LINK=YIELD_LUMBER]Holz[\LINK] [LINK=YIELD_FURNITURE]Möbel[\LINK]; [LINK=PROFESSION_PADDED_FURNITURE_MAKER_DOWNS]Polsterer (Möbel)[\LINK] machen aus Möbeln und [LINK=YIELD_CLOTH]Stoffen[\LINK] [LINK=YIELD_PADDED_FURNITURE]Polstermöbel[\LINK]. Jede Stufe bietet mehr Arbeitsplätze, die Möbelfabrik legt auf beides 50 % drauf. [LINK=UNIT_FURNITURE_MAKER]Schreinermeister[\LINK] schaffen doppelt so viel.")
chain(('FUR_TRADERS_HOUSE', 'FUR_TRADING_POST', 'FUR_FACTORY'),
	r"The [LINK=BUILDING_FUR_TRADERS_HOUSE]fur trader's house[\LINK], the [LINK=BUILDING_FUR_TRADING_POST]fur trading post[\LINK] and the [LINK=BUILDING_FUR_FACTORY]coat factory[\LINK] are the workshops of the [LINK=PROFESSION_FUR_TRADER]coat makers[\LINK], who make [LINK=YIELD_COATS]coats[\LINK] from [LINK=YIELD_FUR]fur[\LINK]. Each level offers more workplaces, and the coat factory adds 50% to the output. [LINK=UNIT_FUR_TRADER]Master furriers[\LINK] make twice as much. Coats and [LINK=YIELD_CLOTH]cloth[\LINK] can be made into [LINK=YIELD_PADDED_LEATHER_COATS]lined coats[\LINK] in the [LINK=BUILDING_LEATHER_PADDER_HOUSE]upholsterer's house[\LINK].",
	r"[LINK=BUILDING_FUR_TRADERS_HOUSE]Haus des Pelzhändlers[\LINK], [LINK=BUILDING_FUR_TRADING_POST]Pelzhandelsposten[\LINK] und [LINK=BUILDING_FUR_FACTORY]Pelzwarenfabrik[\LINK] sind die Werkstätten der [LINK=PROFESSION_FUR_TRADER]Kürschner[\LINK], die aus [LINK=YIELD_FUR]Fellen[\LINK] [LINK=YIELD_COATS]Pelzmäntel[\LINK] machen. Jede Stufe bietet mehr Arbeitsplätze, die Pelzwarenfabrik legt 50 % auf die Erzeugung drauf. [LINK=UNIT_FUR_TRADER]Kürschnermeister[\LINK] schaffen doppelt so viel. Aus Pelzmänteln und [LINK=YIELD_CLOTH]Stoffen[\LINK] werden im [LINK=BUILDING_LEATHER_PADDER_HOUSE]Haus des Polsterers[\LINK] [LINK=YIELD_PADDED_LEATHER_COATS]Gefütterte Mäntel[\LINK].")
chain(('LEATHER_PADDER_HOUSE', 'LEATHER_PADDER_SHOP', 'LEATHER_PADDER_FACTORY'),
	r"The [LINK=BUILDING_LEATHER_PADDER_HOUSE]upholsterer's house[\LINK], the [LINK=BUILDING_LEATHER_PADDER_SHOP]upholstery[\LINK] and the [LINK=BUILDING_LEATHER_PADDER_FACTORY]upholstery works[\LINK] are the workshops of the [LINK=PROFESSION_LEATHER_PADDER_COATS_DOWNS]upholsterers (coats)[\LINK], who line [LINK=YIELD_COATS]coats[\LINK] with [LINK=YIELD_CLOTH]cloth[\LINK] to make [LINK=YIELD_PADDED_LEATHER_COATS]lined coats[\LINK]. Each level offers more workplaces, and the upholstery works adds 50% to the output. [LINK=UNIT_LEATHER_TAYLOR]Master upholsterers[\LINK] make twice as much.",
	r"[LINK=BUILDING_LEATHER_PADDER_HOUSE]Haus des Polsterers[\LINK], [LINK=BUILDING_LEATHER_PADDER_SHOP]Polsterei[\LINK] und [LINK=BUILDING_LEATHER_PADDER_FACTORY]Polstermanufaktur[\LINK] sind die Werkstätten der [LINK=PROFESSION_LEATHER_PADDER_COATS_DOWNS]Polsterer (Mäntel)[\LINK], die [LINK=YIELD_COATS]Pelzmäntel[\LINK] mit [LINK=YIELD_CLOTH]Stoffen[\LINK] zu [LINK=YIELD_PADDED_LEATHER_COATS]Gefütterten Mänteln[\LINK] verarbeiten. Jede Stufe bietet mehr Arbeitsplätze, die Polstermanufaktur legt 50 % auf die Erzeugung drauf. [LINK=UNIT_LEATHER_TAYLOR]Polsterermeister[\LINK] schaffen doppelt so viel.")
chain(('TAILOR_HOUSE', 'TAILOR_SHOP', 'TAILOR_FACTORY'),
	r"The [LINK=BUILDING_TAILOR_HOUSE]tailor's house[\LINK], the [LINK=BUILDING_TAILOR_SHOP]tailor's shop[\LINK] and the [LINK=BUILDING_TAILOR_FACTORY]clothing factory[\LINK] are the workshops of the [LINK=PROFESSION_FESTIVE_CLOTHES_TAILOR]tailors[\LINK], who make [LINK=YIELD_FESTIVE_CLOTHES]formal clothes[\LINK] from [LINK=YIELD_CLOTH]cloth[\LINK]. Each level offers more workplaces, and the clothing factory adds 50% to the output. [LINK=UNIT_CLOTH_TAYLOR]Master tailors[\LINK] make twice as much.",
	r"[LINK=BUILDING_TAILOR_HOUSE]Haus des Schneiders[\LINK], [LINK=BUILDING_TAILOR_SHOP]Schneiderladen[\LINK] und [LINK=BUILDING_TAILOR_FACTORY]Schneiderei[\LINK] sind die Werkstätten der [LINK=PROFESSION_FESTIVE_CLOTHES_TAILOR]Schneider[\LINK], die aus [LINK=YIELD_CLOTH]Stoffen[\LINK] [LINK=YIELD_FESTIVE_CLOTHES]Festliche Kleidung[\LINK] nähen. Jede Stufe bietet mehr Arbeitsplätze, die Schneiderei legt 50 % auf die Erzeugung drauf. [LINK=UNIT_CLOTH_TAYLOR]Schneidermeister[\LINK] schaffen doppelt so viel.")
chain(('SPICE_TRADERS_HOUSE', 'SPICE_TRADERS_POST', 'SPICE_TRADERS_HALL'),
	r"The [LINK=BUILDING_SPICE_TRADERS_HOUSE]silversmith's house[\LINK], the [LINK=BUILDING_SPICE_TRADERS_POST]silversmithy[\LINK] and the [LINK=BUILDING_SPICE_TRADERS_HALL]silverworks[\LINK] are the workshops of the [LINK=PROFESSION_SPICE_TRADER]silversmiths[\LINK], who make [LINK=YIELD_LUXURY_GOODS]silverware[\LINK] from [LINK=YIELD_GOLD]silver[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK]. Each level offers more workplaces, and the silverworks adds 50% to the output. The [LINK=UNIT_SPICE_TRADER]master silversmith[\LINK] is the expert of this trade.",
	r"[LINK=BUILDING_SPICE_TRADERS_HOUSE]Haus des Silberschmieds[\LINK], [LINK=BUILDING_SPICE_TRADERS_POST]Silberschmiede[\LINK] und [LINK=BUILDING_SPICE_TRADERS_HALL]Silbermanufaktur[\LINK] sind die Werkstätten der [LINK=PROFESSION_SPICE_TRADER]Silberschmiede[\LINK], die aus [LINK=YIELD_GOLD]Silber[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK] [LINK=YIELD_LUXURY_GOODS]Silberwaren[\LINK] fertigen. Jede Stufe bietet mehr Arbeitsplätze, die Silbermanufaktur legt 50 % auf die Erzeugung drauf. Der [LINK=UNIT_SPICE_TRADER]Silberschmiedemeister[\LINK] ist der Experte dieses Handwerks.")
chain(('WEAVERS_HOUSE', 'WEAVERS_SHOP', 'TEXTILE_MILL'),
	r"The [LINK=BUILDING_WEAVERS_HOUSE]weaver's house[\LINK], the [LINK=BUILDING_WEAVERS_SHOP]weaver's shop[\LINK] and the [LINK=BUILDING_TEXTILE_MILL]textile mill[\LINK] are the workshops of the [LINK=PROFESSION_WEAVER]weavers[\LINK], who weave [LINK=YIELD_CLOTH]cloth[\LINK] from [LINK=YIELD_COTTON]cotton[\LINK]. Each level offers more workplaces, and the textile mill adds 50% to the output. [LINK=UNIT_WEAVER]Master weavers[\LINK] weave twice as much.[PARAGRAPH:1]If there is less raw material in the warehouse than needed, less is made; surplus raw material stays in the warehouse.[PARAGRAPH:1]Tip: compare the prices of raw material and finished goods. Early on it often pays to sell cotton; later, when raw material prices have fallen, cloth earns more.",
	r"[LINK=BUILDING_WEAVERS_HOUSE]Haus des Webers[\LINK], [LINK=BUILDING_WEAVERS_SHOP]Webereibetrieb[\LINK] und [LINK=BUILDING_TEXTILE_MILL]Textilfabrik[\LINK] sind die Werkstätten der [LINK=PROFESSION_WEAVER]Weber[\LINK], die aus [LINK=YIELD_COTTON]Baumwolle[\LINK] [LINK=YIELD_CLOTH]Stoffe[\LINK] weben. Jede Stufe bietet mehr Arbeitsplätze, die Textilfabrik legt 50 % auf die Erzeugung drauf. [LINK=UNIT_WEAVER]Meister-Weber[\LINK] weben doppelt so viel.[PARAGRAPH:1]Liegt weniger Rohstoff im Lager als gebraucht wird, entsteht entsprechend weniger; überzähliger Rohstoff bleibt im Lager.[PARAGRAPH:1]Tipp: Vergleichen Sie die Preise von Rohstoff und Fertigware. Am Anfang lohnt oft der Verkauf der Baumwolle, später, wenn die Rohstoffpreise gefallen sind, bringen Stoffe mehr.")
chain(('ARMORY', 'MAGAZINE', 'ARSENAL'),
	r"The [LINK=BUILDING_ARMORY]armoury[\LINK], the [LINK=BUILDING_MAGAZINE]magazine[\LINK] and the [LINK=BUILDING_ARSENAL]arsenal[\LINK] are the workshops for weapons. [LINK=PROFESSION_GUNSMITH]Gunsmiths[\LINK] make [LINK=YIELD_MUSKETS]guns[\LINK] and [LINK=PROFESSION_CANNONSMITH]cannonsmiths[\LINK] make [LINK=YIELD_CANNONS]cannons[\LINK], both from [LINK=YIELD_TOOLS]tools[\LINK]. Each level offers more workplaces, and the arsenal adds 25% to both. [LINK=UNIT_GUNSMITH]Master gunsmiths[\LINK] make twice as much. Cannons equip [LINK=PROFESSION_LIGHT_ARTILLERY]artillery[\LINK].",
	r"[LINK=BUILDING_ARMORY]Waffenkammer[\LINK], [LINK=BUILDING_MAGAZINE]Magazin[\LINK] und [LINK=BUILDING_ARSENAL]Arsenal[\LINK] sind die Werkstätten für Waffen. [LINK=PROFESSION_GUNSMITH]Büchsenmacher[\LINK] fertigen [LINK=YIELD_MUSKETS]Schusswaffen[\LINK], [LINK=PROFESSION_CANNONSMITH]Stückgießer[\LINK] gießen [LINK=YIELD_CANNONS]Kanonen[\LINK], beide aus [LINK=YIELD_TOOLS]Eisenwaren[\LINK]. Jede Stufe bietet mehr Arbeitsplätze, das Arsenal legt auf beides 25 % drauf. [LINK=UNIT_GUNSMITH]Büchsenmeister[\LINK] schaffen doppelt so viel. Kanonen rüsten [LINK=PROFESSION_LIGHT_ARTILLERY]Artillerie[\LINK] aus.")
chain(('BLACKSMITH_HOUSE', 'BLACKSMITH_SHOP', 'IRONWORKS', 'TOOL_FACTORY'),
	r"The [LINK=BUILDING_BLACKSMITH_HOUSE]blacksmith's house[\LINK], the [LINK=BUILDING_BLACKSMITH_SHOP]blacksmith's shop[\LINK], the [LINK=BUILDING_IRONWORKS]ironworks[\LINK] and the [LINK=BUILDING_TOOL_FACTORY]tool factory[\LINK] are the workshops of the [LINK=PROFESSION_BLACKSMITH]toolsmiths[\LINK], who make [LINK=YIELD_TOOLS]tools[\LINK] from [LINK=YIELD_ORE]ore[\LINK]. Each level offers more workplaces; the ironworks adds 20% to the output, the tool factory 25%. [LINK=UNIT_BLACKSMITH]Master blacksmiths[\LINK] make twice as much; you can hire them in [LINK=CONCEPT_EUROPE]Europe[\LINK] or train them.[PARAGRAPH:2]For more information, see [LINK=CONCEPT_TOOLS]Tools[\LINK].",
	r"[LINK=BUILDING_BLACKSMITH_HOUSE]Dorfschmiede[\LINK], [LINK=BUILDING_BLACKSMITH_SHOP]Stadtschmiede[\LINK], [LINK=BUILDING_IRONWORKS]Schmiedemanufaktur[\LINK] und [LINK=BUILDING_TOOL_FACTORY]Eisenwarenfabrik[\LINK] sind die Werkstätten der [LINK=PROFESSION_BLACKSMITH]Werkzeugschmiede[\LINK], die aus [LINK=YIELD_ORE]Eisenerz[\LINK] [LINK=YIELD_TOOLS]Eisenwaren[\LINK] schmieden. Jede Stufe bietet mehr Arbeitsplätze; die Schmiedemanufaktur legt 20 % auf die Erzeugung drauf, die Eisenwarenfabrik 25 %. [LINK=UNIT_BLACKSMITH]Meister-Schmiede[\LINK] schaffen doppelt so viel; man kann sie in [LINK=CONCEPT_EUROPE]Europa[\LINK] anwerben oder ausbilden.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_TOOLS]Eisenwaren[\LINK].")
chain(('CARPENTER_SHOP', 'LUMBER_MILL', 'WHEELWRIGHTS_WORKSHOP'),
	r"The [LINK=BUILDING_CARPENTER_SHOP]carpenter's shop[\LINK], the [LINK=BUILDING_LUMBER_MILL]lumber mill[\LINK] and the [LINK=BUILDING_WHEELWRIGHTS_WORKSHOP]wheelwright's workshop[\LINK] are the workshops of the [LINK=PROFESSION_CARPENTER]carpenters[\LINK], who turn [LINK=YIELD_LUMBER]lumber[\LINK] into [LINK=YIELD_HAMMERS]production[\LINK] for [LINK=CONCEPT_BUILDINGS]buildings[\LINK] and [LINK=CONCEPT_UNITS]units[\LINK]. Each level offers more workplaces, and the wheelwright's workshop adds 25% to the output. [LINK=UNIT_CARPENTER]Master carpenters[\LINK] work twice as fast and use twice as much lumber. The [LINK=UNIT_TREK]trek[\LINK] needs a lumber mill.[PARAGRAPH:2]For more information, see [LINK=CONCEPT_PRODUCTION]Production[\LINK].",
	r"[LINK=BUILDING_CARPENTER_SHOP]Zimmerei[\LINK], [LINK=BUILDING_LUMBER_MILL]Sägewerk[\LINK] und [LINK=BUILDING_WHEELWRIGHTS_WORKSHOP]Wagnerei[\LINK] sind die Werkstätten der [LINK=PROFESSION_CARPENTER]Zimmerleute[\LINK], die aus [LINK=YIELD_LUMBER]Holz[\LINK] [LINK=YIELD_HAMMERS]Produktion[\LINK] für [LINK=CONCEPT_BUILDINGS]Gebäude[\LINK] und [LINK=CONCEPT_UNITS]Einheiten[\LINK] machen. Jede Stufe bietet mehr Arbeitsplätze, die Wagnerei legt 25 % auf die Erzeugung drauf. [LINK=UNIT_CARPENTER]Zimmermeister[\LINK] arbeiten doppelt so schnell und verbrauchen doppelt so viel Holz. Der [LINK=UNIT_TREK]Treck[\LINK] braucht ein Sägewerk.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_PRODUCTION]Produktion[\LINK].")
chain(('STABLE', 'RANCH', 'HORSE_MARKET'),
	r"[LINK=BUILDING_STABLE]Stables[\LINK], [LINK=BUILDING_RANCH]large stables[\LINK] and the [LINK=BUILDING_HORSE_MARKET]Grand Horse Market[\LINK] increase the breeding of [LINK=YIELD_HORSES]horses[\LINK] in a colony by 20%, 25% and 50%. The Grand Horse Market is a [COLOR_CYAN]national wonder[COLOR_REVERT] and can be built only once.[PARAGRAPH:2]For more information, see [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Breeding Horses[\LINK].",
	r"[LINK=BUILDING_STABLE]Stallungen[\LINK], [LINK=BUILDING_RANCH]Große Stallungen[\LINK] und der [LINK=BUILDING_HORSE_MARKET]Große Pferdemarkt[\LINK] steigern die Pferdezucht einer Kolonie um 20 %, 25 % und 50 %. Der Große Pferdemarkt ist ein [COLOR_CYAN]nationales Wunder[COLOR_REVERT] und kann nur einmal gebaut werden.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Pferdezucht[\LINK].")
FIX['TXT_KEY_BUILDING_NATIVE_STABLE_STRATEGY'] = (
	r"The [COLOR_BUILDING_TEXT]horse pasture[COLOR_REVERT] is the Native equivalent of the [LINK=BUILDING_STABLE]stable[\LINK]; it increases the breeding of [LINK=YIELD_HORSES]horses[\LINK]. Only [LINK=CONCEPT_NATIVES]Native peoples[\LINK] can build it.[PARAGRAPH:2]For more information, see [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Breeding Horses[\LINK].",
	r"Die [COLOR_BUILDING_TEXT]Pferdeweide[COLOR_REVERT] ist das Gegenstück der Ureinwohner zu den [LINK=BUILDING_STABLE]Stallungen[\LINK]; sie steigert die Zucht von [LINK=YIELD_HORSES]Pferden[\LINK]. Nur [LINK=CONCEPT_NATIVES]Ureinwohner[\LINK] können sie bauen.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Pferdezucht[\LINK].")
chain(('STOCKADE', 'FORT', 'FORTRESS', 'STRONGHOLD'),
	r"Fortifications give the [LINK=CONCEPT_MILITARY_UNITS]units[\LINK] in a settlement a combat bonus: [LINK=BUILDING_STOCKADE]chevaux de frise[\LINK] 30%, [LINK=BUILDING_FORT]stockade[\LINK] 60%, [LINK=BUILDING_FORTRESS]fort[\LINK] 90% and [LINK=BUILDING_STRONGHOLD]fortress[\LINK] 120%. Mounted units and siege units other than [LINK=PROFESSION_LIGHT_ARTILLERY]light artillery[\LINK] do not benefit from it![PARAGRAPH:1]Any fortification lowers the risk of being looted by [LINK=CONCEPT_NATIVES]Natives[\LINK]. From the stockade upwards, units in the settlement can fire once per turn on enemy units on adjacent plots. For more information, see [LINK=CONCEPT_SETTLEMENTS]Settlements[\LINK].",
	r"Befestigungen geben den [LINK=CONCEPT_MILITARY_UNITS]Einheiten[\LINK] in einer Siedlung einen Kampfbonus: [LINK=BUILDING_STOCKADE]Friesische Reiter[\LINK] 30 %, [LINK=BUILDING_FORT]Palisade[\LINK] 60 %, [LINK=BUILDING_FORTRESS]Fort[\LINK] 90 % und [LINK=BUILDING_STRONGHOLD]Festung[\LINK] 120 %. Berittene Einheiten und Belagerungseinheiten außer der [LINK=PROFESSION_LIGHT_ARTILLERY]Leichten Artillerie[\LINK] profitieren nicht davon![PARAGRAPH:1]Jede Befestigung senkt die Gefahr von Plünderungen durch [LINK=CONCEPT_NATIVES]Ureinwohner[\LINK]. Ab der Palisade können Einheiten in der Siedlung einmal pro Runde auf feindliche Einheiten in angrenzenden Feldern feuern. Für weitere Informationen siehe [LINK=CONCEPT_SETTLEMENTS]Siedlungen[\LINK].")
chain(('LANDING_STAGE', 'DOCK'),
	r"The [LINK=BUILDING_LANDING_STAGE]pier[\LINK] lets your colonists get [LINK=YIELD_FOOD]food[\LINK] from water plots; without it, only plots with a food bonus such as [LINK=BONUS_FISH]fish[\LINK] give food. The [LINK=BUILDING_DOCK]dock[\LINK] raises the food from water plots further; the higher harbour buildings ([LINK=BUILDING_DRYDOCK]drydock[\LINK], [LINK=BUILDING_SHIPYARD]shipyard[\LINK]) keep that bonus and let you build ships.[PARAGRAPH:2]For more information, see [LINK=CONCEPT_FOOD]Food[\LINK] and [LINK=CONCEPT_SHIPS]Ships[\LINK].",
	r"Der [LINK=BUILDING_LANDING_STAGE]Landungssteg[\LINK] erlaubt Ihren Kolonisten, auf Wasserfeldern [LINK=YIELD_FOOD]Nahrung[\LINK] zu gewinnen; ohne ihn geben nur Felder mit einer Nahrungsressource wie [LINK=BONUS_FISH]Fisch[\LINK] Nahrung. Der [LINK=BUILDING_DOCK]Hafen[\LINK] erhöht die Nahrung aus Wasserfeldern weiter; die höheren Hafengebäude ([LINK=BUILDING_DRYDOCK]Trockendock[\LINK], [LINK=BUILDING_SHIPYARD]Schiffswerft[\LINK]) behalten diesen Bonus und erlauben den Schiffbau.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_FOOD]Nahrung[\LINK] und [LINK=CONCEPT_SHIPS]Schiffe[\LINK].")
chain(('DRYDOCK', 'SHIPYARD'),
	r"The [LINK=BUILDING_DRYDOCK]drydock[\LINK] lets a colony build the [LINK=UNIT_CARAVEL]caravel[\LINK], the [LINK=UNIT_MERCHANTMAN]merchantman[\LINK] and the [LINK=UNIT_PRIVATEER]privateer[\LINK]. The [LINK=BUILDING_SHIPYARD]shipyard[\LINK] adds the [LINK=UNIT_CARAVELA_REDONDA]caravela redonda[\LINK], the [LINK=UNIT_GALLEON]galleon[\LINK] and the [LINK=UNIT_FRIGATE]frigate[\LINK]. Ships cost only [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK]. Both buildings need normal (not shallow) coast and keep the food bonus of the [LINK=BUILDING_DOCK]dock[\LINK].[PARAGRAPH:1]For more information about building ships, see [LINK=CONCEPT_SHIPS]Ships[\LINK].",
	r"Das [LINK=BUILDING_DRYDOCK]Trockendock[\LINK] erlaubt den Bau von [LINK=UNIT_CARAVEL]Karavelle[\LINK], [LINK=UNIT_MERCHANTMAN]Handelsschiff[\LINK] und [LINK=UNIT_PRIVATEER]Kaperschiff[\LINK]. Die [LINK=BUILDING_SHIPYARD]Schiffswerft[\LINK] erlaubt zusätzlich [LINK=UNIT_CARAVELA_REDONDA]Quersegelkaravelle[\LINK], [LINK=UNIT_GALLEON]Galeone[\LINK] und [LINK=UNIT_FRIGATE]Fregatte[\LINK]. Schiffe kosten nur [LINK=YIELD_HAMMERS]Produktion[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK]. Beide Gebäude brauchen normale (nicht flache) Küste und behalten den Nahrungsbonus des [LINK=BUILDING_DOCK]Hafens[\LINK].[PARAGRAPH:1]Mehr zum Schiffbau unter [LINK=CONCEPT_SHIPS]Schiffe[\LINK].")
chain(('TAVERN', 'SALOON', 'THEATRE', 'OPERA'),
	r"The [LINK=BUILDING_TAVERN]tavern[\LINK], the [LINK=BUILDING_SALOON]saloon[\LINK], the [LINK=BUILDING_THEATRE]theatre[\LINK] and the [LINK=BUILDING_OPERA]Grand Opera[\LINK] (a [COLOR_CYAN]national wonder[COLOR_REVERT], only once) earn money by selling drink and entertainment to your colonists, and each level adds more [LINK=YIELD_CULTURE]culture[\LINK] and [LINK=YIELD_HAPPINESS]happiness[\LINK]. The higher the culture rate, the more they earn. [LINK=PROFESSION_ENTERTAINER]Entertainers[\LINK] working here create more culture; [LINK=UNIT_ENTERTAINER]famous actresses[\LINK] twice as much.[PARAGRAPH:1]For more information about the colonial economy, see [LINK=CONCEPT_DOMESTIC_MARKETS]Domestic Economy[\LINK]. For more information about culture, see [LINK=CONCEPT_BORDERS]Borders and Culture[\LINK].",
	r"[LINK=BUILDING_TAVERN]Taverne[\LINK], [LINK=BUILDING_SALOON]Saloon[\LINK], [LINK=BUILDING_THEATRE]Theater[\LINK] und das [LINK=BUILDING_OPERA]Koloniale Opernhaus[\LINK] (ein [COLOR_CYAN]nationales Wunder[COLOR_REVERT], nur einmal) verdienen Geld mit Getränken und Unterhaltung für Ihre Kolonisten, und jede Stufe bringt mehr [LINK=YIELD_CULTURE]Kultur[\LINK] und [LINK=YIELD_HAPPINESS]Zufriedenheit[\LINK]. Je höher die Kultur, desto mehr verdienen sie. [LINK=PROFESSION_ENTERTAINER]Unterhalter[\LINK] schaffen hier zusätzliche Kultur, [LINK=UNIT_ENTERTAINER]Berühmte Schauspielerinnen[\LINK] doppelt so viel.[PARAGRAPH:1]Mehr zur Kolonialwirtschaft unter [LINK=CONCEPT_DOMESTIC_MARKETS]Binnenwirtschaft[\LINK], mehr zur Kultur unter [LINK=CONCEPT_BORDERS]Grenzen und Kultur[\LINK].")
chain(('MARKET', 'TOWN_MARKET'),
	r"With a [LINK=BUILDING_MARKET]village market[\LINK], or its upgrade the [LINK=BUILDING_TOWN_MARKET]town market[\LINK], a settlement sells goods to its own colonists. How much they buy depends on the number of citizens and their social status, and they pay promptly; the town market raises the demand. Both markets also add [LINK=YIELD_CULTURE]culture[\LINK] and [LINK=YIELD_HAPPINESS]happiness[\LINK].[PARAGRAPH:2]For more information, see [LINK=CONCEPT_DOMESTIC_MARKETS]Domestic Economy[\LINK].",
	r"Mit einem [LINK=BUILDING_MARKET]Dorfmarkt[\LINK] oder seiner Ausbaustufe, dem [LINK=BUILDING_TOWN_MARKET]Städtischen Markt[\LINK], verkauft eine Siedlung Waren an ihre eigenen Kolonisten. Wie viel sie kaufen, hängt von der Zahl der Einwohner und ihrem Stand ab, und sie zahlen sofort; der Städtische Markt erhöht die Nachfrage. Beide Märkte bringen außerdem [LINK=YIELD_CULTURE]Kultur[\LINK] und [LINK=YIELD_HAPPINESS]Zufriedenheit[\LINK].[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_DOMESTIC_MARKETS]Binnenwirtschaft[\LINK].")
FIX['TXT_KEY_BUILDING_CATHEDRAL_STRATEGY'] = (
	r"The [COLOR_BUILDING_TEXT]abbey[COLOR_REVERT] is the third and highest level of the cross-producing buildings after the [LINK=BUILDING_CHAPEL]chapel[\LINK] and the [LINK=BUILDING_CHURCH]church[\LINK]. A colonist in the [LINK=PROFESSION_PREACHER]preacher[\LINK] profession makes more [LINK=YIELD_CROSSES]crosses[\LINK] here than in a church; a [LINK=UNIT_PREACHER]firebrand preacher[\LINK] or a [LINK=UNIT_PRIEST]devout priest[\LINK] makes even more. The abbey itself also adds crosses, [LINK=YIELD_CULTURE]culture[\LINK] and [LINK=YIELD_HAPPINESS]happiness[\LINK].",
	r"Die [COLOR_BUILDING_TEXT]Abtei[COLOR_REVERT] ist nach [LINK=BUILDING_CHAPEL]Kapelle[\LINK] und [LINK=BUILDING_CHURCH]Kirche[\LINK] die dritte und höchste Stufe der Gebäude für Kreuze. Ein Kolonist im Beruf [LINK=PROFESSION_PREACHER]Prediger[\LINK] erzeugt hier mehr [LINK=YIELD_CROSSES]Kreuze[\LINK] als in der Kirche; ein [LINK=UNIT_PREACHER]Mitreißender Prediger[\LINK] oder ein [LINK=UNIT_PRIEST]Frommer Priester[\LINK] noch mehr. Die Abtei selbst bringt ebenfalls Kreuze, [LINK=YIELD_CULTURE]Kultur[\LINK] und [LINK=YIELD_HAPPINESS]Zufriedenheit[\LINK].")
# Civilopedia texts about a good that is gone (exotic wood, cattle)
for t in ('FURNITURE_MAKERS_HOUSE', 'FURNITURY', 'FURNITURE_FACTORY'):
	FIX['TXT_KEY_BUILDING_%s_PEDIA' % t] = (
		r"Colonial cabinetmakers turned the timber of the New World into chairs, tables, chests and cupboards. Walnut, cherry and maple from the endless forests were close at hand, and as the towns grew wealthier, their workshops grew into manufactories that also sold to Europe.",
		r"Koloniale Möbelschreiner machten aus dem Holz der Neuen Welt Stühle, Tische, Truhen und Schränke. Nussbaum, Kirsche und Ahorn aus den endlosen Wäldern lagen vor der Tür, und mit dem Wohlstand der Städte wuchsen ihre Werkstätten zu Manufakturen, die auch nach Europa lieferten.")
FIX['TXT_KEY_UNIT_FURNITURE_PEDIA'] = FIX['TXT_KEY_BUILDING_FURNITURE_FACTORY_PEDIA']
# 0.17: governor list "Emphasize" in the colony screen: the good's name next to its icon (CvMainInterface passes it as %s2)
FIX['TXT_KEY_EMPHASIS_NEUTRAL'] = ('%F1_symbol %s2: neutral', '%F1_symbol %s2: neutral')
FIX['TXT_KEY_EMPHASIZED'] = ('%F1_symbol %s2: emphasized', '%F1_symbol %s2: bevorzugt')
FIX['TXT_KEY_DEEMPHASIZED'] = ('%F1_symbol %s2: avoided', '%F1_symbol %s2: gemieden')
# 0.17: REDUCED_REF_PERCENT 50 -> 30 (GlobalDefinesAlt.xml)
FIX['TXT_KEY_GAMEOPTION_REDUCED_REF_HELP'] = (
	'The Royal Expeditionary Corps is reduced for the player: the king starts with 30 percent of his army (rounded up per unit type, about 12 land units) and reinforces it more slowly.',
	'Das Königliche Expeditionskorps wird für den Spieler verkleinert: Der König startet mit 30 Prozent seiner Armee (je Einheitentyp aufgerundet, etwa 12 Landeinheiten) und verstärkt sie langsamer.')
FIX['TXT_KEY_BUILDING_HORSE_MARKET_PEDIA'] = (
	r"A developed colonial economy is necessary for independence, along with self-administration and control over legislation. The [COLOR_BUILDING_TEXT]Grand Horse Market[COLOR_REVERT], which centralizes the trade in horses, is a milestone on that path. A colony should not overlook such potential.",
	r"Für die Unabhängigkeit braucht es neben Selbstverwaltung und eigener Gesetzgebung auch eine entwickelte Kolonialwirtschaft. Der [COLOR_BUILDING_TEXT]Große Pferdemarkt[COLOR_REVERT], der den Pferdehandel bündelt, ist ein Meilenstein auf diesem Weg. Eine Kolonie sollte dieses Potenzial nicht übersehen.")
FIX['TXT_KEY_UNIT_SPICE_TRADER_PEDIA'] = (
	r"The silver of the New World passed through the hands of colonial silversmiths before much of it reached Europe as coin. Masters such as Paul Revere in Boston made tableware, tankards and church plate, and a family's silver was often its savings.",
	r"Das Silber der Neuen Welt ging durch die Hände kolonialer Silberschmiede, bevor viel davon als Münze nach Europa kam. Meister wie Paul Revere in Boston fertigten Tafelgeschirr, Krüge und Kirchengerät, und das Silber einer Familie war oft ihr Erspartes.")

# Strategy texts of professions
FIX.update({
	'TXT_KEY_PROFESSION_BLACKSMITH_STRATEGY': (
		r"Colonists in the [COLOR_UNIT_TEXT]toolsmith[COLOR_REVERT] profession make [LINK=YIELD_TOOLS]tools[\LINK] from [LINK=YIELD_ORE]ore[\LINK] in the [LINK=BUILDING_BLACKSMITH_HOUSE]blacksmith's house[\LINK] or one of its upgrades. A [LINK=UNIT_BLACKSMITH]master blacksmith[\LINK] makes twice as many, as long as there is enough ore.",
		r"Kolonisten im Beruf [COLOR_UNIT_TEXT]Werkzeugschmied[COLOR_REVERT] schmieden in der [LINK=BUILDING_BLACKSMITH_HOUSE]Dorfschmiede[\LINK] oder deren Ausbaustufen aus [LINK=YIELD_ORE]Eisenerz[\LINK] [LINK=YIELD_TOOLS]Eisenwaren[\LINK]. Ein [LINK=UNIT_BLACKSMITH]Meister-Schmied[\LINK] schafft doppelt so viel, solange genug Erz da ist."),
	'TXT_KEY_PROFESSION_BREWER_STRATEGY': (
		r"Colonists in the [COLOR_HIGHLIGHT_TEXT]brewer[COLOR_REVERT] profession brew [LINK=YIELD_BEER]beer[\LINK] from [LINK=YIELD_FOOD]food[\LINK] in the [LINK=BUILDING_BREWERS_HOUSE]brewer's house[\LINK] or one of its upgrades. [LINK=UNIT_BREWER]Master brewers[\LINK] brew twice as much.",
		r"Kolonisten im Beruf [COLOR_HIGHLIGHT_TEXT]Bierbrauer[COLOR_REVERT] brauen im [LINK=BUILDING_BREWERS_HOUSE]Haus des Brauers[\LINK] oder dessen Ausbaustufen aus [LINK=YIELD_FOOD]Nahrung[\LINK] [LINK=YIELD_BEER]Bier[\LINK]. [LINK=UNIT_BREWER]Braumeister[\LINK] brauen doppelt so viel."),
	'TXT_KEY_PROFESSION_CANNONSMITH_STRATEGY': (
		r"[COLOR_HIGHLIGHT_TEXT]Cannonsmiths[COLOR_REVERT] cast [LINK=YIELD_CANNONS]cannons[\LINK] from [LINK=YIELD_TOOLS]tools[\LINK] in the [LINK=BUILDING_ARMORY]armoury[\LINK] or one of its upgrades. Cannons equip artillery. The [LINK=UNIT_GUNSMITH]master gunsmith[\LINK] makes twice as many.[PARAGRAPH:2]For more information, see [LINK=CONCEPT_GUNS]Guns and Cannons[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Stückgießer[COLOR_REVERT] gießen in der [LINK=BUILDING_ARMORY]Waffenkammer[\LINK] oder deren Ausbaustufen aus [LINK=YIELD_TOOLS]Eisenwaren[\LINK] [LINK=YIELD_CANNONS]Kanonen[\LINK]. Kanonen rüsten Artillerie aus. Der [LINK=UNIT_GUNSMITH]Büchsenmeister[\LINK] schafft doppelt so viel.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_GUNS]Schusswaffen und Kanonen[\LINK]."),
	'TXT_KEY_PROFESSION_GUNSMITH_STRATEGY': (
		r"Colonists in the [COLOR_HIGHLIGHT_TEXT]gunsmith[COLOR_REVERT] profession make [LINK=YIELD_MUSKETS]guns[\LINK] from [LINK=YIELD_TOOLS]tools[\LINK] in the [LINK=BUILDING_ARMORY]armoury[\LINK] or one of its upgrades. A [LINK=UNIT_GUNSMITH]master gunsmith[\LINK] makes twice as many, as long as there are enough tools.",
		r"Kolonisten im Beruf [COLOR_HIGHLIGHT_TEXT]Büchsenmacher[COLOR_REVERT] fertigen in der [LINK=BUILDING_ARMORY]Waffenkammer[\LINK] oder deren Ausbaustufen aus [LINK=YIELD_TOOLS]Eisenwaren[\LINK] [LINK=YIELD_MUSKETS]Schusswaffen[\LINK]. Ein [LINK=UNIT_GUNSMITH]Büchsenmeister[\LINK] schafft doppelt so viel, solange genug Eisenwaren da sind."),
	'TXT_KEY_PROFESSION_FURNITURE_MAKER_STRATEGY': (
		r"[COLOR_HIGHLIGHT_TEXT]Furniture makers[COLOR_REVERT] make [LINK=YIELD_FURNITURE]furniture[\LINK] from [LINK=YIELD_LUMBER]lumber[\LINK] in the [LINK=BUILDING_FURNITURE_MAKERS_HOUSE]cabinetmaker's house[\LINK] or one of its upgrades. [LINK=UNIT_FURNITURE_MAKER]Master cabinetmakers[\LINK] make twice as much.",
		r"[COLOR_HIGHLIGHT_TEXT]Möbelschreiner[COLOR_REVERT] machen im [LINK=BUILDING_FURNITURE_MAKERS_HOUSE]Haus des Möbelmachers[\LINK] oder dessen Ausbaustufen aus [LINK=YIELD_LUMBER]Holz[\LINK] [LINK=YIELD_FURNITURE]Möbel[\LINK]. [LINK=UNIT_FURNITURE_MAKER]Schreinermeister[\LINK] schaffen doppelt so viel."),
	'TXT_KEY_PROFESSION_PADDED_FURNITURE_MAKER_STRATEGY': (
		r"[COLOR_HIGHLIGHT_TEXT]Upholsterers (furniture)[COLOR_REVERT] make [LINK=YIELD_PADDED_FURNITURE]upholstered furniture[\LINK] from [LINK=YIELD_FURNITURE]furniture[\LINK] and [LINK=YIELD_CLOTH]cloth[\LINK] in the [LINK=BUILDING_FURNITURE_MAKERS_HOUSE]cabinetmaker's house[\LINK] or one of its upgrades. [LINK=UNIT_FURNITURE_MAKER]Master cabinetmakers[\LINK] make twice as much.",
		r"[COLOR_HIGHLIGHT_TEXT]Polsterer (Möbel)[COLOR_REVERT] fertigen im [LINK=BUILDING_FURNITURE_MAKERS_HOUSE]Haus des Möbelmachers[\LINK] oder dessen Ausbaustufen aus [LINK=YIELD_FURNITURE]Möbeln[\LINK] und [LINK=YIELD_CLOTH]Stoffen[\LINK] [LINK=YIELD_PADDED_FURNITURE]Polstermöbel[\LINK]. [LINK=UNIT_FURNITURE_MAKER]Schreinermeister[\LINK] schaffen doppelt so viel."),
	'TXT_KEY_PROFESSION_LEATHER_PADDER_COATS_STRATEGY': (
		r"[COLOR_HIGHLIGHT_TEXT]Upholsterers (coats)[COLOR_REVERT] line [LINK=YIELD_COATS]coats[\LINK] with [LINK=YIELD_CLOTH]cloth[\LINK] in the [LINK=BUILDING_LEATHER_PADDER_HOUSE]upholsterer's house[\LINK] or one of its upgrades and so make [LINK=YIELD_PADDED_LEATHER_COATS]lined coats[\LINK]. [LINK=UNIT_LEATHER_TAYLOR]Master upholsterers[\LINK] make twice as many.",
		r"[COLOR_HIGHLIGHT_TEXT]Polsterer (Mäntel)[COLOR_REVERT] füttern im [LINK=BUILDING_LEATHER_PADDER_HOUSE]Haus des Polsterers[\LINK] oder dessen Ausbaustufen [LINK=YIELD_COATS]Pelzmäntel[\LINK] mit [LINK=YIELD_CLOTH]Stoffen[\LINK] und machen so [LINK=YIELD_PADDED_LEATHER_COATS]Gefütterte Mäntel[\LINK]. [LINK=UNIT_LEATHER_TAYLOR]Polsterermeister[\LINK] schaffen doppelt so viel."),
	'TXT_KEY_PROFESSION_RANCHER_STRATEGY': (
		r"Colonists on a plot that produces [LINK=YIELD_HORSES]horses[\LINK] can take on the [COLOR_HIGHLIGHT_TEXT]horse breeder[COLOR_REVERT] profession and raise the number of new horses in the colony each turn. An [LINK=UNIT_RANCHER]expert horse breeder[\LINK] is the specialist for this work. Horses can only be bred where some are already present.[PARAGRAPH:2]For more information, see [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Breeding Horses[\LINK].",
		r"Kolonisten auf einem Feld, das [LINK=YIELD_HORSES]Pferde[\LINK] liefert, können den Beruf [COLOR_HIGHLIGHT_TEXT]Pferdezüchter[COLOR_REVERT] ausüben und so die Zahl neuer Pferde in der Kolonie jede Runde erhöhen. Der [LINK=UNIT_RANCHER]Erfahrene Pferdezüchter[\LINK] ist der Spezialist dafür. Pferde vermehren sich nur, wo schon welche sind.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Pferdezucht[\LINK]."),
	'TXT_KEY_PROFESSION_SPICE_TRADER_STRATEGY': (
		r"Colonists in the [COLOR_HIGHLIGHT_TEXT]silversmith[COLOR_REVERT] profession make [LINK=YIELD_LUXURY_GOODS]silverware[\LINK] from [LINK=YIELD_GOLD]silver[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK] in the [LINK=BUILDING_SPICE_TRADERS_HOUSE]silversmith's house[\LINK] or one of its upgrades. Silverware is worth more in Europe than the silver alone. The [LINK=UNIT_SPICE_TRADER]master silversmith[\LINK] is the expert of this trade.",
		r"Kolonisten im Beruf [COLOR_HIGHLIGHT_TEXT]Silberschmied[COLOR_REVERT] fertigen im [LINK=BUILDING_SPICE_TRADERS_HOUSE]Haus des Silberschmieds[\LINK] oder dessen Ausbaustufen aus [LINK=YIELD_GOLD]Silber[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK] [LINK=YIELD_LUXURY_GOODS]Silberwaren[\LINK]. Silberwaren sind in Europa mehr wert als das Silber allein. Der [LINK=UNIT_SPICE_TRADER]Silberschmiedemeister[\LINK] ist der Experte dieses Handwerks."),
	# military professions: gunpowder and blades are gone
	'TXT_KEY_PROFESSION_COLONIAL_MILITIA_STRATEGY': (
		r"You can create [COLOR_UNIT_TEXT]colonial militia[COLOR_REVERT] in the colony screen or in [LINK=CONCEPT_EUROPE]Europe[\LINK] if you have enough [LINK=YIELD_MUSKETS]guns[\LINK] to equip them. They are cheap but slow defensive troops, best used to defend [LINK=CONCEPT_SETTLEMENTS]settlements[\LINK] or to hold terrain with defense bonuses. A colonist who serves long enough may become a [LINK=UNIT_VETERAN_INFANTRY]veteran infantry soldier[\LINK].[PARAGRAPH:2]For more information, see [LINK=CONCEPT_MILITARY_UNITS]Military Units[\LINK].",
		r"[COLOR_UNIT_TEXT]Kolonialmiliz[COLOR_REVERT] stellen Sie im Koloniebildschirm oder in [LINK=CONCEPT_EUROPE]Europa[\LINK] auf, wenn genug [LINK=YIELD_MUSKETS]Schusswaffen[\LINK] zur Ausrüstung da sind. Sie ist billig, aber langsam und eignet sich am besten zur Verteidigung von [LINK=CONCEPT_SETTLEMENTS]Siedlungen[\LINK] oder Gelände mit Verteidigungsbonus. Wer lange genug dient, kann zum [LINK=UNIT_VETERAN_INFANTRY]Erfahrenen Infanteristen[\LINK] werden.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_MILITARY_UNITS]Militäreinheiten[\LINK]."),
	'TXT_KEY_PROFESSION_LINE_INFANTRY_STRATEGY': (
		r"You can create [COLOR_UNIT_TEXT]line infantry[COLOR_REVERT] in the colony screen or in [LINK=CONCEPT_EUROPE]Europe[\LINK] if you have enough [LINK=YIELD_MUSKETS]guns[\LINK] (more than for militia) to equip them. They are strong offensive troops, able to attack [LINK=CONCEPT_SETTLEMENTS]settlements[\LINK] or to hold terrain with defense bonuses. A colonist who serves long enough may become a [LINK=UNIT_VETERAN_INFANTRY]veteran infantry soldier[\LINK].[PARAGRAPH:2]For more information, see [LINK=CONCEPT_MILITARY_UNITS]Military Units[\LINK].",
		r"[COLOR_UNIT_TEXT]Linieninfanterie[COLOR_REVERT] stellen Sie im Koloniebildschirm oder in [LINK=CONCEPT_EUROPE]Europa[\LINK] auf, wenn genug [LINK=YIELD_MUSKETS]Schusswaffen[\LINK] (mehr als für die Miliz) zur Ausrüstung da sind. Sie ist eine starke Angriffstruppe, die [LINK=CONCEPT_SETTLEMENTS]Siedlungen[\LINK] angreifen oder Gelände mit Verteidigungsbonus halten kann. Wer lange genug dient, kann zum [LINK=UNIT_VETERAN_INFANTRY]Erfahrenen Infanteristen[\LINK] werden.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_MILITARY_UNITS]Militäreinheiten[\LINK]."),
	'TXT_KEY_PROFESSION_DRAGOON_STRATEGY': (
		r"You can create [COLOR_HIGHLIGHT_TEXT]dragoons[COLOR_REVERT] in the colony screen if you have enough [LINK=YIELD_MUSKETS]guns[\LINK] and [LINK=YIELD_HORSES]horses[\LINK] to equip them, or buy them in [LINK=CONCEPT_EUROPE]Europe[\LINK]. They are fast assault troops, good for ambushes and for attacks on [LINK=PROFESSION_HEAVY_ARTILLERY]artillery[\LINK], and they gain experience quickly because dragoons always have the [LINK=PROMOTION_LEADER]Leadership I[\LINK] promotion. A colonist who serves long enough may become a [LINK=UNIT_VETERAN_DRAGOON]veteran dragoon[\LINK].[PARAGRAPH:2]For more information, see [LINK=CONCEPT_MILITARY_UNITS]Military Units[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Dragoner[COLOR_REVERT] stellen Sie im Koloniebildschirm auf, wenn genug [LINK=YIELD_MUSKETS]Schusswaffen[\LINK] und [LINK=YIELD_HORSES]Pferde[\LINK] zur Ausrüstung da sind, oder Sie kaufen sie in [LINK=CONCEPT_EUROPE]Europa[\LINK]. Sie sind schnelle Angriffstruppen, gut für Überfälle und gegen [LINK=PROFESSION_HEAVY_ARTILLERY]Artillerie[\LINK], und sie sammeln schnell Erfahrung, weil Dragoner immer die Beförderung [LINK=PROMOTION_LEADER]Führung I[\LINK] haben. Wer lange genug dient, kann zum [LINK=UNIT_VETERAN_DRAGOON]Erfahrenen Dragoner[\LINK] werden.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_MILITARY_UNITS]Militäreinheiten[\LINK]."),
	'TXT_KEY_PROFESSION_ARMED_BRAVE_STRATEGY': (
		r"[COLOR_HIGHLIGHT_TEXT]Armed warriors[COLOR_REVERT] are deadly [LINK=CONCEPT_NATIVES]Native fighters[\LINK], more than a match for any [LINK=CONCEPT_RIVAL_COLONIES]colonial[\LINK] fighter. Make sure you have superior numbers or terrain on your side before you face one. Armed warriors are equipped with [LINK=YIELD_MUSKETS]guns[\LINK], but need only half as many as [LINK=PROFESSION_COLONIAL_MILITIA]colonial militia[\LINK].[PARAGRAPH:2]For more information, see [LINK=CONCEPT_MILITARY_UNITS]Military Units[\LINK].",
		r"[COLOR_HIGHLIGHT_TEXT]Bewaffnete Krieger[COLOR_REVERT] sind gefährliche [LINK=CONCEPT_NATIVES]Kämpfer der Ureinwohner[\LINK] und jedem [LINK=CONCEPT_RIVAL_COLONIES]kolonialen[\LINK] Kämpfer gewachsen. Treten Sie ihnen nur mit Übermacht oder günstigem Gelände entgegen. Bewaffnete Krieger werden mit [LINK=YIELD_MUSKETS]Schusswaffen[\LINK] ausgerüstet, brauchen aber nur halb so viele wie die [LINK=PROFESSION_COLONIAL_MILITIA]Kolonialmiliz[\LINK].[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_MILITARY_UNITS]Militäreinheiten[\LINK]."),
	'TXT_KEY_PROFESSION_ARMED_MOUNTED_BRAVE_STRATEGY': (
		r"The [COLOR_HIGHLIGHT_TEXT]armed mounted warrior[COLOR_REVERT] is the most powerful [LINK=CONCEPT_NATIVES]Native unit[\LINK]. These fast riders can devastate unsuspecting [LINK=CONCEPT_RIVAL_COLONIES]European[\LINK] colonies. They are equipped with [LINK=YIELD_HORSES]horses[\LINK] and [LINK=YIELD_MUSKETS]guns[\LINK], but need only half as much as a [LINK=PROFESSION_DRAGOON]dragoon[\LINK].[PARAGRAPH:2]For more information, see [LINK=CONCEPT_MILITARY_UNITS]Military Units[\LINK].",
		r"Der [COLOR_HIGHLIGHT_TEXT]Bewaffnete berittene Krieger[COLOR_REVERT] ist die stärkste Einheit der [LINK=CONCEPT_NATIVES]Ureinwohner[\LINK]. Diese schnellen Reiter können ahnungslose [LINK=CONCEPT_RIVAL_COLONIES]europäische[\LINK] Kolonien verwüsten. Sie werden mit [LINK=YIELD_HORSES]Pferden[\LINK] und [LINK=YIELD_MUSKETS]Schusswaffen[\LINK] ausgerüstet, brauchen davon aber nur halb so viel wie ein [LINK=PROFESSION_DRAGOON]Dragoner[\LINK].[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_MILITARY_UNITS]Militäreinheiten[\LINK]."),
	'TXT_KEY_UNIT_LIGHT_ARTILLERY_VETERAN_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Light artillery[COLOR_REVERT] can be equipped in settlements with an [LINK=BUILDING_ARMORY]armoury[\LINK] if [LINK=YIELD_CANNONS]cannons[\LINK] are in stock, or bought in [LINK=CONCEPT_EUROPE]Europe[\LINK].[NEWLINE]On the open battlefield or as an assault unit it is vulnerable.[NEWLINE]Garrisoned in [LINK=CONCEPT_SETTLEMENTS]settlements[\LINK], however, it is the only siege unit that profits from the settlement's [COLOR_HIGHLIGHT_TEXT]defensive bonuses[COLOR_REVERT], added to its own defense bonus of 50%.[NEWLINE]For the protection of important cities [LINK=PROFESSION_COLONIAL_MILITIA]colonial militia[\LINK] is better, because it gets stronger defense promotions.[NEWLINE]Each new unit costs more than the previous one.",
		r"[COLOR_UNIT_TEXT]Leichte Artillerie[COLOR_REVERT] wird in Siedlungen mit [LINK=BUILDING_ARMORY]Waffenkammer[\LINK] ausgerüstet, wenn [LINK=YIELD_CANNONS]Kanonen[\LINK] auf Lager sind, oder in [LINK=CONCEPT_EUROPE]Europa[\LINK] gekauft.[NEWLINE]Im offenen Feld und als Angriffstruppe ist sie verwundbar.[NEWLINE]In [LINK=CONCEPT_SETTLEMENTS]Siedlungen[\LINK] stationiert ist sie aber die einzige Belagerungseinheit, die von den [COLOR_HIGHLIGHT_TEXT]Verteidigungsboni[COLOR_REVERT] der Siedlung profitiert, zusätzlich zu ihrem eigenen Verteidigungsbonus von 50 %.[NEWLINE]Zum Schutz wichtiger Städte ist die [LINK=PROFESSION_COLONIAL_MILITIA]Kolonialmiliz[\LINK] besser, weil sie stärkere Verteidigungsbeförderungen bekommt.[NEWLINE]Jede neue Einheit kostet mehr als die vorige."),
	'TXT_KEY_UNIT_HEAVY_ARTILLERY_VETERAN_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Heavy artillery[COLOR_REVERT] is the key to any successful siege.[NEWLINE]When attacking an enemy [LINK=CONCEPT_SETTLEMENTS]settlement[\LINK] it has a 70% attack bonus.[NEWLINE]Artillery is the only land unit of the colonial armies that can bombard enemy fortifications and lower a settlement's defense.[NEWLINE]It has no defensive bonuses, though. In the open it must be protected by other troops, especially against enemy [LINK=PROFESSION_DRAGOON]dragoons[\LINK], who get a big attack bonus against it.[NEWLINE]Heavy artillery can be equipped in settlements with a [LINK=BUILDING_MAGAZINE]magazine[\LINK] if [LINK=YIELD_CANNONS]cannons[\LINK] are in stock, or recruited in [LINK=CONCEPT_EUROPE]Europe[\LINK].",
		r"[COLOR_UNIT_TEXT]Schwere Artillerie[COLOR_REVERT] ist der Schlüssel zu jeder erfolgreichen Belagerung.[NEWLINE]Beim Angriff auf eine feindliche [LINK=CONCEPT_SETTLEMENTS]Siedlung[\LINK] hat sie 70 % Angriffsbonus.[NEWLINE]Artillerie ist die einzige Landeinheit der Kolonialarmeen, die feindliche Befestigungen bombardieren und die Verteidigung einer Siedlung senken kann.[NEWLINE]Sie hat aber keine Verteidigungsboni. Im offenen Feld muss sie von anderen Truppen geschützt werden, vor allem gegen feindliche [LINK=PROFESSION_DRAGOON]Dragoner[\LINK], die gegen sie einen großen Angriffsbonus haben.[NEWLINE]Schwere Artillerie wird in Siedlungen mit [LINK=BUILDING_MAGAZINE]Magazin[\LINK] ausgerüstet, wenn [LINK=YIELD_CANNONS]Kanonen[\LINK] auf Lager sind, oder in [LINK=CONCEPT_EUROPE]Europa[\LINK] angeworben."),
})


# Strategy texts of units (experts, ships, wagons)
SHIPS_EN = r"[PARAGRAPH:2]For a comparison of all ships that are available, see [LINK=CONCEPT_SHIPS]Ships[\LINK]."
SHIPS_DE = r"[PARAGRAPH:2]Einen Vergleich aller verfügbaren Schiffe finden Sie unter [LINK=CONCEPT_SHIPS]Schiffe[\LINK]."
def expert(en, de, where_en, where_de):
	return (en + r"[PARAGRAPH:1]" + where_en, de + r"[PARAGRAPH:1]" + where_de)
EU_COLLEGE = (r"They can be hired in [LINK=CONCEPT_EUROPE]Europe[\LINK], and they can also be [LINK=CONCEPT_TRAINING]trained[\LINK] in a colony with a [LINK=BUILDING_COLLEGE]college[\LINK] or one of its upgrades.",
	r"Man kann sie in [LINK=CONCEPT_EUROPE]Europa[\LINK] anwerben oder in einer Kolonie mit [LINK=BUILDING_COLLEGE]Akademie[\LINK] oder deren Ausbaustufen [LINK=CONCEPT_TRAINING]ausbilden[\LINK].")
EU_SCHOOL = (r"They can be hired in [LINK=CONCEPT_EUROPE]Europe[\LINK], and they can also be [LINK=CONCEPT_TRAINING]taught[\LINK] in a colony with a [LINK=BUILDING_SCHOOLHOUSE]schoolhouse[\LINK] or one of its upgrades.",
	r"Man kann sie in [LINK=CONCEPT_EUROPE]Europa[\LINK] anwerben oder in einer Kolonie mit [LINK=BUILDING_SCHOOLHOUSE]Schule[\LINK] oder deren Ausbaustufen [LINK=CONCEPT_TRAINING]ausbilden[\LINK].")
EU_NATIVE_SCHOOL = (r"They can be hired in [LINK=CONCEPT_EUROPE]Europe[\LINK] or trained by [LINK=CONCEPT_NATIVES]Natives[\LINK], and they can also be [LINK=CONCEPT_TRAINING]taught[\LINK] in a colony with a [LINK=BUILDING_SCHOOLHOUSE]schoolhouse[\LINK] or one of its upgrades.",
	r"Man kann sie in [LINK=CONCEPT_EUROPE]Europa[\LINK] anwerben, von [LINK=CONCEPT_NATIVES]Ureinwohnern[\LINK] ausbilden lassen oder in einer Kolonie mit [LINK=BUILDING_SCHOOLHOUSE]Schule[\LINK] oder deren Ausbaustufen [LINK=CONCEPT_TRAINING]ausbilden[\LINK].")

FIX.update({
	'TXT_KEY_UNIT_BAKER_STRATEGY': (
		r"The [COLOR_UNIT_TEXT]master baker[COLOR_REVERT] works in the [LINK=PROFESSION_BAKER_BARLEY]baker[\LINK] profession in the [LINK=BUILDING_BAKER_HOUSE]baker's house[\LINK] or one of its upgrades and bakes twice as many [LINK=YIELD_BAKERY_GOODS]provisions[\LINK] from [LINK=YIELD_FOOD]food[\LINK] as a regular colonist.",
		r"Der [COLOR_UNIT_TEXT]Bäckermeister[COLOR_REVERT] arbeitet im Beruf [LINK=PROFESSION_BAKER_BARLEY]Bäcker[\LINK] im [LINK=BUILDING_BAKER_HOUSE]Haus des Bäckers[\LINK] oder dessen Ausbaustufen und backt aus [LINK=YIELD_FOOD]Nahrung[\LINK] doppelt so viel [LINK=YIELD_BAKERY_GOODS]Proviant[\LINK] wie ein gewöhnlicher Kolonist."),
	'TXT_KEY_UNIT_BEER_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Master brewers[COLOR_REVERT] produce double the amount of [COLOR_HIGHLIGHT_TEXT]beer[COLOR_REVERT] from [COLOR_HIGHLIGHT_TEXT]food[COLOR_REVERT].",
		r"[COLOR_UNIT_TEXT]Braumeister[COLOR_REVERT] brauen aus [COLOR_HIGHLIGHT_TEXT]Nahrung[COLOR_REVERT] doppelt so viel [COLOR_HIGHLIGHT_TEXT]Bier[COLOR_REVERT]."),
	'TXT_KEY_UNIT_BREWER_STRATEGY': expert(
		r"If you need a lot of [LINK=YIELD_BEER]beer[\LINK], the [COLOR_UNIT_TEXT]master brewer[COLOR_REVERT] will help you out. In the [LINK=PROFESSION_BREWER]brewer[\LINK] profession he brews twice as much beer from [LINK=YIELD_FOOD]food[\LINK] as a regular colonist.",
		r"Wenn Sie viel [LINK=YIELD_BEER]Bier[\LINK] brauchen, hilft Ihnen der [COLOR_UNIT_TEXT]Braumeister[COLOR_REVERT]. Im Beruf [LINK=PROFESSION_BREWER]Bierbrauer[\LINK] braut er aus [LINK=YIELD_FOOD]Nahrung[\LINK] doppelt so viel Bier wie ein gewöhnlicher Kolonist.", *EU_COLLEGE),
	'TXT_KEY_UNIT_CLOTH_TAYLOR_STRATEGY': (
		r"The tailor creates the well-dressed man, stylish and ready to succeed at diplomacy, business and romance. The [COLOR_UNIT_TEXT]master tailor[COLOR_REVERT] makes [LINK=YIELD_FESTIVE_CLOTHES]formal clothes[\LINK] from [LINK=YIELD_CLOTH]cloth[\LINK].[NEWLINE]In the [LINK=PROFESSION_FESTIVE_CLOTHES_TAILOR]tailor[\LINK] profession he makes twice as much as a regular colonist.",
		r"Der Schneider macht den Mann elegant und bereit für Diplomatie, Geschäft und Liebe. Der [COLOR_UNIT_TEXT]Schneidermeister[COLOR_REVERT] näht aus [LINK=YIELD_CLOTH]Stoffen[\LINK] [LINK=YIELD_FESTIVE_CLOTHES]Festliche Kleidung[\LINK].[NEWLINE]Im Beruf [LINK=PROFESSION_FESTIVE_CLOTHES_TAILOR]Schneider[\LINK] schafft er doppelt so viel wie ein gewöhnlicher Kolonist."),
	'TXT_KEY_UNIT_COTTON_PLANTER_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Expert cotton planters[COLOR_REVERT] are the finest workers when it comes to bountiful [LINK=YIELD_COTTON]cotton[\LINK] crops. Any cotton-producing tile they work as [LINK=PROFESSION_COTTON_PLANTER]cotton planters[\LINK] yields 3 more cotton.[PARAGRAPH:1]Expert cotton planters can be trained by [LINK=CONCEPT_NATIVES]Natives[\LINK], and they can also be [LINK=CONCEPT_TRAINING]apprenticed[\LINK] in a colony with a [LINK=BUILDING_COLLEGE]college[\LINK] or one of its upgrades.",
		r"[COLOR_UNIT_TEXT]Erfahrene Baumwollpflanzer[COLOR_REVERT] holen aus jedem Feld die beste [LINK=YIELD_COTTON]Baumwoll[\LINK]ernte. Jedes Baumwollfeld, das sie als [LINK=PROFESSION_COTTON_PLANTER]Baumwollpflanzer[\LINK] bearbeiten, bringt 3 Baumwolle mehr.[PARAGRAPH:1]Erfahrene Baumwollpflanzer bilden die [LINK=CONCEPT_NATIVES]Ureinwohner[\LINK] aus; man kann sie auch in einer Kolonie mit [LINK=BUILDING_COLLEGE]Akademie[\LINK] oder deren Ausbaustufen [LINK=CONCEPT_TRAINING]ausbilden[\LINK]."),
	'TXT_KEY_UNIT_FARMER_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Expert farmers[COLOR_REVERT] are invaluable when you have many mouths to feed and not a lot of land.[NEWLINE]In the [LINK=PROFESSION_FARMER]farmer[\LINK] profession they get 3 more [LINK=YIELD_FOOD]food[\LINK] from a land tile than an average colonist.[PARAGRAPH:1]Expert farmers can be hired in [LINK=CONCEPT_EUROPE]Europe[\LINK], trained by [LINK=CONCEPT_NATIVES]Natives[\LINK], or [LINK=CONCEPT_TRAINING]educated[\LINK] in a colony with a [LINK=BUILDING_SCHOOLHOUSE]schoolhouse[\LINK] or one of its upgrades.",
		r"[COLOR_UNIT_TEXT]Erfahrene Bauern[COLOR_REVERT] sind unbezahlbar, wenn viele Mäuler mit wenig Land zu stopfen sind.[NEWLINE]Im Beruf [LINK=PROFESSION_FARMER]Bauer[\LINK] holen sie aus einem Landfeld 3 [LINK=YIELD_FOOD]Nahrung[\LINK] mehr als ein gewöhnlicher Kolonist.[PARAGRAPH:1]Erfahrene Bauern kann man in [LINK=CONCEPT_EUROPE]Europa[\LINK] anwerben, von [LINK=CONCEPT_NATIVES]Ureinwohnern[\LINK] ausbilden lassen oder in einer Kolonie mit [LINK=BUILDING_SCHOOLHOUSE]Schule[\LINK] oder deren Ausbaustufen [LINK=CONCEPT_TRAINING]ausbilden[\LINK]."),
	'TXT_KEY_UNIT_FURNITURE_MAKER_STRATEGY': expert(
		r"[COLOR_UNIT_TEXT]Master cabinetmakers[COLOR_REVERT] are the ultimate artisans when it comes to furniture.[NEWLINE]In the [LINK=PROFESSION_FURNITURE_MAKER]furniture maker[\LINK] profession they make [LINK=YIELD_FURNITURE]furniture[\LINK] from [LINK=YIELD_LUMBER]lumber[\LINK] twice as fast as other colonists, and in the [LINK=PROFESSION_PADDED_FURNITURE_MAKER_DOWNS]upholsterer (furniture)[\LINK] profession they make twice as much [LINK=YIELD_PADDED_FURNITURE]upholstered furniture[\LINK].",
		r"[COLOR_UNIT_TEXT]Schreinermeister[COLOR_REVERT] sind die besten Handwerker, wenn es um Möbel geht.[NEWLINE]Im Beruf [LINK=PROFESSION_FURNITURE_MAKER]Möbelschreiner[\LINK] machen sie aus [LINK=YIELD_LUMBER]Holz[\LINK] doppelt so schnell [LINK=YIELD_FURNITURE]Möbel[\LINK] wie andere Kolonisten, und im Beruf [LINK=PROFESSION_PADDED_FURNITURE_MAKER_DOWNS]Polsterer (Möbel)[\LINK] doppelt so viele [LINK=YIELD_PADDED_FURNITURE]Polstermöbel[\LINK].", *EU_COLLEGE),
	'TXT_KEY_UNIT_FUR_TRADER_STRATEGY': expert(
		r"If you need a lot of [LINK=YIELD_COATS]coats[\LINK] fast, the [COLOR_UNIT_TEXT]master furrier[COLOR_REVERT] is your man.[NEWLINE]In the [LINK=PROFESSION_FUR_TRADER]coat maker[\LINK] profession he makes twice as many coats from [LINK=YIELD_FUR]fur[\LINK] as a regular colonist.",
		r"Wenn Sie schnell viele [LINK=YIELD_COATS]Pelzmäntel[\LINK] brauchen, ist der [COLOR_UNIT_TEXT]Kürschnermeister[COLOR_REVERT] Ihr Mann.[NEWLINE]Im Beruf [LINK=PROFESSION_FUR_TRADER]Kürschner[\LINK] macht er aus [LINK=YIELD_FUR]Fellen[\LINK] doppelt so viele Mäntel wie ein gewöhnlicher Kolonist.", *EU_COLLEGE),
	'TXT_KEY_UNIT_GUNSMITH_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Master gunsmiths[COLOR_REVERT] are your key to independence.[NEWLINE]In the [LINK=BUILDING_ARMORY]armoury[\LINK] they turn [LINK=YIELD_TOOLS]tools[\LINK] into [LINK=YIELD_MUSKETS]guns[\LINK] and [LINK=YIELD_CANNONS]cannons[\LINK] twice as fast as a free colonist, in the [LINK=PROFESSION_GUNSMITH]gunsmith[\LINK] or the [LINK=PROFESSION_CANNONSMITH]cannonsmith[\LINK] profession.[PARAGRAPH:1]Master gunsmiths can be hired in [LINK=CONCEPT_EUROPE]Europe[\LINK], and they can also be [LINK=CONCEPT_TRAINING]apprenticed[\LINK] in a colony.",
		r"[COLOR_UNIT_TEXT]Büchsenmeister[COLOR_REVERT] sind Ihr Schlüssel zur Unabhängigkeit.[NEWLINE]In der [LINK=BUILDING_ARMORY]Waffenkammer[\LINK] machen sie aus [LINK=YIELD_TOOLS]Eisenwaren[\LINK] doppelt so schnell [LINK=YIELD_MUSKETS]Schusswaffen[\LINK] und [LINK=YIELD_CANNONS]Kanonen[\LINK] wie ein freier Kolonist, im Beruf [LINK=PROFESSION_GUNSMITH]Büchsenmacher[\LINK] oder [LINK=PROFESSION_CANNONSMITH]Stückgießer[\LINK].[PARAGRAPH:1]Büchsenmeister kann man in [LINK=CONCEPT_EUROPE]Europa[\LINK] anwerben oder in einer Kolonie [LINK=CONCEPT_TRAINING]ausbilden[\LINK]."),
	'TXT_KEY_UNIT_LEATHER_TAYLOR_STRATEGY': (
		r"[COLOR_HIGHLIGHT_TEXT]Master upholsterers[COLOR_REVERT] are trained for the [LINK=PROFESSION_LEATHER_PADDER_COATS_DOWNS]upholsterer (coats)[\LINK] profession in the [LINK=BUILDING_LEATHER_PADDER_HOUSE]upholsterer's house[\LINK]. They line [LINK=YIELD_COATS]coats[\LINK] with [LINK=YIELD_CLOTH]cloth[\LINK] and make twice as many [LINK=YIELD_PADDED_LEATHER_COATS]lined coats[\LINK] as free colonists.",
		r"[COLOR_HIGHLIGHT_TEXT]Polsterermeister[COLOR_REVERT] sind für den Beruf [LINK=PROFESSION_LEATHER_PADDER_COATS_DOWNS]Polsterer (Mäntel)[\LINK] im [LINK=BUILDING_LEATHER_PADDER_HOUSE]Haus des Polsterers[\LINK] ausgebildet. Sie füttern [LINK=YIELD_COATS]Pelzmäntel[\LINK] mit [LINK=YIELD_CLOTH]Stoffen[\LINK] und schaffen doppelt so viele [LINK=YIELD_PADDED_LEATHER_COATS]Gefütterte Mäntel[\LINK] wie freie Kolonisten."),
	'TXT_KEY_UNIT_LUMBERJACK_STRATEGY': expert(
		r"No forest can hope to stand long before an [COLOR_UNIT_TEXT]expert lumberjack[COLOR_REVERT].[NEWLINE]In the [LINK=PROFESSION_LUMBERJACK]lumberjack[\LINK] profession, any forest tile worked by him yields 3 more [LINK=YIELD_LUMBER]lumber[\LINK].",
		r"Kein Wald hält lange stand vor einem [COLOR_UNIT_TEXT]Erfahrenen Holzfäller[COLOR_REVERT].[NEWLINE]Im Beruf [LINK=PROFESSION_LUMBERJACK]Holzfäller[\LINK] bringt jedes Waldfeld, das er bearbeitet, 3 [LINK=YIELD_LUMBER]Holz[\LINK] mehr.", *EU_SCHOOL),
	'TXT_KEY_UNIT_MINER_STRATEGY': expert(
		r"[COLOR_UNIT_TEXT]Expert miners[COLOR_REVERT] get 3 more [LINK=YIELD_ORE]ore[\LINK] from any tile that has it when they work as [LINK=PROFESSION_ORE_MINER]ore miners[\LINK]. Their output of [LINK=YIELD_GOLD]silver[\LINK] is slightly increased (+1).",
		r"[COLOR_UNIT_TEXT]Erfahrene Bergleute[COLOR_REVERT] holen als [LINK=PROFESSION_ORE_MINER]Erzbergleute[\LINK] aus jedem Feld mit Erz 3 [LINK=YIELD_ORE]Eisenerz[\LINK] mehr. Beim [LINK=YIELD_GOLD]Silber[\LINK] bringen sie etwas mehr (+1).", *EU_NATIVE_SCHOOL),
	'TXT_KEY_UNIT_PROSPECTOR_STRATEGY': expert(
		r"To make the most of a rich silver vein, bring in an [COLOR_UNIT_TEXT]expert prospector[COLOR_REVERT]. He gets 3 more [LINK=YIELD_GOLD]silver[\LINK] from the tile, and a little more [LINK=YIELD_ORE]ore[\LINK] (+1).",
		r"Um eine reiche Silberader auszuschöpfen, holen Sie einen [COLOR_UNIT_TEXT]Erfahrenen Schürfer[COLOR_REVERT]. Er holt aus dem Feld 3 [LINK=YIELD_GOLD]Silber[\LINK] mehr und etwas mehr [LINK=YIELD_ORE]Eisenerz[\LINK] (+1).", *EU_NATIVE_SCHOOL),
	'TXT_KEY_UNIT_RANCHER_STRATEGY': expert(
		r"If you want to breed horses really fast, employ an [COLOR_UNIT_TEXT]expert horse breeder[COLOR_REVERT].[NEWLINE]On the plot where he works in the [LINK=PROFESSION_RANCHER]horse breeder[\LINK] profession, 3 more [LINK=YIELD_HORSES]horses[\LINK] are bred.[NEWLINE]Some horses have to be in stock for breeding, since a mare and a stallion at the very least are needed to start a herd.",
		r"Wer schnell Pferde züchten will, setzt einen [COLOR_UNIT_TEXT]Erfahrenen Pferdezüchter[COLOR_REVERT] ein.[NEWLINE]Auf dem Feld, auf dem er im Beruf [LINK=PROFESSION_RANCHER]Pferdezüchter[\LINK] arbeitet, werden 3 [LINK=YIELD_HORSES]Pferde[\LINK] mehr gezüchtet.[NEWLINE]Für die Zucht müssen schon Pferde auf Lager sein, denn für eine Herde braucht es mindestens eine Stute und einen Hengst.", *EU_COLLEGE),
	'TXT_KEY_UNIT_SPICE_TRADER_STRATEGY': expert(
		r"The [COLOR_UNIT_TEXT]master silversmith[COLOR_REVERT] is the expert of the [LINK=PROFESSION_SPICE_TRADER]silversmith[\LINK] profession, who makes [LINK=YIELD_LUXURY_GOODS]silverware[\LINK] from [LINK=YIELD_GOLD]silver[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK] in the [LINK=BUILDING_SPICE_TRADERS_HOUSE]silversmith's house[\LINK] or one of its upgrades.",
		r"Der [COLOR_UNIT_TEXT]Silberschmiedemeister[COLOR_REVERT] ist der Experte des Berufs [LINK=PROFESSION_SPICE_TRADER]Silberschmied[\LINK], der im [LINK=BUILDING_SPICE_TRADERS_HOUSE]Haus des Silberschmieds[\LINK] oder dessen Ausbaustufen aus [LINK=YIELD_GOLD]Silber[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK] [LINK=YIELD_LUXURY_GOODS]Silberwaren[\LINK] fertigt.", *EU_COLLEGE),
	'TXT_KEY_UNIT_WEAVER_STRATEGY': expert(
		r"[COLOR_UNIT_TEXT]Master weavers[COLOR_REVERT] are skilled in weaving [LINK=YIELD_COTTON]cotton[\LINK] into [LINK=YIELD_CLOTH]cloth[\LINK].[NEWLINE]In the [LINK=PROFESSION_WEAVER]weaver[\LINK] profession they weave twice as much cloth as a regular colonist.",
		r"[COLOR_UNIT_TEXT]Meister-Weber[COLOR_REVERT] weben geschickt aus [LINK=YIELD_COTTON]Baumwolle[\LINK] [LINK=YIELD_CLOTH]Stoffe[\LINK].[NEWLINE]Im Beruf [LINK=PROFESSION_WEAVER]Weber[\LINK] weben sie doppelt so viel wie ein gewöhnlicher Kolonist.", *EU_COLLEGE),
	'TXT_KEY_UNIT_NATIVE_STRATEGY': (
		r"Natives are the general worker unit of the [LINK=CONCEPT_NATIVES]Natives[\LINK] of the New World.[NEWLINE]They are experts at collecting raw materials, particularly [LINK=YIELD_FUR]fur[\LINK] and [LINK=YIELD_GOLD]silver[\LINK], but they do not manufacture goods.[NEWLINE]While they can fight, they rarely win unaided, so you needn't be too worried if you see a group of Natives approach.[NEWLINE]Not [BOLD]too[\BOLD] worried.[NEWLINE]Natives normally go out into the world as [LINK=PROFESSION_BRAVE]warriors[\LINK] but, once they get their hands on [LINK=YIELD_MUSKETS]guns[\LINK] or [LINK=YIELD_HORSES]horses[\LINK], they can take up the more powerful [LINK=PROFESSION_MOUNTED_BRAVE]mounted warrior[\LINK], [LINK=PROFESSION_ARMED_BRAVE]armed warrior[\LINK] or [LINK=PROFESSION_ARMED_MOUNTED_BRAVE]armed mounted warrior[\LINK] professions.[PARAGRAPH:2]For more information, see [LINK=CONCEPT_NATIVES]Natives[\LINK].",
		r"Ureinwohner sind die allgemeine Arbeitseinheit der [LINK=CONCEPT_NATIVES]Ureinwohner[\LINK] der Neuen Welt.[NEWLINE]Sie sind Experten im Sammeln von Rohstoffen, besonders [LINK=YIELD_FUR]Fellen[\LINK] und [LINK=YIELD_GOLD]Silber[\LINK], stellen aber keine Waren her.[NEWLINE]Sie können kämpfen, gewinnen allein aber selten; Sie müssen sich also keine allzu großen Sorgen machen, wenn sich eine Gruppe Ureinwohner nähert.[NEWLINE]Keine [BOLD]allzu[\BOLD] großen.[NEWLINE]Gewöhnlich ziehen Ureinwohner als [LINK=PROFESSION_BRAVE]Krieger[\LINK] los; haben sie erst [LINK=YIELD_MUSKETS]Schusswaffen[\LINK] oder [LINK=YIELD_HORSES]Pferde[\LINK], werden sie zu den stärkeren [LINK=PROFESSION_MOUNTED_BRAVE]Berittenen Kriegern[\LINK], [LINK=PROFESSION_ARMED_BRAVE]Bewaffneten Kriegern[\LINK] oder [LINK=PROFESSION_ARMED_MOUNTED_BRAVE]Bewaffneten berittenen Kriegern[\LINK].[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_NATIVES]Ureinwohner[\LINK]."),
	'TXT_KEY_UNIT_PRIEST_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Devout Priests[COLOR_REVERT] are one of the best sources of [LINK=YIELD_CROSSES]crosses[\LINK] a colony could ask for. In the [LINK=PROFESSION_PREACHER]preacher[\LINK] profession in a [LINK=BUILDING_CHAPEL]chapel[\LINK] or one of its upgrades they double the crosses that building produces.[PARAGRAPH:1]Devout Priests are only available to the [COLOR_HIGHLIGHT_TEXT]Catholic[COLOR_REVERT] nations: the [LINK=CIVILIZATION_SPAIN]Spanish[\LINK], the [LINK=CIVILIZATION_PORTUGAL]Portuguese[\LINK], the [LINK=CIVILIZATION_RUSSIA]Russians[\LINK] and the [LINK=CIVILIZATION_FRANCE]French[\LINK]. The other European nations get [LINK=UNIT_PREACHER]Firebrand Preachers[\LINK] instead.[PARAGRAPH:1]Devout Priests can be hired in [LINK=CONCEPT_EUROPE]Europe[\LINK], and they can also be [LINK=CONCEPT_TRAINING]trained[\LINK] in a colony with a [LINK=BUILDING_UNIVERSITY]university[\LINK].",
		None),
	# ships
	'TXT_KEY_UNIT_CARAVEL_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Caravels[COLOR_REVERT] are the cheapest [COLOR_HIGHLIGHT_TEXT]merchant ships[COLOR_REVERT]. They have only two cargo slots, so they cannot serve high-volume [LINK=CONCEPT_TRADE_ROUTE]trade routes[\LINK] on their own, but they are fast.[NEWLINE]They are easy prey for [COLOR_HIGHLIGHT_TEXT]warships[COLOR_REVERT] and [LINK=CONCEPT_SMUGGLING]pirate ships[\LINK], so on dangerous routes they need protection by a [LINK=UNIT_FRIGATE]frigate[\LINK].[NEWLINE][COLOR_HIGHLIGHT_TEXT]Caravels[COLOR_REVERT] can be bought in [LINK=CONCEPT_EUROPE]Europe[\LINK] and built in colonies with a [LINK=BUILDING_DRYDOCK]drydock[\LINK] or a [LINK=BUILDING_SHIPYARD]shipyard[\LINK]. Like all ships, they cost only [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK]." + SHIPS_EN,
		r"[COLOR_UNIT_TEXT]Karavellen[COLOR_REVERT] sind die billigsten [COLOR_HIGHLIGHT_TEXT]Handelsschiffe[COLOR_REVERT]. Mit nur zwei Frachtplätzen können sie große [LINK=CONCEPT_TRADE_ROUTE]Handelsrouten[\LINK] nicht allein bedienen, dafür sind sie schnell.[NEWLINE]Für [COLOR_HIGHLIGHT_TEXT]Kriegsschiffe[COLOR_REVERT] und [LINK=CONCEPT_SMUGGLING]Piratenschiffe[\LINK] sind sie leichte Beute; auf gefährlichen Routen brauchen sie den Schutz einer [LINK=UNIT_FRIGATE]Fregatte[\LINK].[NEWLINE][COLOR_HIGHLIGHT_TEXT]Karavellen[COLOR_REVERT] kann man in [LINK=CONCEPT_EUROPE]Europa[\LINK] kaufen und in Kolonien mit [LINK=BUILDING_DRYDOCK]Trockendock[\LINK] oder [LINK=BUILDING_SHIPYARD]Schiffswerft[\LINK] bauen. Wie alle Schiffe kosten sie nur [LINK=YIELD_HAMMERS]Produktion[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK]." + SHIPS_DE),
	'TXT_KEY_UNIT_CARAVELA_REDONDA_STRATEGY': (
		r"The [COLOR_UNIT_TEXT]caravela redonda[COLOR_REVERT] is a fast [COLOR_HIGHLIGHT_TEXT]merchant ship[COLOR_REVERT] with three cargo slots.[NEWLINE]It is a little stronger than the [LINK=UNIT_CARAVEL]caravel[\LINK] and can attack other units, but it rarely stands a chance against [COLOR_HIGHLIGHT_TEXT]warships[COLOR_REVERT] or [LINK=CONCEPT_SMUGGLING]pirate ships[\LINK].[NEWLINE][COLOR_HIGHLIGHT_TEXT]Caravelas redondas[COLOR_REVERT] can be bought in [LINK=CONCEPT_EUROPE]Europe[\LINK] and built in colonies with a [LINK=BUILDING_SHIPYARD]shipyard[\LINK]. Like all ships, they cost only [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK]." + SHIPS_EN,
		r"Die [COLOR_UNIT_TEXT]Quersegelkaravelle[COLOR_REVERT] ist ein schnelles [COLOR_HIGHLIGHT_TEXT]Handelsschiff[COLOR_REVERT] mit drei Frachtplätzen.[NEWLINE]Sie ist etwas stärker als die [LINK=UNIT_CARAVEL]Karavelle[\LINK] und kann angreifen, hat gegen [COLOR_HIGHLIGHT_TEXT]Kriegsschiffe[COLOR_REVERT] oder [LINK=CONCEPT_SMUGGLING]Piratenschiffe[\LINK] aber selten eine Chance.[NEWLINE][COLOR_HIGHLIGHT_TEXT]Quersegelkaravellen[COLOR_REVERT] kann man in [LINK=CONCEPT_EUROPE]Europa[\LINK] kaufen und in Kolonien mit [LINK=BUILDING_SHIPYARD]Schiffswerft[\LINK] bauen. Wie alle Schiffe kosten sie nur [LINK=YIELD_HAMMERS]Produktion[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK]." + SHIPS_DE),
	'TXT_KEY_UNIT_MERCHANTMAN_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Merchantmen[COLOR_REVERT] are moderately expensive [COLOR_HIGHLIGHT_TEXT]merchant ships[COLOR_REVERT].[NEWLINE]With four cargo slots they can ply lucrative [LINK=CONCEPT_TRADE_ROUTE]trade routes[\LINK] with [LINK=CONCEPT_EUROPE]Europe[\LINK].[NEWLINE]They are stronger than [LINK=UNIT_CARAVEL]caravels[\LINK], but no real match for [COLOR_HIGHLIGHT_TEXT]warships[COLOR_REVERT] or [LINK=CONCEPT_SMUGGLING]pirate ships[\LINK].[NEWLINE][COLOR_HIGHLIGHT_TEXT]Merchantmen[COLOR_REVERT] can be bought in [LINK=CONCEPT_EUROPE]Europe[\LINK] and built in colonies with a [LINK=BUILDING_DRYDOCK]drydock[\LINK] or a [LINK=BUILDING_SHIPYARD]shipyard[\LINK]. Like all ships, they cost only [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK]." + SHIPS_EN,
		r"[COLOR_UNIT_TEXT]Handelsschiffe[COLOR_REVERT] sind mäßig teure [COLOR_HIGHLIGHT_TEXT]Frachtschiffe[COLOR_REVERT].[NEWLINE]Mit vier Frachtplätzen eignen sie sich für einträgliche [LINK=CONCEPT_TRADE_ROUTE]Handelsrouten[\LINK] nach [LINK=CONCEPT_EUROPE]Europa[\LINK].[NEWLINE]Sie sind stärker als [LINK=UNIT_CARAVEL]Karavellen[\LINK], aber [COLOR_HIGHLIGHT_TEXT]Kriegsschiffen[COLOR_REVERT] und [LINK=CONCEPT_SMUGGLING]Piratenschiffen[\LINK] kaum gewachsen.[NEWLINE][COLOR_HIGHLIGHT_TEXT]Handelsschiffe[COLOR_REVERT] kann man in [LINK=CONCEPT_EUROPE]Europa[\LINK] kaufen und in Kolonien mit [LINK=BUILDING_DRYDOCK]Trockendock[\LINK] oder [LINK=BUILDING_SHIPYARD]Schiffswerft[\LINK] bauen. Wie alle Schiffe kosten sie nur [LINK=YIELD_HAMMERS]Produktion[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK]." + SHIPS_DE),
	'TXT_KEY_UNIT_GALLEON_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Galleons[COLOR_REVERT] are expensive [COLOR_HIGHLIGHT_TEXT]merchant ships[COLOR_REVERT].[NEWLINE]With six cargo slots they carry more than any other ship, and they are the only ships that can transport [LINK=UNIT_TREASURE]treasures[\LINK].[NEWLINE]They are stronger than [LINK=UNIT_MERCHANTMAN]merchantmen[\LINK], can attack other units and put up a good fight against [LINK=CONCEPT_SMUGGLING]pirate ships[\LINK].[NEWLINE][COLOR_HIGHLIGHT_TEXT]Galleons[COLOR_REVERT] can be bought in [LINK=CONCEPT_EUROPE]Europe[\LINK] and built in colonies with a [LINK=BUILDING_SHIPYARD]shipyard[\LINK]. Like all ships, they cost only [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK]." + SHIPS_EN,
		r"[COLOR_UNIT_TEXT]Galeonen[COLOR_REVERT] sind teure [COLOR_HIGHLIGHT_TEXT]Handelsschiffe[COLOR_REVERT].[NEWLINE]Mit sechs Frachtplätzen tragen sie mehr als jedes andere Schiff, und nur sie können [LINK=UNIT_TREASURE]Schätze[\LINK] transportieren.[NEWLINE]Sie sind stärker als [LINK=UNIT_MERCHANTMAN]Handelsschiffe[\LINK], können angreifen und wehren sich gut gegen [LINK=CONCEPT_SMUGGLING]Piratenschiffe[\LINK].[NEWLINE][COLOR_HIGHLIGHT_TEXT]Galeonen[COLOR_REVERT] kann man in [LINK=CONCEPT_EUROPE]Europa[\LINK] kaufen und in Kolonien mit [LINK=BUILDING_SHIPYARD]Schiffswerft[\LINK] bauen. Wie alle Schiffe kosten sie nur [LINK=YIELD_HAMMERS]Produktion[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK]." + SHIPS_DE),
	'TXT_KEY_UNIT_SLAVE_BARQUE_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Slave barques[COLOR_REVERT] are fairly pricey [COLOR_HIGHLIGHT_TEXT]merchant ships[COLOR_REVERT]. Like ships with hidden nationality, they can sail to [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK]. They carry only [COLOR_HIGHLIGHT_TEXT]goods[COLOR_REVERT] or [COLOR_HIGHLIGHT_TEXT]slaves[COLOR_REVERT], in five cargo slots.[PARAGRAPH:1][COLOR_HIGHLIGHT_TEXT]Slave barques[COLOR_REVERT] can only be bought in [LINK=CONCEPT_AFRICA]Africa[\LINK]; colonies cannot build them." + SHIPS_EN,
		r"[COLOR_UNIT_TEXT]Sklavenbarken[COLOR_REVERT] sind recht teure [COLOR_HIGHLIGHT_TEXT]Handelsschiffe[COLOR_REVERT]. Wie Schiffe mit verborgener Nationalität können sie [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK] anlaufen. Sie befördern in fünf Frachtplätzen nur [COLOR_HIGHLIGHT_TEXT]Waren[COLOR_REVERT] oder [COLOR_HIGHLIGHT_TEXT]Sklaven[COLOR_REVERT].[PARAGRAPH:1][COLOR_HIGHLIGHT_TEXT]Sklavenbarken[COLOR_REVERT] kann man nur in [LINK=CONCEPT_AFRICA]Afrika[\LINK] kaufen; Kolonien können sie nicht bauen." + SHIPS_DE),
	'TXT_KEY_UNIT_PRIVATEER_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Privateers[COLOR_REVERT] are colonial pirates, able to raid enemy vessels, disrupt your foes' [LINK=CONCEPT_TRADE_ROUTE]shipping lanes[\LINK] and cause general mayhem.[NEWLINE]They bear no flag, so you can attack your foes without declaring [LINK=CONCEPT_WAR]war[\LINK]! If you beat a cargo vessel, you may steal some of its goods; privateers carry only goods, not units.[NEWLINE]Like the [LINK=UNIT_PIRATE_FRIGATE]pirate frigate[\LINK], the privateer can sail to [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK].[NEWLINE]Privateers beat most merchant ships, but they are no match for a [LINK=UNIT_FRIGATE]frigate[\LINK].[NEWLINE][COLOR_HIGHLIGHT_TEXT]Privateers[COLOR_REVERT] can be bought in [LINK=CONCEPT_EUROPE]Europe[\LINK] and built in colonies with a [LINK=BUILDING_DRYDOCK]drydock[\LINK] or a [LINK=BUILDING_SHIPYARD]shipyard[\LINK]. Like all ships, they cost only [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK].[PARAGRAPH:2]For more information about piracy, see [LINK=CONCEPT_SMUGGLING]Piracy and Smuggling[\LINK], and for a comparison of all ships that are available, see [LINK=CONCEPT_SHIPS]Ships[\LINK].",
		r"[COLOR_UNIT_TEXT]Kaperschiffe[COLOR_REVERT] sind koloniale Piraten: Sie überfallen feindliche Schiffe, stören die [LINK=CONCEPT_TRADE_ROUTE]Handelswege[\LINK] Ihrer Gegner und stiften allgemein Unruhe.[NEWLINE]Sie fahren unter keiner Flagge; Sie können Gegner also angreifen, ohne [LINK=CONCEPT_WAR]Krieg[\LINK] zu erklären! Besiegen Sie ein Frachtschiff, können Sie einen Teil seiner Waren erbeuten; Kaperschiffe befördern nur Waren, keine Einheiten.[NEWLINE]Wie das [LINK=UNIT_PIRATE_FRIGATE]Piratenschiff[\LINK] kann das Kaperschiff [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK] anlaufen.[NEWLINE]Kaperschiffe besiegen die meisten Handelsschiffe, sind einer [LINK=UNIT_FRIGATE]Fregatte[\LINK] aber nicht gewachsen.[NEWLINE][COLOR_HIGHLIGHT_TEXT]Kaperschiffe[COLOR_REVERT] kann man in [LINK=CONCEPT_EUROPE]Europa[\LINK] kaufen und in Kolonien mit [LINK=BUILDING_DRYDOCK]Trockendock[\LINK] oder [LINK=BUILDING_SHIPYARD]Schiffswerft[\LINK] bauen. Wie alle Schiffe kosten sie nur [LINK=YIELD_HAMMERS]Produktion[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK].[PARAGRAPH:2]Mehr zur Piraterie unter [LINK=CONCEPT_SMUGGLING]Piraterie und Schmuggel[\LINK], einen Vergleich aller verfügbaren Schiffe unter [LINK=CONCEPT_SHIPS]Schiffe[\LINK]."),
	'TXT_KEY_UNIT_PIRATE_FRIGATE_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Pirate frigates[COLOR_REVERT] are colonial pirates, able to raid enemy vessels, disrupt your foes' [LINK=CONCEPT_TRADE_ROUTE]shipping lanes[\LINK] and cause general mayhem.[NEWLINE]They bear no flag, so you can attack your foes without declaring [LINK=CONCEPT_WAR]war[\LINK]! If you beat a cargo vessel, you may steal some of its goods; pirate frigates carry only goods, not units.[PARAGRAPH:1]Like the [LINK=UNIT_PRIVATEER]privateer[\LINK], the pirate frigate can sail to [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK]. It is stronger than a privateer and even has a chance against a [LINK=UNIT_FRIGATE]frigate[\LINK]. [COLOR_HIGHLIGHT_TEXT]Pirate frigates[COLOR_REVERT] can only be bought in [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK] and cannot be built in colonies.[PARAGRAPH:2]For more information about piracy, see [LINK=CONCEPT_SMUGGLING]Piracy and Smuggling[\LINK], and for a comparison of all ships that are available, see [LINK=CONCEPT_SHIPS]Ships[\LINK].",
		r"[COLOR_UNIT_TEXT]Piratenschiffe[COLOR_REVERT] sind koloniale Piraten: Sie überfallen feindliche Schiffe, stören die [LINK=CONCEPT_TRADE_ROUTE]Handelswege[\LINK] Ihrer Gegner und stiften allgemein Unruhe.[NEWLINE]Sie fahren unter keiner Flagge; Sie können Gegner also angreifen, ohne [LINK=CONCEPT_WAR]Krieg[\LINK] zu erklären! Besiegen Sie ein Frachtschiff, können Sie einen Teil seiner Waren erbeuten; Piratenschiffe befördern nur Waren, keine Einheiten.[PARAGRAPH:1]Wie das [LINK=UNIT_PRIVATEER]Kaperschiff[\LINK] kann das Piratenschiff [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK] anlaufen. Es ist stärker als ein Kaperschiff und hat sogar gegen eine [LINK=UNIT_FRIGATE]Fregatte[\LINK] eine Chance. [COLOR_HIGHLIGHT_TEXT]Piratenschiffe[COLOR_REVERT] gibt es nur in [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK] zu kaufen; in Kolonien kann man sie nicht bauen.[PARAGRAPH:2]Mehr zur Piraterie unter [LINK=CONCEPT_SMUGGLING]Piraterie und Schmuggel[\LINK], einen Vergleich aller verfügbaren Schiffe unter [LINK=CONCEPT_SHIPS]Schiffe[\LINK]."),
	'TXT_KEY_UNIT_FRIGATE_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Frigates[COLOR_REVERT] are the strongest warships the colonies can build, capable of sinking merchant ships and [LINK=CONCEPT_SMUGGLING]pirate ships[\LINK].[NEWLINE]Your [LINK=CONCEPT_RELATIONS_TO_KING]King's[\LINK] warships, the [LINK=UNIT_ROYAL_SHIP_OF_THE_LINE]Royal Ships of the Line[\LINK] and the [LINK=UNIT_ROYAL_MAN_O_WAR]Man-o-Wars[\LINK], are stronger still; only several experienced frigates together stand a chance against them.[PARAGRAPH:1][COLOR_HIGHLIGHT_TEXT]Frigates[COLOR_REVERT] can be bought in [LINK=CONCEPT_EUROPE]Europe[\LINK] and built in colonies with a [LINK=BUILDING_SHIPYARD]shipyard[\LINK]. Like all ships, they cost only [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK]." + SHIPS_EN,
		r"[COLOR_UNIT_TEXT]Fregatten[COLOR_REVERT] sind die stärksten Kriegsschiffe, die die Kolonien bauen können; sie versenken Handels- und [LINK=CONCEPT_SMUGGLING]Piratenschiffe[\LINK].[NEWLINE]Die Kriegsschiffe Ihres [LINK=CONCEPT_RELATIONS_TO_KING]Königs[\LINK], die [LINK=UNIT_ROYAL_SHIP_OF_THE_LINE]Königlichen Linienschiffe[\LINK] und die [LINK=UNIT_ROYAL_MAN_O_WAR]Schlachtschiffe[\LINK], sind noch stärker; nur mehrere erfahrene Fregatten zusammen haben gegen sie eine Chance.[PARAGRAPH:1][COLOR_HIGHLIGHT_TEXT]Fregatten[COLOR_REVERT] kann man in [LINK=CONCEPT_EUROPE]Europa[\LINK] kaufen und in Kolonien mit [LINK=BUILDING_SHIPYARD]Schiffswerft[\LINK] bauen. Wie alle Schiffe kosten sie nur [LINK=YIELD_HAMMERS]Produktion[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK]." + SHIPS_DE),
	'TXT_KEY_UNIT_SHIP_OF_THE_LINE_STRATEGY': (
		r"The [COLOR_UNIT_TEXT]Royal Ship of the Line[COLOR_REVERT] is a warship of your [LINK=CONCEPT_RELATIONS_TO_KING]King[\LINK]; the colonies cannot build or buy it. It is stronger than any [LINK=UNIT_FRIGATE]frigate[\LINK], and in the [LINK=CONCEPT_INDEPENDENCE_WAR]War of Independence[\LINK] it escorts the Royal Expeditionary Force together with the [LINK=UNIT_ROYAL_MAN_O_WAR]Man-o-Wars[\LINK]." + SHIPS_EN,
		r"Das [COLOR_UNIT_TEXT]Königliche Linienschiff[COLOR_REVERT] ist ein Kriegsschiff Ihres [LINK=CONCEPT_RELATIONS_TO_KING]Königs[\LINK]; die Kolonien können es weder bauen noch kaufen. Es ist stärker als jede [LINK=UNIT_FRIGATE]Fregatte[\LINK] und begleitet im [LINK=CONCEPT_INDEPENDENCE_WAR]Unabhängigkeitskrieg[\LINK] zusammen mit den [LINK=UNIT_ROYAL_MAN_O_WAR]Schlachtschiffen[\LINK] die königliche Expeditionsarmee." + SHIPS_DE),
	'TXT_KEY_UNIT_ROYAL_MAN_O_WAR_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Man-o-Wars[COLOR_REVERT] are the absolute monarchs of the sea. Only your [LINK=CONCEPT_RELATIONS_TO_KING]King[\LINK] has them; the colonies can neither build nor buy them.[NEWLINE]In the [LINK=CONCEPT_INDEPENDENCE_WAR]War of Independence[\LINK] the King sends wave after wave of Man-o-Wars to carry his Royal Expeditionary Force to your shores. Only several [LINK=UNIT_FRIGATE]frigates[\LINK] together can hope to sink one. Fortunately, to win the War of Independence you only have to defeat the King's land units, not his warships." + SHIPS_EN,
		r"[COLOR_UNIT_TEXT]Schlachtschiffe[COLOR_REVERT] sind die unumschränkten Herrscher der Meere. Nur Ihr [LINK=CONCEPT_RELATIONS_TO_KING]König[\LINK] hat sie; die Kolonien können sie weder bauen noch kaufen.[NEWLINE]Im [LINK=CONCEPT_INDEPENDENCE_WAR]Unabhängigkeitskrieg[\LINK] schickt der König Welle um Welle von Schlachtschiffen, die seine Expeditionsarmee an Ihre Küsten bringen. Nur mehrere [LINK=UNIT_FRIGATE]Fregatten[\LINK] zusammen können hoffen, eines zu versenken. Zum Glück müssen Sie für den Sieg im Unabhängigkeitskrieg nur die Landtruppen des Königs schlagen, nicht seine Kriegsschiffe." + SHIPS_DE),
	# wagons
	'TXT_KEY_UNIT_OXCART_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Oxcarts[COLOR_REVERT] are the most basic land [LINK=CONCEPT_TRANSPORT]transport units[\LINK].[NEWLINE]They are cheap and useful for moving goods early in the game between settlements that are close to each other. They have 2 cargo slots.[NEWLINE]They cost [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK] and do not need any particular building in the settlement.",
		r"[COLOR_UNIT_TEXT]Ochsenkarren[COLOR_REVERT] sind die einfachsten [LINK=CONCEPT_TRANSPORT]Transporteinheiten[\LINK] an Land.[NEWLINE]Sie sind billig und nützlich, um früh im Spiel Waren zwischen nahe beieinander liegenden Siedlungen zu bewegen. Sie haben 2 Frachtplätze.[NEWLINE]Sie kosten [LINK=YIELD_HAMMERS]Produktion[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK] und brauchen kein besonderes Gebäude in der Siedlung."),
	'TXT_KEY_UNIT_WAGON_TRAIN_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Wagon trains[COLOR_REVERT] are land [LINK=CONCEPT_TRANSPORT]transport units[\LINK] that move goods over land from one settlement to another and connect inland settlements to your [LINK=CONCEPT_TRADE_ROUTE]trade network[\LINK].[NEWLINE]They have 2 cargo slots, are faster than [LINK=UNIT_OXCART]oxcarts[\LINK] and carry only goods, not units.[NEWLINE]Wagon trains cannot defend themselves: a rival European power captures them with their cargo, and [LINK=CONCEPT_NATIVES]Natives[\LINK] destroy both.[NEWLINE][COLOR_HIGHLIGHT_TEXT]Wagon trains[COLOR_REVERT] need no particular building; they cost [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK].",
		r"[COLOR_UNIT_TEXT]Planwagen[COLOR_REVERT] sind [LINK=CONCEPT_TRANSPORT]Transporteinheiten[\LINK], die Waren über Land von Siedlung zu Siedlung bringen und Siedlungen im Landesinneren an Ihr [LINK=CONCEPT_TRADE_ROUTE]Handelsnetz[\LINK] anbinden.[NEWLINE]Sie haben 2 Frachtplätze, sind schneller als [LINK=UNIT_OXCART]Ochsenkarren[\LINK] und befördern nur Waren, keine Einheiten.[NEWLINE]Planwagen können sich nicht verteidigen: Eine rivalisierende europäische Macht erbeutet sie samt Ladung, [LINK=CONCEPT_NATIVES]Ureinwohner[\LINK] vernichten beides.[NEWLINE][COLOR_HIGHLIGHT_TEXT]Planwagen[COLOR_REVERT] brauchen kein besonderes Gebäude; sie kosten [LINK=YIELD_HAMMERS]Produktion[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK]."),
	'TXT_KEY_UNIT_TREK_STRATEGY': (
		r"[COLOR_UNIT_TEXT]Treks[COLOR_REVERT] are land [LINK=CONCEPT_TRANSPORT]transport units[\LINK] that move goods from one settlement to the next and connect inland settlements to your [LINK=CONCEPT_TRADE_ROUTE]trade network[\LINK].[NEWLINE]With 4 cargo slots they are the largest land transport.[NEWLINE]Like [LINK=UNIT_WAGON_TRAIN]wagon trains[\LINK], they cannot defend themselves: a rival European power captures them with their cargo, and [LINK=CONCEPT_NATIVES]Natives[\LINK] destroy both.[NEWLINE][COLOR_HIGHLIGHT_TEXT]Treks[COLOR_REVERT] can be built once a [LINK=BUILDING_LUMBER_MILL]lumber mill[\LINK] or its upgrade stands in the colony; they cost [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK].",
		r"[COLOR_UNIT_TEXT]Trecks[COLOR_REVERT] sind [LINK=CONCEPT_TRANSPORT]Transporteinheiten[\LINK], die Waren über Land von Siedlung zu Siedlung bringen und Siedlungen im Landesinneren an Ihr [LINK=CONCEPT_TRADE_ROUTE]Handelsnetz[\LINK] anbinden.[NEWLINE]Mit 4 Frachtplätzen sind sie der größte Landtransport.[NEWLINE]Wie [LINK=UNIT_WAGON_TRAIN]Planwagen[\LINK] können sie sich nicht verteidigen: Eine rivalisierende europäische Macht erbeutet sie samt Ladung, [LINK=CONCEPT_NATIVES]Ureinwohner[\LINK] vernichten beides.[NEWLINE][COLOR_HIGHLIGHT_TEXT]Trecks[COLOR_REVERT] können gebaut werden, sobald ein [LINK=BUILDING_LUMBER_MILL]Sägewerk[\LINK] oder dessen Ausbaustufe in der Kolonie steht; sie kosten [LINK=YIELD_HAMMERS]Produktion[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK]."),
})


# Concepts (Civilopedia essays) that were mostly about goods, ships or systems that are gone: short, correct text
FIX.update({
	'TXT_KEY_CONCEPT_GUNS': ('Guns and Cannons', 'Schusswaffen und Kanonen'),
	'TXT_KEY_CONCEPT_CATTLE_OR_SHEEP_BREEDING': ('Breeding Horses', 'Pferdezucht'),
	'TXT_KEY_CONCEPT_WHALING': ('Fishing', 'Fischfang'),
	'TXT_KEY_CONCEPT_GUNS_PEDIA': (
		r"[H1]GUNS AND CANNONS[\H1][PARAGRAPH:2][LINK=YIELD_MUSKETS]Guns[\LINK] and [LINK=YIELD_CANNONS]cannons[\LINK] are the tools of [LINK=CONCEPT_VICTORY]victory[\LINK]. Without weapons you risk being overwhelmed by [LINK=CONCEPT_NATIVES]Natives[\LINK], [LINK=CONCEPT_RIVAL_COLONIES]rival colonies[\LINK] or, in the war for independence, by your own [LINK=CONCEPT_RELATIONS_TO_KING]King[\LINK].[PARAGRAPH:2][BOLD]Manufacturing Weapons[\BOLD][PARAGRAPH:1]Both are made from [LINK=YIELD_TOOLS]tools[\LINK] in the [LINK=BUILDING_ARMORY]armoury[\LINK], the [LINK=BUILDING_MAGAZINE]magazine[\LINK] or the [LINK=BUILDING_ARSENAL]arsenal[\LINK]: a colonist in the [LINK=PROFESSION_GUNSMITH]gunsmith[\LINK] profession makes guns, one in the [LINK=PROFESSION_CANNONSMITH]cannonsmith[\LINK] profession makes cannons. [LINK=UNIT_GUNSMITH]Master gunsmiths[\LINK] make twice as much in both professions. The King regards large stocks of weapons in the colonies as a threat, and the same goes for a large army.[PARAGRAPH:2][BOLD]Using Weapons[\BOLD][PARAGRAPH:1]Guns equip the [LINK=PROFESSION_TOWN_GUARD]town guard[\LINK], the [LINK=PROFESSION_COLONIAL_MILITIA]colonial militia[\LINK] and the [LINK=PROFESSION_LINE_INFANTRY]line infantry[\LINK]; with [LINK=YIELD_HORSES]horses[\LINK] they equip the [LINK=PROFESSION_DRAGOON]dragoon[\LINK] and the [LINK=PROFESSION_HEAVY_CAVALRY]heavy cavalry[\LINK]. Cannons equip [LINK=PROFESSION_LIGHT_ARTILLERY]artillery[\LINK]. Ships need no weapons; they cost only production and tools.[PARAGRAPH:1]Guns are also useful in the warehouse: if one of your [LINK=CONCEPT_SETTLEMENTS]settlements[\LINK] is attacked and enough guns are on hand, the citizens arm themselves and fight back.",
		r"[H1]SCHUSSWAFFEN UND KANONEN[\H1][PARAGRAPH:2][LINK=YIELD_MUSKETS]Schusswaffen[\LINK] und [LINK=YIELD_CANNONS]Kanonen[\LINK] sind die Werkzeuge des [LINK=CONCEPT_VICTORY]Sieges[\LINK]. Ohne Waffen droht Ihnen, von [LINK=CONCEPT_NATIVES]Ureinwohnern[\LINK], [LINK=CONCEPT_RIVAL_COLONIES]rivalisierenden Kolonien[\LINK] oder im Unabhängigkeitskrieg von Ihrem eigenen [LINK=CONCEPT_RELATIONS_TO_KING]König[\LINK] überrannt zu werden.[PARAGRAPH:2][BOLD]Herstellung[\BOLD][PARAGRAPH:1]Beide entstehen aus [LINK=YIELD_TOOLS]Eisenwaren[\LINK] in der [LINK=BUILDING_ARMORY]Waffenkammer[\LINK], dem [LINK=BUILDING_MAGAZINE]Magazin[\LINK] oder dem [LINK=BUILDING_ARSENAL]Arsenal[\LINK]: Ein Kolonist im Beruf [LINK=PROFESSION_GUNSMITH]Büchsenmacher[\LINK] fertigt Schusswaffen, einer im Beruf [LINK=PROFESSION_CANNONSMITH]Stückgießer[\LINK] gießt Kanonen. [LINK=UNIT_GUNSMITH]Büchsenmeister[\LINK] schaffen in beiden Berufen doppelt so viel. Große Waffenlager in den Kolonien sieht der König als Bedrohung, ebenso ein großes Heer.[PARAGRAPH:2][BOLD]Verwendung[\BOLD][PARAGRAPH:1]Schusswaffen rüsten [LINK=PROFESSION_TOWN_GUARD]Stadtwache[\LINK], [LINK=PROFESSION_COLONIAL_MILITIA]Kolonialmiliz[\LINK] und [LINK=PROFESSION_LINE_INFANTRY]Linieninfanterie[\LINK] aus, zusammen mit [LINK=YIELD_HORSES]Pferden[\LINK] auch [LINK=PROFESSION_DRAGOON]Dragoner[\LINK] und [LINK=PROFESSION_HEAVY_CAVALRY]Schwere Kavallerie[\LINK]. Kanonen rüsten [LINK=PROFESSION_LIGHT_ARTILLERY]Artillerie[\LINK] aus. Schiffe brauchen keine Waffen; sie kosten nur Produktion und Eisenwaren.[PARAGRAPH:1]Auch im Lager sind Schusswaffen nützlich: Wird eine Ihrer [LINK=CONCEPT_SETTLEMENTS]Siedlungen[\LINK] angegriffen und sind genug Schusswaffen vorrätig, bewaffnen sich die Bürger und wehren sich."),
	'TXT_KEY_CONCEPT_UNIT_EQUIPMENT_PEDIA': (
		r"[PARAGRAPH:2]Units in certain professions need equipment. This section shows what each profession needs. The amount depends on the game speed; hover your mouse over the goods in the colony or Europe screen to see exactly how much is needed.[PARAGRAPH:2][COLOR_HIGHLIGHT_TEXT]Civilian units[COLOR_REVERT][NEWLINE][LINK=PROFESSION_MISSIONARY]Missionary[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_BAKERY_GOODS]Provisions[\LINK][NEWLINE][LINK=PROFESSION_PIONEER]Pioneer[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_BAKERY_GOODS]Provisions[\LINK] + [LINK=YIELD_TOOLS]Tools[\LINK][NEWLINE][LINK=PROFESSION_SETTLER]Settler[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_FOOD]Food[\LINK] + [LINK=YIELD_LUMBER]Lumber[\LINK] + [LINK=YIELD_HORSES]Horses[\LINK] + [LINK=YIELD_TOOLS]Tools[\LINK][NEWLINE][LINK=PROFESSION_SCOUT]Scout[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_HORSES]Horses[\LINK] + [LINK=YIELD_BAKERY_GOODS]Provisions[\LINK][NEWLINE][LINK=PROFESSION_NATIVE_TRADER]Native Trader[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_HOUSEHOLD_GOODS]Trade Goods[\LINK][PARAGRAPH:2][COLOR_HIGHLIGHT_TEXT]Military units[COLOR_REVERT][NEWLINE][LINK=PROFESSION_TOWN_GUARD]Town Guard[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_MUSKETS]Guns[\LINK] + [LINK=YIELD_BAKERY_GOODS]Provisions[\LINK][NEWLINE][LINK=PROFESSION_COLONIAL_MILITIA]Colonial Militia[\LINK] and [LINK=PROFESSION_LINE_INFANTRY]Line Infantry[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_MUSKETS]Guns[\LINK][NEWLINE][LINK=PROFESSION_DRAGOON]Dragoon[\LINK] and [LINK=PROFESSION_HEAVY_CAVALRY]Heavy Cavalry[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_HORSES]Horses[\LINK] + [LINK=YIELD_MUSKETS]Guns[\LINK][PARAGRAPH:2][COLOR_HIGHLIGHT_TEXT]Artillery[COLOR_REVERT][NEWLINE][LINK=PROFESSION_LIGHT_ARTILLERY]Light[\LINK] and [LINK=PROFESSION_HEAVY_ARTILLERY]Heavy[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_CANNONS]Cannons[\LINK]",
		r"[PARAGRAPH:2]Einheiten in bestimmten Berufen brauchen Ausrüstung. Hier sehen Sie, was jeder Beruf braucht. Die Menge hängt von der Spielgeschwindigkeit ab; fahren Sie im Kolonie- oder Europabildschirm mit der Maus über die Ware, um die genaue Menge zu sehen.[PARAGRAPH:2][COLOR_HIGHLIGHT_TEXT]Zivile Einheiten[COLOR_REVERT][NEWLINE][LINK=PROFESSION_MISSIONARY]Missionar[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_BAKERY_GOODS]Proviant[\LINK][NEWLINE][LINK=PROFESSION_PIONEER]Pionier[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_BAKERY_GOODS]Proviant[\LINK] + [LINK=YIELD_TOOLS]Eisenwaren[\LINK][NEWLINE][LINK=PROFESSION_SETTLER]Siedlungsgründer[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_FOOD]Nahrung[\LINK] + [LINK=YIELD_LUMBER]Holz[\LINK] + [LINK=YIELD_HORSES]Pferde[\LINK] + [LINK=YIELD_TOOLS]Eisenwaren[\LINK][NEWLINE][LINK=PROFESSION_SCOUT]Späher[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_HORSES]Pferde[\LINK] + [LINK=YIELD_BAKERY_GOODS]Proviant[\LINK][NEWLINE][LINK=PROFESSION_NATIVE_TRADER]Ureinwohnerhändler[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_HOUSEHOLD_GOODS]Handelswaren[\LINK][PARAGRAPH:2][COLOR_HIGHLIGHT_TEXT]Militärische Einheiten[COLOR_REVERT][NEWLINE][LINK=PROFESSION_TOWN_GUARD]Stadtwache[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_MUSKETS]Schusswaffen[\LINK] + [LINK=YIELD_BAKERY_GOODS]Proviant[\LINK][NEWLINE][LINK=PROFESSION_COLONIAL_MILITIA]Kolonialmiliz[\LINK] und [LINK=PROFESSION_LINE_INFANTRY]Linieninfanterie[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_MUSKETS]Schusswaffen[\LINK][NEWLINE][LINK=PROFESSION_DRAGOON]Dragoner[\LINK] und [LINK=PROFESSION_HEAVY_CAVALRY]Schwere Kavallerie[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_HORSES]Pferde[\LINK] + [LINK=YIELD_MUSKETS]Schusswaffen[\LINK][PARAGRAPH:2][COLOR_HIGHLIGHT_TEXT]Artillerie[COLOR_REVERT][NEWLINE][LINK=PROFESSION_LIGHT_ARTILLERY]Leichte[\LINK] und [LINK=PROFESSION_HEAVY_ARTILLERY]Schwere[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_CANNONS]Kanonen[\LINK]"),
	'TXT_KEY_CONCEPT_CATTLE_OR_SHEEP_BREEDING_PEDIA': (
		r"[H1]Breeding Horses[\H1][PARAGRAPH:2][LINK=YIELD_HORSES]Horses[\LINK] are the only livestock in this game. They are bred on plots outside the colony, not in buildings.[PARAGRAPH:2][BOLD]How Breeding Works[\BOLD][PARAGRAPH:1]Some horses must already be in the colony; your first horses come from [LINK=CONCEPT_EUROPE]Europe[\LINK] or another colony.[PARAGRAPH:1]A colonist in the [LINK=PROFESSION_RANCHER]horse breeder[\LINK] profession on a horse-yielding plot raises the number of new horses; an [LINK=UNIT_RANCHER]expert horse breeder[\LINK] breeds 3 more. Rivers, the [LINK=BONUS_HORSES]horses[\LINK] bonus and [LINK=IMPROVEMENT_PASTURE]pastures[\LINK] built by [LINK=PROFESSION_PIONEER]pioneers[\LINK] help, and [LINK=BUILDING_STABLE]stables[\LINK] (+20%), [LINK=BUILDING_RANCH]large stables[\LINK] (+25%) and the [LINK=BUILDING_HORSE_MARKET]Grand Horse Market[\LINK] (+50%) add to it.[PARAGRAPH:2][BOLD]Use of Horses[\BOLD][PARAGRAPH:1]Horses equip [LINK=PROFESSION_SCOUT]scouts[\LINK], [LINK=PROFESSION_SETTLER]settlers[\LINK], [LINK=PROFESSION_DRAGOON]dragoons[\LINK] and cavalry. [LINK=CONCEPT_NATIVES]Natives[\LINK] are eager to buy them, but Native mounted warriors are stronger and faster, so be careful whom you sell horses to!",
		r"[H1]Pferdezucht[\H1][PARAGRAPH:2][LINK=YIELD_HORSES]Pferde[\LINK] sind das einzige Vieh in diesem Spiel. Sie werden auf Feldern außerhalb der Kolonie gezüchtet, nicht in Gebäuden.[PARAGRAPH:2][BOLD]So funktioniert die Zucht[\BOLD][PARAGRAPH:1]In der Kolonie müssen schon einige Pferde sein; die ersten kommen aus [LINK=CONCEPT_EUROPE]Europa[\LINK] oder einer anderen Kolonie.[PARAGRAPH:1]Ein Kolonist im Beruf [LINK=PROFESSION_RANCHER]Pferdezüchter[\LINK] auf einem Feld, das Pferde liefert, erhöht die Zahl neuer Pferde; ein [LINK=UNIT_RANCHER]Erfahrener Pferdezüchter[\LINK] züchtet 3 mehr. Flüsse, die Bonusressource [LINK=BONUS_HORSES]Pferde[\LINK] und [LINK=IMPROVEMENT_PASTURE]Ranches[\LINK], die [LINK=PROFESSION_PIONEER]Pioniere[\LINK] bauen, helfen; [LINK=BUILDING_STABLE]Stallungen[\LINK] (+20 %), [LINK=BUILDING_RANCH]Große Stallungen[\LINK] (+25 %) und der [LINK=BUILDING_HORSE_MARKET]Große Pferdemarkt[\LINK] (+50 %) legen noch etwas drauf.[PARAGRAPH:2][BOLD]Verwendung[\BOLD][PARAGRAPH:1]Pferde brauchen [LINK=PROFESSION_SCOUT]Späher[\LINK], [LINK=PROFESSION_SETTLER]Siedlungsgründer[\LINK], [LINK=PROFESSION_DRAGOON]Dragoner[\LINK] und Kavallerie. [LINK=CONCEPT_NATIVES]Ureinwohner[\LINK] kaufen sie gern, aber berittene Krieger der Ureinwohner sind stärker und schneller; überlegen Sie also, wem Sie Pferde verkaufen!"),
	'TXT_KEY_CONCEPT_ANIMALS_PEDIA': (
		r"[H1]WILD ANIMALS[\H1][PARAGRAPH:2]In this version of the game there are no wild animals. Units outside your settlements are only threatened by [LINK=CONCEPT_NATIVES]Natives[\LINK], [LINK=CONCEPT_RIVAL_COLONIES]rival colonies[\LINK] and [LINK=CONCEPT_SMUGGLING]pirates[\LINK].",
		r"[H1]WILDE TIERE[\H1][PARAGRAPH:2]In dieser Spielversion gibt es keine wilden Tiere. Einheiten außerhalb Ihrer Siedlungen drohen nur Gefahren durch [LINK=CONCEPT_NATIVES]Ureinwohner[\LINK], [LINK=CONCEPT_RIVAL_COLONIES]rivalisierende Kolonien[\LINK] und [LINK=CONCEPT_SMUGGLING]Piraten[\LINK]."),
	'TXT_KEY_CONCEPT_WHALING_PEDIA': (
		r"[H1]FISHING[\H1][PARAGRAPH:2]Whaling and fishing boats are not part of this version of the game. Coastal colonies get their [LINK=YIELD_FOOD]food[\LINK] from the sea directly: a colonist working a water plot next to the colony catches fish once the colony has a [LINK=BUILDING_LANDING_STAGE]pier[\LINK]; the [LINK=BUILDING_DOCK]dock[\LINK] raises the catch. Without them only plots with a food bonus such as [LINK=BONUS_FISH]fish[\LINK] give food.[PARAGRAPH:2]For more information, see [LINK=CONCEPT_FOOD]Food[\LINK].",
		r"[H1]FISCHFANG[\H1][PARAGRAPH:2]Walfang und Fischerboote gibt es in dieser Spielversion nicht. Küstenkolonien holen ihre [LINK=YIELD_FOOD]Nahrung[\LINK] direkt aus dem Meer: Ein Kolonist auf einem Wasserfeld neben der Kolonie fängt Fisch, sobald die Kolonie einen [LINK=BUILDING_LANDING_STAGE]Landungssteg[\LINK] hat; der [LINK=BUILDING_DOCK]Hafen[\LINK] erhöht den Fang. Ohne sie geben nur Felder mit einer Nahrungsressource wie [LINK=BONUS_FISH]Fisch[\LINK] Nahrung.[PARAGRAPH:2]Für weitere Informationen siehe [LINK=CONCEPT_FOOD]Nahrung[\LINK]."),
	'TXT_KEY_CONCEPT_PRODUCTION_CHAINS_PEDIA': (
		r"[H1]PRODUCTION CHAINS[\H1][PARAGRAPH:2]Raw materials from the land are turned into more valuable goods in the workshops of your colonies. Every chain has one workshop line with three levels and its own master craftsman, who makes twice as much.[PARAGRAPH:2][BOLD]The chains[\BOLD][NEWLINE][ICON_BULLET][LINK=YIELD_FOOD]Food[\LINK] &gt; [LINK=YIELD_BAKERY_GOODS]provisions[\LINK] (baker) or [LINK=YIELD_BEER]beer[\LINK] (brewer)[NEWLINE][ICON_BULLET][LINK=YIELD_SUGAR]Sugar[\LINK] &gt; [LINK=YIELD_RUM]rum[\LINK] (distiller)[NEWLINE][ICON_BULLET][LINK=YIELD_TOBACCO]Tobacco[\LINK] &gt; [LINK=YIELD_CIGARS]cigars[\LINK] (cigar maker)[NEWLINE][ICON_BULLET][LINK=YIELD_COTTON]Cotton[\LINK] &gt; [LINK=YIELD_CLOTH]cloth[\LINK] (weaver) &gt; [LINK=YIELD_FESTIVE_CLOTHES]formal clothes[\LINK] (tailor)[NEWLINE][ICON_BULLET][LINK=YIELD_FUR]Fur[\LINK] &gt; [LINK=YIELD_COATS]coats[\LINK] (coat maker); coats + cloth &gt; [LINK=YIELD_PADDED_LEATHER_COATS]lined coats[\LINK] (upholsterer)[NEWLINE][ICON_BULLET][LINK=YIELD_LUMBER]Lumber[\LINK] &gt; [LINK=YIELD_HAMMERS]production[\LINK] (carpenter) or [LINK=YIELD_FURNITURE]furniture[\LINK] (furniture maker); furniture + cloth &gt; [LINK=YIELD_PADDED_FURNITURE]upholstered furniture[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_ORE]Ore[\LINK] &gt; [LINK=YIELD_TOOLS]tools[\LINK] (toolsmith) &gt; [LINK=YIELD_MUSKETS]guns[\LINK] (gunsmith) or [LINK=YIELD_CANNONS]cannons[\LINK] (cannonsmith)[NEWLINE][ICON_BULLET][LINK=YIELD_GOLD]Silver[\LINK] + tools &gt; [LINK=YIELD_LUXURY_GOODS]silverware[\LINK] (silversmith)[PARAGRAPH:2][LINK=YIELD_HORSES]Horses[\LINK] are bred, not made; see [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Breeding Horses[\LINK]. You can sell at every stage; compare the prices of raw material and finished goods.",
		r"[H1]PRODUKTIONSKETTEN[\H1][PARAGRAPH:2]Rohstoffe vom Land werden in den Werkstätten Ihrer Kolonien zu wertvolleren Waren verarbeitet. Jede Kette hat eine Werkstattreihe mit drei Stufen und einen eigenen Meister, der doppelt so viel schafft.[PARAGRAPH:2][BOLD]Die Ketten[\BOLD][NEWLINE][ICON_BULLET][LINK=YIELD_FOOD]Nahrung[\LINK] &gt; [LINK=YIELD_BAKERY_GOODS]Proviant[\LINK] (Bäcker) oder [LINK=YIELD_BEER]Bier[\LINK] (Bierbrauer)[NEWLINE][ICON_BULLET][LINK=YIELD_SUGAR]Zucker[\LINK] &gt; [LINK=YIELD_RUM]Rum[\LINK] (Brenner)[NEWLINE][ICON_BULLET][LINK=YIELD_TOBACCO]Tabak[\LINK] &gt; [LINK=YIELD_CIGARS]Zigarren[\LINK] (Zigarrendreher)[NEWLINE][ICON_BULLET][LINK=YIELD_COTTON]Baumwolle[\LINK] &gt; [LINK=YIELD_CLOTH]Stoffe[\LINK] (Weber) &gt; [LINK=YIELD_FESTIVE_CLOTHES]Festliche Kleidung[\LINK] (Schneider)[NEWLINE][ICON_BULLET][LINK=YIELD_FUR]Felle[\LINK] &gt; [LINK=YIELD_COATS]Pelzmäntel[\LINK] (Kürschner); Pelzmäntel + Stoffe &gt; [LINK=YIELD_PADDED_LEATHER_COATS]Gefütterte Mäntel[\LINK] (Polsterer)[NEWLINE][ICON_BULLET][LINK=YIELD_LUMBER]Holz[\LINK] &gt; [LINK=YIELD_HAMMERS]Produktion[\LINK] (Zimmermann) oder [LINK=YIELD_FURNITURE]Möbel[\LINK] (Möbelschreiner); Möbel + Stoffe &gt; [LINK=YIELD_PADDED_FURNITURE]Polstermöbel[\LINK][NEWLINE][ICON_BULLET][LINK=YIELD_ORE]Eisenerz[\LINK] &gt; [LINK=YIELD_TOOLS]Eisenwaren[\LINK] (Werkzeugschmied) &gt; [LINK=YIELD_MUSKETS]Schusswaffen[\LINK] (Büchsenmacher) oder [LINK=YIELD_CANNONS]Kanonen[\LINK] (Stückgießer)[NEWLINE][ICON_BULLET][LINK=YIELD_GOLD]Silber[\LINK] + Eisenwaren &gt; [LINK=YIELD_LUXURY_GOODS]Silberwaren[\LINK] (Silberschmied)[PARAGRAPH:2][LINK=YIELD_HORSES]Pferde[\LINK] werden gezüchtet, nicht hergestellt; siehe [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Pferdezucht[\LINK]. Verkaufen können Sie auf jeder Stufe; vergleichen Sie die Preise von Rohstoff und Fertigware."),
	'TXT_KEY_CONCEPT_SHIPS_PEDIA': (
		r"[H1]SHIPS[\H1][PARAGRAPH:2]Ships carry your colonists and goods across the ocean to [LINK=CONCEPT_EUROPE]Europe[\LINK], [LINK=CONCEPT_AFRICA]Africa[\LINK] and [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK] and along the coast. They can be bought in Europe or built in coastal colonies on normal (not shallow) coast. All ships cost only [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK].[PARAGRAPH:2][BOLD]Drydock[\BOLD][NEWLINE][ICON_BULLET][LINK=UNIT_CARAVEL]Caravel[\LINK]: 2 cargo slots, cheap and fast[NEWLINE][ICON_BULLET][LINK=UNIT_MERCHANTMAN]Merchantman[\LINK]: 4 cargo slots[NEWLINE][ICON_BULLET][LINK=UNIT_PRIVATEER]Privateer[\LINK]: sails without a flag and raids enemy ships[PARAGRAPH:1][BOLD]Shipyard[\BOLD] (additionally)[NEWLINE][ICON_BULLET][LINK=UNIT_CARAVELA_REDONDA]Caravela redonda[\LINK]: 3 cargo slots[NEWLINE][ICON_BULLET][LINK=UNIT_GALLEON]Galleon[\LINK]: 6 cargo slots, the only ship that carries treasure[NEWLINE][ICON_BULLET][LINK=UNIT_FRIGATE]Frigate[\LINK]: the strongest warship of the colonies[PARAGRAPH:2]The [LINK=UNIT_SLAVE_BARQUE]slave barque[\LINK] (5 cargo slots, goods and slaves only) can only be bought in [LINK=CONCEPT_AFRICA]Africa[\LINK]. The [LINK=CONCEPT_RELATIONS_TO_KING]King[\LINK] has stronger warships of his own (royal frigates, Royal Ships of the Line and Man-o-Wars), and pirate ships can be bought in [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK].",
		r"[H1]SCHIFFE[\H1][PARAGRAPH:2]Schiffe bringen Ihre Kolonisten und Waren über den Ozean nach [LINK=CONCEPT_EUROPE]Europa[\LINK], [LINK=CONCEPT_AFRICA]Afrika[\LINK] und [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK] und entlang der Küste. Man kann sie in Europa kaufen oder in Küstenkolonien an normaler (nicht flacher) Küste bauen. Alle Schiffe kosten nur [LINK=YIELD_HAMMERS]Produktion[\LINK] und [LINK=YIELD_TOOLS]Eisenwaren[\LINK].[PARAGRAPH:2][BOLD]Trockendock[\BOLD][NEWLINE][ICON_BULLET][LINK=UNIT_CARAVEL]Karavelle[\LINK]: 2 Frachtplätze, billig und schnell[NEWLINE][ICON_BULLET][LINK=UNIT_MERCHANTMAN]Handelsschiff[\LINK]: 4 Frachtplätze[NEWLINE][ICON_BULLET][LINK=UNIT_PRIVATEER]Kaperschiff[\LINK]: fährt ohne Flagge und überfällt feindliche Schiffe[PARAGRAPH:1][BOLD]Schiffswerft[\BOLD] (zusätzlich)[NEWLINE][ICON_BULLET][LINK=UNIT_CARAVELA_REDONDA]Quersegelkaravelle[\LINK]: 3 Frachtplätze[NEWLINE][ICON_BULLET][LINK=UNIT_GALLEON]Galeone[\LINK]: 6 Frachtplätze, das einzige Schiff, das Schätze befördert[NEWLINE][ICON_BULLET][LINK=UNIT_FRIGATE]Fregatte[\LINK]: das stärkste Kriegsschiff der Kolonien[PARAGRAPH:2]Die [LINK=UNIT_SLAVE_BARQUE]Sklavenbarke[\LINK] (5 Frachtplätze, nur Waren und Sklaven) kann man nur in [LINK=CONCEPT_AFRICA]Afrika[\LINK] kaufen. Der [LINK=CONCEPT_RELATIONS_TO_KING]König[\LINK] hat eigene, stärkere Kriegsschiffe (Königliche Fregatten, Königliche Linienschiffe und Schlachtschiffe), und Piratenschiffe gibt es in [LINK=CONCEPT_PORT_ROYAL]Port Royal[\LINK] zu kaufen."),
})

SUB.update({
	# loading-screen hints
	# education: the Great University is locked
	'TXT_KEY_BUILDING_SCHOOLHOUSE_STRATEGY': [
		('EN', r", a [LINK=BUILDING_UNIVERSITY]university[\LINK] or even a [LINK=BUILDING_GREAT_UNIVERSITY]Great University[\LINK], where", r" or a [LINK=BUILDING_UNIVERSITY]university[\LINK], where"),
		('DE', r"in einer Akademie und Universität vier und in der Elitehochschule gar fünf.", r"in einer Akademie und Universität vier.")],
	'TXT_KEY_BUILDING_COLLEGE_STRATEGY': [
		('EN', r" or even a [LINK=BUILDING_GREAT_UNIVERSITY]great university[\LINK], which", r", which"),
		('DE', r"in einer Akademie und Universität vier und in der Elitehochschule gar fünf.", r"in einer Akademie und Universität vier.")],
	'TXT_KEY_BUILDING_UNIVERSITY_STRATEGY': [
		('EN', r"in a college and university four and in the Great University five.", r"in a college and university four."),
		('EN', r" To teach faster the university must become a [LINK=BUILDING_GREAT_UNIVERSITY]Great University[\LINK], accepting more students.", ''),
		('DE', r"in einer Akademie und Universität vier und in der Elitehochschule gar fünf.", r"in einer Akademie und Universität vier.")],
	'TXT_KEY_CONCEPT_TRAINING_PEDIA': [
		('EN', r", [LINK=BUILDING_UNIVERSITY]university[\LINK] or [LINK=BUILDING_GREAT_UNIVERSITY]great university[\LINK], citizens", r" or [LINK=BUILDING_UNIVERSITY]university[\LINK], citizens"),
		('EN', r", [LINK=BUILDING_UNIVERSITY]university[\LINK] and [LINK=BUILDING_GREAT_UNIVERSITY]great university[\LINK].", r" and [LINK=BUILDING_UNIVERSITY]university[\LINK]."),
		('DE', r"in einer Akademie und Universität vier und in der Elitehochschule gar fünf.", r"in einer Akademie und Universität vier.")],
	'TXT_KEY_PROFESSION_STUDENT_STRATEGY': [
		('EN', r", the [COLOR_BUILDING_TEXT]university[COLOR_REVERT] and ultimately the [COLOR_BUILDING_TEXT]Great University[COLOR_REVERT].", r" and the [COLOR_BUILDING_TEXT]university[COLOR_REVERT]."),
		('DE', r"in einer Akademie und einer Universität vier und in einer Elitehochschule gar fünf.", r"in einer Akademie und einer Universität vier.")],
	'TXT_KEY_BUILDING_CUSTOM_HOUSE_STRATEGY': [
		('EN', r" In one of your colonies you can build a [LINK=BUILDING_CUSTOM_OFFICE]Central Customs Authority[\LINK] as a [COLOR_CYAN]national wonder[COLOR_REVERT] in order to increase capacity.", ''),
		('DE', r" In einer Ihrer Kolonien können Sie ein [LINK=BUILDING_CUSTOM_OFFICE]Zentrales Zollamt[\LINK] als [COLOR_CYAN]nationales Wunder[COLOR_REVERT] errichten, um die Lagerhauskapazität und den Verkaufspreis weiter zu erhöhen.", '')],
	# happiness: prostitutes are gone, slaves no longer flee or revolt
	'TXT_KEY_YIELD_HAPPINESS_PEDIA': [
		('EN', r" It will also affect the way slaves behave: the likelihood of their [COLOR_HIGHLIGHT_TEXT]fleeing or revolting[COLOR_REVERT].", ''),
		('EN', r"[NEWLINE][LINK=PROFESSION_PROSTITUTE]Prostitutes[\LINK] can work in the [LINK=BUILDING_TAVERN]tavern[\LINK] or one of its upgrades to produce [COLOR_HIGHLIGHT_TEXT]happiness[COLOR_REVERT].", r"[NEWLINE]The [LINK=BUILDING_TAVERN]tavern[\LINK] and its upgrades, the markets and the churches produce [COLOR_HIGHLIGHT_TEXT]happiness[COLOR_REVERT]."),
		('DE', r" Es beeinflusst ebenfalls die Wahrscheinlichkeit, dass [COLOR_HIGHLIGHT_TEXT]Sklaven oder Kriminelle flüchten oder revoltieren[COLOR_REVERT].", ''),
		('DE', r"[NEWLINE][LINK=PROFESSION_PROSTITUTE]Prostituierte[\LINK] können in der [LINK=BUILDING_TAVERN]Taverne[\LINK] oder einer ihrer Erweiterungen arbeiten, um [COLOR_HIGHLIGHT_TEXT]Zufriedenheit[COLOR_REVERT] zu produzieren.", r"[NEWLINE]Die [LINK=BUILDING_TAVERN]Taverne[\LINK] und ihre Ausbaustufen, die Märkte und die Kirchen erzeugen [COLOR_HIGHLIGHT_TEXT]Zufriedenheit[COLOR_REVERT].")],
	'TXT_KEY_HAPPINESS_UNHAPPINESS_PEDIA': [
		('EN', r" It also influences the way slaves behave, especially the probability of [LINK=CONCEPT_SLAVES]slaves[\LINK] or [LINK=UNIT_CRIMINAL]criminals[\LINK] fleeing or revolting.", ''),
		('EN', r"[PARAGRAPH:2][LINK=PROFESSION_PROSTITUTE]Prostitutes[\LINK] can work in the [LINK=BUILDING_TAVERN]tavern[\LINK] or one of its upgrades to produce [LINK=YIELD_HAPPINESS]happiness[\LINK].", r"[PARAGRAPH:2]The [LINK=BUILDING_TAVERN]tavern[\LINK] and its upgrades, the markets and the churches produce [LINK=YIELD_HAPPINESS]happiness[\LINK]."),
		('DE', r" Es beeinflußt ebenfalls die Wahrscheinlichkeit, ob [LINK=CONCEPT_SLAVES]Sklaven[\LINK] oder [LINK=UNIT_CRIMINAL]Kleinkriminelle[\LINK] [COLOR_HIGHLIGHT_TEXT]flüchten oder revoltieren[COLOR_REVERT].", ''),
		('DE', r"[PARAGRAPH:2][LINK=PROFESSION_PROSTITUTE]Prostituierte[\LINK] können in der [LINK=BUILDING_TAVERN]Taverne[\LINK] oder einer ihrer Erweiterungen arbeiten, um [LINK=YIELD_HAPPINESS]Zufriedenheit[\LINK] zu produzieren.", r"[PARAGRAPH:2]Die [LINK=BUILDING_TAVERN]Taverne[\LINK] und ihre Ausbaustufen, die Märkte und die Kirchen erzeugen [LINK=YIELD_HAPPINESS]Zufriedenheit[\LINK].")],
	# veterans: no gunpowder
	'TXT_KEY_UNIT_VETERAN_DRAGOON_STRATEGY': [
		('EN', r"[LINK=YIELD_HORSES]horses[\LINK], [LINK=YIELD_MUSKETS]guns[\LINK] and [LINK=YIELD_BLACK_POWDER]gunpowder[\LINK]", r"[LINK=YIELD_HORSES]horses[\LINK] and [LINK=YIELD_MUSKETS]guns[\LINK]")],
	'TXT_KEY_UNIT_VETERAN_INFANTRY_STRATEGY': [
		('EN', r"[LINK=YIELD_MUSKETS]guns[\LINK] and [LINK=YIELD_BLACK_POWDER]gunpowder[\LINK] with them", r"[LINK=YIELD_MUSKETS]guns[\LINK] with them")],
	'TXT_KEY_UNIT_PRIEST_STRATEGY': [
		('DE', r"Baut man anschließend eine [COLOR_BUILDING_TEXT]Kathedrale[COLOR_REVERT]", r"Baut man anschließend eine [COLOR_BUILDING_TEXT]Abtei[COLOR_REVERT]")],
	# concepts with a passing mention
	'TXT_KEY_CONCEPT_BUILDINGS_PEDIA': [
		('EN', r"[PARAGRAPH:1]Some buildings also require a certain number of supportive buildings to be present in your colonies, like the [LINK=BUILDING_GREAT_CATHEDRAL]cathedral[\LINK], which requires at least two [LINK=BUILDING_CATHEDRAL]abbeys[\LINK] in your colonies.", r"[PARAGRAPH:1]Some buildings also require a certain number of supportive buildings to be present in your colonies, like the [LINK=BUILDING_HORSE_MARKET]Grand Horse Market[\LINK], which requires several [LINK=BUILDING_RANCH]large stables[\LINK] in your colonies."),
		('EN', r" The [LINK=BUILDING_GREAT_TOOL_FACTORY]great tool factory[\LINK] can only be built on a river and pollutes the waters considerably: two food units less than normal are produced on river tiles.", ''),
		('DE', r" Die [LINK=BUILDING_GREAT_TOOL_FACTORY]Große Eisenwarenfabrik[\LINK] kann nur an einem Fluß errichtet werden und verschmutzt die Gewässer erheblich: auf Flußfeldern werden zwei Nahrungseinheiten weniger erzeugt als normalerweise.", '')],
	'TXT_KEY_CONCEPT_TOOLS_PEDIA': [
		('EN', r", [LINK=BUILDING_TOOL_FACTORY]tool factory[\LINK] or [LINK=BUILDING_GREAT_TOOL_FACTORY]great tool factory[\LINK].", r" or [LINK=BUILDING_TOOL_FACTORY]tool factory[\LINK].")],
	'TXT_KEY_CONCEPT_COMBAT_PEDIA': [
		('EN', r"certain warships, such as the [LINK=UNIT_COLONIAL_MAN_O_WAR]man-o-war[\LINK], the [LINK=UNIT_SHIP_OF_THE_LINE]ship of the line[\LINK] and even the [LINK=UNIT_FRIGATE]frigate[\LINK], can", r"warships such as the [LINK=UNIT_FRIGATE]frigate[\LINK] can"),
		('DE', r"bestimmte Kriegsschiffe, wie etwa das [LINK=UNIT_COLONIAL_MAN_O_WAR]Königliche Linienschiff[\LINK], das [LINK=UNIT_SHIP_OF_THE_LINE]Linienschiff[\LINK] und auch die [LINK=UNIT_FRIGATE]Fregatte[\LINK], können", r"Kriegsschiffe wie die [LINK=UNIT_FRIGATE]Fregatte[\LINK] können")],
	'TXT_KEY_CONCEPT_ECONOMY_PEDIA': [
		('EN', r"like an [LINK=UNIT_COCOA_PLANTER]expert cocoa planter[\LINK]; a manufactured goods producer who then adds value to those raw materials, like a [LINK=UNIT_ROASTER]master roaster[\LINK];", r"like an [LINK=UNIT_SUGAR_PLANTER]expert sugar planter[\LINK]; a manufactured goods producer who then adds value to those raw materials, like a [LINK=UNIT_DISTILLER]master distiller[\LINK];"),
		('DE', r"([LINK=UNIT_FRIGATE]Fregatten[\LINK] und [LINK=UNIT_SHIP_OF_THE_LINE]Linienschiffe[\LINK] können keine Handelsgüter transportieren)", r"([LINK=UNIT_FRIGATE]Fregatten[\LINK] eignen sich kaum für den Warentransport)")],
	'TXT_KEY_CONCEPT_FATHERS_PEDIA': [
		('EN', r", [LINK=BUILDING_SHIPYARD]shipyards[\LINK] and [LINK=BUILDING_GREAT_SHIPYARD]naval ports[\LINK] in", r" and [LINK=BUILDING_SHIPYARD]shipyards[\LINK] in"),
		('DE', r", [LINK=BUILDING_SHIPYARD]Schiffswerften[\LINK] oder [LINK=BUILDING_GREAT_SHIPYARD]Marinehäfen[\LINK] bauen", r" oder [LINK=BUILDING_SHIPYARD]Schiffswerften[\LINK] bauen")],
	'TXT_KEY_CONCEPT_IMMIGRATION_PEDIA': [
		('EN', r", then the [LINK=BUILDING_CATHEDRAL]abbey[\LINK], the [LINK=BUILDING_GREAT_CATHEDRAL]cathedral[\LINK] and ultimately a [COLOR_CYAN]national wonder[COLOR_REVERT]: the [LINK=BUILDING_MINSTER]Cathedral of the Archbishop[\LINK], which can be built only once per game.", r" and ultimately the [LINK=BUILDING_CATHEDRAL]abbey[\LINK]."),
		('DE', r" oder [LINK=BUILDING_CATHEDRAL]Kathedrale[\LINK] oder [LINK=BUILDING_GREAT_CATHEDRAL]Große Kathedrale[\LINK] oder sogar das [COLOR_CYAN]Nationale Wunder[COLOR_REVERT], die [LINK=BUILDING_MINSTER]Kathedrale des Erzbischofs[\LINK], bauen", r" oder [LINK=BUILDING_CATHEDRAL]Abtei[\LINK] bauen")],
	'TXT_KEY_CONCEPT_INDEPENDENCE_WAR_PEDIA': [
		('EN', r"he adds [LINK=UNIT_COLONIAL_MAN_O_WAR]men-o-war[\LINK] which", r"he adds [LINK=UNIT_ROYAL_MAN_O_WAR]men-o-war[\LINK] which"),
		('EN', r"your strongest ship, the [LINK=UNIT_SHIP_OF_THE_LINE]ship of the line[\LINK], and", r"your strongest ship, the [LINK=UNIT_FRIGATE]frigate[\LINK], and"),
		('EN', r"even with [LINK=BUILDING_GREAT_BASTION]strong defences[\LINK].", r"even with [LINK=BUILDING_STRONGHOLD]strong defences[\LINK]."),
		('DE', r"aus [LINK=UNIT_COLONIAL_MAN_O_WAR]Linienschiffen[\LINK], die", r"aus [LINK=UNIT_ROYAL_MAN_O_WAR]Schlachtschiffen[\LINK], die"),
		('DE', r"Die [LINK=UNIT_COLONIAL_MAN_O_WAR]Linienschiffe[\LINK] sind die stärksten Schiffe im Spiel und auch den starken [LINK=UNIT_SHIP_OF_THE_LINE]Linienschiffen[\LINK] überlegen.", r"Die [LINK=UNIT_ROYAL_MAN_O_WAR]Schlachtschiffe[\LINK] sind die stärksten Schiffe im Spiel und Ihren [LINK=UNIT_FRIGATE]Fregatten[\LINK] weit überlegen.")],
	'TXT_KEY_CONCEPT_LARGE_RIVERS_PEDIA': [
		('EN', r"[COLOR_HIGHLIGHT_TEXT]Small ships[COLOR_REVERT] like coastal ships, fishing boats or sloops can navigate large rivers.", r"[COLOR_HIGHLIGHT_TEXT]Small ships[COLOR_REVERT] can navigate large rivers."),
		('EN', r"[COLOR_HIGHLIGHT_TEXT]Larger ships[COLOR_REVERT] like caravels, whaling ships, frigates or galleons cannot", r"[COLOR_HIGHLIGHT_TEXT]Larger ships[COLOR_REVERT] like caravels, frigates or galleons cannot"),
		('DE', r"Kleine Schiffe, wie [COLOR_HIGHLIGHT_TEXT]Küstensegler[COLOR_REVERT], [COLOR_HIGHLIGHT_TEXT]Große Küstensegler[COLOR_REVERT], [COLOR_HIGHLIGHT_TEXT]Fischerboote[COLOR_REVERT] oder auch [COLOR_HIGHLIGHT_TEXT]Schaluppen[COLOR_REVERT] können", r"Kleine Schiffe können"),
		('DE', r"[COLOR_HIGHLIGHT_TEXT]Karavellen[COLOR_REVERT], [COLOR_HIGHLIGHT_TEXT]Walfänger[COLOR_REVERT], [COLOR_HIGHLIGHT_TEXT]Fregatten[COLOR_REVERT]", r"[COLOR_HIGHLIGHT_TEXT]Karavellen[COLOR_REVERT], [COLOR_HIGHLIGHT_TEXT]Fregatten[COLOR_REVERT]")],
	'TXT_KEY_CONCEPT_NATIVES_PEDIA': [
		('EN', r"for [LINK=YIELD_FUR]fur[\LINK] and [LINK=YIELD_PREMIUM_FUR]luxury fur[\LINK].", r"for [LINK=YIELD_FUR]fur[\LINK]."),
		('EN', r"like [LINK=YIELD_SILVER]silver[\LINK], [LINK=YIELD_GOLD]gold[\LINK] and [LINK=YIELD_GEMS]gems[\LINK].", r"like [LINK=YIELD_GOLD]silver[\LINK] and [LINK=YIELD_ORE]ore[\LINK]."),
		('EN', r"like [LINK=YIELD_RUM]rum[\LINK] or [LINK=YIELD_LEATHER]leather[\LINK], but also [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]livestock[\LINK], especially [LINK=YIELD_HORSES]horses[\LINK],", r"like [LINK=YIELD_RUM]rum[\LINK] or [LINK=YIELD_CLOTH]cloth[\LINK], but also [LINK=YIELD_HORSES]horses[\LINK],")],
	'TXT_KEY_CONCEPT_NEW_STORAGE_PEDIA': [
		('EN', r", the [LINK=BUILDING_CUSTOM_HOUSE]customs house[\LINK], and the unique [COLOR_CYAN]national wonder[COLOR_REVERT], the [LINK=BUILDING_CUSTOM_OFFICE]Central Customs Authority[\LINK].", r" and the [LINK=BUILDING_CUSTOM_HOUSE]customs house[\LINK]."),
		('EN', r"its upgrades, the [LINK=BUILDING_TOWN_MARKET]town market[\LINK] and the [LINK=BUILDING_CENTRAL_CITY_MARKET]regional market[\LINK].", r"its upgrade, the [LINK=BUILDING_TOWN_MARKET]town market[\LINK]."),
		('EN', r"If you have a [COLOR_HIGHLIGHT_TEXT]customs house[COLOR_REVERT] or [COLOR_HIGHLIGHT_TEXT]Central Customs Authority[COLOR_REVERT], goods are sold for 80% and 90% respectively of", r"If you have a [COLOR_HIGHLIGHT_TEXT]customs house[COLOR_REVERT], goods are sold for 80% of"),
		('DE', r", dem [LINK=BUILDING_CUSTOM_HOUSE]Zollhaus[\LINK] und dem einzigartigen [COLOR_CYAN]nationalen Wunder[COLOR_REVERT], dem [LINK=BUILDING_CUSTOM_OFFICE]Zentralen Zollamt[\LINK] erhöht werden.", r" und dem [LINK=BUILDING_CUSTOM_HOUSE]Zollhaus[\LINK] erhöht werden."),
		('DE', r"seine Erweiterungen, den [LINK=BUILDING_TOWN_MARKET]Städischen Markt[\LINK] und den [LINK=BUILDING_CENTRAL_CITY_MARKET]Überregionalem Kolonialmarkt[\LINK].", r"seine Erweiterung, den [LINK=BUILDING_TOWN_MARKET]Städtischen Markt[\LINK].")],
	'TXT_KEY_CONCEPT_DOMESTIC_MARKETS_PEDIA': [
		('EN', r"[PARAGRAPH:1]Demand constantly changes, but generally [LINK=YIELD_COFFEE]coffee[\LINK] and [LINK=YIELD_SALT]salt[\LINK] sell the most, almost double the next products.", ''),
		('EN', r"There are three market [LINK=CONCEPT_BUILDINGS]buildings[\LINK]: the [LINK=BUILDING_MARKET]village market[\LINK], the [LINK=BUILDING_TOWN_MARKET]town market[\LINK] and the [LINK=BUILDING_CENTRAL_CITY_MARKET]regional market[\LINK].", r"There are two market [LINK=CONCEPT_BUILDINGS]buildings[\LINK]: the [LINK=BUILDING_MARKET]village market[\LINK] and the [LINK=BUILDING_TOWN_MARKET]town market[\LINK]."),
		('EN', r" or its expansions up to the [COLOR_CYAN]national wonder[COLOR_REVERT], the [LINK=BUILDING_CUSTOM_OFFICE]Central Customs Authority[\LINK], let goods", r" lets goods"),
		('EN', r"[LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Livestock[\LINK] needed for breeding", r"[LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Horses[\LINK] needed for breeding"),
		('DE', r" oder dessen Erweiterung, das [COLOR_CYAN]Nationale Wunder[COLOR_REVERT] [LINK=BUILDING_CUSTOM_OFFICE]Zentrales Zollamt[\LINK], ermöglichen es", r" ermöglicht es")],
	'TXT_KEY_CONCEPT_PORT_ROYAL_PEDIA': [
		('EN', r"[PARAGRAPH:1][LINK=UNIT_COCA_COLLECTOR]Expert Coca Collector[\LINK]", ''),
		('EN', r"[PARAGRAPH:1][LINK=UNIT_MAPLE_SIRUP_COLLECTOR]Expert Maple Tree Tapper[\LINK]", ''),
		('DE', r"[PARAGRAPH:1][LINK=UNIT_COCA_COLLECTOR]Erfahrener Cocasammler[\LINK]", ''),
		('DE', r"[PARAGRAPH:1][LINK=UNIT_MAPLE_SIRUP_COLLECTOR]Erfahrener Ahornsirup-Sammler[\LINK]", '')],
	'TXT_KEY_CONCEPT_PRODUCTION_PEDIA': [
		('EN', r" The best production facility available is the [LINK=BUILDING_GREAT_WHEELWRIGHTS_WORKSHOP]great wheelwright's workshop[\LINK].", r" The best production facility available is the [LINK=BUILDING_WHEELWRIGHTS_WORKSHOP]wheelwright's workshop[\LINK]."),
		('EN', r"many buildings require [LINK=YIELD_TOOLS]tools[\LINK] and [LINK=YIELD_STONE]stone[\LINK] as well.", r"many buildings require [LINK=YIELD_TOOLS]tools[\LINK] as well."),
		('EN', r"and they require tools, [LINK=YIELD_CANNONS]cannons[\LINK], [LINK=YIELD_SAILCLOTH]sailcloth[\LINK], [LINK=YIELD_ROPE]ropes[\LINK] and [LINK=YIELD_BLADES]blades[\LINK] to be completed.", r"and they require only production and tools."),
		('EN', r"need tools, [LINK=YIELD_HORSES]horses[\LINK], sailcloth and, in some cases, ropes, guns or [LINK=YIELD_CATTLE]cattle[\LINK].", r"need only production and tools."),
		('DE', r"die Fertigstellung erfordert Eisenwaren, Kanonen sowie Seile und Segeltuch.", r"sie kosten nur Produktion und Eisenwaren.")],
	'TXT_KEY_CONCEPT_PROFESSIONS_PEDIA': [
		('EN', r"such as the [LINK=PROFESSION_STONECUTTER]stonecutter[\LINK] profession for example,", r"such as the [LINK=PROFESSION_BLACKSMITH]toolsmith[\LINK] profession for example,")],
	'TXT_KEY_CONCEPT_REBEL_SENTIMENT_PEDIA': [
		('EN', r"when you produce 6 [LINK=YIELD_COFFEE]coffee[\LINK] by having a [LINK=PROFESSION_COFFEE_ROASTER]coffee roaster[\LINK] turn 6 [LINK=YIELD_COFFEE_BERRIES]coffee berries[\LINK] into coffee, while the colony has a rebel sentiment of 100%, you'll see 3 extra coffee in your warehouse that won't consume any extra coffee berries.", r"when you produce 6 [LINK=YIELD_RUM]rum[\LINK] by having a [LINK=PROFESSION_DISTILLER]distiller[\LINK] turn 6 [LINK=YIELD_SUGAR]sugar[\LINK] into rum, while the colony has a rebel sentiment of 100%, you'll see 3 extra rum in your warehouse that won't consume any extra sugar.")],
	'TXT_KEY_CONCEPT_RIVAL_COLONIES_PEDIA': [
		('EN', r"such as [LINK=YIELD_GOLD]gold[\LINK] or [LINK=YIELD_GEMS]gems[\LINK],", r"such as [LINK=YIELD_GOLD]silver[\LINK],"),
		('DE', r"wie [LINK=BONUS_GOLD]Gold[\LINK] oder [LINK=BONUS_GEMS]Edelsteine[\LINK],", r"wie [LINK=YIELD_GOLD]Silber[\LINK],")],
	'TXT_KEY_CONCEPT_RIVERS_PEDIA': [
		('EN', r"There are two raw materials whose production is [COLOR_HIGHLIGHT_TEXT]unaffected[COLOR_REVERT] by the presence of a river: [LINK=YIELD_RAW_SALT]rock salt[\LINK] and [LINK=YIELD_STONE]stone[\LINK].", ''),
		('EN', r"the [LINK=BUILDING_WATERMILL]watermill[\LINK] and the [LINK=BUILDING_GREAT_TOOL_FACTORY]great tool factory[\LINK], so", r"the [LINK=BUILDING_WATERMILL]watermill[\LINK], so"),
		('DE', r"Nur zwei Rohmaterialien sind davon [COLOR_HIGHLIGHT_TEXT]ausgenommen[COLOR_REVERT]: [LINK=YIELD_RAW_SALT]Steinsalz[\LINK] und [LINK=YIELD_STONE]Stein[\LINK].", ''),
		('DE', r"die [LINK=BUILDING_WATERMILL]Wassermühle[\LINK] oder die [LINK=BUILDING_GREAT_TOOL_FACTORY]Große Eisenwarenfabrik[\LINK]", r"die [LINK=BUILDING_WATERMILL]Wassermühle[\LINK]")],
	'TXT_KEY_CONCEPT_SETTLEMENTS_PEDIA': [
		('EN', r"such as [LINK=BONUS_SILVER]silver[\LINK], [LINK=BONUS_GEMS]gemstones[\LINK], [LINK=BONUS_GOLD]gold[\LINK] and [LINK=BONUS_PEARLS_2]pearls[\LINK], which are", r"such as [LINK=YIELD_GOLD]silver[\LINK], which is"),
		('DE', r" Der Bau einer Zitadelle erlaubt zusätzlich der Artillerie, sowohl Landeinheiten als auch Schiffe in Reichweite zu beschießen.", '')],
	'TXT_KEY_CONCEPT_UNITS_PEDIA': [
		('EN', r"such as the [LINK=UNIT_MORTAR]mortar[\LINK] and ships such as the [LINK=UNIT_SHIP_OF_THE_LINE]ship of the line[\LINK].", r"such as [LINK=PROFESSION_HEAVY_ARTILLERY]artillery[\LINK] and ships such as the [LINK=UNIT_FRIGATE]frigate[\LINK]."),
		('EN', r"[PARAGRAPH:1]Wild animals roam the map as independent units and will attack weaker units, such as [LINK=UNIT_FISHING_BOAT]fishing boats[\LINK], colonists or [LINK=UNIT_TREASURE]treasures[\LINK].", ''),
		('DE', r"das [LINK=UNIT_SHIP_OF_THE_LINE]Linienschiff[\LINK], die [LINK=UNIT_FRIGATE]Fregatte[\LINK] und das [LINK=UNIT_COLONIAL_MAN_O_WAR]Schlachtschiff[\LINK] ein.", r"die [LINK=UNIT_FRIGATE]Fregatte[\LINK] ein.")],
	'TXT_KEY_CONCEPT_VISIBILITY_PEDIA': [
		('EN', r"The best units for this job are the fast and cheap [LINK=UNIT_SLOOP]sloops[\LINK].", r"The best units for this job are the fast and cheap [LINK=UNIT_CARAVEL]caravels[\LINK].")],
})

SUB.update({
	'TXT_KEY_TERRAIN_GRASS_PEDIA': [
		('EN', r"[LINK=YIELD_HEMP]Hemp[\LINK] and [LINK=YIELD_TOBACCO]tobacco[\LINK] on flatlands as well as [LINK=YIELD_GRAPES]grapes[\LINK] on hills grow well there.", r"[LINK=YIELD_TOBACCO]Tobacco[\LINK] grows well there."),
		('DE', r"Gut wachsen im Flachland [LINK=YIELD_HEMP]Hanf[\LINK] und [LINK=YIELD_TOBACCO]Tabak[\LINK] sowie [LINK=YIELD_GRAPES]Weintrauben[\LINK] auf Hügeln.", r"Gut wächst dort [LINK=YIELD_TOBACCO]Tabak[\LINK].")],
	'TXT_KEY_TERRAIN_PLAINS_PEDIA': [
		('EN', r"[LINK=YIELD_BARLEY]Barley[\LINK] on flatlands as well as [LINK=YIELD_OLIVES]olives[\LINK] on hills grow well there.", r"It is a particularly good source of [LINK=YIELD_FOOD]food[\LINK]."),
		('DE', r"Gut wachsen im Flachland [LINK=YIELD_BARLEY]Gerste[\LINK] sowie [LINK=YIELD_OLIVES]Oliven[\LINK] auf Hügeln.", r"Sie liefert besonders viel [LINK=YIELD_FOOD]Nahrung[\LINK].")],
	'TXT_KEY_TERRAIN_PRAIRIE_PEDIA': [
		('EN', r"[LINK=YIELD_COTTON]Cotton[\LINK] and [LINK=YIELD_INDIGO]indigo[\LINK] on flatlands as well as [LINK=YIELD_RED_PEPPER]red pepper[\LINK] on hills grow well there.", r"[LINK=YIELD_COTTON]Cotton[\LINK] grows well there."),
		('DE', r"Gut wachsen im Flachland [LINK=YIELD_COTTON]Baumwolle[\LINK] und [LINK=YIELD_INDIGO]Indigo[\LINK] sowie [LINK=YIELD_RED_PEPPER]Roter Pfeffer[\LINK] auf Hügeln.", r"Gut wächst dort [LINK=YIELD_COTTON]Baumwolle[\LINK].")],
	'TXT_KEY_TERRAIN_SAVANNAH_PEDIA': [
		('EN', r"[LINK=YIELD_COFFEE_BERRIES]Coffee berries[\LINK] and [LINK=YIELD_SUGAR]sugar[\LINK] on flatlands as well as [LINK=YIELD_COCA_LEAVES]coca leaves[\LINK] on hills grow well there.", r"[LINK=YIELD_SUGAR]Sugar[\LINK] grows well there."),
		('DE', r"Gut wachsen im Flachland [LINK=YIELD_COFFEE_BERRIES]Kaffeebeeren[\LINK] und [LINK=YIELD_SUGAR]Zucker[\LINK] sowie [LINK=YIELD_COCA_LEAVES]Coca-Blätter[\LINK] auf Hügeln.", r"Gut wächst dort [LINK=YIELD_SUGAR]Zucker[\LINK].")],
	'TXT_KEY_FEATURE_FOREST_TUNDRA_PEDIA': [
		('EN', r"[LINK=YIELD_FUR]fur[\LINK], [LINK=YIELD_PREMIUM_FUR]premium fur[\LINK], [LINK=YIELD_VALUABLE_WOOD]exotic wood[\LINK] and [LINK=YIELD_LUMBER]lumber[\LINK]", r"[LINK=YIELD_FUR]fur[\LINK] and [LINK=YIELD_LUMBER]lumber[\LINK]"),
		('DE', r"[LINK=YIELD_FUR]Pelze[\LINK] oder [LINK=YIELD_PREMIUM_FUR]Hochwertige Pelze[\LINK] gewinnen", r"[LINK=YIELD_FUR]Pelze[\LINK] gewinnen")],
	'TXT_KEY_FEATURE_JUNGLE_PEDIA': [
		('EN', r"your colonists can harvest [LINK=YIELD_VALUABLE_WOOD]exotic wood[\LINK].", r"your colonists can cut [LINK=YIELD_LUMBER]lumber[\LINK] there."),
		('DE', r"Ihre Kolonisten können dort [LINK=YIELD_VALUABLE_WOOD]Edelholz[\LINK] schlagen.", r"Ihre Kolonisten können dort [LINK=YIELD_LUMBER]Holz[\LINK] schlagen.")],
	'TXT_KEY_CONCEPT_THE_NEW_WORLD_PEDIA': [
		('EN', r"[PARAGRAPH:1]Oceans are the only place where [LINK=BONUS_WHALE]sperm whales[\LINK] can be found and, as such, they are essential for [LINK=CONCEPT_WHALING]whaling[\LINK].", ''),
		('EN', r"tiles yield [LINK=YIELD_RAW_SALT]rock salt[\LINK] and [LINK=YIELD_ORE]ore[\LINK].", r"tiles yield little without a bonus resource."),
		('EN', r"[LINK=YIELD_TOBACCO]tobacco[\LINK], [LINK=YIELD_HEMP]hemp[\LINK] and [LINK=YIELD_BARLEY]barley[\LINK]", r"[LINK=YIELD_TOBACCO]tobacco[\LINK] and [LINK=YIELD_HORSES]horses[\LINK]"),
		('EN', r"food, sugar and [LINK=YIELD_COFFEE_BERRIES]coffee berries[\LINK] can", r"food and [LINK=YIELD_SUGAR]sugar[\LINK] can"),
		('EN', r"food, barley, [LINK=YIELD_INDIGO]indigo[\LINK] and [LINK=YIELD_COTTON]cotton[\LINK].", r"food and [LINK=YIELD_COTTON]cotton[\LINK]."),
		('EN', r"Peaks provide ore, [LINK=YIELD_STONE]stone[\LINK] and sometimes a little [LINK=YIELD_SILVER]silver[\LINK].", r"Peaks provide ore and sometimes a little [LINK=YIELD_GOLD]silver[\LINK]."),
		('EN', r"the lumber, fur, [LINK=YIELD_PREMIUM_FUR]luxury fur[\LINK] and [LINK=YIELD_VALUABLE_WOOD]exotic wood[\LINK] from", r"the lumber and fur from"),
		('EN', r"generate lumber, exotic wood and [LINK=YIELD_COCOA_FRUITS]cocoa pods[\LINK].", r"generate lumber."),
		('EN', r", as well as [LINK=YIELD_GRAPES]grapes[\LINK] on grassland, [LINK=YIELD_RED_PEPPER]red pepper[\LINK] on prairie and [LINK=YIELD_COCA_LEAVES]coca leaves[\LINK] on savannah.", r"."),
		('DE', r"[NEWLINE]Ozeane sind die einzigen Geländefelder, auf denen [LINK=BONUS_WHALE]Pottwale[\LINK] gefunden werden können, und sind somit auch die einzigen Geländefelder, auf denen [LINK=CONCEPT_WHALING]Walfang[\LINK] betrieben werden kann.", ''),
		('DE', r"Wüsten-Geländefelder bringen Ihnen etwas [LINK=YIELD_ORE]Eisenerz[\LINK], aber auch [LINK=YIELD_RAW_SALT]Steinsalz[\LINK].", r"Wüsten-Geländefelder bringen ohne Bonusressource kaum etwas ein."),
		('DE', r"[LINK=YIELD_TOBACCO]Tabak[\LINK] oder [LINK=YIELD_HEMP]Hanf[\LINK] oder [LINK=YIELD_BARLEY]Gerste[\LINK] geeignet.", r"[LINK=YIELD_TOBACCO]Tabak[\LINK] und die Zucht von [LINK=YIELD_HORSES]Pferden[\LINK] geeignet."),
		('DE', r"Nahrung, Zucker und [LINK=YIELD_COFFEE_BERRIES]Kaffeebeeren[\LINK] angebaut", r"Nahrung und [LINK=YIELD_SUGAR]Zucker[\LINK] angebaut"),
		('DE', r"Nahrung, Gerste, [LINK=YIELD_COTTON]Baumwolle[\LINK] und [LINK=YIELD_INDIGO]Indigo[\LINK].", r"Nahrung und [LINK=YIELD_COTTON]Baumwolle[\LINK]."),
		('DE', r"ensteht nur auf Permafrost und stellt eine hervorragende Quelle für Holz, Pelze, [LINK=YIELD_PREMIUM_FUR]Hochwertige Pelze[\LINK] und [LINK=YIELD_VALUABLE_WOOD]Edelholz[\LINK].", r"entsteht nur auf Permafrost und ist eine hervorragende Quelle für Holz und Pelze."),
		('DE', r", liefern aber auch [LINK=YIELD_GRAPES]Weintrauben[\LINK] auf Grasland, [LINK=YIELD_RED_PEPPER]Roter Pfeffer[\LINK] auf Prairie und [LINK=YIELD_COCA_LEAVES]Coca-Blätter[\LINK] auf Savanne.", r".")],
	'TXT_KEY_CONCEPT_IMPROVEMENTS_PEDIA': [
		('EN', r"the [LINK=YIELD_LUMBER]lumber[\LINK] and [LINK=YIELD_VALUABLE_WOOD]exotic wood[\LINK] output", r"the [LINK=YIELD_LUMBER]lumber[\LINK] output"),
		('EN', r"yields for [LINK=YIELD_ORE]ore[\LINK], [LINK=YIELD_RAW_SALT]rock salt[\LINK], [LINK=YIELD_SILVER]silver[\LINK], [LINK=YIELD_GEMS]gems[\LINK] and [LINK=YIELD_GOLD]gold[\LINK],", r"yields for [LINK=YIELD_ORE]ore[\LINK] and [LINK=YIELD_GOLD]silver[\LINK],"),
		('EN', r"tile's [LINK=YIELD_FOOD]food[\LINK] and [LINK=YIELD_BARLEY]barley[\LINK] output", r"tile's [LINK=YIELD_FOOD]food[\LINK] output"),
		('EN', r"of [LINK=YIELD_FUR]fur[\LINK] and [LINK=YIELD_PREMIUM_FUR]luxury fur[\LINK] produced", r"of [LINK=YIELD_FUR]fur[\LINK] produced")],
	'TXT_KEY_CONCEPT_FOOD_PEDIA': [
		('EN', r" Other methods of obtaining food are cattle breeding for meat, hunting wild animals, and fishing boats catching deep sea fish.", r" Hunting also yields a little food."),
		('EN', r"[PARAGRAPH:1][BOLD]Breeding Livestock[\BOLD][PARAGRAPH:1]The fourth way of gathering food is by [COLOR_HIGHLIGHT_TEXT]slaughtering cattle or sheep[COLOR_REVERT], which is done in a [LINK=BUILDING_BUTCHERS_HOUSE]butcher's house[\LINK] by colonists assigned to the [LINK=PROFESSION_BUTCHER_CATTLE]cattle butcher[\LINK] profession,  the [LINK=PROFESSION_BUTCHER_SHEEP]sheep butcher[\LINK], the [LINK=PROFESSION_BUTCHER_PIGS]pig butcher[\LINK], the [LINK=PROFESSION_BUTCHER_GOATS]goat butcher[\LINK] or one of the [LINK=PROFESSION_BUTCHER_CHICKENS]poultry butcher[\LINK] professions. Specialists are [LINK=UNIT_BUTCHER]master butchers[\LINK], producing twice the food of a regular colonist.", ''),
		('EN', r"[PARAGRAPH:1][BOLD]Deep Sea Fishing[\BOLD][PARAGRAPH:1]The fifth way to get food is [COLOR_HIGHLIGHT_TEXT]deep sea fishing[COLOR_REVERT]. For this you need to build [LINK=UNIT_FISHING_BOAT]fishing boats[\LINK] and send them out to any plot with a seafood bonus: [LINK=BONUS_HIGH_SEA_FISH]cod[\LINK], [LINK=BONUS_CRAB]crabs[\LINK], [LINK=BONUS_PEARLS]shellfish[\LINK] or [LINK=BONUS_FISH]fish[\LINK]. They gather food from that tile until the cargo hold is full and then sail back to a port. Fishing boats can't gather fish on plots that fall within any settlement radius.", ''),
		('EN', r"For more information about high sea fishing, see [LINK=CONCEPT_WHALING]Whaling and Fishing[\LINK].", r"For more information, see [LINK=CONCEPT_WHALING]Fishing[\LINK]."),
		('DE', r"[PARAGRAPH:2]Andere Methoden zur Nahrungsgewinnung sind die [COLOR_HIGHLIGHT_TEXT]Viehzucht[COLOR_REVERT] und spätere Schlachtung der Tiere oder auch die [COLOR_HIGHLIGHT_TEXT]Jagd[COLOR_REVERT] oder der Einsatz von Fischerbooten zum [COLOR_HIGHLIGHT_TEXT]Hochseefischfang[COLOR_REVERT].", r"[PARAGRAPH:2]Auch die [COLOR_HIGHLIGHT_TEXT]Jagd[COLOR_REVERT] liefert etwas Nahrung."),
		('DE', r"[PARAGRAPH:1]Wenn Sie [LINK=BUILDING_STABLE]Stallungen[\LINK] oder eine [LINK=BUILDING_RANCH]Ranch[\LINK] bauen, können Sie mit Ihrer Nahrung auch Pferdezucht betreiben. Wie schnell Sie Pferde züchten, hängt davon ab, ob Sie eine Ranch oder Stallungen besitzen (Eine Ranch produziert doppelt so viele Pferde wie Stallungen, benötigt aber auch doppelt so viel Nahrung) und ob dort ein [LINK=UNIT_RANCHER]Erfahrener Züchter[\LINK] oder [LINK=UNIT_CONVERTED_NATIVE]Konvertierter Ureinwohner[\LINK] arbeitet. Pferde verbrauchen keine zusätzliche Nahrung, wenn sie erst einmal da sind.", r"[PARAGRAPH:1][LINK=YIELD_HORSES]Pferde[\LINK] werden auf Feldern gezüchtet, nicht mit Nahrung; siehe [LINK=CONCEPT_CATTLE_OR_SHEEP_BREEDING]Pferdezucht[\LINK].")],
	'TXT_KEY_CONCEPT_TRANSPORT_PEDIA': [
		('EN', r"""[PARAGRAPH:1]There are six different land transport units in "We The People". These are:[PARAGRAPH:2][LINK=UNIT_OXCART][BOLD]Oxcarts[\BOLD][\LINK][NEWLINE]Oxcarts are the most basic land transport units in the game. To be built they need [LINK=YIELD_CATTLE]cattle[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK], but they do not require any specific buildings to be present in the colony where they are built. They have two cargo slots, but only one movement point, and they cannot carry units, only goods. These can be very useful as the backbone of large transport networks, as long as the goods they carry are not urgently required.[NEWLINE][LINK=UNIT_WAGON_TRAIN][BOLD]Wagon Trains[\BOLD][\LINK][NEWLINE]Wagon trains do not need a particular building in order to be built. Unlike the oxcart, they don't require cattle, but they do need tools, [LINK=YIELD_HORSES]horses[\LINK] and [LINK=YIELD_SAILCLOTH]sailcloth[\LINK] to be built. Wagon trains have two cargo slots and two MPs, but they cannot carry units. Because they are faster than oxcarts, they are better over longer distances.[NEWLINE][LINK=UNIT_TREK][BOLD]Treks[\BOLD][\LINK][NEWLINE]Treks have exactly the same production cost as wagon trains: tools, horses and sailcloth, in addition to [LINK=YIELD_HAMMERS]production[\LINK]. They can be built only in colonies where a [LINK=BUILDING_LUMBER_MILL]lumber mill[\LINK] or one of its upgrades is present. They have only one MP, but four cargo slots, in which only goods can be carried. This makes them suitable for transporting large loads not urgently needed elsewhere, or relieving settlements of their stored goods when they are in danger of exceeding their [LINK=CONCEPT_NEW_STORAGE]storage capacity[\LINK][NEWLINE][LINK=UNIT_STAGECOACH][BOLD]Stagecoaches[\BOLD][\LINK][NEWLINE]Stagecoaches are fast units with only one cargo slot, but they can transport units. In addition to this, they are armed and can defend themselves against attacks of weaker units like [LINK=CONCEPT_ANIMALS]wild animals[\LINK]. They can only be built in a settlement with a [LINK=BUILDING_WHEELWRIGHTS_WORKSHOP]wheelwright's workshop[\LINK], and to be built they require tools, [LINK=YIELD_MUSKETS]guns[\LINK] and horses. They are predominantly useful for transporting units to locations where they are urgently needed, often moving [LINK=CONCEPT_MILITARY_UNITS]military units[\LINK] to the front lines in [LINK=CONCEPT_WAR]war[\LINK].[NEWLINE][LINK=UNIT_CARRIER][BOLD]Conestogas[\BOLD][\LINK][NEWLINE]Conestogas are very fast as well. They also can carry units and, like stagecoaches, they are able to defend themselves against attacks, if the enemy is not too strong. Unlike the stagecoach, the conestoga has two cargo slots instead of one, so it can transport two units at once through the wilderness. They can only be built in settlements where a [LINK=BUILDING_GREAT_WHEELWRIGHTS_WORKSHOP]great wheelwright's workshop[\LINK] is present, and they need tools, guns, horses, sailcloth and [LINK=YIELD_ROPE]ropes[\LINK] to be produced.[NEWLINE][LINK=UNIT_TRAIN][BOLD]Carriages[\BOLD][\LINK][NEWLINE]Carriages are the ultimate land transport unit. They have six cargo slots which can carry both units and goods, and they are the only land transport Units capable of carrying [LINK=CONCEPT_CHANGES_TO_TREASURES]treasures[\LINK]. However, they can only travel over [COLOR_HIGHLIGHT_TEXT]paved country roads[COLOR_REVERT] and, to be built, they need a [LINK=BUILDING_TRAIN_STATION]waystation[\LINK] in the colony. This makes carriages very useful for moving units and goods among your own settlements but, for fast unit transport through [COLOR_HIGHLIGHT_TEXT]wilder[COLOR_REVERT] places, you'll need stagecoaches or conestogas.""",
		 r"[PARAGRAPH:1]There are three land transport units. They carry goods only, no units, and cost only [LINK=YIELD_HAMMERS]production[\LINK] and [LINK=YIELD_TOOLS]tools[\LINK]:[PARAGRAPH:2][LINK=UNIT_OXCART][BOLD]Oxcarts[\BOLD][\LINK][NEWLINE]The simplest wagon: two cargo slots, but only one movement point. It needs no special building.[NEWLINE][LINK=UNIT_WAGON_TRAIN][BOLD]Wagon Trains[\BOLD][\LINK][NEWLINE]Two cargo slots and two movement points, so they are better over longer distances.[NEWLINE][LINK=UNIT_TREK][BOLD]Treks[\BOLD][\LINK][NEWLINE]Four cargo slots and two movement points. They can be built only in colonies with a [LINK=BUILDING_LUMBER_MILL]lumber mill[\LINK] or one of its upgrades."),
		('DE', r"Die [LINK=UNIT_CARAVEL]Karavelle[\LINK], die [LINK=UNIT_FLUYT]Fleute[\LINK], die [LINK=UNIT_CARRACK]Karacke[\LINK], der [LINK=UNIT_MERCHANTMAN]Westindienfahrer[\LINK] und die [LINK=UNIT_GALLEON]Galeone[\LINK]", r"Die [LINK=UNIT_CARAVEL]Karavelle[\LINK], die [LINK=UNIT_CARAVELA_REDONDA]Quersegelkaravelle[\LINK], das [LINK=UNIT_MERCHANTMAN]Handelsschiff[\LINK] und die [LINK=UNIT_GALLEON]Galeone[\LINK]"),
		('DE', r"[LINK=UNIT_WAGON_TRAIN]Planwagen[\LINK], die geräumigen, aber langsamen [LINK=UNIT_TREK]Trecks[\LINK], [LINK=UNIT_STAGECOACH]Postkutschen[\LINK] und [LINK=UNIT_CARRIER]Truppentransporter[\LINK] können", r"[LINK=UNIT_OXCART]Ochsenkarren[\LINK], [LINK=UNIT_WAGON_TRAIN]Planwagen[\LINK] und die geräumigen [LINK=UNIT_TREK]Trecks[\LINK] können"),
		('DE', r"Hinweis: Nur Transportschiffe und [LINK=UNIT_CARRIER]Truppentransporter[\LINK] können Einheiten aufnehmen.", r"Hinweis: Nur Transportschiffe können Einheiten aufnehmen."),
		('DE', r"[PARAGRAPH:1][LINK=UNIT_STAGECOACH]Postkutschen[\LINK] und [LINK=UNIT_CARRIER]Truppentransporter[\LINK] können auch Landeinheiten befördern: Bürger, Truppen, Artillerien - nur keine Schätze.", '')],
})


# Building class names = building names (docs/casual/NAMEN.md)
for _b, _en, _de in (
		('COLONIAL_CONGRESS', None, 'Kolonialkongress'),
		('SPICE_TRADERS_HOUSE', "Silversmith's House", 'Haus des Silberschmieds'),
		('SPICE_TRADERS_POST', 'Silversmithy', 'Silberschmiede'),
		('SPICE_TRADERS_HALL', 'Silverworks', 'Silbermanufaktur'),
		('MARKET', None, 'Dorfmarkt:Dorfmärkte'),
		('TOBACCONIST_HOUSE', None, 'Haus des Tabakhändlers'),
		('TOBACCONIST_SHOP', None, 'Tabakladen'),
		('RANCH', 'Large Stable', 'Große Stallungen'),
		('HORSE_MARKET', 'Grand Horse Market', 'Großer Pferdemarkt'),
		('CATHEDRAL', 'Abbey', 'Abtei'),
		('LEATHER_PADDER_HOUSE', "Upholsterer's House", 'Haus des Polsterers'),
		('LEATHER_PADDER_SHOP', 'Upholstery', 'Polsterei'),
		('LEATHER_PADDER_FACTORY', 'Upholstery Works', 'Polstermanufaktur')):
	FIX['TXT_KEY_BUILDINGCLASS_' + _b] = (_en, _de)

FIX.update({
	'TXT_KEY_UNIT_ROYAL_FRIGATE': ('Royal Frigate:Royal Frigates', 'Königliche Fregatte:Königliche Fregatten'),
	'TXT_KEY_UNIT_ROYAL_SHIP_OF_THE_LINE': (None, 'Königliches Linienschiff:Königliche Linienschiffe'),
	'TXT_KEY_UNIT_DOCTOR': ('Renowned Medic:Renowned Medics', None),
	'TXT_KEY_PROFESSION_HEALER': ('Healer:Healers', 'Heiler:Heiler'),
	'TXT_KEY_PROFESSION_WHALING_BOAT_WORKING': (None, 'Walfänger:Walfänger'),
	'TXT_KEY_UNIT_ALLIGATOR': (None, 'Alligator:Alligatoren'),
	'TXT_KEY_GAMEOPTION_TWO_PLOT_CITY_RADIUS': (None, 'Koloniegebiet mit Radius 2'),
	'TXT_KEY_GAMEOPTION_TWO_PLOT_CITY_RADIUS_HELP': (None, 'Kolonien können Felder im Umkreis von 2 Feldern bewirtschaften statt nur 1 Feld wie im Originalspiel.'),
	'TXT_KEY_GAMEOPTION_NEW_MOVEMENT_COST': (None, 'Neues Bewegungskostensystem'),
	'TXT_KEY_GAMEOPTION_NEW_MOVEMENT_COST_HELP': (None, 'Verbraucht eine Einheit mehr Bewegungspunkte, als sie hat, wird der Rest auf die nächste Runde übertragen: Eine Einheit mit 2 Bewegungspunkten, die 3 verbraucht, hat in der nächsten Runde nur noch einen. Einheiten mit nur 1 Bewegungspunkt brauchen für schwieriges Gelände unter Umständen mehrere Runden.'),
	'TXT_KEY_GAMEOPTION_NO_EVENTS_HELP': (None, 'Es finden keine Zufallsereignisse statt.'),
	'TXT_KEY_PLAYEROPTION_LEAVE_FORESTS': (None, 'Automatisierte Pioniere schonen Wälder'),
	'TXT_KEY_PLAYEROPTION_LEAVE_FORESTS_HELP': (
		'Automated pioneers always keep at least 5 forest plots per colony (9 in a forest city) and replant forest when there are fewer. This option only affects forts.',
		'Automatisierte Pioniere erhalten immer mindestens 5 Waldfelder je Kolonie (9 in einer Waldstadt) und forsten auf, wenn es weniger sind. Diese Option betrifft nur Forts.'),
	'TXT_KEY_HINT_24': (
		'Many master craftsmen can choose between two finished goods, for example a master gunsmith making guns or cannons from tools. Some finished goods are used to make others. One long chain starts with cotton: the weaver makes cloth and the tailor turns it into formal clothes; coats and cloth together become lined coats. Trading can happen at every stage. Silver is valuable but rare.',
		'Viele Handwerksmeister können zwischen zwei Fertigwaren wählen, etwa ein Büchsenmeister, der aus Eisenwaren Schusswaffen oder Kanonen herstellt. Manche Fertigwaren werden zu anderen weiterverarbeitet. Eine lange Kette beginnt mit Baumwolle: Der Weber macht daraus Stoffe, der Schneider Festliche Kleidung; Pelzmäntel und Stoffe zusammen ergeben Gefütterte Mäntel. Auf jeder Stufe kann Handel stattfinden. Silber ist wertvoll, aber selten.'),
	'TXT_KEY_HINT_44': (
		'The Drydock and the Shipyard allow you to build ships in your settlement. The Drydock allows the Caravel, Merchantman and Privateer to be constructed, while the Shipyard also allows the Caravela Redonda, Galleon and Frigate.',
		'Das Trockendock und die Schiffswerft ermöglichen Ihnen den Bau von Schiffen in Ihrer Siedlung. Das Trockendock ermöglicht den Bau von Karavelle, Handelsschiff und Kaperschiff, die Schiffswerft zusätzlich von Quersegelkaravelle, Galeone und Fregatte.'),
})

# Civics: strategies were "????" without German
_C = {
	'FREEDOM': ("[COLOR_TECH_TEXT]Freedom[COLOR_REVERT] gives you two free [LINK=UNIT_INDENTURED_SERVANT]indentured servants[\\LINK].",
		"[COLOR_TECH_TEXT]Freiheit[COLOR_REVERT] schenkt Ihnen zwei [LINK=UNIT_INDENTURED_SERVANT]Schuldknechte[\\LINK]."),
	'SLAVERY': ("[COLOR_TECH_TEXT]Slavery[COLOR_REVERT] raises the output of food, lumber, ore, silver, tobacco, cotton, fur, sugar and production in your colonies by 50%.",
		"[COLOR_TECH_TEXT]Sklaverei[COLOR_REVERT] steigert in Ihren Kolonien die Erzeugung von Nahrung, Holz, Eisenerz, Silber, Tabak, Baumwolle, Fellen, Zucker und Produktion um 50 %."),
	'MONARCHY': ("Under [COLOR_TECH_TEXT]Monarchy[COLOR_REVERT] you can keep trading with Europe even after the declaration of independence.",
		"Mit der [COLOR_TECH_TEXT]Monarchie[COLOR_REVERT] können Sie auch nach der Unabhängigkeitserklärung weiter mit Europa handeln."),
	'ELECTIONS': ("[COLOR_TECH_TEXT]Elections[COLOR_REVERT] raise the production of [LINK=YIELD_BELLS]liberty bells[\\LINK] by 50%.",
		"[COLOR_TECH_TEXT]Wahlen[COLOR_REVERT] steigern die Erzeugung von [LINK=YIELD_BELLS]Freiheitsglocken[\\LINK] um 50 %."),
	'MANIFEST_DESTINY': ("[COLOR_TECH_TEXT]Manifest Destiny[COLOR_REVERT] gives your units +50% strength against Natives, and your borders push back theirs.",
		"[COLOR_TECH_TEXT]Manifest Destiny[COLOR_REVERT] gibt Ihren Einheiten +50 % Stärke gegen Ureinwohner, und Ihre Grenzen verdrängen die der Ureinwohner."),
	'NATIVE_RIGHTS': ("[COLOR_TECH_TEXT]Native Rights[COLOR_REVERT] improve the attitude of all Natives towards you.",
		"[COLOR_TECH_TEXT]Rechte der Ureinwohner[COLOR_REVERT] verbessern die Haltung aller Ureinwohner Ihnen gegenüber."),
	'SEPARATION_CHURCH_STATE': ("Under [COLOR_TECH_TEXT]Separation of Church and State[COLOR_REVERT] your [LINK=YIELD_CROSSES]crosses[\\LINK] are converted into [LINK=YIELD_BELLS]liberty bells[\\LINK].",
		"Mit der [COLOR_TECH_TEXT]Trennung von Kirche und Staat[COLOR_REVERT] werden Ihre [LINK=YIELD_CROSSES]Kreuze[\\LINK] in [LINK=YIELD_BELLS]Freiheitsglocken[\\LINK] umgewandelt."),
	'THEOCRACY': ("Under [COLOR_TECH_TEXT]Theocracy[COLOR_REVERT] your [LINK=YIELD_CROSSES]crosses[\\LINK] are converted into [LINK=YIELD_HAMMERS]production[\\LINK].",
		"Mit der [COLOR_TECH_TEXT]Theokratie[COLOR_REVERT] werden Ihre [LINK=YIELD_CROSSES]Kreuze[\\LINK] in [LINK=YIELD_HAMMERS]Produktion[\\LINK] umgewandelt."),
	'BEAR_ARMS': ("The [COLOR_TECH_TEXT]Right to Bear Arms[COLOR_REVERT] gives unarmed [LINK=PROFESSION_COLONIST]colonists[\\LINK] +2 combat strength.",
		"Das [COLOR_TECH_TEXT]Recht auf Waffenbesitz[COLOR_REVERT] gibt unbewaffneten [LINK=PROFESSION_COLONIST]Kolonisten[\\LINK] +2 Kampfstärke."),
	'CONTROLLED_ARMS': ("[COLOR_TECH_TEXT]Controlled Arms[COLOR_REVERT] let great generals appear 50% faster.",
		"[COLOR_TECH_TEXT]Waffenkontrolle[COLOR_REVERT] lässt große Generäle 50 % schneller erscheinen."),
}
for _k, (_en, _de) in _C.items():
	FIX['TXT_KEY_CIVIC_%s_STRATEGY' % _k] = (_en, _de)

# Founding fathers: strategies about removed goods/units, or without German
def _u(t, en, de):
	return ("[LINK=UNIT_%s]%s[\\LINK]" % (t, en), "[LINK=UNIT_%s]%s[\\LINK]" % (t, de))
def _f(tag, en, de):
	FIX['TXT_KEY_FATHER_%s_STRATEGY' % tag] = (en, de)
_HB = _u('RANCHER', 'expert horse breeders', 'Erfahrene Pferdezüchter')
_HB1 = _u('RANCHER', 'expert horse breeder', 'Erfahrenen Pferdezüchter')
_f('SIR_THOMAS_GATES', "[COLOR_TECH_TEXT]Sir Thomas Gates[COLOR_REVERT] brings two %s to your colonies. He has no further bonus." % _HB[0],
	"[COLOR_TECH_TEXT]Sir Thomas Gates[COLOR_REVERT] bringt zwei %s in Ihre Kolonien. Einen weiteren Bonus hat er nicht." % _HB[1])
_f('ROBERT_BAKEWELL', "[COLOR_TECH_TEXT]Robert Bakewell[COLOR_REVERT] brings two %s and raises the breeding of [LINK=YIELD_HORSES]horses[\\LINK] by 20%%." % _HB[0],
	"[COLOR_TECH_TEXT]Robert Bakewell[COLOR_REVERT] bringt zwei %s und steigert die Zucht von [LINK=YIELD_HORSES]Pferden[\\LINK] um 20 %%." % _HB[1])
_f('JOHN_AUGUST_SUTTER', "[COLOR_TECH_TEXT]Johann August Sutter[COLOR_REVERT] brings two %s, raises the breeding of [LINK=YIELD_HORSES]horses[\\LINK] by 25%% and gives you free [LINK=BUILDING_STABLE]stables[\\LINK]." % _HB[0],
	"[COLOR_TECH_TEXT]Johann August Sutter[COLOR_REVERT] bringt zwei %s, steigert die Zucht von [LINK=YIELD_HORSES]Pferden[\\LINK] um 25 %% und schenkt Ihnen [LINK=BUILDING_STABLE]Stallungen[\\LINK]." % _HB[1])
_f('THOMAS_WEST_DE_LA_WARR', "[COLOR_TECH_TEXT]Baron De La Warr[COLOR_REVERT] brings two %s and raises the production of [LINK=YIELD_FOOD]food[\\LINK] by 10%%." % _HB[0],
	"[COLOR_TECH_TEXT]Baron De La Warr[COLOR_REVERT] bringt zwei %s und steigert die Erzeugung von [LINK=YIELD_FOOD]Nahrung[\\LINK] um 10 %%." % _HB[1])
_f('JOHN_MAURICE', "[COLOR_TECH_TEXT]Johann Moritz[COLOR_REVERT] brings a [LINK=UNIT_MILITIA]settler militia[\\LINK] and an %s. [LINK=BUILDING_STABLE]Stables[\\LINK], [LINK=BUILDING_RANCH]large stables[\\LINK] and the [LINK=BUILDING_HORSE_MARKET]Grand Horse Market[\\LINK] breed 1, 2 and 3 more [LINK=YIELD_HORSES]horses[\\LINK]." % _HB1[0],
	"[COLOR_TECH_TEXT]Johann Moritz[COLOR_REVERT] bringt eine [LINK=UNIT_MILITIA]Siedlermiliz[\\LINK] und einen %s. [LINK=BUILDING_STABLE]Stallungen[\\LINK], [LINK=BUILDING_RANCH]Große Stallungen[\\LINK] und der [LINK=BUILDING_HORSE_MARKET]Große Pferdemarkt[\\LINK] züchten 1, 2 und 3 [LINK=YIELD_HORSES]Pferde[\\LINK] mehr." % _HB1[1])

def _chain(tag, name, units_en, units_de, b, yen, yde, y):
	bl_en = "[LINK=BUILDING_%s]%s[\\LINK], [LINK=BUILDING_%s]%s[\\LINK] and [LINK=BUILDING_%s]%s[\\LINK]" % (b[0][0], b[0][1], b[1][0], b[1][1], b[2][0], b[2][1])
	_d = [x[2].split(' ', 1) for x in b]
	bl_de = "%s [LINK=BUILDING_%s]%s[\\LINK], %s [LINK=BUILDING_%s]%s[\\LINK] und %s [LINK=BUILDING_%s]%s[\\LINK]" % (_d[0][0], b[0][0], _d[0][1], _d[1][0], b[1][0], _d[1][1], _d[2][0], b[2][0], _d[2][1])
	_f(tag, "[COLOR_TECH_TEXT]%s[COLOR_REVERT] brings %s. In the %s your colonists make 1, 2 and 3 more [LINK=YIELD_%s]%s[\\LINK]." % (name, units_en, bl_en, y, yen),
		"[COLOR_TECH_TEXT]%s[COLOR_REVERT] bringt %s. In %s stellen Ihre Kolonisten 1, 2 und 3 [LINK=YIELD_%s]%s[\\LINK] mehr her." % (name, units_de, bl_de, y, yde))

_SUGAR = _u('SUGAR_PLANTER', 'expert sugar planter', 'Erfahrenen Zuckerrohrpflanzer')
_DIST = _u('DISTILLER', 'master distiller', 'Brennermeister')
_TOB = _u('TOBACCO_PLANTER', 'expert tobacco planter', 'Erfahrenen Tabakpflanzer')
_WEAV = _u('WEAVER', 'master weaver', 'Meister-Weber')
_chain('EUSEBIO_FRANCISO_KINO', 'Eusebio Francisco Kino', 'an %s and a %s' % (_SUGAR[0], _DIST[0]), 'einen %s und einen %s' % (_SUGAR[1], _DIST[1]),
	(('DISTILLERS_HOUSE', "distiller's house", 'dem Haus des Brenners'), ('DISTILLERY', 'distillery', 'dem Brennereibetrieb'), ('RUM_FACTORY', 'liquor factory', 'der Rum- und Schnapsfabrik')), 'rum', 'Rum', 'RUM')
_chain('HUMPHREY_GILBERT', 'Sir Humphrey Gilbert', 'an %s and a %s' % (_SUGAR[0], _DIST[0]), 'einen %s und einen %s' % (_SUGAR[1], _DIST[1]),
	(('TOBACCONIST_HOUSE', "tobacconist's house", 'dem Haus des Tabakhändlers'), ('TOBACCONIST_SHOP', "tobacconist's shop", 'dem Tabakladen'), ('CIGAR_FACTORY', 'cigar factory', 'der Zigarrenfabrik')), 'cigars', 'Zigarren', 'CIGARS')
_chain('GABRIEL_DE_CLIEU', 'Sieur de Clieu', 'an %s and a %s' % (_TOB[0], _DIST[0]), 'einen %s und einen %s' % (_TOB[1], _DIST[1]),
	(('BAKER_HOUSE', "baker's house", 'dem Haus des Bäckers'), ('BAKER_SHOP', "baker's shop", 'dem Bäckerladen'), ('BAKERY', 'bakery', 'der Bäckerei')), 'provisions', 'Proviant', 'BAKERY_GOODS')
_chain('WILLIAM_STRACHEY', 'William Strachey', 'an %s and a %s' % (_HB1[0], _WEAV[0]), 'einen %s und einen %s' % (_HB1[1], _WEAV[1]),
	(('FUR_TRADERS_HOUSE', "fur trader's house", 'dem Haus des Pelzhändlers'), ('FUR_TRADING_POST', 'fur trading post', 'dem Pelzhandelsposten'), ('FUR_FACTORY', 'coat factory', 'der Pelzwarenfabrik')), 'coats', 'Pelzmäntel', 'COATS')
_chain('SIR_JOHN_HARVEY', 'Sir John Harvey', 'a %s and a %s' % (_u('VETERAN_TOWN_GUARD', 'veteran town guard', '')[0], _u('LEATHER_TAYLOR', 'master upholsterer', '')[0]),
	'eine %s und einen %s' % (_u('VETERAN_TOWN_GUARD', '', 'Erfahrene Stadtwache')[1], _u('LEATHER_TAYLOR', '', 'Polsterermeister')[1]),
	(('LEATHER_PADDER_HOUSE', "upholsterer's house", 'dem Haus des Polsterers'), ('LEATHER_PADDER_SHOP', 'upholstery', 'der Polsterei'), ('LEATHER_PADDER_FACTORY', 'upholstery works', 'der Polstermanufaktur')), 'lined coats', 'Gefütterte Mäntel', 'PADDED_LEATHER_COATS')
_chain('BETSY_ROSS', 'Betsy Ross', 'an %s and a %s' % (_HB1[0], _WEAV[0]), 'einen %s und einen %s' % (_HB1[1], _WEAV[1]),
	(('TAILOR_HOUSE', "tailor's house", 'dem Haus des Schneiders'), ('TAILOR_SHOP', "tailor's shop", 'dem Schneiderladen'), ('TAILOR_FACTORY', 'clothing factory', 'der Schneiderei')), 'formal clothes', 'Festliche Kleidung', 'FESTIVE_CLOTHES')
_chain('JAKOB_FUGGER', 'Jakob Fugger', 'an %s and a %s' % (_TOB[0], _u('SPICE_TRADER', 'master silversmith', '')[0]), 'einen %s und einen %s' % (_TOB[1], _u('SPICE_TRADER', '', 'Silberschmiedemeister')[1]),
	(('SPICE_TRADERS_HOUSE', "silversmith's house", 'dem Haus des Silberschmieds'), ('SPICE_TRADERS_POST', 'silversmithy', 'der Silberschmiede'), ('SPICE_TRADERS_HALL', 'silverworks', 'der Silbermanufaktur')), 'silverware', 'Silberwaren', 'LUXURY_GOODS')
_chain('SAMUEL_BLOMMAERT', 'Samuel Blommaert', 'an %s and a %s' % (_u('COTTON_PLANTER', 'expert cotton planter', '')[0], _WEAV[0]), 'einen %s und einen %s' % (_u('COTTON_PLANTER', '', 'Erfahrenen Baumwollpflanzer')[1], _WEAV[1]),
	(('WEAVERS_HOUSE', "weaver's house", 'dem Haus des Webers'), ('WEAVERS_SHOP', "weaver's shop", 'dem Webereibetrieb'), ('TEXTILE_MILL', 'textile mill', 'der Textilfabrik')), 'cloth', 'Stoffe', 'CLOTH')
_chain('JOHN_WINTHROP_THE_YOUNGER', 'John Winthrop the Younger', 'two %s' % _u('GUNSMITH', 'master gunsmiths', '')[0], 'zwei %s' % _u('GUNSMITH', '', 'Büchsenmeister')[1],
	(('ARMORY', 'armoury', 'der Waffenkammer'), ('MAGAZINE', 'magazine', 'dem Magazin'), ('ARSENAL', 'arsenal', 'dem Arsenal')), 'guns', 'Schusswaffen', 'MUSKETS')
_chain('JUNIPERO_SERRA', 'Junípero Serra', 'a %s, an %s and a %s' % (_u('CHRISTIAN_MISSIONARY', 'Jesuit missionary', '')[0], _u('FARMER', 'expert farmer', '')[0], _u('BREWER', 'master brewer', '')[0]),
	'einen %s, einen %s und einen %s' % (_u('CHRISTIAN_MISSIONARY', '', 'Jesuitenmissionar')[1], _u('FARMER', '', 'Erfahrenen Bauern')[1], _u('BREWER', '', 'Braumeister')[1]),
	(('BREWERS_HOUSE', "brewer's house", 'dem Haus des Brauers'), ('BREWERY', 'brewery', 'der Brauerei'), ('BEER_FACTORY', 'beer factory', 'der Bierfabrik')), 'beer', 'Bier', 'BEER')
_chain('WILLIAM_TAILER', 'William Tailer', 'an %s and two %s' % (_u('FARMER', 'expert farmer', '')[0], _u('BAKER', 'master bakers', '')[0]),
	'einen %s und zwei %s' % (_u('FARMER', '', 'Erfahrenen Bauern')[1], _u('BAKER', '', 'Bäckermeister')[1]),
	(('BAKER_HOUSE', "baker's house", 'dem Haus des Bäckers'), ('BAKER_SHOP', "baker's shop", 'dem Bäckerladen'), ('BAKERY', 'bakery', 'der Bäckerei')), 'provisions', 'Proviant', 'BAKERY_GOODS')

_f('THOMAS_CHIPPENDALE', "[COLOR_TECH_TEXT]Thomas Chippendale[COLOR_REVERT] brings a [LINK=UNIT_FURNITURE_MAKER]master cabinetmaker[\\LINK] and an [LINK=UNIT_LUMBERJACK]expert lumberjack[\\LINK]. In the cabinetmaker's buildings your colonists make 1, 2 and 3 more [LINK=YIELD_FURNITURE]furniture[\\LINK] and [LINK=YIELD_PADDED_FURNITURE]upholstered furniture[\\LINK].",
	"[COLOR_TECH_TEXT]Thomas Chippendale[COLOR_REVERT] bringt einen [LINK=UNIT_FURNITURE_MAKER]Schreinermeister[\\LINK] und einen [LINK=UNIT_LUMBERJACK]Erfahrenen Holzfäller[\\LINK]. In den Gebäuden des Möbelschreiners stellen Ihre Kolonisten 1, 2 und 3 [LINK=YIELD_FURNITURE]Möbel[\\LINK] und [LINK=YIELD_PADDED_FURNITURE]Polstermöbel[\\LINK] mehr her.")
_f('SAMUEL_NICHOLAS', "[COLOR_TECH_TEXT]Samuel Nicholas[COLOR_REVERT] brings a [LINK=UNIT_BRAVE_LIEUTENANT]brave lieutenant[\\LINK] and an [LINK=UNIT_CAPABLE_CAPTAIN]able captain[\\LINK]. The [LINK=BUILDING_TAVERN]tavern[\\LINK] and its upgrades produce 1 to 4 more culture and happiness.",
	"[COLOR_TECH_TEXT]Samuel Nicholas[COLOR_REVERT] bringt einen [LINK=UNIT_BRAVE_LIEUTENANT]Mutigen Leutnant[\\LINK] und einen [LINK=UNIT_CAPABLE_CAPTAIN]Fähigen Kapitän[\\LINK]. Die [LINK=BUILDING_TAVERN]Taverne[\\LINK] und ihre Ausbaustufen erzeugen 1 bis 4 Kultur und Zufriedenheit mehr.")
_f('BENJAMIN_KISSAM', "[COLOR_TECH_TEXT]Benjamin Kissam[COLOR_REVERT] brings two [LINK=UNIT_JUDGE]honourable judges[\\LINK]. The courts produce 1 to 4 more law.",
	"[COLOR_TECH_TEXT]Benjamin Kissam[COLOR_REVERT] bringt zwei [LINK=UNIT_JUDGE]Ehrenwerte Richter[\\LINK]. Die Gerichte erzeugen 1 bis 4 Recht mehr.")
_f('JUAN_DE_PAREJA', "[COLOR_TECH_TEXT]Juan de Pareja[COLOR_REVERT] brings two [LINK=UNIT_MESTIZZO]mestizos[\\LINK] and two [LINK=UNIT_MULATTO]mulattos[\\LINK]. Indentured servants, mestizos and mulattos fight 10% better, learning by doing is 10% faster, and one more emigrant waits on the docks in Europe.",
	"[COLOR_TECH_TEXT]Juan de Pareja[COLOR_REVERT] bringt zwei [LINK=UNIT_MESTIZZO]Mestizen[\\LINK] und zwei [LINK=UNIT_MULATTO]Mulatten[\\LINK]. Schuldknechte, Mestizen und Mulatten kämpfen 10 % besser, Lernen durch Arbeit geht 10 % schneller, und in Europa wartet ein Auswanderer mehr am Hafen.")
_f('FRANCISCO_PIZARRO', "[COLOR_TECH_TEXT]Francisco Pizarro[COLOR_REVERT] brings two [LINK=UNIT_MOUNTED_CONQUISTADOR]mounted conquistadores[\\LINK], and all your land combat units receive the [LINK=PROMOTION_LOOTER]Looter[\\LINK] promotion.",
	"[COLOR_TECH_TEXT]Francisco Pizarro[COLOR_REVERT] bringt zwei [LINK=UNIT_MOUNTED_CONQUISTADOR]Berittene Konquistadoren[\\LINK], und alle Ihre Kampfeinheiten an Land erhalten die Beförderung [LINK=PROMOTION_LOOTER]Plünderer[\\LINK].")
_f('NICOLAS_DE_VILLEGAGNON', "[COLOR_TECH_TEXT]Nicolas Durand de Villegaignon[COLOR_REVERT] brings two [LINK=UNIT_VETERAN_TOWN_GUARD]veteran town guards[\\LINK], and all your land combat units receive the [LINK=PROMOTION_HOMELAND_GUARD1]Homeland Guard I[\\LINK] promotion.",
	"[COLOR_TECH_TEXT]Nicolas Durand de Villegaignon[COLOR_REVERT] bringt zwei [LINK=UNIT_VETERAN_TOWN_GUARD]Erfahrene Stadtwachen[\\LINK], und alle Ihre Kampfeinheiten an Land erhalten die Beförderung [LINK=PROMOTION_HOMELAND_GUARD1]Heimatverteidigung I[\\LINK].")
_f('JACQUES_CARTIER', "[COLOR_TECH_TEXT]Jacques Cartier[COLOR_REVERT] brings two [LINK=UNIT_PRIVATEER]privateers[\\LINK], and all your ships receive the [LINK=PROMOTION_SEA_EXPLORER]Sea Explorer[\\LINK] and [LINK=PROMOTION_MOBILITY2]Mobility II[\\LINK] promotions.",
	"[COLOR_TECH_TEXT]Jacques Cartier[COLOR_REVERT] bringt zwei [LINK=UNIT_PRIVATEER]Kaperschiffe[\\LINK], und alle Ihre Schiffe erhalten die Beförderungen [LINK=PROMOTION_SEA_EXPLORER]Entdecker der Meere[\\LINK] und [LINK=PROMOTION_MOBILITY2]Mobilität II[\\LINK].")
_f('PIET_HEYN', "Admiral [COLOR_TECH_TEXT]Piet Hein[COLOR_REVERT] brings two [LINK=UNIT_MERCHANTMAN]merchantmen[\\LINK] and a [LINK=UNIT_PIRATE_CUTTER]pirate cutter[\\LINK].",
	"Admiral [COLOR_TECH_TEXT]Piet Hein[COLOR_REVERT] bringt zwei [LINK=UNIT_MERCHANTMAN]Handelsschiffe[\\LINK] und einen [LINK=UNIT_PIRATE_CUTTER]Piratenkutter[\\LINK].")
_f('WALTER_RALEIGH', "[COLOR_TECH_TEXT]Sir Walter Raleigh[COLOR_REVERT] brings two [LINK=UNIT_FRIGATE]frigates[\\LINK].",
	"[COLOR_TECH_TEXT]Sir Walter Raleigh[COLOR_REVERT] bringt zwei [LINK=UNIT_FRIGATE]Fregatten[\\LINK].")
_f('SAMUEL_NICOLAS_MONARDES', "[COLOR_TECH_TEXT]Nicolás Monardes[COLOR_REVERT] brings two [LINK=UNIT_TOBACCO_PLANTER]expert tobacco planters[\\LINK] and two [LINK=UNIT_NATIVE_SLAVE]native slaves[\\LINK] and raises health in your colonies by 25%.",
	"[COLOR_TECH_TEXT]Nicolás Monardes[COLOR_REVERT] bringt zwei [LINK=UNIT_TOBACCO_PLANTER]Erfahrene Tabakpflanzer[\\LINK] und zwei [LINK=UNIT_NATIVE_SLAVE]Versklavte Ureinwohner[\\LINK] und steigert die Gesundheit in Ihren Kolonien um 25 %.")
_f('ROBERT_MORRIS', "Strengthen your shipbuilding with [COLOR_TECH_TEXT]Robert Morris[COLOR_REVERT]: the [LINK=BUILDING_DOCK]dock[\\LINK], [LINK=BUILDING_DRYDOCK]drydock[\\LINK] and [LINK=BUILDING_SHIPYARD]shipyard[\\LINK] produce 1, 2 and 3 more [LINK=YIELD_HAMMERS]production[\\LINK].",
	"Stärken Sie Ihren Schiffbau mit [COLOR_TECH_TEXT]Robert Morris[COLOR_REVERT]: [LINK=BUILDING_DOCK]Hafen[\\LINK], [LINK=BUILDING_DRYDOCK]Trockendock[\\LINK] und [LINK=BUILDING_SHIPYARD]Schiffswerft[\\LINK] erzeugen 1, 2 und 3 [LINK=YIELD_HAMMERS]Produktion[\\LINK] mehr.")
_f('JAMES_MADISON', "With [COLOR_TECH_TEXT]James Madison[COLOR_REVERT] the [LINK=BUILDING_ARMORY]armoury[\\LINK], [LINK=BUILDING_MAGAZINE]magazine[\\LINK] and [LINK=BUILDING_ARSENAL]arsenal[\\LINK] make 1, 2 and 4 more [LINK=YIELD_MUSKETS]guns[\\LINK] and [LINK=YIELD_CANNONS]cannons[\\LINK].",
	"Mit [COLOR_TECH_TEXT]James Madison[COLOR_REVERT] stellen [LINK=BUILDING_ARMORY]Waffenkammer[\\LINK], [LINK=BUILDING_MAGAZINE]Magazin[\\LINK] und [LINK=BUILDING_ARSENAL]Arsenal[\\LINK] 1, 2 und 4 [LINK=YIELD_MUSKETS]Schusswaffen[\\LINK] und [LINK=YIELD_CANNONS]Kanonen[\\LINK] mehr her.")
_f('JOHN_ADAMS', "With [COLOR_TECH_TEXT]John Adams[COLOR_REVERT] education improves by 25% everywhere, and each [LINK=BUILDING_UNIVERSITY]university[\\LINK] produces 10 [LINK=YIELD_BELLS]liberty bells[\\LINK].",
	"Mit [COLOR_TECH_TEXT]John Adams[COLOR_REVERT] verbessert sich die Bildung überall um 25 %, und jede [LINK=BUILDING_UNIVERSITY]Universität[\\LINK] erzeugt 10 [LINK=YIELD_BELLS]Freiheitsglocken[\\LINK].")
_f('JOHN_WINTHROP', "With [COLOR_TECH_TEXT]John Winthrop[COLOR_REVERT] the [LINK=BUILDING_CHAPEL]chapel[\\LINK], [LINK=BUILDING_CHURCH]church[\\LINK] and [LINK=BUILDING_CATHEDRAL]abbey[\\LINK] produce 1, 2 and 4 more [LINK=YIELD_HAMMERS]production[\\LINK].",
	"Mit [COLOR_TECH_TEXT]John Winthrop[COLOR_REVERT] erzeugen [LINK=BUILDING_CHAPEL]Kapelle[\\LINK], [LINK=BUILDING_CHURCH]Kirche[\\LINK] und [LINK=BUILDING_CATHEDRAL]Abtei[\\LINK] 1, 2 und 4 [LINK=YIELD_HAMMERS]Produktion[\\LINK] mehr.")

# missing everywhere: used by PROFESSION_ROYAL_ARTILLERY
ADD['TXT_KEY_PROFESSION_ROYAL_HELP'] = (
	"Siege unit of the King's Royal Expeditionary Force. It cannot be built in the New World.",
	"Belagerungseinheit der königlichen Expeditionsarmee. Kann in der Neuen Welt nicht gebaut werden.")


SECTION['TXT_KEY_YIELD_FURNITURE_PEDIA'] = (
	r"[COLOR_HIGHLIGHT_TEXT]Furniture[COLOR_REVERT] is made from [LINK=YIELD_LUMBER]lumber[\LINK] by colonists in the [LINK=PROFESSION_FURNITURE_MAKER]furniture maker[\LINK] profession in the [LINK=BUILDING_FURNITURE_MAKERS_HOUSE]cabinetmaker's house[\LINK] or one of its upgrades. Together with [LINK=YIELD_CLOTH]cloth[\LINK] it becomes [LINK=YIELD_PADDED_FURNITURE]upholstered furniture[\LINK]. [LINK=UNIT_FURNITURE_MAKER]Master cabinetmakers[\LINK] make twice as much.",
	r"[COLOR_HIGHLIGHT_TEXT]Möbel[COLOR_REVERT] fertigt ein Kolonist im Beruf [LINK=PROFESSION_FURNITURE_MAKER]Möbelschreiner[\LINK] im [LINK=BUILDING_FURNITURE_MAKERS_HOUSE]Haus des Möbelmachers[\LINK] oder dessen Ausbaustufen aus [LINK=YIELD_LUMBER]Holz[\LINK]. Zusammen mit [LINK=YIELD_CLOTH]Stoffen[\LINK] werden daraus [LINK=YIELD_PADDED_FURNITURE]Polstermöbel[\LINK]. [LINK=UNIT_FURNITURE_MAKER]Schreinermeister[\LINK] schaffen doppelt so viel.")

_ABBEY_DE = ('DE', r"Baut man anschließend eine [COLOR_BUILDING_TEXT]Kathedrale[COLOR_REVERT]", r"Baut man anschließend eine [COLOR_BUILDING_TEXT]Abtei[COLOR_REVERT]")
for _t in ('TXT_KEY_BUILDING_CHAPEL_STRATEGY', 'TXT_KEY_BUILDING_CHURCH_STRATEGY', 'TXT_KEY_PROFESSION_PREACHER_STRATEGY', 'TXT_KEY_UNIT_PREACHER_STRATEGY'):
	SUB.setdefault(_t, []).append(_ABBEY_DE)
SUB.setdefault('TXT_KEY_CONCEPT_FATHERS_PEDIA', []).append(('DE', r"[LINK=BUILDING_CATHEDRAL]Kathedralen[\LINK]", r"[LINK=BUILDING_CATHEDRAL]Abteien[\LINK]"))
SUB.setdefault('TXT_KEY_CONCEPT_UNITS_PEDIA', []).append(('DE', r"[LINK=BUILDING_CATHEDRAL]Kathedralen[\LINK]", r"[LINK=BUILDING_CATHEDRAL]Abteien[\LINK]"))
SUB.setdefault('TXT_KEY_CONCEPT_SPECIALISTS_PEDIA', []).append(('DE', r"[LINK=BUILDING_CATHEDRAL]Kathedrale[\LINK]", r"[LINK=BUILDING_CATHEDRAL]Abtei[\LINK]"))
SUB.setdefault('TXT_KEY_CONCEPT_PROFESSIONS_PEDIA', []).append(('DE', r"[LINK=BUILDING_CATHEDRAL]Kathedrale[\LINK]", r"[LINK=BUILDING_CATHEDRAL]Abtei[\LINK]"))
for _t in ():	# 0.15: both strategy texts are rewritten whole (FIX below)
	SUB.setdefault(_t, []).extend([
		('EN', r"[COLOR_BUILDING_TEXT]Cathedrals[COLOR_REVERT]", r"[COLOR_BUILDING_TEXT]Abbeys[COLOR_REVERT]"),
		('DE', r"[COLOR_BUILDING_TEXT]Kathedralen[COLOR_REVERT]", r"[COLOR_BUILDING_TEXT]Abteien[COLOR_REVERT]")])
SUB.setdefault('TXT_KEY_CONCEPT_COMBAT_PEDIA', []).extend([
	('EN', r"such as the [LINK=UNIT_CARRACK]carrack[\LINK], the [LINK=UNIT_CARAVEL]caravel[\LINK], the [LINK=UNIT_CARAVELA_REDONDA]caravela redonda[\LINK], the [LINK=UNIT_FLUYT]fluyt[\LINK], the [LINK=UNIT_MERCHANTMAN]merchantman[\LINK] and the [LINK=UNIT_BRIGANTINE]brigantine[\LINK] have",
		r"such as the [LINK=UNIT_CARAVEL]caravel[\LINK], the [LINK=UNIT_CARAVELA_REDONDA]caravela redonda[\LINK] and the [LINK=UNIT_MERCHANTMAN]merchantman[\LINK] have"),
	('DE', r"wie der [LINK=UNIT_MERCHANTMAN]Westindienfahrer[\LINK] und die [LINK=UNIT_CARAVEL]Karavelle[\LINK]", r"wie das [LINK=UNIT_MERCHANTMAN]Handelsschiff[\LINK] und die [LINK=UNIT_CARAVEL]Karavelle[\LINK]")])
SUB.setdefault('TXT_KEY_CONCEPT_DOMESTIC_MARKETS_PEDIA', []).extend([
	('EN', r" Those are cheese, yerba maté, wool cloth, pig leather aprons, wine, rapeseed oil and train oil.", ''),
	('EN', r" When demand is multiplied by price, coffee and [LINK=YIELD_WHALE_OIL]train oil[\LINK] are the top two for revenue. Salt is 20% less, but still solidly in third place.", '')])
SUB.setdefault('TXT_KEY_CONCEPT_NEW_STORAGE_PEDIA', []).append(
	('DE', r"Wenn Sie ein [COLOR_HIGHLIGHT_TEXT]Zollhaus[COLOR_REVERT] oder ein [COLOR_HIGHLIGHT_TEXT]Zentrales Zollamt[COLOR_REVERT] besitzen, werden die Waren für 80 % bzw. 90 % des", r"Wenn Sie ein [COLOR_HIGHLIGHT_TEXT]Zollhaus[COLOR_REVERT] besitzen, werden die Waren für 80 % des"))


# 0.14: where silver comes from (same wording as SILVER_PEDIA / TRADE_GOODS_PEDIA in economy_apply.py);
# the silver deposit (BONUS_GOLD gives silver since 0.10) carries the name of its good
FIX['TXT_KEY_CASUAL_YIELD_SILVER_PEDIA'] = (
	'Silver comes from silver deposits on hills and mountains. A colonist mines it there as a silver miner, an expert prospector mines much more. A river alone gives no silver. You can also buy silver from the natives or in Europe. Europe pays well for it, and a silversmith turns it into silverware with tools.',
	'Silber kommt aus Silbervorkommen auf Hügeln und Bergen. Dort schürft es ein Kolonist im Beruf Schürfer (Silber), ein Erfahrener Schürfer deutlich mehr. Ein Fluss allein bringt kein Silber. Silber kann man auch bei den Ureinwohnern oder in Europa kaufen. Europa zahlt gut dafür, und ein Silberschmied macht daraus mit Werkzeug Silberwaren.')
FIX['TXT_KEY_CASUAL_YIELD_TRADE_GOODS_PEDIA'] = (
	'Trade goods come from Europe only; no colony makes them. Buy them in Europe for trade with native villages: the natives pay a little more than Europe asks, most in a village that wants them, less once a village has plenty.',
	'Handelswaren gibt es nur in Europa, keine Kolonie stellt sie her. Man kauft sie in Europa für den Handel mit den Dörfern der Ureinwohner: Die Ureinwohner zahlen etwas mehr, als Europa verlangt, am meisten in einem Dorf, das sie sich wünscht, weniger, wenn ein Dorf schon viele hat.')
FIX['TXT_KEY_BONUS_GOLD'] = ('Silver deposits', 'Silbervorkommen')
SECTION['TXT_KEY_BONUS_GOLD_PEDIA'] = (
	r"[COLOR_HIGHLIGHT_TEXT]Silver deposits[COLOR_REVERT] occur on [COLOR_HIGHLIGHT_TEXT]hills[COLOR_REVERT] and [COLOR_HIGHLIGHT_TEXT]mountain[COLOR_REVERT] plots and are the only place where colonists mine [LINK=YIELD_GOLD]silver[\LINK]: 2 silver for a [LINK=PROFESSION_GOLD_MINER]silver miner[\LINK], 3 more for an [LINK=UNIT_PROSPECTOR]expert prospector[\LINK]. ",
	r"[COLOR_HIGHLIGHT_TEXT]Silbervorkommen[COLOR_REVERT] gibt es auf [COLOR_HIGHLIGHT_TEXT]Hügeln[COLOR_REVERT] und [COLOR_HIGHLIGHT_TEXT]Bergen[COLOR_REVERT]. Nur dort schürfen Kolonisten [LINK=YIELD_GOLD]Silber[\LINK]: 2 Silber im Beruf [LINK=PROFESSION_GOLD_MINER]Schürfer (Silber)[\LINK], 3 mehr für einen [LINK=UNIT_PROSPECTOR]Erfahrenen Schürfer[\LINK].")

# ---------------------------------------------------------------- 0.15: audit of the player texts (docs/casual/CHANGELOG.md 0.15)
CT, CR = '[COLOR_TECH_TEXT]', '[COLOR_REVERT]'
CU = '[COLOR_UNIT_TEXT]'
FIX.update({
	# Lagebild: second settler joins, the soldier guards; real button and popup texts
	'TXT_KEY_CASUAL_LAGE_FOODWOOD_DO': (
		"First choose what your colony builds. Your colonists then find their own work: lumber, carpentry and food. Walk your second settler into the colony and press B (Join settlement) - then he works there too. The soldier stays in the colony as its guard. Anyone you drag to a job yourself stays there.",
		"Wähl zuerst, was deine Kolonie bauen soll. Ihre Arbeit suchen sich die Kolonisten dann selbst: Holz, Zimmerei und Nahrung. Lauf mit dem zweiten Siedlungsgründer in die Kolonie und drück B (Anschluss an Siedlung) - dann arbeitet er dort mit. Der Soldat bleibt als Wache in der Kolonie. Wen du selbst auf einen Platz ziehst, der bleibt dort."),
	'TXT_KEY_CASUAL_LAGE_SCOUT_WHY': ("Chiefs give gold and maps and show what a village teaches.", "Häuptlinge schenken Gold und Karten und zeigen, was ein Dorf lehrt."),
	'TXT_KEY_CASUAL_LAGE_SCOUT_DO': (
		"Click 'show me': it picks your scout (the unit called Scout - not the soldier, who rides a horse too). Then right-click a native village and choose 'Ask to speak with the chief'.",
		"Klick „zeig mir wo“: Das wählt deinen Späher aus (die Einheit namens Späher - nicht den Soldaten, der auch reitet). Dann Rechtsklick auf ein Dorf der Ureinwohner und im Fenster „Um ein Gespräch mit dem Häuptling bitten“ wählen."),
	'TXT_KEY_CASUAL_LAGE_WAREHOUSE_WHY': (
		"Above the storage limit half the surplus spoils every turn. The Storage House holds more; its expansions sell what spoils.",
		"Über der Lagergrenze verdirbt jede Runde die Hälfte des Überschusses. Das Lagerhaus fasst mehr, seine Erweiterungen verkaufen, was verdirbt."),
	'TXT_KEY_CASUAL_STORAGE_OVERFULL': (
		"[COLOR_NEGATIVE_TEXT]Storage overfull (%d1/%d2): half the surplus spoils every turn[COLOR_REVERT]",
		"[COLOR_NEGATIVE_TEXT]Lager überfüllt (%d1/%d2): Jede Runde verdirbt die Hälfte des Überschusses[COLOR_REVERT]"),
	'TXT_KEY_CASUAL_HINT_STORAGE_REC': (
		"Half the surplus spoils every turn. Sell the good, carry it away or build a warehouse; the warehouse expansions sell what spoils.",
		"Jede Runde verdirbt die Hälfte des Überschusses. Ware verkaufen, abtransportieren oder ein Lagerhaus bauen; die Lagerhauserweiterungen verkaufen, was verdirbt."),
	'TXT_KEY_HANDICAP_CASUAL_HELP': (
		"Casual difficulty for a relaxed cooperative evening: about 2000 gold at the start, plus an experienced scout and an experienced pioneer. With Fair Start they sail on your start ship; without it they wait on the Europe docks (pick them up with a ship or the emigrant ship). Everything else as on Pilgrim.",
		"Casual-Schwierigkeit für einen entspannten Koop-Abend: rund 2000 Gold zu Beginn, dazu ein erfahrener Späher und ein erfahrener Pionier. Mit „Fairer Start“ fahren sie auf deinem Startschiff mit, ohne die Option warten sie am Kai in Europa (mit dem Schiff oder dem Auswandererschiff abholen). Alles andere wie bei Pilger."),
	'TXT_KEY_PLAYEROPTION_LEAVE_FORESTS_HELP': (
		"With this option automated pioneers never clear a forest to build a fort there. Without it too, automated pioneers keep every colony's forest minimum (5 forest plots, 9 in a forest city, at most half of its land plots) and replant forest when there are fewer.",
		"Mit dieser Option roden automatisierte Pioniere keinen Wald, um dort ein Fort zu bauen. Auch ohne die Option halten automatisierte Pioniere in jeder Kolonie den Mindestwald (5 Waldfelder, 9 in einer Waldstadt, höchstens die Hälfte ihrer Landfelder) und forsten auf, wenn es weniger sind."),
	# founding fathers: what the XML gives now
	'TXT_KEY_FATHER_GREGORIO_DE_MATTOS_E_GUERRA_STRATEGY': (
		CT + "Gregório de Matos" + CR + " brings four " + CU + "freed slaves" + CR + ". Slaves cause 25% less unhappiness, and slaves, servants and criminals work their way to freedom 50% more often.",
		CT + "Gregório de Matos" + CR + " bringt vier " + CU + "Befreite Sklaven" + CR + ". Sklaven verursachen 25 % weniger Unzufriedenheit, und Sklaven, Schuldknechte und Sträflinge arbeiten sich 50 % häufiger frei."),
	'TXT_KEY_FATHER_SOR_JUANA_STRATEGY': (
		"With " + CT + "Sor Juana Inés de la Cruz" + CR + " in your Continental Congress your colonies produce 20% more [COLOR_HIGHLIGHT_TEXT]education[COLOR_REVERT], and every colony gets a free [COLOR_BUILDING_TEXT]chapel[COLOR_REVERT].",
		"Mit " + CT + "Sor Juana Inés de la Cruz" + CR + " im Kontinentalkongress erzeugen deine Kolonien 20 % mehr [COLOR_HIGHLIGHT_TEXT]Bildung[COLOR_REVERT], und jede Kolonie bekommt eine kostenlose [COLOR_BUILDING_TEXT]Kapelle[COLOR_REVERT]."),
	'TXT_KEY_FATHER_JUAN_DE_BERMUDEZ_STRATEGY': (
		"You'll ply the seas with added ease when " + CT + "Juan Bermúdez" + CR + " is at your side: all your " + CU + "caravels" + CR + ", " + CU + "Caravelas Redondas" + CR + ", " + CU + "merchantmen" + CR + ", " + CU + "galleons" + CR + " and " + CU + "slave barques" + CR + " get +1 movement.",
		"Mit dem Beistand von " + CT + "Juan Bermúdez" + CR + " segelt deine Flotte noch flotter: Alle " + CU + "Karavellen" + CR + ", " + CU + "Quersegelkaravellen" + CR + ", " + CU + "Handelsschiffe" + CR + ", " + CU + "Galeonen" + CR + " und " + CU + "Sklavenbarken" + CR + " bekommen +1 Bewegung."),
	'TXT_KEY_FATHER_IVAN_KUSKOV_STRATEGY': (
		"Convincing " + CT + "Ivan Aleksandrovich Kuskov" + CR + " to join your Continental Congress brings a caravel, gives every colony 2 more [COLOR_HIGHLIGHT_TEXT]food[COLOR_REVERT], makes [COLOR_HIGHLIGHT_TEXT]buying land from natives[COLOR_REVERT] 25% cheaper and gives your " + CU + "caravels" + CR + " and " + CU + "merchantmen" + CR + " +1 movement.",
		"Wenn " + CT + "Ivan Aleksandrovich Kuskov" + CR + " deinem Kontinentalkongress beitritt, bringt er eine Karavelle, jede Kolonie erzeugt 2 [COLOR_HIGHLIGHT_TEXT]Nahrung[COLOR_REVERT] mehr, der [COLOR_HIGHLIGHT_TEXT]Landkauf von Ureinwohnern[COLOR_REVERT] wird 25 % billiger, und deine " + CU + "Karavellen" + CR + " und " + CU + "Handelsschiffe" + CR + " bekommen +1 Bewegung."),
	'TXT_KEY_FATHER_DE_GRASSE_STRATEGY': (
		"The Admiral " + CT + "Comte de Grasse" + CR + " makes your " + CU + "frigates" + CR + " 10% stronger, the warships of the colonies.",
		"Der Admiral " + CT + "Comte de Grasse" + CR + " macht deine " + CU + "Fregatten" + CR + ", die Kriegsschiffe der Kolonien, um 10 % stärker."),
	'TXT_KEY_FATHER_WALTER_RALEIGH_STRATEGY': (
		CT + "Sir Walter Raleigh" + CR + r" brings two [LINK=UNIT_FRIGATE]frigates[\LINK]; all your frigates are 10% stronger.",
		CT + "Sir Walter Raleigh" + CR + r" bringt zwei [LINK=UNIT_FRIGATE]Fregatten[\LINK]; alle deine Fregatten sind um 10 % stärker."),
	'TXT_KEY_FATHER_JAMES_COOK_STRATEGY': (
		"Add " + CT + "James Cook" + CR + " as a Founding Father: he brings an able captain and a privateer, makes special events twice as likely when you explore at sea, and gives all your ships the promotions High Sea Fisherman I and II against wild animals at sea.",
		"Gewinne " + CT + "James Cook" + CR + " als Gründervater: Er bringt einen Fähigen Kapitän und ein Kaperschiff, verdoppelt die Chance auf besondere Ereignisse beim Erkunden auf See und gibt allen deinen Schiffen die Beförderungen Hochseefischer I und II gegen wilde Tiere auf See."),
	'TXT_KEY_FATHER_LOUIS_JOLLIET_STRATEGY': (
		"Add " + CT + "Louis Jolliet" + CR + " as a Founding Father: he brings a ranger, makes special events twice as likely when you explore ruins on land, and gives your gun, mounted and melee units the promotion Wild Animal Hunter I against wild animals.",
		"Gewinne " + CT + "Louis Jolliet" + CR + " als Gründervater: Er bringt einen Ranger, verdoppelt die Chance auf besondere Ereignisse beim Erkunden von Ruinen an Land und gibt deinen Einheiten mit Schusswaffen, Reitern und Nahkämpfern die Beförderung Wildtierjäger I gegen wilde Tiere."),
	'TXT_KEY_FATHER_ROBERT_KING_CARTER_I_STRATEGY': (
		"Add " + CT + "Robert Carter" + CR + " as a Founding Father: he brings a pioneer, and your improvements (farms, plantations, mines and all others) grow to their next level 25% faster.",
		"Gewinne " + CT + "Robert Carter" + CR + " als Gründervater: Er bringt einen Pionier, und deine Geländeverbesserungen (Farmen, Plantagen, Minen und alle anderen) wachsen 25 % schneller zur nächsten Stufe."),
	'TXT_KEY_UNITCOMBAT_GUN': (None, 'Schusswaffen-Einheiten'),
	# names and typos
	'TXT_KEY_CASUAL_SITE_CAPITAL_HELP': (None, 'Küste mit Zugang nach Europa: Hafen, Verarbeitung deiner Hauptware, Glocken und Schule.'),
	'TXT_KEY_BUILD_REMOVE_LIGHT_FOREST': (r'Chop down the [LINK=FEATURE_LIGHT_FOREST]light forest[\LINK]', r'[LINK=FEATURE_LIGHT_FOREST]Buschland[\LINK] roden'),
	'TXT_KEY_BONUS_IGUANA': (None, 'Leguan'),
	'TXT_KEY_BONUS_LLAMA': (None, 'Lamas'),
	'TXT_KEY_BONUS_SHRIMP': (None, 'Garnelen'),
	'TXT_KEY_HINT_47': (
		'To found a colony you need a unit in the Settler profession (equipment: food, lumber, horses and tools - from Europe or from the store of a colony). Move it to the place and press B (Build Settlement).',
		'Um eine Kolonie zu gründen, braucht man eine Einheit im Beruf Siedlungsgründer (Ausrüstung: Nahrung, Holz, Pferde und Eisenwaren - aus Europa oder aus dem Lager einer Kolonie). Die Einheit an den Ort ziehen und B drücken (Siedlung gründen).'),
	# game speeds: the same turn counts as CIV4GameSpeedInfo.xml, which evening, no turn limit
	'TXT_KEY_GAMESPEED_CASUAL_SHORT_HELP': (
		'Colonization Casual, short: about 110 turns, 3 years per turn - for one evening (2–3 hours with four players). Training, buildings and founding fathers at 35 percent, growth at 50 percent. No turn limit: the game goes on until independence is won.',
		'Colonization Casual, kurz: etwa 110 Runden, 3 Jahre pro Runde - für einen Abend (2–3 Stunden zu viert). Ausbildung, Gebäude und Gründerväter 35 Prozent, Wachstum 50 Prozent. Kein Rundenlimit: Die Partie läuft, bis die Unabhängigkeit gewonnen ist.'),
	'TXT_KEY_GAMESPEED_CASUAL_HELP': (
		'Colonization Casual, medium: about 160 turns, 2 years per turn - for a long evening (3–4 hours with four players). Growth, training, buildings and founding fathers at 50 percent; units in Europe cost half. No turn limit: the game goes on until independence is won.',
		'Colonization Casual, mittel: etwa 160 Runden, 2 Jahre pro Runde - für einen langen Abend (3–4 Stunden zu viert). Wachstum, Ausbildung, Gebäude und Gründerväter 50 Prozent; Einheiten in Europa kosten die Hälfte. Kein Rundenlimit: Die Partie läuft, bis die Unabhängigkeit gewonnen ist.'),
	'TXT_KEY_GAMESPEED_CASUAL_LONG_HELP': (
		'Colonization Casual, long: about 240 turns, 16 months per turn - for two evenings (4–6 hours with four players). Everything at 75 percent. No turn limit: the game goes on until independence is won.',
		'Colonization Casual, lang: etwa 240 Runden, 16 Monate pro Runde - für zwei Abende (4–6 Stunden zu viert). Alles 75 Prozent. Kein Rundenlimit: Die Partie läuft, bis die Unabhängigkeit gewonnen ist.'),
	# dashboard one-liners (about 34 characters; the whole sentence is in the tooltip)
	'TXT_KEY_CASUAL_DASH_COLLAPSED': ('%d1 critical, %d2 warnings, %d3 info', '%d1 kritisch, %d2 Warnungen, %d3 Info'),
	'TXT_KEY_CASUAL_CARD_MORE': ('More colonies: fold the list', 'Mehr Kolonien: Liste zuklappen'),
	'TXT_KEY_CASUAL_CARD_TITLE': ('Plans: %d1 running, %d2 to check', 'Pläne: %d1 laufen, %d2 zu prüfen'),
	'TXT_KEY_CASUAL_DASH_ARMY_KING': ("Army: yours %d1, king's %d2", 'Armee: deine %d1, König %d2'),
	'TXT_KEY_CASUAL_DASH_INDEPENDENCE_TEAM': ('Team: %d1%% rebels, bells +%d2', 'Team: %d1%% Rebellen, Glocken +%d2'),
	'TXT_KEY_CASUAL_GUIDE_TITLE': ('First steps (%d1 of %d2)', 'Erste Schritte (%d1 von %d2)'),
	'TXT_KEY_CASUAL_HINT_NOT_CASUAL': ('Not Casual: %s1 / %s2', 'Kein Casual: %s1 / %s2'),
	'TXT_KEY_CASUAL_HINT_NOT_CASUAL_REC': (
		"Start gold, free experts and the king's army differ from Casual. The advice of this panel is made for the Casual difficulty and a Casual speed. For that balance start a new game with them; otherwise just keep it in mind.",
		'Startgold, freie Experten und die Armee des Königs sind anders als bei Casual. Die Ratschläge dieses Panels sind für die Schwierigkeit Casual und ein Casual-Tempo gemacht. Für diese Balance starte ein neues Spiel damit; sonst behalte es einfach im Hinterkopf.'),
	'TXT_KEY_CASUAL_HINT_OVERFLOW': ('%s1: %s2 spoils (storage full)', '%s1: %s2 verdirbt (Lager voll)'),
	'TXT_KEY_CASUAL_HINT_UNHAPPY': ('%s1: unrest soon (-%d2/+%d3)', '%s1: Unruhe droht (-%d2/+%d3)'),
	'TXT_KEY_CASUAL_HINT_UNREST': ('%s1: unrest, %d2 more turn(s)', '%s1: Unruhe, noch %d2 Runde(n)'),
	'TXT_KEY_CASUAL_HINT_UNREST_REC': (
		'(-: discontent, +: contentment) Build a church or tavern, put a preacher to work, store beer or rum, keep a soldier in the colony.',
		'(-: Unzufriedenheit, +: Zufriedenheit) Kirche oder Taverne bauen, Prediger einsetzen, Bier oder Rum einlagern, einen Soldaten in der Kolonie lassen.'),
	'TXT_KEY_CASUAL_HINT_BELLS': ('No liberty bells', 'Keine Freiheitsglocken'),
	'TXT_KEY_CASUAL_HINT_BUILT_SUGGEST': ('%s1: %s2 done soon, then %s3?', '%s1: %s2 bald fertig, dann %s3?'),
	'TXT_KEY_CASUAL_HINT_ROUTE': ('%s1: %s2 not sent to %s3', '%s1: %s2 kommt nicht nach %s3'),
	'TXT_KEY_CASUAL_HINT_DOCKS': ('%d1 units on the Europe docks', '%d1 Einheiten am Kai in Europa'),
	'TXT_KEY_CASUAL_HINT_STORAGE_SOON': ('%s1: %s2 full in %d3 turns', '%s1: %s2 voll in %d3 Runden'),
	'TXT_KEY_CASUAL_HINT_SUGGEST': ('%s1 builds nothing: %s2?', '%s1 baut nichts: %s2?'),
	'TXT_KEY_CASUAL_INDEP_MUSKETS': ('Guns: %d1 in stock, %d2 needed', 'Schusswaffen: %d1 da, %d2 nötig'),
	'TXT_KEY_CASUAL_INDEP_HORSES': ('Horses: %d1 (%d2 per dragoon)', 'Pferde: %d1 (%d2 je Dragoner)'),
	'TXT_KEY_CASUAL_INDEP_ARTILLERY_NONE': ('Artillery: none - build or buy', 'Artillerie: keine - bauen/kaufen'),
	'TXT_KEY_CASUAL_INDEP_COLONY': ('%s1: %d2/%d3 soldiers, %s4', '%s1: %d2/%d3 Soldaten, %s4'),
	'TXT_KEY_CASUAL_INDEP_REST': ('+%d1 colonies with gaps, %d2 ready', '+%d1 Kolonien mit Lücken, %d2 bereit'),
	'TXT_KEY_CASUAL_LAGE_FOUND': ('Found capital on green square', 'Hauptstadt auf grünem Feld gründen'),
	'TXT_KEY_CASUAL_LAGE_SECOND': (None, 'Zweite Kolonie auf grauem Feld'),
	'TXT_KEY_CASUAL_LAGE_PIONEER': ('Pioneer: road, first special field', 'Pionier: Straße, erstes Sonderfeld'),
	'TXT_KEY_CASUAL_LAGE_TRAIN': (None, 'Kolonisten im Dorf lernen lassen'),
	'TXT_KEY_CASUAL_LAGE_BUY_HAVE': ('Food expert: there from the start', 'Nahrungs-Experte: schon da'),
	'TXT_KEY_CASUAL_LAGE_WAGON_SHIP': ('Ship route instead of a wagon', 'Schiffsroute statt Wagen'),
})
ADD.update({
	# decisions: one short line on the panel, the sentence of the old key in the tooltip
	'TXT_KEY_CASUAL_DECIDE_SITE_LINE': ('New: %s1 near %s2, +%d3 gold', 'Neu: %s1 bei %s2, +%d3 Gold'),
	'TXT_KEY_CASUAL_DECIDE_EXPERT_LINE': ('Buy (+%d2 gold): %s1', 'Kaufen (+%d2 Gold): %s1'),
	'TXT_KEY_CASUAL_DECIDE_EXPERT_LINE_AFRICA': ('Buy (Africa, +%d2 gold): %s1', 'Kaufen (Afrika, +%d2 Gold): %s1'),
	'TXT_KEY_CASUAL_DECIDE_EXPERT_AFRICA': ('Buy: %s1 for %s2 (about %d3 gold in Africa, Shift+F2; Europe does not sell it) - brings about +%d4 gold per turn.',
		'Kaufen: %s1 für %s2 (etwa %d3 Gold in Afrika, Umschalt+F2; Europa verkauft ihn nicht) - bringt etwa +%d4 Gold je Runde.'),
	'TXT_KEY_CASUAL_DECIDE_CHAIN_LINE': ('Process %s1: +%d2 gold', '%s1 verarbeiten: +%d2 Gold'),
	'TXT_KEY_CASUAL_DECIDE_SAIL_LINE': ('%s1: goods for %d2 gold', '%s1: Waren für %d2 Gold'),
	'TXT_KEY_CASUAL_DECIDE_OVERFLOW_LINE': ('%s1: storage nearly full', '%s1: Lager fast voll'),
	'TXT_KEY_CASUAL_DECIDE_CARGO_LINE': ('%s1: cargo for %d2 gold', '%s1: Ladung für %d2 Gold'),
	# custom house hint (0.15)
	'TXT_KEY_CASUAL_HINT_CUSTOM_HOUSE': ('%s1: build a Custom House', '%s1: Zollhaus bauen'),
	'TXT_KEY_CASUAL_HINT_CUSTOM_HOUSE_REC': ('Goods spoil in your port. The Custom House sells the surplus every turn by itself. Or give a ship the route to Europe (key R).',
		'In deinem Hafen verderben Waren. Das Zollhaus verkauft den Überschuss jede Runde von selbst. Oder gib einem Schiff die Route nach Europa (Taste R).'),
})
_GUN = ('DE', 'Schießpulver-Einheiten', 'Einheiten mit Schusswaffen')
SUB.update({
	'TXT_KEY_CONCEPT_CASUAL_BTP_PEDIA': [
		('EN', 'about 60 trade goods instead of 16', '24 trade goods instead of 16'),
		('EN', 'colonies have health (coast and hills help) and contentment. Unhappy colonies riot, happy ones celebrate. Crime and law matter in big colonies.',
			'from 8 citizens on, health (coast and hills help) and contentment count, from 12 on crime too. Riots and festivals only happen from 16 citizens on.'),
		('DE', 'rund 60 Handelswaren statt 16', '24 Handelswaren statt 16'),
		('DE', 'Siedler brauchen Nahrung', 'Siedlungsgründer brauchen Nahrung'),
		('DE', 'Kolonien haben Gesundheit (Küste und Hügel helfen) und Zufriedenheit. Unzufriedene Kolonien machen Unruhe, zufriedene feiern Feste. In großen Kolonien zählen Kriminalität und Ordnung.',
			'Ab 8 Einwohnern zählen Gesundheit (Küste und Hügel helfen) und Zufriedenheit, ab 12 auch Kriminalität. Unruhen und Feste gibt es erst ab 16 Einwohnern.'),
		('EN', "Reduced REF also halves the king's starting army.", "Reduced REF also cuts the king's starting army to 30 percent (about 12 land units)."),
		('DE', 'Reduzierte Königsarmee halbiert auch die Startarmee des Königs.', 'Kleineres Königliches Expeditionskorps verkleinert auch die Startarmee des Königs auf 30 Prozent (etwa 12 Landeinheiten).')],
	'TXT_KEY_CASUAL_LAGE_FOUND_DO': [('EN', 'press B (found colony)', 'press B (Build Settlement)'), ('DE', 'drück B (Kolonie gründen)', 'drück B (Siedlung gründen)')],
	'TXT_KEY_CASUAL_LAGE_CONFIRM_DO': [('EN', "under 'Colony plans'", "under 'Plans'"), ('DE', 'bei „Stadtpläne“', 'bei „Pläne“')],
	'TXT_KEY_GAMEOPTION_FAIR_START_HELP': [('DE', 'Caravela Redonda', 'Quersegelkaravelle')],
	'TXT_KEY_GAMEOPTION_NO_MORE_VARIABLES_HIDDEN_HELP': [('DE', 'angzeigt', 'angezeigt')],
	'TXT_KEY_GAMEOPTION_DEACTIVATE_HEMISPHERE_RESTRICTIONS': [('DE', 'Hemispheren', 'Hemisphären')],
	'TXT_KEY_GAMEOPTION_UNREST_TURNS_DEPEND_ON_CITY_SIZE_HELP': [('DE', 'erobertert', 'eroberte'), ('DE', 'läger', 'länger')],
	'TXT_KEY_FATHER_BENJAMIN_KISSAM_STRATEGY': [('DE', '1 bis 4 Recht mehr', '1 bis 4 Justiz mehr')],
	'TXT_KEY_FATHER_ETHAN_ALLEN_STRATEGY': [_GUN],
	'TXT_KEY_FATHER_DOM_PEDRO_I_STRATEGY': [('DE', 'berittenen und Schießpulver-Einheiten', 'berittenen Einheiten und Einheiten mit Schusswaffen')],
	'TXT_KEY_FATHER_PAUL_CHOMEDEY_DE_MAISONNEUVE_STRATEGY': [_GUN, _GUN],
	'TXT_KEY_BONUS_LLAMA_PEDIA': [('DE', 'Llamas[COLOR_REVERT]', 'Lamas[COLOR_REVERT]')],
	'TXT_KEY_BONUS_SHRIMP_PEDIA': [('DE', 'Shrimps[COLOR_REVERT]', 'Garnelen[COLOR_REVERT]')],
	'TXT_KEY_BONUS_IGUANA_PEDIA': [('DE', 'Iguana[COLOR_REVERT]', 'Leguane[COLOR_REVERT]')],
})
# one word per thing in the casual texts (NAMEN.md): Eisenwaren (YIELD_TOOLS), Schusswaffen / guns (YIELD_MUSKETS),
# Kolonie instead of Stadt; whole words only (Hauptstadt, Waldstadt, Werkzeugschmied stay)
TERMS = [('DE', r'\bWerkzeuge?\b', 'Eisenwaren'), ('DE', r'\bMusketen\b', 'Schusswaffen'), ('DE', r'\bStädte\b', 'Kolonien'),
	('DE', r'\bStadt\b', 'Kolonie'), ('DE', r'\bStadtpläne\b', 'Koloniepläne'), ('DE', r'\bStadtrollen\b', 'Kolonierollen'),
	('DE', r'\b(?:Stadtbildschirm|Koloniebildschirm)\b', 'Kolonie-Bildschirm'), ('EN', r'\bmuskets\b', 'guns'), ('EN', r'\bMuskets\b', 'Guns')]
def terms_for(tag):
	return tag.startswith('TXT_KEY_CASUAL_') or tag in ('TXT_KEY_CONCEPT_CASUAL_BTP_PEDIA', 'TXT_KEY_HINT_28')


LANGS = {'EN': 'English', 'DE': 'German'}
SEC_RE = re.compile(r'(\[BOLD\](?:Strategy|Strategie) ?:\[\\BOLD\](?:\[NEWLINE\]|\[PARAGRAPH:1\])?)(.*?)'
	r'(?=(?:\[NEWLINE\]|\[PARAGRAPH:\d\])*\[BOLD\](?:Background|Hintergrund) ?:|$)', re.S)
notes = []

def get_lang(block, lang):
	m = re.search(r'<%s>(.*?)</%s>' % (lang, lang), block, re.S)
	if not m:
		return None
	t = re.search(r'<Text>(.*?)</Text>', m.group(1), re.S)
	return t.group(1) if t else m.group(1)

def set_lang(block, lang, value):
	m = re.search(r'<%s>(.*?)</%s>' % (lang, lang), block, re.S)
	if not m:
		# no element for this language yet: add it after <English> (or after <Tag>), same indentation
		a = re.search(r'([ \t]*)<English>.*?</English>(\r?\n)', block, re.S) or re.search(r'([ \t]*)<Tag>\w+</Tag>(\r?\n)', block)
		ins = '%s<%s>%s</%s>%s' % (a.group(1), lang, value, lang, a.group(2))
		return block[:a.end()] + ins + block[a.end():], True
	inner = m.group(1)
	t = re.search(r'<Text>(.*?)</Text>', inner, re.S)
	if t:
		if t.group(1) == value:
			return block, False
		new_inner = inner[:t.start(1)] + value + inner[t.end(1):]
	else:
		if inner == value:
			return block, False
		new_inner = value
	return block[:m.start(1)] + new_inner + block[m.end(1):], True

def section(tag, lang, text, value):
	m = SEC_RE.search(text or '')
	if not m:
		notes.append('%s %s: no strategy section' % (tag, lang))
		return text
	return text[:m.start(2)] + value + text[m.end(2):]

def subst(tag, lang, text, old, new):
	if text is None:
		notes.append('%s %s: no text' % (tag, lang))
		return text
	if old in text and not (old in new and new in text):
		return text.replace(old, new, 1)
	if not new or new in text:
		return text	# done before
	notes.append('%s %s: passage not found: %s' % (tag, lang, old[:60]))
	return text

def apply(tag, b):
	n = 0
	old_en = get_lang(b, 'English')
	for lang, i in (('English', 0), ('German', 1)):
		v = None
		if tag in FIX and FIX[tag][i] is not None:
			v = FIX[tag][i]
		cur = get_lang(b, lang) if v is None else v
		if tag in SECTION and SECTION[tag][i] is not None:
			v = section(tag, lang, cur, SECTION[tag][i])
		for l, old, new in SUB.get(tag, ()):
			if LANGS[l] == lang:
				v = subst(tag, lang, v if v is not None else cur, old, new)
		if terms_for(tag):
			t = v if v is not None else cur
			if t is not None:
				for l, pat, new in TERMS:
					if LANGS[l] == lang:
						t = re.sub(pat, new, t)
				if t != cur or v is not None:
					v = t
		if v is not None:
			b, c = set_lang(b, lang, v)
			n += c
	# languages without a translation carry the English text: they follow a changed English
	new_en = get_lang(b, 'English')
	if old_en is not None and new_en != old_en:
		for lang in ('French', 'Italian', 'Spanish'):
			if get_lang(b, lang) == old_en:
				b, c = set_lang(b, lang, new_en)
				n += c
	return b, n

WANTED = set(FIX) | set(SECTION) | set(SUB)
found, changed = set(), 0
paths = sorted(glob.glob(os.path.join(text_dir, '*.xml')))
for path in paths:
	raw = open(path, 'rb').read()
	s = raw.decode('utf-8')
	out, pos, dirty = [], 0, False
	for m in re.finditer(r'<TEXT>.*?</TEXT>', s, re.S):
		tag = re.search(r'<Tag>(\w+)</Tag>', m.group(0))
		if not tag:
			continue
		found.add(tag.group(1))
		if tag.group(1) not in WANTED and not terms_for(tag.group(1)):
			continue
		b, c = apply(tag.group(1), m.group(0))
		changed += c
		dirty |= c > 0
		out.append(s[pos:m.start()]); out.append(b); pos = m.end()
	if dirty:
		out.append(s[pos:])
		open(path, 'wb').write(''.join(out).encode('utf-8'))

# new texts (keys no file has yet)
added = 0
rel = os.path.join(text_dir, 'CIV4GameText_Colonization_utf8.xml')
s = open(rel, 'rb').read().decode('utf-8')
nl = '\r\n' if '\r\n' in s else '\n'
add = ''
for tag, (en, de) in sorted(ADD.items()):
	if tag in found:
		continue
	add += ('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t\t<French>%s</French>\n\t\t<German>%s</German>\n'
		'\t\t<Italian>%s</Italian>\n\t\t<Spanish>%s</Spanish>\n\t</TEXT>\n' % (tag, en, en, de, en, en)).replace('\n', nl)
	added += 1
	found.add(tag)
if add:
	m = re.search(r'<Civ4GameText[^>]*>\r?\n', s)
	s = s[:m.end()] + add + s[m.end():]
	open(rel, 'wb').write(s.encode('utf-8'))

missing = WANTED - found
for n in notes:
	print('  ' + n)
print('names: %d texts changed, %d added, %d tags, missing: %s' % (changed, added, len(WANTED | set(ADD)), ' '.join(sorted(missing)) or '-'))
sys.exit(1 if missing or notes else 0)
