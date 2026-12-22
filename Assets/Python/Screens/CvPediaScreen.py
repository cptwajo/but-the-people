## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
# Sid Meier's Civilization 4
# Copyright Firaxis Games 2005
#
# CvScreen - Base class for all of the Screens

from CvPythonExtensions import *
import CvUtil
import CvScreen

# Colonization Casual: the pedia lists leave out what the casual economy took out of the game
# (removed goods, the professions, units and buildings that CIV_EFFECT_DEFAULT_ALL forbids for everybody and
# CIV_EFFECT_DEFAULT_EUROPEAN for the colonial players, and the resources that are not placed any more).
# Only the lists are filtered: a direct pedia link to such an entry still opens its page.
# CvCivEffectInfo is not exposed to Python and the pedia also runs from the main menu (no game, no player),
# so the type names are copied from Assets/XML/CivEffects/CIV4CivEffectsInfos.xml, which
# "Project Files/casual-tools/economy_apply.py" writes (REMOVED_PROFESSIONS, REMOVED_EXPERTS,
# REMOVED_BUILDING_CLASSES + BONUS, SLIM_BUILDING_CLASSES, SLIM_UNIT_CLASSES). Keep both in step.
# Health and law (healer, judge, their buildings) are switched off in CasualEconomy.cpp instead (0.26).
# The names are compared with getType() of the infos, so no type string is looked up.
CASUAL_LOCKED_PROFESSIONS = """PROFESSION_VALUABLE_WOOD_LUMBERJACK PROFESSION_STONECUTTER PROFESSION_CLAY_CUTTER
PROFESSION_COAL_MINER PROFESSION_GEMSTONES_MINER PROFESSION_PEARLS_HUNTER PROFESSION_INDIGO_PLANTER PROFESSION_FUR_TRAPPER
PROFESSION_FUR_TRAPPER_WATER PROFESSION_BARLEY_FARMER PROFESSION_GRAPES_PICKER PROFESSION_HEMP_PLANTER PROFESSION_OLIVES_PLANTER
PROFESSION_COCA_COLLECTOR PROFESSION_MAPLE_SIRUP_COLLECTOR PROFESSION_COFFEE_PLANTER PROFESSION_RED_PEPPER_PLANTER
PROFESSION_SALT_MINER PROFESSION_SALT_PANNER PROFESSION_COFFEE_ROASTER PROFESSION_SALT_TRADER PROFESSION_WEAVER_WOOL
PROFESSION_DYER PROFESSION_WOOL_DYER PROFESSION_EVERYDAY_CLOTHES_TAILOR PROFESSION_BAKER_SALT PROFESSION_PREMIUM_FUR_TRADER
PROFESSION_TANNER PROFESSION_WINE_MAKER PROFESSION_SAILCLOTH_MAKER PROFESSION_WHALE_OIL_COOKER
PROFESSION_FIELD_WORKER_TOOLS_TRADER PROFESSION_HOUSEHOLD_GOODS_TRADER PROFESSION_SHEPHERD PROFESSION_CHICKEN_BREEDER
PROFESSION_COWBOY PROFESSION_BUTCHER_SHEEP PROFESSION_BUTCHER_CATTLE PROFESSION_BUTCHER_CHICKEN PROFESSION_MILKMAID_CATTLE
PROFESSION_MILKMAID_SHEEP PROFESSION_PROSTITUTE PROFESSION_OLIVE_OIL_TRADER PROFESSION_FIREWORKER
PROFESSION_HEALER PROFESSION_JUDGE
PROFESSION_HEAVY_CAVALRY PROFESSION_LIGHT_ARTILLERY PROFESSION_LINE_INFANTRY PROFESSION_ROYAL_CAVALRY
PROFESSION_ROYAL_HALBERDIER PROFESSION_ROYAL_LIGHT_INFANTRY PROFESSION_TOWN_GUARD""".split()
# forbidden for everybody: every unit of the class is left out (Casual 0.28: also the removed ships, REMOVED_SHIPS in economy_apply.py)
CASUAL_LOCKED_UNITCLASSES_ALL = """UNITCLASS_STONECUTTER UNITCLASS_CLAY_CUTTER UNITCLASS_COAL_MINER UNITCLASS_INDIGO_PLANTER
UNITCLASS_TRAPPER UNITCLASS_HEMP_PLANTER UNITCLASS_OLIVES_PLANTER UNITCLASS_GRAPES_PICKER UNITCLASS_COCA_COLLECTOR
UNITCLASS_MAPLE_SIRUP_COLLECTOR UNITCLASS_COFFEE_PLANTER UNITCLASS_RED_PEPPER_PLANTER UNITCLASS_DYER UNITCLASS_ROASTER
UNITCLASS_MILK_MAID UNITCLASS_TANNER UNITCLASS_WINE_MAKER UNITCLASS_OIL_TRADER UNITCLASS_SAILCLOTH_MAKER
UNITCLASS_WHALE_OIL_COOKER UNITCLASS_BREEDER UNITCLASS_HERDER UNITCLASS_BUTCHER UNITCLASS_POULTRY_BUTCHER UNITCLASS_FIREWORKER
UNITCLASS_HOUSEHOLD_TRADER UNITCLASS_HARLOT UNITCLASS_DOCTOR UNITCLASS_JUDGE
UNITCLASS_SMALL_COASTAL_SHIP UNITCLASS_BIG_COASTAL_SHIP UNITCLASS_FLUYT UNITCLASS_CARRACK UNITCLASS_BRIGANTINE
UNITCLASS_WEST_INDIAMAN UNITCLASS_SLOOP UNITCLASS_SCHOONER UNITCLASS_CORVETTE UNITCLASS_NAVAL_BRIG UNITCLASS_SHIP_OF_THE_LINE
UNITCLASS_COLONIAL_MAN_O_WAR UNITCLASS_FISHING_BOAT UNITCLASS_WHALING_BOAT
UNITCLASS_BISHOP UNITCLASS_BRAVE_LIEUTENANT UNITCLASS_BUCCANNEER UNITCLASS_CAPABLE_CAPTAIN UNITCLASS_CONQUISTADOR
UNITCLASS_CONTINENTAL_GUARD UNITCLASS_ECCENTRIC_ARCHITECT UNITCLASS_EMIGRANT UNITCLASS_EUROPEAN_LINE_INFANTRY
UNITCLASS_EXPERT_SETTLER UNITCLASS_FAILED_MISSIONARY UNITCLASS_FAILED_TRADER UNITCLASS_FREED_SLAVE
UNITCLASS_GOVERNOR UNITCLASS_HESSIAN UNITCLASS_LIGHT_ARTILLERY UNITCLASS_MESTIZZO UNITCLASS_MILITIA UNITCLASS_MORTAR
UNITCLASS_MOUNTED_CONQUISTADOR UNITCLASS_MULATTO UNITCLASS_NATIVE_MERC UNITCLASS_NATIVE_SLAVE UNITCLASS_NOBLE
UNITCLASS_PREACHER UNITCLASS_PRISONER_OF_WAR UNITCLASS_RANGER UNITCLASS_ROYAL_CAVALRY UNITCLASS_ROYAL_HALBERDIER
UNITCLASS_ROYAL_LIGHT_INFANTRY UNITCLASS_SEASONED_TRADER UNITCLASS_SLAVE_HUNTER UNITCLASS_SLAVE_MASTER
UNITCLASS_VETERAN_CAVALRY UNITCLASS_VETERAN_TOWN_GUARD""".split()
# Casual 0.40: national variants of a class that stays (units_apply.py, UNIT_VARIANT)
CASUAL_LOCKED_UNITS = """UNIT_CHRISTIAN_MISSIONARY_PROT UNIT_EXPLORADOR UNIT_PRIEST UNIT_RUSSIAN_MISSIONARY UNIT_RUSSIAN_PRIEST
UNIT_REVOLTING_NATIVE_SLAVE UNIT_REVOLTING_PRISONER_OF_WAR""".split()
CASUAL_LOCKED_BUILDINGCLASSES_ALL = """BUILDINGCLASS_BONUS BUILDINGCLASS_FIREWORKERS_HOUSE BUILDINGCLASS_FIREWORKERS_SHOP
BUILDINGCLASS_FIREWORKERS_FACTORY BUILDINGCLASS_DYERS_HOUSE BUILDINGCLASS_DYERY BUILDINGCLASS_LARGE_DYERY
BUILDINGCLASS_TANNERS_HOUSE BUILDINGCLASS_TANNERY BUILDINGCLASS_LEATHER_FACTORY BUILDINGCLASS_BUTCHERS_HOUSE
BUILDINGCLASS_BUTCHERY BUILDINGCLASS_SLAUGHTERHOUSE BUILDINGCLASS_OIL_TRADER_HOUSE BUILDINGCLASS_OIL_TRADER_SHOP
BUILDINGCLASS_OIL_TRADER_FACTORY BUILDINGCLASS_ROASTER_HOUSE BUILDINGCLASS_ROASTER_SHOP BUILDINGCLASS_ROASTER_FACTORY
BUILDINGCLASS_WHALE_OIL_HOUSE BUILDINGCLASS_WHALE_OIL_FACTORY BUILDINGCLASS_VINTAGERS_HOUSE BUILDINGCLASS_WINERY
BUILDINGCLASS_WINE_FACTORY BUILDINGCLASS_MEDICAL_OFFICE BUILDINGCLASS_TOWN_HOSPITAL BUILDINGCLASS_CITY_HOSPITAL
BUILDINGCLASS_VILLAGE_WELL BUILDINGCLASS_GRAVEYARD BUILDINGCLASS_VILLAGE_COURT BUILDINGCLASS_TOWN_COURT
BUILDINGCLASS_CITY_COURT BUILDINGCLASS_SUPREME_COURT BUILDINGCLASS_JAIL""".split()
# forbidden for the colonial players only: only the default unit/building of the class is left out, so the
# natives' own buildings of these classes (native wall, chickee) stay in the pedia
CASUAL_LOCKED_UNITCLASSES_EUROPEAN = """UNITCLASS_STAGECOACH UNITCLASS_CARRIER UNITCLASS_TRAIN""".split()
CASUAL_LOCKED_BUILDINGCLASSES_EUROPEAN = """BUILDINGCLASS_GREAT_TOOL_FACTORY BUILDINGCLASS_GREAT_ARSENAL
BUILDINGCLASS_GREAT_WHEELWRIGHTS_WORKSHOP BUILDINGCLASS_GREAT_CATHEDRAL BUILDINGCLASS_MINSTER BUILDINGCLASS_GREAT_UNIVERSITY
BUILDINGCLASS_GREAT_SHIPYARD BUILDINGCLASS_CITADEL BUILDINGCLASS_GREAT_BASTION BUILDINGCLASS_CUSTOM_OFFICE
BUILDINGCLASS_CENTRAL_CITY_MARKET BUILDINGCLASS_TRAIN_STATION""".split()
# builds forbidden for everybody (CIV_EFFECT_DEFAULT_ALL, REMOVED_BUILDS of economy_apply.py)
CASUAL_LOCKED_BUILDS = """BUILD_QUARRY BUILD_CLAY_PIT BUILD_SALINA BUILD_VINEYARD BUILD_COLLECTORS_POST
BUILD_COLLECTORS_POST2 BUILD_DESERT_IRRIGATION""".split()

g_casualHidden = {}

def casualTypeDict(aTypes):
	dTypes = {}
	for szType in aTypes:
		dTypes[szType] = True
	return dTypes

def casualBuildHidden(szKind):
	gc = CyGlobalContext()
	dHidden = {}
	try:
		if szKind == "yield":
			# goods without a Europe price (the test of CvEuropeScreen.py); hammers, bells etc. stay
			for i in range(gc.getNumYieldInfos()):
				kInfo = gc.getYieldInfo(i)
				# Casual 0.26: health, law and crime are off
				if (kInfo.isCargo() and kInfo.getBuyPriceLow() <= 0) or kInfo.getType() in ("YIELD_HEALTH", "YIELD_LAW", "YIELD_CRIME"):
					dHidden[i] = True
		elif szKind == "profession":
			dTypes = casualTypeDict(CASUAL_LOCKED_PROFESSIONS)
			for i in range(gc.getNumProfessionInfos()):
				if dTypes.has_key(gc.getProfessionInfo(i).getType()):
					dHidden[i] = True
		elif szKind == "unit":
			dAll = casualTypeDict(CASUAL_LOCKED_UNITCLASSES_ALL)
			dEuropean = casualTypeDict(CASUAL_LOCKED_UNITCLASSES_EUROPEAN)
			dUnits = casualTypeDict(CASUAL_LOCKED_UNITS)
			for i in range(gc.getNumUnitInfos()):
				iClass = gc.getUnitInfo(i).getUnitClassType()
				if dUnits.has_key(gc.getUnitInfo(i).getType()):
					dHidden[i] = True
				if iClass >= 0:
					kClass = gc.getUnitClassInfo(iClass)
					szClass = kClass.getType()
					if dAll.has_key(szClass) or (dEuropean.has_key(szClass) and kClass.getDefaultUnitIndex() == i):
						dHidden[i] = True
		elif szKind == "building":
			dAll = casualTypeDict(CASUAL_LOCKED_BUILDINGCLASSES_ALL)
			dEuropean = casualTypeDict(CASUAL_LOCKED_BUILDINGCLASSES_EUROPEAN)
			for i in range(gc.getNumBuildingInfos()):
				iClass = gc.getBuildingInfo(i).getBuildingClassType()
				if iClass >= 0:
					kClass = gc.getBuildingClassInfo(iClass)
					szClass = kClass.getType()
					if dAll.has_key(szClass) or (dEuropean.has_key(szClass) and kClass.getDefaultBuildingIndex() == i):
						dHidden[i] = True
		elif szKind == "bonus":
			# economy_apply.py stops placing resources whose goods were all removed (no resource had this before)
			for i in range(gc.getNumBonusInfos()):
				kInfo = gc.getBonusInfo(i)
				if kInfo.getPlacementOrder() < 0 and kInfo.getConstAppearance() <= 0:
					dHidden[i] = True
		elif szKind == "improvement":
			# hidden: every build that creates it is locked (quarry, clay pit, ...), plus the upgrade
			# stages that only these improvements grow into (large quarry, ...). Improvements that no
			# build creates (goody huts, native or map placed ones) stay visible.
			dLocked = casualTypeDict(CASUAL_LOCKED_BUILDS)
			dOpen = {}
			dLockedOnly = {}
			for i in range(gc.getNumBuildInfos()):
				kBuild = gc.getBuildInfo(i)
				iImprovement = kBuild.getImprovement()
				if iImprovement >= 0:
					if dLocked.has_key(kBuild.getType()):
						dLockedOnly[iImprovement] = True
					else:
						dOpen[iImprovement] = True
			for iImprovement in dLockedOnly.keys():
				if not dOpen.has_key(iImprovement):
					dHidden[iImprovement] = True
			dSources = {}
			for i in range(gc.getNumImprovementInfos()):
				iUpgrade = gc.getImprovementInfo(i).getImprovementUpgrade()
				if iUpgrade >= 0 and iUpgrade != i:
					if not dSources.has_key(iUpgrade):
						dSources[iUpgrade] = []
					dSources[iUpgrade].append(i)
			bChanged = True
			iPass = 0
			while bChanged and iPass < 10:
				bChanged = False
				iPass += 1
				for iUpgrade in dSources.keys():
					if dHidden.has_key(iUpgrade) or dOpen.has_key(iUpgrade):
						continue
					bAllHidden = True
					for iSource in dSources[iUpgrade]:
						if not dHidden.has_key(iSource):
							bAllHidden = False
					if bAllHidden:
						dHidden[iUpgrade] = True
						bChanged = True
	except:
		# never break the pedia: show everything
		dHidden = {}
	return dHidden

def isCasualHidden(szKind, iIndex):
	if not g_casualHidden.has_key(szKind):
		g_casualHidden[szKind] = casualBuildHidden(szKind)
	return g_casualHidden[szKind].has_key(iIndex)

def casualFilterList(aList, szKind):
	' the (description, index) list without the entries the casual economy took out of the game '
	aResult = []
	for item in aList:
		if not isCasualHidden(szKind, item[1]):
			aResult.append(item)
	return aResult

class CvPediaScreen( CvScreen.CvScreen ):
	"Civilopedia Base Screen"

	def getSortedList( self, numInfos, getInfo ):
		' returned a list of infos sorted alphabetically '

		# count the items we are going to display
		iNumNonGraphical = 0
		for i in range(numInfos):
			#if (not getInfo(i).isGraphicalOnly()):
			if (not getInfo(i).hideFromPedia()):
				iNumNonGraphical += 1

		infoList = [(0,0)] * iNumNonGraphical
		j = 0
		for i in range( numInfos ):
			#if (not getInfo(i).isGraphicalOnly()):
			if (not getInfo(i).hideFromPedia()):
				infoList[j] = (getInfo(i).getDescription(), i)
				j += 1

		infoList.sort(key = CvUtil.sortkey)

		return infoList
	