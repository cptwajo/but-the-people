## Colonization Casual: situation panel ("Lagebild") on the main map.
##
## Display only: it reads the game state and never changes it, so it is safe in
## multiplayer. Fold state and dismissed notes live only in this computer's memory.

from CvPythonExtensions import *
import CvUtil

gc = CyGlobalContext()
localText = CyTranslator()

# widget data1 values (CvMainInterface routes clicks and help for these)
DASH_TOGGLE = 31000
DASH_CLEAR = 31001
DASH_DISMISS = 31002
DASH_ITEM = 31003
DASH_KPI = 31004
DASH_GUIDE = 31005
DASH_GUIDE_HIDE = 31006
DASH_ROUTE = 31007
DASH_BUILD = 31008
DASH_BG = 31009
DASH_KPI_TOGGLE = 31010
DASH_GUIDE_SHOW = 31011		# "show me" of the next step
DASH_CHECK_TOGGLE = 31012	# fold the checklist of the first turns

ROUTE_SKIP_YIELDS = (YieldTypes.YIELD_FOOD, YieldTypes.YIELD_HORSES, YieldTypes.YIELD_LUMBER, YieldTypes.YIELD_STONE)
ROUTE_KEEP = 20		# maintain level the supplier keeps when it had none, so its own workshops keep running

# build suggestion: first of these the colony can build (order of the Casual roadmap)
# 0.26: hammers, tools, borders (culture), then the rest - the same order as the automatic production in the DLL
SUGGEST_BUILDINGS = ["BUILDING_WAREHOUSE", "BUILDING_DOCK", "BUILDING_TOWNHALL", "BUILDING_LUMBER_MILL", "BUILDING_BLACKSMITH_HOUSE",
	"BUILDING_MARKET", "BUILDING_STOCKADE", "BUILDING_PRINTING_PRESS", "BUILDING_SCHOOLHOUSE", "BUILDING_CITYHALL", "BUILDING_CHURCH",
	"BUILDING_WAREHOUSE_EXPANSION", "BUILDING_BLACKSMITH_SHOP", "BUILDING_NEWSPAPER"]

SEV_CRITICAL = 0
SEV_WARNING = 1
SEV_INFO = 2

SEV_COLOR = ["<color=255,90,90>", "<color=255,170,40>", "<color=120,190,255>"]
SEV_MARK = ["!!", "!", "i"]
SEV_KEY = ["TXT_KEY_CASUAL_DASH_CRITICAL", "TXT_KEY_CASUAL_DASH_WARNING", "TXT_KEY_CASUAL_DASH_INFO"]

PREFIX = "CasualDash"

g_bExpanded = True
g_bKpiExpanded = False	# comparison and independence fold away; then the panel is narrow and shows only notes
g_iBackground = 0	# index into BACKGROUNDS; solid by default (0.14: glass was hard to read on the map)
BACKGROUNDS = [PanelStyles.PANEL_STYLE_MAIN, PanelStyles.PANEL_STYLE_HUD_HELP, PanelStyles.PANEL_STYLE_EMPTY]	# solid, see-through, none
BACKGROUND_KEYS = ["TXT_KEY_CASUAL_DASH_BG_SOLID", "TXT_KEY_CASUAL_DASH_BG_GLASS", "TXT_KEY_CASUAL_DASH_BG_NONE"]
g_dismissed = {}	# note key -> 1
g_items = []		# shown notes: (severity, key, text, recommendation key, city id)
g_widgets = []		# names created by the last draw
g_counts = [0, 0, 0]
g_bGuideHidden = False
g_routes = {}		# note key -> (supplying city id, capital id, [yields]) for the "set up" button
g_builds = {}		# note key -> (city id, building) for the "build" button

# guided start (checklist of the first turns), in order; guideState() reads each tick from the game state.
# Texts: TXT_KEY_CASUAL_LAGE_<step> (checklist line), _DO (next step, says where to click), _WHY (one sentence)
GUIDE_STEPS = ["FOUND", "FOODWOOD", "CARPENTER", "SCOUT", "BUY", "BASE", "TRAIN", "SELL", "SECOND", "PIONEER", "CONFIRM", "WAGON"]
GUIDE_TURNS = 20	# the checklist starts unfolded during these turns
# 0.14: the plot help (bottom left) grows upward from about 68 % of the screen height; the panel ends above
# DASH_BOTTOM_PCT so a normal plot tooltip does not cover it. The lowest sections give way first
# (decisions, plan cards, notes), then the checklist folds (only while the player has not folded it himself).
DASH_BOTTOM_PCT = 55
# 0.16: while the player has fewer than 2 colonies or fewer than GUIDE_BEGINNER_TICKS ticks, the panel may reach
# DASH_BOTTOM_PCT_START and the checklist never folds by itself (plan cards, decisions and notes give way instead)
# 0.17: 60 instead of 70 - at 70 the plot help over a planned site (it grows upward from about 68 %) covered the panel
# 0.18: 52 - at 2560x1440 the first turns still ended at 845 px (59 %: 4 step lines, 2 "Warum" lines, 12 checklist
# lines, 2 notes) and the plot help with the plan tooltip reached into it. When the room is short the "Warum" lines
# go first (the step's tooltip keeps them), then the ticked checklist entries; the checklist itself stays open
DASH_BOTTOM_PCT_START = 52
GUIDE_BEGINNER_TICKS = 6
# 0.26: hammers, then tools: one colony has a lumber mill and a smithy (or a higher tier)
GUIDE_MILLS = ["BUILDING_LUMBER_MILL", "BUILDING_WHEELWRIGHTS_WORKSHOP", "BUILDING_GREAT_WHEELWRIGHTS_WORKSHOP"]
GUIDE_SMITHIES = ["BUILDING_BLACKSMITH_HOUSE", "BUILDING_BLACKSMITH_SHOP", "BUILDING_IRONWORKS", "BUILDING_TOOL_FACTORY", "BUILDING_GREAT_TOOL_FACTORY"]
# 0.26: the first two experts to buy, both
GUIDE_FIRST_EXPERTS = ["UNITCLASS_CARPENTER", "UNITCLASS_LUMBERJACK"]
GUIDE_WAGONS = ["UNITCLASS_OXCART", "UNITCLASS_WAGON_TRAIN", "UNITCLASS_TREK"]
g_iCheckExpanded = -1	# -1: unfolded during the first GUIDE_TURNS turns, then folded; 0/1: the player's choice
g_bCheckShown = True	# the checklist was drawn open last time (it also folds when there is no room)
g_szGuideNext = None	# step shown as "next step" by the last draw
g_guideMemory = {}	# (player, start plot, civilization) -> {"turn", "done": step -> 1, "base": unit class -> count at the start or None}
g_guideText = {}	# (step, "" / "_DO" / "_WHY") -> text key that replaces the usual one in this draw
g_guideArgs = {}	# 0.18: (step, part) -> arguments of that text key


def text(szKey, args=()):
	return localText.getText(szKey, args)


def noteParts(szLine, rec):
	"""(full line, recommendation) of a note. rec is a text key, or (0.18) a pair (full sentence, recommendation text)
	for notes whose panel line is a short form with the number first."""
	if type(rec) == type(()):
		return rec
	return (szLine, text(rec, ()))


def collectItems(iPlayer):
	player = gc.getPlayer(iPlayer)
	team = gc.getTeam(player.getTeam())
	items = []

	if team.canDoRevolution() and not player.isInRevolution():
		items.append((SEV_INFO, "revolution", text("TXT_KEY_CASUAL_HINT_REVOLUTION", ()), "TXT_KEY_CASUAL_HINT_REVOLUTION_REC", -1))

	# game start: difficulty or speed is not the casual one (shown during the first turns, can be dismissed)
	if gc.getGame().getElapsedGameTurns() <= NOT_CASUAL_TURNS:
		szNotCasual = notCasualText(player)
		if len(szNotCasual) > 0:
			items.append((SEV_INFO, "notcasual", szNotCasual, "TXT_KEY_CASUAL_HINT_NOT_CASUAL_REC", -1))
		options = notCasualOptions()
		if len(options) > 0:
			# 0.18: "Optionen prüfen (n)" - the names were cut after a few letters; the list is in the tooltip
			szList = text("TXT_KEY_CASUAL_HINT_OPTIONS_LIST", (u", ".join(options),))
			items.append((SEV_INFO, "notcasualopt", text("TXT_KEY_CASUAL_HINT_OPTIONS", (len(options),)), (szList, text("TXT_KEY_CASUAL_HINT_OPTIONS_REC", ())), -1))

	iDocks = waitingOnDocks(player)
	if iDocks > 0:
		items.append((SEV_WARNING, "docks", text("TXT_KEY_CASUAL_HINT_DOCKS", (iDocks,)), "TXT_KEY_CASUAL_HINT_DOCKS_REC", -1))

	# units waiting for orders (one per group)
	iIdle = 0
	(unit, iter) = player.firstUnit()
	while unit:
		if not unit.isNone():
			group = unit.getGroup()
			if not group.isNone() and group.getHeadUnit().getID() == unit.getID() and group.readyToSelect(False):
				iIdle += 1
		(unit, iter) = player.nextUnit(iter)
	if iIdle > 0:
		items.append((SEV_INFO, "idle", text("TXT_KEY_CASUAL_HINT_IDLE", (iIdle,)), "TXT_KEY_CASUAL_HINT_IDLE_REC", -1))

	g_routes.clear()
	g_builds.clear()
	capital = player.getCapitalCity()
	if capital is not None and capital.isNone():
		capital = None

	iBells = 0
	# 0.20: enslaved citizens of all colonies - one low-priority line per player, the number first
	szSlaveClassA = "UNITCLASS_AFRICAN_SLAVE"
	slaveClasses = (gc.getInfoTypeForString(szSlaveClassA),)
	iSlaves = 0
	(city, iter) = player.firstCity(False)
	while city:
		if not city.isNone():
			iCity = city.getID()
			szName = city.getName()
			sKey = str(iCity) + ":"
			for iUnit in range(city.getPopulation()):
				unit = city.getPopulationUnitByIndex(iUnit)
				if unit and not unit.isNone() and gc.getUnitInfo(unit.getUnitType()).getUnitClassType() in slaveClasses:
					iSlaves += 1
			netList = list(city.calculateNetYieldList())

			# surplus of a colony that is not yet sent to the capital (template "supply the capital")
			if capital is not None and iCity != capital.getID():
				surplus = []
				for iYield in range(YieldTypes.NUM_YIELD_TYPES):
					# food and horses feed growth, lumber and stone feed the colony's own building
					if iYield in ROUTE_SKIP_YIELDS:
						continue
					if not gc.getYieldInfo(iYield).isCargo() or city.isExport(iYield):
						continue
					# the capital sells this good itself: importing it would make a loop
					if shippedOn(player, capital, iYield):
						continue
					if netList[iYield] > 0:
						surplus.append((netList[iYield], iYield))
				surplus.sort()
				surplus.reverse()
				surplus = [iYield for (iNet, iYield) in surplus[:3]]
				if len(surplus) > 0:
					szGoods = u", ".join([gc.getYieldInfo(iYield).getDescription() for iYield in surplus])
					items.append((SEV_INFO, sKey + "route", text("TXT_KEY_CASUAL_HINT_ROUTE", (szName, szGoods, capital.getName())), "TXT_KEY_CASUAL_HINT_ROUTE_REC", iCity))
					g_routes[sKey + "route"] = (iCity, capital.getID(), surplus)

			# food
			iFoodDiff = city.foodDifference()
			iFood = city.getFood()
			if iFoodDiff < 0:
				iTurns = iFood / (-iFoodDiff)
				if iTurns <= 2:
					items.append((SEV_CRITICAL, sKey + "hunger", text("TXT_KEY_CASUAL_HINT_HUNGER", (szName, iTurns)), "TXT_KEY_CASUAL_HINT_HUNGER_REC", iCity))
			elif iFoodDiff > 0 and iFood + iFoodDiff >= city.growthThreshold():
				items.append((SEV_INFO, sKey + "growth", text("TXT_KEY_CASUAL_HINT_GROWTH", (szName,)), "TXT_KEY_CASUAL_HINT_GROWTH_REC", iCity))

			# unrest: the colony stands still (smoke and fire on the map) - say why and what helps
			iHappy = city.getCityHappiness()
			iUnhappy = city.getCityUnHappiness()
			if city.isOccupation():
				items.append((SEV_CRITICAL, sKey + "unrest", text("TXT_KEY_CASUAL_HINT_UNREST", (szName, city.getOccupationTimer(), iUnhappy, iHappy)), "TXT_KEY_CASUAL_HINT_UNREST_REC", iCity))
			elif city.getPopulation() >= 8 and iUnhappy - iHappy >= 5:
				items.append((SEV_WARNING, sKey + "unhappy", text("TXT_KEY_CASUAL_HINT_UNHAPPY", (szName, iUnhappy, iHappy)), "TXT_KEY_CASUAL_HINT_UNREST_REC", iCity))

			# storage and inputs
			iCapacity = city.getMaxYieldCapacity()
			netYields = list(city.calculateNetYieldList())
			for iYield in range(YieldTypes.NUM_YIELD_TYPES):
				info = gc.getYieldInfo(iYield)
				if not info.isCargo():
					continue
				iStored = city.getYieldStored(iYield)
				iNet = netYields[iYield]
				szYield = info.getDescription()
				if not info.isIgnoredForStorageCapacity():
					if iStored > iCapacity:
						items.append((SEV_CRITICAL, sKey + "over" + str(iYield), text("TXT_KEY_CASUAL_HINT_OVERFLOW", (szName, szYield)), "TXT_KEY_CASUAL_HINT_STORAGE_REC", iCity))
						continue
					if iNet > 0 and iStored + 3 * iNet > iCapacity:
						iTurns = (iCapacity - iStored) / iNet + 1
						items.append((SEV_WARNING, sKey + "full" + str(iYield), text("TXT_KEY_CASUAL_HINT_STORAGE_SOON", (szName, szYield, iTurns)), "TXT_KEY_CASUAL_HINT_STORAGE_REC", iCity))
						continue
				if iNet < 0 and iStored > 0 and iStored + 2 * iNet < 0:
					iTurns = iStored / (-iNet)
					items.append((SEV_WARNING, sKey + "low" + str(iYield), text("TXT_KEY_CASUAL_HINT_INPUT_LOW", (szName, szYield, iTurns)), "TXT_KEY_CASUAL_HINT_INPUT_REC", iCity))

			# 0.15: the custom house sells what spoils by itself (ships never sail alone) - for the port, once it has
			# the first warehouse expansion and goods spoil there
			if capital is not None and iCity == capital.getID() and city.getTotalYieldStored() > iCapacity:
				szCustomType = "BUILDING_CUSTOM_HOUSE"
				iCustom = gc.getInfoTypeForString(szCustomType)
				szExpansionType = "BUILDING_WAREHOUSE_EXPANSION"
				iExpansion = gc.getInfoTypeForString(szExpansionType)
				if iCustom >= 0 and iExpansion >= 0 and city.isHasBuilding(iExpansion) and not city.isHasBuilding(iCustom):
					if city.getProductionBuilding() != iCustom and city.canConstruct(iCustom, False, False, False):
						items.append((SEV_INFO, sKey + "custom", text("TXT_KEY_CASUAL_HINT_CUSTOM_HOUSE", (szName,)), "TXT_KEY_CASUAL_HINT_CUSTOM_HOUSE_REC", iCity))

			# stored weapons make the royal army grow - not with the smaller royal army (0.14): then they are the defence stock
			if not player.isInRevolution():
				szArmsRec = "TXT_KEY_CASUAL_HINT_ARMS_REC"
				if reducedRef():
					szArmsRec = "TXT_KEY_CASUAL_HINT_ARMS_REC_KEEP"
				for (iYield, iLimit) in ((YieldTypes.YIELD_MUSKETS, 50), (YieldTypes.YIELD_HORSES, 100)):
					iStored = city.getYieldStored(iYield)
					if iStored >= iLimit:
						items.append((SEV_INFO, sKey + "arms" + str(iYield), text("TXT_KEY_CASUAL_HINT_ARMS", (szName, iStored, gc.getYieldInfo(iYield).getDescription())), szArmsRec, iCity))

			# enemies within two plots
			if enemyNear(city, iPlayer, 2):
				items.append((SEV_CRITICAL, sKey + "enemy", text("TXT_KEY_CASUAL_HINT_ENEMY", (szName,)), "TXT_KEY_CASUAL_HINT_ENEMY_REC", iCity))

			# 0.24: people who stand idle: no input in the store, or the silver of the field is exhausted
			for (szKey, szLine, szRec) in idleWorkers(city):
				items.append((SEV_INFO, sKey + szKey, szLine, szRec, iCity))

			# advisor: an expert doing another job (experts produce clearly more in their own trade)
			expertNote = misplacedExpert(city)
			if expertNote is not None:
				items.append((SEV_INFO, sKey + "expert", text("TXT_KEY_CASUAL_HINT_EXPERT", (szName, expertNote[0], expertNote[1])), "TXT_KEY_CASUAL_HINT_EXPERT_REC", iCity))

			# advisor: the current order lacks materials (tools and the like)
			szMissing = missingMaterials(city)
			if szMissing:
				iSev = SEV_INFO
				if city.getProductionTurnsLeft() <= 2:
					iSev = SEV_WARNING
				items.append((iSev, sKey + "material", text("TXT_KEY_CASUAL_HINT_MATERIAL", (szName, city.getProductionName(), szMissing)), "TXT_KEY_CASUAL_HINT_MATERIAL_REC", iCity))

			# advisor: the AI never leaves a colony without a soldier
			if gc.getGame().getElapsedGameTurns() >= speedTurns(ADVICE_DEFENCE_TURN) and not hasDefender(city, iPlayer):
				items.append((SEV_INFO, sKey + "defence", text("TXT_KEY_CASUAL_HINT_DEFENCE", (szName,)), "TXT_KEY_CASUAL_HINT_DEFENCE_REC", iCity))
			iBells += netList[YieldTypes.YIELD_BELLS]

			# production, with a build suggestion when the queue runs empty
			iSuggest = -1
			if (not city.isProduction() or city.getProductionTurnsLeft() <= 1) and city.getOrderQueueLength() <= 1:
				iSuggest = suggestBuilding(city)
			if not city.isProduction():
				if iSuggest >= 0:
					items.append((SEV_WARNING, sKey + "noprod", text("TXT_KEY_CASUAL_HINT_SUGGEST", (szName, gc.getBuildingInfo(iSuggest).getDescription())), "TXT_KEY_CASUAL_HINT_SUGGEST_REC", iCity))
					g_builds[sKey + "noprod"] = (iCity, iSuggest)
				else:
					items.append((SEV_WARNING, sKey + "noprod", text("TXT_KEY_CASUAL_HINT_NO_PRODUCTION", (szName,)), "TXT_KEY_CASUAL_HINT_NO_PRODUCTION_REC", iCity))
			elif city.getProductionTurnsLeft() == 1:
				if iSuggest >= 0:
					items.append((SEV_INFO, sKey + "built", text("TXT_KEY_CASUAL_HINT_BUILT_SUGGEST", (szName, city.getProductionName(), gc.getBuildingInfo(iSuggest).getDescription())), "TXT_KEY_CASUAL_HINT_SUGGEST_REC", iCity))
					g_builds[sKey + "built"] = (iCity, iSuggest)
				else:
					items.append((SEV_INFO, sKey + "built", text("TXT_KEY_CASUAL_HINT_BUILT", (szName, city.getProductionName())), "TXT_KEY_CASUAL_HINT_BUILT_REC", iCity))
		(city, iter) = player.nextCity(iter, False)

	if iSlaves > 0:
		items.append((SEV_INFO, "slaves", text("TXT_KEY_CASUAL_HINT_SLAVES", (iSlaves,)), (text("TXT_KEY_CASUAL_HINT_SLAVES", (iSlaves,)), text("TXT_KEY_CASUAL_HINT_SLAVES_REC", ())), -1))

	# advisor: no liberty bells at all (founding fathers and the production bonus at 50 % rebels need them)
	if player.getNumCities() > 0 and iBells <= 0 and not player.isInRevolution() and gc.getGame().getElapsedGameTurns() >= speedTurns(ADVICE_BELLS_TURN):
		items.append((SEV_INFO, "bells", text("TXT_KEY_CASUAL_HINT_BELLS", ()), "TXT_KEY_CASUAL_HINT_BELLS_REC", -1))

	# 0.17: mid and late game - rebels stuck below 50 %, boycotted goods, slow growth, no ship to Europe
	collectLateHints(player, team, items)

	# advisor: a native village nearby teaches a profession for free (only while a free colonist could go there)
	teacher = None
	if hasFreeColonistOnMap(player):
		teacher = nearestTeacher(player)
	if teacher is not None:
		items.append((SEV_INFO, "teach", text("TXT_KEY_CASUAL_HINT_TEACH", teacher), "TXT_KEY_CASUAL_HINT_TEACH_REC", -1))

	return items


ADVICE_DEFENCE_TURN = 25	# early colonies are rarely attacked; afterwards natives and rivals look for empty colonies
ADVICE_REBELS_FROM = 30		# 0.17: team rebels from which the "more bells" hint is shown (up to the 50 % to declare)
ADVICE_REBELS_TO = 50
ADVICE_STATESMAN = "UNITCLASS_STATESMAN"	# the expert sold in Europe for bells
ADVICE_BOYCOTT_FACTOR = 6	# price of lifting a boycott, as CvEuropeScreen.getBoycottPrice
ADVICE_GROWTH_TURN = 30		# 0.17: from this turn on ...
ADVICE_GROWTH_TURNS = 25	# ... a note when no colony grows within this many turns
ADVICE_BELLS_TURN = 15
ADVICE_TEACH_RANGE = 10
def speedTurns(iTurns):
	"""0.41: a number of turns meant for Casual M, adapted to the other speeds (train percent 50 on Casual M)."""
	kSpeed = gc.getGameSpeedInfo(gc.getGame().getGameSpeedType())
	if not kSpeed.getType().startswith(CASUAL_SPEED_PREFIX):
		return iTurns
	return max(1, (iTurns * kSpeed.getTrainPercent() + 25) / 50)


NOT_CASUAL_TURNS = 5		# the "not Casual difficulty/speed" note is shown during these first turns
CASUAL_HANDICAP = "HANDICAP_CASUAL"
CASUAL_SPEED_PREFIX = "GAMESPEED_CASUAL"	# GAMESPEED_CASUAL, _SHORT, _LONG


def notCasualText(player):
	"""The note when the player's difficulty or the game speed is not a casual one (start gold, free experts and
	the king's army differ); "" otherwise or when anything is unknown. Compared by the type names of the infos."""
	try:
		iHandicap = player.getHandicapType()
		iSpeed = gc.getGame().getGameSpeedType()
		if iHandicap < 0 or iSpeed < 0:
			return u""
		kHandicap = gc.getHandicapInfo(iHandicap)
		kSpeed = gc.getGameSpeedInfo(iSpeed)
		if kHandicap.getType() == CASUAL_HANDICAP and kSpeed.getType().startswith(CASUAL_SPEED_PREFIX):
			return u""
		return text("TXT_KEY_CASUAL_HINT_NOT_CASUAL", (kHandicap.getDescription(), kSpeed.getDescription()))
	except:
		return u""


# 0.17: game options of the casual setup sheet (docs/casual/MEHRSPIELER.md) and their wanted state
CASUAL_GAME_OPTIONS = [("GAMEOPTION_FAIR_START", True), ("GAMEOPTION_REVEAL_MAP", True), ("GAMEOPTION_NATIVES_INLAND", True),
	("GAMEOPTION_REDUCED_REF", True), ("GAMEOPTION_NO_WILD_LAND_ANIMALS", True), ("GAMEOPTION_NO_WILD_SEA_ANIMALS", True),
	("GAMEOPTION_NO_EVENTS", False), ("GAMEOPTION_CROWN_ORDERS", True), ("GAMEOPTION_MARKET_CYCLES", True),
	("GAMEOPTION_SILVER_RUSH", True), ("GAMEOPTION_MILESTONES", True)]


def collectLateHints(player, team, items):
	"""0.17: hints of the mid and late game (read only; each can be dismissed like the others)."""
	if player.getNumCities() <= 0 or player.isInRevolution():
		return
	iParent = player.getParent()
	if iParent == PlayerTypes.NO_PLAYER:
		return
	europe = gc.getPlayer(iParent)
	civ = gc.getCivilizationInfo(player.getCivilizationType())

	# rebels between 30 and 49 %: what raises them, with today's price of an expert statesman in Europe
	iRebels = team.getRebelPercent()
	if iRebels >= ADVICE_REBELS_FROM and iRebels < ADVICE_REBELS_TO:
		iPrice = -1
		szUnit = u""
		iClass = gc.getInfoTypeForString(ADVICE_STATESMAN)
		if iClass >= 0:
			iUnit = civ.getCivilizationUnits(iClass)
			if iUnit >= 0:
				szUnit = gc.getUnitInfo(iUnit).getDescription()
				if player.canTradeWithEurope():
					iPrice = player.getEuropeUnitBuyPrice(iUnit)
		szShort = text("TXT_KEY_CASUAL_HINT_REBELS_NOPRICE", (iRebels,))
		szLine = szShort
		if iPrice > 0:
			# 0.18: the price first, the compact panel cuts the line after about 23 letters
			szShort = text("TXT_KEY_CASUAL_HINT_REBELS_SHORT", (iRebels, szUnit, iPrice))
			szLine = text("TXT_KEY_CASUAL_HINT_REBELS", (iRebels, szUnit, iPrice))
		items.append((SEV_INFO, "rebels", szShort, (szLine, text("TXT_KEY_CASUAL_HINT_REBELS_REC", ())), -1))

	# boycotted goods: the Lagebild leaves them out of every Europe value, so say it once per good
	if player.canTradeWithEurope():
		iStorage = gc.getGameSpeedInfo(gc.getGame().getGameSpeedType()).getStoragePercent()
		for iYield in range(YieldTypes.NUM_YIELD_TYPES):
			if not gc.getYieldInfo(iYield).isCargo() or europe.getYieldBuyPrice(iYield) <= 0:
				continue
			if player.isYieldEuropeTradable(iYield):
				continue
			iLift = ADVICE_BOYCOTT_FACTOR * iStorage * player.getYieldSellPrice(iYield)
			iLift += iLift * player.getTaxRate() / 100
			args = (gc.getYieldInfo(iYield).getDescription(), iLift)
			items.append((SEV_INFO, "boycott" + str(iYield), text("TXT_KEY_CASUAL_HINT_BOYCOTT_SHORT", args), (text("TXT_KEY_CASUAL_HINT_BOYCOTT", args), text("TXT_KEY_CASUAL_HINT_BOYCOTT_REC", ())), -1))

	# growth: the food box depends on the speed (iGrowthPercent: on Casual S 70 and on Casual L 150 percent of Casual M)
	# and on health and happiness (CvCity::growthThreshold); the recommendation names the smallest box of the colonies
	if gc.getGame().getElapsedGameTurns() >= speedTurns(ADVICE_GROWTH_TURN):
		iLimit = speedTurns(ADVICE_GROWTH_TURNS)
		iSoonest = -1
		iBox = -1
		(city, iter) = player.firstCity(False)
		while city:
			if not city.isNone():
				if iBox < 0 or city.growthThreshold() < iBox:
					iBox = city.growthThreshold()
				iDiff = city.foodDifference()
				if iDiff > 0:
					iTurns = max(0, city.growthThreshold() - city.getFood()) / iDiff + 1
					if iSoonest < 0 or iTurns < iSoonest:
						iSoonest = iTurns
			(city, iter) = player.nextCity(iter, False)
		if (iSoonest < 0 or iSoonest > iLimit) and iBox > 0:
			szRec = text("TXT_KEY_CASUAL_HINT_SLOW_GROWTH_REC", (iBox, (iBox + 1) / 2))
			items.append((SEV_INFO, "slowgrowth", text("TXT_KEY_CASUAL_HINT_SLOW_GROWTH_SHORT", (iLimit,)), (text("TXT_KEY_CASUAL_HINT_SLOW_GROWTH", (iLimit,)), szRec), -1))

	# no ship that can sail to Europe and not enough gold for the cheapest one
	if player.canTradeWithEurope() and not hasOceanShip(player):
		iCheapest = -1
		for iUnit in range(gc.getNumUnitInfos()):
			info = gc.getUnitInfo(iUnit)
			if info.getDomainType() != DomainTypes.DOMAIN_SEA or info.getCargoSpace() <= 0 or info.getEuropeCost() <= 0:
				continue
			iPrice = player.getEuropeUnitBuyPrice(iUnit)
			if iPrice > 0 and (iCheapest < 0 or iPrice < iCheapest):
				iCheapest = iPrice
		if iCheapest > 0 and player.getGold() < iCheapest:
			args = (player.getGold(), iCheapest)
			items.append((SEV_WARNING, "noship", text("TXT_KEY_CASUAL_HINT_NO_SHIP_SHORT", args), (text("TXT_KEY_CASUAL_HINT_NO_SHIP", args), text("TXT_KEY_CASUAL_HINT_NO_SHIP_REC", ())), -1))


def hasOceanShip(player):
	"""True when the player has a ship that can carry goods to Europe (also one in Europe or under way)."""
	oceans = typeList(["TERRAIN_OCEAN"])
	(unit, iter) = player.firstUnit()
	while unit:
		if not unit.isNone() and unit.getDomainType() == DomainTypes.DOMAIN_SEA and unit.cargoSpace() > 0:
			info = gc.getUnitInfo(unit.getUnitType())
			bOcean = not info.isGatherBoat()
			for iTerrain in oceans:
				if info.getTerrainImpassable(iTerrain):
					bOcean = False
			if bOcean:
				return True
		(unit, iter) = player.nextUnit(iter)
	return False


# 0.17: victory conditions of the casual setup sheet: the time victory ends the game at the turn limit,
# domination ends it early; only independence is wanted
# 0.18: industrialisation too (selectable in the setup screen); VICTORY_SCORE is permanent and needs a target score
CASUAL_VICTORIES = [("VICTORY_TIME", False), ("VICTORY_DOMINATION", False), ("VICTORY_PRODUCTION", False), ("VICTORY_REVOLUTION", True)]


def notCasualOptions():
	"""Names of the game options and victories that differ from the casual setup sheet (read only); [] when unknown."""
	names = []
	try:
		game = gc.getGame()
		for (szType, bWanted) in CASUAL_GAME_OPTIONS:
			iOption = gc.getInfoTypeForString(szType)
			if iOption < 0:
				continue
			if bool(game.isOption(iOption)) != bWanted:
				names.append(gc.getGameOptionInfo(iOption).getDescription())
		for (szType, bWanted) in CASUAL_VICTORIES:
			iVictory = gc.getInfoTypeForString(szType)
			if iVictory < 0:
				continue
			if bool(game.isVictoryValid(iVictory)) != bWanted:
				names.append(gc.getVictoryInfo(iVictory).getDescription())
	except:
		return []
	return names


def reducedRef():
	"""True when the game option "smaller royal expeditionary force" is on (False when unknown)."""
	try:
		return gc.getGame().isOption(GameOptionTypes.GAMEOPTION_REDUCED_REF)
	except:
		return False
g_expertProfessions = None	# expert unit class -> professions it is expert for


def expertProfessions():
	global g_expertProfessions
	if g_expertProfessions is None:
		g_expertProfessions = {}
		iColonist = UnitClassTypes.UNITCLASS_COLONIST
		for iProfession in range(gc.getNumProfessionInfos()):
			info = gc.getProfessionInfo(iProfession)
			iExpert = info.LbD_getExpert()
			if not info.isCitizen() or iExpert < 0 or iExpert == iColonist:
				continue
			if not g_expertProfessions.has_key(iExpert):
				g_expertProfessions[iExpert] = []
			g_expertProfessions[iExpert].append(iProfession)
	return g_expertProfessions


def goodOff(iYield):
	"""0.23: 'simple economy': the good has a price but nobody can make it."""
	if iYield < 0 or not dynamicsOption("GAMEOPTION_SIMPLE_ECONOMY"):
		return False
	info = gc.getYieldInfo(iYield)
	return info.isCargo() and info.getBuyPriceLow() > 0 and hasattr(gc.getGame(), "getCasualYieldValue") and casualYieldValue(iYield) <= 0


def professionOff(iProfession):
	info = gc.getProfessionInfo(iProfession)
	return info.getNumYieldsProduced() > 0 and goodOff(info.getYieldsProduced(0))


def hasSilverField(city):
	"""A deposit that gives silver lies in the work area of the colony."""
	iSilver = int(YieldTypes.YIELD_GOLD)
	for i in range(gc.getNUM_CITY_PLOTS()):
		plot = city.getCityIndexPlot(i)
		if plot is None or plot.isNone():
			continue
		iBonus = plot.getBonusType()
		if iBonus >= 0 and gc.getBonusInfo(iBonus).getYieldChange(iSilver) > 0:
			return True
	return False


def silverTurns(city):
	"""Turns until the last opened silver deposit of the colony is exhausted, -1: none opened or the option is off."""
	iBest = -1
	game = gc.getGame()
	if not hasattr(game, "getCasualDynamics"):
		return iBest
	for i in range(game.getCasualDynamics(DYN_SILVER_COUNT, 0)):
		plot = gc.getMap().plotByIndex(game.getCasualDynamics(DYN_SILVER_PLOT, i))
		if plot is None or plot.isNone():
			continue
		working = plot.getWorkingCity()
		if working is not None and not working.isNone() and working.getOwner() == city.getOwner() and working.getID() == city.getID():
			iBest = max(iBest, game.getCasualDynamics(DYN_SILVER_TURNS, i))
	return iBest


def idleWorkers(city):
	"""0.24: (key, line, recommendation) for workshops without any input and silver miners on an exhausted field."""
	result = []
	done = {}
	iSilver = int(YieldTypes.YIELD_GOLD)
	for i in range(city.getPopulation()):
		unit = city.getPopulationUnitByIndex(i)
		if not unit or unit.isNone():
			continue
		iProfession = unit.getProfession()
		if iProfession < 0 or done.has_key(iProfession):
			continue
		done[iProfession] = 1
		info = gc.getProfessionInfo(iProfession)
		if not info.isCitizen():
			continue
		if info.isWorkPlot():
			if professionMakes(iProfession, iSilver) and yieldMade(city, iSilver) <= 0 and not hasSilverField(city):
				result.append(("nosilver", text("TXT_KEY_CASUAL_HINT_NO_SILVER", (city.getName(), info.getDescription())), "TXT_KEY_CASUAL_HINT_NO_SILVER_REC"))
			continue
		for j in range(info.getNumYieldsConsumed()):
			iYield = info.getYieldsConsumed(j)
			if iYield < 0 or not gc.getYieldInfo(iYield).isCargo():
				continue
			if city.getYieldStored(iYield) <= 0 and yieldMade(city, iYield) <= 0:
				result.append(("idle" + str(iProfession), text("TXT_KEY_CASUAL_HINT_IDLE_WORK", (city.getName(), info.getDescription(), gc.getYieldInfo(iYield).getDescription())), "TXT_KEY_CASUAL_HINT_INPUT_REC"))
				break
	return result


def misplacedExpert(city):
	"""(unit description, profession description) of the first expert working outside his trade, or None."""
	experts = expertProfessions()
	for i in range(city.getPopulation()):
		unit = city.getPopulationUnitByIndex(i)
		if not unit or unit.isNone():
			continue
		iClass = gc.getUnitInfo(unit.getUnitType()).getUnitClassType()
		if experts.has_key(iClass) and unit.getProfession() not in experts[iClass]:
			iProfession = unit.getProfession()
			if iProfession < 0:
				continue
			# 0.24: no hint when the expert cannot do his trade here (good switched off, silver exhausted)
			bPossible = False
			for iTrade in experts[iClass]:
				if professionOff(iTrade):
					continue
				if professionMakes(iTrade, int(YieldTypes.YIELD_GOLD)) and not hasSilverField(city):
					continue
				bPossible = True
			if not bPossible:
				continue
			return (gc.getUnitInfo(unit.getUnitType()).getDescription(), gc.getProfessionInfo(iProfession).getDescription())
	return None


def missingMaterials(city):
	"""Text like '20 Tools' for goods the current order needs but the colony lacks, or an empty string."""
	if city.isProductionBuilding():
		info = gc.getBuildingInfo(city.getProductionBuilding())
	elif city.isProductionUnit():
		info = gc.getUnitInfo(city.getProductionUnit())
	else:
		return u""
	missing = []
	for iYield in range(YieldTypes.NUM_YIELD_TYPES):
		if iYield == YieldTypes.YIELD_HAMMERS or not gc.getYieldInfo(iYield).isCargo():
			continue
		iLack = info.getYieldCost(iYield) - city.getYieldStored(iYield)
		if iLack > 0:
			missing.append(u"%d %s" % (iLack, gc.getYieldInfo(iYield).getDescription()))
	return u", ".join(missing)


def hasDefender(city, iPlayer):
	plot = city.plot()
	for i in range(plot.getNumUnits()):
		unit = plot.getUnit(i)
		if unit and not unit.isNone() and unit.getOwner() == iPlayer and unit.canAttack():
			return True
	return False


def hasFreeColonistOnMap(player):
	iColonist = UnitClassTypes.UNITCLASS_COLONIST
	(unit, iter) = player.firstUnit()
	while unit:
		# units in Europe, on the way there or inside colonies have no map coordinates
		if not unit.isNone() and unit.getUnitClassType() == iColonist and unit.getX() >= 0:
			return True
		(unit, iter) = player.nextUnit(iter)
	return False


def nearestTeacher(player):
	"""(village, skill, distance, colony) for the nearest visited native village that teaches, or None."""
	eTeam = player.getTeam()
	best = None
	iBest = ADVICE_TEACH_RANGE + 1
	for iNative in range(gc.getMAX_PLAYERS()):
		native = gc.getPlayer(iNative)
		if not native.isAlive() or not native.isNative():
			continue
		(village, iter) = native.firstCity(False)
		while village:
			if not village.isNone() and village.isScoutVisited(eTeam) and village.plot().isRevealed(eTeam, False):
				iClass = village.getTeachUnitClass()
				if iClass >= 0:
					(colony, iDist) = nearestColony(player, village.getX(), village.getY())
					if colony is not None and iDist < iBest:
						iBest = iDist
						best = (village.getName(), gc.getUnitClassInfo(iClass).getDescription(), iDist, colony.getName())
			(village, iter) = native.nextCity(iter, False)
	return best


def nearestColony(player, iX, iY):
	best = None
	iBest = 10000
	(city, iter) = player.firstCity(False)
	while city:
		if not city.isNone():
			iDist = plotDistance(iX, iY, city.getX(), city.getY())
			if iDist < iBest:
				iBest = iDist
				best = city
		(city, iter) = player.nextCity(iter, False)
	return (best, iBest)


def waitingOnDocks(player):
	"""Units on the Europe docks, without those already booked on the emigrant ship."""
	iCount = 0
	for i in range(player.getNumEuropeUnits()):
		unit = player.getEuropeUnit(i)
		if unit and not unit.isNone() and unit.getUnitTravelTimer() <= 0:
			iCount += 1
	return iCount


def enemyNear(city, iPlayer, iRange):
	"""True when a hostile unit the player can see stands within iRange plots; wild animals do not attack colonies."""
	eTeam = gc.getPlayer(iPlayer).getTeam()
	team = gc.getTeam(eTeam)
	for iDX in range(-iRange, iRange + 1):
		for iDY in range(-iRange, iRange + 1):
			plot = plotXY(city.getX(), city.getY(), iDX, iDY)
			if not plot or plot.isNone() or not plot.isVisible(eTeam, False):
				continue
			for i in range(plot.getNumUnits()):
				unit = plot.getUnit(i)
				if not unit or unit.isNone() or unit.isInvisible(eTeam, False):
					continue
				if gc.getUnitInfo(unit.getUnitType()).isAnimal():
					continue
				if team.isAtWar(unit.getTeam()):
					return True
	return False


def suggestBuilding(city):
	iCurrent = city.getProductionBuilding()
	for szType in SUGGEST_BUILDINGS:
		iBuilding = gc.getInfoTypeForString(szType)
		if iBuilding < 0 or iBuilding == iCurrent or city.isHasBuilding(iBuilding):
			continue
		if city.canConstruct(iBuilding, False, False, False):
			return iBuilding
	# otherwise the cheapest building the colony can start now
	iBest = -1
	iBestCost = 0
	for iBuilding in range(gc.getNumBuildingInfos()):
		if iBuilding == iCurrent or city.isHasBuilding(iBuilding) or not city.canConstruct(iBuilding, False, False, False):
			continue
		iCost = gc.getBuildingInfo(iBuilding).getYieldCost(YieldTypes.YIELD_HAMMERS)
		if iCost > 0 and (iBest < 0 or iCost < iBestCost):
			iBest = iBuilding
			iBestCost = iCost
	return iBest


def typeList(names):
	"""Info indices of the given type strings; types missing in the XML are left out."""
	result = []
	for szType in names:
		iType = gc.getInfoTypeForString(szType)
		if iType >= 0:
			result.append(iType)
	return result


def professionMakes(iProfession, iYield):
	if iProfession < 0:
		return False
	info = gc.getProfessionInfo(iProfession)
	for j in range(info.getNumYieldsProduced()):
		if info.getYieldsProduced(j) == iYield:
			return True
	return False


def guideMemory(iPlayer):
	"""Memory of the guide for one player (this computer only): ticks once reached stay, and the unit counts
	at the start of the game. Loading an earlier save (the turn goes back) or another game starts it anew;
	the ticks are then read from the game state once."""
	player = gc.getPlayer(iPlayer)
	iX = -1
	iY = -1
	try:
		plot = player.getStartingPlot()
		if plot is not None and not plot.isNone():
			iX = plot.getX()
			iY = plot.getY()
	except:
		pass
	key = (iPlayer, iX, iY, player.getCivilizationType())
	iTurn = gc.getGame().getGameTurn()
	if g_guideMemory.has_key(key):
		mem = g_guideMemory[key]
		if iTurn >= mem["turn"]:
			mem["turn"] = iTurn
			return mem
	mem = {"turn": iTurn, "done": {}, "base": None}
	# counts at the very start: an expert the nation starts with is neither "bought" nor "trained"
	if gc.getGame().getElapsedGameTurns() <= 1:
		base = {}
		for iClass in range(gc.getNumUnitClassInfos()):
			base[iClass] = player.getUnitClassCount(iClass)
		mem["base"] = base
	g_guideMemory[key] = mem
	return mem


def startCount(mem, iClass):
	if mem["base"] is None or not mem["base"].has_key(iClass):
		return 0
	return mem["base"][iClass]


def scoutWaiting(player):
	"""True when a scout waits off the map: on the Europe docks, on a ship in Europe or on the way."""
	for i in range(player.getNumEuropeUnits()):
		unit = player.getEuropeUnit(i)
		if unit and not unit.isNone() and unit.getProfession() >= 0 and gc.getProfessionInfo(unit.getProfession()).isScout():
			return True
	(unit, iter) = player.firstUnit()
	while unit:
		if not unit.isNone() and unit.getX() < 0 and unit.getDomainType() == DomainTypes.DOMAIN_LAND and unit.getProfession() >= 0:
			if gc.getProfessionInfo(unit.getProfession()).isScout():
				return True
		(unit, iter) = player.nextUnit(iter)
	return False


def guideState(iPlayer):
	"""Dict step -> done. Read from the game state; a tick once reached stays for the session (guideMemory)."""
	player = gc.getPlayer(iPlayer)
	eTeam = player.getTeam()
	mem = guideMemory(iPlayer)
	g_guideText.clear()
	g_guideArgs.clear()
	done = {}
	for szStep in GUIDE_STEPS:
		done[szStep] = False

	iCities = player.getNumCities()
	done["FOUND"] = iCities >= 1
	done["SECOND"] = iCities >= 2

	# colonies: workers, buildings, roads and improved fields
	mills = typeList(GUIDE_MILLS)
	smithies = typeList(GUIDE_SMITHIES)
	bRoad = False
	bImproved = False
	(city, iter) = player.firstCity(False)
	while city:
		if not city.isNone():
			bLumber = False
			for i in range(city.getPopulation()):
				unit = city.getPopulationUnitByIndex(i)
				if not unit or unit.isNone():
					continue
				iProfession = unit.getProfession()
				if professionMakes(iProfession, YieldTypes.YIELD_LUMBER):
					bLumber = True
				if professionMakes(iProfession, YieldTypes.YIELD_HAMMERS):
					done["CARPENTER"] = True
			# lumber is cut and the colony does not starve
			if bLumber and city.foodDifference() >= 0:
				done["FOODWOOD"] = True
			bMill = False
			bSmithy = False
			for iBuilding in mills:
				if city.isHasBuilding(iBuilding):
					bMill = True
			for iBuilding in smithies:
				if city.isHasBuilding(iBuilding):
					bSmithy = True
			if bMill and bSmithy:
				done["BASE"] = True
			for iDX in range(-2, 3):
				for iDY in range(-2, 3):
					if iDX == 0 and iDY == 0:
						continue
					plot = plotXY(city.getX(), city.getY(), iDX, iDY)
					if not plot or plot.isNone() or plot.getOwner() != iPlayer:
						continue
					if plot.getRouteType() >= 0:
						bRoad = True
					if plot.getImprovementType() >= 0:
						bImproved = True
		(city, iter) = player.nextCity(iter, False)
	done["PIONEER"] = bRoad and bImproved

	# natives: a village visited by the scout; the professions visited villages teach
	teachClasses = {}
	for iNative in range(gc.getMAX_PLAYERS()):
		native = gc.getPlayer(iNative)
		if not native.isAlive() or not native.isNative():
			continue
		(village, iter) = native.firstCity(False)
		while village:
			if not village.isNone() and village.isScoutVisited(eTeam):
				done["SCOUT"] = True
				iClass = village.getTeachUnitClass()
				if iClass >= 0:
					teachClasses[iClass] = 1
			(village, iter) = native.nextCity(iter, False)
	# trained: the player has more experts a visited village teaches than at the start, or a colonist is learning in a village right now
	for iClass in teachClasses.keys():
		if player.getUnitClassCount(iClass) > startCount(mem, iClass):
			done["TRAIN"] = True
	(unit, iter) = player.firstUnit()
	while unit and not done["TRAIN"]:
		if not unit.isNone() and unit.getX() >= 0 and unit.getDomainType() == DomainTypes.DOMAIN_LAND:
			plot = unit.plot()
			if plot.isCity() and plot.getOwner() >= 0 and gc.getPlayer(plot.getOwner()).isNative():
				done["TRAIN"] = True
		(unit, iter) = player.nextUnit(iter)

	# Europe: anything sold there; master carpenter and lumberjack bought, trained or there from the start
	try:
		for iYield in range(YieldTypes.NUM_YIELD_TYPES):
			if gc.getYieldInfo(iYield).isCargo() and player.getYieldSoldTotal(TradeLocationTypes.TRADE_LOCATION_EUROPE, iYield) > 0:
				done["SELL"] = True
				break
	except:
		pass
	bExperts = True
	for iClass in typeList(GUIDE_FIRST_EXPERTS):
		if player.getUnitClassCount(iClass) <= 0:
			bExperts = False
	done["BUY"] = bExperts
	for iClass in typeList(GUIDE_WAGONS):
		if player.getUnitClassCount(iClass) > 0:
			done["WAGON"] = True

	# capital runs itself: a confirmed role; a game version without roles counts the automatic build list
	capital = validCapital(player)
	if capital is not None:
		if hasattr(capital, "getCasualRole"):
			try:
				if capital.getCasualRole() >= 0:
					done["CONFIRM"] = True
			except:
				pass
		elif capital.isProductionAutomated():
			done["CONFIRM"] = True

	# ticks once reached stay (a colonist moved to the carpenter must not untick "food and lumber")
	for szStep in GUIDE_STEPS:
		if done[szStep]:
			mem["done"][szStep] = 1
		elif mem["done"].has_key(szStep):
			done[szStep] = True

	# islands (0.14): no second colony on the capital's landmass - a wagon cannot reach the port, the ship collects
	# the goods. Not kept in the memory: a later colony on the same land brings the wagon step back.
	if not done["WAGON"] and iCities >= 2 and islandColonies(iPlayer):
		done["WAGON"] = True
		g_guideText[("WAGON", "")] = "TXT_KEY_CASUAL_LAGE_WAGON_SHIP"
	# second colony (0.14): no free grey square on the capital's landmass - the settler goes by ship
	if not done["SECOND"] and iCities >= 1 and secondSiteBySea(iPlayer):
		g_guideText[("SECOND", "_DO")] = "TXT_KEY_CASUAL_LAGE_SECOND_SHIP_DO"
		g_guideText[("SECOND", "_WHY")] = "TXT_KEY_CASUAL_LAGE_SECOND_SHIP_WHY"

	# scout: with Fair Start he may still wait in Europe - then the step is to fetch him
	if not done["SCOUT"] and findMapUnit(player, "SCOUT") is None:
		if scoutWaiting(player):
			g_guideText[("SCOUT", "_DO")] = "TXT_KEY_CASUAL_LAGE_SCOUT_FETCH_DO"
		else:
			g_guideText[("SCOUT", "_DO")] = "TXT_KEY_CASUAL_LAGE_SCOUT_NONE_DO"

	# hidden map: no land seen yet, so there is no green square either - the first step is to sail
	if not done["FOUND"] and player.getNumCities() <= 0 and not landSighted(iPlayer):
		g_guideText[("FOUND", "_DO")] = "TXT_KEY_CASUAL_LAGE_FOUND_SAIL_DO"
		g_guideText[("FOUND", "_WHY")] = "TXT_KEY_CASUAL_LAGE_FOUND_SAIL_WHY"
	# 0.17: landing from the ship uses up all moves (CvPlot::movementCost) and founding needs moves left
	# (CvSelectionGroup::continueMission), so a colonist who just landed on the green square founds next turn
	# 0.18: a unit that cannot found (pioneer, scout, soldier) on the green square: name it and the right one
	elif not done["FOUND"] and player.getNumCities() <= 0:
		state = siteUnitState(iPlayer)
		if state is not None and state[0] == "WAIT":
			g_guideText[("FOUND", "_DO")] = "TXT_KEY_CASUAL_LAGE_FOUND_WAIT_DO"
		elif state is not None and state[0] == "WRONG":
			g_guideText[("FOUND", "_DO")] = "TXT_KEY_CASUAL_LAGE_FOUND_WRONG_DO"
			g_guideArgs[("FOUND", "_DO")] = (state[1], founderProfessionName())
	return done


def islandColonies(iPlayer):
	"""True when fewer than two own colonies share the capital's landmass (needs CyGame.getCasualSameAreaCities;
	an older DLL: False, the wagon step stays as it is)."""
	game = gc.getGame()
	if not hasattr(game, "getCasualSameAreaCities"):
		return False
	try:
		return game.getCasualSameAreaCities(iPlayer) < 2
	except:
		return False


def secondSiteBySea(iPlayer):
	"""True when the settlement plan still has a free square, but none on the capital's landmass."""
	game = gc.getGame()
	capital = validCapital(gc.getPlayer(iPlayer))
	if capital is None or not hasattr(game, "getCasualSiteCount") or not hasattr(game, "getCasualSitePlot"):
		return False
	iArea = capital.plot().getArea()
	bAny = False
	try:
		for i in range(game.getCasualSiteCount(iPlayer)):
			plot = game.getCasualSitePlot(iPlayer, i)
			if plot is None or plot.isNone() or plot.isCity():
				continue
			if plot.getArea() == iArea:
				return False
			bAny = True
	except:
		return False
	return bAny


LAND_SIGHT_RANGE = 12	# older DLL: land counts as seen when a revealed land plot lies this close to the ship


def landSighted(iPlayer):
	"""True once the player has seen land (the settlement plan shows its green square only then).
	The DLL knows it (CyGame.isCasualLandSighted); an older DLL: a revealed land plot within
	LAND_SIGHT_RANGE squares of the ship. True when unsure, so the usual text is shown."""
	game = gc.getGame()
	if hasattr(game, "isCasualLandSighted"):
		try:
			return game.isCasualLandSighted(iPlayer)
		except:
			return True
	try:
		player = gc.getPlayer(iPlayer)
		ship = findMapUnit(player, "SHIP")
		if ship is None:
			return True
		eTeam = player.getTeam()
		for iDX in range(-LAND_SIGHT_RANGE, LAND_SIGHT_RANGE + 1):
			for iDY in range(-LAND_SIGHT_RANGE, LAND_SIGHT_RANGE + 1):
				plot = plotXY(ship.getX(), ship.getY(), iDX, iDY)
				if plot and not plot.isNone() and not plot.isWater() and plot.isRevealed(eTeam, False):
					return True
	except:
		return True
	return False


def guideKey(szStep, szPart):
	"""Text key of a step: the checklist line (""), the next step ("_DO") or the reason ("_WHY")."""
	if g_guideText.has_key((szStep, szPart)):
		return g_guideText[(szStep, szPart)]
	return "TXT_KEY_CASUAL_LAGE_" + szStep + szPart


def guideString(szStep, szPart):
	"""Text of a step part, with the arguments guideState() set for it (0.18)."""
	if g_guideArgs.has_key((szStep, szPart)):
		return text(guideKey(szStep, szPart), g_guideArgs[(szStep, szPart)])
	return text(guideKey(szStep, szPart), ())


def collectGuide(iPlayer):
	"""Ticks of the checklist in GUIDE_STEPS order; None when everything is done or the guide is switched off."""
	if g_bGuideHidden:
		return None
	try:
		state = guideState(iPlayer)
	except:
		# never let the guide break the whole panel
		CvUtil.pyPrint("Casual guide failed")
		return None
	ticks = [state[szStep] for szStep in GUIDE_STEPS]
	if False not in ticks:
		return None
	return ticks


def validCapital(player):
	capital = player.getCapitalCity()
	if capital is None or capital.isNone():
		return None
	return capital


def casualSitePlot(iPlayer, bCapitalSite):
	"""Free square of the settlement plan: the capital site (green) or another one (grey). Needs the 0.11 DLL; else None."""
	game = gc.getGame()
	if not hasattr(game, "getCasualSiteCount") or not hasattr(game, "getCasualSitePlot"):
		return None
	bRole = hasattr(game, "getCasualSiteRole")
	fallback = None
	try:
		for i in range(game.getCasualSiteCount(iPlayer)):
			plot = game.getCasualSitePlot(iPlayer, i)
			if plot is None or plot.isNone() or plot.isCity():
				continue
			iRole = -1
			if bRole:
				iRole = game.getCasualSiteRole(iPlayer, i)
			# role 0 is the port city, usually the plan's capital; newer DLLs say it exactly
			bIsCapital = (iRole == 0)
			if hasattr(game, "isCasualSiteCapital"):
				bIsCapital = game.isCasualSiteCapital(iPlayer, i)
			if bCapitalSite == bIsCapital:
				return plot
			if fallback is None:
				fallback = plot
	except:
		return None
	return fallback


def findMapUnit(player, szKind):
	"""First unit on the map (not in Europe, not working in a colony) of the given kind."""
	(unit, iter) = player.firstUnit()
	while unit:
		if not unit.isNone() and unit.getX() >= 0:
			if szKind == "SHIP":
				if unit.getDomainType() == DomainTypes.DOMAIN_SEA and unit.cargoSpace() > 0:
					return unit
			elif unit.getDomainType() == DomainTypes.DOMAIN_LAND and unit.getProfession() >= 0:
				info = gc.getProfessionInfo(unit.getProfession())
				if szKind == "SCOUT" and info.isScout():
					return unit
				if szKind == "PIONEER" and info.getWorkRate() > 0:
					return unit
				if szKind == "SETTLER" and info.canFound():
					return unit
		(unit, iter) = player.nextUnit(iter)
	return None


def founderProfessionName():
	"""Name of the profession that founds colonies (Siedlungsgründer), u"" when unknown."""
	for iProfession in range(gc.getNumProfessionInfos()):
		info = gc.getProfessionInfo(iProfession)
		if info.canFound():
			return info.getDescription()
	return u""


def siteUnitState(iPlayer):
	"""Own land units on the green square (0.18): ("WAIT", u"") a colonist that could found has no moves left this
	turn; ("WRONG", name) only units that cannot found stand there (pioneer, scout, soldier - B does nothing);
	None otherwise (also when a founder with moves left stands there: the usual "press B" fits)."""
	plot = casualSitePlot(iPlayer, True)
	if plot is None or plot.isNone():
		return None
	szWrong = u""
	try:
		for i in range(plot.getNumUnits()):
			unit = plot.getUnit(i)
			if unit is None or unit.isNone() or unit.getOwner() != iPlayer or unit.isCargo() or unit.getDomainType() != DomainTypes.DOMAIN_LAND:
				continue
			if unit.canFound(plot, False):
				if unit.canMove():
					return None
				return ("WAIT", u"")
			if len(szWrong) == 0:
				szWrong = unit.getName()
				if unit.getProfession() >= 0:
					szWrong = gc.getProfessionInfo(unit.getProfession()).getDescription()
	except:
		return None
	if len(szWrong) > 0:
		return ("WRONG", szWrong)
	return None


def redrawOnUnitMove():
	"""True while the active player has no colony: the founding step depends on where his units stand, so the
	panel is redrawn after unit moves too (CvMainInterface; display only)."""
	iPlayer = gc.getGame().getActivePlayer()
	if iPlayer < 0:
		return False
	return gc.getPlayer(iPlayer).getNumCities() <= 0


def teachVillagePlot(player):
	"""Plot of the visited, teaching native village nearest to a colony (or any such village)."""
	eTeam = player.getTeam()
	best = None
	iBest = 100000
	for iNative in range(gc.getMAX_PLAYERS()):
		native = gc.getPlayer(iNative)
		if not native.isAlive() or not native.isNative():
			continue
		(village, iter) = native.firstCity(False)
		while village:
			if not village.isNone() and village.isScoutVisited(eTeam) and village.getTeachUnitClass() >= 0:
				(colony, iDist) = nearestColony(player, village.getX(), village.getY())
				if iDist < iBest:
					iBest = iDist
					best = village.plot()
			(village, iter) = native.nextCity(iter, False)
	return best


def guideTarget(iPlayer, szStep):
	"""(plot, unit or None) that "show me" centres on for a step."""
	player = gc.getPlayer(iPlayer)
	unit = None
	plot = None
	if szStep == "FOUND" and player.getNumCities() <= 0 and not landSighted(iPlayer):
		# hidden map, no land seen yet: the ship has to sail first
		unit = findMapUnit(player, "SHIP")
	elif szStep == "FOUND" or szStep == "SECOND":
		plot = casualSitePlot(iPlayer, szStep == "FOUND")
		if plot is None:
			unit = findMapUnit(player, "SETTLER")
	elif szStep == "SCOUT":
		unit = findMapUnit(player, "SCOUT")
		if unit is None:
			# the scout waits in Europe: the ship fetches him
			unit = findMapUnit(player, "SHIP")
	elif szStep == "TRAIN":
		plot = teachVillagePlot(player)
		if plot is None:
			unit = findMapUnit(player, "SETTLER")
	elif szStep == "SELL" or szStep == "BUY":
		unit = findMapUnit(player, "SHIP")
	elif szStep == "PIONEER":
		unit = findMapUnit(player, "PIONEER")
	if unit is not None:
		plot = unit.plot()
	if plot is None or plot.isNone():
		capital = validCapital(player)
		if capital is not None:
			plot = capital.plot()
		else:
			plot = player.getStartingPlot()
	if plot is None or plot.isNone():
		return (None, None)
	return (plot, unit)


def showGuideTarget(szStep):
	iPlayer = gc.getGame().getActivePlayer()
	if szStep not in GUIDE_STEPS or iPlayer < 0:
		return
	(plot, unit) = guideTarget(iPlayer, szStep)
	if unit is not None:
		# select the unit too, so the next right-click moves it (only if the game offers it)
		try:
			if hasattr(CyInterface(), "selectUnit"):
				CyInterface().selectUnit(unit, True, False, False)
		except:
			pass
	if plot is not None:
		CyCamera().JustLookAtPlot(plot)


def isChecklistExpanded():
	if g_iCheckExpanded < 0:
		return gc.getGame().getElapsedGameTurns() <= speedTurns(GUIDE_TURNS)
	return g_iCheckExpanded == 1


def wrapText(szText, iMax):
	"""Split a plain text into lines of at most iMax characters (at spaces)."""
	lines = []
	szLine = u""
	for szWord in szText.split(u" "):
		if len(szLine) == 0:
			szLine = szWord
		elif len(szLine) + 1 + len(szWord) <= iMax:
			szLine = szLine + u" " + szWord
		else:
			lines.append(szLine)
			szLine = szWord
	if len(szLine) > 0 or len(lines) == 0:
		lines.append(szLine)
	return lines


def armyStrength(player):
	"""(royal army units, own land combat units), counted like the revolution advisor."""
	iRoyal = 0
	iParent = player.getParent()
	if iParent != PlayerTypes.NO_PLAYER and not player.isInRevolution():
		for i in range(player.getNumRevolutionEuropeUnits()):
			info = gc.getUnitInfo(player.getRevolutionEuropeUnit(i))
			# 0.17: the great general does not fight
			if info.getDomainType() == DomainTypes.DOMAIN_LAND and not info.isOnlyDefensive():
				iRoyal += 1
	if iParent != PlayerTypes.NO_PLAYER:
		parent = gc.getPlayer(iParent)
		(unit, iter) = parent.firstUnit()
		while unit:
			if not unit.isNone() and unit.canAttack() and unit.getDomainType() == DomainTypes.DOMAIN_LAND:
				iRoyal += 1
			(unit, iter) = parent.nextUnit(iter)
		# 0.18: at the declaration the king's land army is created in Europe (CvTeam initEuropeUnit) and is not in
		# the unit list until a ship loads it; canAttack() leaves out the general (only defensive) as above
		for i in range(parent.getNumEuropeUnits()):
			unit = parent.getEuropeUnit(i)
			if unit and not unit.isNone() and unit.canAttack() and unit.getDomainType() == DomainTypes.DOMAIN_LAND:
				iRoyal += 1
	iOwn = 0
	(unit, iter) = player.firstUnit()
	while unit:
		if not unit.isNone() and unit.canAttack() and unit.getDomainType() == DomainTypes.DOMAIN_LAND:
			iOwn += 1
		(unit, iter) = player.nextUnit(iter)
	return (iRoyal, iOwn)


def playerRebelPercent(p):
	"""Rebels of one player: his colonies' rebel percent weighted by their population (CyCity.getRebelPercent);
	the team value when the game version cannot tell or the player has no colonist."""
	iTeamValue = gc.getTeam(p.getTeam()).getRebelPercent()
	iSum = 0
	iPop = 0
	try:
		(city, iter) = p.firstCity(False)
		while city:
			if not city.isNone():
				iSize = city.getPopulation()
				iSum += city.getRebelPercent() * iSize
				iPop += iSize
			(city, iter) = p.nextCity(iter, False)
	except:
		return iTeamValue
	if iPop <= 0:
		return iTeamValue
	return iSum / iPop


## ---- independence: what the declaration costs, and the defence checklist (0.14) ----

DASH_INDEP = 31016		# line of the independence section; data2 indexes g_indepActions
DASH_INDEP_TOGGLE = 31017	# fold the independence section
DASH_DECIDE_SHIP = 31018	# "select ship" of a decision line; data2 indexes g_decisions
INDEP_DEFENCE_PCT = 30		# team rebels from which the defence checklist is shown
INDEP_TARGET_PCT = 50		# team rebels needed for the declaration
INDEP_SWITCH_TURNS = 8		# the statesman plan says "switch now" when the waiting statesmen bring 50 % within this many turns
INDEP_SWITCH_LINES = 3		# colonies listed with waiting statesmen
INDEP_DECLARE_PCT = 40		# team rebels from which the consequences of the declaration are shown
INDEP_MUSKETS = 50		# muskets that arm one soldier, only when the game cannot tell (0.17: else getYieldEquipmentAmount)
INDEP_HORSES = 50		# horses that make a soldier a dragoon, only when the game cannot tell
INDEP_SOLDIER = "PROFESSION_COLONIAL_MILITIA"	# profession of a soldier
INDEP_DRAGOON = "PROFESSION_DRAGOON"		# profession of a dragoon
INDEP_REF_LAND = 12		# land units of one king with the smaller royal army, when the game cannot tell (0.17: 30 %)
# 0.17: armed units recommended per royal land unit, in percent (odds of militia/veteran soldiers, dragoons and
# artillery against royal line infantry and artillery with bombardment, see CHANGELOG 0.17); from
# INDEP_ARMY_REBELS_HIGH team rebels on the rebel bonus (+1 % strength per point above 50) makes one per unit enough
INDEP_ARMY_PCT_LOW = 125
INDEP_ARMY_PCT_HIGH = 100
INDEP_ARMY_REBELS_HIGH = 65
INDEP_ARTILLERY_WANTED = 2	# artillery recommended in the colony where the king lands
INDEP_COLONY_LINES = 3		# colonies listed with a gap; the rest is one line
INDEP_FORTS = ["BUILDING_STOCKADE", "BUILDING_FORT", "BUILDING_FORTRESS"]	# fort levels 1..3
INDEP_ARTILLERY = ["UNITCLASS_HEAVY_ARTILLERY"]
g_bIndepExpanded = True
g_indepActions = []	# (help text, city id or -1) of the clickable lines of the last draw


def armedInCity(city, iPlayer):
	"""Own land units in the colony that can fight (soldiers, dragoons, artillery)."""
	iCount = 0
	plot = city.plot()
	for i in range(plot.getNumUnits()):
		unit = plot.getUnit(i)
		if unit and not unit.isNone() and unit.getOwner() == iPlayer and unit.canAttack() and unit.getDomainType() == DomainTypes.DOMAIN_LAND:
			iCount += 1
	return iCount


def fortLevel(city):
	"""(0..3, name of the best fort building or "") of a colony."""
	forts = INDEP_FORTS
	iLevel = 0
	szName = u""
	for k in range(len(forts)):
		iBuilding = gc.getInfoTypeForString(forts[k])
		if iBuilding >= 0 and city.isHasBuilding(iBuilding):
			iLevel = k + 1
			szName = gc.getBuildingInfo(iBuilding).getDescription()
	return (iLevel, szName)


def teamKings(player):
	"""Number of living players of the team that still have a king (each fights his own)."""
	iKings = 0
	for i in range(gc.getMAX_PLAYERS()):
		p = gc.getPlayer(i)
		if p.isAlive() and p.getTeam() == player.getTeam() and p.getParent() != PlayerTypes.NO_PLAYER:
			iKings += 1
	return max(1, iKings)


def equipAmount(player, szProfession, iYield, iDefault):
	"""Goods one unit of the profession carries on this game speed (CvPlayer::getYieldEquipmentAmount, 0.17);
	iDefault when the game cannot tell."""
	iProfession = gc.getInfoTypeForString(szProfession)
	if iProfession < 0:
		return iDefault
	try:
		iAmount = player.getYieldEquipmentAmount(iProfession, int(iYield))
	except:
		return iDefault
	if iAmount < 0:
		return iDefault
	return iAmount


def soldierEquipment(player):
	"""(guns per soldier, horses that make him a dragoon) on this game speed."""
	iMuskets = equipAmount(player, INDEP_SOLDIER, YieldTypes.YIELD_MUSKETS, INDEP_MUSKETS)
	iHorses = equipAmount(player, INDEP_DRAGOON, YieldTypes.YIELD_HORSES, INDEP_HORSES) - equipAmount(player, INDEP_SOLDIER, YieldTypes.YIELD_HORSES, 0)
	return (max(1, iMuskets), max(1, iHorses))


def armyWanted(iRoyal, iTeamRebels):
	"""Armed land units recommended against iRoyal royal land units (0.17)."""
	iPercent = INDEP_ARMY_PCT_LOW
	if iTeamRebels >= INDEP_ARMY_REBELS_HIGH:
		iPercent = INDEP_ARMY_PCT_HIGH
	return (iRoyal * iPercent + 99) / 100


def teamAllHuman(player):
	"""True when the team has more than one player and all of them are human (co-op)."""
	iHumans = 0
	for i in range(gc.getMAX_PLAYERS()):
		p = gc.getPlayer(i)
		if p.isAlive() and p.getTeam() == player.getTeam():
			if not p.isHuman():
				return False
			iHumans += 1
	return iHumans > 1


def collectStatesmen(player, team):
	"""Rows of the statesman plan (0.22): expert statesmen wait in other jobs and all move into the town hall in the
	same turn. Empty without waiting statesmen, at 50 % or with an older DLL. Reads only."""
	rows = []
	waiting = []
	if not hasattr(team, "getCasualTurnsToRebels"):
		return rows
	(city, iter) = player.firstCity(False)
	while city:
		if not city.isNone():
			iWait = city.getCasualStatesmenWaiting()
			if iWait > 0:
				iNow = city.calculateNetYield(YieldTypes.YIELD_BELLS)
				iThen = city.getCasualBellsFull()
				waiting.append((iWait, city.getID(), city.getName(), city.getCasualStatesmanFreeSlots(), iNow, iThen))
		(city, iter) = player.nextCity(iter, False)
	if len(waiting) == 0 or team.getRebelPercent() >= INDEP_TARGET_PCT:
		return rows
	iTurnsNow = team.getCasualTurnsToRebels(INDEP_TARGET_PCT, False)
	iTurnsFull = team.getCasualTurnsToRebels(INDEP_TARGET_PCT, True)
	if iTurnsNow > 0:
		szNow = text("TXT_KEY_CASUAL_SWITCH_NOW_TURNS", (iTurnsNow,))
	else:
		szNow = text("TXT_KEY_CASUAL_SWITCH_NOW_NEVER", ())
	szHelp = szNow + u"\n" + text("TXT_KEY_CASUAL_SWITCH_HELP", ())
	if len([1 for row in waiting if row[3] > 0]) == 0:
		# nobody can switch: every town hall of this player is full
		rows.append((u"<color=255,220,120>", text("TXT_KEY_CASUAL_SWITCH_FULL", ()), False, text("TXT_KEY_CASUAL_SWITCH_MORE", ()) + u"\n" + szHelp, -1, "switch"))
	elif 0 < iTurnsFull <= INDEP_SWITCH_TURNS:
		rows.append((u"<color=120,230,120>", text("TXT_KEY_CASUAL_SWITCH_GOOD", (iTurnsFull,)), False, szHelp, -1, "switch"))
	elif iTurnsFull > 0:
		rows.append((u"<color=255,220,120>", text("TXT_KEY_CASUAL_SWITCH_SLOW", (iTurnsFull,)), False, text("TXT_KEY_CASUAL_SWITCH_MORE", ()) + u"\n" + szHelp, -1, "switch"))
	else:
		rows.append((u"<color=255,220,120>", text("TXT_KEY_CASUAL_SWITCH_NEVER", ()), False, text("TXT_KEY_CASUAL_SWITCH_MORE", ()) + u"\n" + szHelp, -1, "switch"))
	waiting.sort()
	waiting.reverse()
	for (iWait, iCity, szName, iFree, iNow, iThen) in waiting[:INDEP_SWITCH_LINES]:
		szLine = text("TXT_KEY_CASUAL_SWITCH_COLONY", (szName, iWait, iFree))
		rows.append((u"<color=230,230,230>", szLine, True, szLine + u"\n" + text("TXT_KEY_CASUAL_SWITCH_COLONY_HELP", (iNow, iThen)) + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()), iCity))
	return rows


def collectIndependence(iPlayer, iWrap):
	"""Rows of the independence section: (colour, text, "show me" mark, help, city id or -1[, "declare" / "colony"]);
	None when it is not shown.
	From INDEP_DEFENCE_PCT team rebels on and during the war; the declaration lines from INDEP_DECLARE_PCT on."""
	player = gc.getPlayer(iPlayer)
	team = gc.getTeam(player.getTeam())
	iTeamRebels = team.getRebelPercent()
	bWar = player.isInRevolution()
	if player.getNumCities() <= 0:
		return None
	# 0.22: the statesman plan is shown below 30 % too (the plan keeps the rebels low until the switch)
	switch = []
	if not bWar:
		try:
			switch = collectStatesmen(player, team)
		except:
			CvUtil.pyPrint("Casual statesman plan failed")
			switch = []
	if not bWar and iTeamRebels < INDEP_DEFENCE_PCT and len(switch) == 0:
		return None
	rows = []
	if not g_bIndepExpanded:
		return rows
	grey = u"<color=175,175,175>"
	orange = u"<color=255,170,40>"
	yellow = u"<color=255,220,120>"
	white = u"<color=230,230,230>"
	(iPerSoldier, iPerDragoon) = soldierEquipment(player)
	szAuto = text("TXT_KEY_CASUAL_INDEP_AUTO", (iPerSoldier,))
	rows.extend(switch)
	if not bWar and iTeamRebels < INDEP_DEFENCE_PCT:
		return rows

	# what the declaration costs - before the player clicks
	if not bWar and iTeamRebels >= INDEP_DECLARE_PCT:
		(iRoyal, iOwn) = armyStrength(player)
		if iRoyal <= 0:
			iRoyal = INDEP_REF_LAND
		szHelp = text("TXT_KEY_CASUAL_INDEP_DECLARE_HELP", ())
		rows.append((yellow, text("TXT_KEY_CASUAL_INDEP_DECLARE_HEAD", ()), False, szHelp, -1, "declare"))
		lines = [text("TXT_KEY_CASUAL_INDEP_LOST", ()), text("TXT_KEY_CASUAL_INDEP_TRADE", ()),
			text("TXT_KEY_CASUAL_INDEP_KING", (iRoyal,)), text("TXT_KEY_CASUAL_INDEP_KINGS", (teamKings(player),))]
		if teamAllHuman(player):
			lines.append(text("TXT_KEY_CASUAL_INDEP_ALONE", ()))
		for szLine in lines:
			bFirst = True
			for szPart in wrapText(szLine, iWrap)[:2]:
				szMark = u"  "
				if bFirst:
					szMark = u"- "
				bFirst = False
				rows.append((white, szMark + szPart, False, szLine + u"\n" + szHelp, -1))

	# defence checklist of this player: stock, artillery, each colony's soldiers and fort
	iMuskets = 0
	iHorses = 0
	iMissing = 0
	gaps = []
	iReady = 0
	(city, iter) = player.firstCity(False)
	while city:
		if not city.isNone():
			iMuskets += city.getYieldStored(YieldTypes.YIELD_MUSKETS)
			iHorses += city.getYieldStored(YieldTypes.YIELD_HORSES)
			iNeed = max(2, city.getPopulation() / 3)
			iArmed = armedInCity(city, iPlayer)
			(iFort, szFort) = fortLevel(city)
			iMissing += max(0, iNeed - iArmed)
			if iArmed < iNeed or iFort <= 0:
				gaps.append((iNeed - iArmed, -iFort, city.getID(), city.getName(), iArmed, iNeed, szFort))
			else:
				iReady += 1
		(city, iter) = player.nextCity(iter, False)
	gaps.sort()
	gaps.reverse()
	iGapCity = -1
	if len(gaps) > 0:
		iGapCity = gaps[0][2]
	capital = validCapital(player)
	iCapital = -1
	if capital is not None:
		iCapital = capital.getID()
	if iGapCity < 0:
		iGapCity = iCapital

	rows.append((yellow, text("TXT_KEY_CASUAL_INDEP_DEF_HEAD", ()), False, text("TXT_KEY_CASUAL_INDEP_DEF_HELP", (iPerSoldier, iPerDragoon)) + u"\n" + szAuto, -1, "defhead"))
	# 0.17: armed units against the royal army actually present (own king), the factor from the odds table
	(iRoyalNow, iOwnNow) = armyStrength(player)
	if iRoyalNow <= 0 and not bWar:
		iRoyalNow = INDEP_REF_LAND
	iArmyWanted = armyWanted(iRoyalNow, iTeamRebels)
	szLine = text("TXT_KEY_CASUAL_INDEP_ARMY", (iOwnNow, iArmyWanted, iRoyalNow))
	szArmyHelp = text("TXT_KEY_CASUAL_INDEP_ARMY_FULL", (iOwnNow, iArmyWanted, iRoyalNow)) + u"\n" + text("TXT_KEY_CASUAL_INDEP_ARMY_HELP", (INDEP_ARMY_REBELS_HIGH, INDEP_ARTILLERY_WANTED))
	if iOwnNow < iArmyWanted:
		rows.append((orange, szLine, True, szArmyHelp + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()), iGapCity))
	else:
		rows.append((grey, szLine, False, szArmyHelp, -1))
	iMusketNeed = iMissing * iPerSoldier
	szLine = text("TXT_KEY_CASUAL_INDEP_MUSKETS", (iMuskets, iMusketNeed, iPerSoldier))
	if iMuskets < iMusketNeed:
		rows.append((orange, szLine, True, szLine + u"\n" + szAuto + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()), iGapCity))
	else:
		rows.append((grey, szLine, False, szLine + u"\n" + szAuto, -1))
	szLine = text("TXT_KEY_CASUAL_INDEP_HORSES", (iHorses, iPerDragoon))
	if iHorses < iPerDragoon:
		rows.append((orange, szLine, True, szLine + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()), iCapital))
	else:
		rows.append((grey, szLine, False, szLine, -1))
	iArtillery = 0
	for iClass in typeList(INDEP_ARTILLERY):
		iArtillery += player.getUnitClassCount(iClass)
	if iArtillery <= 0:
		szLine = text("TXT_KEY_CASUAL_INDEP_ARTILLERY_NONE", ())
		rows.append((orange, szLine, True, szLine + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()), iCapital))
	elif iArtillery < INDEP_ARTILLERY_WANTED:
		szLine = text("TXT_KEY_CASUAL_INDEP_ARTILLERY", (iArtillery, INDEP_ARTILLERY_WANTED))
		rows.append((orange, szLine, True, szLine + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()), iCapital))
	else:
		szLine = text("TXT_KEY_CASUAL_INDEP_ARTILLERY", (iArtillery, INDEP_ARTILLERY_WANTED))
		rows.append((grey, szLine, False, szLine, -1))
	for (iGap, iNegFort, iCity, szName, iArmed, iNeed, szFort) in gaps[:INDEP_COLONY_LINES]:
		if len(szFort) == 0:
			szFort = text("TXT_KEY_CASUAL_INDEP_NO_FORT", ())
		szLine = text("TXT_KEY_CASUAL_INDEP_COLONY", (szName, iArmed, iNeed, szFort))
		rows.append((orange, szLine, True, szLine + u"\n" + szAuto + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()), iCity, "colony"))
	iMore = len(gaps) - INDEP_COLONY_LINES
	if iMore > 0 or iReady > 0:
		if iMore > 0:
			szLine = text("TXT_KEY_CASUAL_INDEP_REST", (iMore, iReady))
		else:
			szLine = text("TXT_KEY_CASUAL_INDEP_READY", (iReady,))
		rows.append((grey, szLine, False, szLine, -1))
	return rows


def collectKpis(iActivePlayer):
	rows = []
	activeTeam = gc.getTeam(gc.getPlayer(iActivePlayer).getTeam())
	for i in range(gc.getMAX_PLAYERS()):
		p = gc.getPlayer(i)
		if not p.isAlive() or p.isNative() or p.getParent() == PlayerTypes.NO_PLAYER:
			continue
		# 0.14: the player's own rebels (the team value is the line below the table)
		iRebels = playerRebelPercent(p)
		iSort = 0
		if p.isHuman():
			iSort = 1000000
		# gold and army of nations not met yet stay hidden (fair in multiplayer)
		gold = p.getGold()
		(iRoyal, iOwn) = armyStrength(p)
		army = u"%d/%d" % (iOwn, iRoyal)
		if p.getTeam() != activeTeam.getID() and not activeTeam.isHasMet(p.getTeam()):
			gold = u"?"
			army = u"?"
		rows.append((iSort + p.getTotalPopulation(), i, p.getName(), p.getNumCities(), p.getTotalPopulation(), iRebels, gold, army))
	rows.sort()
	rows.reverse()
	return rows[:5]


## ---- plan cards (ENTWURF 6.1) and decisions (ENTWURF 7.4) ----
## Everything here is computed from the game state on every draw; nothing is stored in the save.
## Only "confirm plan" changes the game, and only through CyMessageControl().sendDoTask.

DASH_CARD = 31013		# clickable part of a plan card; data2 indexes g_cardActions
DASH_DECIDE = 31014		# decision line; data2 indexes g_decisions
DASH_CITIES_TOGGLE = 31015	# fold the plan cards

NUM_ROLES = 4	# 0 port, 1 forest, 2 plantation, 3 hunting and mining; -1 none
ROLE_FOREST = 1
ROLE_KEYS = ["TXT_KEY_CASUAL_ROLE_PORT", "TXT_KEY_CASUAL_ROLE_FOREST", "TXT_KEY_CASUAL_ROLE_PLANTATION", "TXT_KEY_CASUAL_ROLE_MINING"]
ROLE_MINING = 3			# index in ROLE_KEYS
ROLE_EMPHASIZE = ["EMPHASIZE_CASUAL_ROLE_PORT", "EMPHASIZE_CASUAL_ROLE_FOREST", "EMPHASIZE_CASUAL_ROLE_PLANTATION", "EMPHASIZE_CASUAL_ROLE_MINING"]
MOD_CITIZENS = 0
MOD_BUILD = 1
MOD_EXPORT = 2
MOD_SUPPLY = 3
MODULE_KEYS = ["TXT_KEY_CASUAL_CARD_MOD_CITIZENS", "TXT_KEY_CASUAL_CARD_MOD_BUILD", "TXT_KEY_CASUAL_CARD_MOD_EXPORT", "TXT_KEY_CASUAL_CARD_MOD_SUPPLY"]
MODULE_DEFAULT = [True, True, True, False]
PLAN_KEEP = 50			# a colony keeps its own need + 50 before wagons take the surplus (ENTWURF 6.4)
# supply runs on the game's feeder service (ENTWURF 6.4, 5.7): import stops once the stock reaches
# PLAN_IMPORT_LEVEL and starts again at 3/4 of it (66 * 3 / 4 = 49, so below 50); every delivery fills up to
# PLAN_IMPORT_LIMIT. A stock between 66 and 100 counts as full, so 90 is full too.
PLAN_IMPORT_LEVEL = 66
PLAN_IMPORT_LIMIT = 100
PLAN_LINK_MAX = 12		# automated wagons do not serve role routes longer than this (CvSelectionGroupAI)
LINK_NONE = 0
LINK_OK = 1
LINK_FAR = 2
PLAN_CAPITAL_TOOLS = 100	# the capital keeps this many tools for its own build list when it hands tools on
PLAN_STORAGE_PCT = 80		# a good above this share of the storage asks for a new proposal
PLAN_MIN_FOREST = 5		# forest fields every colony keeps (ENTWURF 6.5)
PLAN_MIN_FOREST_ROLE = 9	# forest fields of a forest city
PLAN_FOREST_MIN_POP = 3	# the pioneers keep the minimum forest from this size on (CASUAL_FOREST_MIN_POP in CvCityAI.cpp)
PLAN_FOREST_LUMBER = 3	# a forest field yields at least this much lumber (FOREST_MIN_LUMBER in CasualEconomy.cpp)
PLAN_SPECIAL_YIELDS = ["YIELD_TOBACCO", "YIELD_SUGAR", "YIELD_COTTON", "YIELD_ORE", "YIELD_GOLD"]	# special fields the pioneers clear first
PLAN_LINK_PLOTS = 600		# the road search gives up after this many plots
PLAN_NO_HUB = ["YIELD_FOOD", "YIELD_HORSES", "YIELD_LUMBER", "YIELD_STONE", "YIELD_TOOLS"]	# never moved by the hub model
DECIDE_MAX = 3
DECIDE_OVERFLOW_PCT = 90
DECIDE_CARGO_GOLD = 300		# cargo for Europe is reported from this value on
DECIDE_SAIL_GOLD = 500		# a port with goods worth this much (after tax) asks to load and sail (0.14)
DECIDE_SAIL_RANGE = 2		# a ship this close counts as "in the port"
DECIDE_CARGO_SKIP = ["YIELD_FOOD", "YIELD_HORSES", "YIELD_LUMBER", "YIELD_STONE", "YIELD_TOOLS", "YIELD_MUSKETS", "YIELD_CANNONS", "YIELD_BLADES"]
DECIDE_SILVER_TURNS = 25	# 0.24: no expert and no silversmith for a deposit that is exhausted sooner
DECIDE_CHAIN_MAX = 6		# a workshop processes about this much per turn

g_bCitiesExpanded = True
DASH_DYN = 31019		# 0.23: line about crown order, market, silver, milestones; data2 indexes g_dynamics
g_dynamics = []		# (markup colour, line, tooltip, plot index or -1) of the last draw
g_iCardOpen = None	# None: open the first card that needs attention; -1: all closed; else the city id
g_iCardShown = -1	# city whose card the last draw showed open
g_modules = {}		# city id -> [citizens, build list, pick up surplus, supply] chosen before confirming (memory only)
g_roleChoice = {}	# city id -> role picked with "change role" (memory only)
g_sentTurn = {}		# city id -> turn its plan was sent; the automatic opening skips it until the network applied it
g_plans = []		# plans of the last draw
g_cardActions = []	# (action, city id, argument, help text) of the clickable card parts
g_decisions = []	# (text, plot x, plot y, ship id or -1) of the last draw
g_linkCache = {}	# city id -> linked to the capital by road or coast; valid during g_linkTurn
g_linkTurn = -1
g_chainOut = None	# raw yield -> processed yield, built on first use


def cut(szText, iMax):
	if len(szText) > iMax:
		return szText[:max(8, iMax - 2)] + u".."
	return szText


def cityInt(city, szFunc, iDefault):
	"""city.<szFunc>() when this game version has it, else iDefault."""
	if not hasattr(city, szFunc):
		return iDefault
	try:
		return getattr(city, szFunc)()
	except:
		return iDefault


def yieldMade(city, iYield):
	try:
		return city.getRawYieldProduced(iYield)
	except:
		return 0


def yieldUsed(city, iYield):
	try:
		return city.getRawYieldConsumed(iYield)
	except:
		return 0


def storageUse(city):
	"""(goods stored, storage capacity). BTP storage is shared by all goods: goods spoil once the total is above it
	(CvCity::doYields). The total counts the goods that take room (cargo, not ignored for storage)."""
	iCapacity = city.getMaxYieldCapacity()
	iTotal = -1
	if hasattr(city, "getTotalYieldStored"):
		try:
			iTotal = city.getTotalYieldStored()
		except:
			iTotal = -1
	if iTotal < 0:
		iTotal = 0
		for iYield in range(YieldTypes.NUM_YIELD_TYPES):
			info = gc.getYieldInfo(iYield)
			if info.isCargo() and not info.isIgnoredForStorageCapacity():
				iTotal += city.getYieldStored(iYield)
	return (iTotal, iCapacity)


def automateName():
	"""Name of the unit button for full transport automation, as the game shows it."""
	return text("TXT_KEY_ACTION_AUTOMATE_TRANSPORT_FULL", ())


def buildingTools(player, iBuilding, iTools):
	"""Tools a building costs this player (game speed and traits included where the game version tells)."""
	if hasattr(player, "getBuildingYieldProductionNeeded"):
		try:
			iNeed = player.getBuildingYieldProductionNeeded(iBuilding, iTools)
			if iNeed >= 0:
				return iNeed
		except:
			pass
	return max(0, gc.getBuildingInfo(iBuilding).getYieldCost(iTools))


def roleEmphasizeIds():
	"""Emphasize ids of the four roles, or None when this game version lacks one of them."""
	ids = []
	for szType in ROLE_EMPHASIZE:
		iType = gc.getInfoTypeForString(szType)
		if iType < 0:
			return None
		ids.append(iType)
	return ids


def planDllReady(city):
	for szFunc in ("getCasualRole", "getCasualSuggestedRole", "AI_isEmphasize"):
		if not hasattr(city, szFunc):
			return False
	return roleEmphasizeIds() is not None


def roleName(iRole):
	if 0 <= iRole < NUM_ROLES:
		return text(ROLE_KEYS[iRole], ())
	return text("TXT_KEY_CASUAL_CARD_NO_ROLE", ())


def chainOutput(iYield):
	"""Processed good made from a raw good (tobacco -> cigars), or -1."""
	global g_chainOut
	if g_chainOut is None:
		chain = {}
		for iProfession in range(gc.getNumProfessionInfos()):
			info = gc.getProfessionInfo(iProfession)
			if not info.isCitizen() or info.getNumYieldsConsumed() < 1 or info.getNumYieldsProduced() < 1:
				continue
			iIn = info.getYieldsConsumed(0)
			iOut = info.getYieldsProduced(0)
			if iIn >= 0 and iOut >= 0 and iIn != iOut and gc.getYieldInfo(iOut).isCargo() and not chain.has_key(iIn):
				chain[iIn] = iOut
		g_chainOut = chain
	if g_chainOut.has_key(iYield):
		iOut = g_chainOut[iYield]
		# 0.23: "simple economy": the good has a price but nobody can make it
		if gc.getYieldInfo(iOut).getBuyPriceLow() > 0 and hasattr(gc.getGame(), "getCasualYieldValue") and casualYieldValue(iOut) <= 0:
			return -1
		return iOut
	return -1


def roleText(iRole, iMain):
	szRole = roleName(iRole)
	if iRole < 0 or iMain < 0:
		return szRole
	szMain = gc.getYieldInfo(iMain).getDescription()
	iOut = chainOutput(iMain)
	if iOut >= 0:
		return text("TXT_KEY_CASUAL_CARD_ROLE_CHAIN", (szRole, szMain, gc.getYieldInfo(iOut).getDescription()))
	return text("TXT_KEY_CASUAL_CARD_ROLE_MAIN", (szRole, szMain))


def roleBuildings(player, city):
	"""Building types of the city's role list (confirmed role, else the suggested one), in build order."""
	result = []
	if not hasattr(city, "getCasualRoleBuildingCount") or not hasattr(city, "getCasualRoleBuilding"):
		return result
	try:
		civ = gc.getCivilizationInfo(player.getCivilizationType())
		for i in range(city.getCasualRoleBuildingCount()):
			iClass = city.getCasualRoleBuilding(i)
			if iClass < 0:
				continue
			iBuilding = civ.getCivilizationBuildings(iClass)
			if iBuilding >= 0:
				result.append(iBuilding)
	except:
		return []
	return result


def specialProfessions(specials):
	"""Citizen professions working in one of the given special buildings (dict special building -> 1)."""
	result = []
	for iProfession in range(gc.getNumProfessionInfos()):
		info = gc.getProfessionInfo(iProfession)
		if info.isCitizen() and specials.has_key(info.getSpecialBuilding()) and not professionOff(iProfession):
			result.append(iProfession)
	return result


def roleInputs(city, buildings):
	"""Goods the role buildings the colony already has consume (ore for the blacksmith and so on)."""
	specials = {}
	for iBuilding in buildings:
		if city.isHasBuilding(iBuilding):
			iSpecial = gc.getBuildingInfo(iBuilding).getSpecialBuildingType()
			if iSpecial >= 0:
				specials[iSpecial] = 1
	inputs = []
	for iProfession in specialProfessions(specials):
		info = gc.getProfessionInfo(iProfession)
		for j in range(info.getNumYieldsConsumed()):
			iYield = info.getYieldsConsumed(j)
			if iYield >= 0 and iYield not in inputs:
				inputs.append(iYield)
	return inputs


def countShips(player):
	iShips = 0
	(unit, iter) = player.firstUnit()
	while unit:
		if not unit.isNone() and unit.getDomainType() == DomainTypes.DOMAIN_SEA and unit.cargoSpace() > 0:
			iShips += 1
		(unit, iter) = player.nextUnit(iter)
	return iShips


def wagonOffer(player, city, capital):
	"""(unit name, colony name, hammers, tools) of a wagon the colony or the capital can build now, or None."""
	civ = gc.getCivilizationInfo(player.getCivilizationType())
	iTools = int(YieldTypes.YIELD_TOOLS)
	for szClass in ("UNITCLASS_WAGON_TRAIN", "UNITCLASS_OXCART"):
		iClass = gc.getInfoTypeForString(szClass)
		if iClass < 0:
			continue
		iUnit = civ.getCivilizationUnits(iClass)
		if iUnit < 0:
			continue
		for builder in (city, capital):
			if builder is not None and builder.canTrain(iUnit, False, False):
				info = gc.getUnitInfo(iUnit)
				iToolCost = 0
				if iTools >= 0:
					iToolCost = info.getYieldCost(iTools)
				return (info.getDescription(), builder.getName(), info.getYieldCost(YieldTypes.YIELD_HAMMERS), iToolCost)
	return None


def linkState(iPlayer, city, capital):
	"""LINK_OK when both colonies lie on the coast or a road runs from the colony to the capital,
	LINK_FAR when only land lies between them and they are too far apart for wagons, else LINK_NONE (cached per turn)."""
	global g_linkTurn
	iTurn = gc.getGame().getGameTurn()
	if iTurn != g_linkTurn:
		g_linkCache.clear()
		g_linkTurn = iTurn
	iCity = city.getID()
	if g_linkCache.has_key(iCity):
		return g_linkCache[iCity]
	iLink = searchLink(iPlayer, city, capital)
	g_linkCache[iCity] = iLink
	return iLink


def searchLink(iPlayer, city, capital):
	if city.getID() == capital.getID():
		return LINK_OK
	iMinWater = 0
	try:
		iMinWater = gc.getMIN_WATER_SIZE_FOR_OCEAN()
	except:
		pass
	if city.isCoastal(iMinWater) and capital.isCoastal(iMinWater):
		return LINK_OK
	# automated wagons do not serve role routes longer than 12 squares (CvSelectionGroupAI): a road does not help
	if stepDistance(city.getX(), city.getY(), capital.getX(), capital.getY()) > PLAN_LINK_MAX:
		return LINK_FAR
	if city.plot().getArea() != capital.plot().getArea():
		return LINK_NONE
	# breadth-first search along roads (own colonies count as road), bounded
	target = (capital.getX(), capital.getY())
	start = (city.getX(), city.getY())
	visited = {start: 1}
	queue = [start]
	i = 0
	while i < len(queue) and len(visited) < PLAN_LINK_PLOTS:
		(iX, iY) = queue[i]
		i += 1
		for iDX in (-1, 0, 1):
			for iDY in (-1, 0, 1):
				if iDX == 0 and iDY == 0:
					continue
				plot = plotXY(iX, iY, iDX, iDY)
				if not plot or plot.isNone():
					continue
				key = (plot.getX(), plot.getY())
				if visited.has_key(key):
					continue
				if key == target:
					return LINK_OK
				visited[key] = 1
				if plot.isWater():
					continue
				if plot.getRouteType() < 0 and not (plot.isCity() and plot.getOwner() == iPlayer):
					continue
				queue.append(key)
	return LINK_NONE


def citizenState(city):
	"""(a citizen is free for the automatic placement, a citizen is locked by hand); None when this game version cannot tell.
	The game has no switch for 'automatic citizens': a free (unlocked) citizen is placed by the game, a locked one stays."""
	if not hasattr(city, "getPopulationUnitByIndex"):
		return None
	bFree = False
	bLocked = False
	for i in range(city.getPopulation()):
		unit = city.getPopulationUnitByIndex(i)
		if not unit or unit.isNone():
			continue
		if not hasattr(unit, "isColonistLocked"):
			return None
		if unit.isColonistLocked():
			bLocked = True
		else:
			bFree = True
	return (bFree, bLocked)


def hubYield(iYield, noHub):
	return iYield not in noHub and gc.getYieldInfo(iYield).isCargo()


def otherExporter(player, iCity, iYield):
	"""True when another own colony exports the good (the capital receives it through the hub)."""
	(other, iter) = player.firstCity(False)
	while other:
		if not other.isNone() and other.getID() != iCity and other.isExport(iYield):
			return True
		(other, iter) = player.nextCity(iter, False)
	return False


def shippedOn(player, capital, iYield):
	"""0.24: the capital exports the good to another own colony; sending it to the capital too would make a loop.
	An export to Europe only is the normal case and no reason to stop the collection."""
	if not capital.isExport(iYield):
		return False
	(other, iter) = player.firstCity(False)
	while other:
		if not other.isNone() and other.getID() != capital.getID() and other.isImport(iYield):
			return True
		(other, iter) = player.nextCity(iter, False)
	return False


def supplyGoods(player, city, capital):
	"""Goods the supply module looks after: inputs of the colony's role workshops, tools for a satellite's build list.
	Only these imports are ever switched off by the plan; imports of other goods belong to the player."""
	bSatellite = capital is not None and capital.getID() != city.getID()
	noHub = typeList(PLAN_NO_HUB)
	goods = []
	for iYield in roleInputs(city, roleBuildings(player, city)):
		if hubYield(iYield, noHub) and iYield not in goods:
			# the capital receives such a good from a satellite that exports it: that import belongs to the hub
			if not bSatellite and otherExporter(player, city.getID(), iYield):
				continue
			goods.append(iYield)
	iTools = int(YieldTypes.YIELD_TOOLS)
	if bSatellite and iTools >= 0 and iTools not in goods:
		goods.append(iTools)
	return goods


def isPlanExport(city, iYield):
	"""Export flag set by 'pick up surplus': the plan always sets it together with a keep level of at least PLAN_KEEP.
	(The 'set up' button of the notes keeps ROUTE_KEEP, a hand-set export usually 0.)"""
	return city.isExport(iYield) and city.getMaintainLevel(iYield) >= PLAN_KEEP


def planModules(player, city, capital, iConfirmed):
	"""Ticks of the four modules: the player's choice of this session, else what the colony does now
	(so confirming without touching a box never switches something off by surprise)."""
	iCity = city.getID()
	if g_modules.has_key(iCity):
		return g_modules[iCity]
	mods = list(MODULE_DEFAULT)
	bSatellite = capital is not None and capital.getID() != iCity
	try:
		for iYield in supplyGoods(player, city, capital):
			if city.isImport(iYield):
				mods[MOD_SUPPLY] = True
				break
	except:
		pass
	if iConfirmed >= 0:
		mods[MOD_BUILD] = city.isProductionAutomated()
		state = citizenState(city)
		if state is not None and (state[0] or state[1]):
			mods[MOD_CITIZENS] = state[0]
		if bSatellite:
			noHub = typeList(PLAN_NO_HUB)
			bExport = False
			for iYield in range(YieldTypes.NUM_YIELD_TYPES):
				if hubYield(iYield, noHub) and isPlanExport(city, iYield):
					bExport = True
					break
			# nothing exported yet can also mean no surplus yet: then the default stays
			if bExport:
				mods[MOD_EXPORT] = True
	return mods


def minForest(city, iRole, iConfirmed):
	"""Forest fields the colony keeps, as the DLL rule (CyCity.getCasualMinForest: 5, or 9 for a forest city,
	at most half of the land fields). The DLL counts the confirmed role; for another role shown on the card
	its cap of half the land fields is used when the DLL value shows it. Older DLL: the plain numbers."""
	iBase = PLAN_MIN_FOREST
	if iRole == ROLE_FOREST:
		iBase = PLAN_MIN_FOREST_ROLE
	iDll = cityInt(city, "getCasualMinForest", -1)
	if iDll < 0:
		return iBase
	if iRole == iConfirmed:
		return iDll
	iDllBase = PLAN_MIN_FOREST
	if iConfirmed == ROLE_FOREST:
		iDllBase = PLAN_MIN_FOREST_ROLE
	if iDll < iDllBase:
		# capped by half the land fields
		return min(iBase, iDll)
	return iBase


def unusedSpecials(city, iPlayer, iForest, iMinForest):
	"""Names of the bonus resources under forest nobody works because the colony has no forest to spare (ENTWURF 6.5
	point 2: at or below the minimum forest the pioneers clear nothing). Each resource once, in plot order."""
	names = []
	if iForest < 1 or iForest > iMinForest or city.getPopulation() < PLAN_FOREST_MIN_POP:
		return names
	goods = [iYield for iYield in typeList(PLAN_SPECIAL_YIELDS) if casualYieldValue(iYield) > 0]
	for iIndex in range(gc.getNUM_CITY_PLOTS()):
		pPlot = city.getCityIndexPlot(iIndex)
		if not pPlot or pPlot.isNone():
			continue
		# the bonus first: nearly every field ends here
		iBonus = pPlot.getBonusType()
		iFeature = pPlot.getFeatureType()
		if iBonus < 0 or iFeature < 0 or pPlot.isWater() or pPlot.getOwner() != iPlayer or pPlot.isBeingWorked():
			continue
		info = gc.getBonusInfo(iBonus)
		# a bonus that exists only with the forest gains nothing from clearing
		if not info.isTerrain(pPlot.getTerrainType()):
			continue
		if len([iYield for iYield in goods if info.getYieldChange(iYield) > 0]) == 0:
			continue
		if pPlot.calculateNatureYield(YieldTypes.YIELD_LUMBER, TeamTypes.NO_TEAM, False) < PLAN_FOREST_LUMBER:
			continue
		working = pPlot.getWorkingCity()
		if not working or working.isNone() or working.getID() != city.getID():
			continue
		# a pioneer is already clearing it
		bClearing = False
		for i in range(pPlot.getNumUnits()):
			unit = pPlot.getUnit(i)
			if unit and not unit.isNone() and unit.getBuildType() >= 0 and gc.getBuildInfo(unit.getBuildType()).isFeatureRemove(iFeature):
				bClearing = True
				break
		szName = info.getDescription()
		if not bClearing and szName not in names:
			names.append(szName)
	return names


def cityPlan(player, iPlayer, city, capital, iWagons, iSatellites, iShips):
	"""Plan card data of one colony (dict)."""
	iCity = city.getID()
	plan = {}
	plan["id"] = iCity
	plan["name"] = city.getName()
	plan["size"] = city.getPopulation()
	plan["capital"] = capital is not None and capital.getID() == iCity
	plan["ok"] = planDllReady(city)
	plan["confirmed"] = -1
	plan["suggested"] = -1
	plan["dllRole"] = -1
	plan["role"] = -1
	plan["main"] = -1
	plan["modules"] = list(MODULE_DEFAULT)
	plan["missing"] = []
	plan["next"] = []
	plan["triggers"] = []
	plan["running"] = False
	plan["tools"] = None
	plan["unused"] = []
	if not plan["ok"]:
		return plan

	iConfirmed = cityInt(city, "getCasualRole", -1)
	iSuggested = cityInt(city, "getCasualSuggestedRole", -1)
	iDllRole = iSuggested
	if iConfirmed >= 0:
		iDllRole = iConfirmed
	if g_roleChoice.has_key(iCity) and g_roleChoice[iCity] == iConfirmed:
		# the choice arrived in the game
		del g_roleChoice[iCity]
	iRole = iDllRole
	if g_roleChoice.has_key(iCity):
		iRole = g_roleChoice[iCity]
	plan["confirmed"] = iConfirmed
	plan["suggested"] = iSuggested
	plan["dllRole"] = iDllRole
	plan["role"] = iRole
	if iRole == iDllRole:
		plan["main"] = cityInt(city, "getCasualMainYield", -1)
	plan["modules"] = planModules(player, city, capital, iConfirmed)

	# prerequisites, each with the way to get it
	missing = plan["missing"]
	if not plan["capital"] and capital is not None:
		iNeed = (iSatellites + 1) / 2
		if iWagons < iNeed:
			offer = wagonOffer(player, city, capital)
			if offer is None:
				missing.append(text("TXT_KEY_CASUAL_CARD_NEED_WAGON_NOWHERE", (iWagons, iNeed)))
			else:
				missing.append(text("TXT_KEY_CASUAL_CARD_NEED_WAGON", (iWagons, iNeed, offer[0], offer[1], offer[2], offer[3])))
		iLink = linkState(iPlayer, city, capital)
		if iLink == LINK_FAR:
			iDist = stepDistance(city.getX(), city.getY(), capital.getX(), capital.getY())
			missing.append(text("TXT_KEY_CASUAL_CARD_NEED_LINK_FAR", (capital.getName(), iDist, PLAN_LINK_MAX)))
		elif iLink != LINK_OK:
			missing.append(text("TXT_KEY_CASUAL_CARD_NEED_LINK", (capital.getName(),)))
	if plan["capital"] and iShips <= 0:
		missing.append(text("TXT_KEY_CASUAL_CARD_NEED_SHIP", ()))
	iMinForest = minForest(city, iRole, iConfirmed)
	iForest = cityInt(city, "getCasualForestPlots", -1)
	if iForest >= 0 and iForest < iMinForest:
		missing.append(text("TXT_KEY_CASUAL_CARD_NEED_FOREST", (iForest, iMinForest)))
	try:
		plan["unused"] = unusedSpecials(city, iPlayer, iForest, iMinForest)
	except:
		# only an information: never lose the card over it
		CvUtil.pyPrint("Casual plan card: special fields failed")

	# next buildings of the role (the list belongs to the game's role, not to a role picked here)
	iNewBuilding = -1
	iTools = int(YieldTypes.YIELD_TOOLS)
	iToolsNeed = 0
	if iRole == iDllRole:
		for iBuilding in roleBuildings(player, city):
			if city.isHasBuilding(iBuilding):
				continue
			if len(plan["next"]) < 3:
				plan["next"].append(gc.getBuildingInfo(iBuilding).getDescription())
				if iTools >= 0:
					iToolsNeed += buildingTools(player, iBuilding, iTools)
			if iNewBuilding < 0 and city.getProductionBuilding() != iBuilding and city.canConstruct(iBuilding, False, False, False):
				iNewBuilding = iBuilding
	# tools for those buildings: what this colony has, and the capital that buys them in Europe
	if iToolsNeed > 0:
		iCapitalTools = -1
		szCapital = u""
		if capital is not None and not plan["capital"]:
			iCapitalTools = capital.getYieldStored(iTools)
			szCapital = capital.getName()
		plan["tools"] = (iToolsNeed, city.getYieldStored(iTools), iCapitalTools, szCapital)

	# reasons for a new proposal (only for a confirmed plan)
	if iConfirmed >= 0:
		triggers = plan["triggers"]
		if iNewBuilding >= 0 and not city.isProductionAutomated():
			triggers.append(text("TXT_KEY_CASUAL_CARD_T_BUILD", (gc.getBuildingInfo(iNewBuilding).getDescription(),)))
		# the storage is shared by all goods: the total counts
		(iTotal, iCapacity) = storageUse(city)
		if iCapacity > 0 and iTotal * 100 > iCapacity * PLAN_STORAGE_PCT:
			triggers.append(text("TXT_KEY_CASUAL_CARD_T_STORAGE", (iTotal, iCapacity)))
		# a good that came up after confirming (cigars once the workshop runs): pick it up too
		if iRole == iConfirmed and plan["modules"][MOD_EXPORT] and not plan["capital"] and capital is not None:
			newGoods = newExports(player, city, capital, plan)
			if len(newGoods) > 0:
				szGoods = u", ".join([gc.getYieldInfo(iYield).getDescription() for iYield in newGoods[:3]])
				triggers.append(text("TXT_KEY_CASUAL_CARD_T_PICKUP", (szGoods,)))
		if city.foodDifference() < 0:
			triggers.append(text("TXT_KEY_CASUAL_CARD_T_FOOD", ()))
		if enemyNear(city, iPlayer, 2):
			triggers.append(text("TXT_KEY_CASUAL_CARD_T_ENEMY", ()))
		if len(missing) > 0:
			triggers.append(text("TXT_KEY_CASUAL_CARD_T_MISSING", ()))
		# 0.24: a mining town that mines nothing any more (silver exhausted)
		if iConfirmed == ROLE_MINING and iRole == iConfirmed and iSuggested >= 0 and iSuggested != iConfirmed and city.getPopulation() >= 3:
			iMined = 0
			for iYield in typeList(["YIELD_GOLD", "YIELD_FUR", "YIELD_ORE"]):
				iMined += yieldMade(city, iYield)
			if iMined <= 0:
				triggers.append(text("TXT_KEY_CASUAL_CARD_T_ROLE", (roleName(iSuggested),)))
		plan["running"] = len(triggers) == 0 and iRole == iConfirmed
	return plan


def collectPlans(iPlayer):
	"""Plan cards of all own colonies, the capital first."""
	player = gc.getPlayer(iPlayer)
	capital = validCapital(player)
	iWagons = 0
	for iClass in typeList(GUIDE_WAGONS):
		iWagons += player.getUnitClassCount(iClass)
	iShips = countShips(player)
	iSatellites = max(0, player.getNumCities() - 1)
	plans = []
	(city, iter) = player.firstCity(False)
	while city:
		if not city.isNone():
			try:
				plan = cityPlan(player, iPlayer, city, capital, iWagons, iSatellites, iShips)
				if plan["capital"]:
					plans.insert(0, plan)
				else:
					plans.append(plan)
			except:
				CvUtil.pyPrint("Casual plan card failed")
		(city, iter) = player.nextCity(iter, False)
	return plans


def addTask(tasks, sent, command):
	"""Queue a game command (iCity, task, data1, data2, option, alt, shift, ctrl) once per click
	(several colonies may ask the capital for the same good). None is ignored."""
	if command is None:
		return
	key = (command[0], int(command[1]), command[2], command[3], command[4], command[5], command[6], command[7])
	if sent.has_key(key):
		return
	sent[key] = 1
	tasks.append(command)


def simpleTask(iCity, eTask, iData1, iData2):
	return (iCity, eTask, iData1, iData2, False, False, False, False)


def importTask(city, iYield, bOn):
	"""Command that switches the plan's import of one good on or off; None when nothing changes.
	On: import + feeder service (TASK_YIELD_TRADEROUTE): wagons come while the stock is below 50 and fill up to 100
	(more when the build list needs more of it). Off: only the import goes; export flag, keep level and the
	player's own import limit stay. The game offers no getter for 'auto export', which TASK_YIELD_TRADEROUTE also sets:
	it is sent as off, so only goods the plan imports are ever sent this way."""
	iCity = city.getID()
	bKnown = hasattr(city, "isImportFeeder") and hasattr(city, "getImportsLimit")
	bExport = city.isExport(iYield)
	if bOn:
		iLimit = PLAN_IMPORT_LIMIT
		if hasattr(city, "getAutoMaintainThreshold"):
			# the feeder threshold also holds what the build queue needs (tools for a building): deliver that much
			iThreshold = city.getAutoMaintainThreshold(iYield)
			if iThreshold > city.getMaintainLevel(iYield):
				iLimit = max(iLimit, iThreshold)
		if bKnown and city.isImport(iYield) and city.isImportFeeder(iYield) and city.getMaintainLevel(iYield) == PLAN_IMPORT_LEVEL and city.getImportsLimit(iYield) == iLimit:
			return None
		# data2 packs two 16-bit values (NetworkDataTradeRouteInts): import limit low, keep level high
		# option = import, alt = export, shift = feeder service, ctrl = auto export
		return (iCity, TaskTypes.TASK_YIELD_TRADEROUTE, iYield, iLimit + PLAN_IMPORT_LEVEL * 65536, True, bExport, True, False)
	if not city.isImport(iYield):
		return None
	if not bKnown or not city.isImportFeeder(iYield):
		return simpleTask(iCity, TaskTypes.TASK_YIELD_IMPORT, iYield, 0)
	# feeder service on: import and feeder go off together; the plan's own level and limit are cleared
	iLevel = city.getMaintainLevel(iYield)
	iLimit = city.getImportsLimit(iYield)
	if iLevel == PLAN_IMPORT_LEVEL:
		iLevel = 0
		iLimit = 0
	return (iCity, TaskTypes.TASK_YIELD_TRADEROUTE, iYield, iLimit + iLevel * 65536, False, bExport, False, False)


def tradeTasks(player, city, capital, plan, sent):
	"""Import/export/level changes of the hub model (ENTWURF 6.4 and 5.7); only what differs from now.
	An unticked module switches off what it looks after, and nothing else."""
	tasks = []
	mods = plan["modules"]
	iCity = city.getID()
	bSatellite = capital is not None and capital.getID() != iCity
	noHub = typeList(PLAN_NO_HUB)
	iTools = int(YieldTypes.YIELD_TOOLS)
	netList = list(city.calculateNetYieldList())

	# supply: inputs of the role buildings, tools for the build list
	needs = []
	if mods[MOD_SUPPLY]:
		inputs = []
		if plan["role"] == plan["dllRole"]:
			inputs = roleInputs(city, roleBuildings(player, city))
		for iYield in inputs:
			if iYield in noHub or not gc.getYieldInfo(iYield).isCargo() or city.isExport(iYield):
				continue
			iMade = yieldMade(city, iYield)
			iUsed = yieldUsed(city, iYield)
			# the colony makes 90 % of what it uses itself: nothing to bring (ENTWURF 5.7)
			if iUsed > 0 and iMade * 10 >= iUsed * 9:
				continue
			if iUsed <= 0 and iMade > 0:
				continue
			needs.append(iYield)
		if mods[MOD_BUILD] and bSatellite and iTools >= 0 and not city.isExport(iTools):
			needs.append(iTools)
		for iYield in needs:
			addTask(tasks, sent, importTask(city, iYield, True))
		# tools come from the capital (bought in Europe); it keeps enough for its own build list
		if iTools >= 0 and iTools in needs and bSatellite and not capital.isImport(iTools):
			if not capital.isExport(iTools):
				addTask(tasks, sent, simpleTask(capital.getID(), TaskTypes.TASK_YIELD_EXPORT, iTools, 1))
			if capital.getMaintainLevel(iTools) < PLAN_CAPITAL_TOOLS:
				addTask(tasks, sent, simpleTask(capital.getID(), TaskTypes.TASK_YIELD_LEVEL, iTools, PLAN_CAPITAL_TOOLS))
	else:
		# supply off: the imports of the goods it looks after go; the capital's tools export stays (other colonies may use it)
		for iYield in supplyGoods(player, city, capital):
			addTask(tasks, sent, importTask(city, iYield, False))

	# pick up surplus: the colony exports what lies above its own need + 50, the capital imports it
	if mods[MOD_EXPORT] and bSatellite:
		for iYield in range(YieldTypes.NUM_YIELD_TYPES):
			if iYield in noHub or iYield in needs or not gc.getYieldInfo(iYield).isCargo():
				continue
			# never both ways, and never into a capital that ships the good on itself
			if city.isImport(iYield) or shippedOn(player, capital, iYield):
				continue
			iKeep = PLAN_KEEP + max(0, yieldUsed(city, iYield))
			if netList[iYield] <= 0 and city.getYieldStored(iYield) <= iKeep:
				continue
			if not city.isExport(iYield):
				addTask(tasks, sent, simpleTask(iCity, TaskTypes.TASK_YIELD_EXPORT, iYield, 1))
			if city.getMaintainLevel(iYield) != iKeep:
				addTask(tasks, sent, simpleTask(iCity, TaskTypes.TASK_YIELD_LEVEL, iYield, iKeep))
			if not capital.isImport(iYield):
				addTask(tasks, sent, simpleTask(capital.getID(), TaskTypes.TASK_YIELD_IMPORT, iYield, 1))
	elif bSatellite:
		# pick up off: the exports it set go (keep level >= 50); the capital's imports stay (other colonies may deliver)
		for iYield in range(YieldTypes.NUM_YIELD_TYPES):
			if hubYield(iYield, noHub) and isPlanExport(city, iYield):
				addTask(tasks, sent, simpleTask(iCity, TaskTypes.TASK_YIELD_EXPORT, iYield, 0))
	return tasks


def newExports(player, city, capital, plan):
	"""Goods 'pick up surplus' would start to move now but does not yet (export here or import in the capital missing).
	Only these count: keep levels move with the colony's own use and would ask for a new proposal all the time."""
	goods = []
	try:
		tasks = tradeTasks(player, city, capital, plan, {})
	except:
		return goods
	iCity = city.getID()
	iCapital = capital.getID()
	for (iTarget, eTask, iData1, iData2, bOption, bAlt, bShift, bCtrl) in tasks:
		bNew = False
		if iTarget == iCity and eTask == TaskTypes.TASK_YIELD_EXPORT and iData2 == 1:
			bNew = True
		elif iTarget == iCapital and eTask == TaskTypes.TASK_YIELD_IMPORT and iData2 == 1:
			bNew = True
		if bNew and iData1 not in goods:
			goods.append(iData1)
	return goods


def confirmPlan(plan, sent):
	"""Send the plan of one colony as synced city tasks; True when it was sent."""
	if not plan["ok"] or plan["role"] < 0 or plan["role"] >= NUM_ROLES:
		return False
	emph = roleEmphasizeIds()
	if emph is None:
		return False
	iPlayer = gc.getGame().getActivePlayer()
	if iPlayer < 0:
		return False
	player = gc.getPlayer(iPlayer)
	# the colony may have been lost since the card was drawn: only own colonies get commands
	city = player.getCity(plan["id"])
	if city is None or city.isNone() or city.getOwner() != iPlayer:
		return False
	capital = validCapital(player)
	iCity = city.getID()
	iRole = plan["role"]
	mods = plan["modules"]

	# build the whole command list first: an error must not leave half a plan behind
	commands = []
	# the three other role switches off first, then the role on
	for k in range(NUM_ROLES):
		if k != iRole and city.AI_isEmphasize(emph[k]):
			commands.append((iCity, TaskTypes.TASK_SET_EMPHASIZE, emph[k], 0, False, False, False, False))
	if not city.AI_isEmphasize(emph[iRole]):
		commands.append((iCity, TaskTypes.TASK_SET_EMPHASIZE, emph[iRole], 0, True, False, False, False))
	# citizens: on frees every citizen for the automatic placement, off locks every citizen in his current job
	# (TASK_SET_ALL_CITIZENS_AUTOMATED, data1 1/0); sent only when it changes something
	state = citizenState(city)
	if mods[MOD_CITIZENS]:
		if state is None or state[1]:
			commands.append(simpleTask(iCity, TaskTypes.TASK_SET_ALL_CITIZENS_AUTOMATED, 1, 0))
	elif state is None or state[0]:
		commands.append(simpleTask(iCity, TaskTypes.TASK_SET_ALL_CITIZENS_AUTOMATED, 0, 0))
	# build list on or off; never with the modifiers that clear the build queue
	bBuild = mods[MOD_BUILD]
	if bBuild != city.isProductionAutomated():
		commands.append((iCity, TaskTypes.TASK_SET_AUTOMATED_PRODUCTION, 0, 0, bBuild, False, False, False))
	commands.extend(tradeTasks(player, city, capital, plan, sent))

	for (iTarget, eTask, iData1, iData2, bOption, bAlt, bShift, bCtrl) in commands:
		CyMessageControl().sendDoTask(iTarget, eTask, iData1, iData2, bOption, bAlt, bShift, bCtrl)
	g_sentTurn[iCity] = gc.getGame().getGameTurn()
	# the card keeps showing what was sent (this computer only)
	g_modules[iCity] = list(mods)
	return True


def findPlan(iCity):
	for plan in g_plans:
		if plan["id"] == iCity:
			return plan
	return None


def selectShip(iUnit):
	"""Select the active player's ship and centre the map on it (no move order: Europe trips stay manual)."""
	iPlayer = gc.getGame().getActivePlayer()
	if iPlayer < 0 or iUnit < 0:
		return
	try:
		unit = gc.getPlayer(iPlayer).getUnit(iUnit)
		if unit is None or unit.isNone() or unit.getOwner() != iPlayer or unit.getX() < 0:
			return
		if hasattr(CyInterface(), "selectUnit"):
			CyInterface().selectUnit(unit, True, False, False)
		CyCamera().JustLookAtPlot(unit.plot())
	except:
		CvUtil.pyPrint("Casual decisions: selecting the ship failed")


def lookAtCity(iCity):
	iPlayer = gc.getGame().getActivePlayer()
	if iPlayer < 0 or iCity < 0:
		return
	city = gc.getPlayer(iPlayer).getCity(iCity)
	if city is not None and not city.isNone() and city.getOwner() == iPlayer:
		CyCamera().JustLookAtPlot(city.plot())


def openCardId(plans):
	"""City whose card is shown open: the player's choice, else the first one that needs attention."""
	if g_iCardOpen is not None:
		return g_iCardOpen
	iTurn = gc.getGame().getGameTurn()
	for plan in plans:
		iCity = plan["id"]
		if g_sentTurn.has_key(iCity) and g_sentTurn[iCity] == iTurn:
			continue
		if plan["ok"] and not plan["running"]:
			return iCity
	return -1


def planStatus(plan):
	"""(status text, colour) of a card: suggestion, own choice, running, please check."""
	if not plan["ok"]:
		return (text("TXT_KEY_CASUAL_CARD_ST_OLD", ()), u"<color=170,170,170>")
	if plan["role"] < 0:
		return (text("TXT_KEY_CASUAL_CARD_ST_NOROLE", ()), u"<color=230,230,230>")
	szRole = roleText(plan["role"], plan["main"])
	if plan["confirmed"] >= 0 and plan["role"] == plan["confirmed"]:
		if plan["running"]:
			return (text("TXT_KEY_CASUAL_CARD_ST_RUNNING", (szRole,)), u"<color=120,230,120>")
		return (text("TXT_KEY_CASUAL_CARD_ST_CHECK", (szRole,)), u"<color=255,170,40>")
	if plan["role"] != plan["suggested"]:
		return (text("TXT_KEY_CASUAL_CARD_ST_CHOICE", (szRole,)), u"<color=230,230,230>")
	return (text("TXT_KEY_CASUAL_CARD_ST_SUGGEST", (szRole,)), u"<color=230,230,230>")


def cardAction(szAction, iCity, iArg, szHelp):
	g_cardActions.append((szAction, iCity, iArg, szHelp))
	return len(g_cardActions) - 1


def cityRows(plans, iOpen, iTx, iRx):
	"""Rows of the plan section; a row is a list of (x, justify, markup, data1, data2)."""
	del g_cardActions[:]
	rows = []
	iInner = iRx - iTx
	iChars = max(20, (iInner - 20) / 8)
	iSmallChars = max(24, (iInner - 20) / 7)
	iHalfChars = max(8, (iInner / 2 - 30) / 8)
	bAnyOk = False
	for plan in plans:
		iCity = plan["id"]
		if plan["ok"] and plan["role"] >= 0:
			bAnyOk = True
		(szStatus, szColor) = planStatus(plan)
		szHead = text("TXT_KEY_CASUAL_CARD_HEAD", (plan["name"], plan["size"], szStatus))
		iA = cardAction("open", iCity, 0, szColor + szHead + u"</color>\n" + text("TXT_KEY_CASUAL_CARD_OPEN_HELP", ()))
		if iCity != iOpen:
			# closed card: one line
			rows.append([(iTx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=3>" + szColor + u"[+] " + cut(szHead, iChars - 4) + u"</color></font>", DASH_CARD, iA)])
			continue
		# open card: name and size, then the role (wrapped, at most two lines)
		szOpen = text("TXT_KEY_CASUAL_CARD_HEAD_OPEN", (plan["name"], plan["size"]))
		rows.append([(iTx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=3><color=255,255,255>[-] " + cut(szOpen, iChars - 4) + u"</color></font>", DASH_CARD, iA)])
		iIx = iTx + 18
		iLook = cardAction("look", iCity, 0, szStatus + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()))
		for szLine in wrapText(szStatus, iSmallChars - 2)[:2]:
			rows.append([(iIx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=2>" + szColor + szLine + u"</color></font>", DASH_CARD, iLook)])
		if not plan["ok"]:
			szLine = text("TXT_KEY_CASUAL_CARD_OLD", ())
			rows.append([(iIx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=2><color=175,175,175>" + cut(szLine, iSmallChars - 2) + u"</color></font>", DASH_CARD, cardAction("look", iCity, 0, szLine))])
			continue
		# the four modules, two per row
		mods = plan["modules"]
		for iRow in range(2):
			row = []
			for iCol in range(2):
				iMod = 2 * iRow + iCol
				szBox = u"<color=200,200,200>[  ]</color> "
				if mods[iMod]:
					szBox = u"<color=120,230,120>[x]</color> "
				szLabel = cut(text(MODULE_KEYS[iMod], ()), iHalfChars)
				iA = cardAction("module", iCity, iMod, text(MODULE_KEYS[iMod] + "_HELP", (automateName(),)))
				row.append((iIx + iCol * (iInner - 18) / 2, CvUtil.FONT_LEFT_JUSTIFY, u"<font=3>" + szBox + szLabel + u"</font>", DASH_CARD, iA))
			rows.append(row)
		# missing prerequisites with the way to get them
		for szMissing in plan["missing"][:3]:
			szLine = text("TXT_KEY_CASUAL_CARD_MISSING", (szMissing,))
			iA = cardAction("look", iCity, 0, szLine + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()))
			rows.append([(iIx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=2><color=255,170,40>" + cut(szLine, iSmallChars - 2) + u"</color></font>", DASH_CARD, iA)])
		if len(plan["next"]) > 0:
			szLine = text("TXT_KEY_CASUAL_CARD_NEXT", (u", ".join(plan["next"]),))
			iA = cardAction("look", iCity, 0, szLine + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()))
			rows.append([(iIx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=2><color=175,175,175>" + cut(szLine, iSmallChars - 2) + u"</color></font>", DASH_CARD, iA)])
		if plan["tools"] is not None:
			(iNeed, iHere, iCapitalTools, szCapital) = plan["tools"]
			if iCapitalTools >= 0:
				szLine = text("TXT_KEY_CASUAL_CARD_TOOLS_SAT", (iNeed, iHere, szCapital, iCapitalTools))
				iHave = iHere + iCapitalTools
			else:
				szLine = text("TXT_KEY_CASUAL_CARD_TOOLS", (iNeed, iHere))
				iHave = iHere
			szColor = u"<color=175,175,175>"
			szHelp = szLine
			if iHave < iNeed:
				# short: the advice first, so it stays visible when the line is cut
				szHelp = text("TXT_KEY_CASUAL_CARD_TOOLS_BUY", (iNeed, iHave)) + u"\n" + szLine
				szLine = text("TXT_KEY_CASUAL_CARD_TOOLS_BUY", (iNeed, iHave))
				szColor = u"<color=255,170,40>"
			iA = cardAction("look", iCity, 0, szHelp + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()))
			rows.append([(iIx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=2>" + szColor + cut(szLine, iSmallChars - 2) + u"</color></font>", DASH_CARD, iA)])
		# special fields that stay under forest: information only, it does not ask for a new proposal
		if len(plan["unused"]) > 0:
			szNames = u", ".join(plan["unused"])
			szLine = text("TXT_KEY_CASUAL_CARD_UNUSED", (szNames,))
			iA = cardAction("look", iCity, 0, szLine + u"\n" + text("TXT_KEY_CASUAL_CARD_UNUSED_HELP", ()) + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()))
			rows.append([(iIx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=2><color=175,175,175>" + cut(szLine, iSmallChars - 2) + u"</color></font>", DASH_CARD, iA)])
		# goods move on wagons and ships with full transport automation; name the button as the game does
		if plan["capital"] or mods[MOD_EXPORT] or mods[MOD_SUPPLY]:
			szLine = text("TXT_KEY_CASUAL_CARD_TRANSPORT", (automateName(),))
			iA = cardAction("look", iCity, 0, szLine)
			rows.append([(iIx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=2><color=175,175,175>" + cut(szLine, iSmallChars - 2) + u"</color></font>", DASH_CARD, iA)])
		if plan["confirmed"] >= 0 and len(plan["triggers"]) > 0:
			szLine = text("TXT_KEY_CASUAL_CARD_WHY_NEW", (u", ".join(plan["triggers"]),))
			iA = cardAction("look", iCity, 0, szLine + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ()))
			rows.append([(iIx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=2><color=255,220,120>" + cut(szLine, iSmallChars - 2) + u"</color></font>", DASH_CARD, iA)])
		# buttons
		szConfirmColor = u"<color=120,230,120>"
		if plan["role"] < 0:
			szConfirmColor = u"<color=150,150,150>"
		iNextRole = (plan["role"] + 1) % NUM_ROLES
		row = []
		iA = cardAction("confirm", iCity, 0, text("TXT_KEY_CASUAL_CARD_CONFIRM_HELP", ()))
		row.append((iIx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=3>" + szConfirmColor + u"[ " + cut(text("TXT_KEY_CASUAL_CARD_CONFIRM", ()), iHalfChars + 2) + u" ]</color></font>", DASH_CARD, iA))
		iA = cardAction("role", iCity, 0, text("TXT_KEY_CASUAL_CARD_CHANGE_HELP", (roleName(iNextRole),)))
		row.append((iRx, CvUtil.FONT_RIGHT_JUSTIFY, u"<font=3><color=255,220,120>[ " + cut(text("TXT_KEY_CASUAL_CARD_CHANGE", ()), iHalfChars) + u" ]</color></font>", DASH_CARD, iA))
		rows.append(row)
	if bAnyOk:
		iA = cardAction("all", -1, 0, text("TXT_KEY_CASUAL_CARD_ALL_HELP", ()))
		rows.append([(iTx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=3><color=120,230,120>[ " + cut(text("TXT_KEY_CASUAL_CARD_ALL", ()), iChars - 4) + u" ]</color></font>", DASH_CARD, iA)])
	return rows


def cardClick(action):
	"""Click on a plan card; True when the panel must be redrawn."""
	global g_iCardOpen
	(szAction, iCity, iArg, szHelp) = action
	if szAction == "open":
		if g_iCardShown == iCity:
			g_iCardOpen = -1
		else:
			g_iCardOpen = iCity
			lookAtCity(iCity)
		return True
	if szAction == "look":
		lookAtCity(iCity)
		return False
	if szAction == "all":
		sent = {}
		for plan in g_plans:
			if plan["ok"] and plan["role"] >= 0:
				try:
					confirmPlan(plan, sent)
				except:
					CvUtil.pyPrint("Casual plan: confirming a colony failed")
		g_iCardOpen = None
		return True
	plan = findPlan(iCity)
	if plan is None:
		return True
	if szAction == "module" and 0 <= iArg < len(MODULE_DEFAULT):
		mods = list(plan["modules"])
		mods[iArg] = not mods[iArg]
		g_modules[iCity] = mods
		return True
	if szAction == "role":
		g_roleChoice[iCity] = (plan["role"] + 1) % NUM_ROLES
		return True
	if szAction == "confirm":
		if confirmPlan(plan, {}):
			# the next card that needs attention opens by itself
			g_iCardOpen = None
		return True
	return False


## decisions: at most DECIDE_MAX lines, one sentence each with its reason

def casualYieldValue(iYield):
	"""Gold per unit x100 from the profit model, or 0 without the new DLL."""
	game = gc.getGame()
	if not hasattr(game, "getCasualYieldValue"):
		return 0
	try:
		return game.getCasualYieldValue(iYield)
	except:
		return 0


def decideOverflow(iPlayer, player, capital):
	"""The colony whose shared storage is fullest (from 90 percent on), with the good that fills it most."""
	best = None
	iBest = DECIDE_OVERFLOW_PCT * 100
	(city, iter) = player.firstCity(False)
	while city:
		if not city.isNone():
			(iTotal, iCapacity) = storageUse(city)
			if iCapacity > 0 and iTotal * 10000 / iCapacity >= iBest:
				iMost = -1
				iMostStored = 0
				for iYield in range(YieldTypes.NUM_YIELD_TYPES):
					info = gc.getYieldInfo(iYield)
					if not info.isCargo() or info.isIgnoredForStorageCapacity():
						continue
					if city.getYieldStored(iYield) > iMostStored:
						iMostStored = city.getYieldStored(iYield)
						iMost = iYield
				if iMost >= 0:
					iBest = iTotal * 10000 / iCapacity + 1
					best = (text("TXT_KEY_CASUAL_DECIDE_OVERFLOW_LINE", (city.getName(),)) + u"\n" + text("TXT_KEY_CASUAL_DECIDE_OVERFLOW", (city.getName(), gc.getYieldInfo(iMost).getDescription(), iTotal, iCapacity)), city.getX(), city.getY())
		(city, iter) = player.nextCity(iter, False)
	return best


def cargoHoldSize():
	iHoldSize = 100
	try:
		if gc.getGame().getCargoYieldCapacity() > 0:
			iHoldSize = gc.getGame().getCargoYieldCapacity()
	except:
		pass
	return iHoldSize


def cargoValue(player, city, iHolds):
	"""Gold a load of iHolds holds from this colony brings in Europe at today's price, after tax: the best goods,
	one cargo hold each (a hold takes up to getCargoYieldCapacity of one good). 0 when the king does not trade."""
	iParent = player.getParent()
	if iParent == PlayerTypes.NO_PLAYER or iHolds <= 0:
		return 0
	europe = gc.getPlayer(iParent)
	iHoldSize = cargoHoldSize()
	skip = typeList(DECIDE_CARGO_SKIP)
	loads = []
	for iYield in range(YieldTypes.NUM_YIELD_TYPES):
		if iYield in skip or not gc.getYieldInfo(iYield).isCargo():
			continue
		# boycotted goods cannot be sold in Europe
		if not player.isYieldEuropeTradable(iYield):
			continue
		iStored = city.getYieldStored(iYield)
		# the king's buying price is what the player gets (as in the Europe screen)
		iPrice = europe.getYieldBuyPrice(iYield)
		while iStored > 0 and iPrice > 0:
			iAmount = min(iStored, iHoldSize)
			loads.append(iAmount * iPrice)
			iStored -= iAmount
	loads.sort()
	loads.reverse()
	iValue = 0
	for iLoad in loads[:iHolds]:
		iValue += iLoad
	return iValue * (100 - player.getTaxRate()) / 100


def biggestHolds(player):
	iHolds = 0
	(unit, iter) = player.firstUnit()
	while unit:
		if not unit.isNone() and unit.getDomainType() == DomainTypes.DOMAIN_SEA and unit.cargoSpace() > iHolds:
			iHolds = unit.cargoSpace()
		(unit, iter) = player.nextUnit(iter)
	return iHolds


def autoEuropeShip(unit):
	"""0.24: the ship sails to Europe and back on its own."""
	try:
		group = unit.getGroup()
		return not group.isNone() and hasattr(group, "hasCasualEuropeRoute") and group.hasCasualEuropeRoute()
	except:
		return False


def autoEuropeCity(city):
	"""0.24: a ship carries goods from this colony to Europe on its own."""
	return bool(cityInt(city, "hasCasualEuropeShip", False))


def europeNews(city):
	"""0.24: sentences about the crown order and an announced price change for goods in this colony, or ''."""
	szNews = u""
	game = gc.getGame()
	if not hasattr(game, "getCasualDynamics"):
		return szNews
	get = game.getCasualDynamics
	iTurn = game.getGameTurn()
	iYield = get(DYN_ORDER_YIELD, 0)
	if iYield >= 0 and city.getYieldStored(iYield) > 0 and get(DYN_ORDER_DELIVERED, 0) < get(DYN_ORDER_TARGET, 0):
		szNews += u"\n" + text("TXT_KEY_CASUAL_DECIDE_ORDER", (city.getYieldStored(iYield), gc.getYieldInfo(iYield).getDescription(), max(0, get(DYN_ORDER_END, 0) - iTurn)))
	iYield = get(DYN_MARKET_YIELD, 0)
	if iYield >= 0 and city.getYieldStored(iYield) > 0 and iTurn < get(DYN_MARKET_START, 0):
		szNews += u"\n" + text("TXT_KEY_CASUAL_DYN_SOON", (gc.getYieldInfo(iYield).getDescription(), u"%+d%%" % (get(DYN_MARKET_PERCENT, 0) - 100), get(DYN_MARKET_START, 0) - iTurn))
	return szNews


def decideCargo(iPlayer, player, capital):
	"""Value of one shipload from the capital at today's Europe price, after tax."""
	if capital is None or player.isInRevolution() or autoEuropeCity(capital):
		return None
	iHolds = biggestHolds(player)
	iValue = cargoValue(player, capital, iHolds)
	if iValue < DECIDE_CARGO_GOLD:
		return None
	return (text("TXT_KEY_CASUAL_DECIDE_CARGO_LINE", (capital.getName(), iValue)) + u"\n" + text("TXT_KEY_CASUAL_DECIDE_CARGO", (capital.getName(), iValue, iHolds)) + europeNews(capital), capital.getX(), capital.getY())


def shipIdle(unit):
	"""True when the ship waits for orders (not automated, no mission queued)."""
	try:
		group = unit.getGroup()
		if group.isNone():
			return True
		if group.readyToSelect(False):
			return True
		if hasattr(group, "isAutomated") and group.isAutomated():
			return False
		if hasattr(group, "getLengthMissionQueue"):
			return group.getLengthMissionQueue() <= 0
	except:
		pass
	return False


def decideSail(iPlayer, player, capital):
	"""Beginner who never sails (0.14): a port's storage is above PLAN_STORAGE_PCT or its goods bring
	DECIDE_SAIL_GOLD in Europe. With an idle own ship in the port or within DECIDE_SAIL_RANGE plots: load and sail
	(the click selects the ship; the trip itself stays manual). Else: where the nearest ship is.
	Returns (text, x, y, ship id or -1)."""
	if player.isInRevolution() or player.getParent() == PlayerTypes.NO_PLAYER:
		return None
	iMinWater = 0
	try:
		iMinWater = gc.getMIN_WATER_SIZE_FOR_OCEAN()
	except:
		pass
	ships = []
	iOffMap = 0
	(unit, iter) = player.firstUnit()
	while unit:
		if not unit.isNone() and unit.getDomainType() == DomainTypes.DOMAIN_SEA and unit.cargoSpace() > 0 and not autoEuropeShip(unit):
			if unit.getX() >= 0:
				ships.append(unit)
			else:
				iOffMap += 1
		(unit, iter) = player.nextUnit(iter)
	if len(ships) == 0 and iOffMap == 0:
		return None
	iHoldsMax = biggestHolds(player)
	best = None
	iBest = -1
	(city, iter) = player.firstCity(False)
	while city:
		if not city.isNone() and city.isCoastal(iMinWater) and not autoEuropeCity(city):
			(iTotal, iCapacity) = storageUse(city)
			bFull = iCapacity > 0 and iTotal * 100 > iCapacity * PLAN_STORAGE_PCT
			near = None
			iNear = 10000
			for ship in ships:
				iDist = stepDistance(ship.getX(), ship.getY(), city.getX(), city.getY())
				if iDist < iNear:
					iNear = iDist
					near = ship
			iHolds = iHoldsMax
			if near is not None and iNear <= DECIDE_SAIL_RANGE:
				iHolds = near.cargoSpace()
			iValue = cargoValue(player, city, iHolds)
			if (bFull or iValue >= DECIDE_SAIL_GOLD) and iValue > iBest:
				iBest = iValue
				best = (city, near, iNear, iValue, iTotal, iCapacity)
		(city, iter) = player.nextCity(iter, False)
	if best is None:
		return None
	(city, near, iNear, iValue, iTotal, iCapacity) = best
	szName = city.getName()
	idle = None
	for ship in ships:
		if stepDistance(ship.getX(), ship.getY(), city.getX(), city.getY()) <= DECIDE_SAIL_RANGE and shipIdle(ship):
			idle = ship
			break
	if idle is not None:
		return (text("TXT_KEY_CASUAL_DECIDE_SAIL_LINE", (szName, iValue)) + u"\n" + text("TXT_KEY_CASUAL_DECIDE_SAIL", (szName, iValue, iTotal, iCapacity, idle.getName())) + europeNews(city), idle.getX(), idle.getY(), idle.getID())
	if near is not None:
		szWhere = u"?"
		(colony, iDist) = nearestColony(player, near.getX(), near.getY())
		if colony is not None:
			szWhere = colony.getName()
		return (text("TXT_KEY_CASUAL_DECIDE_SAIL_LINE", (szName, iValue)) + u"\n" + text("TXT_KEY_CASUAL_DECIDE_SAIL_FAR", (szName, iValue, near.getName(), iNear, szWhere)) + europeNews(city), near.getX(), near.getY(), near.getID())
	return (text("TXT_KEY_CASUAL_DECIDE_SAIL_LINE", (szName, iValue)) + u"\n" + text("TXT_KEY_CASUAL_DECIDE_SAIL_EUROPE", (szName, iValue)) + europeNews(city), city.getX(), city.getY(), -1)


def decideSite(iPlayer, player, capital):
	game = gc.getGame()
	for szFunc in ("getCasualSiteCount", "getCasualSitePlot", "getCasualSiteRole", "getCasualSiteMainYield", "getCasualSiteValue"):
		if not hasattr(game, szFunc):
			return None
	for i in range(game.getCasualSiteCount(iPlayer)):
		plot = game.getCasualSitePlot(iPlayer, i)
		if plot is None or plot.isNone() or plot.isCity():
			continue
		if plot.getOwner() >= 0 and plot.getOwner() != iPlayer:
			continue
		(colony, iDist) = nearestColony(player, plot.getX(), plot.getY())
		if colony is None:
			return None
		iRole = game.getCasualSiteRole(iPlayer, i)
		iMain = game.getCasualSiteMainYield(iPlayer, i)
		iValue = game.getCasualSiteValue(iPlayer, i)
		# one short line on the panel (main good or role), the whole sentence in the tooltip
		if iMain >= 0:
			szLine = text("TXT_KEY_CASUAL_DECIDE_SITE_LINE", (gc.getYieldInfo(iMain).getDescription(), colony.getName(), iValue))
			szText = text("TXT_KEY_CASUAL_DECIDE_SITE", (iDist, colony.getName(), roleName(iRole), gc.getYieldInfo(iMain).getDescription(), iValue))
		else:
			szLine = text("TXT_KEY_CASUAL_DECIDE_SITE_LINE", (roleName(iRole), colony.getName(), iValue))
			szText = text("TXT_KEY_CASUAL_DECIDE_SITE_NOMAIN", (iDist, colony.getName(), roleName(iRole), iValue))
		szText = szLine + u"\n" + szText + siteForeignText(iPlayer, i) + settlerNeeds(player)
		return (szText, plot.getX(), plot.getY())
	return None


def siteForeignText(iPlayer, iSite):
	"""One sentence when fields of a planned site belong to natives (CyGame.getCasualSiteForeignPlots, newer DLL); else ""."""
	game = gc.getGame()
	if not hasattr(game, "getCasualSiteForeignPlots"):
		return u""
	try:
		iForeign = game.getCasualSiteForeignPlots(iPlayer, iSite)
	except:
		return u""
	if iForeign <= 0:
		return u""
	return u" " + text("TXT_KEY_CASUAL_DECIDE_SITE_FOREIGN", (iForeign,))


def guideSiteForeignText(iPlayer, szStep):
	"""siteForeignText of the square "show me" points at for FOUND / SECOND; "" for other steps or when unknown."""
	if szStep != "FOUND" and szStep != "SECOND":
		return u""
	plot = casualSitePlot(iPlayer, szStep == "FOUND")
	if plot is None:
		return u""
	game = gc.getGame()
	try:
		for i in range(game.getCasualSiteCount(iPlayer)):
			sitePlot = game.getCasualSitePlot(iPlayer, i)
			if sitePlot is not None and not sitePlot.isNone() and sitePlot.getX() == plot.getX() and sitePlot.getY() == plot.getY():
				return siteForeignText(iPlayer, i)
	except:
		pass
	return u""


def settlerNeeds(player):
	"""What is still missing for a settler (the equipment of the Settler job): the colony that lacks least,
	the missing amounts and what the horses and tools cost in Europe. Display only; "" if anything is unknown."""
	try:
		iSettler = int(ProfessionTypes.PROFESSION_SETTLER)
		needs = []
		for iYield in range(YieldTypes.NUM_YIELD_TYPES):
			iAmount = player.getYieldEquipmentAmount(iSettler, iYield)
			if iAmount > 0:
				needs.append((iYield, iAmount))
		if len(needs) == 0:
			return ""
		# a settler on the map already
		(unit, iter) = player.firstUnit()
		while unit:
			if not unit.isNone() and unit.getProfession() == iSettler and not unit.plot().isNone():
				return text("TXT_KEY_CASUAL_DECIDE_SITE_HAVE", ())
			(unit, iter) = player.nextUnit(iter)
		best = None
		iBestMissing = -1
		(city, iter) = player.firstCity(False)
		while city:
			iMissing = 0
			for (iYield, iAmount) in needs:
				iMissing += max(0, iAmount - city.getYieldStored(iYield))
			if best is None or iMissing < iBestMissing:
				best = city
				iBestMissing = iMissing
			(city, iter) = player.nextCity(iter, False)
		if best is None:
			return ""
		if iBestMissing <= 0:
			return text("TXT_KEY_CASUAL_DECIDE_SITE_READY", (best.getName(),))
		szNeeds = ""
		szMissing = ""
		iGold = 0
		europe = None
		if player.getParent() != PlayerTypes.NO_PLAYER:
			europe = gc.getPlayer(player.getParent())
		for (iYield, iAmount) in needs:
			szName = gc.getYieldInfo(iYield).getDescription()
			if szNeeds != "":
				szNeeds = szNeeds + ", "
			szNeeds = szNeeds + u"%d %s" % (iAmount, szName)
			iLack = iAmount - best.getYieldStored(iYield)
			if iLack > 0:
				if szMissing != "":
					szMissing = szMissing + ", "
				szMissing = szMissing + u"%d %s" % (iLack, szName)
				if europe is not None and iYield in (int(YieldTypes.YIELD_HORSES), int(YieldTypes.YIELD_TOOLS)):
					iGold += iLack * europe.getYieldSellPrice(iYield)
		szText = text("TXT_KEY_CASUAL_DECIDE_SITE_MISSING", (szNeeds, best.getName(), szMissing))
		if iGold > 0:
			szText = szText + text("TXT_KEY_CASUAL_DECIDE_SITE_BUY", (iGold,))
		return szText
	except:
		return ""


def decideExpert(iPlayer, player, capital):
	"""Expert for the main good of a colony where a non-expert does that job; the best gain per turn."""
	civ = gc.getCivilizationInfo(player.getCivilizationType())
	iColonist = UnitClassTypes.UNITCLASS_COLONIST
	best = None
	iBestGain = 0
	(city, iter) = player.firstCity(False)
	while city:
		if not city.isNone():
			iMain = cityInt(city, "getCasualMainYield", -1)
			if iMain == int(YieldTypes.YIELD_GOLD) and 0 <= silverTurns(city) <= DECIDE_SILVER_TURNS:
				iMain = -1
			iValue = 0
			if iMain >= 0:
				iValue = casualYieldValue(iMain)
			if iValue > 0:
				iWorkers = 0
				iExpertClass = -1
				for i in range(city.getPopulation()):
					unit = city.getPopulationUnitByIndex(i)
					if not unit or unit.isNone():
						continue
					iProfession = unit.getProfession()
					if not professionMakes(iProfession, iMain):
						continue
					iWorkers += 1
					iExpert = gc.getProfessionInfo(iProfession).LbD_getExpert()
					if iExpertClass < 0 and iExpert >= 0 and iExpert != iColonist and unit.getUnitClassType() != iExpert:
						iExpertClass = iExpert
				if iExpertClass >= 0 and iWorkers > 0:
					# an expert makes about twice what a colonist makes in that job
					iGain = max(1, yieldMade(city, iMain) / iWorkers) * iValue / 100
					iUnit = civ.getCivilizationUnits(iExpertClass)
					iPrice = -1
					szWhere = ""
					if iUnit >= 0:
						iPrice = player.getEuropeUnitBuyPrice(iUnit)
						# field experts that Europe does not sell (planters, miner, hunter): Africa sells them
						if iPrice <= 0 and gc.getUnitInfo(iUnit).getEuropeCost() < 0 and hasattr(player, "getAfricaUnitBuyPrice"):
							iPrice = player.getAfricaUnitBuyPrice(iUnit)
							szWhere = "_AFRICA"
					if iPrice > 0 and iGain > iBestGain:
						iBestGain = iGain
						szUnit = gc.getUnitInfo(iUnit).getDescription()
						best = (text("TXT_KEY_CASUAL_DECIDE_EXPERT_LINE" + szWhere, (szUnit, iGain)) + u"\n" + text("TXT_KEY_CASUAL_DECIDE_EXPERT" + szWhere, (szUnit, city.getName(), iPrice, iGain)), city.getX(), city.getY())
		(city, iter) = player.nextCity(iter, False)
	return best


def decideChain(iPlayer, player, capital):
	"""A colony sells its main good raw although a workshop could process it."""
	best = None
	iBestGain = 0
	(city, iter) = player.firstCity(False)
	while city:
		if not city.isNone():
			iMain = cityInt(city, "getCasualMainYield", -1)
			if iMain == int(YieldTypes.YIELD_GOLD) and 0 <= silverTurns(city) <= DECIDE_SILVER_TURNS:
				iMain = -1
			iOut = -1
			if iMain >= 0:
				iOut = chainOutput(iMain)
			iMade = 0
			if iOut >= 0:
				iMade = yieldMade(city, iMain)
			if iMade > 0:
				# special buildings whose workers process the main good
				specials = {}
				for iProfession in range(gc.getNumProfessionInfos()):
					info = gc.getProfessionInfo(iProfession)
					if not info.isCitizen() or info.getSpecialBuilding() < 0:
						continue
					for j in range(info.getNumYieldsConsumed()):
						if info.getYieldsConsumed(j) == iMain:
							specials[info.getSpecialBuilding()] = 1
				bHas = False
				iSuggest = -1
				for iBuilding in range(gc.getNumBuildingInfos()):
					if not specials.has_key(gc.getBuildingInfo(iBuilding).getSpecialBuildingType()):
						continue
					if city.isHasBuilding(iBuilding):
						bHas = True
						break
					if iSuggest < 0 and city.canConstruct(iBuilding, False, False, False):
						iSuggest = iBuilding
				if not bHas and iSuggest >= 0:
					iGain = min(iMade, DECIDE_CHAIN_MAX) * (casualYieldValue(iOut) - casualYieldValue(iMain)) / 100
					if iGain > iBestGain:
						iBestGain = iGain
						best = (text("TXT_KEY_CASUAL_DECIDE_CHAIN_LINE", (gc.getYieldInfo(iMain).getDescription(), iGain)) + u"\n" + text("TXT_KEY_CASUAL_DECIDE_CHAIN", (city.getName(), gc.getYieldInfo(iMain).getDescription(), gc.getBuildingInfo(iSuggest).getDescription(), gc.getYieldInfo(iOut).getDescription(), iGain)), city.getX(), city.getY())
		(city, iter) = player.nextCity(iter, False)
	return best


def collectDecisions(iPlayer):
	player = gc.getPlayer(iPlayer)
	if player.getNumCities() <= 0:
		return []
	capital = validCapital(player)
	lines = []
	bSail = False
	for func in (decideSail, decideOverflow, decideCargo, decideSite, decideExpert, decideChain):
		if len(lines) >= DECIDE_MAX:
			break
		# the sail line already names the goods waiting for a ship
		if bSail and func == decideCargo:
			continue
		try:
			line = func(iPlayer, player, capital)
		except:
			line = None
			CvUtil.pyPrint("Casual decisions: one line failed")
		if line is None:
			continue
		if func == decideSail:
			bSail = True
		else:
			line = (line[0], line[1], line[2], -1)
		lines.append(line)
	return lines


# 0.23: keys of CyGame.getCasualDynamics, see CasualDynamics.h (ValueKeys)
DYN_MARKET_YIELD, DYN_MARKET_PERCENT, DYN_MARKET_START, DYN_MARKET_END = 0, 1, 2, 3
DYN_ORDER_YIELD, DYN_ORDER_TARGET, DYN_ORDER_DELIVERED, DYN_ORDER_END, DYN_ORDER_REWARD, DYN_ORDER_AMOUNT, DYN_ORDER_UNIT = 10, 11, 12, 13, 14, 15, 16
DYN_SILVER_COUNT, DYN_SILVER_PLOT, DYN_SILVER_TURNS, DYN_SILVER_WARN, DYN_SILVER_RUSH = 20, 21, 22, 23, 24
DYN_MILESTONE_COUNT, DYN_MILESTONE_TURN, DYN_MILESTONE_PROGRESS, DYN_MILESTONE_TARGET, DYN_MILESTONE_REWARD = 30, 31, 32, 33, 34


def dynamicsOption(szOption):
	iOption = gc.getInfoTypeForString(szOption)
	return iOption >= 0 and gc.getGame().isOption(iOption)


def orderRewardText(player):
	game = gc.getGame()
	iReward = game.getCasualDynamics(DYN_ORDER_REWARD, 0)
	iAmount = game.getCasualDynamics(DYN_ORDER_AMOUNT, 0)
	if iReward == 1:
		iUnit = gc.getCivilizationInfo(player.getCivilizationType()).getCivilizationUnits(game.getCasualDynamics(DYN_ORDER_UNIT, 0))
		if iUnit >= 0:
			return text("TXT_KEY_CASUAL_ORDER_REWARD_EXPERT", (gc.getUnitInfo(iUnit).getDescription(),))
	if iReward == 2:
		return text("TXT_KEY_CASUAL_ORDER_REWARD_TAX", (iAmount,))
	return text("TXT_KEY_CASUAL_ORDER_REWARD_GOLD", (iAmount,))


def collectDynamics(iPlayer):
	"""0.23: lines about the crown order, the market, the own silver and the next shared goal, most important first."""
	game = gc.getGame()
	lines = []
	if not hasattr(game, "getCasualDynamics"):
		return lines
	player = gc.getPlayer(iPlayer)
	iTurn = game.getGameTurn()
	get = game.getCasualDynamics

	iYield = get(DYN_ORDER_YIELD, 0)
	if iYield >= 0 and not player.isInRevolution():
		iTarget = get(DYN_ORDER_TARGET, 0)
		iDone = get(DYN_ORDER_DELIVERED, 0)
		iLeft = max(0, get(DYN_ORDER_END, 0) - iTurn)
		szName = gc.getYieldInfo(iYield).getDescription()
		szColor = u"<color=255,220,120>"
		if iDone >= iTarget:
			szColor = u"<color=120,230,120>"
		elif iLeft <= 4:
			szColor = u"<color=255,170,40>"
		iStock = 0
		(city, iter) = player.firstCity(False)
		while city:
			if not city.isNone():
				iStock += city.getYieldStored(iYield)
			(city, iter) = player.nextCity(iter, False)
		lines.append((szColor, text("TXT_KEY_CASUAL_DYN_ORDER", (iDone, iTarget, szName, iLeft)),
			text("TXT_KEY_CASUAL_DYN_ORDER_HELP", (iTarget, szName, iDone, orderRewardText(player), iLeft)) + u"\n" + text("TXT_KEY_CASUAL_DYN_ORDER_STOCK", (iStock,)), -1))

	iYield = get(DYN_MARKET_YIELD, 0)
	if iYield >= 0 and player.canTradeWithEurope():
		iChange = get(DYN_MARKET_PERCENT, 0) - 100
		szName = gc.getYieldInfo(iYield).getDescription()
		if iChange > 0:
			(szColor, szChange, szHelp) = (u"<color=120,230,120>", u"+%d%%" % iChange, "TXT_KEY_CASUAL_DYN_UP_HELP")
		else:
			(szColor, szChange, szHelp) = (u"<color=255,170,40>", u"%d%%" % iChange, "TXT_KEY_CASUAL_DYN_DOWN_HELP")
		iStart = get(DYN_MARKET_START, 0)
		if iTurn < iStart:
			szLine = text("TXT_KEY_CASUAL_DYN_SOON", (szName, szChange, iStart - iTurn))
		else:
			szLine = text("TXT_KEY_CASUAL_DYN_NOW", (szName, szChange, get(DYN_MARKET_END, 0) - iTurn))
		lines.append((szColor, szLine, szLine + u"\n" + text(szHelp, ()), -1))

	for i in range(get(DYN_SILVER_COUNT, 0)):
		iPlot = get(DYN_SILVER_PLOT, i)
		plot = gc.getMap().plotByIndex(iPlot)
		if plot is None or plot.isNone() or plot.getOwner() != iPlayer:
			continue
		city = plot.getWorkingCity()
		if city is None or city.isNone():
			continue
		iLeft = get(DYN_SILVER_TURNS, i)
		iRush = get(DYN_SILVER_RUSH, i)
		szColor = u"<color=200,200,200>"
		szLine = text("TXT_KEY_CASUAL_DYN_SILVER", (city.getName(), iLeft))
		if iRush > 0:
			szColor = u"<color=120,230,120>"
			szLine = text("TXT_KEY_CASUAL_DYN_SILVER_RUSH", (city.getName(), iLeft, iRush))
		elif get(DYN_SILVER_WARN, i) == 1:
			szColor = u"<color=255,170,40>"
		lines.append((szColor, szLine, text("TXT_KEY_CASUAL_DYN_SILVER_HELP", ()), iPlot))

	if dynamicsOption("GAMEOPTION_MILESTONES"):
		szNext = u""
		iBest = -1
		szHelp = text("TXT_KEY_CASUAL_DYN_MILESTONE_HELP", ())
		for i in range(get(DYN_MILESTONE_COUNT, 0)):
			# 0.24: after independence nobody sells in Europe any more: open sales goals are over
			if i in (2, 3) and player.isInRevolution() and get(DYN_MILESTONE_TURN, i) < 0:
				continue
			iTarget = max(1, get(DYN_MILESTONE_TARGET, i))
			szGoal = text("TXT_KEY_CASUAL_MILESTONE_%d" % i, (iTarget, get(DYN_MILESTONE_REWARD, i)))
			if get(DYN_MILESTONE_TURN, i) >= 0:
				szHelp += u"\n<color=120,230,120>[x]</color> <color=150,150,150>" + szGoal + u"</color>"
				continue
			iProgress = min(iTarget, get(DYN_MILESTONE_PROGRESS, i))
			szHelp += u"\n[  ] %d/%d: %s" % (iProgress, iTarget, szGoal)
			# the goal closest to its target is the next one
			if iProgress * 100 / iTarget > iBest:
				iBest = iProgress * 100 / iTarget
				szNext = text("TXT_KEY_CASUAL_DYN_MILESTONE", (iProgress, iTarget, szGoal))
		if iBest >= 0:
			lines.append((u"<color=200,200,200>", szNext, szHelp, -1))
	return lines


def buildText():
	"""'Build <n>' of the DLL (CyGame.getCasualBuild), 'Build ?' for a DLL without it."""
	szBuild = u"?"
	game = gc.getGame()
	if hasattr(game, "getCasualBuild"):
		try:
			szBuild = unicode(game.getCasualBuild())
		except:
			szBuild = u"?"
	return text("TXT_KEY_CASUAL_DASH_BUILD_NO", (szBuild,))


def buildFitsTitle(iTx, iRx, iWidth):
	"""Rough check (font 3 about 8, font 2 about 7 pixels a letter) that the build fits between title and buttons."""
	iEnd = iTx + len(text("TXT_KEY_CASUAL_DASH_TITLE", ())) * 8 + 8 + len(buildText()) * 7
	iLimit = iRx - 34 - len(text("TXT_KEY_CASUAL_DASH_BG", ())) * 7
	if len(g_items) > 0:
		iLimit = min(iLimit, iRx - 34 - iWidth * 28 / 100 - len(text("TXT_KEY_CASUAL_DASH_CLEAR", ())) * 7)
	return iEnd + 6 <= iLimit


def clear(screen):
	global g_widgets
	for szName in g_widgets:
		screen.deleteWidget(szName)
	g_widgets = []


def addText(screen, szName, szText, iJustify, iX, iY, iData1, iData2):
	screen.setText(szName, "Background", szText, iJustify, iX, iY, -0.3, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, iData1, iData2)
	g_widgets.append(szName)


def draw(screen, bVisible, iXRes, iYRes, iTop, iBottom):
	"""Redraw the panel. iTop/iBottom: free vertical band on the left map edge (event panels use the right edge)."""
	global g_items, g_counts, g_szGuideNext, g_plans, g_decisions, g_iCardShown, g_bCheckShown
	clear(screen)
	iPlayer = gc.getGame().getActivePlayer()
	if not bVisible or iPlayer < 0 or gc.getPlayer(iPlayer).getParent() == PlayerTypes.NO_PLAYER:
		return

	# notes; forget dismissals whose situation is over
	allItems = collectItems(iPlayer)
	keys = {}
	for item in allItems:
		keys[item[1]] = 1
	for sKey in g_dismissed.keys():
		if not keys.has_key(sKey):
			del g_dismissed[sKey]
	g_items = [item for item in allItems if not g_dismissed.has_key(item[1])]
	g_items.sort(lambda a, b: cmp(a[0], b[0]))
	g_counts = [0, 0, 0]
	for item in g_items:
		g_counts[item[0]] += 1

	iLine = max(20, iYRes / 55)
	iBottomFree = iBottom
	iBottom = max(iTop + 10 * iLine, min(iBottom, iYRes * DASH_BOTTOM_PCT / 100))
	if g_bKpiExpanded:
		iWidth = max(380, min(640, iYRes * 44 / 100))
	else:
		iWidth = max(320, min(460, iYRes * 30 / 100))
	iX = 12
	iY = iTop
	iPad = 10
	szFont = "<font=3>"
	bCompact = not g_bKpiExpanded
	iMaxChars = (iWidth - 2 * iPad - 120) / 8	# rough width of font 3; long notes are cut, the tooltip shows all

	if not g_bExpanded:
		szCounts = text("TXT_KEY_CASUAL_DASH_COLLAPSED", (g_counts[0], g_counts[1], g_counts[2]))
		if g_counts[0] > 0:
			szCounts = SEV_COLOR[0] + szCounts + "</color>"
		elif g_counts[1] > 0:
			szCounts = SEV_COLOR[1] + szCounts + "</color>"
		# the panel behind the line takes the click (a bare text line on the map does not)
		iStyle = BACKGROUNDS[g_iBackground]
		if iStyle == PanelStyles.PANEL_STYLE_EMPTY:
			iStyle = PanelStyles.PANEL_STYLE_HUD_HELP
		screen.addPanel(PREFIX + "BG", u"", u"", True, False, iX, iY, iWidth, iLine + 2 * iPad, iStyle, WidgetTypes.WIDGET_GENERAL, DASH_TOGGLE, -1)
		g_widgets.append(PREFIX + "BG")
		addText(screen, PREFIX + "Toggle", szFont + u"<color=255,220,120>[+]</color> " + szCounts + "</font>", CvUtil.FONT_LEFT_JUSTIFY, iX + iPad, iY + iPad, DASH_TOGGLE, -1)
		return

	guide = collectGuide(iPlayer)
	# beginner: more room, and the checklist stays open unless the player folds it himself
	bBeginner = False
	if guide is not None:
		iTicks = len(GUIDE_STEPS) - guide.count(False)
		if gc.getPlayer(iPlayer).getNumCities() < 2 or iTicks < GUIDE_BEGINNER_TICKS:
			bBeginner = True
			iBottom = max(iTop + 10 * iLine, min(iBottomFree, iYRes * DASH_BOTTOM_PCT_START / 100))
	kpis = []
	if g_bKpiExpanded:
		kpis = collectKpis(iPlayer)
	iGuideLines = 0
	g_szGuideNext = None
	if guide is not None:
		# exactly one next step: the first open item of the checklist
		iNext = guide.index(False)
		g_szGuideNext = GUIDE_STEPS[iNext]
		iWrapBig = max(20, (iWidth - 2 * iPad - 18) / 8)
		iWrapSmall = max(24, (iWidth - 2 * iPad - 18) / 7)
		doLines = wrapText(guideString(g_szGuideNext, "_DO"), iWrapBig)
		whyLines = wrapText(text("TXT_KEY_CASUAL_LAGE_WHY", (guideString(g_szGuideNext, "_WHY"),)), iWrapSmall)
		bChecklist = isChecklistExpanded()
		if bBeginner and g_iCheckExpanded < 0:
			bChecklist = True
		iGuideLines = 1 + len(doLines) + len(whyLines) + 1	# header, step, why, checklist header
		if bChecklist:
			iGuideLines += len(GUIDE_STEPS)
	iKpiLines = 1	# section header
	if g_bKpiExpanded:
		iKpiLines += 1 + len(kpis) + 2	# column header, rows, independence, army
	iNoteLines = 2	# a note and its recommendation
	if bCompact:
		iNoteLines = 1	# recommendation only in the tooltip
	iTx = iX + iPad
	iRx = iX + iWidth - iPad
	bBuildInTitle = buildFitsTitle(iTx, iRx, iWidth)
	iTitleLines = 1
	if not bBuildInTitle:
		iTitleLines = 2
	# not enough room for the open checklist plus one note: fold it (the player's own choice wins)
	if guide is not None and bChecklist and g_iCheckExpanded < 0 and not bBeginner:
		if (iBottom - iTop - 2 * iPad) / iLine < iTitleLines + iGuideLines + iKpiLines + 1 + iNoteLines:
			bChecklist = False
			iGuideLines -= len(GUIDE_STEPS)
	# 0.18: beginner with the open checklist and too little room: drop the "Warum" lines, then the ticked entries
	bHideDone = False
	if guide is not None and bBeginner:
		iGuideRoom = (iBottom - iTop - 2 * iPad) / iLine - (iTitleLines + iKpiLines + 1 + iNoteLines)
		if iGuideLines > iGuideRoom and len(whyLines) > 0:
			iGuideLines -= len(whyLines)
			whyLines = []
		if bChecklist and iGuideLines > iGuideRoom:
			bHideDone = True
			iGuideLines -= len(GUIDE_STEPS) - guide.count(False)
	if guide is not None:
		g_bCheckShown = bChecklist

	# independence (0.14): what the declaration costs and the defence checklist; it gets room before the plan cards
	del g_indepActions[:]
	indep = None
	try:
		indep = collectIndependence(iPlayer, max(24, (iWidth - 2 * iPad - 26) / 7))
	except:
		CvUtil.pyPrint("Casual independence section failed")
		indep = None
	iIndepLines = 0
	if indep is not None:
		iRoom = (iBottom - iTop - 2 * iPad) / iLine - (iTitleLines + iGuideLines + iKpiLines) - 1 - iNoteLines - 1
		# 0.18: too little room - drop the least important rows first so the colony lines stay: the grey ones
		# (nothing to do: the rest line, stock or artillery already enough), the lines of the declaration and
		# its heading, then the last other row; colony lines only when nothing else is left
		while len(indep) > max(0, iRoom):
			iDrop = -1
			for r in range(len(indep)):
				if indep[r][0] == u"<color=175,175,175>":
					iDrop = r
			if iDrop < 0:
				for r in range(len(indep)):
					if indep[r][0] == u"<color=230,230,230>" or indep[r][5:] == ("declare",):
						iDrop = r
			# 0.20: the defence heading stays while colony lines remain (they are dropped from the end below)
			if iDrop < 0:
				for r in range(len(indep)):
					if indep[r][5:] not in (("colony",), ("defhead",), ("switch",)):
						iDrop = r
			if iDrop < 0:
				iDrop = len(indep) - 1
			del indep[iDrop]
		# 0.21: no heading without a line below it
		if len(indep) > 0 and indep[-1][5:] == ("defhead",):
			del indep[-1]
		iIndepLines = 1 + len(indep)

	# plan cards and decisions (new DLL); a failure here must never cost the notes
	plans = []
	decisions = []
	try:
		plans = collectPlans(iPlayer)
	except:
		CvUtil.pyPrint("Casual plan cards failed")
		plans = []
	try:
		decisions = collectDecisions(iPlayer)
	except:
		CvUtil.pyPrint("Casual decisions failed")
		decisions = []
	g_plans = plans
	g_iCardShown = -1
	del g_cardActions[:]
	iFree = (iBottom - iTop - 2 * iPad) / iLine - (iTitleLines + iGuideLines + iKpiLines + iIndepLines) - 1 - iNoteLines
	# 0.23: crown order, market, silver, next goal; with little room the last lines go first
	del g_dynamics[:]
	try:
		g_dynamics.extend(collectDynamics(iPlayer))
	except:
		CvUtil.pyPrint("Casual dynamics lines failed")
		del g_dynamics[:]
	if guide is not None and bBeginner:
		del g_dynamics[2:]
	while len(g_dynamics) > max(0, min(6, iFree - 3)):
		del g_dynamics[-1]
	iFree -= len(g_dynamics)
	iCityHead = 0
	if len(plans) > 0:
		iCityHead = 1
	if iFree - iCityHead - (1 + len(decisions)) < 2:
		decisions = []
	iDecLines = 0
	if len(decisions) > 0:
		iDecLines = 1 + len(decisions)
	g_decisions = decisions
	planRows = []
	if g_bCitiesExpanded and len(plans) > 0:
		try:
			iOpen = openCardId(plans)
			planRows = cityRows(plans, iOpen, iTx, iRx)
			iBudget = iFree - iCityHead - iDecLines
			if len(planRows) > iBudget:
				# the open card goes first so it stays whole; the other colonies are cut
				ordered = [plan for plan in plans if plan["id"] == iOpen] + [plan for plan in plans if plan["id"] != iOpen]
				planRows = cityRows(ordered, iOpen, iTx, iRx)
				if iBudget <= 1:
					planRows = []
				else:
					planRows = planRows[:iBudget - 1]
					planRows.append([(iTx, CvUtil.FONT_LEFT_JUSTIFY, u"<font=2><color=175,175,175>" + text("TXT_KEY_CASUAL_CARD_MORE", ()) + u"</color></font>", DASH_CITIES_TOGGLE, -1)])
			g_iCardShown = iOpen
		except:
			CvUtil.pyPrint("Casual plan rows failed")
			planRows = []
	iPlanLines = iCityHead + len(planRows) + iDecLines
	iFixedLines = iTitleLines + iGuideLines + iKpiLines + iIndepLines + iPlanLines + len(g_dynamics)
	iMaxItems = max(1, ((iBottom - iTop - 2 * iPad) / iLine - iFixedLines - 1) / iNoteLines)
	shown = g_items[:iMaxItems]
	iLines = iFixedLines + max(1, iNoteLines * len(shown)) + 1	# + gap before the comparison
	iHeight = iLines * iLine + 2 * iPad

	screen.addPanel(PREFIX + "BG", u"", u"", True, False, iX, iY, iWidth, iHeight, BACKGROUNDS[g_iBackground], WidgetTypes.WIDGET_GENERAL, -1, -1)
	g_widgets.append(PREFIX + "BG")

	iTx = iX + iPad
	iRx = iX + iWidth - iPad
	iCy = iY + iPad

	# title row: fold, background, clear; the DLL build right after the title (all players should see the same number)
	szTitle = text("TXT_KEY_CASUAL_DASH_TITLE", ())
	addText(screen, PREFIX + "Toggle", szFont + u"<color=255,220,120>" + szTitle + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_TOGGLE, -1)
	addText(screen, PREFIX + "Fold", szFont + u"<color=255,220,120>[-]</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx, iCy, DASH_TOGGLE, -1)
	addText(screen, PREFIX + "Bg", u"<font=2><color=200,200,200>" + text("TXT_KEY_CASUAL_DASH_BG", ()) + "</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx - 34, iCy + 2, DASH_BG, -1)
	if len(g_items) > 0:
		addText(screen, PREFIX + "Clear", u"<font=2><color=200,200,200>" + text("TXT_KEY_CASUAL_DASH_CLEAR", ()) + "</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx - 34 - iWidth * 28 / 100, iCy + 2, DASH_CLEAR, -1)
	szBuild = buildText()
	if bBuildInTitle:
		addText(screen, PREFIX + "Build", u"<font=2><color=170,170,170>" + szBuild + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx + len(szTitle) * 8 + 8, iCy + 2, DASH_TOGGLE, -1)
	iCy += iLine
	if not bBuildInTitle:
		# no room next to the title: a short line of its own
		addText(screen, PREFIX + "Build", u"<font=2><color=170,170,170>" + szBuild + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_TOGGLE, -1)
		iCy += iLine

	# guided start: the one next step, then the checklist of the first turns
	if guide is not None:
		iNext = guide.index(False)
		addText(screen, PREFIX + "Guide", szFont + u"<color=255,220,120>" + text("TXT_KEY_CASUAL_LAGE_NEXT", ()) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_GUIDE, iNext)
		addText(screen, PREFIX + "GuideX", szFont + u"<color=200,200,200>x</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx, iCy, DASH_GUIDE_HIDE, -1)
		addText(screen, PREFIX + "GuideShow", szFont + u"<color=120,230,120>" + text("TXT_KEY_CASUAL_LAGE_SHOW", ()) + "</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx - 24, iCy, DASH_GUIDE_SHOW, -1)
		iCy += iLine
		for i in range(len(doLines)):
			szMark = u"  "
			if i == 0:
				szMark = u"<color=120,230,120>></color> "
			addText(screen, PREFIX + "GuideDo" + str(i), szFont + szMark + doLines[i] + "</font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_GUIDE, iNext)
			iCy += iLine
		for i in range(len(whyLines)):
			addText(screen, PREFIX + "GuideWhy" + str(i), u"<font=2><color=175,175,175>" + whyLines[i] + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx + 18, iCy, DASH_GUIDE, iNext)
			iCy += iLine
		# checklist, ticks read from the game state
		iDone = len(GUIDE_STEPS) - guide.count(False)
		szFold = u"[+] "
		if bChecklist:
			szFold = u"[-] "
		addText(screen, PREFIX + "Check", szFont + u"<color=255,220,120>" + szFold + text("TXT_KEY_CASUAL_GUIDE_TITLE", (iDone, len(GUIDE_STEPS))) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_CHECK_TOGGLE, -1)
		iCy += iLine
		if bChecklist:
			for i in range(len(GUIDE_STEPS)):
				if bHideDone and guide[i]:
					continue
				szLabel = guideString(GUIDE_STEPS[i], "")
				if len(szLabel) > iWrapBig + 3:
					szLabel = szLabel[:max(8, iWrapBig + 1)] + u".."
				if guide[i]:
					szLine = u"<color=120,230,120>[x]</color> <color=150,150,150>" + szLabel + "</color>"
				elif i == iNext:
					szLine = u"<color=200,200,200>[  ]</color> <color=255,255,255>" + szLabel + "</color>"
				else:
					szLine = u"<color=200,200,200>[  ]</color> <color=210,210,210>" + szLabel + "</color>"
				addText(screen, PREFIX + "Check" + str(i), szFont + szLine + "</font>", CvUtil.FONT_LEFT_JUSTIFY, iTx + 8, iCy, DASH_GUIDE, i)
				iCy += iLine

	# crown order, market, silver, next goal (0.23)
	for i in range(len(g_dynamics)):
		(szColor, szLine) = g_dynamics[i][:2]
		addText(screen, PREFIX + "Dyn" + str(i), u"<font=2>" + szColor + cut(szLine, max(24, (iRx - iTx - 4) / 7)) + u"</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_DYN, i)
		iCy += iLine

	# independence: consequences of the declaration, defence checklist with "show me" per gap
	if indep is not None:
		player = gc.getPlayer(iPlayer)
		szFold = u"[+] "
		if g_bIndepExpanded:
			szFold = u"[-] "
		if player.isInRevolution():
			szHead = text("TXT_KEY_CASUAL_INDEP_TITLE_WAR", ())
		else:
			szHead = text("TXT_KEY_CASUAL_INDEP_TITLE", (gc.getTeam(player.getTeam()).getRebelPercent(),))
		addText(screen, PREFIX + "Indep0", szFont + u"<color=255,220,120>" + szFold + szHead + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_INDEP_TOGGLE, -1)
		iCy += iLine
		iIndepChars = max(24, (iRx - iTx - 26) / 7)
		szShow = u" <color=120,230,120>[" + text("TXT_KEY_CASUAL_LAGE_SHOW", ()) + u"]</color>"
		for r in range(len(indep)):
			(szColor, szLine, bShow, szHelp, iCity) = indep[r][:5]
			g_indepActions.append((szHelp, iCity))
			szMarkup = szColor + cut(szLine, iIndepChars) + u"</color>"
			if bShow:
				szMarkup = szColor + cut(szLine, iIndepChars - len(text("TXT_KEY_CASUAL_LAGE_SHOW", ())) - 3) + u"</color>" + szShow
			addText(screen, PREFIX + "IndepL" + str(r), u"<font=2>" + szMarkup + u"</font>", CvUtil.FONT_LEFT_JUSTIFY, iTx + 8, iCy, DASH_INDEP, r)
			iCy += iLine

	# plan cards of the colonies (ENTWURF 6.1)
	if len(plans) > 0:
		iRunning = 0
		iCheck = 0
		for plan in plans:
			if plan["running"]:
				iRunning += 1
			elif plan["ok"]:
				iCheck += 1
		szFold = u"[+] "
		if g_bCitiesExpanded:
			szFold = u"[-] "
		addText(screen, PREFIX + "Cities", szFont + u"<color=255,220,120>" + szFold + text("TXT_KEY_CASUAL_CARD_TITLE", (iRunning, iCheck)) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_CITIES_TOGGLE, -1)
		iCy += iLine
		for r in range(len(planRows)):
			row = planRows[r]
			for s in range(len(row)):
				(iSx, iJustify, szMarkup, iData1, iData2) = row[s]
				addText(screen, PREFIX + "Card" + str(r) + "_" + str(s), szMarkup, iJustify, iSx, iCy, iData1, iData2)
			iCy += iLine

	# decisions, at most three (ENTWURF 7.4)
	if len(decisions) > 0:
		iDecChars = max(24, (iRx - iTx - 20) / 7)
		addText(screen, PREFIX + "Decide", szFont + u"<color=255,220,120>" + text("TXT_KEY_CASUAL_DECIDE_TITLE", ()) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_DECIDE, -1)
		iCy += iLine
		for i in range(len(decisions)):
			iLimit = iDecChars - 2
			if decisions[i][3] >= 0:
				# the ship of a "load and sail" line: the button selects it (the trip stays manual)
				szShip = text("TXT_KEY_CASUAL_DECIDE_SHIP", ())
				iLimit -= len(szShip) + 4
				addText(screen, PREFIX + "DecideShip" + str(i), u"<font=2><color=120,230,120>[" + szShip + u"]</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx, iCy, DASH_DECIDE_SHIP, i)
			addText(screen, PREFIX + "Decide" + str(i), u"<font=2><color=120,190,255>i</color> <color=230,230,230>" + cut(decisions[i][0].split(u"\n")[0], iLimit) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_DECIDE, i)
			iCy += iLine

	# notes, most urgent first
	if len(shown) == 0:
		addText(screen, PREFIX + "None", szFont + u"<color=170,170,170>" + text("TXT_KEY_CASUAL_DASH_NONE", ()) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_KPI, -1)
		iCy += iLine
	for i in range(len(shown)):
		(iSev, sKey, szText, szRec, iCity) = shown[i]
		bButton = g_routes.has_key(sKey) or g_builds.has_key(sKey)
		if bCompact:
			iLimit = iMaxChars
			if bButton:
				iLimit -= 8
			if len(szText) > iLimit:
				szText = szText[:max(8, iLimit - 2)] + u".."
		addText(screen, PREFIX + "Item" + str(i), szFont + SEV_COLOR[iSev] + SEV_MARK[iSev] + "</color> " + szText + "</font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_ITEM, i)
		addText(screen, PREFIX + "X" + str(i), szFont + u"<color=200,200,200>x</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx, iCy, DASH_DISMISS, i)
		if g_routes.has_key(sKey):
			addText(screen, PREFIX + "Route" + str(i), szFont + u"<color=120,230,120>" + text("TXT_KEY_CASUAL_DASH_SETUP", ()) + "</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx - 24, iCy, DASH_ROUTE, i)
		if g_builds.has_key(sKey):
			addText(screen, PREFIX + "Build" + str(i), szFont + u"<color=120,230,120>" + text("TXT_KEY_CASUAL_DASH_BUILD", ()) + "</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx - 24, iCy, DASH_BUILD, i)
		iCy += iLine
		if not bCompact:
			# recommendation right below, so nobody has to hover
			addText(screen, PREFIX + "Rec" + str(i), u"<font=2><color=175,175,175>" + noteParts(szText, szRec)[1] + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx + 18, iCy, DASH_ITEM, i)
			iCy += iLine

	# comparison of the colonial powers and independence, folded by default (little use in the first 50 turns)
	iCy += iLine / 2
	szFold = u"[+] "
	if g_bKpiExpanded:
		szFold = u"[-] "
	addText(screen, PREFIX + "KpiTitle", szFont + u"<color=255,220,120>" + szFold + text("TXT_KEY_CASUAL_KPI_TITLE", ()) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_KPI_TOGGLE, -1)
	iCy += iLine
	if not g_bKpiExpanded:
		return
	iInner = iWidth - 2 * iPad
	# 0.14: rebels of the player himself; last column: his armed land units / the land units of his own king
	columns = [iTx + iInner * 36 / 100, iTx + iInner * 45 / 100, iTx + iInner * 55 / 100, iTx + iInner * 66 / 100, iTx + iInner * 79 / 100, iRx]
	headers = ["TXT_KEY_CASUAL_KPI_CITIES", "TXT_KEY_CASUAL_KPI_POP", "TXT_KEY_CASUAL_KPI_REBELS", "TXT_KEY_CASUAL_KPI_GOLD", "TXT_KEY_CASUAL_KPI_ARMY"]
	addText(screen, PREFIX + "KpiH", szFont + u"<color=170,170,170>" + text("TXT_KEY_CASUAL_KPI_PLAYER", ()) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_KPI, 1)
	for j in range(len(headers)):
		addText(screen, PREFIX + "KpiH" + str(j), szFont + u"<color=170,170,170>" + text(headers[j], ()) + "</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, columns[j + 1], iCy, DASH_KPI, 1)
	iCy += iLine
	for r in range(len(kpis)):
		row = kpis[r]
		szColor = u"<color=230,230,230>"
		if row[1] == iPlayer:
			szColor = u"<color=255,220,120>"
		szName = row[2]
		if len(szName) > 14:
			szName = szName[:13] + u"."
		addText(screen, PREFIX + "Kpi" + str(r), szFont + szColor + szName + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_KPI, 1)
		values = row[3:]
		for j in range(len(values)):
			addText(screen, PREFIX + "Kpi" + str(r) + "v" + str(j), szFont + szColor + unicode(values[j]) + "</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, columns[j + 1], iCy, DASH_KPI, 1)
		iCy += iLine

	# independence and the royal army at the very bottom
	player = gc.getPlayer(iPlayer)
	iRebels = gc.getTeam(player.getTeam()).getRebelPercent()
	szIndep = text("TXT_KEY_CASUAL_DASH_INDEPENDENCE_TEAM", (iRebels, player.getYieldRate(YieldTypes.YIELD_BELLS)))
	if iRebels >= 50:
		szIndep = "<color=120,230,120>" + szIndep + "</color>"
	addText(screen, PREFIX + "Indep", szFont + szIndep + "</font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_KPI, 1)
	iCy += iLine
	(iRoyal, iOwn) = armyStrength(player)
	addText(screen, PREFIX + "Army", szFont + u"<color=200,200,200>" + text("TXT_KEY_CASUAL_DASH_ARMY_KING", (iOwn, iRoyal)) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_KPI, 1)
	iCy += iLine


def handleClick(iData1, iData2):
	"""Returns True when the panel must be redrawn."""
	global g_bExpanded, g_bGuideHidden, g_bKpiExpanded, g_iBackground, g_iCheckExpanded, g_bCitiesExpanded, g_bIndepExpanded
	if iData1 == DASH_INDEP_TOGGLE:
		g_bIndepExpanded = not g_bIndepExpanded
		return True
	if iData1 == DASH_DECIDE_SHIP:
		if 0 <= iData2 < len(g_decisions):
			(szText, iPlotX, iPlotY, iShip) = g_decisions[iData2]
			if iShip >= 0:
				selectShip(iShip)
		return False
	if iData1 == DASH_INDEP:
		if 0 <= iData2 < len(g_indepActions) and g_indepActions[iData2][1] >= 0:
			lookAtCity(g_indepActions[iData2][1])
		return False
	if iData1 == DASH_DYN:
		if 0 <= iData2 < len(g_dynamics) and g_dynamics[iData2][3] >= 0:
			plot = gc.getMap().plotByIndex(g_dynamics[iData2][3])
			if plot is not None and not plot.isNone():
				CyCamera().JustLookAtPlot(plot)
		return False
	if iData1 == DASH_CITIES_TOGGLE:
		g_bCitiesExpanded = not g_bCitiesExpanded
		return True
	if iData1 == DASH_CARD:
		if 0 <= iData2 < len(g_cardActions):
			try:
				return cardClick(g_cardActions[iData2])
			except:
				CvUtil.pyPrint("Casual plan: click failed")
		return True
	if iData1 == DASH_DECIDE:
		if 0 <= iData2 < len(g_decisions):
			(szText, iPlotX, iPlotY, iShip) = g_decisions[iData2]
			if iShip >= 0:
				selectShip(iShip)
			plot = gc.getMap().plot(iPlotX, iPlotY)
			if plot is not None and not plot.isNone():
				CyCamera().JustLookAtPlot(plot)
		return False
	if iData1 == DASH_GUIDE_SHOW:
		if g_szGuideNext is not None:
			try:
				showGuideTarget(g_szGuideNext)
			except:
				CvUtil.pyPrint("Casual guide: show failed")
		return False
	if iData1 == DASH_GUIDE and 0 <= iData2 < len(GUIDE_STEPS):
		try:
			showGuideTarget(GUIDE_STEPS[iData2])
		except:
			CvUtil.pyPrint("Casual guide: show failed")
		return False
	if iData1 == DASH_CHECK_TOGGLE:
		if g_bCheckShown:
			g_iCheckExpanded = 0
		else:
			g_iCheckExpanded = 1
		return True
	if iData1 == DASH_BG:
		g_iBackground = (g_iBackground + 1) % len(BACKGROUNDS)
		return True
	if iData1 == DASH_KPI_TOGGLE:
		g_bKpiExpanded = not g_bKpiExpanded
		return True
	if iData1 == DASH_GUIDE_HIDE:
		g_bGuideHidden = True
		return True
	if iData1 == DASH_ROUTE and 0 <= iData2 < len(g_items) and g_routes.has_key(g_items[iData2][1]):
		(iSupplier, iCapital, yields) = g_routes[g_items[iData2][1]]
		iPlayer = gc.getGame().getActivePlayer()
		if iPlayer < 0:
			return True
		player = gc.getPlayer(iPlayer)
		supplier = player.getCity(iSupplier)
		capital = player.getCity(iCapital)
		# either colony may have been lost since the note was drawn: only own colonies get commands
		if supplier is None or supplier.isNone() or capital is None or capital.isNone():
			return True
		if supplier.getOwner() != iPlayer or capital.getOwner() != iPlayer:
			return True
		for iYield in yields:
			# game commands go through the network, so all players apply them in the same turn slice
			if supplier.getMaintainLevel(iYield) <= 0:
				CyMessageControl().sendDoTask(iSupplier, TaskTypes.TASK_YIELD_LEVEL, iYield, ROUTE_KEEP, False, False, False, False)
			CyMessageControl().sendDoTask(iSupplier, TaskTypes.TASK_YIELD_EXPORT, iYield, 1, False, False, False, False)
			CyMessageControl().sendDoTask(iCapital, TaskTypes.TASK_YIELD_IMPORT, iYield, 1, False, False, False, False)
		# hide the note right away; it would only come back next turn
		g_dismissed[g_items[iData2][1]] = 1
		return True
	if iData1 == DASH_BUILD and 0 <= iData2 < len(g_items) and g_builds.has_key(g_items[iData2][1]):
		(iCity, iBuilding) = g_builds[g_items[iData2][1]]
		# the colony may have been lost since the note was drawn: only own colonies get commands
		iPlayer = gc.getGame().getActivePlayer()
		if iPlayer < 0:
			return True
		city = gc.getPlayer(iPlayer).getCity(iCity)
		if city is None or city.isNone() or city.getOwner() != iPlayer or not city.canConstruct(iBuilding, False, False, False):
			return True
		# appended to the build queue, the current order stays
		CyMessageControl().sendPushOrder(iCity, OrderTypes.ORDER_CONSTRUCT, iBuilding, False, True, False)
		return True
	if iData1 == DASH_TOGGLE:
		g_bExpanded = not g_bExpanded
		return True
	if iData1 == DASH_CLEAR:
		for item in g_items:
			g_dismissed[item[1]] = 1
		return True
	if iData1 == DASH_DISMISS and 0 <= iData2 < len(g_items):
		g_dismissed[g_items[iData2][1]] = 1
		return True
	if iData1 == DASH_ITEM and 0 <= iData2 < len(g_items):
		iCity = g_items[iData2][4]
		if iCity >= 0:
			lookAtCity(iCity)
		return False
	return False


def isDashWidget(iData1):
	return iData1 in (DASH_TOGGLE, DASH_CLEAR, DASH_DISMISS, DASH_ITEM, DASH_KPI, DASH_GUIDE, DASH_GUIDE_HIDE, DASH_ROUTE, DASH_BUILD, DASH_BG, DASH_KPI_TOGGLE, DASH_GUIDE_SHOW, DASH_CHECK_TOGGLE, DASH_CARD, DASH_DECIDE, DASH_CITIES_TOGGLE, DASH_INDEP, DASH_INDEP_TOGGLE, DASH_DECIDE_SHIP, DASH_DYN)


def getHelp(iData1, iData2):
	if iData1 == DASH_TOGGLE:
		return text("TXT_KEY_CASUAL_DASH_TOGGLE_HELP", ())
	if iData1 == DASH_CLEAR:
		return text("TXT_KEY_CASUAL_DASH_CLEAR_HELP", ())
	if iData1 == DASH_BG:
		return text("TXT_KEY_CASUAL_DASH_BG_HELP", (text(BACKGROUND_KEYS[g_iBackground], ()),))
	if iData1 == DASH_KPI_TOGGLE:
		return text("TXT_KEY_CASUAL_KPI_TOGGLE_HELP", ())
	if iData1 == DASH_DISMISS:
		return text("TXT_KEY_CASUAL_DASH_DISMISS_HELP", ())
	if iData1 == DASH_GUIDE_SHOW:
		return text("TXT_KEY_CASUAL_LAGE_SHOW_HELP", ())
	if iData1 == DASH_GUIDE_HIDE:
		return text("TXT_KEY_CASUAL_LAGE_HIDE_HELP", ())
	if iData1 == DASH_CHECK_TOGGLE:
		return text("TXT_KEY_CASUAL_LAGE_CHECK_HELP", ())
	if iData1 == DASH_CITIES_TOGGLE:
		return text("TXT_KEY_CASUAL_CARD_TITLE_HELP", ())
	if iData1 == DASH_INDEP_TOGGLE:
		return text("TXT_KEY_CASUAL_INDEP_TITLE_HELP", ())
	if iData1 == DASH_INDEP and 0 <= iData2 < len(g_indepActions):
		return g_indepActions[iData2][0]
	if iData1 == DASH_DYN and 0 <= iData2 < len(g_dynamics):
		return g_dynamics[iData2][2]
	if iData1 == DASH_KPI and iData2 == 1:
		return text("TXT_KEY_CASUAL_KPI_HELP", ())
	if iData1 == DASH_CARD and 0 <= iData2 < len(g_cardActions):
		return g_cardActions[iData2][3]
	if iData1 == DASH_DECIDE:
		if 0 <= iData2 < len(g_decisions):
			return g_decisions[iData2][0] + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ())
		return text("TXT_KEY_CASUAL_DECIDE_HELP", ())
	if iData1 == DASH_DECIDE_SHIP and 0 <= iData2 < len(g_decisions):
		return g_decisions[iData2][0] + u"\n" + text("TXT_KEY_CASUAL_DECIDE_SHIP_HELP", ())
	if iData1 == DASH_GUIDE and 0 <= iData2 < len(GUIDE_STEPS):
		szStep = GUIDE_STEPS[iData2]
		szForeign = u""
		iPlayer = gc.getGame().getActivePlayer()
		if iPlayer >= 0:
			szForeign = guideSiteForeignText(iPlayer, szStep)
		return u"<color=255,220,120>" + guideString(szStep, "") + u"</color>\n" + guideString(szStep, "_DO") + szForeign + u"\n" + text("TXT_KEY_CASUAL_LAGE_WHY", (guideString(szStep, "_WHY"),)) + u"\n" + text("TXT_KEY_CASUAL_LAGE_CLICK", ())
	if iData1 == DASH_ITEM and 0 <= iData2 < len(g_items):
		item = g_items[iData2]
		(szFull, szRec) = noteParts(item[2], item[3])
		szHelp = SEV_COLOR[item[0]] + text(SEV_KEY[item[0]], ()) + "</color>: " + szFull + "\n" + szRec
		if item[4] >= 0:
			szHelp += "\n" + text("TXT_KEY_CASUAL_HINT_CLICK", ())
		return szHelp
	return u""
