#
# Colonization Casual: Faire Streifen (fair strips)
#
# One band of land is generated and copied for every colonial nation, so all
# nations get the same coast, the same two prepared colony sites, the same
# rivers, forests, resources and lost city rumours, and the same distance to
# Europe. The map wraps north-south, so no band sits at a map edge: every
# nation has a neighbour on both sides. The natives live in the shared land in
# the west, one or more tribes per band.
#
# Only the native villages themselves are placed later by the game (from the
# tribe territories); they come out the same in each band as far as the game's
# territory dice allow. One village per band is fixed: it stands in the colonist
# land, exactly NEAR_VILLAGE plots west of a prepared colony site (Casual 0.23).
#

from CvPythonExtensions import *

gc = CyGlobalContext()
localText = CyTranslator()

# band height, colonist land width, native land width per strip size option. The strip size is
# a map option of its own because the world size also fixes the number of native tribes
# (tiny 3, small 4, standard 7, large 9, huge 12): pick the world size for the tribes and the
# strip size for the land.
# The colonist land is narrow on purpose: the native villages start right behind it. Only the near
# village of each band (NEAR_VILLAGE) stands in front of that line, the same on every strip size.
# Casual 0.28: a smaller colonist land: two prepared coastal sites instead of three, 14/15/17 rows instead of
# 18/20/24 and 6/6/7 plots wide instead of 7/9/11: two colonies and a few plots more, a third colony fits only
# staggered or inland (wish after the game of 21.12.2026). Not narrower than 6: the near village (NEAR_VILLAGE)
# must stay the first village, 6 plots from its site. The native land is wider (12/13/16 instead of 8/10/12), so
# that the lower bands keep about as many villages; the first village stays 6 plots from its site
BAND_SIZES = [
	(14, 6, 12),	# 14 rows: 11 land rows, two sites 6 rows apart with their full two-plot radius
	(15, 6, 13),
	(17, 7, 16),
]
BAND_SIZE_KEYS = ["TXT_KEY_MAP_CASUAL_FAIR_STRIPS_SIZE_SMALL", "TXT_KEY_MAP_CASUAL_FAIR_STRIPS_SIZE_MEDIUM",
	"TXT_KEY_MAP_CASUAL_FAIR_STRIPS_SIZE_LARGE"]

CHANNEL = 3		# water rows between two bands (on the colonist side)
BRIDGE = 3		# land columns in the far west that link the bands
WEST_SEA = 2	# water columns at the west edge
SEA_GAP = 6		# open sea between the outermost coast and Europe
EUROPE_W = 5	# Europe columns at the east edge
NUM_SITES = 2	# Casual 0.28: two instead of three
NEAR_VILLAGE = 6	# Casual 0.23: the first village of every band is this many plots west of one of its sites

OPTION_SIZE = 0
OPTION_NATIONS = 1
DEFAULT_SIZE = 1
CAPITAL_SITE = 1	# the site with the start kit (ensureStartKit); the ships start off its coast, a few rows nearer the middle (computeStarts)
NATIVE_GAP = 2	# Casual 0.29: normal villages stay this many columns west of the colonist land (the near village is set apart)
CAPITAL_SEA_FOOD = 2
SITE_SEA_FOOD = 1
DEFAULT_NATIONS = 4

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

# geometry and template, filled in by setup()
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
	return gc.getGame().getMapRand().get(iNum, "Casual fair strips")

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

def countBands():
	aColonial, aNative = classifyPlayers()
	if len(aColonial) >= 1:
		return len(aColonial)
	iNations = gc.getMap().getCustomMapOption(OPTION_NATIONS) + 2
	if iNations < 2 or iNations > 8:
		iNations = DEFAULT_NATIONS
	return iNations

def bandSize():
	iSize = gc.getMap().getCustomMapOption(OPTION_SIZE)
	if iSize < 0 or iSize >= len(BAND_SIZES):
		iSize = DEFAULT_SIZE
	return BAND_SIZES[iSize]

def ringPlots(x, y, iRadius):
	aPlots = []
	for dy in range(-iRadius, iRadius + 1):
		for dx in range(-iRadius, iRadius + 1):
			if dx == 0 and dy == 0:
				continue
			aPlots.append((x + dx, y + dy))
	return aPlots

#
# map script interface
#

def getDescription():
	return "TXT_KEY_MAP_CASUAL_FAIR_STRIPS_DESCR"

def isAdvancedMap():
	return False

def isClimateMap():
	return False

def isSeaLevelMap():
	return False

def getNumCustomMapOptions():
	return 2

def getCustomMapOptionName(argsList):
	[iOption] = argsList
	if iOption == OPTION_SIZE:
		return localText.getText("TXT_KEY_MAP_CASUAL_FAIR_STRIPS_SIZE", ())
	return localText.getText("TXT_KEY_MAP_CASUAL_FAIR_STRIPS_NATIONS", ())

def getNumCustomMapOptionValues(argsList):
	[iOption] = argsList
	if iOption == OPTION_SIZE:
		return len(BAND_SIZES)
	return 7

def getCustomMapOptionDescAt(argsList):
	[iOption, iSelection] = argsList
	if iOption == OPTION_SIZE:
		return localText.getText(BAND_SIZE_KEYS[iSelection], ())
	return u"%d" % (iSelection + 2)

def getCustomMapOptionDefault(argsList):
	[iOption] = argsList
	if iOption == OPTION_SIZE:
		return DEFAULT_SIZE
	return DEFAULT_NATIONS - 2

def isRandomCustomMapOption(argsList):
	return False

def getWrapX():
	return False

def getWrapY():
	return True

def getTopLatitude():
	return 40

def getBottomLatitude():
	return 30

def isBonusIgnoreLatitude():
	return True

def getGridSize(argsList):
	"Colonization: the numbers are the actual map size in plots"
	global g_starts
	if argsList[0] == -1:
		return []
	# 0.23: a new map must not use the starts and villages of the map before (the module stays loaded)
	g_starts = None
	G.clear()
	(iBand, iColonist, iNative) = bandSize()
	iWidth = WEST_SEA + iNative + iColonist + SEA_GAP + EUROPE_W
	iBands = countBands()
	print "Casual fair strips: %d bands of %d rows, map %d x %d" % (iBands, iBand, iWidth, iBands * iBand)
	return (iWidth, iBands * iBand)

#
# the template band
#

def setup():
	mmap = gc.getMap()
	iWidth = mmap.getGridWidth()
	iHeight = mmap.getGridHeight()
	(iBand, iColonist, iNative) = bandSize()
	iBands = max(1, iHeight // iBand)
	G["W"] = iWidth
	G["H"] = iHeight
	G["band"] = iBand
	G["bands"] = iBands
	G["colonist"] = iColonist
	G["native"] = iNative
	G["coast"] = WEST_SEA + iNative + iColonist - 1
	G["europe"] = iWidth - EUROPE_W
	iLand = iBand - CHANNEL
	G["sites"] = []
	# cities work a radius of two plots (option TWO_PLOT_CITY_RADIUS, always on, size does not change it):
	# sites at least 5 rows apart, so neighbouring colonies never share a plot
	iStep = max(5, int(round(iLand / float(NUM_SITES))))
	iMid = CHANNEL + iLand // 2
	# Casual 0.28: the sites are centred on the land rows (with three sites the same rows as before)
	iFirst = iMid - ((NUM_SITES - 1) * iStep) // 2
	for iSite in range(NUM_SITES):
		G["sites"].append((G["coast"], iFirst + iSite * iStep))
	aColonial, aNative = classifyPlayers()
	G["tribes"] = (len(aNative) + iBands - 1) // iBands
	warnUneven(len(aColonial), len(aNative), iBands)
	print "Casual fair strips: width %d, height %d, %d bands, sites %s, %d tribes per band" % (iWidth, iHeight, iBands, str(G["sites"]), G["tribes"])

def warnUneven(iColonial, iTribes, iBands):
	"""log only: the tribes cannot be shared evenly (or the bands do not match the colonial nations).
	Usual cause: an open slot became an AI colonial power, so there is one band more than planned."""
	if iTribes % iBands == 0 and (iColonial == 0 or iColonial == iBands):
		return
	print "Casual fair strips: WARNING %d colonial nations, %d bands, %d tribes - not one band per nation or the tribes do not split evenly over the bands, the strips will not be equal" % (iColonial, iBands, iTribes)
	print "Casual fair strips: WARNING usual cause: an open slot became an AI colonial power. Close every slot that is not meant for a player or a tribe (see MEHRSPIELER.md)"

def nativeSpots(iPerBand):
	"positions of the tribe centres inside the template band: one column up to three tribes, two up to eight, then three"
	iPerBand = max(1, iPerBand)
	iLand = G["band"] - CHANNEL
	iCols = 1
	if iPerBand > 3:
		iCols = 2
	if iPerBand > 8:
		iCols = 3
	# Casual 0.28: the bands are low now (11 to 14 land rows): two or three tribes side by side, west to east,
	# so that their territories do not reach into the neighbour band
	if iLand < 16 and iPerBand > 1:
		iCols = min(iPerBand, 3)
	iRows = (iPerBand + iCols - 1) // iCols
	aSpots = []
	for j in range(iPerBand):
		iRow = j // iCols
		iCol = j % iCols
		y = CHANNEL + (2 * iRow + 1) * iLand // (2 * iRows)
		# Casual 0.29: centred in the land villages may use (NATIVE_GAP columns less, see getNativeVillagePlots)
		x = WEST_SEA + (2 * iCol + 1) * (G["native"] - NATIVE_GAP) // (2 * iCols)
		aSpots.append((x, y))
	return aSpots

def nearVillageSpots():
	"""Casual 0.23: the plots in band 0 where the near village may stand, straight west of each site, the
	capital site first. One of them is used in every band, see getNativeVillagePlots."""
	aSites = [G["sites"][CAPITAL_SITE]]
	for iSite in range(len(G["sites"])):
		if iSite != CAPITAL_SITE:
			aSites.append(G["sites"][iSite])
	return [(sx - NEAR_VILLAGE, sy) for (sx, sy) in aSites]

def isSiteArea(x, y, iRadius):
	for (sx, sy) in G["sites"]:
		if abs(sx - x) <= iRadius and abs(sy - y) <= iRadius:
			return True
	return False

def buildTemplate():
	iW = G["W"]
	iBand = G["band"]
	iCoast = G["coast"]
	PLOT_OCEAN = PlotTypes.PLOT_OCEAN
	aPlot = []
	aTerrain = []
	for y in range(iBand):
		aPlot.append([PLOT_OCEAN] * iW)
		aTerrain.append(["TERRAIN_OCEAN"] * iW)

	# coastline: a random walk two columns deep, straight next to the colony sites
	aFixed = {}
	for (sx, sy) in G["sites"]:
		for dy in (-1, 0, 1):
			aFixed[sy + dy] = True
	aCoast = [iCoast] * iBand
	iOffset = 0
	for y in range(CHANNEL, iBand):
		if aFixed.has_key(y):
			aCoast[y] = iCoast
			continue
		iOffset = max(-2, min(0, iOffset + rand(3) - 1))
		aCoast[y] = iCoast + iOffset

	iNativeEnd = WEST_SEA + G["native"]
	for y in range(iBand):
		for x in range(WEST_SEA, iW):
			bLand = False
			if y >= CHANNEL:
				bLand = x <= aCoast[y]
			else:
				bLand = x < WEST_SEA + BRIDGE
			if not bLand:
				continue
			aPlot[y][x] = PlotTypes.PLOT_LAND
			bNative = x < iNativeEnd
			# clumps: half of the plots take the terrain of the plot to the west
			if x > WEST_SEA and aPlot[y][x - 1] == PlotTypes.PLOT_LAND and rand(2) == 0 and (x - 1 < iNativeEnd) == bNative:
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

	# no peaks on the bridge or next to the coast
	for y in range(iBand):
		for x in range(iW):
			if aPlot[y][x] == PlotTypes.PLOT_PEAK:
				if y < CHANNEL or x >= aCoast[max(y, CHANNEL)] - 1:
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
			if x > sx:
				aPlot[y][x] = PLOT_OCEAN
				aTerrain[y][x] = "TERRAIN_OCEAN"
			else:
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
		if y >= CHANNEL and y < iBand and aPlot[y][x] != PLOT_OCEAN:
			aSilver.append((x, y))
	G["silver"] = None
	if len(aSilver) > 0:
		(x, y) = aSilver[rand(len(aSilver))]
		aPlot[y][x] = PlotTypes.PLOT_HILLS
		if aTerrain[y][x] in POOR_TERRAIN:
			aTerrain[y][x] = "TERRAIN_PLAINS"
		G["silver"] = (x, y)

	# flat ground for the tribe centres (room for up to three tribes per band)
	for iPerBand in (1, 2, 3, G["tribes"]):
		for (x, y) in nativeSpots(iPerBand):
			aPlot[y][x] = PlotTypes.PLOT_LAND
			aTerrain[y][x] = "TERRAIN_GRASS"

	# Casual 0.23: flat grassland for the near village
	for (x, y) in nearVillageSpots():
		aPlot[y][x] = PlotTypes.PLOT_LAND
		aTerrain[y][x] = "TERRAIN_GRASS"

	# water next to land is coast, the rest is ocean
	for y in range(iBand):
		for x in range(iW):
			if aPlot[y][x] != PLOT_OCEAN:
				continue
			bCoast = False
			for (xx, yy) in ringPlots(x, y, 1):
				if xx < 0 or xx >= iW:
					continue
				if aPlot[yy % iBand][xx] != PLOT_OCEAN:
					bCoast = True
					break
			if bCoast:
				aTerrain[y][x] = "TERRAIN_COAST"
			else:
				aTerrain[y][x] = "TERRAIN_OCEAN"

	G["plot"] = aPlot
	G["terrain"] = aTerrain

def generatePlotTypes():
	setup()
	buildTemplate()
	iW = G["W"]
	aResult = []
	for y in range(G["H"]):
		aRow = G["plot"][y % G["band"]]
		for x in range(iW):
			aResult.append(aRow[x])
	return aResult

def generateTerrainTypes():
	if not G.has_key("terrain"):
		setup()
		buildTemplate()
	aCache = {}
	aResult = []
	for y in range(G["H"]):
		aRow = G["terrain"][y % G["band"]]
		for x in range(G["W"]):
			szType = aRow[x]
			if not aCache.has_key(szType):
				aCache[szType] = info(szType)
			aResult.append(aCache[szType])
	return aResult

def addLakes():
	"no extra lakes: they would only land in some bands"
	return 0

#
# copy band 0 into the other bands
#

def forEachCopy(fn):
	mmap = gc.getMap()
	iBand = G["band"]
	for k in range(1, G["bands"]):
		for y in range(iBand):
			for x in range(G["W"]):
				fn(mmap.plot(x, y), mmap.plot(x, y + k * iBand))

def copyRiversAndFeatures(pSrc, pDst):
	pDst.setNOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
	pDst.setWOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
	if pSrc.isNOfRiver():
		pDst.setNOfRiver(True, pSrc.getRiverWEDirection())
	if pSrc.isWOfRiver():
		pDst.setWOfRiver(True, pSrc.getRiverNSDirection())
	pDst.setFeatureType(pSrc.getFeatureType(), pSrc.getFeatureVariety())

def copyBonus(pSrc, pDst):
	pDst.setBonusType(pSrc.getBonusType())

def copyImprovement(pSrc, pDst):
	pDst.setImprovementType(pSrc.getImprovementType())

def tidySites():
	"""each prepared site: the flat neighbours stay clear farmland, the hill next to it carries
	the forest (wood first, ore later), the city plot itself is clear; at least SITE_MIN_FOREST
	forest plots within radius 2"""
	mmap = gc.getMap()
	eForest = featureType("FEATURE_FOREST")
	# Casual 0.28: the silver hill keeps no feature the deposit cannot lie under (forest is fine)
	eSilver = bonusType(SILVER_BONUS)
	if G.get("silver") is not None and eSilver >= 0:
		(x, y) = G["silver"]
		pPlot = mmap.plot(x, y)
		if pPlot.getFeatureType() != FeatureTypes.NO_FEATURE and not pPlot.canHaveBonus(eSilver, True):
			pPlot.setFeatureType(FeatureTypes.NO_FEATURE, 0)
	for (sx, sy) in G["sites"]:
		mmap.plot(sx, sy).setFeatureType(FeatureTypes.NO_FEATURE, 0)
		for (x, y) in ringPlots(sx, sy, 1):
			pPlot = mmap.plot(x, y)
			if pPlot.isWater():
				continue
			if pPlot.isHills():
				if eForest >= 0 and pPlot.canHaveFeature(eForest):
					pPlot.setFeatureType(eForest, 0)
			else:
				pPlot.setFeatureType(FeatureTypes.NO_FEATURE, 0)
		# Casual: at least SITE_MIN_FOREST forest plots within radius 2. Only the outer ring gets new forest
		# (the flat neighbours stay farmland), never on a plot with a bonus, westmost plots first.
		# No randomness, and only band 0 is changed here: copyRiversAndFeatures gives every band the same.
		aLumber = [featureType(szType) for szType in LUMBER_FEATURES]
		iForest = 0
		aCandidates = []
		for (x, y) in ringPlots(sx, sy, 2):
			pPlot = mmap.plot(x, y)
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
			pPlot = mmap.plot(x, y)
			if pPlot.canHaveFeature(eForest):
				pPlot.setFeatureType(eForest, 0)
				iForest += 1
		if iForest < SITE_MIN_FOREST:
			print "Casual fair strips: site (%d, %d) has only %d forest plots" % (sx, sy, iForest)

def setEurope():
	mmap = gc.getMap()
	eEast = EuropeTypes.EUROPE_EAST
	for y in range(G["H"]):
		for x in range(G["W"]):
			pPlot = mmap.plot(x, y)
			if pPlot.isWater() and x >= G["europe"]:
				pPlot.setEurope(eEast)
			else:
				pPlot.setEurope(EuropeTypes.NO_EUROPE)

def afterGeneration():
	if not G.has_key("plot"):
		setup()
	tidySites()
	for (x, y) in nearVillageSpots():
		gc.getMap().plot(x, y).setFeatureType(FeatureTypes.NO_FEATURE, 0)
	forEachCopy(copyRiversAndFeatures)
	setEurope()

def feedSites():
	"""each prepared site gets sea food within the city radius (the capital site two, the
	others one) and a land food next to it. Sea food goes on coast plots, which a fisherman
	works straight from the city."""
	mmap = gc.getMap()
	aSea = [bonusType(szType) for szType in SEA_FOOD]
	aLand = [bonusType(szType) for szType in LAND_FOOD]
	for iSite in range(len(G["sites"])):
		(sx, sy) = G["sites"][iSite]
		mmap.plot(sx, sy).setBonusType(BonusTypes.NO_BONUS)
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
			pPlot = mmap.plot(x, y)
			if pPlot.isWater():
				aWater.append((max(abs(x - sx), abs(y - sy)), abs(y - sy), x, y))
		aWater.sort()
		iHave = 0
		for (d, dy, x, y) in aWater:
			if mmap.plot(x, y).getBonusType() in aSeaHere:
				iHave += 1
		for eBonus in aSeaHere + [e for e in aSea if e not in aSeaHere]:
			if eBonus < 0:
				continue
			for (d, dy, x, y) in aWater:
				if iHave >= iWanted:
					break
				pPlot = mmap.plot(x, y)
				if pPlot.getBonusType() == BonusTypes.NO_BONUS and pPlot.canHaveBonus(eBonus, True):
					pPlot.setBonusType(eBonus)
					iHave += 1
		if iHave < iWanted:
			print "Casual fair strips: site %d has only %d sea food" % (iSite, iHave)
		aRing = [mmap.plot(x, y) for (x, y) in ringPlots(sx, sy, 1)]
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
	# Casual 0.23: no resource under the near village; before ensureSilver, so the band keeps its silver
	for (x, y) in nearVillageSpots():
		gc.getMap().plot(x, y).setBonusType(BonusTypes.NO_BONUS)
	ensureSilver()
	ensureStartKit()
	forEachCopy(copyBonus)

def ensureSilver():
	"""Casual 0.14: every band has at least one silver deposit, the only steady source of silver.
	Only band 0 is changed (map dice), forEachCopy(copyBonus) puts it at the same spot in every band.
	Preferred: a hill or peak in the colonist land outside the first ring of the prepared sites.
	Casual 0.28: first the deposit on the silver hill of the capital site (buildTemplate), whatever resource
	the dice put there."""
	mmap = gc.getMap()
	eSilver = bonusType(SILVER_BONUS)
	if eSilver < 0:
		return
	if G.get("silver") is not None:
		(x, y) = G["silver"]
		pPlot = mmap.plot(x, y)
		pPlot.setBonusType(BonusTypes.NO_BONUS)
		if pPlot.canHaveBonus(eSilver, True):
			pPlot.setBonusType(eSilver)
			print "Casual fair strips: silver deposit at the capital site, %d,%d in every band" % (x, y)
		else:
			print "Casual fair strips: WARNING no silver deposit possible at %d,%d" % (x, y)
	# Casual 0.16: silver anywhere in band 0 counts (not only on hills and peaks)
	for y in range(G["band"]):
		for x in range(G["W"]):
			if mmap.plot(x, y).getBonusType() == eSilver:
				return
	aColonist = []
	aOther = []
	iNativeEnd = WEST_SEA + G["native"]
	for y in range(G["band"]):
		for x in range(G["W"]):
			pPlot = mmap.plot(x, y)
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
		print "Casual fair strips: no plot for a silver deposit"
		return
	(x, y) = aPlots[rand(len(aPlots))]
	mmap.plot(x, y).setBonusType(eSilver)
	print "Casual fair strips: silver deposit added at %d,%d in every band" % (x, y)

def ensureStartKit():
	"""Casual 0.29: the capital site always has within its work radius: two fish and a
	land food (feedSites), timber, ore, furs and exactly one of tobacco and sugar (sugar needs savannah, so mostly
	tobacco). The second pass may replace a resource the kit does not need. Band 0 only, in a fixed plot
	order with the map dice: copyBonus gives every band the same; terrain and features changed here are copied
	at once (afterGeneration has copied them already)."""
	mmap = gc.getMap()
	(sx, sy) = G["sites"][CAPITAL_SITE]
	eSilver = bonusType(SILVER_BONUS)
	aKeep = [bonusType(szType) for szType in SEA_FOOD + LAND_FOOD] + [eSilver]
	aLand = []
	for (x, y) in ringPlots(sx, sy, 2):
		pPlot = mmap.plot(x, y)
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
			if (x, y) not in aTaken and mmap.plot(x, y).getBonusType() in aBonus:
				aTaken.append((x, y))
				return True
		for bFree in (True, False):
			for eBonus in aBonus:
				for (x, y) in aLand:
					pPlot = mmap.plot(x, y)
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
			pPlot = mmap.plot(x, y)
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
		if mmap.plot(x, y).getBonusType() in aKeep:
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
		pPlot = mmap.plot(x, y)
		if pPlot.getBonusType() in aCashBonus and (x, y) not in aTaken:
			pPlot.setBonusType(BonusTypes.NO_BONUS)
	# land food: feedSites puts it next to the site where it fits; if not, flat land is made grassland
	aFood = [bonusType(szType) for szType in LAND_FOOD]
	bFood = False
	for (x, y) in aLand:
		if mmap.plot(x, y).getBonusType() in aFood:
			bFood = True
	if not bFood and not place(LAND_FOOD, False, "grass"):
		aMissing.append("food")
	iBand = G["band"]
	for (x, y) in aChanged:
		pSrc = mmap.plot(x, y)
		for k in range(1, G["bands"]):
			pDst = mmap.plot(x, y + k * iBand)
			pDst.setTerrainType(pSrc.getTerrainType(), False, False)
			pDst.setFeatureType(pSrc.getFeatureType(), pSrc.getFeatureVariety())
	aLumber = [featureType(szType) for szType in LUMBER_FEATURES]
	iForest = 0
	for (x, y) in aLand:
		if mmap.plot(x, y).getFeatureType() in aLumber and mmap.plot(x, y).getFeatureType() >= 0:
			iForest += 1
	if iForest < SITE_MIN_FOREST - 1:
		print "Casual fair strips: capital site has only %d forest plots after the kit" % iForest
	if len(aMissing) > 0:
		print "Casual fair strips: WARNING the capital site lacks %s" % str(aMissing)
	else:
		print "Casual fair strips: capital site kit complete (%d plots made to fit)" % len(aChanged)

def addGoodies():
	global g_bDefault
	if g_bDefault:
		CyPythonMgr().allowDefaultImpl()
		return
	g_bDefault = True
	CyMapGenerator().addGoodies()
	g_bDefault = False
	for (x, y) in nearVillageSpots():
		gc.getMap().plot(x, y).setImprovementType(ImprovementTypes.NO_IMPROVEMENT)
	forEachCopy(copyImprovement)
	checkSymmetry()

def checkSymmetry():
	"log how many plots differ from band 0 (should be 0) and how good the sites are"
	mmap = gc.getMap()
	iBand = G["band"]
	iDiff = 0
	for k in range(1, G["bands"]):
		for y in range(iBand):
			for x in range(G["W"]):
				a = mmap.plot(x, y)
				b = mmap.plot(x, y + k * iBand)
				if (a.getPlotType() != b.getPlotType() or a.getTerrainType() != b.getTerrainType()
					or a.getFeatureType() != b.getFeatureType() or a.getBonusType() != b.getBonusType()
					or a.getImprovementType() != b.getImprovementType() or a.isNOfRiver() != b.isNOfRiver()
					or a.isWOfRiver() != b.isWOfRiver() or a.getEurope() != b.getEurope()):
					iDiff += 1
	print "Casual fair strips: %d plots differ between the bands" % iDiff
	for (sx, sy) in G["sites"]:
		iFood = 0
		iWater = 0
		iBonus = 0
		for (x, y) in ringPlots(sx, sy, 1):
			pPlot = mmap.plot(x, y)
			iFood += pPlot.calculateNatureYield(YieldTypes.YIELD_FOOD, TeamTypes.NO_TEAM, False)
			if pPlot.isWater():
				iWater += 1
			if pPlot.getBonusType() != BonusTypes.NO_BONUS:
				iBonus += 1
		print "Casual fair strips: site %d,%d food %d, water %d, resources %d, Europe in %d plots" % (sx, sy, iFood, iWater, iBonus, G["europe"] - sx)

#
# starting plots
#

def computeStarts():
	global g_starts
	if not G.has_key("band"):
		setup()
	aColonial, aNative = classifyPlayers()
	mmap = gc.getMap()
	iBand = G["band"]
	iBands = G["bands"]
	g_starts = {}
	aBands = shuffled(range(iBands))
	# Casual 0.29: the DLL gives every plot to the nearest start (casualInOwnStripe), so the line between two
	# nations lies half a band from the start. 0.28 started in the row of the capital site: the line ran through
	# the land of the next band and the site plan found no grey fields. Now the start is the row nearest to the
	# capital site whose line still lies in the water channel (row < band/2 + CHANNEL), 3 plots off the coast
	(mx, sy) = G["sites"][CAPITAL_SITE]
	my = min(sy, (G["band"] + 2 * CHANNEL - 1) // 2)
	# more colonial nations than bands (the map size was fixed before all players were known): they share
	# a band, one plot further out to sea each, never into the Europe columns
	for i in range(len(aColonial)):
		k = aBands[i % iBands]
		x = min(mx + 3 + (i // iBands), G["europe"] - 1)
		g_starts[aColonial[i]] = mmap.plotNum(x, my + k * iBand)
	if len(aNative) > 0:
		# tribe i goes to band i % bands, so every band gets the same number of tribes or one less;
		# the order is the player order, no dice
		aSpots = nativeSpots((len(aNative) + iBands - 1) // iBands)
		for i in range(len(aNative)):
			k = i % iBands
			j = (i // iBands) % len(aSpots)
			(x, y) = aSpots[j]
			g_starts[aNative[i]] = mmap.plotNum(x, (y + k * iBand) % G["H"])
	print "Casual fair strips: %d colonial nations, %d tribes, starts %s" % (len(aColonial), len(aNative), str(g_starts))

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
	"as the DLL counts it, with the north-south wrap"
	iDX = abs(x1 - x2)
	iDY = abs(y1 - y2)
	iDY = min(iDY, G["H"] - iDY)
	return max(iDX, iDY) + min(iDX, iDY) // 2

def getNativeVillagePlots(argsList):
	"""2 where a village stands for sure (Casual 0.23: the near village, one per band, founded first by the
	tribe that owns the plot), 1 where a village may stand: the native land in the west (so the colony sites stay free),
	and only where the tribe territories come out the same in every band. The game hands out
	the territories by distance to the tribe centres plus up to 1.5 plots of dice; a plot is sure
	when its own centre is at least 2 plots nearer than any other. A village plot needs all plots
	within 3 to be sure, because the village choice looks at the land around it."""
	if G.has_key("villages"):
		return G["villages"]
	if not G.has_key("band"):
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
	# Casual 0.29: NATIVE_GAP columns free, so that a village's territory (radius 2) and the city distance of 3 leave the
	# colonist land free (in 0.28 villages stood right at its edge and took the room for the second colony)
	iLimit = WEST_SEA + G["native"] - NATIVE_GAP
	# the widest safety margin that still leaves every tribe room for some villages
	for iRadius in (3, 2, 1, 0):
		aResult = [0] * (iW * iH)
		aPerTribe = [0] * max(1, len(aCentres))
		for y in range(iH):
			if y % G["band"] < CHANNEL:
				continue
			for x in range(iLimit):
				if mmap.plot(x, y).isWater():
					continue
				bOk = True
				for dy in range(-iRadius, iRadius + 1):
					for dx in range(-iRadius, iRadius + 1):
						xx = x + dx
						if xx < 0 or xx >= iW:
							continue
						if not aSure[((y + dy) % iH) * iW + xx]:
							bOk = False
							break
					if not bOk:
						break
				if bOk:
					aResult[y * iW + x] = 1
					if aOwner[y * iW + x] >= 0:
						aPerTribe[aOwner[y * iW + x]] += 1
		# Casual 0.29: 6 instead of 12 sure plots per tribe are enough: with NATIVE_GAP the land is narrower, and a
		# smaller margin would let the territory dice decide (bands no longer equal with two tribes per band)
		if min(aPerTribe) >= 6:
			break
	iCount = 0
	for i in aResult:
		iCount += i
	print "Casual fair strips: %d tribes, %d plots allowed for villages (margin %d), fewest per tribe %d" % (len(aCentres), iCount, iRadius, min(aPerTribe))
	# Casual 0.23: the near village stands in the same row of every band. The capital row is preferred; another row
	# only if its territory is sure in more bands, so that the same tribe founds it everywhere. No dice.
	if len(aCentres) > 0:
		iBestSure = -1
		for (x, y) in nearVillageSpots():
			iSure = 0
			for k in range(G["bands"]):
				iSure += aSure[(y + k * G["band"]) * iW + x]
			if iSure > iBestSure:
				iBestSure = iSure
				aNear = (x, y)
		for k in range(G["bands"]):
			aResult[(aNear[1] + k * G["band"]) * iW + aNear[0]] = 2
		print "Casual fair strips: near village at %d,%d in every band, territory sure in %d of %d bands" % (aNear[0], aNear[1], iBestSure, G["bands"])
	G["villages"] = aResult
	return aResult
