// Casual: profit model ("Gewinnmodell"), see docs/casual/ENTWURF-1.0.md section 5.
// Pure calculations: only reads game state, never writes it, no randomness.

#include "CvGameCoreDLL.h"
#include "CasualEconomy.h"
#include "CvUnit.h"
#include "FVariableSystem.h"
#include "CvInitCore.h"

namespace
{
	// Casual: value table (Entwurf 5.2) - tune after the first test evening
	const int CHAIN_PERCENT = 70;				// raw good with processing = value of the processed good x 70 %
	const int FOOD_BEST_RAW_COUNT = 3;			// food = average of the three best raw goods ...
	const int FOOD_DIVISOR = 2;					// ... divided by 2 (2 food carry one citizen)
	const int LUMBER_TOOLS_DIVISOR = 2;			// lumber (hammers chain) = tools value / 2
	const int EXPERT_FALLBACK_BONUS = 3;		// only used if no expert unit can be found for a yield

	// Casual: site rules (Entwurf 5.3-5.5, 6.5)
	const int CITY_RADIUS = 2;					// 5x5 work area
	const int FOREST_MIN_LUMBER = 3;			// forest plot: nature lumber >= 3 with feature
	const int MIN_FOREST_DEFAULT = 5;			// 90 % rule: 5 instead of 6
	const int MIN_FOREST_FOREST_CITY = 9;		// 90 % rule: 9 instead of 10
	const int CLEAR_GAIN_PERCENT = 150;			// a forest plot is cleared only if the value rises by half
	const int TARGET_POP_CAPITAL = 16;
	const int TARGET_POP_OTHER = 10;
	const int PORT_MIN_SEA_FOOD_PLOTS = 2;		// capital: at least 2 sea food plots ...
	const int PORT_SEA_FOOD_MIN = 2;			// ... with nature food >= 2 (fish, reef, ...)
	const int ROLE_BUILDINGS_MAX = 24;
	const int SEA_FOOD_BUILDING_MIN_PLOTS = 2;	// Casual: landing stage/dock for any role only with >= 2 workable water plots

	// Casual: combination goods (Entwurf 5.2 leaves the size of the bonus open)
	const int COMBINATION_BONUS_PERCENT = 25;	// the goods of a site that complete a combination count +25 %
	const int COMBINATION_MIN_SHARE_PERCENT = 20;	// a good is "in the plan" if it is a member's main good or >= 20 % of its profit
	const int COMBINATION_MAX_INPUTS = 3;
	const int COMBINATION_SOURCE_DEPTH = 3;		// tools <- ore, cloth <- cotton, ...

	// ---------------------------------------------------------------------------------
	// value table

	// Casual 0.23: "Simple" economy (GAMEOPTION_SIMPLE_ECONOMY)
	bool casualIsSimpleEconomy()
	{
		return GC.getInitCore().getOption(GAMEOPTION_SIMPLE_ECONOMY);
	}

	bool s_bValuesInit = false;
	// Casual 0.23: option the tables were filled for. They outlive a game (main menu -> next game), so they are
	// filled again when the option differs; otherwise two computers of one game could use different values.
	bool s_bValuesSimple = false;
	int s_aiYieldValue[NUM_YIELD_TYPES];
	YieldTypes s_aeProcessed[NUM_YIELD_TYPES];

	int casualMidPrice(YieldTypes eYield)
	{
		const CvYieldInfo& kYield = GC.getYieldInfo(eYield);
		if (!kYield.isCargo())
		{
			return 0;
		}
		const CvYieldInfo::YieldPriceTable kPrice = kYield.price(TRADE_LOCATION_EUROPE);
		const int iLow = kPrice.buyLowInit;
		const int iHigh = kPrice.buyHighInit;
		if (iLow <= 0 && iHigh <= 0)
		{
			// removed goods have price 0
			return 0;
		}
		return (iLow + iHigh) * 100 / 2;
	}

	// processing chains of Entwurf 5.2; combination goods are left out
	int casualChainTargets(YieldTypes eYield, YieldTypes* aeTargets)
	{
		switch (eYield)
		{
		case YIELD_TOBACCO: aeTargets[0] = YIELD_CIGARS; return 1;
		case YIELD_SUGAR: aeTargets[0] = YIELD_RUM; return 1;
		case YIELD_COTTON: aeTargets[0] = YIELD_CLOTH; return 1;
		case YIELD_CLOTH: aeTargets[0] = YIELD_FESTIVE_CLOTHES; return 1;
		case YIELD_FUR: aeTargets[0] = YIELD_COATS; return 1;
		case YIELD_ORE: aeTargets[0] = YIELD_TOOLS; return 1;
		case YIELD_TOOLS: aeTargets[0] = YIELD_MUSKETS; aeTargets[1] = YIELD_CANNONS; return 2;
		case YIELD_GOLD: aeTargets[0] = YIELD_LUXURY_GOODS; return 1;
		default: return 0;
		}
	}

	int casualChainValue(YieldTypes eYield, int iDepth)
	{
		const int iOwn = casualMidPrice(eYield);
		if (iOwn <= 0 || iDepth > 4)
		{
			return iOwn;
		}
		// the raw good is worth at least its own price (prices keep a gap of 50-100 % per step, ENTWURF 5.2 "Preisabstaende")
		int iBestTarget = 0;
		YieldTypes aeTargets[2];
		const int iNum = casualChainTargets(eYield, aeTargets);
		for (int i = 0; i < iNum; ++i)
		{
			// Casual 0.23: a good nobody can make adds nothing to its raw good
			if (CasualEconomy::isYieldDisabled(aeTargets[i]))
			{
				continue;
			}
			const int iTarget = casualChainValue(aeTargets[i], iDepth + 1) * CHAIN_PERCENT / 100;
			if (iTarget > iBestTarget)
			{
				iBestTarget = iTarget;
				s_aeProcessed[eYield] = aeTargets[i];
			}
		}
		return std::max(iOwn, iBestTarget);
	}

	// yields a citizen can produce on a land plot (raw goods)
	bool casualIsRawYield(YieldTypes eYield)
	{
		for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
		{
			const CvProfessionInfo& kProf = GC.getProfessionInfo((ProfessionTypes)iProf);
			if (kProf.isWorkPlot() && !kProf.isWater() && kProf.getNumYieldsProduced() > 0 && kProf.getYieldsProduced(0) == eYield)
			{
				return true;
			}
		}
		return false;
	}

	void casualInitValues()
	{
		const bool bSimple = casualIsSimpleEconomy();
		if (s_bValuesInit && s_bValuesSimple == bSimple)
		{
			return;
		}
		// Casual: the flag is set at the end, after the table is filled (see initTables)
		for (int i = 0; i < NUM_YIELD_TYPES; ++i)
		{
			s_aeProcessed[i] = NO_YIELD;
			s_aiYieldValue[i] = 0;
		}
		for (int i = 0; i < NUM_YIELD_TYPES; ++i)
		{
			const YieldTypes eYield = (YieldTypes)i;
			// Casual 0.23: disabled goods keep the value 0, like removed goods
			if (eYield == YIELD_FOOD || eYield == YIELD_LUMBER || CasualEconomy::isYieldDisabled(eYield))
			{
				continue;
			}
			s_aiYieldValue[i] = casualChainValue(eYield, 0);
		}
		// lumber: hammers chain, fixed value = tools value / 2
		if (casualMidPrice(YIELD_LUMBER) > 0)
		{
			s_aiYieldValue[YIELD_LUMBER] = s_aiYieldValue[YIELD_TOOLS] / LUMBER_TOOLS_DIVISOR;
			s_aeProcessed[YIELD_LUMBER] = YIELD_HAMMERS;
		}
		// food: growth value = average of the best raw goods / 2
		int aiBest[FOOD_BEST_RAW_COUNT];
		for (int i = 0; i < FOOD_BEST_RAW_COUNT; ++i)
		{
			aiBest[i] = 0;
		}
		for (int i = 0; i < NUM_YIELD_TYPES; ++i)
		{
			const YieldTypes eYield = (YieldTypes)i;
			if (eYield == YIELD_FOOD || s_aiYieldValue[i] <= 0 || !casualIsRawYield(eYield))
			{
				continue;
			}
			int iValue = s_aiYieldValue[i];
			for (int iSlot = 0; iSlot < FOOD_BEST_RAW_COUNT; ++iSlot)
			{
				if (iValue > aiBest[iSlot])
				{
					std::swap(iValue, aiBest[iSlot]);
				}
			}
		}
		int iSum = 0;
		int iCount = 0;
		for (int i = 0; i < FOOD_BEST_RAW_COUNT; ++i)
		{
			if (aiBest[i] > 0)
			{
				iSum += aiBest[i];
				++iCount;
			}
		}
		s_aiYieldValue[YIELD_FOOD] = (iCount > 0) ? iSum / iCount / FOOD_DIVISOR : 100;
		s_bValuesSimple = bSimple;
		s_bValuesInit = true; // Casual: only now the table is complete
	}

	// ---------------------------------------------------------------------------------
	// Casual: combination goods (Entwurf 5.2), read from the professions: a building profession
	// with two or more inputs whose product has a value, e.g. silversmith: silver + tools -> silverware

	struct CasualCombination
	{
		ProfessionTypes eProfession;
		YieldTypes eOutput;
		int iNumInputs;
		// per input: the goods that cover it, the input itself and what it is made of (tools: tools, ore)
		std::vector<YieldTypes> aaeSources[COMBINATION_MAX_INPUTS];
	};
	bool s_bCombinationsInit = false;
	bool s_bCombinationsSimple = false;	// Casual 0.23: see s_bValuesSimple
	std::vector<CasualCombination> s_aCombinations;

	void casualAddSources(YieldTypes eYield, int iDepth, std::vector<YieldTypes>& aeSources)
	{
		if (std::find(aeSources.begin(), aeSources.end(), eYield) != aeSources.end())
		{
			return;
		}
		aeSources.push_back(eYield);
		if (iDepth >= COMBINATION_SOURCE_DEPTH)
		{
			return;
		}
		// single-input processing (ore -> tools, cotton -> cloth, fur -> coats, lumber -> furniture)
		for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
		{
			const CvProfessionInfo& kProf = GC.getProfessionInfo((ProfessionTypes)iProf);
			if (kProf.isWorkPlot() || kProf.getNumYieldsConsumed() != 1 || kProf.getNumYieldsProduced() <= 0 || kProf.getYieldsProduced(0) != eYield)
			{
				continue;
			}
			const YieldTypes eInput = (YieldTypes)kProf.getYieldsConsumed(0);
			if (eInput > NO_YIELD && eInput < NUM_YIELD_TYPES && eInput != YIELD_FOOD)
			{
				casualAddSources(eInput, iDepth + 1, aeSources);
			}
		}
	}

	void casualInitCombinations()
	{
		const bool bSimple = casualIsSimpleEconomy();
		if (s_bCombinationsInit && s_bCombinationsSimple == bSimple)
		{
			return;
		}
		// Casual: the flag is set at the end, after the table is filled (see initTables)
		casualInitValues();
		s_aCombinations.clear();
		for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
		{
			const CvProfessionInfo& kProf = GC.getProfessionInfo((ProfessionTypes)iProf);
			if (kProf.isWorkPlot() || kProf.getNumYieldsConsumed() < 2 || kProf.getNumYieldsProduced() <= 0)
			{
				continue;
			}
			const YieldTypes eOutput = (YieldTypes)kProf.getYieldsProduced(0);
			if (eOutput <= NO_YIELD || eOutput >= NUM_YIELD_TYPES || s_aiYieldValue[eOutput] <= 0)
			{
				continue;
			}
			CasualCombination kComb;
			kComb.eProfession = (ProfessionTypes)iProf;
			kComb.eOutput = eOutput;
			kComb.iNumInputs = 0;
			bool bValid = true;
			for (int i = 0; i < kProf.getNumYieldsConsumed(); ++i)
			{
				const YieldTypes eInput = (YieldTypes)kProf.getYieldsConsumed(i);
				if (eInput <= NO_YIELD || eInput >= NUM_YIELD_TYPES || kComb.iNumInputs >= COMBINATION_MAX_INPUTS)
				{
					bValid = false;
					break;
				}
				if (eInput == YIELD_FOOD)
				{
					// every colony has food
					continue;
				}
				casualAddSources(eInput, 0, kComb.aaeSources[kComb.iNumInputs]);
				++kComb.iNumInputs;
			}
			if (bValid && kComb.iNumInputs >= 2)
			{
				s_aCombinations.push_back(kComb);
			}
		}
		s_bCombinationsSimple = bSimple;
		s_bCombinationsInit = true; // Casual: only now the table is complete
	}

	bool casualInputCovered(const std::vector<YieldTypes>& aeSources, const bool* abYields)
	{
		for (uint i = 0; i < aeSources.size(); ++i)
		{
			if (abYields[aeSources[i]])
			{
				return true;
			}
		}
		return false;
	}

	// ---------------------------------------------------------------------------------
	// experts

	struct CasualExpert
	{
		bool bProfession;	// a citizen can produce the yield on such a plot
		UnitTypes eUnit;	// NO_UNIT: expert unknown, use EXPERT_FALLBACK_BONUS
	};
	std::map<int, CasualExpert> s_mapExperts;

	CasualExpert casualExpert(PlayerTypes ePlayer, YieldTypes eYield, bool bWater)
	{
		const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
		const int iKey = ((int)kPlayer.getCivilizationType() * NUM_YIELD_TYPES + (int)eYield) * 2 + (bWater ? 1 : 0);
		std::map<int, CasualExpert>::const_iterator it = s_mapExperts.find(iKey);
		if (it != s_mapExperts.end())
		{
			return it->second;
		}
		CasualExpert kExpert;
		kExpert.bProfession = false;
		kExpert.eUnit = NO_UNIT;
		int iBestChange = 0;
		for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
		{
			const CvProfessionInfo& kProf = GC.getProfessionInfo((ProfessionTypes)iProf);
			if (!kProf.isWorkPlot() || kProf.isWater() != bWater || kProf.getNumYieldsProduced() <= 0 || kProf.getYieldsProduced(0) != eYield)
			{
				continue;
			}
			kExpert.bProfession = true;
			const int iClass = kProf.LbD_getExpert();
			if (iClass < 0 || iClass >= GC.getNumUnitClassInfos())
			{
				continue;
			}
			const UnitTypes eUnit = kPlayer.getUnitType((UnitClassTypes)iClass);
			if (eUnit == NO_UNIT)
			{
				continue;
			}
			// only a real expert: the unit must raise this yield
			const int iChange = GC.getUnitInfo(eUnit).getYieldChange(eYield);
			if (iChange > iBestChange)
			{
				iBestChange = iChange;
				kExpert.eUnit = eUnit;
			}
		}
		s_mapExperts[iKey] = kExpert;
		return kExpert;
	}

	// ---------------------------------------------------------------------------------
	// plot values

	struct CasualPlotEval
	{
		int iValue;			// best value x100
		YieldTypes eYield;	// yield of the best value
		int iFood;			// best food amount (with expert and improvement)
	};

	struct CasualOption
	{
		ImprovementTypes eImprovement;
		bool bIgnoreFeature;
	};

	void casualEvaluatePlot(const CvPlot* pPlot, PlayerTypes ePlayer, bool bKeepFeature, CasualPlotEval& kEval)
	{
		kEval.iValue = 0;
		kEval.eYield = NO_YIELD;
		kEval.iFood = 0;
		if (pPlot == NULL || ePlayer == NO_PLAYER || pPlot->isImpassable() || pPlot->getTerrainType() == NO_TERRAIN)
		{
			return;
		}
		casualInitValues();
		const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
		const TeamTypes eTeam = kPlayer.getTeam();
		const FeatureTypes eFeature = pPlot->getFeatureType();
		const bool bWater = pPlot->isWater();

		std::vector<CasualOption> aOptions;
		CasualOption kNone = { NO_IMPROVEMENT, false };
		aOptions.push_back(kNone);
		bool bCanClear = false;
		if (!pPlot->isCity())
		{
			for (int iBuild = 0; iBuild < GC.getNumBuildInfos(); ++iBuild)
			{
				const BuildTypes eBuild = (BuildTypes)iBuild;
				if (!kPlayer.CivEffect().canUseBuild(eBuild))
				{
					continue;
				}
				const CvBuildInfo& kBuild = GC.getBuildInfo(eBuild);
				const bool bRemoves = (eFeature != NO_FEATURE) && kBuild.isFeatureRemove(eFeature);
				const ImprovementTypes eImprovement = (ImprovementTypes)kBuild.getImprovement();
				if (eImprovement == NO_IMPROVEMENT)
				{
					if (bRemoves)
					{
						bCanClear = true;
					}
					continue;
				}
				if (bRemoves && bKeepFeature)
				{
					continue;
				}
				bool bKnown = false;
				for (uint i = 0; i < aOptions.size(); ++i)
				{
					if (aOptions[i].eImprovement == eImprovement && aOptions[i].bIgnoreFeature == bRemoves)
					{
						bKnown = true;
						break;
					}
				}
				if (bKnown || !pPlot->canHaveImprovement(eImprovement, eTeam, true, bRemoves))
				{
					continue;
				}
				CasualOption kOption = { eImprovement, bRemoves };
				aOptions.push_back(kOption);
			}
		}
		if (bCanClear && !bKeepFeature)
		{
			CasualOption kClear = { NO_IMPROVEMENT, true };
			aOptions.push_back(kClear);
		}

		for (int iYield = 0; iYield < NUM_YIELD_TYPES; ++iYield)
		{
			const YieldTypes eYield = (YieldTypes)iYield;
			// non-cargo yields (hammers, bells ...) and removed goods never count
			if (s_aiYieldValue[iYield] <= 0 || !GC.getYieldInfo(eYield).isCargo())
			{
				continue;
			}
			const CasualExpert kExpert = casualExpert(ePlayer, eYield, bWater);
			if (!kExpert.bProfession)
			{
				continue;
			}
			int iBest = 0;
			for (uint i = 0; i < aOptions.size(); ++i)
			{
				int iAmount = pPlot->calculatePotentialYield(eYield, ePlayer, aOptions[i].eImprovement, aOptions[i].bIgnoreFeature, NO_ROUTE, kExpert.eUnit, false);
				if (kExpert.eUnit == NO_UNIT && iAmount > 0)
				{
					iAmount += EXPERT_FALLBACK_BONUS;
				}
				iBest = std::max(iBest, iAmount);
			}
			if (eYield == YIELD_FOOD)
			{
				kEval.iFood = iBest;
			}
			const int iValue = iBest * s_aiYieldValue[iYield];
			if (iValue > kEval.iValue)
			{
				kEval.iValue = iValue;
				kEval.eYield = eYield;
			}
		}
	}

	// cache for one display computation
	bool s_bCacheOn = false;
	PlayerTypes s_eCachePlayer = NO_PLAYER;
	std::vector<CasualPlotEval> s_aCache[2];
	std::vector<bool> s_abCached[2];

	const CasualPlotEval& casualPlotEval(const CvPlot* pPlot, PlayerTypes ePlayer, bool bKeepFeature, CasualPlotEval& kTemp)
	{
		if (s_bCacheOn && ePlayer == s_eCachePlayer && pPlot != NULL)
		{
			const int iIndex = GC.getMap().plotNumINLINE(pPlot->getX_INLINE(), pPlot->getY_INLINE());
			const int iSet = bKeepFeature ? 1 : 0;
			if (iIndex >= 0 && iIndex < (int)s_aCache[iSet].size())
			{
				if (!s_abCached[iSet][iIndex])
				{
					casualEvaluatePlot(pPlot, ePlayer, bKeepFeature, s_aCache[iSet][iIndex]);
					s_abCached[iSet][iIndex] = true;
				}
				return s_aCache[iSet][iIndex];
			}
		}
		casualEvaluatePlot(pPlot, ePlayer, bKeepFeature, kTemp);
		return kTemp;
	}

	// ---------------------------------------------------------------------------------
	// sites

	// Casual: sea plot = coast, shallow coast or ocean; large rivers, lakes and ice lakes do not count
	bool casualIsSeaPlot(const CvPlot* pPlot)
	{
		if (pPlot == NULL || !pPlot->isWater())
		{
			return false;
		}
		const TerrainTypes eTerrain = pPlot->getTerrainType();
		return eTerrain == TERRAIN_COAST || eTerrain == TERRAIN_SHALLOW_COAST || eTerrain == TERRAIN_OCEAN;
	}

	// Casual: a port needs a deep water coast plot (CvPlot::hasDeepWaterCoast: adjacent TERRAIN_COAST)
	// that an ocean ship can reach: in an ocean-sized water area, not ice-locked and not blocked for the
	// caravel (impassable: large rivers, lakes, stone and pearl reefs)
	bool casualHasShipAccess(const CvPlot* pCenter)
	{
		if (!pCenter->hasDeepWaterCoast())
		{
			return false;
		}
		static int s_iShip = -2;
		if (s_iShip == -2)
		{
			s_iShip = GC.getInfoTypeForString("UNIT_CARAVEL", true);
		}
		for (int iDir = 0; iDir < NUM_DIRECTION_TYPES; ++iDir)
		{
			const CvPlot* pAdjacent = plotDirection(pCenter->getX_INLINE(), pCenter->getY_INLINE(), (DirectionTypes)iDir);
			if (pAdjacent == NULL || !pAdjacent->isWater() || pAdjacent->getTerrainType() != TERRAIN_COAST)
			{
				continue;
			}
			if (pAdjacent->area() == NULL || pAdjacent->area()->getNumTiles() < GC.getMIN_WATER_SIZE_FOR_OCEAN() || !pAdjacent->isEuropeAccessable())
			{
				continue;
			}
			if (s_iShip >= 0 && s_iShip < GC.getNumUnitInfos() && pAdjacent->getFeatureType() != NO_FEATURE &&
				GC.getUnitInfo((UnitTypes)s_iShip).getFeatureImpassable(pAdjacent->getFeatureType()))
			{
				continue;
			}
			return true;
		}
		return false;
	}

	bool casualIsPortSite(const CvPlot* pCenter, int iMinSeaFoodPlots)
	{
		if (!pCenter->isCoastalLand(GC.getMIN_WATER_SIZE_FOR_OCEAN()))
		{
			return false;
		}
		// Casual: a large-river bank is no port, even if the river belongs to the ocean's water area
		if (!casualHasShipAccess(pCenter))
		{
			return false;
		}
		int iSeaFood = 0;
		for (int iDX = -CITY_RADIUS; iDX <= CITY_RADIUS; ++iDX)
		{
			for (int iDY = -CITY_RADIUS; iDY <= CITY_RADIUS; ++iDY)
			{
				const CvPlot* pLoopPlot = plotXY(pCenter->getX_INLINE(), pCenter->getY_INLINE(), iDX, iDY);
				if (casualIsSeaPlot(pLoopPlot) && pLoopPlot->calculateNatureYield(YIELD_FOOD, NO_TEAM, false) >= PORT_SEA_FOOD_MIN)
				{
					++iSeaFood;
				}
			}
		}
		return iSeaFood >= iMinSeaFoodPlots;
	}

	struct CasualSitePlot
	{
		int iIndex;
		CasualPlotEval kKeep;
		CasualPlotEval kClear;
		bool bForest;
		bool bClear;
		bool bUsed;
		const CasualPlotEval& eval() const { return (bForest && !bClear) ? kKeep : kClear; }
	};

	struct CasualClearCandidate
	{
		int iGain;
		int iPos;
		bool operator<(const CasualClearCandidate& kOther) const
		{
			return iGain != kOther.iGain ? iGain > kOther.iGain : iPos < kOther.iPos;
		}
	};

	bool casualIsOtherOwner(const CvPlot* pPlot, PlayerTypes ePlayer)
	{
		const PlayerTypes eOwner = pPlot->getOwnerINLINE();
		return eOwner != NO_PLAYER && eOwner != ePlayer && !GET_PLAYER(eOwner).isNative();
	}

	// the city plot itself: food plus the best other yield, no citizen needed
	void casualCenterYield(const CvPlot* pCenter, PlayerTypes ePlayer, int& iFood, YieldTypes& eOther, int& iOtherAmount)
	{
		iFood = 0;
		eOther = NO_YIELD;
		iOtherAmount = 0;
		int iBestValue = 0;
		const bool bCity = pCenter->isCity();
		for (int iYield = 0; iYield < NUM_YIELD_TYPES; ++iYield)
		{
			const YieldTypes eYield = (YieldTypes)iYield;
			const CvYieldInfo& kYield = GC.getYieldInfo(eYield);
			if (!kYield.isCargo() || s_aiYieldValue[iYield] <= 0)
			{
				continue;
			}
			int iAmount;
			if (bCity)
			{
				iAmount = pCenter->calculatePotentialYield(eYield, ePlayer, pCenter->getImprovementType(), false, pCenter->getRouteType(), NO_UNIT, false);
			}
			else
			{
				iAmount = pCenter->calculateNatureYield(eYield, GET_PLAYER(ePlayer).getTeam(), false);
				if (iAmount > 0)
				{
					iAmount += kYield.getCityChange();
				}
				iAmount = std::max(iAmount, kYield.getMinCity());
			}
			if (eYield == YIELD_FOOD)
			{
				iFood = std::max(0, iAmount);
			}
			else if (iAmount * s_aiYieldValue[iYield] > iBestValue)
			{
				iBestValue = iAmount * s_aiYieldValue[iYield];
				eOther = eYield;
				iOtherAmount = iAmount;
			}
		}
	}

	// Casual: a list entry is dropped if every citizen profession of its building needs a removed good
	// (price 0) and the building has no other use (storage, domestic market, water)
	bool casualIsUselessBuilding(BuildingClassTypes eClass)
	{
		const int iBuilding = GC.getBuildingClassInfo(eClass).getDefaultBuildingIndex();
		if (iBuilding < 0 || iBuilding >= GC.getNumBuildingInfos())
		{
			return false;
		}
		// Casual 0.23: "Simple" economy: silversmith, tailor and leather padder are off
		if (CasualEconomy::isBuildingDisabled((BuildingTypes)iBuilding))
		{
			return true;
		}
		const CvBuildingInfo& kBuilding = GC.getBuildingInfo((BuildingTypes)iBuilding);
		const int iSpecial = kBuilding.getSpecialBuildingType();
		if (iSpecial == NO_SPECIALBUILDING || kBuilding.getYieldStorage() > 0 || kBuilding.getDomesticMarketModifier() != 0 || kBuilding.isWater())
		{
			return false;
		}
		casualInitValues();
		int iProfessions = 0;
		for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
		{
			const CvProfessionInfo& kProf = GC.getProfessionInfo((ProfessionTypes)iProf);
			if (!kProf.isCitizen() || kProf.isWorkPlot() || kProf.getSpecialBuilding() != iSpecial)
			{
				continue;
			}
			++iProfessions;
			bool bRemovedInput = false;
			for (int i = 0; i < kProf.getNumYieldsConsumed(); ++i)
			{
				const int iInput = kProf.getYieldsConsumed(i);
				if (iInput > NO_YIELD && iInput < NUM_YIELD_TYPES && iInput != YIELD_FOOD && GC.getYieldInfo((YieldTypes)iInput).isCargo() && s_aiYieldValue[iInput] <= 0)
				{
					bRemovedInput = true;
				}
			}
			if (!bRemovedInput)
			{
				return false;
			}
		}
		return iProfessions > 0;
	}

	// Casual: the building of eClass for the city's civilization (or the default one)
	BuildingTypes casualCityBuilding(const CvCity* pCity, const char* szClass)
	{
		const int iClass = GC.getInfoTypeForString(szClass, true);
		if (pCity == NULL || iClass < 0 || iClass >= GC.getNumBuildingClassInfos())
		{
			return NO_BUILDING;
		}
		BuildingTypes eBuilding = GC.getCivilizationInfo(pCity->getCivilizationType()).getCivilizationBuildings((BuildingClassTypes)iClass);
		if (eBuilding == NO_BUILDING)
		{
			eBuilding = (BuildingTypes)GC.getBuildingClassInfo((BuildingClassTypes)iClass).getDefaultBuildingIndex();
		}
		return eBuilding;
	}

	// Casual: work area plot of pCity the city can use: not the city plot, not owned by somebody else
	// (same rule as evaluateSite: foreign plots beyond the inner ring, native land included, are lost),
	// not worked by another colony, not impassable
	bool casualIsCityWorkPlot(const CvCity* pCity, const CvPlot* pLoopPlot, int iDX, int iDY)
	{
		if (pLoopPlot == NULL || pLoopPlot->isCity() || pLoopPlot->isImpassable())
		{
			return false;
		}
		const PlayerTypes eOwner = pCity->getOwnerINLINE();
		const PlayerTypes eLoopOwner = pLoopPlot->getOwnerINLINE();
		if (eLoopOwner != NO_PLAYER && eLoopOwner != eOwner && (casualIsOtherOwner(pLoopPlot, eOwner) || std::max(abs(iDX), abs(iDY)) > 1))
		{
			return false;
		}
		const CvCity* pWorking = pLoopPlot->getWorkingCity();
		return pWorking == NULL || pWorking == pCity;
	}

	// Casual: workable plots of the city, land or water
	int casualCityWorkPlots(const CvCity* pCity, bool bWater)
	{
		if (pCity == NULL)
		{
			return 0;
		}
		int iCount = 0;
		for (int iDX = -CITY_RADIUS; iDX <= CITY_RADIUS; ++iDX)
		{
			for (int iDY = -CITY_RADIUS; iDY <= CITY_RADIUS; ++iDY)
			{
				if (iDX == 0 && iDY == 0)
				{
					continue;
				}
				const CvPlot* pLoopPlot = plotXY(pCity->getX_INLINE(), pCity->getY_INLINE(), iDX, iDY);
				if (casualIsCityWorkPlot(pCity, pLoopPlot, iDX, iDY) && pLoopPlot->isWater() == bWater)
				{
					++iCount;
				}
			}
		}
		return iCount;
	}

	// Casual: plain coast gives sea food only with the landing stage/dock (CvPlot::calculateYield adds the
	// city's SeaPlotYield to every passable water plot for food). Worth it once >= 2 such plots can be worked.
	bool casualWantsSeaFoodBuildings(const CvCity* pCity)
	{
		return pCity != NULL && pCity->isCoastal(GC.getMIN_WATER_SIZE_FOR_OCEAN())
			&& casualCityWorkPlots(pCity, true) >= SEA_FOOD_BUILDING_MIN_PLOTS;
	}

	// Casual: the city has the building of the class (or a higher tier of it)
	bool casualCityHas(const CvCity* pCity, const char* szClass)
	{
		const BuildingTypes eBuilding = casualCityBuilding(pCity, szClass);
		return eBuilding != NO_BUILDING && pCity->isHasConceptualBuilding(eBuilding);
	}

	// Casual: pCity may be NULL (list of a role without a city: the city dependent entries are left out,
	// except the second step of the main good, which then just follows its first step in the list)
	void casualBuildingList(CasualRoleTypes eRole, YieldTypes eMainYield, const CvCity* pCity, std::vector<BuildingClassTypes>& aeList)
	{
		aeList.clear();
		const char* aszNames[ROLE_BUILDINGS_MAX];
		int iNum = 0;
		// Casual: landing stage and dock right after the carpenter for coastal cities of every role
		const bool bSeaFood = (eRole != CASUAL_ROLE_PORT) && casualWantsSeaFoodBuildings(pCity);
		// Casual: second step of cotton: the tailor (festive clothes) once the weaver tier stands
		const bool bTailor = (eMainYield == YIELD_COTTON || eMainYield == YIELD_CLOTH)
			&& (pCity == NULL || casualCityHas(pCity, "BUILDINGCLASS_WEAVERS_HOUSE"));
		// Casual: combination good lined coats (coats + cloth) only where the hub rule brings both inputs
		// (the capital imports what the satellites export, CasualDashboard.py planTasks)
		const bool bLeatherPadder = (pCity != NULL) && pCity->isImport(YIELD_COATS) && pCity->isImport(YIELD_CLOTH);

		// processor chain of the main good: house, shop, factory
		const char* aszProcessor[3] = { NULL, NULL, NULL };
		switch (eMainYield)
		{
		case YIELD_TOBACCO: aszProcessor[0] = "BUILDINGCLASS_TOBACCONIST_HOUSE"; aszProcessor[1] = "BUILDINGCLASS_TOBACCONIST_SHOP"; aszProcessor[2] = "BUILDINGCLASS_CIGAR_FACTORY"; break;
		case YIELD_SUGAR: aszProcessor[0] = "BUILDINGCLASS_DISTILLERS_HOUSE"; aszProcessor[1] = "BUILDINGCLASS_DISTILLERY"; aszProcessor[2] = "BUILDINGCLASS_RUM_FACTORY"; break;
		case YIELD_COTTON: aszProcessor[0] = "BUILDINGCLASS_WEAVERS_HOUSE"; aszProcessor[1] = "BUILDINGCLASS_WEAVERS_SHOP"; aszProcessor[2] = "BUILDINGCLASS_TEXTILE_MILL"; break;
		case YIELD_FUR: aszProcessor[0] = "BUILDINGCLASS_FUR_TRADERS_HOUSE"; aszProcessor[1] = "BUILDINGCLASS_FUR_TRADING_POST"; aszProcessor[2] = "BUILDINGCLASS_FUR_FACTORY"; break;
		case YIELD_ORE: aszProcessor[0] = "BUILDINGCLASS_BLACKSMITH_HOUSE"; aszProcessor[1] = "BUILDINGCLASS_BLACKSMITH_SHOP"; aszProcessor[2] = "BUILDINGCLASS_IRONWORKS"; break;
		case YIELD_GOLD: aszProcessor[0] = "BUILDINGCLASS_SPICE_TRADERS_HOUSE"; aszProcessor[1] = "BUILDINGCLASS_SPICE_TRADERS_POST"; aszProcessor[2] = "BUILDINGCLASS_SPICE_TRADERS_HALL"; break;
		case YIELD_LUMBER: aszProcessor[0] = "BUILDINGCLASS_FURNITURE_MAKERS_HOUSE"; aszProcessor[1] = "BUILDINGCLASS_FURNITURY"; aszProcessor[2] = "BUILDINGCLASS_FURNITURE_FACTORY"; break;
		default: break;
		}

		if (bSeaFood)
		{
			aszNames[iNum++] = "BUILDINGCLASS_CARPENTER_SHOP";
			aszNames[iNum++] = "BUILDINGCLASS_LANDING_STAGE";
			aszNames[iNum++] = "BUILDINGCLASS_DOCK";
		}

		switch (eRole)
		{
		case CASUAL_ROLE_PORT:
			// Casual 0.26: hammers first (lumber mill, with the town hall as its prerequisite), then tools, then goods,
			// then school and church
			aszNames[iNum++] = "BUILDINGCLASS_CARPENTER_SHOP";
			aszNames[iNum++] = "BUILDINGCLASS_LANDING_STAGE";
			aszNames[iNum++] = "BUILDINGCLASS_WAREHOUSE";
			aszNames[iNum++] = "BUILDINGCLASS_DOCK";
			aszNames[iNum++] = "BUILDINGCLASS_LUMBER_MILL";
			aszNames[iNum++] = "BUILDINGCLASS_BLACKSMITH_HOUSE";
			aszNames[iNum++] = "BUILDINGCLASS_MARKET"; // cheap culture: the borders grow
			if (aszProcessor[0] != NULL)
			{
				aszNames[iNum++] = aszProcessor[0];
				aszNames[iNum++] = aszProcessor[1];
			}
			if (bTailor)
			{
				aszNames[iNum++] = "BUILDINGCLASS_TAILOR_HOUSE";
			}
			aszNames[iNum++] = "BUILDINGCLASS_SCHOOLHOUSE";
			aszNames[iNum++] = "BUILDINGCLASS_CITYHALL";
			aszNames[iNum++] = "BUILDINGCLASS_CHURCH";
			aszNames[iNum++] = "BUILDINGCLASS_DRYDOCK";
			if (bLeatherPadder)
			{
				aszNames[iNum++] = "BUILDINGCLASS_LEATHER_PADDER_HOUSE";
			}
			aszNames[iNum++] = "BUILDINGCLASS_PRINTING_PRESS";
			// Casual 0.26: one city of the player goes on to the university, the others stay with the school
			if (CasualEconomy::isUniversityCity(pCity))
			{
				aszNames[iNum++] = "BUILDINGCLASS_COLLEGE";
				aszNames[iNum++] = "BUILDINGCLASS_UNIVERSITY";
			}
			// provisions (bakery goods) for pioneers and scouts last, see CvCityAI::AI_casualIsTooEarly
			aszNames[iNum++] = "BUILDINGCLASS_BAKER_HOUSE";
			break;
		case CASUAL_ROLE_FOREST:
			aszNames[iNum++] = "BUILDINGCLASS_CARPENTER_SHOP";
			aszNames[iNum++] = "BUILDINGCLASS_LUMBER_MILL";
			aszNames[iNum++] = "BUILDINGCLASS_BLACKSMITH_HOUSE";
			aszNames[iNum++] = "BUILDINGCLASS_MARKET"; // cheap culture: the borders grow
			aszNames[iNum++] = "BUILDINGCLASS_WAREHOUSE";
			aszNames[iNum++] = "BUILDINGCLASS_FURNITURE_MAKERS_HOUSE";
			aszNames[iNum++] = "BUILDINGCLASS_WHEELWRIGHTS_WORKSHOP";
			// Casual: the armory is in Entwurf 5.4, but its gunsmith eats the tools the build list needs: last
			aszNames[iNum++] = "BUILDINGCLASS_ARMORY";
			break;
		case CASUAL_ROLE_PLANTATION:
			aszNames[iNum++] = "BUILDINGCLASS_CARPENTER_SHOP";
			aszNames[iNum++] = "BUILDINGCLASS_WAREHOUSE";
			aszNames[iNum++] = "BUILDINGCLASS_LUMBER_MILL"; // Casual 0.26: hammers, then tools, then goods
			aszNames[iNum++] = "BUILDINGCLASS_BLACKSMITH_HOUSE";
			aszNames[iNum++] = "BUILDINGCLASS_MARKET"; // cheap culture: the borders grow
			if (aszProcessor[0] != NULL)
			{
				aszNames[iNum++] = aszProcessor[0];
				aszNames[iNum++] = aszProcessor[1];
				aszNames[iNum++] = aszProcessor[2];
			}
			if (bTailor)
			{
				aszNames[iNum++] = "BUILDINGCLASS_TAILOR_HOUSE";
				aszNames[iNum++] = "BUILDINGCLASS_TAILOR_SHOP";
			}
			break;
		case CASUAL_ROLE_MINING:
			aszNames[iNum++] = "BUILDINGCLASS_CARPENTER_SHOP";
			aszNames[iNum++] = "BUILDINGCLASS_WAREHOUSE";
			// Casual 0.23: without silverware ("Simple" economy) silver is sold raw and needs no blacksmith
			if (eMainYield == YIELD_GOLD && !CasualEconomy::isYieldDisabled(YIELD_LUXURY_GOODS))
			{
				// silverware needs tools
				aszNames[iNum++] = "BUILDINGCLASS_BLACKSMITH_HOUSE";
			aszNames[iNum++] = "BUILDINGCLASS_MARKET"; // cheap culture: the borders grow
			}
			// Casual 0.26: silver is the exception to "hammers, tools, goods"
			if (aszProcessor[0] != NULL && eMainYield == YIELD_GOLD)
			{
				aszNames[iNum++] = aszProcessor[0];
			}
			aszNames[iNum++] = "BUILDINGCLASS_LUMBER_MILL";
			aszNames[iNum++] = "BUILDINGCLASS_BLACKSMITH_HOUSE";
			aszNames[iNum++] = "BUILDINGCLASS_MARKET"; // cheap culture: the borders grow
			if (aszProcessor[0] != NULL)
			{
				aszNames[iNum++] = aszProcessor[0];
				aszNames[iNum++] = aszProcessor[1];
			}
			break;
		default:
			break;
		}

		FAssert(iNum <= ROLE_BUILDINGS_MAX);
		for (int i = 0; i < iNum; ++i)
		{
			const BuildingClassTypes eClass = (BuildingClassTypes)GC.getInfoTypeForString(aszNames[i], true);
			if (eClass != NO_BUILDINGCLASS && std::find(aeList.begin(), aeList.end(), eClass) == aeList.end() && !casualIsUselessBuilding(eClass))
			{
				aeList.push_back(eClass);
			}
		}
	}
}

namespace CasualEconomy
{
	// Casual 0.23: goods that cannot be made in the "Simple" economy
	// Casual 0.26: college and university rise in one city per player. Once a city has one of them or has begun it, the
	// furthest of these cities is the one; before that every city may begin.
	bool isUniversityCity(const CvCity* pCity)
	{
		if (pCity == NULL)
		{
			return true;
		}
		const CvCity* pBest = NULL;
		int iBestTier = 0;
		int iBestProgress = 0;
		int iLoop;
		const CvPlayer& kOwner = GET_PLAYER(pCity->getOwnerINLINE());
		for (CvCity* pLoopCity = kOwner.firstCity(&iLoop); pLoopCity != NULL; pLoopCity = kOwner.nextCity(&iLoop))
		{
			int iTier = 0;
			int iProgress = 0;
			const BuildingTypes eCollege = casualCityBuilding(pLoopCity, "BUILDINGCLASS_COLLEGE");
			const BuildingTypes eUniversity = casualCityBuilding(pLoopCity, "BUILDINGCLASS_UNIVERSITY");
			if (eUniversity != NO_BUILDING)
			{
				iProgress = pLoopCity->getBuildingProduction(eUniversity);
				iTier = pLoopCity->isHasConceptualBuilding(eUniversity) ? 3 : 0;
			}
			if (eCollege != NO_BUILDING && iTier == 0)
			{
				if (pLoopCity->isHasConceptualBuilding(eCollege))
				{
					iTier = 2;
				}
				else
				{
					iProgress = pLoopCity->getBuildingProduction(eCollege);
					iTier = (iProgress > 0 || pLoopCity->getFirstBuildingOrder(eCollege) >= 0) ? 1 : 0;
				}
			}
			if (iTier > 0 && (pBest == NULL || iTier > iBestTier || (iTier == iBestTier && (iProgress > iBestProgress
				|| (iProgress == iBestProgress && pLoopCity->getID() < pBest->getID())))))
			{
				pBest = pLoopCity;
				iBestTier = iTier;
				iBestProgress = iProgress;
			}
		}
		return pBest == NULL || pBest == pCity;
	}

	bool isYieldDisabled(YieldTypes eYield)
	{
		switch (eYield)
		{
		case YIELD_LUXURY_GOODS:			// silverware
		case YIELD_PADDED_FURNITURE:
		case YIELD_PADDED_LEATHER_COATS:
		case YIELD_FESTIVE_CLOTHES:
			return casualIsSimpleEconomy();
		case YIELD_HEALTH:					// Casual 0.26: city health and law/crime are off in every game
		case YIELD_LAW:
		case YIELD_CRIME:
			return true;
		default:
			return false;
		}
	}

	bool isProfessionDisabled(ProfessionTypes eProfession)
	{
		if (eProfession <= NO_PROFESSION || eProfession >= GC.getNumProfessionInfos())
		{
			return false;
		}
		const CvProfessionInfo& kProf = GC.getProfessionInfo(eProfession);
		return kProf.getNumYieldsProduced() > 0 && isYieldDisabled((YieldTypes)kProf.getYieldsProduced(0));
	}

	// The furniture maker's buildings also make plain furniture and stay. Professions of goods that were removed
	// from the game (price 0: salt, everyday clothes) do not keep a building alive.
	bool isBuildingDisabled(BuildingTypes eBuilding)
	{
		if (eBuilding <= NO_BUILDING || eBuilding >= GC.getNumBuildingInfos())
		{
			return false;
		}
		const int iSpecial = GC.getBuildingInfo(eBuilding).getSpecialBuildingType();
		// Casual 0.26: city health and law/crime are off, their buildings have no use left
		if (iSpecial == SPECIALBUILDING_HEALTH || iSpecial == SPECIALBUILDING_WELL || iSpecial == SPECIALBUILDING_GRAVEYARD
			|| iSpecial == SPECIALBUILDING_LAW || iSpecial == SPECIALBUILDING_JAIL)
		{
			return true;
		}
		if (iSpecial == NO_SPECIALBUILDING || !casualIsSimpleEconomy())
		{
			return false;
		}
		bool bDisabled = false;
		for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
		{
			const CvProfessionInfo& kProf = GC.getProfessionInfo((ProfessionTypes)iProf);
			if (!kProf.isCitizen() || kProf.isWorkPlot() || kProf.getSpecialBuilding() != iSpecial)
			{
				continue;
			}
			const YieldTypes eOutput = (kProf.getNumYieldsProduced() > 0) ? (YieldTypes)kProf.getYieldsProduced(0) : NO_YIELD;
			if (isYieldDisabled(eOutput))
			{
				bDisabled = true;
			}
			else if (eOutput <= NO_YIELD || eOutput >= NUM_YIELD_TYPES || !GC.getYieldInfo(eOutput).isCargo() || casualMidPrice(eOutput) > 0)
			{
				return false;
			}
		}
		return bDisabled;
	}

	bool isExpertDisabled(UnitTypes eUnit)
	{
		if (eUnit <= NO_UNIT || eUnit >= GC.getNumUnitInfos())
		{
			return false;
		}
		// Casual 0.26: no doctors and judges, city health and law/crime are off
		if (eUnit == UNIT_DOCTOR || eUnit == UNIT_JUDGE)
		{
			return true;
		}
		if (!casualIsSimpleEconomy())
		{
			return false;
		}
		const int iClass = (int)GC.getUnitInfo(eUnit).getUnitClassType();
		bool bDisabled = false;
		for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
		{
			const CvProfessionInfo& kProf = GC.getProfessionInfo((ProfessionTypes)iProf);
			if (kProf.LbD_getExpert() != iClass)
			{
				continue;
			}
			const YieldTypes eOutput = (kProf.getNumYieldsProduced() > 0) ? (YieldTypes)kProf.getYieldsProduced(0) : NO_YIELD;
			if (isYieldDisabled(eOutput))
			{
				bDisabled = true;
			}
			else if (eOutput <= NO_YIELD || eOutput >= NUM_YIELD_TYPES || !GC.getYieldInfo(eOutput).isCargo() || casualMidPrice(eOutput) > 0)
			{
				return false;
			}
		}
		return bDisabled;
	}

	// Casual 0.26: fingerprint of all global defines. The base game's GlobalDefines.xml, a CustomAssets folder or a
	// stale cache can differ between two computers although the mod folder is identical.
	static int s_iDataFingerprint = 0;

	int dataFingerprint()
	{
		return s_iDataFingerprint;
	}

	// Called once when all defines are loaded and resolved. Sum of one hash per entry, so the order does not matter.
	void updateDataFingerprint()
	{
		FVariableSystem* pDefines = GC.getDefinesVarSystem();
		unsigned int iSum = 0;
		for (std::string szName = pDefines->GetFirstVariableName(); !szName.empty(); szName = pDefines->GetNextVariableName())
		{
			const FVariable* pVariable = pDefines->GetVariable(szName.c_str());
			if (pVariable == NULL)
			{
				continue;
			}
			unsigned int iHash = 2166136261u;
			for (uint i = 0; i < szName.size(); ++i)
			{
				iHash = (iHash ^ (unsigned char)szName[i]) * 16777619u;
			}
			if (pVariable->m_eType == FVARTYPE_INT || pVariable->m_eType == FVARTYPE_FLOAT)
			{
				iHash = (iHash ^ pVariable->m_uiValue) * 16777619u; // int and float share their four bytes
			}
			else if (pVariable->m_eType == FVARTYPE_STRING && pVariable->m_szValue != NULL)
			{
				for (const char* szChar = pVariable->m_szValue; *szChar != 0; ++szChar)
				{
					iHash = (iHash ^ (unsigned char)*szChar) * 16777619u;
				}
			}
			iHash ^= iHash >> 15;
			iSum += iHash * 2654435761u;
		}
		s_iDataFingerprint = (int)iSum;
	}

	int yieldValue(YieldTypes eYield)
	{
		if (eYield < 0 || eYield >= NUM_YIELD_TYPES)
		{
			return 0;
		}
		casualInitValues();
		return s_aiYieldValue[eYield];
	}

	int marketValue(YieldTypes eYield)
	{
		if (eYield < 0 || eYield >= NUM_YIELD_TYPES)
		{
			return 0;
		}
		return casualMidPrice(eYield);
	}

	void initTables()
	{
		// Casual: fill every lazily filled static table eagerly on the main thread (game init/load),
		// so that later readers never see a half-filled table. Each flag is set only after its table.
		casualInitValues();
		casualInitCombinations();
		roleEmphasize(CASUAL_ROLE_PORT);
		for (int iPlayer = 0; iPlayer < MAX_PLAYERS; ++iPlayer)
		{
			const CvPlayer& kPlayer = GET_PLAYER((PlayerTypes)iPlayer);
			if (kPlayer.getCivilizationType() == NO_CIVILIZATION)
			{
				continue;
			}
			for (int iYield = 0; iYield < NUM_YIELD_TYPES; ++iYield)
			{
				if (s_aiYieldValue[iYield] <= 0 || !GC.getYieldInfo((YieldTypes)iYield).isCargo())
				{
					continue;
				}
				casualExpert((PlayerTypes)iPlayer, (YieldTypes)iYield, false);
				casualExpert((PlayerTypes)iPlayer, (YieldTypes)iYield, true);
			}
		}
	}

	YieldTypes processedYield(YieldTypes eYield)
	{
		if (eYield < 0 || eYield >= NUM_YIELD_TYPES)
		{
			return NO_YIELD;
		}
		casualInitValues();
		return s_aeProcessed[eYield];
	}

	int targetPop(bool bCapital)
	{
		return bCapital ? TARGET_POP_CAPITAL : TARGET_POP_OTHER;
	}

	int plotValue(const CvPlot* pPlot, PlayerTypes ePlayer, YieldTypes* peBestYield, bool bKeepFeature)
	{
		CasualPlotEval kEval;
		casualEvaluatePlot(pPlot, ePlayer, bKeepFeature, kEval);
		if (peBestYield != NULL)
		{
			*peBestYield = kEval.eYield;
		}
		return kEval.iValue;
	}

	bool isForestPlot(const CvPlot* pPlot)
	{
		if (pPlot == NULL || pPlot->isWater() || pPlot->getFeatureType() == NO_FEATURE)
		{
			return false;
		}
		return pPlot->calculateNatureYield(YIELD_LUMBER, NO_TEAM, false) >= FOREST_MIN_LUMBER;
	}

	int countForestPlots(const CvPlot* pCenter, PlayerTypes ePlayer)
	{
		if (pCenter == NULL)
		{
			return 0;
		}
		int iCount = 0;
		for (int iDX = -CITY_RADIUS; iDX <= CITY_RADIUS; ++iDX)
		{
			for (int iDY = -CITY_RADIUS; iDY <= CITY_RADIUS; ++iDY)
			{
				if (iDX == 0 && iDY == 0)
				{
					continue;
				}
				const CvPlot* pLoopPlot = plotXY(pCenter->getX_INLINE(), pCenter->getY_INLINE(), iDX, iDY);
				if (pLoopPlot == NULL || (ePlayer != NO_PLAYER && casualIsOtherOwner(pLoopPlot, ePlayer)))
				{
					continue;
				}
				if (isForestPlot(pLoopPlot))
				{
					++iCount;
				}
			}
		}
		return iCount;
	}

	int minForestPlots(CasualRoleTypes eRole)
	{
		return (eRole == CASUAL_ROLE_FOREST) ? MIN_FOREST_FOREST_CITY : MIN_FOREST_DEFAULT;
	}

	int workableLandPlots(const CvCity* pCity)
	{
		return casualCityWorkPlots(pCity, false);
	}

	int cityMinForestPlots(const CvCity* pCity)
	{
		const int iConfigured = minForestPlots(pCity != NULL ? getCityRole(pCity) : NO_CASUAL_ROLE);
		if (pCity == NULL)
		{
			return iConfigured;
		}
		// Casual: a city with few land plots could never reach the minimum (island): at most half of them
		return std::min(iConfigured, workableLandPlots(pCity) / 2);
	}

	bool evaluateSite(const CvPlot* pCenter, PlayerTypes ePlayer, int iTargetPop, int iFlags, SiteInfo& kInfo)
	{
		kInfo.iValue = 0;
		kInfo.iProfit = 0;
		kInfo.iForestPlots = 0;
		kInfo.iPopulation = 0;
		kInfo.iForeignPlots = 0;
		kInfo.iLandPlots = 0;
		kInfo.eRole = NO_CASUAL_ROLE;
		kInfo.eMainYield = NO_YIELD;
		for (int i = 0; i < NUM_YIELD_TYPES; ++i)
		{
			kInfo.aiYieldValue[i] = 0;
		}
		if (pCenter == NULL || ePlayer <= NO_PLAYER || ePlayer >= MAX_PLAYERS || pCenter->isWater())
		{
			return false;
		}
		casualInitValues();
		const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
		const bool bCheck = (iFlags & SITE_CHECK_CONDITIONS) != 0;

		if (bCheck)
		{
			if (pCenter->getBonusType() != NO_BONUS || pCenter->isCity() || !kPlayer.canFound(pCenter->coord()))
			{
				return false;
			}
		}
		if ((iFlags & SITE_REQUIRE_PORT) != 0)
		{
			if (!casualIsPortSite(pCenter, (iFlags & SITE_RELAX_SEA_FOOD) != 0 ? 0 : PORT_MIN_SEA_FOOD_PLOTS))
			{
				return false;
			}
		}

		// plots of the work area
		const CvCity* pOwnCity = pCenter->getPlotCity();
		std::vector<CasualSitePlot> aPlots;
		aPlots.reserve(24);
		int iForest = 0;
		for (int iDX = -CITY_RADIUS; iDX <= CITY_RADIUS; ++iDX)
		{
			for (int iDY = -CITY_RADIUS; iDY <= CITY_RADIUS; ++iDY)
			{
				if (iDX == 0 && iDY == 0)
				{
					continue;
				}
				const CvPlot* pLoopPlot = plotXY(pCenter->getX_INLINE(), pCenter->getY_INLINE(), iDX, iDY);
				if (pLoopPlot == NULL || pLoopPlot->isCity())
				{
					continue;
				}
				// Casual 0.24: advice for a new colony uses only land the team has seen
				if (bCheck && !pLoopPlot->isRevealed(kPlayer.getTeam(), false))
				{
					continue;
				}
				// Casual: founding buys only the inner ring from the natives (CvUnit::doFound) and a
				// citizen works only plots of its owner (CvPlot), so foreign plots beyond radius 1 -
				// native land included - are not part of the work area
				const PlayerTypes eLoopOwner = pLoopPlot->getOwnerINLINE();
				if (eLoopOwner != NO_PLAYER && eLoopOwner != ePlayer &&
					(casualIsOtherOwner(pLoopPlot, ePlayer) || std::max(abs(iDX), abs(iDY)) > 1))
				{
					++kInfo.iForeignPlots;
					continue;
				}
				// plots of another colony are taken
				const CvCity* pWorking = pLoopPlot->getWorkingCity();
				if (pWorking != NULL && pWorking != pOwnCity)
				{
					continue;
				}
				CasualSitePlot kPlot;
				kPlot.iIndex = GC.getMap().plotNumINLINE(pLoopPlot->getX_INLINE(), pLoopPlot->getY_INLINE());
				CasualPlotEval kTemp;
				kPlot.kKeep = casualPlotEval(pLoopPlot, ePlayer, true, kTemp);
				kPlot.kClear = casualPlotEval(pLoopPlot, ePlayer, false, kTemp);
				kPlot.bForest = isForestPlot(pLoopPlot);
				kPlot.bClear = false;
				kPlot.bUsed = false;
				if (kPlot.bForest)
				{
					++iForest;
				}
				aPlots.push_back(kPlot);
			}
		}
		if (bCheck && iForest < 1)
		{
			return false;
		}

		// minimum forest: clear only where the value rises by half, and only above the minimum
		int iMinForest = (iForest >= MIN_FOREST_FOREST_CITY) ? MIN_FOREST_FOREST_CITY : MIN_FOREST_DEFAULT;
		// Casual: as cityMinForestPlots - at most half of the land plots of the work area
		{
			int iLandPlots = 0;
			for (uint i = 0; i < aPlots.size(); ++i)
			{
				const CvPlot* pLoopPlot = GC.getMap().plotByIndexINLINE(aPlots[i].iIndex);
				if (pLoopPlot != NULL && !pLoopPlot->isWater() && !pLoopPlot->isImpassable())
				{
					++iLandPlots;
				}
			}
			iMinForest = std::min(iMinForest, iLandPlots / 2);
			kInfo.iLandPlots = iLandPlots;
		}
		std::vector<CasualClearCandidate> aClear;
		for (uint i = 0; i < aPlots.size(); ++i)
		{
			const CasualSitePlot& kPlot = aPlots[i];
			if (kPlot.bForest && kPlot.kClear.iValue > kPlot.kKeep.iValue && kPlot.kClear.iValue * 100 >= kPlot.kKeep.iValue * CLEAR_GAIN_PERCENT)
			{
				CasualClearCandidate kCand = { kPlot.kClear.iValue - kPlot.kKeep.iValue, (int)i };
				aClear.push_back(kCand);
			}
		}
		std::sort(aClear.begin(), aClear.end());
		int iForestLeft = iForest;
		for (uint i = 0; i < aClear.size() && iForestLeft > iMinForest; ++i)
		{
			aPlots[aClear[i].iPos].bClear = true;
			--iForestLeft;
		}
		kInfo.iForestPlots = iForestLeft;

		// city plot
		int iFood;
		YieldTypes eCenterYield;
		int iCenterAmount;
		casualCenterYield(pCenter, ePlayer, iFood, eCenterYield, iCenterAmount);
		kInfo.aiYieldValue[YIELD_FOOD] += iFood * s_aiYieldValue[YIELD_FOOD];
		if (eCenterYield != NO_YIELD)
		{
			kInfo.aiYieldValue[eCenterYield] += iCenterAmount * s_aiYieldValue[eCenterYield];
		}

		// occupation: best plots first, as long as the food lasts (2 per citizen), up to the target size
		const int iConsumption = GLOBAL_DEFINE_FOOD_CONSUMPTION_PER_POPULATION;
		int iSurplus = iFood;
		int iPop = 0;
		while (iPop < iTargetPop)
		{
			int iBest = -1;
			for (uint i = 0; i < aPlots.size(); ++i)
			{
				if (!aPlots[i].bUsed && aPlots[i].eval().iValue > 0 && (iBest == -1 || aPlots[i].eval().iValue > aPlots[iBest].eval().iValue))
				{
					iBest = (int)i;
				}
			}
			if (iBest == -1)
			{
				break;
			}
			const CasualPlotEval& kBest = aPlots[iBest].eval();
			const int iOwnFood = (kBest.eYield == YIELD_FOOD) ? kBest.iFood : 0;
			if (iSurplus + iOwnFood - iConsumption >= 0)
			{
				aPlots[iBest].bUsed = true;
				iSurplus += iOwnFood - iConsumption;
				kInfo.aiYieldValue[kBest.eYield] += kBest.iValue;
				++iPop;
				continue;
			}
			// not enough food: the next citizen works the best food plot
			int iFoodPlot = -1;
			for (uint i = 0; i < aPlots.size(); ++i)
			{
				if (!aPlots[i].bUsed && aPlots[i].eval().iFood > 0 && (iFoodPlot == -1 || aPlots[i].eval().iFood > aPlots[iFoodPlot].eval().iFood))
				{
					iFoodPlot = (int)i;
				}
			}
			if (iFoodPlot == -1 || iSurplus + aPlots[iFoodPlot].eval().iFood - iConsumption < 0)
			{
				break;
			}
			aPlots[iFoodPlot].bUsed = true;
			iSurplus += aPlots[iFoodPlot].eval().iFood - iConsumption;
			kInfo.aiYieldValue[YIELD_FOOD] += aPlots[iFoodPlot].eval().iFood * s_aiYieldValue[YIELD_FOOD];
			++iPop;
		}
		kInfo.iPopulation = iPop;

		int iBestMain = 0;
		for (int iYield = 0; iYield < NUM_YIELD_TYPES; ++iYield)
		{
			kInfo.iValue += kInfo.aiYieldValue[iYield];
			if (iYield != YIELD_FOOD)
			{
				kInfo.iProfit += kInfo.aiYieldValue[iYield];
				if (kInfo.aiYieldValue[iYield] > iBestMain)
				{
					iBestMain = kInfo.aiYieldValue[iYield];
					kInfo.eMainYield = (YieldTypes)iYield;
				}
			}
		}
		if (kInfo.eMainYield == NO_YIELD)
		{
			kInfo.eMainYield = YIELD_FOOD;
		}

		// role (Entwurf 5.4): the good with the largest share of the profit
		const YieldTypes eMain = kInfo.eMainYield;
		if (iTargetPop >= TARGET_POP_CAPITAL && casualIsPortSite(pCenter, (iFlags & SITE_RELAX_SEA_FOOD) != 0 ? 0 : PORT_MIN_SEA_FOOD_PLOTS))
		{
			kInfo.eRole = CASUAL_ROLE_PORT;
		}
		else if (eMain == YIELD_TOBACCO || eMain == YIELD_SUGAR || eMain == YIELD_COTTON)
		{
			kInfo.eRole = CASUAL_ROLE_PLANTATION;
		}
		else if (eMain == YIELD_GOLD)
		{
			kInfo.eRole = CASUAL_ROLE_MINING;
		}
		else if (eMain == YIELD_LUMBER || (kInfo.iForestPlots >= MIN_FOREST_FOREST_CITY && eMain != YIELD_FUR))
		{
			kInfo.eRole = CASUAL_ROLE_FOREST;
		}
		else if (eMain == YIELD_FUR || eMain == YIELD_ORE)
		{
			kInfo.eRole = CASUAL_ROLE_MINING;
		}
		else if (pCenter->isCoastalLand(GC.getMIN_WATER_SIZE_FOR_OCEAN()))
		{
			kInfo.eRole = CASUAL_ROLE_PORT;
		}

		return kInfo.iValue > 0;
	}

	int siteValue(const CvPlot* pCenter, PlayerTypes ePlayer, int iTargetPop, CasualRoleTypes* peRole, YieldTypes* peMainYield)
	{
		SiteInfo kInfo;
		int iFlags = SITE_CHECK_CONDITIONS;
		if (iTargetPop >= TARGET_POP_CAPITAL)
		{
			iFlags |= SITE_REQUIRE_PORT;
		}
		const bool bSite = evaluateSite(pCenter, ePlayer, iTargetPop, iFlags, kInfo);
		if (peRole != NULL)
		{
			*peRole = bSite ? kInfo.eRole : NO_CASUAL_ROLE;
		}
		if (peMainYield != NULL)
		{
			*peMainYield = bSite ? kInfo.eMainYield : NO_YIELD;
		}
		return bSite ? kInfo.iValue : 0;
	}

	CasualRoleTypes suggestRoleInfo(const CvCity* pCity, SiteInfo& kInfo)
	{
		if (pCity == NULL)
		{
			// clears kInfo
			evaluateSite(NULL, NO_PLAYER, 0, 0, kInfo);
			return NO_CASUAL_ROLE;
		}
		const PlayerTypes eOwner = pCity->getOwnerINLINE();
		const bool bCapital = (GET_PLAYER(eOwner).getPrimaryCity() == pCity);
		evaluateSite(pCity->plot(), eOwner, targetPop(bCapital), 0, kInfo);
		CasualRoleTypes eRole = kInfo.eRole;
		if (bCapital && pCity->plot()->isCoastalLand(GC.getMIN_WATER_SIZE_FOR_OCEAN()))
		{
			eRole = CASUAL_ROLE_PORT;
		}
		return eRole;
	}

	CasualRoleTypes suggestRole(const CvCity* pCity, YieldTypes* peMainYield)
	{
		if (peMainYield != NULL)
		{
			*peMainYield = NO_YIELD;
		}
		if (pCity == NULL)
		{
			return NO_CASUAL_ROLE;
		}
		SiteInfo kInfo;
		const CasualRoleTypes eRole = suggestRoleInfo(pCity, kInfo);
		if (peMainYield != NULL)
		{
			*peMainYield = kInfo.eMainYield;
		}
		return eRole;
	}

	void addPlanYields(const SiteInfo& kInfo, bool* abPlanYields)
	{
		if (abPlanYields == NULL)
		{
			return;
		}
		for (int iYield = 0; iYield < NUM_YIELD_TYPES; ++iYield)
		{
			if (iYield == YIELD_FOOD || kInfo.aiYieldValue[iYield] <= 0)
			{
				continue;
			}
			if (iYield == kInfo.eMainYield || kInfo.aiYieldValue[iYield] * 100 >= kInfo.iProfit * COMBINATION_MIN_SHARE_PERCENT)
			{
				abPlanYields[iYield] = true;
			}
		}
	}

	int combinationBonus(PlayerTypes ePlayer, const bool* abPlanYields, const SiteInfo& kInfo, YieldTypes* peCombination)
	{
		if (peCombination != NULL)
		{
			*peCombination = NO_YIELD;
		}
		if (ePlayer <= NO_PLAYER || ePlayer >= MAX_PLAYERS || abPlanYields == NULL)
		{
			return 0;
		}
		casualInitCombinations();
		if (s_aCombinations.empty())
		{
			return 0;
		}
		bool abSite[NUM_YIELD_TYPES];
		bool abBoth[NUM_YIELD_TYPES];
		bool abCounted[NUM_YIELD_TYPES];
		for (int i = 0; i < NUM_YIELD_TYPES; ++i)
		{
			abSite[i] = false;
			abCounted[i] = false;
		}
		addPlanYields(kInfo, abSite);
		for (int i = 0; i < NUM_YIELD_TYPES; ++i)
		{
			abBoth[i] = abPlanYields[i] || abSite[i];
		}

		const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
		int iBonus = 0;
		int iBestOne = 0;
		for (uint iComb = 0; iComb < s_aCombinations.size(); ++iComb)
		{
			const CasualCombination& kComb = s_aCombinations[iComb];
			if (!kPlayer.CivEffect().canUseProfession(kComb.eProfession))
			{
				continue;
			}
			// only a site that completes the combination: the plan alone lacks an input, plan and site have all
			bool bPlanHasAll = true;
			bool bWithSiteAll = true;
			for (int i = 0; i < kComb.iNumInputs; ++i)
			{
				if (!casualInputCovered(kComb.aaeSources[i], abPlanYields))
				{
					bPlanHasAll = false;
				}
				if (!casualInputCovered(kComb.aaeSources[i], abBoth))
				{
					bWithSiteAll = false;
				}
			}
			if (bPlanHasAll || !bWithSiteAll)
			{
				continue;
			}
			// the site's goods that cover a missing input count +COMBINATION_BONUS_PERCENT, each good once
			int iThis = 0;
			for (int i = 0; i < kComb.iNumInputs; ++i)
			{
				if (casualInputCovered(kComb.aaeSources[i], abPlanYields))
				{
					continue;
				}
				for (uint j = 0; j < kComb.aaeSources[i].size(); ++j)
				{
					const YieldTypes eSource = kComb.aaeSources[i][j];
					if (abSite[eSource] && !abCounted[eSource])
					{
						abCounted[eSource] = true;
						iThis += kInfo.aiYieldValue[eSource] * COMBINATION_BONUS_PERCENT / 100;
					}
				}
			}
			iBonus += iThis;
			if (peCombination != NULL && (*peCombination == NO_YIELD || iThis > iBestOne))
			{
				*peCombination = kComb.eOutput;
				iBestOne = iThis;
			}
		}
		return iBonus;
	}

	EmphasizeTypes roleEmphasize(CasualRoleTypes eRole)
	{
		static bool bInit = false;
		static EmphasizeTypes aeEmphasize[NUM_CASUAL_ROLES];
		if (!bInit)
		{
			static const char* aszTypes[NUM_CASUAL_ROLES] = { "EMPHASIZE_CASUAL_ROLE_PORT", "EMPHASIZE_CASUAL_ROLE_FOREST", "EMPHASIZE_CASUAL_ROLE_PLANTATION", "EMPHASIZE_CASUAL_ROLE_MINING" };
			for (int i = 0; i < NUM_CASUAL_ROLES; ++i)
			{
				aeEmphasize[i] = (EmphasizeTypes)GC.getInfoTypeForString(aszTypes[i], true);
				if (aeEmphasize[i] < 0 || aeEmphasize[i] >= GC.getNumEmphasizeInfos())
				{
					aeEmphasize[i] = NO_EMPHASIZE;
				}
			}
			bInit = true; // Casual: set only after the table is filled (see initTables)
		}
		if (eRole <= NO_CASUAL_ROLE || eRole >= NUM_CASUAL_ROLES)
		{
			return NO_EMPHASIZE;
		}
		return aeEmphasize[eRole];
	}

	CasualRoleTypes getCityRole(const CvCity* pCity)
	{
		if (pCity == NULL)
		{
			return NO_CASUAL_ROLE;
		}
		for (int i = 0; i < NUM_CASUAL_ROLES; ++i)
		{
			const EmphasizeTypes eEmphasize = roleEmphasize((CasualRoleTypes)i);
			if (eEmphasize != NO_EMPHASIZE && pCity->AI_isEmphasize(eEmphasize))
			{
				return (CasualRoleTypes)i;
			}
		}
		return NO_CASUAL_ROLE;
	}

	int roleBuildingCount(CasualRoleTypes eRole, YieldTypes eMainYield, const CvCity* pCity)
	{
		std::vector<BuildingClassTypes> aeList;
		casualBuildingList(eRole, eMainYield, pCity, aeList);
		return (int)aeList.size();
	}

	BuildingClassTypes roleBuilding(CasualRoleTypes eRole, YieldTypes eMainYield, int iIndex, const CvCity* pCity)
	{
		std::vector<BuildingClassTypes> aeList;
		casualBuildingList(eRole, eMainYield, pCity, aeList);
		if (iIndex < 0 || iIndex >= (int)aeList.size())
		{
			return NO_BUILDINGCLASS;
		}
		return aeList[iIndex];
	}

	void beginPlotCache(PlayerTypes ePlayer)
	{
		s_bCacheOn = true;
		s_eCachePlayer = ePlayer;
		const int iNumPlots = GC.getMap().numPlotsINLINE();
		for (int iSet = 0; iSet < 2; ++iSet)
		{
			s_aCache[iSet].resize(iNumPlots);
			s_abCached[iSet].assign(iNumPlots, false);
		}
	}

	void endPlotCache()
	{
		s_bCacheOn = false;
		s_eCachePlayer = NO_PLAYER;
		for (int iSet = 0; iSet < 2; ++iSet)
		{
			s_aCache[iSet].clear();
			s_abCached[iSet].clear();
		}
	}
}

// Casual 0.27: see CasualEconomy.h
bool CasualEconomy::isFastPlayer(PlayerTypes ePlayer)
{
	if (ePlayer <= NO_PLAYER || ePlayer >= MAX_PLAYERS)
	{
		return false;
	}
	const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
	return kPlayer.isPlayable() || kPlayer.isEurope();
}

int CasualEconomy::scaleToSpeed(int iMediumValue)
{
	const CvGameSpeedInfo& kSpeed = GC.getGameSpeedInfo(GC.getGameINLINE().getGameSpeedType());
	if (strncmp(kSpeed.getType(), "GAMESPEED_CASUAL", 16) != 0)
	{
		return iMediumValue;
	}
	return (iMediumValue * kSpeed.getTrainPercent() + 25) / 50;
}

int CasualEconomy::movementPercent(const CvUnit& kUnit)
{
	if (!isFastPlayer(kUnit.getOwnerINLINE()))
	{
		return 100;
	}
	return (kUnit.getDomainType() == DOMAIN_SEA) ? CASUAL_SEA_MOVE_PERCENT : CASUAL_LAND_MOVE_PERCENT;
}
