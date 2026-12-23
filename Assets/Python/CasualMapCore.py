#
# Colonization Casual: shared core of the fair maps (Casual 0.42)
#
# The scripts in PrivateMaps (Casual_...) only name their shape; everything else is here. One template piece of land
# is generated and copied for every colonial nation, so all nations get the same coast, the same prepared colony
# sites, the same rivers, forests, resources and lost city rumours, and the same distance to Europe.
#
# Map option "variant" (Casual 0.42):
# - fair: as above, every piece is a copy of the template
# - random: every piece has its own land, but made of the same parts: the sites, the way to Europe and the start kit are
#   the same, and in every zone of a piece (zoneOf) the number of hills, peaks, terrains, forests and resources of the
#   template is kept; only their places differ. Every nation has another main good (LEADS)
#
# Shapes:
# - strips, rivers, mountains, caribbean and isthmus: a band of rows per nation, copied north; the map wraps
#   north-south, so nobody sits at an edge
# - clover, islands and inland sea: four pieces in 2x2, mirrored at both middle axes; Europe lies at the west and the
#   east edge (inland sea: in the middle of the map).
#   With two or three nations the other pieces stay free: no tribe, no silver and no start kit there
#
# Template coordinates: x grows towards the open sea (the coast with the sites), y is the row inside the piece.
# realPlot(k, x, y) is the map plot of a template plot in copy k; copy 0 always belongs to a nation.
# This module stays loaded and is shared by all these scripts: getGridSize (called first for every new map) names the
# shape and forgets the map before.
#

from CvPythonExtensions import *

gc = CyGlobalContext()
localText = CyTranslator()

SHAPE_STRIPS = "strips"
SHAPE_CLOVER = "clover"
SHAPE_ISLANDS = "islands"
SHAPE_RIVERS = "rivers"
SHAPE_MOUNTAINS = "mountains"
SHAPE_CARIBBEAN = "caribbean"
SHAPE_ISTHMUS = "isthmus"
SHAPE_INLAND = "inland sea"
BAND_SHAPES = (SHAPE_STRIPS, SHAPE_RIVERS, SHAPE_MOUNTAINS, SHAPE_CARIBBEAN, SHAPE_ISTHMUS)

VARIANT_FAIR = 0	# values of the map option
VARIANT_RANDOM = 1

# Casual 0.41: one size for every map; the world size decides only about the number of nations (small 2, standard 3,
# large 4; CvInitCore::getCasualNations), so Casual S, M and L are played on the same land
STRIP_ROWS = 15		# rows of a band: 12 land rows and the channel
STRIP_COLONIST = 6	# width of the colonist land of the strips. Not narrower: the near village must stay the first village
STRIP_NATIVE = 13	# width of the native land
RIVER_COLONIST = 11	# river land: the canals and the inland sites need more room
LEAF_W = 31			# clover and islands: columns and rows of a quarter of the map
LEAF_H = 22
LEAF_COAST = 19
LEAF_COLONIST = 6
MOUNTAIN_COLONIST = 8	# mountains: columns between the coast and the chain
MOUNTAIN_PASSES = (6, 12)	# rows where the chain is open
CARIB_ROWS = 18		# caribbean: rows of a band: second island, home island and the water between
CARIB_MAINLAND = 8	# width of the shared mainland in the west
CARIB_HOME_WEST = 12	# first column of the home island
CARIB_NATIVE = 16	# columns below this one are native land (the mainland and the west of the home island)
VILLAGE_POOR = 16	# at most so many of the 25 plots around a village may give neither food nor furs (a rule of the game)
ISTHMUS_NATIVE = 15	# isthmus: width of the native land between both coasts: both tribes need room side by side
ISTHMUS_COLONIST = 6
INLAND_W = 24		# inland sea: columns and rows of a quarter of the map
INLAND_H = 22
INLAND_COAST = 12
INLAND_ARM = 4		# land rows at the north and the south edge that close the ring

CHANNEL = 3		# water rows between two bands (on the colonist side)
BRIDGE = 3		# land columns in the far west that link the bands
WEST_SEA = 2	# water columns at the west edge
SEA_GAP = 6		# open sea between the outermost coast and Europe
EUROPE_W = 5	# Europe columns at the edge
NEAR_VILLAGE = 6	# Casual 0.23: the first village of every nation is this many plots inland of one of its sites

CAPITAL_SITE = 1	# the site with the start kit (ensureStartKit); the ships start off its coast (computeStarts)
NATIVE_GAP = 2	# Casual 0.29: normal villages stay this many columns away from the colonist land (the near village is set apart)
CAPITAL_SEA_FOOD = 2
SITE_SEA_FOOD = 1

COLONIST_TERRAIN = [("TERRAIN_GRASS", 30), ("TERRAIN_PLAINS_FERTILE", 25), ("TERRAIN_PLAINS", 15),
	("TERRAIN_SAVANNAH", 10), ("TERRAIN_SHRUBLAND", 6), ("TERRAIN_WETLAND", 5), ("TERRAIN_MARSH", 4),
	("TERRAIN_ROCK_STEPPES", 5)]
NATIVE_TERRAIN = [("TERRAIN_GRASS", 20), ("TERRAIN_PLAINS", 18), ("TERRAIN_PLAINS_FERTILE", 15),
	("TERRAIN_SAVANNAH", 12), ("TERRAIN_SHRUBLAND", 10), ("TERRAIN_MARSH", 8), ("TERRAIN_WETLAND", 7),
	("TERRAIN_ROCK_STEPPES", 10)]
SITE_TERRAIN = ["TERRAIN_GRASS", "TERRAIN_PLAINS_FERTILE", "TERRAIN_GRASS"]
RING_TERRAIN = ["TERRAIN_PLAINS_FERTILE", "TERRAIN_PLAINS_FERTILE", "TERRAIN_GRASS", "TERRAIN_GRASS", "TERRAIN_PLAINS"]
POOR_TERRAIN = ["TERRAIN_MARSH", "TERRAIN_WETLAND", "TERRAIN_ROCK_STEPPES", "TERRAIN_SHRUBLAND"]
SEA_FOOD = ["BONUS_FISH", "BONUS_CRAB", "BONUS_SHRIMP"]	# in this order of preference
LAND_FOOD = ["BONUS_WHEAT", "BONUS_CORN", "BONUS_POTATO", "BONUS_BEANS"]	# no cattle: it gives no food since 0.10
SILVER_BONUS = "BONUS_GOLD"	# the silver deposit (its yield is silver since 0.10); ensureSilver() puts one in every band
# Casual 0.28: one silver deposit always lies in the work radius of the capital site, on a hill two plots west of it
SILVER_SITE = CAPITAL_SITE
# Casual: forest plots (lumber 3 or more) within radius 2 of every prepared site, the hill included
SITE_MIN_FOREST = 5
# Casual 0.29: the capital site always has this kit within its radius (wish after the game of 21.12.2026):
# two fish (CAPITAL_SEA_FOOD), a land food (feedSites), timber, ore, furs and exactly one of tobacco and sugar
KIT_TIMBER = ["BONUS_TIMBER"]
KIT_ORE = ["BONUS_IRON", "BONUS_MINERALS"]
KIT_FUR = ["BONUS_DEER", "BONUS_BIG_HORN"]
KIT_CASH = ["BONUS_TOBACCO", "BONUS_SUGAR"]
LUMBER_FEATURES = ["FEATURE_FOREST", "FEATURE_FOREST_EVERGREEN", "FEATURE_DENSE_FOREST", "FEATURE_JUNGLE",
	"FEATURE_TROPICAL_GROVES", "FEATURE_FOREST_TUNDRA", "FEATURE_ANCIENT_FOREST"]

# Casual 0.42, variant random: main good of a nation: (resource, terrain that takes the place of the grassland).
# Grassland (tobacco), plains (cotton) and savannah (sugar) give the same food and the same 3 of their good.
# Furs: no terrain of its own, the three kinds are mixed evenly and there is a second fur resource in the start kit
LEADS = [("BONUS_TOBACCO", "TERRAIN_GRASS"), ("BONUS_COTTON", "TERRAIN_PLAINS"), ("BONUS_SUGAR", "TERRAIN_SAVANNAH"),
	("BONUS_DEER", None)]
CASH_BONUS = ["BONUS_TOBACCO", "BONUS_COTTON", "BONUS_SUGAR"]
FIELD_TERRAIN = ["TERRAIN_GRASS", "TERRAIN_PLAINS", "TERRAIN_SAVANNAH"]
KIT_FUR_RANDOM = ["BONUS_DEER"]	# one kind only: the others give more furs
RIVER_MIN = 8	# variant random: with fewer river edges in a piece all pieces get the rivers of the richest one

# geometry and template, filled in by getGridSize() and setup()
G = {}
g_bDefault = False
g_starts = None

#
# small helpers
#

def lookup(enumClass, szKind, szType):
	"enum value of an XML type; -1 if this mod does not have it"
	if hasattr(enumClass, szType):
		return int(getattr(enumClass, szType))
	fnInfo = getattr(gc, "get%sInfo" % szKind)
	for i in range(getattr(gc, "getNum%sInfos" % szKind)()):
		if fnInfo(i).getType() == szType:
			return i
	return -1

def info(szType):
	return lookup(TerrainTypes, "Terrain", szType)

def featureType(szType):
	return lookup(FeatureTypes, "Feature", szType)

def bonusType(szType):
	return lookup(BonusTypes, "Bonus", szType)

def rand(iNum):
	if iNum <= 1:
		return 0
	return gc.getGame().getMapRand().get(iNum, "Casual fair map")

def pickWeighted(aList):
	iTotal = 0
	for (szType, iWeight) in aList:
		iTotal += iWeight
	iRoll = rand(iTotal)
	for (szType, iWeight) in aList:
		if iRoll < iWeight:
			return szType
		iRoll -= iWeight
	return aList[0][0]

def shuffled(aList):
	aList = list(aList)
	for i in range(len(aList) - 1, 0, -1):
		j = rand(i + 1)
		aList[i], aList[j] = aList[j], aList[i]
	return aList

def classifyPlayers():
	"colonial nations and native tribes, each sorted by player id"
	aColonial = []
	aNative = []
	for iPlayer in range(gc.getMAX_PLAYERS()):
		pPlayer = gc.getPlayer(iPlayer)
		if not pPlayer.isEverAlive():
			continue
		iCiv = pPlayer.getCivilizationType()
		if iCiv < 0:
			continue
		kCiv = gc.getCivilizationInfo(iCiv)
		if kCiv.isNative():
			aNative.append(iPlayer)
		elif kCiv.isEurope():
			continue
		elif kCiv.isWaterStart():
			aColonial.append(iPlayer)
	return aColonial, aNative

def countNations(iWorldSize):
	"colonial nations of the game; while they are not known yet, what the world size stands for"
	aColonial, aNative = classifyPlayers()
	if len(aColonial) >= 1:
		return len(aColonial)
	return min(4, max(2, int(iWorldSize) + 1))

def isBands():
	return G["shape"] in BAND_SHAPES

def isRandomVariant():
	return G.get("variant", VARIANT_FAIR) == VARIANT_RANDOM

def bandRows():
	if G["shape"] == SHAPE_CARIBBEAN:
		return CARIB_ROWS
	return STRIP_ROWS

def say(szText):
	print "Casual map (%s): %s" % (G.get("shape", "?"), szText)

def ringPlots(x, y, iRadius):
	aPlots = []
	for dy in range(-iRadius, iRadius + 1):
		for dx in range(-iRadius, iRadius + 1):
			if dx == 0 and dy == 0:
				continue
			aPlots.append((x + dx, y + dy))
	return aPlots

def templatePlot(x, y):
	"the map plot of a template plot in the piece at work: copy 0, in the variant random each copy in turn (selectPiece)"
	return gc.getMap().plotByIndex(G["real"][G["piece"]][y * G["tw"] + x])

def realPlot(k, x, y):
	return gc.getMap().plotByIndex(G["real"][k][y * G["tw"] + x])

#
# map script interface (the scripts add getDescription, getWrapY and getGridSize)
#

def isAdvancedMap():
	return False

def isClimateMap():
	return False

def isSeaLevelMap():
	return False

def getNumCustomMapOptions():
	return 1

def getCustomMapOptionName(argsList):
	return localText.getText("TXT_KEY_MAP_CASUAL_VARIANT", ())

def getNumCustomMapOptionValues(argsList):
	return 2

def getCustomMapOptionDescAt(argsList):
	if argsList[1] == VARIANT_RANDOM:
		return localText.getText("TXT_KEY_MAP_CASUAL_VARIANT_RANDOM", ())
	return localText.getText("TXT_KEY_MAP_CASUAL_VARIANT_FAIR", ())

def getCustomMapOptionDefault(argsList):
	return VARIANT_FAIR

def isRandomCustomMapOption(argsList):
	return False

def getWrapX():
	return False

def getTopLatitude():
	return 40

def getBottomLatitude():
	return 30

def isBonusIgnoreLatitude():
	return True

def shapeGridSize(szShape, argsList):
	"getGridSize of a script. Colonization: the numbers are the actual map size in plots"
	global g_starts
	if argsList[0] == -1:
		return []
	# 0.23: a new map must not use the starts and villages of the map before (the module stays loaded)
	g_starts = None
	G.clear()
	G["shape"] = szShape
	iNations = countNations(argsList[0])
	if isBands():
		iWidth = coastColumn() + 1 + SEA_GAP + EUROPE_W
		iHeight = iNations * bandRows()
	elif szShape == SHAPE_INLAND:
		iWidth = 2 * INLAND_W
		iHeight = 2 * INLAND_H
	else:
		iWidth = 2 * LEAF_W
		iHeight = 2 * LEAF_H
	say("%d nations, map %d x %d" % (iNations, iWidth, iHeight))
	return (iWidth, iHeight)

#
# geometry
#

def coastColumn():
	"the column of the colony sites at the coast"
	szShape = G["shape"]
	if szShape == SHAPE_STRIPS:
		return WEST_SEA + STRIP_NATIVE + STRIP_COLONIST - 1
	if szShape == SHAPE_RIVERS:
		return WEST_SEA + STRIP_NATIVE + RIVER_COLONIST - 1
	if szShape == SHAPE_MOUNTAINS:
		# one more column for the chain itself
		return WEST_SEA + STRIP_NATIVE + MOUNTAIN_COLONIST
	if szShape == SHAPE_CARIBBEAN:
		return 25
	if szShape == SHAPE_ISTHMUS:
		return EUROPE_W + SEA_GAP + 2 * ISTHMUS_COLONIST + ISTHMUS_NATIVE - 1
	if szShape == SHAPE_INLAND:
		return INLAND_COAST
	return LEAF_COAST

def isNativeLand(x, y):
	"land of the tribes: its own terrain mix, and villages may stand there"
	if G["shape"] == SHAPE_ISTHMUS and x < EUROPE_W + SEA_GAP + ISTHMUS_COLONIST:
		return False
	return x < G["nativeEnd"]

def siteSide(sx, sy):
	"on which side of the site the sea lies: 1 east, -1 west (the second coast of the isthmus)"
	if G["shape"] == SHAPE_ISTHMUS and sx < G["coast"]:
		return -1
	return 1

def europeAt(x, y):
	"the Europe zone of a template plot"
	if x >= G["europe"]:
		if G["shape"] == SHAPE_INLAND and y < INLAND_ARM + 5:
			return EuropeTypes.NO_EUROPE
		return EuropeTypes.EUROPE_EAST
	if G["shape"] == SHAPE_ISTHMUS and x < EUROPE_W:
		# the ocean in the west: the way to Europe takes longer there, for every nation
		return EuropeTypes.EUROPE_WEST
	return EuropeTypes.NO_EUROPE

def selectPiece(k):
	"variant random: the piece the functions with templatePlot work on"
	G["piece"] = k
	G["silver"] = G["silvers"][k]

def setup():
	mmap = gc.getMap()
	iWidth = mmap.getGridWidth()
	iHeight = mmap.getGridHeight()
	aColonial, aNative = classifyPlayers()
	G["W"] = iWidth
	G["H"] = iHeight
	G["piece"] = 0
	G["variant"] = VARIANT_FAIR
	if mmap.getCustomMapOption(0) == VARIANT_RANDOM:
		G["variant"] = VARIANT_RANDOM
	# copies: (column of x = 0, step per x, row of y = 0, step per y)
	if isBands():
		G["tw"] = iWidth
		iRows = bandRows()
		G["th"] = iRows
		iCopies = max(1, iHeight // iRows)
		G["copies"] = [(0, 1, k * iRows, 1) for k in range(iCopies)]
		G["homes"] = range(iCopies)
		G["nativeEnd"] = WEST_SEA + STRIP_NATIVE
		G["coast"] = coastColumn()
		if G["shape"] == SHAPE_RIVERS:
			setupRivers()
		elif G["shape"] == SHAPE_CARIBBEAN:
			# the second site on its own island in the south of the band, the capital on the home island
			G["nativeEnd"] = CARIB_NATIVE
			G["sites"] = [(G["coast"], 4), (G["coast"], 12)]
			G["seaSites"] = G["sites"]
			G["nearSpots"] = [(G["coast"] - NEAR_VILLAGE, 12)]
		elif G["shape"] == SHAPE_ISTHMUS:
			iWest = EUROPE_W + SEA_GAP
			G["nativeEnd"] = iWest + ISTHMUS_COLONIST + ISTHMUS_NATIVE
			G["sites"] = [(iWest, 6), (G["coast"], 11)]
			G["seaSites"] = G["sites"]
			G["nearSpots"] = [(G["coast"] - NEAR_VILLAGE, 11)]
		else:
			# cities work a radius of two plots (option TWO_PLOT_CITY_RADIUS, always on): sites at least 5 rows apart,
			# so neighbouring colonies never share a plot. Casual 0.28: two sites, centred on the land rows
			G["sites"] = [(G["coast"], 6), (G["coast"], 12)]
			G["seaSites"] = G["sites"]
	else:
		G["tw"] = LEAF_W
		G["th"] = LEAF_H
		# the first two copies are neighbours mirrored west-east: with two nations each has a free piece of its own to the north
		G["copies"] = [(LEAF_W, 1, 0, 1), (LEAF_W - 1, -1, 0, 1), (LEAF_W, 1, iHeight - 1, -1), (LEAF_W - 1, -1, iHeight - 1, -1)]
		iNations = len(aColonial)
		if iNations == 0:
			iNations = countNations(mmap.getWorldSize())
		G["homes"] = range(max(2, min(4, iNations)))
		G["coast"] = coastColumn()
		if G["shape"] == SHAPE_INLAND:
			# the coast faces the middle of the map
			G["tw"] = INLAND_W
			G["th"] = INLAND_H
			G["copies"] = [(0, 1, 0, 1), (iWidth - 1, -1, 0, 1), (0, 1, iHeight - 1, -1), (iWidth - 1, -1, iHeight - 1, -1)]
			G["nativeEnd"] = INLAND_COAST - LEAF_COLONIST + 1
			G["sites"] = [(INLAND_COAST, 16), (INLAND_COAST, 10)]
		else:
			G["nativeEnd"] = LEAF_COAST - LEAF_COLONIST + 1
			G["sites"] = [(LEAF_COAST, 7), (LEAF_COAST, 13)]
		G["seaSites"] = G["sites"]
	G["europe"] = G["tw"] - EUROPE_W
	if not G.has_key("nearSpots"):
		# Casual 0.23: the plots where the near village may stand, straight inland of each site, the capital site first
		aSites = [G["sites"][CAPITAL_SITE]] + [site for site in G["sites"] if site != G["sites"][CAPITAL_SITE]]
		G["nearSpots"] = [(sx - NEAR_VILLAGE, sy) for (sx, sy) in aSites]
	G["real"] = []
	G["source"] = [0] * (iWidth * iHeight)
	G["copyOf"] = [0] * (iWidth * iHeight)
	for (iColumn, iStepX, iRow, iStepY) in G["copies"]:
		aReal = []
		for y in range(G["th"]):
			for x in range(G["tw"]):
				iPlot = (iRow + iStepY * y) * iWidth + iColumn + iStepX * x
				G["source"][iPlot] = len(aReal)
				G["copyOf"][iPlot] = len(G["real"])
				aReal.append(iPlot)
		G["real"].append(aReal)
	G["tribes"] = (len(aNative) + len(G["homes"]) - 1) // len(G["homes"])
	warnUneven(len(aColonial), len(aNative))
	say("width %d, height %d, %d pieces of land, %d with a nation, sites %s, %d tribes per nation" % (iWidth, iHeight, len(G["copies"]), len(G["homes"]), str(G["sites"]), G["tribes"]))

def setupRivers():
	"""river land: a canal one plot wide runs inland from the sea and forks north and south to an inland site each; the
	capital lies on the coast next to the mouth, on the north or the south side. Ships only move straight through a
	canal bend, so all canal plots touch by their sides. The canals end in front of the native land and the outer rows
	of the band: all land of the band stays connected."""
	iCoast = G["coast"]
	iTrunk = 9
	iFork = iCoast - 5
	aCanal = [(x, iTrunk) for x in range(iFork, iCoast + 1)]
	for y in range(5, 13):
		if y != iTrunk:
			aCanal.append((iFork, y))
	aCanal.append((iFork - 1, 12))
	aCanal.append((iFork - 1, 5))
	aSites = [(iFork - 2, 12), (iCoast, 6), (iFork - 2, 5)]
	if rand(2) == 1:
		# upside down: land rows 3 to 14
		aCanal = [(x, CHANNEL + STRIP_ROWS - 1 - y) for (x, y) in aCanal]
		aSites = [(x, CHANNEL + STRIP_ROWS - 1 - y) for (x, y) in aSites]
	G["canal"] = aCanal
	G["sites"] = aSites
	G["seaSites"] = [aSites[CAPITAL_SITE]]
	# the near village stands inland of the two canal sites
	G["nearSpots"] = [(x - NEAR_VILLAGE, y) for (x, y) in (aSites[0], aSites[2])]

def warnUneven(iColonial, iTribes):
	"""log only: the tribes cannot be shared evenly (or the pieces do not match the colonial nations).
	Usual cause: an open slot became an AI colonial power, so there is one nation more than planned."""
	iHomes = len(G["homes"])
	if iTribes % iHomes == 0 and (iColonial == 0 or iColonial == iHomes):
		return
	say("WARNING %d colonial nations, %d homes, %d tribes - not one home per nation or the tribes do not split evenly, the starts will not be equal" % (iColonial, iHomes, iTribes))
	say("WARNING usual cause: an open slot became an AI colonial power. Close every slot that is not meant for a player or a tribe (see MEHRSPIELER.md)")

def nativeSpots(iPerHome):
	"positions of the tribe centres inside the template"
	iPerHome = max(1, iPerHome)
	if G["shape"] == SHAPE_INLAND:
		if iPerHome == 1:
			return [(3, 10)]
		return [(3, 16), (3, 6), (3, 3), (2, 13)][:iPerHome]
	if G["shape"] == SHAPE_CARIBBEAN:
		# one tribe on the home island, the others on the mainland
		return [(CARIB_HOME_WEST + 2, 12), (5, 8), (5, 14), (5, 2)][:iPerHome]
	if not isBands():
		if iPerHome == 1:
			return [(8, 10)]
		return [(8, 6), (8, 14), (4, 10), (11, 10)][:iPerHome]
	# one row of up to three tribes side by side, west to east, so that their territories do not reach into the next band
	iLand = STRIP_ROWS - CHANNEL
	iCols = min(iPerHome, 3)
	iRows = (iPerHome + iCols - 1) // iCols
	aSpots = []
	for j in range(iPerHome):
		iRow = j // iCols
		iCol = j % iCols
		y = CHANNEL + (2 * iRow + 1) * iLand // (2 * iRows)
		# Casual 0.29: centred in the land villages may use (NATIVE_GAP columns less, see getNativeVillagePlots)
		x = WEST_SEA + (2 * iCol + 1) * (STRIP_NATIVE - NATIVE_GAP) // (2 * iCols)
		if G["shape"] == SHAPE_ISTHMUS:
			# as far apart as the village land allows, so that their territories are sure (getNativeVillagePlots)
			iFirst = G["nativeEnd"] - ISTHMUS_NATIVE + NATIVE_GAP + 1
			iLast = G["nativeEnd"] - NATIVE_GAP - 2
			x = (iFirst + iLast) // 2
			if iCols > 1:
				x = iFirst + iCol * (iLast - iFirst) // (iCols - 1)
		aSpots.append((x, y))
	return aSpots

def isSiteArea(x, y, iRadius):
	for (sx, sy) in G["sites"]:
		if abs(sx - x) <= iRadius and abs(sy - y) <= iRadius:
			return True
	return False

#
# the template
#

def bandLand():
	"land of a band: a coast two columns deep, straight next to the colony sites; the bridge to the next band in the west"
	iCoast = G["coast"]
	aFixed = {}
	for (sx, sy) in G["seaSites"]:
		for dy in (-1, 0, 1):
			aFixed[sy + dy] = True
	for (x, y) in G.get("canal", []):
		if x == iCoast:
			for dy in (-1, 0, 1):
				aFixed[y + dy] = True
	aCoast = [iCoast] * STRIP_ROWS
	iOffset = 0
	for y in range(CHANNEL, STRIP_ROWS):
		if aFixed.has_key(y):
			aCoast[y] = iCoast
			continue
		iOffset = max(-2, min(0, iOffset + rand(3) - 1))
		aCoast[y] = iCoast + iOffset
	aLand = []
	for y in range(STRIP_ROWS):
		aRow = [False] * G["tw"]
		for x in range(WEST_SEA, G["tw"]):
			if y >= CHANNEL:
				aRow[x] = x <= aCoast[y] and (x, y) not in G.get("canal", [])
			else:
				aRow[x] = x < WEST_SEA + BRIDGE
		aLand.append(aRow)
	return aLand

def isthmusLand():
	"isthmus: land from ocean to ocean; the bands are linked by a bridge in the middle"
	iWest = EUROPE_W + SEA_GAP
	iEast = G["coast"]
	iBridge = (iWest + iEast) // 2 - 1
	aLand = []
	iW = 0
	iE = 0
	for y in range(STRIP_ROWS):
		aRow = [False] * G["tw"]
		iW = max(0, min(2, iW + rand(3) - 1))
		iE = max(0, min(2, iE + rand(3) - 1))
		(x0, x1) = (iWest + iW, iEast - iE)
		if abs(y - G["sites"][0][1]) <= 1:
			x0 = iWest
		if abs(y - G["sites"][1][1]) <= 1:
			x1 = iEast
		if y < CHANNEL:
			(x0, x1) = (iBridge, iBridge + 3)
		for x in range(x0, x1 + 1):
			aRow[x] = True
		aLand.append(aRow)
	return aLand

def caribbeanLand():
	"caribbean: the shared mainland in the west, the home island, a second island and a few islets"
	iRows = bandRows()
	iCoast = G["coast"]
	aLand = []
	iShore = 0
	for y in range(iRows):
		aRow = [False] * G["tw"]
		iShore = max(-1, min(0, iShore + rand(3) - 1))
		for x in range(WEST_SEA, WEST_SEA + CARIB_MAINLAND + iShore):
			aRow[x] = True
		aLand.append(aRow)
	# (centre row, half height, first column) of both islands; the sites lie at the middle of the east coast
	for (cy, iHalf, x0) in ((12, 4, CARIB_HOME_WEST), (4, 2, 17)):
		iMid = (x0 + iCoast) // 2
		fRadius = (iCoast - x0) / 2.0
		for y in range(cy - iHalf, cy + iHalf + 1):
			fWidth = fRadius * (1.0 - (abs(y - cy) / (iHalf + 0.6)) ** 2) ** 0.5
			iLeft = max(x0, int(iMid - fWidth + 0.5) + rand(2))
			iRight = min(iCoast, int(iMid + fWidth + 1.5) - rand(2))
			if abs(y - cy) <= 1:
				(iLeft, iRight) = (x0, iCoast)
			for x in range(iLeft, iRight + 1):
				aLand[y][x] = True
	# islets, one or two plots, never next to the islands: rows 7 and 0 are open water between them
	aSpots = shuffled([(12, 5), (13, 2), (14, 0), (27, 0), (27, 8), (22, 0)])
	for i in range(3):
		(x, y) = aSpots[i]
		aLand[y][x] = True
		if x < 20 and rand(2) == 0:
			aLand[y][x + 1] = True
	return aLand

def inlandLand():
	"inland sea: a ring of land around the sea; the arm in the south of the piece meets the next piece"
	iCoast = G["coast"]
	aLand = []
	iShore = 0
	aArm = []
	iArm = 0
	for x in range(G["tw"]):
		iArm = max(-1, min(0, iArm + rand(3) - 1))
		aArm.append(INLAND_ARM + iArm)
	for y in range(G["th"]):
		iShore = max(-1, min(1, iShore + rand(3) - 1))
		bFixed = False
		for (sx, sy) in G["sites"]:
			if abs(sy - y) <= 1:
				bFixed = True
		iEnd = iCoast + iShore
		if bFixed:
			iEnd = iCoast
		# the round corner of the sea
		iEnd += max(0, (INLAND_ARM + 3 - y) * 2)
		aRow = [False] * G["tw"]
		for x in range(G["tw"]):
			aRow[x] = x <= iEnd or y < aArm[x]
		aLand.append(aRow)
	return aLand

def chainPlots(aLand):
	"mountains: the closed chain between coast and highland, open only at the passes; a second column here and there"
	x = G["nativeEnd"]
	aChain = {}
	aRows = [y for y in range(CHANNEL, STRIP_ROWS) if y not in MOUNTAIN_PASSES]
	for y in aRows:
		aChain[(x, y)] = True
	for y in shuffled(aRows)[:5]:
		aChain[(x - 1, y)] = True
	return aChain

def leafLand():
	"""land of a clover leaf or a round island. The rows of the sites keep their coast, the rest of the shore varies by one
	plot. The leaf has a notch at its outer corner and a stem to the middle of the map, where all stems meet."""
	bClover = G["shape"] == SHAPE_CLOVER
	aFixed = {}
	for (sx, sy) in G["sites"]:
		for dy in (-1, 0, 1):
			aFixed[sy + dy] = True
	aLand = []
	iEast = 0
	iWest = 0
	for y in range(LEAF_H):
		aRow = [False] * G["tw"]
		iEast = max(-1, min(0, iEast + rand(3) - 1))
		iWest = max(0, min(1, iWest + rand(3) - 1))
		dy = abs(y - 10)
		if dy <= 9:
			if bClover:
				# fuller than a circle
				iHalf = int(9.3 * (1.0 - (dy / 9.6) ** 2.6) ** (1 / 2.6) + 0.5)
			else:
				iHalf = int((9.4 ** 2 - dy * dy) ** 0.5 + 0.5)
			iLeft = max(2, 11 - iHalf) + iWest
			iRight = min(LEAF_COAST, 11 + iHalf)
			if not aFixed.has_key(y):
				iRight += iEast
			for x in range(iLeft, iRight + 1):
				# the notch: a round bay at the outer corner
				if bClover and (x - 20) ** 2 + (y - 1) ** 2 < 25:
					continue
				aRow[x] = True
		if bClover:
			for x in range(0, 8):
				if abs(x + y - (LEAF_H - 1)) <= 1:
					aRow[x] = True
		aLand.append(aRow)
	return aLand

def isWaterAt(aPlot, iReal):
	iSource = G["source"][iReal]
	return aPlot[iSource // G["tw"]][iSource % G["tw"]] == PlotTypes.PLOT_OCEAN

def touchesLand(aPlot, x, y, bLand):
	"""a neighbour of the template plot is land (or water, if bLand is False); looks across the border of the piece,
	as if the neighbours were copies of it"""
	iReal = G["real"][0][y * G["tw"] + x]
	for (xx, yy) in ringPlots(iReal % G["W"], iReal // G["W"], 1):
		if xx < 0 or xx >= G["W"]:
			continue
		if isBands():
			yy = yy % G["H"]
		elif yy < 0 or yy >= G["H"]:
			continue
		if isWaterAt(aPlot, yy * G["W"] + xx) != bLand:
			return True
	return False

def buildTemplate():
	"fills G plot, terrain and silver for one piece of land"
	iW = G["tw"]
	iH = G["th"]
	PLOT_OCEAN = PlotTypes.PLOT_OCEAN
	aPlot = []
	aTerrain = []
	for y in range(iH):
		aPlot.append([PLOT_OCEAN] * iW)
		aTerrain.append(["TERRAIN_OCEAN"] * iW)
	aChain = {}
	if G["shape"] == SHAPE_ISTHMUS:
		aLand = isthmusLand()
	elif G["shape"] == SHAPE_CARIBBEAN:
		aLand = caribbeanLand()
	elif G["shape"] == SHAPE_INLAND:
		aLand = inlandLand()
	elif isBands():
		aLand = bandLand()
		if G["shape"] == SHAPE_MOUNTAINS:
			aChain = chainPlots(aLand)
	else:
		aLand = leafLand()

	for y in range(iH):
		for x in range(iW):
			if not aLand[y][x]:
				continue
			aPlot[y][x] = PlotTypes.PLOT_LAND
			bNative = isNativeLand(x, y)
			# clumps: half of the plots take the terrain of the plot to the west
			if x > 0 and aPlot[y][x - 1] == PlotTypes.PLOT_LAND and rand(2) == 0 and isNativeLand(x - 1, y) == bNative:
				aTerrain[y][x] = aTerrain[y][x - 1]
			elif bNative:
				aTerrain[y][x] = pickWeighted(NATIVE_TERRAIN)
			else:
				aTerrain[y][x] = pickWeighted(COLONIST_TERRAIN)
			iRoll = rand(100)
			if bNative:
				if iRoll < 4:
					aPlot[y][x] = PlotTypes.PLOT_PEAK
				elif iRoll < 19:
					aPlot[y][x] = PlotTypes.PLOT_HILLS
			else:
				if iRoll < 2:
					aPlot[y][x] = PlotTypes.PLOT_PEAK
				elif iRoll < 12:
					aPlot[y][x] = PlotTypes.PLOT_HILLS

	# no peaks next to water: not on the bridge, the stem or between canals, so no land is cut off
	for y in range(iH):
		for x in range(iW):
			if aPlot[y][x] == PlotTypes.PLOT_PEAK and (touchesLand(aPlot, x, y, False) or (isBands() and y < CHANNEL)):
				aPlot[y][x] = PlotTypes.PLOT_LAND
	# mountains: the chain; no other peaks next to it, so that both passes stay open
	for (x, y) in aChain.keys():
		for (xx, yy) in ringPlots(x, y, 1):
			if yy >= 0 and yy < iH and aPlot[yy][xx] == PlotTypes.PLOT_PEAK:
				aPlot[yy][xx] = PlotTypes.PLOT_LAND
	for (x, y) in aChain.keys():
		aPlot[y][x] = PlotTypes.PLOT_PEAK
	if len(aChain) > 0:
		for y in MOUNTAIN_PASSES:
			for x in (G["nativeEnd"] - 1, G["nativeEnd"]):
				aPlot[y][x] = PlotTypes.PLOT_LAND
	G["chain"] = aChain

	# the prepared colony sites
	for iSite in range(len(G["sites"])):
		(sx, sy) = G["sites"][iSite]
		for (x, y) in ringPlots(sx, sy, 2):
			if aPlot[y][x] == PlotTypes.PLOT_PEAK:
				aPlot[y][x] = PlotTypes.PLOT_LAND
			if aPlot[y][x] != PLOT_OCEAN and aTerrain[y][x] in POOR_TERRAIN:
				aTerrain[y][x] = "TERRAIN_GRASS"
		aPlot[sy][sx] = PlotTypes.PLOT_LAND
		aTerrain[sy][sx] = SITE_TERRAIN[iSite % len(SITE_TERRAIN)]
		aRing = []
		for (x, y) in ringPlots(sx, sy, 1):
			if (x - sx) * siteSide(sx, sy) > 0 and (sx, sy) in G["seaSites"]:
				aPlot[y][x] = PLOT_OCEAN
				aTerrain[y][x] = "TERRAIN_OCEAN"
			elif aPlot[y][x] != PLOT_OCEAN:
				aRing.append((x, y))
		aKinds = shuffled(RING_TERRAIN[:-1])
		iHill = rand(len(aRing))
		iKind = 0
		for i in range(len(aRing)):
			(x, y) = aRing[i]
			if i == iHill:
				aTerrain[y][x] = RING_TERRAIN[-1]
			else:
				aTerrain[y][x] = aKinds[iKind % len(aKinds)]
				iKind += 1
			if i == iHill:
				aPlot[y][x] = PlotTypes.PLOT_HILLS
			else:
				aPlot[y][x] = PlotTypes.PLOT_LAND

	# Casual 0.28: the silver hill of the capital site: outer ring, two plots inland, never on the hill of the first ring
	(sx, sy) = G["sites"][SILVER_SITE]
	aSilver = []
	for dy in (-1, 0, 1):
		(x, y) = (sx - 2, sy + dy)
		if y >= 0 and y < iH and aPlot[y][x] != PLOT_OCEAN:
			aSilver.append((x, y))
	G["silver"] = None
	if len(aSilver) > 0:
		(x, y) = aSilver[rand(len(aSilver))]
		aPlot[y][x] = PlotTypes.PLOT_HILLS
		if aTerrain[y][x] in POOR_TERRAIN:
			aTerrain[y][x] = "TERRAIN_PLAINS"
		G["silver"] = (x, y)

	# flat ground for the tribe centres (room for up to three tribes per nation) and flat grassland for the near village (0.23)
	aFlat = list(G["nearSpots"])
	for iPerHome in (1, 2, 3, G["tribes"]):
		aFlat += nativeSpots(iPerHome)
	for (x, y) in aFlat:
		aPlot[y][x] = PlotTypes.PLOT_LAND
		aTerrain[y][x] = "TERRAIN_GRASS"

	# water next to land is coast, the rest is ocean
	for y in range(iH):
		for x in range(iW):
			if aPlot[y][x] == PLOT_OCEAN:
				if touchesLand(aPlot, x, y, True):
					aTerrain[y][x] = "TERRAIN_COAST"
				else:
					aTerrain[y][x] = "TERRAIN_OCEAN"

	G["plot"] = aPlot
	G["terrain"] = aTerrain

def pieceValues(szKey):
	"a value per map plot from the values of the pieces"
	iW = G["tw"]
	aPieces = G[szKey]
	aResult = []
	for iPlot in range(len(G["source"])):
		i = G["source"][iPlot]
		aResult.append(aPieces[G["copyOf"][iPlot]][i // iW][i % iW])
	return aResult

def buildPieces():
	"the land of all pieces: copies of the template, in the variant random a piece of its own for each"
	iCopies = len(G["copies"])
	buildTemplate()
	if not isRandomVariant():
		G["plots"] = [G["plot"]] * iCopies
		G["terrains"] = [G["terrain"]] * iCopies
		G["silvers"] = [G["silver"]] * iCopies
		return
	buildRandomPieces()

def generatePlotTypes():
	global g_starts
	g_starts = None
	if G.has_key("villages"):
		del G["villages"]
	setup()
	buildPieces()
	return pieceValues("plots")

def generateTerrainTypes():
	if not G.has_key("terrain"):
		setup()
		buildPieces()
	aCache = {}
	aResult = []
	for szType in pieceValues("terrains"):
		if not aCache.has_key(szType):
			aCache[szType] = info(szType)
		aResult.append(aCache[szType])
	return aResult

def addLakes():
	"no extra lakes: they would only land in some pieces"
	return 0

#
# copy the template (copy 0) to the other copies
#

def forEachCopy(fn):
	mmap = gc.getMap()
	for k in range(1, len(G["copies"])):
		for i in range(len(G["real"][0])):
			fn(mmap.plotByIndex(G["real"][0][i]), mmap.plotByIndex(G["real"][k][i]))

def copyFeature(pSrc, pDst):
	pDst.setFeatureType(pSrc.getFeatureType(), pSrc.getFeatureVariety())

def opposite(eDirection):
	if eDirection == CardinalDirectionTypes.CARDINALDIRECTION_NORTH:
		return CardinalDirectionTypes.CARDINALDIRECTION_SOUTH
	if eDirection == CardinalDirectionTypes.CARDINALDIRECTION_SOUTH:
		return CardinalDirectionTypes.CARDINALDIRECTION_NORTH
	if eDirection == CardinalDirectionTypes.CARDINALDIRECTION_EAST:
		return CardinalDirectionTypes.CARDINALDIRECTION_WEST
	if eDirection == CardinalDirectionTypes.CARDINALDIRECTION_WEST:
		return CardinalDirectionTypes.CARDINALDIRECTION_EAST
	return eDirection

def riverTargets(k, x, y):
	"""map plots that hold the south edge and the east edge of the template plot (x, y) in copy k. The game stores a
	river on the south edge (isNOfRiver) and on the east edge (isWOfRiver) of a plot; in a mirrored copy these edges
	belong to the neighbour. None: the edge lies on the map border."""
	(iColumn, iStepX, iRow, iStepY) = G["copies"][k]
	iX = iColumn + iStepX * x
	iY = iRow + iStepY * y
	pSouth = None
	pEast = None
	iSouthY = iY
	if iStepY < 0:
		iSouthY = iY + 1
	iEastX = iX
	if iStepX < 0:
		iEastX = iX - 1
	if iSouthY < G["H"]:
		pSouth = gc.getMap().plot(iX, iSouthY)
	if iEastX >= 0:
		pEast = gc.getMap().plot(iEastX, iY)
	return (pSouth, pEast)

def copyRivers():
	mmap = gc.getMap()
	eNone = CardinalDirectionTypes.NO_CARDINALDIRECTION
	aRivers = []
	for y in range(G["th"]):
		for x in range(G["tw"]):
			pPlot = templatePlot(x, y)
			if pPlot.isNOfRiver() or pPlot.isWOfRiver():
				aRivers.append((x, y, pPlot.isNOfRiver(), pPlot.getRiverWEDirection(), pPlot.isWOfRiver(), pPlot.getRiverNSDirection()))
	for k in range(1, len(G["copies"])):
		for iPlot in G["real"][k]:
			mmap.plotByIndex(iPlot).setNOfRiver(False, eNone)
			mmap.plotByIndex(iPlot).setWOfRiver(False, eNone)
	for k in range(1, len(G["copies"])):
		(iColumn, iStepX, iRow, iStepY) = G["copies"][k]
		for (x, y, bSouth, eWE, bEast, eNS) in aRivers:
			(pSouth, pEast) = riverTargets(k, x, y)
			if bSouth and pSouth is not None:
				if iStepX < 0:
					eWE = opposite(eWE)
				pSouth.setNOfRiver(True, eWE)
			if bEast and pEast is not None:
				if iStepY < 0:
					eNS = opposite(eNS)
				pEast.setWOfRiver(True, eNS)
	if G["shape"] not in (SHAPE_STRIPS, SHAPE_RIVERS, SHAPE_CLOVER, SHAPE_ISLANDS):
		# Casual 0.42: only on the new maps, the four old ones stay as they were
		removeDeadRivers()

def copyBonus(pSrc, pDst):
	pDst.setBonusType(pSrc.getBonusType())

def copyImprovement(pSrc, pDst):
	pDst.setImprovementType(pSrc.getImprovementType())

def tidySites():
	"""each prepared site: the flat neighbours stay clear farmland, the hill next to it carries
	the forest (wood first, ore later), the city plot itself is clear; at least SITE_MIN_FOREST
	forest plots within radius 2"""
	eForest = featureType("FEATURE_FOREST")
	# Casual 0.28: the silver hill keeps no feature the deposit cannot lie under (forest is fine)
	eSilver = bonusType(SILVER_BONUS)
	if G.get("silver") is not None and eSilver >= 0:
		(x, y) = G["silver"]
		pPlot = templatePlot(x, y)
		if pPlot.getFeatureType() != FeatureTypes.NO_FEATURE and not pPlot.canHaveBonus(eSilver, True):
			pPlot.setFeatureType(FeatureTypes.NO_FEATURE, 0)
	for (sx, sy) in G["sites"]:
		templatePlot(sx, sy).setFeatureType(FeatureTypes.NO_FEATURE, 0)
		for (x, y) in ringPlots(sx, sy, 1):
			pPlot = templatePlot(x, y)
			if pPlot.isWater():
				continue
			if pPlot.isHills():
				if eForest >= 0 and pPlot.canHaveFeature(eForest):
					pPlot.setFeatureType(eForest, 0)
			else:
				pPlot.setFeatureType(FeatureTypes.NO_FEATURE, 0)
		# Casual: at least SITE_MIN_FOREST forest plots within radius 2. Only the outer ring gets new forest
		# (the flat neighbours stay farmland), never on a plot with a bonus, westmost plots first.
		# No randomness, and only band 0 is changed here: copyFeature gives every piece the same.
		aLumber = [featureType(szType) for szType in LUMBER_FEATURES]
		iForest = 0
		aCandidates = []
		for (x, y) in ringPlots(sx, sy, 2):
			pPlot = templatePlot(x, y)
			if pPlot.isWater():
				continue
			if pPlot.getFeatureType() in aLumber and pPlot.getFeatureType() >= 0:
				iForest += 1
			elif max(abs(x - sx), abs(y - sy)) == 2 and pPlot.getBonusType() == BonusTypes.NO_BONUS and not pPlot.isPeak():
				aCandidates.append((x, abs(y - sy), y))
		aCandidates.sort()
		for (x, dy, y) in aCandidates:
			if iForest >= SITE_MIN_FOREST or eForest < 0:
				break
			pPlot = templatePlot(x, y)
			if pPlot.canHaveFeature(eForest):
				pPlot.setFeatureType(eForest, 0)
				iForest += 1
		if iForest < SITE_MIN_FOREST:
			say("site (%d, %d) has only %d forest plots" % (sx, sy, iForest))

def setEurope():
	"""the outer columns: in the clover and on the islands that is the west and the east edge of the map, around the inland
	sea the middle; the isthmus has a second zone in the west (europeAt)"""
	mmap = gc.getMap()
	for iPlot in range(G["W"] * G["H"]):
		pPlot = mmap.plotByIndex(iPlot)
		eEurope = europeAt(G["source"][iPlot] % G["tw"], G["source"][iPlot] // G["tw"])
		if pPlot.isWater() and eEurope != EuropeTypes.NO_EUROPE:
			pPlot.setEurope(eEurope)
		else:
			pPlot.setEurope(EuropeTypes.NO_EUROPE)

def afterGeneration():
	if not G.has_key("plot"):
		setup()
	if isRandomVariant():
		dressRandomPieces()
		openVillageSpots()
		setEurope()
		return
	tidySites()
	for (x, y) in G["nearSpots"]:
		templatePlot(x, y).setFeatureType(FeatureTypes.NO_FEATURE, 0)
	copyRivers()
	forEachCopy(copyFeature)
	setEurope()

def feedSites():
	"""each prepared site gets sea food within the city radius (the capital site two, the
	others one) and a land food next to it. Sea food goes on coast plots, which a fisherman
	works straight from the city."""
	aSea = [bonusType(szType) for szType in SEA_FOOD]
	aLand = [bonusType(szType) for szType in LAND_FOOD]
	if isRandomVariant():
		aLand = shuffled(aLand)
	for iSite in range(len(G["sites"])):
		(sx, sy) = G["sites"][iSite]
		templatePlot(sx, sy).setBonusType(BonusTypes.NO_BONUS)
		iWanted = SITE_SEA_FOOD
		aSeaHere = aSea
		if iSite == CAPITAL_SITE:
			iWanted = CAPITAL_SEA_FOOD
			# Casual 0.29: the capital gets two real fish (crab and shrimp only if no fish fits)
			if aSea[0] >= 0:
				aSeaHere = [aSea[0]]
		# nearest water plots first, so the food is in the first ring where possible
		aWater = []
		for (x, y) in ringPlots(sx, sy, 2):
			pPlot = templatePlot(x, y)
			if pPlot.isWater():
				aWater.append((max(abs(x - sx), abs(y - sy)), abs(y - sy), x, y))
		aWater.sort()
		iHave = 0
		for (d, dy, x, y) in aWater:
			if templatePlot(x, y).getBonusType() in aSeaHere:
				iHave += 1
		for eBonus in aSeaHere + [e for e in aSea if e not in aSeaHere]:
			if eBonus < 0:
				continue
			for (d, dy, x, y) in aWater:
				if iHave >= iWanted:
					break
				pPlot = templatePlot(x, y)
				if pPlot.getBonusType() == BonusTypes.NO_BONUS and pPlot.canHaveBonus(eBonus, True):
					pPlot.setBonusType(eBonus)
					iHave += 1
		if iHave < iWanted:
			say("site %d has only %d sea food" % (iSite, iHave))
		aRing = [templatePlot(x, y) for (x, y) in ringPlots(sx, sy, 1)]
		bHas = False
		for pPlot in aRing:
			if not pPlot.isWater() and pPlot.getBonusType() in aLand:
				bHas = True
		for eBonus in aLand:
			if bHas or eBonus < 0:
				continue
			for pPlot in aRing:
				if not pPlot.isWater() and pPlot.getBonusType() == BonusTypes.NO_BONUS and pPlot.canHaveBonus(eBonus, True):
					pPlot.setBonusType(eBonus)
					bHas = True
					break

def addBonuses():
	global g_bDefault
	if g_bDefault:
		CyPythonMgr().allowDefaultImpl()
		return
	g_bDefault = True
	CyMapGenerator().addBonuses()
	g_bDefault = False
	if isRandomVariant():
		layRandomBonuses()
		clearFreePieces()
		return
	feedSites()
	# Casual 0.23: no resource under the near village; before ensureSilver, so the template keeps its silver
	for (x, y) in G["nearSpots"]:
		templatePlot(x, y).setBonusType(BonusTypes.NO_BONUS)
	ensureSilver()
	ensureStartKit()
	forEachCopy(copyBonus)
	clearFreePieces()

def clearFreePieces():
	"clover and islands with two or three nations: the free pieces have no silver and no start kit (land within 2 of the capital site)"
	eSilver = bonusType(SILVER_BONUS)
	aKit = ringPlots(G["sites"][CAPITAL_SITE][0], G["sites"][CAPITAL_SITE][1], 2)
	for k in range(len(G["copies"])):
		if k in G["homes"]:
			continue
		for y in range(G["th"]):
			for x in range(G["tw"]):
				pPlot = realPlot(k, x, y)
				if pPlot.getBonusType() == eSilver or ((x, y) in aKit and not pPlot.isWater()):
					pPlot.setBonusType(BonusTypes.NO_BONUS)

def ensureSilver():
	"""Casual 0.14: every band has at least one silver deposit, the only steady source of silver.
	Only band 0 is changed (map dice), forEachCopy(copyBonus) puts it at the same spot in every band.
	Preferred: a hill or peak in the colonist land outside the first ring of the prepared sites.
	Casual 0.28: first the deposit on the silver hill of the capital site (buildTemplate), whatever resource
	the dice put there."""
	eSilver = bonusType(SILVER_BONUS)
	if eSilver < 0:
		return
	if G.get("silver") is not None:
		(x, y) = G["silver"]
		pPlot = templatePlot(x, y)
		pPlot.setBonusType(BonusTypes.NO_BONUS)
		if pPlot.canHaveBonus(eSilver, True):
			pPlot.setBonusType(eSilver)
			say("silver deposit at the capital site, %d,%d for every nation" % (x, y))
		else:
			say("WARNING no silver deposit possible at %d,%d" % (x, y))
	if G["shape"] == SHAPE_MOUNTAINS and not isRandomVariant():
		highlandSilver()
	# Casual 0.16: silver anywhere in band 0 counts (not only on hills and peaks)
	for y in range(G["th"]):
		for x in range(G["tw"]):
			if templatePlot(x, y).getBonusType() == eSilver:
				return
	aColonist = []
	aOther = []
	for y in range(G["th"]):
		for x in range(G["tw"]):
			pPlot = templatePlot(x, y)
			if pPlot.isWater() or not (pPlot.isHills() or pPlot.isPeak()):
				continue
			if pPlot.getBonusType() != BonusTypes.NO_BONUS or isSiteArea(x, y, 1):
				continue
			if not pPlot.canHaveBonus(eSilver, True):
				continue
			if not isNativeLand(x, y):
				aColonist.append((x, y))
			else:
				aOther.append((x, y))
	aPlots = aColonist
	if len(aPlots) == 0:
		aPlots = aOther
	if len(aPlots) == 0:
		say("no plot for a silver deposit")
		return
	(x, y) = aPlots[rand(len(aPlots))]
	templatePlot(x, y).setBonusType(eSilver)
	say("silver deposit added at %d,%d for every nation" % (x, y))

def highlandSilver():
	"mountains: one more silver deposit on a hill behind the chain, the reward for the way over the passes"
	eSilver = bonusType(SILVER_BONUS)
	aHills = []
	aFlat = []
	for y in range(CHANNEL + 1, G["th"] - 1):
		for x in range(WEST_SEA + 1, G["nativeEnd"] - 1):
			pPlot = templatePlot(x, y)
			if pPlot.isPeak() or pPlot.isWater() or (x, y) in G["nearSpots"] or (x, y) in nativeSpots(G["tribes"]):
				continue
			if pPlot.getBonusType() == eSilver:
				return
			if pPlot.isHills():
				aHills.append((x, y))
			else:
				aFlat.append((x, y))
	for (x, y) in shuffled(aHills) + shuffled(aFlat):
		pPlot = templatePlot(x, y)
		eOld = pPlot.getBonusType()
		pPlot.setBonusType(BonusTypes.NO_BONUS)
		if pPlot.canHaveBonus(eSilver, True):
			pPlot.setBonusType(eSilver)
			say("silver deposit in the highland at %d,%d" % (x, y))
			return
		pPlot.setBonusType(eOld)
	say("no plot for silver in the highland")

def ensureStartKit():
	"""Casual 0.29: the capital site always has within its work radius: two fish and a
	land food (feedSites), timber, ore, furs and exactly one of tobacco and sugar (sugar needs savannah, so mostly
	tobacco). The second pass may replace a resource the kit does not need. Band 0 only, in a fixed plot
	order with the map dice: copyBonus gives every band the same; terrain and features changed here are copied
	at once (afterGeneration has copied them already)."""
	(sx, sy) = G["sites"][CAPITAL_SITE]
	eSilver = bonusType(SILVER_BONUS)
	aKeep = [bonusType(szType) for szType in SEA_FOOD + LAND_FOOD] + [eSilver]
	aLand = []
	for (x, y) in ringPlots(sx, sy, 2):
		pPlot = templatePlot(x, y)
		if not pPlot.isWater() and not pPlot.isPeak() and (x, y) != G.get("silver"):
			aLand.append((x, y))
	aTaken = []
	aChanged = []
	eForest = featureType("FEATURE_FOREST")
	eGrass = info("TERRAIN_GRASS")

	def place(aTypes, bHills, szForce):
		"""the first fitting free plot; else one with a resource the kit does not need; else (szForce) a
		plot made to fit: "forest" puts a forest on flat grassland, "grass" turns flat land into grassland,
		"lead" into the terrain of the main good (variant random)"""
		aBonus = [bonusType(szType) for szType in aTypes]
		aBonus = [e for e in aBonus if e >= 0]
		if len(aBonus) == 0:
			return False
		for (x, y) in aLand:
			if (x, y) not in aTaken and templatePlot(x, y).getBonusType() in aBonus:
				aTaken.append((x, y))
				return True
		for bFree in (True, False):
			for eBonus in aBonus:
				for (x, y) in aLand:
					pPlot = templatePlot(x, y)
					if (x, y) in aTaken or (bHills is not None and pPlot.isHills() != bHills):
						continue
					eOld = pPlot.getBonusType()
					if bFree and eOld != BonusTypes.NO_BONUS:
						continue
					if eOld in aKeep:
						continue
					# canHaveBonus is false on any plot that has a resource: test on the bare plot
					pPlot.setBonusType(BonusTypes.NO_BONUS)
					if pPlot.canHaveBonus(eBonus, True):
						pPlot.setBonusType(eBonus)
						aTaken.append((x, y))
						return True
					pPlot.setBonusType(eOld)
		if szForce is None:
			return False
		for (x, y) in aLand:
			pPlot = templatePlot(x, y)
			if (x, y) in aTaken or pPlot.isHills() or pPlot.getBonusType() in aKeep or max(abs(x - sx), abs(y - sy)) < 2:
				continue
			eOldTerrain = pPlot.getTerrainType()
			eOldFeature = pPlot.getFeatureType()
			iOldVariety = pPlot.getFeatureVariety()
			eOldBonus = pPlot.getBonusType()
			pPlot.setBonusType(BonusTypes.NO_BONUS)
			if szForce == "forest" and eForest >= 0:
				pPlot.setTerrainType(eGrass, False, False)
				pPlot.setFeatureType(eForest, 0)
			elif szForce == "grass":
				pPlot.setTerrainType(eGrass, False, False)
				pPlot.setFeatureType(FeatureTypes.NO_FEATURE, 0)
			elif szForce == "lead":
				pPlot.setTerrainType(info(szLeadTerrain), False, False)
				pPlot.setFeatureType(FeatureTypes.NO_FEATURE, 0)
			for eBonus in aBonus:
				if pPlot.canHaveBonus(eBonus, True):
					pPlot.setBonusType(eBonus)
					aTaken.append((x, y))
					aChanged.append((x, y))
					return True
			# nothing fits after all: the plot goes back to what it was
			pPlot.setTerrainType(eOldTerrain, False, False)
			pPlot.setFeatureType(eOldFeature, iOldVariety)
			pPlot.setBonusType(eOldBonus)
		return False

	# what feedSites put down counts as taken
	for (x, y) in aLand:
		if templatePlot(x, y).getBonusType() in aKeep:
			aTaken.append((x, y))
	aMissing = []
	bOre = place(KIT_ORE, True, None)
	if not bOre:
		# Casual 0.42: a second silver deposit took the only other hill
		for (x, y) in aLand:
			if templatePlot(x, y).getBonusType() == eSilver and templatePlot(x, y).isHills():
				templatePlot(x, y).setBonusType(BonusTypes.NO_BONUS)
				if (x, y) in aTaken:
					aTaken.remove((x, y))
		bOre = place(KIT_ORE, True, None)
	if not bOre:
		aMissing.append("ore")
	if not place(KIT_TIMBER, None, "forest"):
		aMissing.append("timber")
	aFur = KIT_FUR
	if isRandomVariant():
		aFur = KIT_FUR_RANDOM
	if not place(aFur, None, "forest"):
		aMissing.append("furs")
	aCash = list(KIT_CASH)
	szLead = None
	if isRandomVariant():
		(szLead, szLeadTerrain) = G["leads"][G["piece"]]
		aCash = [szLead]
	if rand(2) == 1:
		aCash.reverse()
	bCash = False
	for szType in aCash:
		if place([szType], False, None):
			bCash = True
			break
	if szLead == LEADS[-1][0]:
		# the fur nation: a second fur resource; a plot with trees first
		bCash = bCash or place([szLead], None, "forest")
	elif szLead is not None:
		bCash = bCash or place([szLead], False, "lead")
	else:
		bCash = bCash or place(["BONUS_TOBACCO"], False, "grass")
	if not bCash:
		aMissing.append("tobacco/sugar")
	# exactly one of them: the other (and a second one of the same) goes
	aCashBonus = [bonusType(szType) for szType in KIT_CASH]
	if isRandomVariant():
		aCashBonus = []		# the zone was empty before the kit
	for (x, y) in aLand:
		pPlot = templatePlot(x, y)
		if pPlot.getBonusType() in aCashBonus and (x, y) not in aTaken:
			pPlot.setBonusType(BonusTypes.NO_BONUS)
	# land food: feedSites puts it next to the site where it fits; if not, flat land is made grassland
	aFood = [bonusType(szType) for szType in LAND_FOOD]
	bFood = False
	for (x, y) in aLand:
		if templatePlot(x, y).getBonusType() in aFood:
			bFood = True
	if not bFood and not place(LAND_FOOD, False, "grass"):
		aMissing.append("food")
	for (x, y) in aChanged:
		if isRandomVariant():
			break
		pSrc = templatePlot(x, y)
		for k in range(1, len(G["copies"])):
			pDst = realPlot(k, x, y)
			pDst.setTerrainType(pSrc.getTerrainType(), False, False)
			pDst.setFeatureType(pSrc.getFeatureType(), pSrc.getFeatureVariety())
	aLumber = [featureType(szType) for szType in LUMBER_FEATURES]
	iForest = 0
	for (x, y) in aLand:
		if templatePlot(x, y).getFeatureType() in aLumber and templatePlot(x, y).getFeatureType() >= 0:
			iForest += 1
	if iForest < SITE_MIN_FOREST - 1:
		say("capital site has only %d forest plots after the kit" % iForest)
	if len(aMissing) > 0:
		say("WARNING the capital site lacks %s" % str(aMissing))
	else:
		say("capital site kit complete (%d plots made to fit)" % len(aChanged))

def addGoodies():
	global g_bDefault
	if g_bDefault:
		CyPythonMgr().allowDefaultImpl()
		return
	g_bDefault = True
	CyMapGenerator().addGoodies()
	g_bDefault = False
	if isRandomVariant():
		layRandomGoodies()
		checkParts()
		for k in range(len(G["copies"])):
			selectPiece(k)
			checkSeaways()
		selectPiece(0)
		return
	for (x, y) in G["nearSpots"]:
		templatePlot(x, y).setImprovementType(ImprovementTypes.NO_IMPROVEMENT)
	forEachCopy(copyImprovement)
	checkSymmetry()
	checkSeaways()

def checkSymmetry():
	"log how many plots differ from the template (should be 0) and how good the sites are"
	iDiff = 0
	for k in range(1, len(G["copies"])):
		bHome = k in G["homes"]
		for y in range(G["th"]):
			for x in range(G["tw"]):
				a = templatePlot(x, y)
				b = realPlot(k, x, y)
				(pSouth, pEast) = riverTargets(k, x, y)
				if (a.getPlotType() != b.getPlotType() or a.getTerrainType() != b.getTerrainType()
					or a.getFeatureType() != b.getFeatureType() or (bHome and a.getBonusType() != b.getBonusType())
					or a.getImprovementType() != b.getImprovementType() or a.getEurope() != b.getEurope()
					or (pSouth is not None and a.isNOfRiver() != pSouth.isNOfRiver())
					or (pEast is not None and a.isWOfRiver() != pEast.isWOfRiver())):
					iDiff += 1
	say("%d plots differ between the pieces" % iDiff)
	for (sx, sy) in G["sites"]:
		iFood = 0
		iWater = 0
		iBonus = 0
		for (x, y) in ringPlots(sx, sy, 1):
			pPlot = templatePlot(x, y)
			iFood += pPlot.calculateNatureYield(YieldTypes.YIELD_FOOD, TeamTypes.NO_TEAM, False)
			if pPlot.isWater():
				iWater += 1
			if pPlot.getBonusType() != BonusTypes.NO_BONUS:
				iBonus += 1
		say("site %d,%d food %d, water %d, resources %d, Europe in %d plots" % (sx, sy, iFood, iWater, iBonus, europeDistance(sx, sy)))

def europeDistance(sx, sy):
	iBest = G["tw"]
	for y in range(G["th"]):
		for x in range(G["tw"]):
			if europeAt(x, y) != EuropeTypes.NO_EUROPE:
				iBest = min(iBest, max(abs(x - sx), abs(y - sy)))
	return iBest

def checkSeaways():
	"log only: every prepared site has a water plot at its side from which ships reach Europe without a diagonal step"
	iW = G["tw"]
	aSeen = {}
	aOpen = []
	for y in range(G["th"]):
		for x in range(iW):
			if europeAt(x, y) != EuropeTypes.NO_EUROPE:
				aOpen.append((x, y))
	while len(aOpen) > 0:
		(x, y) = aOpen.pop()
		if x < 0 or x >= iW or y < 0 or y >= G["th"] or aSeen.has_key((x, y)) or not templatePlot(x, y).isWater():
			continue
		aSeen[(x, y)] = True
		aOpen += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
	iReached = 0
	for (x, y) in G["sites"]:
		if aSeen.has_key((x + siteSide(x, y), y)):
			iReached += 1
	say("ships reach %d of %d sites" % (iReached, len(G["sites"])))

#
# variant random (Casual 0.42): every piece has land of its own, made of the same parts
#

ZONE_CAPITAL = 0	# within 2 plots of the capital site: only the start kit lies here
ZONE_SITE = 1		# within 2 plots of another prepared site
ZONE_COLONIST = 2
ZONE_NATIVE = 3
ZONE_SITE_2 = 4		# river land: the third site
ZONES = (ZONE_CAPITAL, ZONE_SITE, ZONE_COLONIST, ZONE_NATIVE, ZONE_SITE_2)

def zoneOf(x, y):
	(cx, cy) = G["sites"][CAPITAL_SITE]
	if max(abs(x - cx), abs(y - cy)) <= 2:
		return ZONE_CAPITAL
	(cx, cy) = G["sites"][0]
	if max(abs(x - cx), abs(y - cy)) <= 2:
		return ZONE_SITE
	if isSiteArea(x, y, 2):
		return ZONE_SITE_2
	if isNativeLand(x, y):
		return ZONE_NATIVE
	return ZONE_COLONIST

def villageSpots():
	"""a grid of plots around every tribe centre, three rows apart, as villages stand. In every piece they are flat fields
	without a resource, so that the villages of all nations find the same places (getNativeVillagePlots)."""
	aSpots = []
	# where the tribes live side by side, only the plots on the far side of the centres surely belong to them
	iStep = 3
	if G["shape"] in (SHAPE_STRIPS, SHAPE_RIVERS, SHAPE_MOUNTAINS):
		iStep = 2
	elif isBands():
		iStep = 1
	for (cx, cy) in nativeSpots(G["tribes"]):
		for dy in (-3, 0, 3):
			for dx in (-iStep, 0, iStep):
				(x, y) = (cx + dx, cy + dy)
				if x >= 0 and y >= 0 and x < G["tw"] and y < G["th"] and isVillageLand(x, y) and (x, y) not in aSpots:
					aSpots.append((x, y))
	return aSpots

def clearVillageSpots(aPlot, aTerrain):
	for (x, y) in villageSpots():
		if aPlot[y][x] != PlotTypes.PLOT_OCEAN:
			aPlot[y][x] = PlotTypes.PLOT_LAND
			aTerrain[y][x] = "TERRAIN_GRASS"

def keptPlots(bPasses):
	"template plots that stay as buildTemplate made them: the sites with their first ring, villages, tribe centres, passes"
	aKept = {}
	for (sx, sy) in G["sites"]:
		aKept[(sx, sy)] = True
		for spot in ringPlots(sx, sy, 1):
			aKept[spot] = True
	for spot in list(G["nearSpots"]) + nativeSpots(G["tribes"]):
		aKept[spot] = True
	if G["shape"] == SHAPE_MOUNTAINS and bPasses:
		for y in range(CHANNEL, STRIP_ROWS):
			for x in range(G["nativeEnd"] - 2, G["nativeEnd"] + 2):
				aKept[(x, y)] = True
	return aKept

def zonePlots(aPlot):
	"the land plots of a piece by zone"
	aZones = {}
	for iZone in ZONES:
		aZones[iZone] = []
	for y in range(G["th"]):
		for x in range(G["tw"]):
			if aPlot[y][x] != PlotTypes.PLOT_OCEAN:
				aZones[zoneOf(x, y)].append((x, y))
	return aZones

def countValues(aSpots, aValues):
	aCount = {}
	for (x, y) in aSpots:
		aCount[aValues[y][x]] = aCount.get(aValues[y][x], 0) + 1
	return aCount

def matchValues(aSpots, aFree, aValues, aTarget, aAllowed, filler):
	"""changes values on free plots until every value stands as often on aSpots as in aTarget. A larger or smaller piece
	makes up the difference with the value filler. Only the values in aAllowed are touched."""
	aCount = countValues(aSpots, aValues)
	aFree = shuffled(aFree)
	aMissing = []
	for value in aAllowed:
		if value == filler:
			continue
		aMissing += [value] * max(0, aTarget.get(value, 0) - aCount.get(value, 0))
	for value in shuffled(aMissing):
		for (x, y) in aFree:
			old = aValues[y][x]
			if old in aAllowed and old != value and (old == filler or aCount.get(old, 0) > aTarget.get(old, 0)):
				aValues[y][x] = value
				aCount[old] -= 1
				aCount[value] = aCount.get(value, 0) + 1
				break
	for (x, y) in aFree:
		old = aValues[y][x]
		if old in aAllowed and old != filler and aCount[old] > aTarget.get(old, 0):
			aValues[y][x] = filler
			aCount[old] -= 1

def buildRandomPieces():
	"""the first piece is the template; for the others buildTemplate runs again with new dice. The best of some tries (as
	much land in every zone as the template) then gets the hills, peaks and terrains of the template, zone by zone."""
	iCopies = len(G["copies"])
	PLOT_OCEAN = PlotTypes.PLOT_OCEAN
	G["plots"] = [G["plot"]]
	G["terrains"] = [G["terrain"]]
	G["silvers"] = [G["silver"]]
	clearVillageSpots(G["plot"], G["terrain"])
	aBase = zonePlots(G["plot"])
	aKept = keptPlots(True)
	for spot in villageSpots():
		aKept[spot] = True
	for k in range(1, iCopies):
		aBest = None
		for iTry in range(15):
			buildTemplate()
			aZones = zonePlots(G["plot"])
			iDiff = 0
			for iZone in ZONES:
				iDiff += abs(len(aZones[iZone]) - len(aBase[iZone]))
			if aBest is None or iDiff < aBest[0]:
				aBest = (iDiff, G["plot"], G["terrain"], G["silver"], aZones)
			if iDiff <= 2:
				break
		(iDiff, aPlot, aTerrain, silver, aZones) = aBest
		clearVillageSpots(aPlot, aTerrain)
		for iZone in ZONES:
			aSpots = aZones[iZone]
			aFree = [spot for spot in aSpots if spot not in aKept and spot != silver]
			aInner = []
			for (x, y) in aFree:
				if not touchesLand(aPlot, x, y, False) and not (isBands() and y < CHANNEL):
					aInner.append((x, y))
			# peaks first (they must not cut off land at the coast), then hills
			aTarget = countValues(aBase[iZone], G["plots"][0])
			matchValues(aSpots, aInner, aPlot, aTarget, [PlotTypes.PLOT_PEAK, PlotTypes.PLOT_LAND], PlotTypes.PLOT_LAND)
			matchValues(aSpots, aFree, aPlot, aTarget, [PlotTypes.PLOT_LAND, PlotTypes.PLOT_HILLS], PlotTypes.PLOT_LAND)
			aTarget = countValues(aBase[iZone], G["terrains"][0])
			aKinds = list(aTarget.keys())
			for szType in countValues(aSpots, aTerrain).keys():
				if szType not in aKinds:
					aKinds.append(szType)
			# sorted: the order of a dictionary must not decide anything
			aKinds.sort()
			matchValues(aSpots, aFree, aTerrain, aTarget, aKinds, "TERRAIN_GRASS")
		G["plots"].append(aPlot)
		G["terrains"].append(aTerrain)
		G["silvers"].append(silver)
	# the main goods: another one for every nation, by swapping the grassland with the terrain of the good
	G["leads"] = shuffled(LEADS)
	while len(G["leads"]) < iCopies:
		G["leads"].append(LEADS[len(G["leads"]) % len(LEADS)])
	for k in range(iCopies):
		(szBonus, szTerrain) = G["leads"][k]
		aTerrain = G["terrains"][k]
		aZones = zonePlots(G["plots"][k])
		for iZone in ZONES:
			iField = 0
			for (x, y) in shuffled(aZones[iZone]):
				if G["plots"][k][y][x] == PlotTypes.PLOT_HILLS:
					# hills keep their terrain: savannah gives less ore
					continue
				if szTerrain is None:
					# furs: grassland, plains and savannah in turn
					if aTerrain[y][x] in FIELD_TERRAIN:
						aTerrain[y][x] = FIELD_TERRAIN[iField % len(FIELD_TERRAIN)]
						iField += 1
				elif aTerrain[y][x] == szTerrain:
					aTerrain[y][x] = "TERRAIN_GRASS"
				elif aTerrain[y][x] == "TERRAIN_GRASS":
					aTerrain[y][x] = szTerrain
	# the pieces meet with different coasts: coast and ocean for the whole map
	iMapW = G["W"]
	iMapH = G["H"]
	aAll = pieceValues("plots")
	for iPlot in range(len(aAll)):
		if aAll[iPlot] != PLOT_OCEAN:
			continue
		szType = "TERRAIN_OCEAN"
		for (xx, yy) in ringPlots(iPlot % iMapW, iPlot // iMapW, 1):
			if isBands():
				yy = yy % iMapH
			if xx >= 0 and xx < iMapW and yy >= 0 and yy < iMapH and aAll[yy * iMapW + xx] != PLOT_OCEAN:
				szType = "TERRAIN_COAST"
		i = G["source"][iPlot]
		G["terrains"][G["copyOf"][iPlot]][i // G["tw"]][i % G["tw"]] = szType
	selectPiece(0)

#
# rivers of the variant random
#

def riverEdges(aPieces):
	"""the river edges of each piece: (map plot, True for the south edge, start corner, end corner). A corner (x, y) is the
	south west corner of the plot (x, y)."""
	mmap = gc.getMap()
	aResult = {}
	for k in aPieces:
		aEdges = []
		for iPlot in G["real"][k]:
			pPlot = mmap.plotByIndex(iPlot)
			x = iPlot % G["W"]
			y = iPlot // G["W"]
			iNorth = y + 1
			if isBands():
				iNorth = iNorth % G["H"]
			if pPlot.isNOfRiver():
				(a, b) = ((x, y), (x + 1, y))
				if pPlot.getRiverWEDirection() == CardinalDirectionTypes.CARDINALDIRECTION_WEST:
					(a, b) = (b, a)
				aEdges.append((iPlot, True, a, b))
			if pPlot.isWOfRiver():
				(a, b) = ((x + 1, y), (x + 1, iNorth))
				if pPlot.getRiverNSDirection() == CardinalDirectionTypes.CARDINALDIRECTION_SOUTH:
					(a, b) = (b, a)
				aEdges.append((iPlot, False, a, b))
		aResult[k] = aEdges
	return aResult

def eraseEdge(iPlot, bSouth):
	pPlot = gc.getMap().plotByIndex(iPlot)
	if bSouth:
		pPlot.setNOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
	else:
		pPlot.setWOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)

def copyRandomRivers(kFrom):
	"all pieces get the rivers of one piece, but only where the land lies on both sides"
	mmap = gc.getMap()
	aAll = pieceValues("plots")
	aRivers = []
	for y in range(G["th"]):
		for x in range(G["tw"]):
			(pSouth, pEast) = riverTargets(kFrom, x, y)
			if pSouth is not None and pSouth.isNOfRiver():
				aRivers.append((x, y, True, pSouth.getRiverWEDirection()))
			if pEast is not None and pEast.isWOfRiver():
				aRivers.append((x, y, False, pEast.getRiverNSDirection()))
	(iColumn, iFromX, iRow, iFromY) = G["copies"][kFrom]
	for k in range(len(G["copies"])):
		if k == kFrom:
			continue
		for iPlot in G["real"][k]:
			eraseEdge(iPlot, True)
			eraseEdge(iPlot, False)
	for k in range(len(G["copies"])):
		if k == kFrom:
			continue
		(iColumn, iStepX, iRow, iStepY) = G["copies"][k]
		for (x, y, bSouth, eFlow) in aRivers:
			(pSouth, pEast) = riverTargets(k, x, y)
			if bSouth and pSouth is not None:
				iBelow = pSouth.getY() - 1
				if isBands():
					iBelow = iBelow % G["H"]
				if pSouth.isWater() or iBelow < 0 or mmap.plot(pSouth.getX(), iBelow).isWater():
					continue
				if iStepX != iFromX:
					eFlow = opposite(eFlow)
				pSouth.setNOfRiver(True, eFlow)
			elif not bSouth and pEast is not None:
				if pEast.isWater() or pEast.getX() + 1 >= G["W"] or mmap.plot(pEast.getX() + 1, pEast.getY()).isWater():
					continue
				if iStepY != iFromY:
					eFlow = opposite(eFlow)
				pEast.setWOfRiver(True, eFlow)

def removeDeadRivers():
	"""takes away river edges that end on dry land, from the end up: where two pieces meet, a copied river can stop or two
	can run against each other. A river may end in water or in another river."""
	mmap = gc.getMap()
	iMapW = G["W"]
	iMapH = G["H"]
	aEdges = []
	for aPiece in riverEdges(range(len(G["copies"]))).values():
		aEdges += aPiece
	aEdges.sort()
	iAll = len(aEdges)
	while True:
		aStart = {}
		for (iPlot, bSouth, a, b) in aEdges:
			aStart[a] = True
		aKeep = []
		for edge in aEdges:
			(x, y) = edge[3]
			bEnd = aStart.has_key(edge[3])
			for (xx, yy) in ((x - 1, y - 1), (x, y - 1), (x - 1, y), (x, y)):
				if isBands():
					yy = yy % iMapH
				if xx >= 0 and xx < iMapW and yy >= 0 and yy < iMapH and mmap.plot(xx, yy).isWater():
					bEnd = True
			if bEnd:
				aKeep.append(edge)
			else:
				eraseEdge(edge[0], edge[1])
		if len(aKeep) == len(aEdges):
			break
		aEdges = aKeep
	say("%d of %d river edges taken away: they ended on dry land" % (iAll - len(aEdges), iAll))

def matchRivers():
	"""the game lays the rivers with its own dice. The pieces with more river edges lose them from the springs down, until
	all have as many as the poorest; if that one has almost none, all get the rivers of the richest piece first."""
	aHomes = list(G["homes"])
	removeDeadRivers()
	aEdges = riverEdges(aHomes)
	aCounts = [(len(aEdges[k]), k) for k in aHomes]
	if min(aCounts)[0] < RIVER_MIN and max(aCounts)[0] >= RIVER_MIN:
		copyRandomRivers(max(aCounts)[1])
		removeDeadRivers()
		aEdges = riverEdges(aHomes)
		aCounts = [(len(aEdges[k]), k) for k in aHomes]
	iTarget = min(aCounts)[0]
	for k in aHomes:
		aHere = aEdges[k]
		while len(aHere) > iTarget:
			aFed = {}
			for aOther in aEdges.values():
				for (iPlot, bSouth, a, b) in aOther:
					aFed[b] = True
			aSprings = [edge for edge in aHere if not aFed.has_key(edge[2])]
			if len(aSprings) == 0:
				aSprings = aHere
			edge = aSprings[rand(len(aSprings))]
			eraseEdge(edge[0], edge[1])
			aHere.remove(edge)
	say("%d river edges per nation" % iTarget)

#
# forests, resources and lost city rumours of the variant random
#

def dressRandomPieces():
	"the sites, the rivers, and in every zone the same forests and other features as in the first piece"
	NO_FEATURE = FeatureTypes.NO_FEATURE
	matchRivers()
	for k in range(len(G["copies"])):
		selectPiece(k)
		tidySites()
		for (x, y) in G["nearSpots"]:
			templatePlot(x, y).setFeatureType(NO_FEATURE, 0)
	aLumber = [featureType(szType) for szType in LUMBER_FEATURES]
	eForest = featureType("FEATURE_FOREST")
	aKept = keptPlots(False)
	aBase = zonePlots(G["plots"][0])
	for k in range(1, len(G["copies"])):
		aZones = zonePlots(G["plots"][k])
		for iZone in ZONES:
			# what the first piece has, less what stands on the kept plots of this one
			aParts = []
			for (x, y) in aBase[iZone]:
				pPlot = realPlot(0, x, y)
				if pPlot.getFeatureType() != NO_FEATURE:
					aParts.append((pPlot.getFeatureType(), pPlot.getFeatureVariety()))
			aSpots = []
			for (x, y) in aZones[iZone]:
				pPlot = realPlot(k, x, y)
				if (x, y) not in aKept:
					pPlot.setFeatureType(NO_FEATURE, 0)
					if not pPlot.isPeak():
						aSpots.append((x, y))
				elif pPlot.getFeatureType() != NO_FEATURE:
					for part in aParts:
						if part[0] == pPlot.getFeatureType():
							aParts.remove(part)
							break
			aSpots = shuffled(aSpots)
			for (eFeature, iVariety) in shuffled(aParts):
				aTry = [(eFeature, iVariety)]
				if eFeature in aLumber:
					aTry.append((eForest, 0))
				bDone = False
				for (eTry, iTry) in aTry:
					for spot in aSpots:
						pPlot = realPlot(k, spot[0], spot[1])
						if pPlot.canHaveFeature(eTry):
							pPlot.setFeatureType(eTry, iTry)
							aSpots.remove(spot)
							bDone = True
							break
					if bDone:
						break
	selectPiece(0)

def openVillageSpots():
	"""the game founds no village where most of the land around is poor (villageSite). There a piece moves forests to the
	other land, so that the number of forests stays the same."""
	NO_FEATURE = FeatureTypes.NO_FEATURE
	aSpots = villageSpots()
	aKept = keptPlots(True)
	for k in range(len(G["copies"])):
		aFar = []
		for iZone in (ZONE_NATIVE, ZONE_COLONIST):
			for (x, y) in zonePlots(G["plots"][k])[iZone]:
				bFar = (x, y) not in aKept
				for (sx, sy) in aSpots:
					if abs(sx - x) <= 2 and abs(sy - y) <= 2:
						bFar = False
				if bFar:
					aFar.append((x, y))
		aFar = shuffled(aFar)
		for (sx, sy) in aSpots:
			aRing = [spot for spot in ringPlots(sx, sy, 2) if spot[0] >= 0 and spot[1] >= 0 and spot[0] < G["tw"] and spot[1] < G["th"]]
			aPoor = [(x, y) for (x, y) in aRing if isPoorPlot(realPlot(k, x, y))]
			# two spare: a resource may still bring a forest
			iMove = len(aPoor) - VILLAGE_POOR + 2
			for (x, y) in shuffled(aPoor):
				if iMove <= 0:
					break
				pPlot = realPlot(k, x, y)
				(eFeature, iVariety) = (pPlot.getFeatureType(), pPlot.getFeatureVariety())
				if eFeature == NO_FEATURE or pPlot.isWater() or pPlot.isPeak() or (x, y) in aKept or isSiteArea(x, y, 2):
					continue
				pPlot.setFeatureType(NO_FEATURE, 0)
				bMoved = False
				if not isPoorPlot(pPlot):
					for (xx, yy) in aFar:
						pFar = realPlot(k, xx, yy)
						if pFar.getFeatureType() == NO_FEATURE and not pFar.isPeak() and pFar.canHaveFeature(eFeature):
							pFar.setFeatureType(eFeature, iVariety)
							bMoved = True
							break
				if bMoved:
					iMove -= 1
				else:
					pPlot.setFeatureType(eFeature, iVariety)

def siteFood(k, sx, sy):
	iFood = 0
	for (x, y) in ringPlots(sx, sy, 2):
		iFood += realPlot(k, x, y).calculateNatureYield(YieldTypes.YIELD_FOOD, TeamTypes.NO_TEAM, False)
	return iFood

def fitsFeature(pPlot):
	"the forest or other feature on the plot may stand on its terrain"
	eFeature = pPlot.getFeatureType()
	if eFeature == FeatureTypes.NO_FEATURE:
		return True
	iVariety = pPlot.getFeatureVariety()
	pPlot.setFeatureType(FeatureTypes.NO_FEATURE, 0)
	bFits = pPlot.canHaveFeature(eFeature)
	pPlot.setFeatureType(eFeature, iVariety)
	return bFits

def shiftFood(k, sx, sy, iTarget):
	"brings the food around a site of one piece to the target, as far as its terrain allows"
	eFertile = info("TERRAIN_PLAINS_FERTILE")
	aField = [info(szType) for szType in FIELD_TERRAIN]
	iFood = siteFood(k, sx, sy)
	aSpots = shuffled(ringPlots(sx, sy, 2))
	# twice: only when no fertile plains are left, a field becomes shrubland (1 food)
	for iSpot in range(2 * len(aSpots)):
		(x, y) = aSpots[iSpot % len(aSpots)]
		if iFood == iTarget:
			break
		pPlot = realPlot(k, x, y)
		if pPlot.isWater() or pPlot.isPeak() or pPlot.getBonusType() != BonusTypes.NO_BONUS or (x, y) in G["sites"]:
			continue
		eOld = pPlot.getTerrainType()
		if iFood < iTarget and eOld in aField:
			eNew = eFertile
		elif iFood > iTarget and eOld == eFertile:
			eNew = info(G["leads"][k][1] or "TERRAIN_GRASS")
		elif iFood > iTarget and eOld in aField and iSpot >= len(aSpots) and not isSiteArea(x, y, 1):
			eNew = info("TERRAIN_SHRUBLAND")
		else:
			continue
		pPlot.setTerrainType(eNew, False, False)
		iNow = siteFood(k, sx, sy)
		if abs(iNow - iTarget) >= abs(iFood - iTarget) or not fitsFeature(pPlot):
			pPlot.setTerrainType(eOld, False, False)
		else:
			iFood = iNow
	return iFood

def balanceFood():
	"""every site gets the average food of all nations: grassland, plains and savannah (2) change with fertile plains (3).
	Where a piece cannot reach it, the others come to meet it."""
	aHomes = G["homes"]
	for (sx, sy) in G["sites"]:
		aFood = [siteFood(k, sx, sy) for k in aHomes]
		iTarget = (sum(aFood) + len(aHomes) // 2) // len(aHomes)
		for iTry in range(6):
			aFood = [shiftFood(k, sx, sy, iTarget) for k in aHomes]
			if min(aFood) == max(aFood):
				break
			iTarget = max([(abs(iFood - iTarget), iFood) for iFood in aFood])[1]

def layBonus(eBonus, aSpots, bForce):
	"""the resource on the first fitting free plot; bForce: else a flat plot is made to fit (grassland, plains and savannah
	give the same food)"""
	for (x, y) in aSpots:
		pPlot = templatePlot(x, y)
		if pPlot.getBonusType() == BonusTypes.NO_BONUS and pPlot.canHaveBonus(eBonus, True):
			pPlot.setBonusType(eBonus)
			return True
	if not bForce:
		return False
	eForest = featureType("FEATURE_FOREST")
	for (x, y) in aSpots:
		pPlot = templatePlot(x, y)
		if pPlot.isWater() or pPlot.isPeak() or pPlot.getBonusType() != BonusTypes.NO_BONUS:
			continue
		eTerrain = pPlot.getTerrainType()
		eFeature = pPlot.getFeatureType()
		iVariety = pPlot.getFeatureVariety()
		if eTerrain not in [info(szType) for szType in FIELD_TERRAIN]:
			continue
		for szType in FIELD_TERRAIN:
			pPlot.setTerrainType(info(szType), False, False)
			for eTry in (eFeature, FeatureTypes.NO_FEATURE, eForest):
				pPlot.setFeatureType(eTry, 0)
				if fitsFeature(pPlot) and pPlot.canHaveBonus(eBonus, True):
					pPlot.setBonusType(eBonus)
					return True
		pPlot.setTerrainType(eTerrain, False, False)
		pPlot.setFeatureType(eFeature, iVariety)
	return False

def layRandomBonuses():
	"""the resources the game gave the first piece, laid out anew in every piece: the same number per zone. Tobacco, cotton
	and sugar become the main good of the nation (one in three another of them, for sugar one in two), wheat, corn, potatoes and beans change
	among each other. The capital zone holds only the start kit."""
	NO_BONUS = BonusTypes.NO_BONUS
	aCash = [bonusType(szType) for szType in CASH_BONUS]
	aFood = [bonusType(szType) for szType in LAND_FOOD]
	aParts = []
	for y in range(G["th"]):
		for x in range(G["tw"]):
			pPlot = realPlot(0, x, y)
			eBonus = pPlot.getBonusType()
			if eBonus == NO_BONUS:
				continue
			if pPlot.isWater():
				if not isSiteArea(x, y, 2):
					aParts.append((-1, eBonus))
			elif zoneOf(x, y) != ZONE_CAPITAL:
				aParts.append((zoneOf(x, y), eBonus))
	if G["shape"] == SHAPE_MOUNTAINS and (ZONE_NATIVE, bonusType(SILVER_BONUS)) not in aParts:
		aParts.append((ZONE_NATIVE, bonusType(SILVER_BONUS)))
	# the rare ones first, while there is room: silver, then in the order of the first piece
	aParts = [part for part in aParts if part[1] == bonusType(SILVER_BONUS)] + [part for part in aParts if part[1] != bonusType(SILVER_BONUS)]
	iLost = 0
	for k in range(len(G["copies"])):
		selectPiece(k)
		aSea = []
		for y in range(G["th"]):
			for x in range(G["tw"]):
				pPlot = templatePlot(x, y)
				pPlot.setBonusType(NO_BONUS)
				if pPlot.isWater() and not isSiteArea(x, y, 2):
					aSea.append((x, y))
		feedSites()
		ensureSilver()
		ensureStartKit()
		aBlocked = list(G["nearSpots"]) + list(G["sites"]) + villageSpots()
		aZones = zonePlots(G["plots"][k])
		eLead = bonusType(G["leads"][k][0])
		iCash = 0
		for (iZone, eBonus) in aParts:
			if iZone == -1:
				if not layBonus(eBonus, shuffled(aSea), False):
					iLost += 1
				continue
			if eBonus in aCash:
				iOther = 3
				if G["leads"][k][0] == "BONUS_SUGAR":
					# rum sells for about 2 gold more than cigars, cloth and coats: every second one instead of every third
					iOther = 2
				if iCash % iOther != iOther - 1:
					eBonus = eLead
				else:
					aOther = [e for e in aCash if e != eLead]
					eBonus = aOther[rand(len(aOther))]
				iCash += 1
			elif eBonus in aFood:
				eBonus = aFood[rand(len(aFood))]
			aSpots = shuffled([spot for spot in aZones[iZone] if spot not in aBlocked])
			if layBonus(eBonus, aSpots, True):
				continue
			# no room in this zone: anywhere else but the capital zone
			aSpots = []
			for iOther in (ZONE_COLONIST, ZONE_NATIVE):
				aSpots += [spot for spot in aZones[iOther] if spot not in aBlocked]
			if not layBonus(eBonus, shuffled(aSpots), False):
				iLost += 1
				layBonus(eLead, shuffled(aSpots), True)
	selectPiece(0)
	balanceFood()
	aNames = [G["leads"][k][0] for k in G["homes"]]
	say("main goods %s, %d resources per nation outside the start kit, %d without room or replaced by the main good" % (str(aNames), len(aParts), iLost))

def layRandomGoodies():
	"every piece gets as many lost city rumours of each kind as the game gave the first one, land and sea apart"
	NO_IMPROVEMENT = ImprovementTypes.NO_IMPROVEMENT
	aParts = []
	aFirst = []
	for y in range(G["th"]):
		for x in range(G["tw"]):
			pPlot = realPlot(0, x, y)
			if isSiteArea(x, y, 1):
				# no rumour next to a colony site, for nobody
				pPlot.setImprovementType(NO_IMPROVEMENT)
			if pPlot.getImprovementType() != NO_IMPROVEMENT and (x, y) not in G["nearSpots"]:
				aParts.append((pPlot.isWater(), pPlot.getImprovementType()))
				aFirst.append((x, y))
	kGenerator = CyMapGenerator()
	# rumours keep a distance from each other: several tries, the one with the fewest left over stays
	aLaid = []
	for k in range(1, len(G["copies"])):
		selectPiece(k)
		aSpots = []
		for y in range(G["th"]):
			for x in range(G["tw"]):
				templatePlot(x, y).setImprovementType(NO_IMPROVEMENT)
				if (x, y) not in G["nearSpots"] and not isSiteArea(x, y, 1):
					aSpots.append((x, y))
		aBest = None
		for iTry in range(12):
			aDone = {}
			for iPart in shuffled(range(len(aParts))):
				(bWater, eImprovement) = aParts[iPart]
				for (x, y) in shuffled(aSpots):
					pPlot = templatePlot(x, y)
					if pPlot.isWater() == bWater and kGenerator.canPlaceGoodyAt(eImprovement, pPlot.getX(), pPlot.getY()):
						pPlot.setImprovementType(eImprovement)
						aDone[iPart] = (x, y)
						break
			for (x, y) in aDone.values():
				templatePlot(x, y).setImprovementType(NO_IMPROVEMENT)
			if aBest is None or len(aDone) > len(aBest):
				aBest = aDone
			if len(aBest) == len(aParts):
				break
		for iPart in aBest.keys():
			(x, y) = aBest[iPart]
			templatePlot(x, y).setImprovementType(aParts[iPart][1])
		aLaid.append((k, aBest))
	selectPiece(0)
	# what has no room in one piece goes from all the others too
	iLost = 0
	for iPart in range(len(aParts)):
		bAll = True
		for (k, aDone) in aLaid:
			if not aDone.has_key(iPart):
				bAll = False
		if bAll:
			continue
		iLost += 1
		(x, y) = aFirst[iPart]
		realPlot(0, x, y).setImprovementType(NO_IMPROVEMENT)
		for (k, aDone) in aLaid:
			if aDone.has_key(iPart):
				(x, y) = aDone[iPart]
				realPlot(k, x, y).setImprovementType(NO_IMPROVEMENT)
	for (x, y) in G["nearSpots"]:
		templatePlot(x, y).setImprovementType(NO_IMPROVEMENT)
	say("%d rumours per nation, %d taken away everywhere for lack of room" % (len(aParts) - iLost, iLost))

def pieceParts(k):
	"what a nation has: land, good land, hills, peaks, forests, river edges, resources, rumours, food at both sites"
	aGood = [info(szType) for szType in FIELD_TERRAIN + ["TERRAIN_PLAINS_FERTILE"]]
	aLumber = [featureType(szType) for szType in LUMBER_FEATURES]
	aCount = [0] * 8
	for iPlot in G["real"][k]:
		pPlot = gc.getMap().plotByIndex(iPlot)
		if pPlot.getBonusType() != BonusTypes.NO_BONUS:
			aCount[6] += 1
		if pPlot.getImprovementType() != ImprovementTypes.NO_IMPROVEMENT:
			aCount[7] += 1
		if pPlot.isWater():
			continue
		aCount[0] += 1
		if pPlot.getTerrainType() in aGood:
			aCount[1] += 1
		if pPlot.isHills():
			aCount[2] += 1
		if pPlot.isPeak():
			aCount[3] += 1
		if pPlot.getFeatureType() >= 0 and pPlot.getFeatureType() in aLumber:
			aCount[4] += 1
		if pPlot.isNOfRiver():
			aCount[5] += 1
		if pPlot.isWOfRiver():
			aCount[5] += 1
	for (sx, sy) in (G["sites"][CAPITAL_SITE], G["sites"][0]):
		aCount.append(siteFood(k, sx, sy))
	return aCount

def checkParts():
	"log only: the parts of every nation, and how far they lie apart"
	aAll = [pieceParts(k) for k in G["homes"]]
	aNames = ["land", "good land", "hills", "peaks", "forests", "rivers", "resources", "rumours", "food capital", "food site"]
	for i in range(len(aNames)):
		aValues = [aCount[i] for aCount in aAll]
		say("parts: %s %s" % (aNames[i], str(aValues)))
		if (max(aValues) - min(aValues)) * 10 > max(aValues) and max(aValues) - min(aValues) > 2:
			say("WARNING more than 10 percent apart: %s" % aNames[i])

#
# starting plots
#

def computeStarts():
	global g_starts
	if not G.has_key("real"):
		setup()
	aColonial, aNative = classifyPlayers()
	mmap = gc.getMap()
	iHomes = len(G["homes"])
	g_starts = {}
	aHomes = shuffled(range(iHomes))
	# Casual 0.29: the DLL gives every plot to the nearest start (casualInOwnStripe), so the line between two
	# nations lies halfway between their starts. Bands: the row nearest to the capital site whose lines on both sides
	# lie in the water channels, 3 plots off the coast. Clover and islands: the middle axes of the map, water anyway
	(mx, sy) = G["sites"][CAPITAL_SITE]
	my = sy
	if isBands():
		my = max((STRIP_ROWS - 1) // 2, min(sy, (STRIP_ROWS + 2 * CHANNEL - 1) // 2))
		if G["shape"] == SHAPE_CARIBBEAN:
			# half a band to the north and to the south lies the open water between the islands of two nations
			my = 8
	# more colonial nations than homes (the map size was fixed before all players were known): they share
	# a home, one plot further out to sea each, never into the Europe columns
	for i in range(len(aColonial)):
		k = aHomes[i % iHomes]
		x = min(mx + 3 + (i // iHomes), G["europe"] - 1)
		g_starts[aColonial[i]] = G["real"][k][my * G["tw"] + x]
	if len(aNative) > 0:
		# tribe i goes to home i % homes, so every nation gets the same number of tribes or one less;
		# the order is the player order, no dice
		aSpots = nativeSpots((len(aNative) + iHomes - 1) // iHomes)
		for i in range(len(aNative)):
			(x, y) = aSpots[(i // iHomes) % len(aSpots)]
			g_starts[aNative[i]] = G["real"][i % iHomes][y * G["tw"] + x]
	say("%d colonial nations, %d tribes, starts %s" % (len(aColonial), len(aNative), str(g_starts)))

def findStartingPlot(argsList):
	[iPlayer] = argsList
	if g_starts is None:
		computeStarts()
	if g_starts.has_key(iPlayer):
		return g_starts[iPlayer]
	CyPythonMgr().allowDefaultImpl()
	return -1

def normalizeStartingPlotLocations():
	"keep the starts where they are"
	return 0

#
# native villages (asked by the DLL when the tribes found their villages)
#

def plotDistance(x1, y1, x2, y2):
	"as the DLL counts it, with the north-south wrap of the bands"
	iDX = abs(x1 - x2)
	iDY = abs(y1 - y2)
	if isBands():
		iDY = min(iDY, G["H"] - iDY)
	return max(iDX, iDY) + min(iDX, iDY) // 2

def isVillageLand(x, y):
	"""template plots for normal villages. Casual 0.29: NATIVE_GAP columns free, so that a village's territory (radius 2)
	and the city distance of 3 leave the colonist land free"""
	if G["shape"] == SHAPE_CARIBBEAN:
		return x < G["nativeEnd"] - 1
	if G["shape"] == SHAPE_ISTHMUS and x < G["nativeEnd"] - ISTHMUS_NATIVE + NATIVE_GAP:
		return False
	return x < G["nativeEnd"] - NATIVE_GAP and not (isBands() and y < CHANNEL)

def isPoorPlot(pPlot):
	"gives neither food nor furs"
	if pPlot.isImpassable():
		return True
	eNoTeam = TeamTypes.NO_TEAM
	return pPlot.calculateNatureYield(YieldTypes.YIELD_FOOD, eNoTeam, False) < 1 and pPlot.calculateNatureYield(YieldTypes.YIELD_FUR, eNoTeam, False) < 2

def villageSite(k, x, y):
	"""how the game sees a village on this plot of a piece (CvPlayerAI::AI_foundValueNative): 0 = none possible,
	1 = at the coast (only for a tribe without any other place), 2 = with sea within two plots (counts only a quarter),
	3 = inland"""
	pPlot = realPlot(k, x, y)
	if pPlot.isWater() or pPlot.isPeak() or pPlot.isImpassable() or pPlot.getBonusType() != BonusTypes.NO_BONUS:
		return 0
	if pPlot.getFeatureType() != FeatureTypes.NO_FEATURE and gc.getFeatureInfo(pPlot.getFeatureType()).isNoCity():
		return 0
	iYields = 0
	for iYield in range(YieldTypes.NUM_YIELD_TYPES):
		if iYield != YieldTypes.YIELD_FOOD:
			iYields += pPlot.getYield(YieldTypes(iYield))
	if iYields == 0:
		return 0
	mmap = gc.getMap()
	iResult = 3
	iPoor = 0
	iSea = 0
	for dy in range(-2, 3):
		yy = pPlot.getY() + dy
		if isBands():
			yy = yy % G["H"]
		for dx in range(-2, 3):
			xx = pPlot.getX() + dx
			if xx < 0 or xx >= G["W"] or yy < 0 or yy >= G["H"]:
				continue
			pNear = mmap.plot(xx, yy)
			if isPoorPlot(pNear):
				iPoor += 1
			if pNear.isWater() and not pNear.isLake():
				iResult = min(iResult, 2)
				if abs(dx) <= 1 and abs(dy) <= 1:
					iSea += 1
					iResult = 1
	if iPoor > VILLAGE_POOR or iSea > 4:
		# more than two thirds of the 25 plots around it give neither food nor furs, or it is almost an island
		return 0
	return iResult

def getNativeVillagePlots(argsList):
	"""2 where a village stands for sure (Casual 0.23: the near village, one per nation, founded first by the
	tribe that owns the plot), 1 where a village may stand: the native land (so the colony sites stay free) of the
	pieces with a nation, and only where the tribe territories come out the same everywhere. The game hands out
	the territories by distance to the tribe centres plus up to 1.5 plots of dice; a plot is sure
	when its own centre is at least 2 plots nearer than any other. A village plot needs all plots
	within 3 to be sure, because the village choice looks at the land around it."""
	if G.has_key("villages"):
		return G["villages"]
	if not G.has_key("real"):
		setup()
	mmap = gc.getMap()
	iW = G["W"]
	iH = G["H"]
	aCentres = []
	for iPlayer in range(gc.getMAX_PLAYERS()):
		pPlayer = gc.getPlayer(iPlayer)
		if pPlayer.isEverAlive() and pPlayer.isNative():
			pPlot = pPlayer.getStartingPlot()
			if pPlot is not None and not pPlot.isNone():
				aCentres.append((pPlot.getX(), pPlot.getY()))
	aSure = [1] * (iW * iH)
	aOwner = [-1] * (iW * iH)
	for y in range(iH):
		for x in range(iW):
			if len(aCentres) == 0 or mmap.plot(x, y).isWater():
				continue
			aDist = []
			for c in range(len(aCentres)):
				(cx, cy) = aCentres[c]
				aDist.append((plotDistance(x, y, cx, cy), c))
			aDist.sort()
			aOwner[y * iW + x] = aDist[0][1]
			if len(aDist) > 1 and aDist[1][0] - aDist[0][0] < 2:
				aSure[y * iW + x] = 0
	# Casual 0.41: sure only if it is sure for every nation (a free piece next to a home changes the distances there)
	for i in range(G["tw"] * G["th"]):
		iSure = 1
		for k in G["homes"]:
			iSure = min(iSure, aSure[G["real"][k][i]])
		for k in G["homes"]:
			aSure[G["real"][k][i]] = iSure
	# plots of the pieces with a nation where a village may stand at all
	# Casual 0.42: land in every piece (the coasts differ in the variant random)
	aDry = {}
	for y in range(G["th"]):
		for x in range(G["tw"]):
			bDry = True
			for k in G["homes"]:
				if realPlot(k, x, y).isWater():
					bDry = False
			if bDry and isRandomVariant():
				# the game judges the plot itself: it has to be equally good for every nation
				iSite = villageSite(G["homes"][0], x, y)
				bDry = iSite > 0
				for k in G["homes"]:
					if villageSite(k, x, y) != iSite:
						bDry = False
			if bDry:
				aDry[(x, y)] = True
	aCandidates = []
	for k in G["homes"]:
		for y in range(G["th"]):
			for x in range(G["tw"]):
				if isVillageLand(x, y) and (x, y) in aDry:
					iPlot = G["real"][k][y * G["tw"] + x]
					aCandidates.append((iPlot % iW, iPlot // iW))
	iEnough = 6
	if isRandomVariant():
		# fewer plots are equally good for every nation, but they lie three apart (villageSpots)
		iEnough = 1
	# the widest safety margin that still leaves every tribe room for some villages
	aMargins = (3, 2, 1, 0)
	if isRandomVariant():
		# rather no second village for a tribe than one that the territory dice give to some nations only
		aMargins = (3, 2, 3)
	for iRadius in aMargins:
		aResult = [0] * (iW * iH)
		aPerTribe = [0] * max(1, len(aCentres))
		for (x, y) in aCandidates:
			bOk = True
			for dy in range(-iRadius, iRadius + 1):
				yy = y + dy
				if isBands():
					yy = yy % iH
				elif yy < 0 or yy >= iH:
					continue
				for dx in range(-iRadius, iRadius + 1):
					if x + dx >= 0 and x + dx < iW and not aSure[yy * iW + x + dx]:
						bOk = False
						break
				if not bOk:
					break
			if bOk:
				aResult[y * iW + x] = 1
				if aOwner[y * iW + x] >= 0:
					aPerTribe[aOwner[y * iW + x]] += 1
		# Casual 0.29: 6 instead of 12 sure plots per tribe are enough: with NATIVE_GAP the land is narrower, and a
		# smaller margin would let the territory dice decide (homes no longer equal with two tribes each)
		if min(aPerTribe) >= iEnough:
			break
	iCount = 0
	for i in aResult:
		iCount += i
	say("%d tribes, %d plots allowed for villages (margin %d), fewest per tribe %d" % (len(aCentres), iCount, iRadius, min(aPerTribe)))
	# Casual 0.23: the near village stands at the same spot for every nation. The first spot is preferred; another one
	# only if its territory is sure for more nations, so that the same tribe founds it everywhere. No dice.
	if len(aCentres) > 0:
		iBestSure = -1
		for (x, y) in G["nearSpots"]:
			iSure = 0
			for k in G["homes"]:
				iSure += aSure[G["real"][k][y * G["tw"] + x]]
			if iSure > iBestSure:
				iBestSure = iSure
				aNear = (x, y)
		for k in G["homes"]:
			aResult[G["real"][k][aNear[1] * G["tw"] + aNear[0]]] = 2
		say("near village at %d,%d for every nation, territory sure for %d of %d" % (aNear[0], aNear[1], iBestSure, len(G["homes"])))
	G["villages"] = aResult
	return aResult

def getNativeVillageOrder():
	"""all plots, sorted by their place in the template: where several plots are equally good for a village, every tribe
	takes the same one. In plot order the mirrored pieces would take the opposite corner."""
	aOrder = []
	for i in range(G["tw"] * G["th"]):
		for k in range(len(G["copies"])):
			aOrder.append(G["real"][k][i])
	return aOrder
