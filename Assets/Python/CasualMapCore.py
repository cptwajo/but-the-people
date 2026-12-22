#
# Colonization Casual: shared core of the fair maps (Casual 0.41)
#
# The scripts in PrivateMaps (Casual_Faire_Streifen, Casual_Kleeblatt, Casual_Inseln, Casual_Flussland) only name
# their shape; everything else is here. One template piece of land is generated and copied for every colonial
# nation, so all nations get the same coast, the same prepared colony sites, the same rivers, forests, resources
# and lost city rumours, and the same distance to Europe.
#
# Shapes:
# - strips and rivers: a band of rows per nation, copied north; the map wraps north-south, so nobody sits at an edge
# - clover and islands: four pieces in 2x2, mirrored at both middle axes; Europe lies at the west and the east edge.
#   With two or three nations the other pieces stay free: no tribe, no silver and no start kit there
#
# Template coordinates: x grows towards the open sea (the coast with the sites), y is the row inside the piece.
# realPlot(k, x, y) is the map plot of a template plot in copy k; copy 0 always belongs to a nation.
# This module stays loaded and is shared by the four scripts: getGridSize (called first for every new map) names the
# shape and forgets the map before.
#

from CvPythonExtensions import *

gc = CyGlobalContext()

SHAPE_STRIPS = "strips"
SHAPE_CLOVER = "clover"
SHAPE_ISLANDS = "islands"
SHAPE_RIVERS = "rivers"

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
	return G["shape"] in (SHAPE_STRIPS, SHAPE_RIVERS)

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
	"the map plot of a template plot in copy 0"
	return gc.getMap().plotByIndex(G["real"][0][y * G["tw"] + x])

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
	return 0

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
		iWidth = WEST_SEA + STRIP_NATIVE + SEA_GAP + EUROPE_W
		if szShape == SHAPE_STRIPS:
			iWidth += STRIP_COLONIST
		else:
			iWidth += RIVER_COLONIST
		iHeight = iNations * STRIP_ROWS
	else:
		iWidth = 2 * LEAF_W
		iHeight = 2 * LEAF_H
	say("%d nations, map %d x %d" % (iNations, iWidth, iHeight))
	return (iWidth, iHeight)

#
# geometry
#

def setup():
	mmap = gc.getMap()
	iWidth = mmap.getGridWidth()
	iHeight = mmap.getGridHeight()
	aColonial, aNative = classifyPlayers()
	G["W"] = iWidth
	G["H"] = iHeight
	# copies: (column of x = 0, step per x, row of y = 0, step per y)
	if isBands():
		G["tw"] = iWidth
		G["th"] = STRIP_ROWS
		iCopies = max(1, iHeight // STRIP_ROWS)
		G["copies"] = [(0, 1, k * STRIP_ROWS, 1) for k in range(iCopies)]
		G["homes"] = range(iCopies)
		G["nativeEnd"] = WEST_SEA + STRIP_NATIVE
		if G["shape"] == SHAPE_STRIPS:
			G["coast"] = G["nativeEnd"] + STRIP_COLONIST - 1
			# cities work a radius of two plots (option TWO_PLOT_CITY_RADIUS, always on): sites at least 5 rows apart,
			# so neighbouring colonies never share a plot. Casual 0.28: two sites, centred on the land rows
			G["sites"] = [(G["coast"], 6), (G["coast"], 12)]
			G["seaSites"] = G["sites"]
		else:
			G["coast"] = G["nativeEnd"] + RIVER_COLONIST - 1
			setupRivers()
	else:
		G["tw"] = LEAF_W
		G["th"] = LEAF_H
		# the first two copies are neighbours mirrored west-east: with two nations each has a free piece of its own to the north
		G["copies"] = [(LEAF_W, 1, 0, 1), (LEAF_W - 1, -1, 0, 1), (LEAF_W, 1, iHeight - 1, -1), (LEAF_W - 1, -1, iHeight - 1, -1)]
		iNations = len(aColonial)
		if iNations == 0:
			iNations = countNations(mmap.getWorldSize())
		G["homes"] = range(max(2, min(4, iNations)))
		G["coast"] = LEAF_COAST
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
	for (iColumn, iStepX, iRow, iStepY) in G["copies"]:
		aReal = []
		for y in range(G["th"]):
			for x in range(G["tw"]):
				iPlot = (iRow + iStepY * y) * iWidth + iColumn + iStepX * x
				G["source"][iPlot] = len(aReal)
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
	"a neighbour of the template plot is land (or water, if bLand is False); looks across the border of the piece"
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
	iW = G["tw"]
	iH = G["th"]
	PLOT_OCEAN = PlotTypes.PLOT_OCEAN
	aPlot = []
	aTerrain = []
	for y in range(iH):
		aPlot.append([PLOT_OCEAN] * iW)
		aTerrain.append(["TERRAIN_OCEAN"] * iW)
	if isBands():
		aLand = bandLand()
	else:
		aLand = leafLand()

	iNativeEnd = G["nativeEnd"]
	for y in range(iH):
		for x in range(iW):
			if not aLand[y][x]:
				continue
			aPlot[y][x] = PlotTypes.PLOT_LAND
			bNative = x < iNativeEnd
			# clumps: half of the plots take the terrain of the plot to the west
			if x > 0 and aPlot[y][x - 1] == PlotTypes.PLOT_LAND and rand(2) == 0 and (x - 1 < iNativeEnd) == bNative:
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
			if x > sx and (sx, sy) in G["seaSites"]:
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

def generatePlotTypes():
	global g_starts
	g_starts = None
	if G.has_key("villages"):
		del G["villages"]
	setup()
	buildTemplate()
	return [G["plot"][i // G["tw"]][i % G["tw"]] for i in G["source"]]

def generateTerrainTypes():
	if not G.has_key("terrain"):
		setup()
		buildTemplate()
	aCache = {}
	aResult = []
	for i in G["source"]:
		szType = G["terrain"][i // G["tw"]][i % G["tw"]]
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
	"the outer columns: in the clover and on the islands that is the west and the east edge of the map"
	mmap = gc.getMap()
	for iPlot in range(G["W"] * G["H"]):
		pPlot = mmap.plotByIndex(iPlot)
		if pPlot.isWater() and G["source"][iPlot] % G["tw"] >= G["europe"]:
			pPlot.setEurope(EuropeTypes.EUROPE_EAST)
		else:
			pPlot.setEurope(EuropeTypes.NO_EUROPE)

def afterGeneration():
	if not G.has_key("plot"):
		setup()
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
	# Casual 0.16: silver anywhere in band 0 counts (not only on hills and peaks)
	for y in range(G["th"]):
		for x in range(G["tw"]):
			if templatePlot(x, y).getBonusType() == eSilver:
				return
	aColonist = []
	aOther = []
	iNativeEnd = G["nativeEnd"]
	for y in range(G["th"]):
		for x in range(G["tw"]):
			pPlot = templatePlot(x, y)
			if pPlot.isWater() or not (pPlot.isHills() or pPlot.isPeak()):
				continue
			if pPlot.getBonusType() != BonusTypes.NO_BONUS or isSiteArea(x, y, 1):
				continue
			if not pPlot.canHaveBonus(eSilver, True):
				continue
			if x >= iNativeEnd:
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
		plot made to fit: "forest" puts a forest on flat grassland, "grass" turns flat land into grassland"""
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
	if not place(KIT_ORE, True, None):
		aMissing.append("ore")
	if not place(KIT_TIMBER, None, "forest"):
		aMissing.append("timber")
	if not place(KIT_FUR, None, "forest"):
		aMissing.append("furs")
	aCash = list(KIT_CASH)
	if rand(2) == 1:
		aCash.reverse()
	bCash = False
	for szType in aCash:
		if place([szType], False, None):
			bCash = True
			break
	if not bCash and not place(["BONUS_TOBACCO"], False, "grass"):
		aMissing.append("tobacco/sugar")
	# exactly one of them: the other (and a second one of the same) goes
	aCashBonus = [bonusType(szType) for szType in KIT_CASH]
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
		say("site %d,%d food %d, water %d, resources %d, Europe in %d plots" % (sx, sy, iFood, iWater, iBonus, G["europe"] - sx))

def checkSeaways():
	"log only: every prepared site has a water plot at its side from which ships reach Europe without a diagonal step"
	iW = G["tw"]
	aSeen = {}
	aOpen = [(G["europe"], y) for y in range(G["th"])]
	while len(aOpen) > 0:
		(x, y) = aOpen.pop()
		if x < 0 or x >= iW or y < 0 or y >= G["th"] or aSeen.has_key((x, y)) or not templatePlot(x, y).isWater():
			continue
		aSeen[(x, y)] = True
		aOpen += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
	iReached = 0
	for (x, y) in G["sites"]:
		if aSeen.has_key((x + 1, y)):
			iReached += 1
	say("ships reach %d of %d sites" % (iReached, len(G["sites"])))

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
	return x < G["nativeEnd"] - NATIVE_GAP and not (isBands() and y < CHANNEL)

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
	aCandidates = []
	for k in G["homes"]:
		for y in range(G["th"]):
			for x in range(G["tw"]):
				if isVillageLand(x, y) and not realPlot(k, x, y).isWater():
					iPlot = G["real"][k][y * G["tw"] + x]
					aCandidates.append((iPlot % iW, iPlot // iW))
	# the widest safety margin that still leaves every tribe room for some villages
	for iRadius in (3, 2, 1, 0):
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
		if min(aPerTribe) >= 6:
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
