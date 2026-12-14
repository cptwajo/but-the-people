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

ROUTE_SKIP_YIELDS = (YieldTypes.YIELD_FOOD, YieldTypes.YIELD_HORSES, YieldTypes.YIELD_LUMBER, YieldTypes.YIELD_STONE)
ROUTE_KEEP = 20		# maintain level the supplier keeps when it had none, so its own workshops keep running

# build suggestion: first of these the colony can build (order of the Casual roadmap)
SUGGEST_BUILDINGS = ["BUILDING_WAREHOUSE", "BUILDING_DOCK", "BUILDING_LUMBER_MILL", "BUILDING_PRINTING_PRESS",
	"BUILDING_SCHOOLHOUSE", "BUILDING_STOCKADE", "BUILDING_WAREHOUSE_EXPANSION", "BUILDING_BLACKSMITH_SHOP", "BUILDING_NEWSPAPER"]

SEV_CRITICAL = 0
SEV_WARNING = 1
SEV_INFO = 2

SEV_COLOR = ["<color=255,90,90>", "<color=255,170,40>", "<color=120,190,255>"]
SEV_MARK = ["!!", "!", "i"]
SEV_KEY = ["TXT_KEY_CASUAL_DASH_CRITICAL", "TXT_KEY_CASUAL_DASH_WARNING", "TXT_KEY_CASUAL_DASH_INFO"]

PREFIX = "CasualDash"

g_bExpanded = True
g_bKpiExpanded = False	# comparison and independence fold away; then the panel is narrow and shows only notes
g_iBackground = 1	# index into BACKGROUNDS
BACKGROUNDS = [PanelStyles.PANEL_STYLE_MAIN, PanelStyles.PANEL_STYLE_HUD_HELP, PanelStyles.PANEL_STYLE_EMPTY]	# solid, see-through, none
BACKGROUND_KEYS = ["TXT_KEY_CASUAL_DASH_BG_SOLID", "TXT_KEY_CASUAL_DASH_BG_GLASS", "TXT_KEY_CASUAL_DASH_BG_NONE"]
g_dismissed = {}	# note key -> 1
g_items = []		# shown notes: (severity, key, text, recommendation key, city id)
g_widgets = []		# names created by the last draw
g_counts = [0, 0, 0]
g_bGuideHidden = False
g_routes = {}		# note key -> (supplying city id, capital id, [yields]) for the "set up" button
g_builds = {}		# note key -> (city id, building) for the "build" button

# guided start, in order; guideDone() checks each one against the game state
GUIDE_STEPS = ["FOUND", "DOCKS", "NATIVES", "GROW", "SECOND", "THIRD", "FATHER"]


def text(szKey, args=()):
	return localText.getText(szKey, args)


def collectItems(iPlayer):
	player = gc.getPlayer(iPlayer)
	team = gc.getTeam(player.getTeam())
	items = []

	if team.canDoRevolution() and not player.isInRevolution():
		items.append((SEV_INFO, "revolution", text("TXT_KEY_CASUAL_HINT_REVOLUTION", ()), "TXT_KEY_CASUAL_HINT_REVOLUTION_REC", -1))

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
	(city, iter) = player.firstCity(False)
	while city:
		if not city.isNone():
			iCity = city.getID()
			szName = city.getName()
			sKey = str(iCity) + ":"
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
					if capital.isExport(iYield):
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

			# stored weapons make the royal army grow
			if not player.isInRevolution():
				for (iYield, iLimit) in ((YieldTypes.YIELD_MUSKETS, 50), (YieldTypes.YIELD_HORSES, 100)):
					iStored = city.getYieldStored(iYield)
					if iStored >= iLimit:
						items.append((SEV_INFO, sKey + "arms" + str(iYield), text("TXT_KEY_CASUAL_HINT_ARMS", (szName, iStored, gc.getYieldInfo(iYield).getDescription())), "TXT_KEY_CASUAL_HINT_ARMS_REC", iCity))

			# enemies within two plots
			if enemyNear(city, iPlayer, 2):
				items.append((SEV_CRITICAL, sKey + "enemy", text("TXT_KEY_CASUAL_HINT_ENEMY", (szName,)), "TXT_KEY_CASUAL_HINT_ENEMY_REC", iCity))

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
			if gc.getGame().getElapsedGameTurns() >= ADVICE_DEFENCE_TURN and not hasDefender(city, iPlayer):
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

	# advisor: no liberty bells at all (founding fathers and the production bonus at 50 % rebels need them)
	if player.getNumCities() > 0 and iBells <= 0 and not player.isInRevolution() and gc.getGame().getElapsedGameTurns() >= ADVICE_BELLS_TURN:
		items.append((SEV_INFO, "bells", text("TXT_KEY_CASUAL_HINT_BELLS", ()), "TXT_KEY_CASUAL_HINT_BELLS_REC", -1))

	# advisor: a native village nearby teaches a profession for free (only while a free colonist could go there)
	teacher = None
	if hasFreeColonistOnMap(player):
		teacher = nearestTeacher(player)
	if teacher is not None:
		items.append((SEV_INFO, "teach", text("TXT_KEY_CASUAL_HINT_TEACH", teacher), "TXT_KEY_CASUAL_HINT_TEACH_REC", -1))

	return items


ADVICE_DEFENCE_TURN = 25	# early colonies are rarely attacked; afterwards natives and rivals look for empty colonies
ADVICE_BELLS_TURN = 15
ADVICE_TEACH_RANGE = 10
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


def guideDone(player, szStep):
	if szStep == "FOUND":
		return player.getNumCities() >= 1
	if szStep == "DOCKS":
		return waitingOnDocks(player) == 0
	if szStep == "NATIVES":
		team = gc.getTeam(player.getTeam())
		for i in range(gc.getMAX_PLAYERS()):
			other = gc.getPlayer(i)
			if other.isAlive() and other.isNative() and team.isHasMet(other.getTeam()):
				return True
		return False
	if szStep == "GROW":
		iPop = 0
		(city, iter) = player.firstCity(False)
		while city:
			if not city.isNone():
				iPop += city.getPopulation()
			(city, iter) = player.nextCity(iter, False)
		return iPop >= 4
	if szStep == "SECOND":
		return player.getNumCities() >= 2
	if szStep == "THIRD":
		return player.getNumCities() >= 3
	if szStep == "FATHER":
		return player.getFatherScore() > 0
	return True


def collectGuide(iPlayer):
	"""Open steps of the guided start, in order; None when it is finished or hidden."""
	if g_bGuideHidden:
		return None
	player = gc.getPlayer(iPlayer)
	openSteps = [szStep for szStep in GUIDE_STEPS if not guideDone(player, szStep)]
	if len(openSteps) == 0:
		return None
	return openSteps


def armyStrength(player):
	"""(royal army units, own land combat units), counted like the revolution advisor."""
	iRoyal = 0
	iParent = player.getParent()
	if iParent != PlayerTypes.NO_PLAYER and not player.isInRevolution():
		for i in range(player.getNumRevolutionEuropeUnits()):
			if gc.getUnitInfo(player.getRevolutionEuropeUnit(i)).getDomainType() == DomainTypes.DOMAIN_LAND:
				iRoyal += 1
	if iParent != PlayerTypes.NO_PLAYER:
		parent = gc.getPlayer(iParent)
		(unit, iter) = parent.firstUnit()
		while unit:
			if not unit.isNone() and unit.canAttack() and unit.getDomainType() == DomainTypes.DOMAIN_LAND:
				iRoyal += 1
			(unit, iter) = parent.nextUnit(iter)
	iOwn = 0
	(unit, iter) = player.firstUnit()
	while unit:
		if not unit.isNone() and unit.canAttack() and unit.getDomainType() == DomainTypes.DOMAIN_LAND:
			iOwn += 1
		(unit, iter) = player.nextUnit(iter)
	return (iRoyal, iOwn)


def collectKpis(iActivePlayer):
	rows = []
	activeTeam = gc.getTeam(gc.getPlayer(iActivePlayer).getTeam())
	for i in range(gc.getMAX_PLAYERS()):
		p = gc.getPlayer(i)
		if not p.isAlive() or p.isNative() or p.getParent() == PlayerTypes.NO_PLAYER:
			continue
		iRebels = gc.getTeam(p.getTeam()).getRebelPercent()
		iSort = 0
		if p.isHuman():
			iSort = 1000000
		# gold and army of nations not met yet stay hidden (fair in multiplayer)
		gold = p.getGold()
		power = p.getPower()
		if p.getTeam() != activeTeam.getID() and not activeTeam.isHasMet(p.getTeam()):
			gold = u"?"
			power = u"?"
		rows.append((iSort + p.getTotalPopulation(), i, p.getName(), p.getNumCities(), p.getTotalPopulation(), iRebels, gold, power))
	rows.sort()
	rows.reverse()
	return rows[:5]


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
	global g_items, g_counts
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
	kpis = []
	if g_bKpiExpanded:
		kpis = collectKpis(iPlayer)
	iGuideLines = 0
	if guide is not None:
		iGuideLines = 3 + min(1, len(guide) - 1)	# header, next step, hint, following step
	iKpiLines = 1	# section header
	if g_bKpiExpanded:
		iKpiLines += 1 + len(kpis) + 2	# column header, rows, independence, army
	iNoteLines = 2	# a note and its recommendation
	if bCompact:
		iNoteLines = 1	# recommendation only in the tooltip
	iFixedLines = 1 + iGuideLines + iKpiLines
	iMaxItems = max(1, ((iBottom - iTop - 2 * iPad) / iLine - iFixedLines - 1) / iNoteLines)
	shown = g_items[:iMaxItems]
	iLines = iFixedLines + max(1, iNoteLines * len(shown)) + 1	# + gap before the comparison
	iHeight = iLines * iLine + 2 * iPad

	screen.addPanel(PREFIX + "BG", u"", u"", True, False, iX, iY, iWidth, iHeight, BACKGROUNDS[g_iBackground], WidgetTypes.WIDGET_GENERAL, -1, -1)
	g_widgets.append(PREFIX + "BG")

	iTx = iX + iPad
	iRx = iX + iWidth - iPad
	iCy = iY + iPad

	# title row: fold, background, clear
	addText(screen, PREFIX + "Toggle", szFont + u"<color=255,220,120>" + text("TXT_KEY_CASUAL_DASH_TITLE", ()) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_TOGGLE, -1)
	addText(screen, PREFIX + "Fold", szFont + u"<color=255,220,120>[-]</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx, iCy, DASH_TOGGLE, -1)
	addText(screen, PREFIX + "Bg", u"<font=2><color=200,200,200>" + text("TXT_KEY_CASUAL_DASH_BG", ()) + "</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx - 34, iCy + 2, DASH_BG, -1)
	if len(g_items) > 0:
		addText(screen, PREFIX + "Clear", u"<font=2><color=200,200,200>" + text("TXT_KEY_CASUAL_DASH_CLEAR", ()) + "</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx - 34 - iWidth * 28 / 100, iCy + 2, DASH_CLEAR, -1)
	iCy += iLine

	# guided start
	if guide is not None:
		iDone = len(GUIDE_STEPS) - len(guide)
		addText(screen, PREFIX + "Guide", szFont + u"<color=255,220,120>" + text("TXT_KEY_CASUAL_GUIDE_TITLE", (iDone, len(GUIDE_STEPS))) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_GUIDE, -1)
		addText(screen, PREFIX + "GuideX", szFont + u"<color=200,200,200>x</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, iRx, iCy, DASH_GUIDE_HIDE, -1)
		iCy += iLine
		addText(screen, PREFIX + "Guide0", szFont + u"<color=120,230,120>></color> " + text("TXT_KEY_CASUAL_GUIDE_" + guide[0], ()) + "</font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_GUIDE, -1)
		iCy += iLine
		addText(screen, PREFIX + "Guide0R", u"<font=2><color=175,175,175>" + text("TXT_KEY_CASUAL_GUIDE_" + guide[0] + "_REC", ()) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx + 18, iCy, DASH_GUIDE, -1)
		iCy += iLine
		if len(guide) > 1:
			addText(screen, PREFIX + "Guide1", szFont + u"<color=150,150,150>" + text("TXT_KEY_CASUAL_GUIDE_NEXT", ()) + " " + text("TXT_KEY_CASUAL_GUIDE_" + guide[1], ()) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_GUIDE, -1)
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
			addText(screen, PREFIX + "Rec" + str(i), u"<font=2><color=175,175,175>" + text(szRec, ()) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx + 18, iCy, DASH_ITEM, i)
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
	columns = [iTx + iInner * 40 / 100, iTx + iInner * 50 / 100, iTx + iInner * 62 / 100, iTx + iInner * 75 / 100, iTx + iInner * 89 / 100, iRx]
	headers = ["TXT_KEY_CASUAL_KPI_CITIES", "TXT_KEY_CASUAL_KPI_POP", "TXT_KEY_CASUAL_KPI_REBELS", "TXT_KEY_CASUAL_KPI_GOLD", "TXT_KEY_CASUAL_KPI_POWER"]
	addText(screen, PREFIX + "KpiH", szFont + u"<color=170,170,170>" + text("TXT_KEY_CASUAL_KPI_PLAYER", ()) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_KPI, -1)
	for j in range(len(headers)):
		addText(screen, PREFIX + "KpiH" + str(j), szFont + u"<color=170,170,170>" + text(headers[j], ()) + "</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, columns[j + 1], iCy, DASH_KPI, -1)
	iCy += iLine
	for r in range(len(kpis)):
		row = kpis[r]
		szColor = u"<color=230,230,230>"
		if row[1] == iPlayer:
			szColor = u"<color=255,220,120>"
		szName = row[2]
		if len(szName) > 14:
			szName = szName[:13] + u"."
		addText(screen, PREFIX + "Kpi" + str(r), szFont + szColor + szName + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_KPI, -1)
		values = row[3:]
		for j in range(len(values)):
			addText(screen, PREFIX + "Kpi" + str(r) + "v" + str(j), szFont + szColor + unicode(values[j]) + "</color></font>", CvUtil.FONT_RIGHT_JUSTIFY, columns[j + 1], iCy, DASH_KPI, -1)
		iCy += iLine

	# independence and the royal army at the very bottom
	player = gc.getPlayer(iPlayer)
	iRebels = gc.getTeam(player.getTeam()).getRebelPercent()
	szIndep = text("TXT_KEY_CASUAL_DASH_INDEPENDENCE", (iRebels, player.getYieldRate(YieldTypes.YIELD_BELLS)))
	if iRebels >= 50:
		szIndep = "<color=120,230,120>" + szIndep + "</color>"
	addText(screen, PREFIX + "Indep", szFont + szIndep + "</font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_KPI, -1)
	iCy += iLine
	(iRoyal, iOwn) = armyStrength(player)
	addText(screen, PREFIX + "Army", szFont + u"<color=200,200,200>" + text("TXT_KEY_CASUAL_DASH_ARMY", (iRoyal, iOwn)) + "</color></font>", CvUtil.FONT_LEFT_JUSTIFY, iTx, iCy, DASH_KPI, -1)
	iCy += iLine


def handleClick(iData1, iData2):
	"""Returns True when the panel must be redrawn."""
	global g_bExpanded, g_bGuideHidden, g_bKpiExpanded, g_iBackground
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
		player = gc.getPlayer(gc.getGame().getActivePlayer())
		supplier = player.getCity(iSupplier)
		capital = player.getCity(iCapital)
		if supplier is None or supplier.isNone() or capital is None or capital.isNone():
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
			city = gc.getPlayer(gc.getGame().getActivePlayer()).getCity(iCity)
			if not city.isNone():
				CyCamera().JustLookAtPlot(city.plot())
		return False
	return False


def isDashWidget(iData1):
	return iData1 in (DASH_TOGGLE, DASH_CLEAR, DASH_DISMISS, DASH_ITEM, DASH_KPI, DASH_GUIDE, DASH_GUIDE_HIDE, DASH_ROUTE, DASH_BUILD, DASH_BG, DASH_KPI_TOGGLE)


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
	if iData1 == DASH_ITEM and 0 <= iData2 < len(g_items):
		item = g_items[iData2]
		szHelp = SEV_COLOR[item[0]] + text(SEV_KEY[item[0]], ()) + "</color>: " + item[2] + "\n" + text(item[3], ())
		if item[4] >= 0:
			szHelp += "\n" + text("TXT_KEY_CASUAL_HINT_CLICK", ())
		return szHelp
	return u""
