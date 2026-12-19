// cityAI.cpp

#include "CvGameCoreDLL.h"
#include "CvGlobals.h"
#include "CvGameCoreUtils.h"
#include "CvCityAI.h"
#include "DesyncMonitor.h"
#include "CvGameAI.h"
#include "CvPlot.h"
#include "CvArea.h"
#include "CvPlayerAI.h"
#include "CvTeamAI.h"
#include "CyCity.h"
#include "CyArgsList.h"
#include "CvInfos.h"
#include "FProfiler.h"

#include "CvDLLPythonIFaceBase.h"
#include "CvDLLInterfaceIFaceBase.h"
#include "CvDLLFAStarIFaceBase.h"

#include "CvSavegame.h"
#include <algorithm>
#include <set>
#include "BetterBTSAI.h"

#include "TBB.h"
#include <boost/array.hpp>

#include "DeferredPopEject.h"
#include "CasualEconomy.h"

#define BUILDINGFOCUS_NO_RECURSION			(1 << 31)
#define BUILDINGFOCUS_BUILD_ANYTHING		(1 << 30)
#define BUILDINGFOCUS_MILITARY				(1 << 29)	// TAC - AI Buildings - koma13

#define YIELD_DISCOUNT_TURNS 			10

// Casual: constants and helpers for the automation of human cities (see the end of this file)
namespace
{
	// Casual: citizen rules (Entwurf 6.2)
	const int CASUAL_ROLE_YIELD_PERCENT = 150;		// goods of the role count 1.5 times
	const int CASUAL_FULL_STORAGE_PERCENT = 90;		// storage above 90 % ...
	const int CASUAL_FULL_STORAGE_VALUE_PERCENT = 50;	// ... counts half
	const int CASUAL_EXPERT_PERCENT = 150;			// an expert in his own profession: fixed surcharge of 50 %
	const int CASUAL_INPUT_COVERED_PERCENT = 90;	// 90 % rule: an input covered to 90 % counts as fully covered
	const int CASUAL_STATESMAN_MIN_POP = 4;			// Casual: one statesman from size 4 (was 6) ...
	const int CASUAL_STATESMAN_POP_STEP = 6;		// ... plus one per 6 population ...
	const int CASUAL_STATESMAN_REBEL_TARGET = 60;	// ... while the city's own rebel percentage is below 60 % (Casual 0.17: was 50, the team then stalled below the 50 % needed to declare)
	const int CASUAL_LUMBER_MIN_STOCK = 30;			// Casual: below this stock and without lumber production a lumberjack is placed (rule 5)
	const int CASUAL_LUMBER_PLENTY = 100;			// Casual 0.26: from this lumber stock the lumberjack helps the carpenter
	const int CASUAL_TOOLMAKER_MIN_POP = 4;		// Casual 0.26: from this size a colony makes its own tools ...
	const int CASUAL_TOOLS_TARGET = 60;				// ... until this stock is reached
	const int CASUAL_ORE_MIN_STOCK = 30;			// Casual 0.26: below this ore stock somebody digs ore
	const int CASUAL_SMITH_MIN_ORE = 6;				// Casual 0.26: ore for two turns of a smith
	const int CASUAL_WORKSHOP_MIN_STOCK = 50;		// Casual 0.26: raw goods in stock that justify a workshop
	const int CASUAL_WAGON_MIN_POP = 3;				// Casual: no wagon from cities below size 3
	const int CASUAL_TOOLS_RESERVE = 20;			// Casual: tools kept for the next pioneer/settler ...
	const int CASUAL_TOOLS_RESERVE_MAX_POP = 4;		// ... in cities below size 4 ...
	const int CASUAL_TOOLS_RESERVE_MAX_CITIES = 3;	// ... while the player has fewer than 3 cities
	const int CASUAL_PREREQ_DEPTH = 3;				// Casual: build list resolves missing prerequisites this deep
	const int CASUAL_FOREST_MIN_POP = 3;			// Casual: minimum forest / reforestation only from size 3
	const int CASUAL_GENERAL_BUILDINGS_MIN_POP = 8;	// tavern from size 8
	const int CASUAL_PROVISIONS_MIN_POP = 8;		// Casual 0.26: bakers (provisions) from size 8 and with a lumber mill
	const int CASUAL_THREAT_RANGE = 5;				// Casual: an enemy land unit this close puts the defence chain first (was 3)
	const int CASUAL_THREAT_SEA_RANGE = 6;			// Casual: an enemy ship with cargo this close, too
	const int CASUAL_FOOD_SURPLUS_TARGET = 2;		// Casual: food surplus aimed for below the target size (rule 1)

	// Casual: pioneers (Entwurf 6.5)
	const int CASUAL_CLEAR_GAIN_PERCENT = 150;		// clear a normal forest plot only if its value rises by half
	const int CASUAL_CLEAR_SPECIAL_VALUE = 1000;	// high fixed value: clear a special plot (bonus under forest)
	const int CASUAL_REFOREST_VALUE = 500;			// value of reforestation on the poorest plot below the minimum forest

	bool casualProfessionProduces(const CvProfessionInfo& kProfession, YieldTypes eYield)
	{
		for (int i = 0; i < kProfession.getNumYieldsProduced(); ++i)
		{
			if (kProfession.getYieldsProduced(i) == eYield)
			{
				return true;
			}
		}
		return false;
	}

	bool casualProfessionConsumes(const CvProfessionInfo& kProfession, YieldTypes eYield)
	{
		for (int i = 0; i < kProfession.getNumYieldsConsumed(); ++i)
		{
			if (kProfession.getYieldsConsumed(i) == eYield)
			{
				return true;
			}
		}
		return false;
	}

	// special plot: bonus under forest that yields tobacco, sugar, cotton, ore or silver (Entwurf 6.5 point 1)
	bool casualIsSpecialForestBonus(const CvPlot* pPlot)
	{
		const BonusTypes eBonus = pPlot->getBonusType();
		if (eBonus == NO_BONUS)
		{
			return false;
		}
		const CvBonusInfo& kBonus = GC.getBonusInfo(eBonus);
		const YieldTypes aeYields[5] = { YIELD_TOBACCO, YIELD_SUGAR, YIELD_COTTON, YIELD_ORE, YIELD_GOLD };
		for (int i = 0; i < 5; ++i)
		{
			if (kBonus.getYieldChange(aeYields[i]) > 0)
			{
				return true;
			}
		}
		return false;
	}

	// reforestation: a build whose result feature yields lumber
	bool casualIsForestBuild(const CvBuildInfo& kBuild)
	{
		const int iFeature = kBuild.getResultFeature();
		if (iFeature < 0 || iFeature >= GC.getNumFeatureInfos())
		{
			return false;
		}
		return GC.getFeatureInfo((FeatureTypes)iFeature).getYieldChange(YIELD_LUMBER) > 0;
	}
}


// Public Functions...

CvCityAI::CvCityAI()
{
	m_bForceEmphasizeCulture = false;
	m_bCasualCitizenRules = false;
	m_bCasualKeepTools = false;
	m_pCasualReforestPlot = NULL;
	m_iCasualReforestState = -1;
	AI_reset();
}


CvCityAI::~CvCityAI()
{
	AI_uninit();
}


void CvCityAI::AI_init()
{
	AI_reset();

	//--------------------------------

	GET_PLAYER(getOwnerINLINE()).AI_manageEconomy();

	// Init other game data
	AI_assignWorkingPlots();

	AI_updateBestBuild();

	AI_assignDesiredYield();

	m_iFoundValue = plot()->getFoundValue(getOwnerINLINE());
}


void CvCityAI::AI_uninit()
{
}


// FUNCTION: AI_reset()
// Initializes data members that are serialized.
void CvCityAI::AI_reset()
{
	AI_uninit();
	AI_resetSavedData();

	m_iWorkforceHack = 0;
	m_bCasualCitizenRules = false;
	m_bCasualKeepTools = false;
	m_pCasualReforestPlot = NULL;
	m_iCasualReforestState = -1;
	for (int iYield = 0; iYield < NUM_YIELD_TYPES; ++iYield)
	{
		m_abCasualRoleYield[iYield] = false;
		m_aiCasualOutputValue[iYield] = -1;
		m_aiCasualInputValue[iYield] = -1;
	}
}


void CvCityAI::AI_doTurn()
{
	PROFILE_FUNC();

	UnitTypes eUnit = GC.getCivilizationInfo(getCivilizationType()).getCivilizationUnits(GLOBAL_DEFINE_DEFAULT_POPULATION_UNIT);
	CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());

	AI_doTradedYields();

	if (!isHuman())
	{
		AI_updateRequiredYieldLevels();
	}

	AI_updateWorkersNeededHere();

	AI_updateBestBuild();

	AI_updateRouteToCity();

	if (AI_getGiftTimer() > 0)
	{
		AI_changeGiftTimer(-1);
	}

	// R&R, ray, Natives Trading - START
	if (AI_getTradeTimer() > 0)
	{
		AI_changeTradeTimer(-1);
	}
	// R&R, ray, Natives Trading - END

#if 0
	if (isHuman())
	{
	    if (isProductionAutomated())
	    {
	        AI_doHurry();
	    }
		return;
	}

	AI_doHurry();
#endif
	if (!isHuman())
	{
		AI_doEmphasize();
	}
}

//struct PopUnit
//{
//	CvUnit* m_pUnit;
//	ProfessionTypes m_eIdealProfession;
//
//	int calculateValue() const
//	{
//		int iValue = 100;
//		if (eIdealProfession != NO_PROFESSION)
//		{
//			iValue += 100;
//			if (GC.getProfessionInfo(eIdealProfession).getYieldProduced() == YIELD_FOOD)
//			{
//				iValue += 50;
//			}
//		}
//		return iValue;
//	}
//
//	bool operator < (const PopUnit& rhs) const
//	{
//		return calculateValue() < rhs.calculateValue();
//	}
//};

tbb::mutex jobMutex;

void CvCityAI::AI_assignWorkingPlots()
{
	PROFILE_FUNC();

	if (isOccupation())
	{
	    return;
	}

	if (getPopulation() == 0)
	{
		return;
	}

	AI_assignCityPlot();

	jobMutex.lock();

	// No need to call this here, once per turn should be enough
	//GET_PLAYER(getOwnerINLINE()).AI_manageEconomy();

	AI_updateNeededYields();

	// Casual: citizen rules for human cities with a confirmed role (Entwurf 6.2).
	// Computed under jobMutex: CasualEconomy keeps lazily filled static tables.
	const bool bCasualOldRules = m_bCasualCitizenRules;
	AI_casualUpdateCitizenRules();

	//remove non-city people
	removeNonCityPopulationUnits();
	jobMutex.unlock();

	// Casual 0.20: did a carpenter work before this assignment? (lumber hysteresis of young colonies)
	bool bCasualHadCarpenter = false;
	for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
	{
		const CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
		if (pLoopUnit != NULL && pLoopUnit->getProfession() != NO_PROFESSION)
		{
			const CvProfessionInfo& kLoopProfession = GC.getProfessionInfo(pLoopUnit->getProfession());
			if (!kLoopProfession.isWorkPlot() && casualProfessionProduces(kLoopProfession, YIELD_HAMMERS))
			{
				bCasualHadCarpenter = true;
			}
		}
	}


	/*
	Citizen Algorithm:
	Take all citizens which aren't locked in place, put them in a pool.
	Now take the first citizen from the pool and place it on the highest value plot,
	unless the existing worker has even higher value.
	If a worker is displaced, it is returned to the pool.
	Take the next citizen from the pool..
	Once the pool is empty, the workforce is optimally allocated.

	This algorithm will find a good workforce
	it's kind of expensive, but not THAT expensive with only 8 plots per colony
	and the population numbers being low.
	*/

	std::deque<CvUnit*> citizens;
	const int iMaxPasses = 3;
	for (int iPass = 0; iPass < iMaxPasses; ++iPass)
	{
		for (uint i = 0; i < m_aPopulationUnits.size(); ++i)
		{
			CvUnit* pUnit = m_aPopulationUnits[i];
			if (!pUnit->isColonistLocked())
			{

				ProfessionTypes eIdealProfession = pUnit->AI_getIdealProfession();
				if (eIdealProfession != NO_PROFESSION)
				{
					if (!pUnit->canHaveProfession(eIdealProfession, true, NULL))
					{
						eIdealProfession = NO_PROFESSION;
					}
				}
				if (eIdealProfession != NO_PROFESSION)
				{
					// R&R, ray , MYCP partially based on code of Aymerick - START
					if (GC.getProfessionInfo(eIdealProfession).getYieldsConsumed(0) != NO_YIELD)
					// R&R, ray , MYCP partially based on code of Aymerick - END
					{
						if (iPass == 0)
						{
							citizens.push_back(pUnit);
						}
					}
					else
					{
						if (iPass == 1)
						{
							citizens.push_back(pUnit);
						}
					}
				}
				else
				{
					if (iPass == 2)
					{
						citizens.push_back(pUnit);
					}
				}
			}
		}
	}

	uint iMaxIterations = citizens.size() * 4;

	uint iCount = 0;
	while (!citizens.empty())
	{
		CvUnit* pUnit = citizens.back();
		citizens.pop_back();
		FAssert (pUnit != NULL);

		CvPlot* pWorkedPlot =  getPlotWorkedByUnit(pUnit);
		if (pWorkedPlot != NULL)
		{
			jobMutex.lock();
			clearUnitWorkingPlot(pWorkedPlot);
			jobMutex.unlock();
		}

		CvUnit* const pOldUnit = AI_parallelAssignToBestJob(*pUnit);

		// Limit the number of attempt for this citizen
		if (pOldUnit != NULL)
		{
			if (std::find(citizens.begin(), citizens.end(), pOldUnit) == citizens.end())
			{
				citizens.push_front(pOldUnit);
			}
		}

		iCount++;
		if (iCount > iMaxIterations)
		{
			if (pUnit->getProfession() == NO_PROFESSION)
			{
			// Check if there's a sensible reason why we failed to employ the citizen
			const int iNetFood = foodDifference();
			const int iStoredFood = getYieldStored(YIELD_FOOD);
			CvWString szTempBuffer;
			szTempBuffer.Format(L"AI plot assignment confusion. Unit: %s in city: %s could not be assigned to a job!. \
				Food difference: %d Food Stored: %d Available plots: %d", pUnit->getNameAndProfession().GetCString(), getName().GetCString(),
				iNetFood, iStoredFood, getNumAvailableWorkPlots());
			std::string s(szTempBuffer.begin(), szTempBuffer.end());
			FAssertMsg(false, s.c_str());
			}
			break;
		}
	}

	if (isNative())
	{
		m_bCasualCitizenRules = bCasualOldRules; // Casual: natives never use the citizen rules
		AI_setAssignWorkDirty(false);
		return;
	}


	//Now see if swapping citizens will help.
	for (uint i = 0; i < m_aPopulationUnits.size(); ++i)
	{
		CvUnit* pUnit = m_aPopulationUnits[i];
		if (pUnit != NULL)
		{
			if (!pUnit->isColonistLocked())
			{
				if (pUnit->getProfession() != NO_PROFESSION)
				{
					AI_juggleColonist(pUnit);
				}
			}
		}
	}

	// Casual: basic needs (Entwurf 6.2 rule 5) as a separate step after the assignment, independent of the
	// value scale; then the food follow-up (rule 1, food first); then the rules end with this assignment
	// Casual 0.19: also for young human colonies without a role (below size 4), so that a new colony is fed,
	// gets its lumberjack and carpenter and does not put its only citizen into the town hall
	// Casual 0.21: every size (was below size 4): a colony that grew to 5 without a role lost its carpenter and
	// piled up 118 lumber with four lumberjacks
	if (m_bCasualCitizenRules || isHuman())
	{
		AI_casualBasicNeedsFollowUp(bCasualHadCarpenter);
		AI_casualFoodFollowUp();
		AI_casualSwapExperts();
	}
	m_bCasualCitizenRules = bCasualOldRules;

	AI_setAssignWorkDirty(false);

	if ((getOwnerINLINE() == GC.getGameINLINE().getActivePlayer()) && isCitySelected())
	{   // TODO: defer to main thread
		jobMutex.lock();
		gDLL->getInterfaceIFace()->setDirty(CitizenButtons_DIRTY_BIT, true);
		gDLL->getInterfaceIFace()->setDirty(CityScreen_DIRTY_BIT, true);
		jobMutex.unlock();
	}

	// If we failed to find a job for this citizen, just remove it from the city.
	// In the parallel caller, we defer removals to a deterministic serial phase.

	DeferredPopEjectQueue* pQ = g_pDeferredPopEjectQ;

	const int iDefaultProf =
		GC.getCivilizationInfo(GET_PLAYER(getOwnerINLINE()).getCivilizationType()).getDefaultProfession();

	// Serial callers must also respect the "leave 1 colonist" rule.
	int maxRemoveSerial = getPopulation() - 1;

	for (int i = (int)m_aPopulationUnits.size() - 1; i >= 0; --i)
	{
		CvUnit* const pUnit = m_aPopulationUnits[i];
		if (pUnit == NULL)
			continue;

		if (pUnit->getProfession() != NO_PROFESSION)
			continue;

		if (pQ != NULL)
		{
			// Parallel caller: defer mutation
			DeferredPopEject it;
			it.pCity = this;
			it.pUnit = pUnit;
			pQ->push(it);
		}
		else
		{
			// Serial callers: remove now, but never remove last citizen.
			if (maxRemoveSerial <= 0)
				break;

			const bool ok = removePopulationUnit(
				CREATE_ASSERT_DATA,
				pUnit,
				false,
				(ProfessionTypes)iDefaultProf);

			if (ok)
				--maxRemoveSerial;
		}
	}

}

void CvCityAI::AI_updateAssignWork()
{
	if (AI_isAssignWorkDirty())
	{
		GET_PLAYER(getOwnerINLINE()).AI_manageEconomy();

		AI_assignWorkingPlots();

		AI_setAssignWorkDirty(false);
	}
}


bool CvCityAI::AI_avoidGrowth() const
{
	PROFILE_FUNC();

	if (AI_isEmphasizeAvoidGrowth())
	{
		return true;
	}

	return false;
}

void CvCityAI::AI_setAvoidGrowth(bool bNewValue)
{
	bool bCurrentValue = AI_isEmphasizeAvoidGrowth();

	if (bCurrentValue == bNewValue)
	{
		return;
	}

	for (int i = 0; i < GC.getNumEmphasizeInfos(); ++i)
	{
		if (GC.getEmphasizeInfo((EmphasizeTypes)i).isAvoidGrowth())
		{
			AI_setEmphasize((EmphasizeTypes)i, bNewValue);
		}
	}
}


bool CvCityAI::AI_ignoreGrowth() const
{
	PROFILE_FUNC();

	if (AI_getEmphasizeYieldCount(YIELD_FOOD) <= 0)
	{
		if (!AI_foodAvailable((isHuman()) ? 0 : 1))
		{
			return true;
		}
	}

	return false;
}


void CvCityAI::AI_chooseProduction()
{
	PROFILE_FUNC();

	CvArea* pWaterArea;

	CvPlayerAI& kPlayer = GET_PLAYER(getOwnerINLINE());

	if (isProduction())
	{
		if (getProduction() > 0)
		{
			if (getProduction() >= getProductionNeeded(YIELD_HAMMERS))
			{
				// veto keep building if we've already stored enough hammers to complete
				// the build. At this point we're just waiting for other yields (e.g. tools)
				// to complete the build, so the AI should switch to another build to avoid banking
				// too many hammers
				clearOrderQueue();
			}
			// if less than 3 turns left, keep building current item
			else if (getProductionTurnsLeft() <= 3)
			{
				return;
			}
			else
			{
				clearOrderQueue();
			}
		}
		// If we're producing FF points we should consider swithcing production
		clearOrderQueue();
	}

	// only clear the dirty bit if we actually do a check, multiple items might be queued
	AI_setChooseProductionDirty(false);

	if (GC.getUSE_AI_CHOOSE_PRODUCTION_CALLBACK()) // K-Mod. block unused python callbacks
	{
		// allow python to handle it
		CyCity* pyCity = new CyCity(this);
		CyArgsList argsList;
		argsList.add(gDLL->getPythonIFace()->makePythonObject(pyCity));	// pass in city class
		long lResult = 0;
		gDLL->getPythonIFace()->callFunction(PYGameModule, "AI_chooseProduction", argsList.makeFunctionArgs(), &lResult);
		delete pyCity;	// python fxn must not hold on to this pointer
		if (lResult == 1)
		{
			return;
		}
	}

	// Casual: human city with a confirmed role and automated production (Entwurf 6.3)
	if (kPlayer.isHuman() && CasualEconomy::getCityRole(this) != NO_CASUAL_ROLE)
	{
		if (AI_casualChooseProduction())
		{
			return;
		}
		// Casual: nothing of the role list fits - old building logic, no units
		if (AI_chooseBuilding(0, MAX_INT, 8))
		{
			return;
		}
		if (isBestPortCity())
		{
			if (AI_chooseBuilding(BUILDINGFOCUS_BUILD_ANYTHING, MAX_INT, 8))
			{
				return;
			}
		}
		if (AI_chooseConvince())
		{
			return;
		}
		AI_chooseBuilding(BUILDINGFOCUS_MILITARY, MAX_INT, 8);
		return;
	}

	// Casual 0.26: hammers first in an automated human city without a role, too
	if (kPlayer.isHuman() && AI_casualChooseHammerBase())
	{
		return;
	}

	CvArea* pArea = area();
	pWaterArea = waterArea();
	bool bMaybeWaterArea = false;

	if (pWaterArea != NULL)
	{
		bMaybeWaterArea = true;
		if (!GET_TEAM(getTeam()).AI_isWaterAreaRelevant(pWaterArea))
		{
			pWaterArea = NULL;
		}
	}

	if (!isNative())
	{
		if ((GC.getGame().getGameTurn() - getGameTurnAcquired()) > 5)	// TAC - AI Training - koma13
		{
			int iAreaCities = pArea->getCitiesPerPlayer(getOwnerINLINE());
			if (iAreaCities > 1)
			{
				if ((pArea->getNumAIUnits(getOwnerINLINE(), UNITAI_WAGON) + pArea->getNumTrainAIUnits(getOwnerINLINE(), UNITAI_WAGON)) < (iAreaCities / 2))
				{
					if (AI_chooseUnit(UNITAI_WAGON))
					{
						return;
					}
				}
			}

			// Erik: Only consider building a coastal transport if at least one other city is coastally reachable and the water area is valid
			if (pWaterArea != NULL && AI_hasCoastalRoute())
			{
				if ((GET_PLAYER(getOwnerINLINE()).AI_totalWaterAreaUnitAIs(pWaterArea, UNITAI_TRANSPORT_COAST)) < kPlayer.countNumCoastalCities() / 2)
				{
					if (AI_chooseUnit(UNITAI_TRANSPORT_COAST))
					{
						return;
					}
				}
			}
		}
	}

	if (AI_chooseBuilding(0, MAX_INT, 8))
	{
		return;
	}

	if (isNative())
	{
		if (AI_chooseUnit(UNITAI_DEFENSIVE, false))
		{
			return;
		}
	}

	if (AI_chooseUnit(NO_UNITAI, false))
	{
		return;
	}

	// TAC - AI Buildings - koma13 - START

	/*
	if (AI_chooseBuilding(BUILDINGFOCUS_BUILD_ANYTHING, MAX_INT, 8))
	{
		return;
	}
	*/

	if (isNative() || isBestPortCity())
	{
		if (AI_chooseBuilding(BUILDINGFOCUS_BUILD_ANYTHING, MAX_INT, 8))
		{
			return;
		}
	}

	// TAC - AI Buildings - koma13 - END

	if (AI_chooseUnit(NO_UNITAI, true))
	{
		return;
	}

	// TAC - AI produces FF Points - koma13 - START
	if (AI_chooseConvince())
	{
		return;
	}
	// TAC - AI produces FF Points - koma13 - END

	// TAC - AI Buildings - koma13 - START
	if (AI_chooseBuilding(BUILDINGFOCUS_MILITARY, MAX_INT, 8))
	{
		return;
	}
	// TAC - AI Buildings - koma13 - END

	//colonies should always be building something
	FAssertMsg(isNative(), "AI not building anything.");
}


UnitTypes CvCityAI::AI_bestUnit(bool bAsync, UnitAITypes* peBestUnitAI, bool bPickAny) const
{
	int aiUnitAIVal[NUM_UNITAI_TYPES] = {};
	UnitTypes eUnit = NO_UNIT;
	UnitTypes eBestUnit = NO_UNIT;

	int iBestValue = 0;

	if (peBestUnitAI != NULL)
	{
		*peBestUnitAI = NO_UNITAI;
	}

	for (UnitAITypes eUnitAI = FIRST_UNITAI; eUnitAI < NUM_UNITAI_TYPES; ++eUnitAI)
	{
		if (bAsync)
		{
			aiUnitAIVal[eUnitAI] += GC.getASyncRand().get(25, "AI Best UnitAI ASYNC");
		}
		else
		{
			//aiUnitAIVal[iI] += GC.getGameINLINE().getSorenRandNum(100, "AI Best UnitAI");
			//Erik: Less initial randomness for unit selection
			aiUnitAIVal[eUnitAI] += GC.getGameINLINE().getSorenRandNum(25, "AI Best UnitAI");
		}
	}

	for (UnitAITypes eUnitAI = FIRST_UNITAI; eUnitAI < NUM_UNITAI_TYPES; ++eUnitAI)
	{
		// Erik: Note that no leader is currently making use of this
		aiUnitAIVal[eUnitAI] *= branchless::max(0, (GC.getLeaderHeadInfo(getPersonalityType()).getUnitAIWeightModifier(eUnitAI) + 100));
		aiUnitAIVal[eUnitAI] /= 100;

		if (!bPickAny)
		{
			aiUnitAIVal[eUnitAI] *= GET_PLAYER(getOwnerINLINE()).AI_unitAIValueMultipler(eUnitAI);
			aiUnitAIVal[eUnitAI] /= 100;
		}
	}

	// TAC - AI Training - koma13 - START
	if (GET_PLAYER(getOwnerINLINE()).getParent() != NO_PLAYER)
	{
		for (UnitAITypes eUnitAI = FIRST_UNITAI; eUnitAI < NUM_UNITAI_TYPES; ++eUnitAI)
		{
			switch(eUnitAI)
			{
			case UNITAI_WAGON:
				{
					const int iAreaCities = area()->getCitiesPerPlayer(getOwnerINLINE());
					if ((iAreaCities <= 1) || ((area()->getNumAIUnits(getOwnerINLINE(), UNITAI_WAGON) + area()->getNumTrainAIUnits(getOwnerINLINE(), UNITAI_WAGON)) > (iAreaCities*(iAreaCities - 1)) / 2))
					{
						aiUnitAIVal[eUnitAI] = 0;
					}
					else
					{
						aiUnitAIVal[eUnitAI] = GET_PLAYER(getOwnerINLINE()).AI_unitAIValueMultipler(eUnitAI);
					}
				}
				break;

			case UNITAI_TRANSPORT_COAST:
				{
					CvArea* const pWaterArea = waterArea();

					int iValue = 0;

					if (pWaterArea != NULL && AI_hasCoastalRoute())
					{
						const int iAreaCities = area()->getCitiesPerPlayer(getOwnerINLINE());
						if (GET_PLAYER(getOwnerINLINE()).AI_totalWaterAreaUnitAIs(pWaterArea, UNITAI_TRANSPORT_COAST) <= iAreaCities / 2)
						{
							iValue = GET_PLAYER(getOwnerINLINE()).AI_unitAIValueMultipler(eUnitAI);
						}
					}
					aiUnitAIVal[eUnitAI] = iValue;
				}
				break;

			case UNITAI_DEFENSIVE:
				if (GET_PLAYER(getOwnerINLINE()).AI_totalDefendersNeeded(NULL, area(), true) <= 0)
				{
					aiUnitAIVal[eUnitAI] = 0;
				}
				break;

			case UNITAI_ASSAULT_SEA:
			case UNITAI_ESCORT_SEA:
				if (!GET_PLAYER(getOwnerINLINE()).AI_prepareAssaultSea())
				{
					aiUnitAIVal[eUnitAI] = 0;
				}
				break;

			case UNITAI_WORKER_SEA:
			case UNITAI_TRANSPORT_SEA:
			case UNITAI_PIRATE_SEA:
				if (GET_PLAYER(getOwnerINLINE()).AI_unitAIValueMultipler(eUnitAI) == 0)
				{
					aiUnitAIVal[eUnitAI] = 0;
				}
				break;

			default:
				break;
			}
		}
	}
	// TAC - AI Training - koma13 - END

	for (UnitAITypes eUnitAI = FIRST_UNITAI; eUnitAI < NUM_UNITAI_TYPES; ++eUnitAI)
	{
		if (aiUnitAIVal[eUnitAI] > iBestValue)
		{
			eUnit = AI_bestUnitAI(eUnitAI, bAsync);

			if (eUnit != NO_UNIT)
			{
				iBestValue = aiUnitAIVal[eUnitAI];
				eBestUnit = eUnit;
				if (peBestUnitAI != NULL)
				{
					*peBestUnitAI = eUnitAI;
				}
			}
		}
	}

	return eBestUnit;
}


UnitTypes CvCityAI::AI_bestUnitAI(UnitAITypes eUnitAI, bool bAsync) const
{
	UnitTypes eLoopUnit;
	UnitTypes eBestUnit;
	int iValue;
	int iBestValue;
	int iOriginalValue;
	int iBestOriginalValue;
	int iJ, iK;


	FAssertMsg(eUnitAI != NO_UNITAI, "UnitAI is not assigned a valid value");

	iBestOriginalValue = 0;

	for (UnitClassTypes eUnitClass = FIRST_UNITCLASS; eUnitClass < NUM_UNITCLASS_TYPES; ++eUnitClass)
	{
		eLoopUnit = GC.getCivilizationInfo(getCivilizationType()).getCivilizationUnits(eUnitClass);

		if (eLoopUnit != NO_UNIT)
		{
			if (!isHuman() || (GC.getUnitInfo(eLoopUnit).getDefaultUnitAIType() == eUnitAI))
			{
				if (canTrain(eLoopUnit))
				{
					iOriginalValue = GET_PLAYER(getOwnerINLINE()).AI_unitValue(eLoopUnit, eUnitAI, area());

					// Avoid picking the same unit that we recently stopped building due to missing
					// non-hammer yields
					if (getUnitProduction(eLoopUnit) >= getYieldProductionNeeded(eLoopUnit, YIELD_HAMMERS) &&
						!checkRequiredYields(ORDER_TRAIN, eLoopUnit, YIELD_HAMMERS))
						continue;

					if (iOriginalValue > iBestOriginalValue)
					{
						iBestOriginalValue = iOriginalValue;
					}
				}
			}
		}
	}

	iBestValue = 0;
	eBestUnit = NO_UNIT;

	for (UnitClassTypes eUnitClass = FIRST_UNITCLASS; eUnitClass < NUM_UNITCLASS_TYPES; ++eUnitClass)
	{
		eLoopUnit = GC.getCivilizationInfo(getCivilizationType()).getCivilizationUnits(eUnitClass);

		if (eLoopUnit != NO_UNIT)
		{
			if (!isHuman() || (GC.getUnitInfo(eLoopUnit).getDefaultUnitAIType() == eUnitAI))
			{
				if (canTrain(eLoopUnit))
				{
					iValue = GET_PLAYER(getOwnerINLINE()).AI_unitValue(eLoopUnit, eUnitAI, area());

					// Avoid picking the same unit that we recently stopped building due to missing
					// non-hammer yields
					if (getUnitProduction(eLoopUnit) >= getYieldProductionNeeded(eLoopUnit, YIELD_HAMMERS) &&
						!checkRequiredYields(ORDER_TRAIN, eLoopUnit, YIELD_HAMMERS))
						continue;

					if (iValue > ((iBestOriginalValue * 2) / 3))
					{
						iValue *= (getProductionExperience(eLoopUnit) + 10);
						iValue /= 10;

						//free promotions. slow?
						//only 1 promotion per source is counted (ie protective isn't counted twice)
						int iPromotionValue = 0;
						//buildings
						for (iJ = 0; iJ < GC.getNumPromotionInfos(); iJ++)
						{
							if (isFreePromotion((PromotionTypes)iJ) && !GC.getUnitInfo(eLoopUnit).getFreePromotions((PromotionTypes)iJ))
							{
								if ((GC.getUnitInfo(eLoopUnit).getUnitCombatType() != NO_UNITCOMBAT) && GC.getPromotionInfo((PromotionTypes)iJ).getUnitCombat(GC.getUnitInfo(eLoopUnit).getUnitCombatType()))
								{
									iPromotionValue += 15;
									break;
								}
							}
						}

						//special to the unit
						for (iJ = 0; iJ < GC.getNumPromotionInfos(); iJ++)
						{
							if (GC.getUnitInfo(eLoopUnit).getFreePromotions(iJ))
							{
								iPromotionValue += 15;
								break;
							}
						}

						//traits
						for (iJ = 0; iJ < GC.getNumTraitInfos(); iJ++)
						{
							if (hasTrait((TraitTypes)iJ))
							{
								for (iK = 0; iK < GC.getNumPromotionInfos(); iK++)
								{
									if (GC.getTraitInfo((TraitTypes)iJ).isFreePromotion(iK))
									{
										if ((GC.getUnitInfo(eLoopUnit).getUnitCombatType() != NO_UNITCOMBAT) && GC.getTraitInfo((TraitTypes)iJ).isFreePromotionUnitCombat(GC.getUnitInfo(eLoopUnit).getUnitCombatType()))
										{
											iPromotionValue += 15;
											break;
										}
									}
								}
							}
						}

						iValue *= (iPromotionValue + 100);
						iValue /= 100;

						if (bAsync)
						{
							iValue *= (GC.getASyncRand().get(50, "AI Best Unit ASYNC") + 100);
							iValue /= 100;
						}
						else
						{
							iValue *= (GC.getGameINLINE().getSorenRandNum(50, "AI Best Unit") + 100);
							iValue /= 100;
						}


						iValue *= (GET_PLAYER(getOwnerINLINE()).getNumCities() * 2);
						iValue /= (GET_PLAYER(getOwnerINLINE()).getUnitClassCountPlusMaking(eUnitClass) + GET_PLAYER(getOwnerINLINE()).getNumCities() + 1);

						FAssert((MAX_INT / 1000) > iValue);
						iValue *= 1000;

						iValue /= branchless::max(1, (4 + getProductionTurnsLeft(eLoopUnit, 0)));

						iValue = branchless::max(1, iValue);

						if (iValue > iBestValue)
						{
							iBestValue = iValue;
							eBestUnit = eLoopUnit;
						}
					}
				}
			}
		}
	}

	return eBestUnit;
}


BuildingTypes CvCityAI::AI_bestBuilding(int iFocusFlags, int iMaxTurns, bool bAsync) const
{
	return AI_bestBuildingThreshold(iFocusFlags, iMaxTurns, /*iMinThreshold*/ 0, bAsync);
}

/// <summary>Determine if there's a coastal route to another city. Both cities must be in different areas (cannot share continent/island)</summary>
// Casual: own search over the water plots instead of a path for a hypothetical unit. The latter created a hidden unit.
// The production popup calls this on one machine only, so that machine used up a unit and a group ID: out of sync.
// This only reads the game state.
bool CvCityAI::AI_hasCoastalRoute() const
{
	const CvArea* const pWaterArea = waterArea();
	const UnitTypes eShipUnit = GC.getCivilizationInfo(getCivilizationType()).getCivilizationUnits(UNITCLASS_SMALL_COASTAL_SHIP);
	if (pWaterArea == NULL || eShipUnit == NO_UNIT)
	{
		return false;
	}

	const CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());
	const CvMap& kMap = GC.getMap();

	std::set<int> targets;
	int iLoop;
	for (CvCity* pLoopCity = kOwner.firstCity(&iLoop); pLoopCity != NULL; pLoopCity = kOwner.nextCity(&iLoop))
	{
		if (pLoopCity != this && pLoopCity->waterArea() == pWaterArea)
		{
			targets.insert(kMap.plotNum(pLoopCity->getX_INLINE(), pLoopCity->getY_INLINE()));
		}
	}
	if (targets.empty())
	{
		return false;
	}

	const CvUnitInfo& kShip = GC.getUnitInfo(eShipUnit);
	const int iMaxSteps = AI_getTransportMaxTurns(UNITCLASS_SMALL_COASTAL_SHIP) * kShip.getMoves();

	std::set<int> visited;
	std::vector<const CvPlot*> current(1, plot());
	visited.insert(kMap.plotNum(getX_INLINE(), getY_INLINE()));

	for (int iStep = 0; iStep < iMaxSteps && !current.empty(); ++iStep)
	{
		std::vector<const CvPlot*> next;
		for (size_t i = 0; i < current.size(); ++i)
		{
			const CvPlot* const pFrom = current[i];
			for (int iDirection = 0; iDirection < NUM_DIRECTION_TYPES; ++iDirection)
			{
				const CvPlot* const pTo = plotDirection(pFrom->getX_INLINE(), pFrom->getY_INLINE(), (DirectionTypes)iDirection);
				if (pTo == NULL)
				{
					continue;
				}
				const int iPlot = kMap.plotNum(pTo->getX_INLINE(), pTo->getY_INLINE());
				if (visited.count(iPlot) != 0)
				{
					continue;
				}
				if (targets.count(iPlot) != 0)
				{
					return true;
				}
				if (!pTo->isWater() || !pTo->isRevealed(getTeam(), false) || pTo->getTurnDamage() > 0)
				{
					continue;
				}
				if (pTo->isOwned() && pTo->getTeam() != getTeam())
				{
					continue;
				}
				// ships can enter impassable terrain inside their own borders
				if (pTo->getTeam() != getTeam() && (kShip.getTerrainImpassable(pTo->getTerrainType())
					|| (pTo->getFeatureType() != NO_FEATURE && kShip.getFeatureImpassable(pTo->getFeatureType()))))
				{
					continue;
				}
				// ships cannot cross an isthmus
				if (pFrom->isWater()
					&& !kMap.plotINLINE(pFrom->getX_INLINE(), pTo->getY_INLINE())->isWater()
					&& !kMap.plotINLINE(pTo->getX_INLINE(), pFrom->getY_INLINE())->isWater())
				{
					continue;
				}
				visited.insert(iPlot);
				next.push_back(pTo);
			}
		}
		current.swap(next);
	}

	return false;
}


BuildingTypes CvCityAI::AI_bestBuildingThreshold(int iFocusFlags, int iMaxTurns, int iMinThreshold, bool bAsync) const
{
	const bool bAreaAlone = GET_PLAYER(getOwnerINLINE()).AI_isAreaAlone(area());

	const int iProductionRank = findYieldRateRank(YIELD_HAMMERS);

	int iBestValue = 0;
	BuildingTypes eBestBuilding = NO_BUILDING;

	for (BuildingClassTypes eBuildingClass = FIRST_BUILDINGCLASS; eBuildingClass < NUM_BUILDINGCLASS_TYPES; ++eBuildingClass)
	{
		const BuildingTypes eLoopBuilding = GC.getCivilizationInfo(getCivilizationType()).getCivilizationBuildings(eBuildingClass);

		if ((eLoopBuilding != NO_BUILDING) && (!isHasConceptualBuilding(eLoopBuilding)))
		{
			if (canConstruct(eLoopBuilding) && !(isHuman() && (AI_casualIsTooEarly(eLoopBuilding) || AI_casualIsIdleWorkshop(eLoopBuilding))))
			{
				int iValue = AI_buildingValue(eLoopBuilding, iFocusFlags);

				if (iValue > 0)
				{

					// Avoid picking the same building that we recently stopped building due to missing
					// non-hammer yields!
					if (getBuildingProduction(eLoopBuilding) >= getYieldProductionNeeded(eLoopBuilding, YIELD_HAMMERS) &&
					 	!checkRequiredYields(ORDER_CONSTRUCT, eLoopBuilding, YIELD_HAMMERS))
						continue;

					// Casual 0.21: the "recommended" entry of the production popup (the only caller with bAsync) never
					// names a building the colony cannot finish because tools or other goods are missing
					if (bAsync && !checkRequiredYields(ORDER_CONSTRUCT, eLoopBuilding, YIELD_HAMMERS))
						continue;

					if (bAsync)
					{
						iValue *= (GC.getASyncRand().get(10, "AI Best Building ASYNC") + 100);
						iValue /= 100;
					}
					else
					{
						iValue *= (GC.getGameINLINE().getSorenRandNum(10, "AI Best Building") + 100);
						iValue /= 100;
					}

					const int iBuildingProduction = getBuildingProduction(eLoopBuilding);
					const int iTurnsLeft = getProductionTurnsLeft(eLoopBuilding, 0);

					iValue += (iBuildingProduction + branchless::max(1, 10 - iTurnsLeft));


					bool bValid = ((iMaxTurns <= 0) ? true : false);
					if (!bValid)
					{

						bValid = (iTurnsLeft <= GC.getGameINLINE().AI_turnsPercent(iMaxTurns, GC.getGameSpeedInfo(GC.getGameINLINE().getGameSpeedType()).getConstructPercent()));
					}

					if (bValid)
					{
						//iValue = iValue / 2 + iValue / (1 + iTurnsLeft);

						//iValue = std::max(1, iValue);

						if (iValue > iBestValue)
						{
							iBestValue = iValue;
							eBestBuilding = eLoopBuilding;
						}
					}
				}
			}
		}
	}
	return eBestBuilding;
}

BuildingTypes CvCityAI::AI_bestBuildingIgnoreRequirements(int iFocusFlags, int iMaxTurns) const
{

	int iBestValue = 0;
	BuildingTypes eBestBuilding = NO_BUILDING;

	for (BuildingClassTypes eBuildingClass = FIRST_BUILDINGCLASS; eBuildingClass < NUM_BUILDINGCLASS_TYPES; ++eBuildingClass)
	{
		BuildingTypes eLoopBuilding = GC.getCivilizationInfo(getCivilizationType()).getCivilizationBuildings(eBuildingClass);

		if ((eLoopBuilding != NO_BUILDING) && (!isHasConceptualBuilding(eLoopBuilding)))
		{
			if (canConstruct(eLoopBuilding, true, true, true))
			{
				int iValue = AI_buildingValue(eLoopBuilding, iFocusFlags);

				if (getProductionBuilding() == eLoopBuilding)
				{
					iValue *= 125;
					iValue /= 100;
				}

				if (iValue > iBestValue)
				{
					iBestValue = iValue;
					eBestBuilding = eLoopBuilding;
				}
			}
		}
	}

	return eBestBuilding;
}

// TAC - AI Buildings - koma13 - START
bool CvCityAI::AI_isProductionBuilding(BuildingTypes eBuilding, bool bMajorCity) const
{
	CvBuildingInfo& kBuildingInfo = GC.getBuildingInfo(eBuilding);
	BuildingClassTypes eBuildingClass = (BuildingClassTypes)kBuildingInfo.getBuildingClassType();

	CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());

	int iBestValue = -1;
	BuildingTypes eBestExisting = NO_BUILDING;

	for (BuildingClassTypes eBuildingClass = FIRST_BUILDINGCLASS; eBuildingClass < NUM_BUILDINGCLASS_TYPES; ++eBuildingClass)
	{
		BuildingTypes eLoopBuilding = GC.getCivilizationInfo(GET_PLAYER(getOwnerINLINE()).getCivilizationType()).getCivilizationBuildings(eBuildingClass);
		if ((NO_BUILDING != eLoopBuilding) && (eLoopBuilding != eBuilding))
		{
			CvBuildingInfo& kLoopBuilding = GC.getBuildingInfo(eLoopBuilding);
			if (kLoopBuilding.getSpecialBuildingType() == kBuildingInfo.getSpecialBuildingType())
			{
				if (isHasConceptualBuilding(eLoopBuilding))
				{
					int iValue = kLoopBuilding.getSpecialBuildingPriority();
					if (iValue > iBestValue)
					{
						iBestValue = iValue;
						eBestExisting = eLoopBuilding;
					}
				}
			}
		}
	}

	YieldTypes eYieldProduced = NO_YIELD;
	YieldTypes eYieldConsumed = NO_YIELD;

	ProfessionTypes eProfessionConsumed = NO_PROFESSION;
	ProfessionTypes eProfessionProduced = NO_PROFESSION;

	for (ProfessionTypes eLoopProfessionProduced = FIRST_PROFESSION; eLoopProfessionProduced < NUM_PROFESSION_TYPES; ++eLoopProfessionProduced)
	{
		CvProfessionInfo& kProfession = GC.getProfessionInfo(eLoopProfessionProduced);

		if (GC.getCivilizationInfo(kOwner.getCivilizationType()).isValidProfession(eLoopProfessionProduced))
		{
			if (kProfession.getSpecialBuilding() == kBuildingInfo.getSpecialBuildingType())
			{
				// R&R, ray , MYCP partially based on code of Aymerick - START
				eYieldProduced = (YieldTypes)kProfession.getYieldsProduced(0);
				eYieldConsumed = (YieldTypes)kProfession.getYieldsConsumed(0);
				// R&R, ray , MYCP partially based on code of Aymerick - END

				eProfessionProduced = eLoopProfessionProduced;

				if (eYieldProduced != NO_YIELD && eYieldConsumed != NO_YIELD)
				{
					for (ProfessionTypes eLoopProfessionConsumed = FIRST_PROFESSION; eLoopProfessionConsumed < NUM_PROFESSION_TYPES; ++eLoopProfessionConsumed)
					{
						CvProfessionInfo& kProfessionConsumed = GC.getProfessionInfo(eLoopProfessionConsumed);

						if (GC.getCivilizationInfo(kOwner.getCivilizationType()).isValidProfession(eLoopProfessionConsumed))
						{
							// R&R, ray , MYCP partially based on code of Aymerick - START
							if ((YieldTypes)kProfessionConsumed.getYieldsProduced(0) == (YieldTypes)kProfession.getYieldsConsumed(0))
							// R&R, ray , MYCP partially based on code of Aymerick - END
							{
								eProfessionConsumed = eLoopProfessionConsumed;
								break;
							}
						}
					}
				}

				break;
			}
		}
	}

	if (eProfessionConsumed != NO_PROFESSION)
	{
		if ((eYieldConsumed != YIELD_TOOLS) && hasOtherProductionBuilding(eBuilding, 1))
		{
			return false;
		}

		int iLoop;
		for (CvCity* pLoopCity = kOwner.firstCity(&iLoop); pLoopCity != NULL; pLoopCity = kOwner.nextCity(&iLoop))
		{
			if (pLoopCity != this && !pLoopCity->isBestPortCity())
			{
				if(pLoopCity->isProductionBuilding())
				{
					CvBuildingInfo& kProductionBuilding = GC.getBuildingInfo(pLoopCity->getProductionBuilding());
					if (kProductionBuilding.getSpecialBuildingType() == kBuildingInfo.getSpecialBuildingType())
					{
						return false;
					}
				}

				for (BuildingClassTypes eBuildingClass = FIRST_BUILDINGCLASS; eBuildingClass < NUM_BUILDINGCLASS_TYPES; ++eBuildingClass)
				{
					BuildingTypes eLoopBuilding = GC.getCivilizationInfo(GET_PLAYER(getOwnerINLINE()).getCivilizationType()).getCivilizationBuildings(eBuildingClass);
					if (NO_BUILDING != eLoopBuilding)
					{
						CvBuildingInfo& kLoopBuilding = GC.getBuildingInfo(eLoopBuilding);
						if (kLoopBuilding.getSpecialBuildingType() == kBuildingInfo.getSpecialBuildingType())
						{
							if (pLoopCity->isHasConceptualBuilding(eLoopBuilding))
							{
								return false;
							}
						}
					}
				}
			}
		}

		int iAdvantage = 0;
		int iBestYield = 0;
		int iWorstYield = MAX_INT;

		for (CvCity* pLoopCity = kOwner.firstCity(&iLoop); pLoopCity != NULL; pLoopCity = kOwner.nextCity(&iLoop))
		{
			if (pLoopCity != NULL && !pLoopCity->isBestPortCity())
			{
				if ((eYieldConsumed == YIELD_TOOLS) || !pLoopCity->hasOtherProductionBuilding(eBuilding, 1))
				{
					int iOutput = pLoopCity->getPotentialProductionOutput(eProfessionConsumed);
					if (iOutput > 0)
					{
						iBestYield = branchless::max(iBestYield, iOutput);
						iWorstYield = branchless::min(iWorstYield, iOutput);
					}
				}
			}
		}

		if (iBestYield > 0)
		{
			iAdvantage = (100 * getPotentialProductionOutput(eProfessionConsumed)) / iBestYield;

			if ((eYieldConsumed != YIELD_TOOLS) && (iBestYield == iWorstYield))
			{
				iAdvantage *= 99;
				iAdvantage /= 100;
			}
		}

		if (eBestExisting == NO_BUILDING)
		{
			if (iAdvantage >= 100 || eYieldConsumed == NO_YIELD)
			{
				return true;
			}
		}
		else
		{
			if ((iAdvantage >= 100) || professionCount(eProfessionProduced) > 0)
			{
				return true;
			}
		}
	}

	return false;
}
// TAC - AI Buildings - koma13 - END

int CvCityAI::AI_buildingValue(BuildingTypes eBuilding, int iFocusFlags) const
{
	//
	bool bIsStarted = getBuildingProduction(eBuilding) > 0;

	CvBuildingInfo& kBuildingInfo = GC.getBuildingInfo(eBuilding);
	BuildingClassTypes eBuildingClass = (BuildingClassTypes)kBuildingInfo.getBuildingClassType();
	CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());

	bool bIsMilitary = false;

	int iValue = 0;

	// Custom_House_Mod Start
	bool bIsBestPortCity = isBestPortCity();
	// Custom_House_Mod End
	// TAC - AI Buildings - koma13 - START
	//bIsMajorCity = AI_isMajorCity()
	bool bIsMajorCity = AI_isMajorCity() || bIsBestPortCity;
	bool bProductionBuilding = AI_isProductionBuilding(eBuilding, bIsMajorCity);
	int iCount = kOwner.getBuildingClassCountPlusMaking(eBuildingClass);
	// TAC - AI Buildings - koma13 - END

	if (kBuildingInfo.getYieldStorage() != 0)
	{
		int iCityCapacity = getMaxYieldCapacity();

		if (isHasBuilding(eBuilding))
		{
			iCityCapacity += kBuildingInfo.getYieldStorage() * GC.getGameSpeedInfo(GC.getGameINLINE().getGameSpeedType()).getStoragePercent() / 100;
		}

		int iTotalExcess = 0;
		int iHighestPercentFull = 0;

		const int iCoef = 100;
		int iExcess = (iCityCapacity - getTotalYieldStored()) * iCoef;
		if (iExcess < 1)
		{
			iExcess = iCoef / 2;
		}
		iTotalExcess = (iCityCapacity * iCoef) / iExcess;
		iHighestPercentFull = branchless::max(iHighestPercentFull, 100 * getTotalYieldStored() / iCityCapacity);
		int iTempValue = kBuildingInfo.getYieldStorage();

		iValue += iTempValue / 3;
		iValue += iHighestPercentFull;
		iValue += 10 * iTotalExcess;
		// Custom_House_Mod Start
		if (bIsBestPortCity)
		{
			iValue *= 2;
		}
		// Custom_House_Mod END
		bIsMilitary = true;
	}

	if (kBuildingInfo.getDefenseModifier() != 0)
	{
		bool bAtWar = GET_TEAM(getTeam()).getAnyWarPlanCount();
		int iCityDefense = getDefenseModifier();
		int iDefense = kBuildingInfo.getDefenseModifier();

		iValue += ((iDefense - iCityDefense) * getPopulation()) / (iCityDefense + 1);
		if (bAtWar)
		{
			if (iCityDefense <= 60)
			{
				iValue += 100;
			}
		}
		bIsMilitary = true;
	}

	if (kBuildingInfo.isWorksWater())
	{
		if (!isWorksWater())
		{
			for (int iI = 0; iI < NUM_CITY_PLOTS; iI++)
			{
				CvPlot* pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), iI);
				if (pLoopPlot != NULL)
				{
					if (pLoopPlot->isWater())
					{
						iValue += 8 * branchless::max(0, pLoopPlot->getYield(YIELD_FOOD) - GLOBAL_DEFINE_FOOD_CONSUMPTION_PER_POPULATION);
					}
				}
			}
		}
	}

	bool bIsGoodProfession = false;
	bool bIsBadProfession = false;
	// TAC - AI Buildings - koma13 - START
	bool bSpecialBuildingLimit = false;

	YieldTypes eYieldConsumed = NO_YIELD;
	YieldTypes eYieldProduced = NO_YIELD;
	// TAC - AI Buildings - koma13 - END

	for (int iI = 0; iI < GC.getNumProfessionInfos(); iI++)
	{
		ProfessionTypes eLoopProfession = (ProfessionTypes)iI;
		if (GC.getCivilizationInfo(getCivilizationType()).isValidProfession(eLoopProfession))
		{
			CvProfessionInfo& kLoopProfession = GC.getProfessionInfo(eLoopProfession);

			if (kLoopProfession.getSpecialBuilding() == kBuildingInfo.getSpecialBuildingType())
			{
				// TAC - AI Buildings - koma13 - START
				// R&R, ray , MYCP partially based on code of Aymerick - START
				eYieldConsumed = (YieldTypes)kLoopProfession.getYieldsConsumed(0);
				eYieldProduced = (YieldTypes) kLoopProfession.getYieldsProduced(0);
				// R&R, ray , MYCP partially based on code of Aymerick - END

				if (eYieldProduced == YIELD_CROSSES || eYieldProduced == YIELD_EDUCATION)
				{
					int iSpecialBuilding = kBuildingInfo.getSpecialBuildingType();
					CvCity * pCity = kOwner.getCity(getID());
					// R&R adjustment for Crosses Buildings - START
					// bSpecialBuildingLimit = (!pCity->isHasSpecialBuilding(iSpecialBuilding) && (kOwner.getSpecialBuildingCount(iSpecialBuilding, true) >= 2));
					int iTargetAmountOfSpecialbuilding = 2; // So this will be used for education and for crosses if only a few cities exist
					if (eYieldProduced == YIELD_CROSSES)
					{
						if (kOwner.getNumCities() >4)
						{
							iTargetAmountOfSpecialbuilding = kOwner.getNumCities() / 2; // so only every second city will build church
						}
					}
					bSpecialBuildingLimit = (!pCity->isHasSpecialBuilding(iSpecialBuilding) && (kOwner.getSpecialBuildingCount(iSpecialBuilding, true) >= iTargetAmountOfSpecialbuilding));
					// R&R adjustment for Crosses Buildings - END

				}

				//if ((eYieldProduced != NO_YIELD) && !kOwner.AI_isYieldFinalProduct(eYieldProduced) && (eYieldProduced != YIELD_HAMMERS) || bIsMajorCity)
				if (((eYieldConsumed == NO_YIELD) && !bSpecialBuildingLimit) || bProductionBuilding || bIsBestPortCity)
				// TAC - AI Buildings - koma13 - END
				{
					int iHighestOutput = kOwner.AI_highestProfessionOutput(eLoopProfession, this);
					int iOutput = kBuildingInfo.getProfessionOutput();

					int iModifiedOutput = iOutput;
					if(eYieldProduced != NO_YIELD)
					{
						iModifiedOutput *= 100 + kBuildingInfo.getYieldModifier(eYieldProduced);
						iModifiedOutput /= 100;
					}

					if (iModifiedOutput > iHighestOutput)
					{
						if (iOutput != 0)
						{
							int iRawYieldProduced = getRawYieldProduced(eYieldProduced);
							if (iOutput > 0)
							{
								int iTempValue = AI_estimateYieldValue(eYieldProduced, iModifiedOutput);
								if (iRawYieldProduced > 0)
								{
									iTempValue *= 150 + 10 * iRawYieldProduced;
									iTempValue /= 100;
								}
								if (bIsStarted || getPopulation() >= 5)
								{
									if ((eYieldProduced == YIELD_HAMMERS) && !kOwner.AI_isStrategy(STRATEGY_CASH_FOCUS))
									{
										// R&R, ray, AI builds stronger - START
										if(isNative())
										{
											iTempValue *= 100 + 20 * (getPopulation() - 4); // old code
										}
										else
										{
											iTempValue *= 100 + 20 * getPopulation();
										}
										// R&R, ray, AI builds stronger - END
										iTempValue /= 100;
									}
								}

								if (eYieldConsumed != NO_YIELD)
								{
									int iAvailable = getRawYieldProduced(eYieldConsumed) + branchless::max(0, AI_getTradeBalance(eYieldConsumed));

									if (iAvailable < iOutput)
									{
										int iMax = branchless::max(1, GC.getGameINLINE().getCargoYieldCapacity());

										int iPercent = 100 * getYieldStored(eYieldConsumed) / iMax;
										iPercent = branchless::max(iPercent, 100 * kOwner.AI_getBestPlotYield(eYieldConsumed) / iOutput);

										if (iPercent > 100)
										{
											iPercent = 100 + (iPercent - 100) / 2;
										}

										iTempValue *= iPercent;
										iTempValue /= 100;
									}
								}
								if ((eYieldProduced == YIELD_HORSES))
								{
									if (kOwner.isNative())
									{
										iTempValue *= 10;
									}
									else
									{
										iTempValue /= 10;
									}
								}

								if (iHighestOutput == 0)
								{
									int iMultiplier = 150;
									for (int i = 0; i < getPopulation(); ++i)
									{
										CvUnit* pLoopUnit = getPopulationUnitByIndex(i);
										if (pLoopUnit->AI_getIdealProfession() == eLoopProfession)
										{
											iMultiplier += 100;
										}
									}
									iTempValue *= iMultiplier;
									iTempValue /= 100;
								}

								if (eYieldProduced == YIELD_HORSES || eYieldProduced == YIELD_MUSKETS || eYieldProduced == YIELD_CANNONS || eYieldProduced == YIELD_BLACK_POWDER || eYieldProduced == YIELD_TOOLS || eYieldProduced == YIELD_FOOD)
								{
									bIsMilitary = true;
								}
								iValue += iTempValue;
								bIsGoodProfession = true;
							}
						}
					}
					else
					{
						bIsBadProfession = true;
					}
				}
			}
		}
	}

	if (bIsGoodProfession)
	{
		if (getPopulation() < 3)
		{
			iValue *= 1 + getPopulation();
			iValue /= 4;
		}
	}

	// TAC - AI Buildings - koma13 - START
	//if (!bIsBadProfession)
	if (!bIsBadProfession && !bSpecialBuildingLimit)
	// TAC - AI Buildings - koma13 - END
	{
		//XXX - underlying gameplay may be changed...
		for (int i = 0; i < NUM_YIELD_TYPES; ++i)
		{
			YieldTypes eLoopYield = (YieldTypes)i;

			int iAdded = 0;

			// TAC - AI Buildings - koma13 - START
			//iAdded += kBuildingInfo.getYieldChange(eLoopYield);
			//iAdded += getBuildingYieldChange((BuildingClassTypes)kBuildingInfo.getBuildingClassType(), eLoopYield);
			//iAdded += kOwner.getBuildingYieldChange((BuildingClassTypes)kBuildingInfo.getBuildingClassType(), eLoopYield);

			if (!GC.getYieldInfo(eLoopYield).isCargo())
			{
				iAdded += kBuildingInfo.getYieldChange(eLoopYield);
				iAdded += getBuildingYieldChange((BuildingClassTypes)kBuildingInfo.getBuildingClassType(), eLoopYield);
				iAdded += kOwner.getBuildingYieldChange((BuildingClassTypes)kBuildingInfo.getBuildingClassType(), eLoopYield);
			}
			// TAC - AI Buildings - koma13 - END

			if (kBuildingInfo.getYieldModifier(eLoopYield) > 0)
			{
				int iRaw = getRawYieldProduced(eLoopYield);
				// Commented out the below since bells are too valuable in general to depend on such strict conditions
				//if ((eLoopYield == YIELD_BELLS) && kOwner.AI_isStrategy(STRATEGY_FAST_BELLS) && (kOwner.AI_findBestCity() == this))
				if (eLoopYield == YIELD_BELLS)
				{
					// Slight hack to value the SPECIALBUILDING_PRINT class more highly
					iRaw *= getPopulation();
				}
				iAdded += ((2 * iRaw * kBuildingInfo.getYieldModifier(eLoopYield)) / 100);
			}

			if (iAdded != 0)
			{
				if (eLoopYield == YIELD_HORSES || eLoopYield == YIELD_MUSKETS || eLoopYield == YIELD_CANNONS || eLoopYield == YIELD_BLACK_POWDER || eLoopYield == YIELD_TOOLS || eLoopYield == YIELD_FOOD)
				{
					bIsMilitary = true;
				}
				iValue += AI_estimateYieldValue(eLoopYield, iAdded);
			}

			if (kBuildingInfo.getSeaPlotYieldChange(i) != 0)
			{
				// Determine the net change that would be added by the building
				// We have to avoid double-counting yield changes that do not stack\accumulate
				const int iYieldChange = kBuildingInfo.getSeaPlotYieldChange(i) - getSeaPlotYield((YieldTypes)i);

				if (iYieldChange != 0)
				{
				int iTempValue = 0;

				int iFood = 0;
				int iNumLandPlots = 0;

				for (int iI = 0; iI < NUM_CITY_PLOTS; iI++)
				{
					CvPlot* pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), iI);
					if ((pLoopPlot != NULL) && (pLoopPlot->getWorkingCity() == this))
					{
						if (pLoopPlot->isWater())
						{
							iTempValue += iYieldChange;
							if (pLoopPlot->isBeingWorked())
							{
								iTempValue += iYieldChange;
							}
							if (pLoopPlot->getBonusType() != NO_BONUS)
							{
								iTempValue += iYieldChange * 3;
							}
						}
						else if (iI != CITY_HOME_PLOT)
						{
							iFood += pLoopPlot->getYield(YIELD_FOOD);
							iNumLandPlots++;
						}
					}
				}

				iTempValue = AI_estimateYieldValue(eLoopYield, iTempValue);

				if (eLoopYield == YIELD_FOOD && iTempValue > 0 && iNumLandPlots > 0)
				{
					if (iFood / iNumLandPlots < 2)
					{
						iTempValue += 10;
						iTempValue += iNumLandPlots * 4 - iFood * 2;
					}
				}

				iValue += iTempValue;
				bIsMilitary = true;
			}
			}

			// R&R, ray, Landplot Yields - START
			if (kBuildingInfo.getLandPlotYieldChange(i) != 0)
			{
				// Determine the net change that would be added by the building
				// We have to avoid double-counting yield changes that do not stack\accumulate
				const int iYieldChange = kBuildingInfo.getLandPlotYieldChange(i) - getLandPlotYield((YieldTypes)i);

				if (iYieldChange != 0)
				{
				int iYieldChange = kBuildingInfo.getLandPlotYieldChange(i);
				int iTempValue = 0;

				int iFood = 0;
				int iNumLandPlots = 0;

				for (int iI = 0; iI < NUM_CITY_PLOTS; iI++)
				{
					CvPlot* pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), iI);
					if ((pLoopPlot != NULL) && (pLoopPlot->getWorkingCity() == this))
					{
						if (!pLoopPlot->isWater()) // here we check for Land
						{
							iTempValue += iYieldChange;
							if (pLoopPlot->isBeingWorked())
							{
								iTempValue += iYieldChange;
							}
							if (pLoopPlot->getBonusType() != NO_BONUS)
							{
								iTempValue += iYieldChange * 3;
							}
						}
					}
				}

				iTempValue = AI_estimateYieldValue(eLoopYield, iTempValue);

				if (eLoopYield == YIELD_FOOD && iTempValue > 0 && iNumLandPlots > 0)
				{
					if (iFood / iNumLandPlots < 2)
					{
						iTempValue += 10;
						iTempValue += iNumLandPlots * 4 - iFood * 2;
					}
				}

				iValue += iTempValue;
				bIsMilitary = true;
			}
			// R&R, ray, Landplot Yields - END
		}
	}
	}

	// Just because we're a major cities does not mean that we should value the unlocking of units which
	// we are unlikely to ever build anyway
	if (/*(bIsMajorCity) || */(iFocusFlags & BUILDINGFOCUS_MILITARY))	// TAC - AI Buildings - koma13
	{
		int iUnitsTrainedCount = 0;

		for (int i = 0; i < GC.getNumUnitInfos(); ++i)
		{
			if (GC.getUnitInfo((UnitTypes)i).getPrereqBuilding() == kBuildingInfo.getBuildingClassType())
			{
				iUnitsTrainedCount++;
			}
		}

		// TODO: Differentiate between domain, transport units getCargoSpace() > 0 and actual military units

		if (iUnitsTrainedCount > 0)
		{
			int iBuildingCount = kOwner.getBuildingClassCountPlusMaking(eBuildingClass);

			// TAC - AI Buildings - koma13 - START
			//int iTargetBuildingCount = 1 + kOwner.getNumCities() / 10;
			int iTargetBuildingCount = 1 + kOwner.getNumCities() / 5;

			//if (iBuildingCount < iTargetBuildingCount)
			if ((iBuildingCount < iTargetBuildingCount) || (kOwner.getGold() > 25000) || (iFocusFlags & BUILDINGFOCUS_MILITARY))
			{
				//iValue += 5 * calculateNetYield(YIELD_HAMMERS);
				iValue += branchless::max(10, 5 * calculateNetYield(YIELD_HAMMERS));
			}
			// TAC - AI Buildings - koma13 - END
			bIsMilitary = true;
		}
	}

	// TAC - AI Buildings - koma13 - START
	//if (bIsMajorCity && !(iFocusFlags & BUILDINGFOCUS_NO_RECURSION))
	if (!(iFocusFlags & BUILDINGFOCUS_NO_RECURSION))
	// TAC - AI Buildings - koma13 - END
	{
		// WTP, ray, refactored according to advice of Nightinggale
		for (BuildingTypes eLoopBuilding = FIRST_BUILDING; eLoopBuilding < NUM_BUILDING_TYPES; ++eLoopBuilding)
		{
			if (!isHasBuilding(eLoopBuilding))
			{
				CvBuildingInfo& kLoopBuilding = GC.getBuildingInfo(eLoopBuilding);
				if (kLoopBuilding.isBuildingClassNeededInCity(kBuildingInfo.getBuildingClassType()))
				{
					// TAC - AI Buildings - koma13 - START
					//bool bOthersNeeded = false;
					bool bOthersNeeded = ((kLoopBuilding.getAIWeight() > 0) || AI_isProductionBuilding(eLoopBuilding, bIsMajorCity));
					if (!bOthersNeeded && bIsMajorCity)
					{
						// WTP, ray, refactored according to advice of Nightinggale
						for (BuildingTypes eLoopBuilding2 = FIRST_BUILDING; eLoopBuilding2 < NUM_BUILDING_TYPES; eLoopBuilding2++)
						{
							if ((eLoopBuilding2 != eBuilding) && isHasBuilding(eLoopBuilding2))
							{
								if (kLoopBuilding.isBuildingClassNeededInCity(GC.getBuildingInfo(eLoopBuilding2).getBuildingClassType()))
								{
									bOthersNeeded = true;
									break;
								}
							}
						}
					}
					// TAC - AI Buildings - koma13 - END
					if (bOthersNeeded)
					{
						iValue += AI_buildingValue(eLoopBuilding, iFocusFlags | BUILDINGFOCUS_NO_RECURSION) / 3;
					}
				}
			}
		}
	}

	if ((kBuildingInfo.getSpecialBuildingType() != NO_SPECIALBUILDING) && kBuildingInfo.getYieldStorage() == 0)
	{
		if (!isHasConceptualBuilding(eBuilding))//Prevents recursion.
		{
			int iBestValue = -1;
			BuildingTypes eBestExisting = NO_BUILDING;
			for (BuildingClassTypes eBuildingClass = FIRST_BUILDINGCLASS; eBuildingClass < NUM_BUILDINGCLASS_TYPES; ++eBuildingClass)
			{
				BuildingTypes eLoopBuilding = GC.getCivilizationInfo(GET_PLAYER(getOwnerINLINE()).getCivilizationType()).getCivilizationBuildings(eBuildingClass);
				if ((NO_BUILDING != eLoopBuilding) && (eLoopBuilding != eBuilding))
				{
					CvBuildingInfo& kLoopBuilding = GC.getBuildingInfo(eLoopBuilding);
					if (kLoopBuilding.getSpecialBuildingType() == kBuildingInfo.getSpecialBuildingType())
					{
						if (isHasConceptualBuilding(eLoopBuilding))
						{
							int iValue = kLoopBuilding.getSpecialBuildingPriority();
							if (iValue > iBestValue)
							{
								iBestValue = iValue;
								eBestExisting = eLoopBuilding;
							}
						}
					}
				}
			}
			if (eBestExisting != NO_BUILDING)
			{
				iValue -= AI_buildingValue(eBestExisting, iFocusFlags);
			}
		}
	}

	//increase building value if only needs hammers
	if (!isHasConceptualBuilding(eBuilding) && (iFocusFlags & BUILDINGFOCUS_BUILD_ANYTHING))
	{
		iValue += 10;

		bool bNonHammerCost = false;
		for (int i = 0; i < NUM_YIELD_TYPES; ++i)
		{
			if ((kBuildingInfo.getYieldCost(i) > 0) && (i != YIELD_HAMMERS))
			{
				bNonHammerCost = true;
				break;
			}
		}

		if (!bNonHammerCost)
		{
			iValue += 10;
		}
	}

	// TAC - AI Buildings - koma13 - START
	if (!isHasConceptualBuilding(eBuilding))
	{
		iValue += kBuildingInfo.getAIWeight();

		if (bProductionBuilding)
		{
			iValue += 100 + 10 * getRawYieldProduced(eYieldConsumed);

			// WTP, ray, also check for available AI experts for Building Construction - START
			// first we get the Array containing UnitClasses and Weight
			const InfoArray<UnitClassTypes, int>& AI_ExpertWeightInfoArray = kBuildingInfo.AI_getUnitClassWeight();
			// now we loop
			for (int iI = 0; iI < AI_ExpertWeightInfoArray.getLength(); ++iI)
			{
				//first we get the XML info about Experts we check for from BuildingInfos
				UnitClassTypes UnitClassExpertToCheckForWeightIncrease = AI_ExpertWeightInfoArray.getUnitClass(iI);
				int iWeightIncreaseIfExpertFound = AI_ExpertWeightInfoArray.getInt(iI);

				// in case somebody configured 0 as weight increase in XML we will not loop the Population
				if (iWeightIncreaseIfExpertFound == 0) continue;

				// now we need to figure out if the City has the UnitClass
				for (int i = 0; i < getPopulation(); ++i)
				{
					CvUnit* pUnit = getPopulationUnitByIndex(i);
					if (pUnit->getUnitClassType() == UnitClassExpertToCheckForWeightIncrease)
					{
						// we add the XML ExpertIncrease value on top of the alredy calculated Building value
						iValue += iWeightIncreaseIfExpertFound;
					}
				}
			}
			// WTP, ray, also check for available AI experts for Building Construction - END
		}
	}

	//return iValue;
	return branchless::max(0, iValue);
	// TAC - AI Buildings - koma13 - END
}

int CvCityAI::AI_neededSeaWorkers() const
{
	CvArea* pWaterArea;
	int iNeededSeaWorkers = 0;

	pWaterArea = waterArea();

	if (pWaterArea == NULL)
	{
		return 0;
	}

	bool bNeedRoute = false;

	if (bNeedRoute)
	{
		iNeededSeaWorkers++;
	}

	return iNeededSeaWorkers;
}


bool CvCityAI::AI_isDefended(int iExtra) const
{
	PROFILE_FUNC();

	return ((AI_numDefenders(true, !isNative()) + iExtra) >= AI_neededDefenders()); // XXX check for other team's units?
}


int CvCityAI::AI_neededDefenders() const
{
	PROFILE_FUNC();
	int iDefenders = 0;
	AreaAITypes eAreaAI = area()->getAreaAIType(getTeam());

	if (isNative())
	{
		int iNeeded = 2 + (getPopulation() + 1) / 2;

		if (eAreaAI == AREAAI_OFFENSIVE)
		{
			iNeeded--;
		}
		else if (eAreaAI == AREAAI_DEFENSIVE)
		{
			iNeeded++;
		}
		return iNeeded;
	}

	if (GET_PLAYER(getOwnerINLINE()).AI_isKing())
	{
		return 2 + getHighestPopulation() / 2;
	}

	// R&R, ray, AI improvements
	// Colonial AI should use its colonist for enconomy during first period

	if (GC.getGame().getRemainingForcedPeaceTurns() > 0)
	{
		return 0;
	}

	iDefenders = 2;

	// TAC - AI City Defense - koma13 - START
	/*
	if (GET_PLAYER(getOwnerINLINE()).AI_isStrategy(STRATEGY_REVOLUTION_PREPARING))
	{
		if (plot()->getNearestEurope() != NO_EUROPE)
		{
			iDefenders += 2;
			if (GET_PLAYER(getOwnerINLINE()).AI_isStrategy(STRATEGY_REVOLUTION_DECLARING))
			{
				iDefenders += 3;
			}
		}
	}

	iDefenders += getPopulation() / 2;
	*/

	if (GET_PLAYER(getOwnerINLINE()).AI_isStrategy(STRATEGY_REVOLUTION_PREPARING))
	{
		if (plot()->getNearestEurope() != NO_EUROPE)
		{
			iDefenders += 1;
			if (GET_PLAYER(getOwnerINLINE()).AI_isStrategy(STRATEGY_REVOLUTION_DECLARING))
			{
				iDefenders += 2;
			}
		}
	}

	if (isBestPortCity())
	{
		iDefenders++;
	}

	if (getPopulation() > 9)
	{
		iDefenders++;
	}
	// TAC - AI City Defense - koma13 - END

	// R&R, improvements for AI defense
	if (GET_PLAYER(getOwnerINLINE()).AI_getPlotDanger(plot(), 2, false) > 0)
	{
		iDefenders++;
	}
	return iDefenders;
}

int CvCityAI::AI_numDefenders(bool bDefenseOnly, bool bIncludePotential) const
{
	int iNum = plot()->plotCount(PUF_canDefendGroupHead, -1, -1, getOwnerINLINE(), NO_TEAM, bDefenseOnly ? PUF_isCityAIType : NULL);
	if (bIncludePotential)
	{
		iNum += AI_numPotentialDefenders();
	}
	return iNum;
}

int CvCityAI::AI_numPotentialDefenders() const
{
	CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());
	int iMaxEquipable = 0;
	for (int i = 0; i < GC.getNumProfessionInfos(); ++i)
	{
		ProfessionTypes eLoopProfession = (ProfessionTypes)i;
		CvProfessionInfo& kProfession = GC.getProfessionInfo(eLoopProfession);

		if (GC.getCivilizationInfo(kOwner.getCivilizationType()).isValidProfession(eLoopProfession))	// TAC - AI City Defense - koma13
		{
			if (kOwner.AI_professionValue(eLoopProfession, UNITAI_DEFENSIVE) > 0)
			{
				// TAC - AI City Defense - koma13 - START
				//int iEquipable = getPopulation();
				int iEquipable = branchless::max(0, getPopulation() - 1);
				// TAC - AI City Defense - koma13 - END
				if (kOwner.hasContentsYieldEquipmentAmount(eLoopProfession)) // cache CvPlayer::getYieldEquipmentAmount - Nightinggale
				{
					for (int iYield = 0; iYield < NUM_YIELD_TYPES; ++iYield)
					{
						int iAmount = kOwner.getYieldEquipmentAmount(eLoopProfession, (YieldTypes)iYield);

						if (iAmount > 0)
						{
							// TAC - AI Buildings - koma13 - START
							//iEquipable = std::min(iEquipable, getYieldStored((YieldTypes)iYield) / iAmount);
							int iYieldsAvailabe = branchless::min(getYieldStored((YieldTypes)iYield), getMaxYieldCapacity() * 60 / 100);
							iEquipable = branchless::min(iEquipable, iYieldsAvailabe / iAmount);
							// TAC - AI Buildings - koma13 - END
						}
					}
				}

				iMaxEquipable = branchless::max(iEquipable, iMaxEquipable);
			}
		}
	}

	return iMaxEquipable;
}

int CvCityAI::AI_minDefenders() const
{
	int iDefenders = 1;

	int iEra = GET_PLAYER(getOwnerINLINE()).getCurrentEra();
	if (iEra > 0)
	{
		iDefenders++;
	}
	if (((iEra - GC.getGame().getStartEra() / 2) >= GC.getNumEraInfos() / 2) && isCoastal(GC.getMIN_WATER_SIZE_FOR_OCEAN()))
	{
		iDefenders++;
	}

	return iDefenders;
}

int CvCityAI::AI_neededFloatingDefenders()
{
	if (m_iNeededFloatingDefendersCacheTurn != GC.getGame().getGameTurn())
	{
		AI_updateNeededFloatingDefenders();
	}
	return m_iNeededFloatingDefenders;
}

void CvCityAI::AI_updateNeededFloatingDefenders()
{
	int iFloatingDefenders = GET_PLAYER(getOwnerINLINE()).AI_getTotalFloatingDefendersNeeded(area());

	int iTotalThreat = branchless::max(1, GET_PLAYER(getOwnerINLINE()).AI_getTotalAreaCityThreat(area()));

	iFloatingDefenders -= area()->getCitiesPerPlayer(getOwnerINLINE());

	iFloatingDefenders *= AI_cityThreat();
	iFloatingDefenders += (iTotalThreat / 2);
	iFloatingDefenders /= iTotalThreat;

	m_iNeededFloatingDefenders = iFloatingDefenders;
	m_iNeededFloatingDefendersCacheTurn = GC.getGame().getGameTurn();
}

bool CvCityAI::AI_isDanger() const
{
	return GET_PLAYER(getOwnerINLINE()).AI_getPlotDanger(plot(), 2, false);
}


int CvCityAI::AI_getEmphasizeAvoidGrowthCount() const
{
	return m_iEmphasizeAvoidGrowthCount;
}


bool CvCityAI::AI_isEmphasizeAvoidGrowth() const
{
	return (AI_getEmphasizeAvoidGrowthCount() > 0);
}


bool CvCityAI::AI_isAssignWorkDirty() const
{
	return m_bAssignWorkDirty;
}


void CvCityAI::AI_setAssignWorkDirty(bool bNewValue)
{
	m_bAssignWorkDirty = bNewValue;
}


bool CvCityAI::AI_isChooseProductionDirty() const
{
	return m_bChooseProductionDirty;
}


void CvCityAI::AI_setChooseProductionDirty(bool bNewValue)
{
	m_bChooseProductionDirty = bNewValue;
}


CvCity* CvCityAI::AI_getRouteToCity() const
{
	return getCity(m_routeToCity);
}


void CvCityAI::AI_updateRouteToCity()
{
	CvCity* pLoopCity;
	CvCity* pBestCity;
	int iValue;
	int iBestValue;
	int iLoop;
	int iI;

	gDLL->getFAStarIFace()->ForceReset(&GC.getRouteFinder());

	iBestValue = MAX_INT;
	pBestCity = NULL;

	for (iI = 0; iI < MAX_PLAYERS; iI++)
	{
		if (GET_PLAYER((PlayerTypes)iI).getTeam() == getTeam())
		{
			for (pLoopCity = GET_PLAYER((PlayerTypes)iI).firstCity(&iLoop); pLoopCity != NULL; pLoopCity = GET_PLAYER((PlayerTypes)iI).nextCity(&iLoop))
			{
				if (pLoopCity != this)
				{
					if (pLoopCity->area() == area())
					{
						if (!(gDLL->getFAStarIFace()->GeneratePath(&GC.getRouteFinder(), getX_INLINE(), getY_INLINE(), pLoopCity->getX_INLINE(), pLoopCity->getY_INLINE(), false, getOwnerINLINE(), true)))
						{
							iValue = plotDistance(getX_INLINE(), getY_INLINE(), pLoopCity->getX_INLINE(), pLoopCity->getY_INLINE());

							// Casual: human owners connect a colony to the capital first (Entwurf 6.5 point 6)
							if (isHuman() && pLoopCity == GET_PLAYER(getOwnerINLINE()).getPrimaryCity())
							{
								iValue = 0;
							}

							if (iValue < iBestValue)
							{
								iBestValue = iValue;
								pBestCity = pLoopCity;
							}
						}
					}
				}
			}
		}
	}

	if (pBestCity != NULL)
	{
		m_routeToCity = pBestCity->getIDInfo();
	}
	else
	{
		m_routeToCity.reset();
	}
}


int CvCityAI::AI_getEmphasizeYieldCount(YieldTypes eIndex) const
{
	FAssertMsg(eIndex >= 0, "eIndex is expected to be non-negative (invalid Index)");
	FAssertMsg(eIndex < NUM_YIELD_TYPES, "eIndex is expected to be within maximum bounds (invalid Index)");
	return m_em_iEmphasizeYieldCount.get(eIndex);
}

bool CvCityAI::AI_isEmphasize(EmphasizeTypes eIndex) const
{
	FAssertMsg(eIndex >= 0, "eIndex is expected to be non-negative (invalid Index)");
	FAssertMsg(eIndex < GC.getNumEmphasizeInfos(), "eIndex is expected to be within maximum bounds (invalid Index)");
	return m_em_bEmphasize.get(eIndex);
}


void CvCityAI::AI_setEmphasize(EmphasizeTypes eIndex, bool bNewValue)
{
	FAssertMsg(eIndex >= 0, "eIndex is expected to be non-negative (invalid Index)");
	FAssertMsg(eIndex < GC.getNumEmphasizeInfos(), "eIndex is expected to be within maximum bounds (invalid Index)");

	if (AI_isEmphasize(eIndex) != bNewValue)
	{
		m_em_bEmphasize.set(eIndex, bNewValue);

		if (GC.getEmphasizeInfo(eIndex).isAvoidGrowth())
		{
			m_iEmphasizeAvoidGrowthCount += ((AI_isEmphasize(eIndex)) ? 1 : -1);
			FAssert(AI_getEmphasizeAvoidGrowthCount() >= 0);
		}

		for (int iI = 0; iI < NUM_YIELD_TYPES; iI++)
		{
			int iYieldChange = GC.getEmphasizeInfo(eIndex).getYieldChange(iI);
			if (iYieldChange != 0)
			{
				m_em_iEmphasizeYieldCount.add((YieldTypes)iI,((AI_isEmphasize(eIndex)) ? iYieldChange : -iYieldChange));
			}
		}

		AI_assignWorkingPlots();

		if ((getOwnerINLINE() == GC.getGameINLINE().getActivePlayer()) && isCitySelected())
		{
			gDLL->getInterfaceIFace()->setDirty(SelectionButtons_DIRTY_BIT, true);
			gDLL->getInterfaceIFace()->setDirty(Domestic_Advisor_DIRTY_BIT, true);
		}
	}
}

void CvCityAI::AI_forceEmphasizeCulture(bool bNewValue)
{
	if (m_bForceEmphasizeCulture != bNewValue)
	{
		m_bForceEmphasizeCulture = bNewValue;

		m_em_iEmphasizeYieldCount.add(YIELD_CROSSES, (bNewValue ? 1 : -1));
		FAssert(m_em_iEmphasizeYieldCount.get(YIELD_CROSSES) >= 0);
	}
}


int CvCityAI::AI_getBestBuildValue(int iIndex) const
{
	FAssertMsg(iIndex >= 0, "iIndex is expected to be non-negative (invalid Index)");
	FAssertMsg(iIndex < NUM_CITY_PLOTS, "eIndex is expected to be within maximum bounds (invalid Index)");
	return m_em_iBestBuildValue.get(iIndex);
}


int CvCityAI::AI_totalBestBuildValue(CvArea* pArea) const
{
	CvPlot* pLoopPlot;
	int iTotalValue;
	int iI;

	iTotalValue = 0;

	for (iI = 0; iI < NUM_CITY_PLOTS; iI++)
	{
		if (iI != CITY_HOME_PLOT)
		{
			pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), iI);

			if (pLoopPlot != NULL)
			{
				if (pLoopPlot->area() == pArea)
				{
					if ((pLoopPlot->getImprovementType() == NO_IMPROVEMENT) || !(GET_PLAYER(getOwnerINLINE()).isOption(PLAYEROPTION_SAFE_AUTOMATION) && !(pLoopPlot->getImprovementType() == (GC.getDefineINT("RUINS_IMPROVEMENT")))))
					{
						iTotalValue += AI_getBestBuildValue(iI);
					}
				}
			}
		}
	}

	return iTotalValue;
}

int CvCityAI::AI_clearFeatureValue(int iIndex) const
{
	CvPlot* pPlot = plotCity(getX_INLINE(), getY_INLINE(), iIndex);
	FAssert(pPlot != NULL);

	FeatureTypes eFeature = pPlot->getFeatureType();
	FAssert(eFeature != NO_FEATURE);

	CvFeatureInfo& kFeatureInfo = GC.getFeatureInfo(eFeature);

	int iValue = 0;
	iValue += kFeatureInfo.getYieldChange(YIELD_FOOD) * 100;

	if (iValue > 0 && pPlot->isBeingWorked())
	{
		iValue *= 3;
		iValue /= 2;
	}
	if (iValue != 0)
	{
		BonusTypes eBonus = pPlot->getBonusType();
		if (eBonus != NO_BONUS)
		{
			iValue *= 3;
		}
	}

	if (iValue > 0)
	{
		if (pPlot->getImprovementType() != NO_IMPROVEMENT)
		{
			if (GC.getImprovementInfo(pPlot->getImprovementType()).isRequiresFeature())
			{
				iValue += 500;
			}
		}

		if (GET_PLAYER(getOwnerINLINE()).getAdvancedStartPoints() >= 0)
		{
			iValue += 400;
		}
	}

	return -iValue;
}

BuildTypes CvCityAI::AI_getBestBuild(int iIndex) const
{
	FAssertMsg(iIndex >= 0, "iIndex is expected to be non-negative (invalid Index)");
	FAssertMsg(iIndex < NUM_CITY_PLOTS, "eIndex is expected to be within maximum bounds (invalid Index)");
	return m_em_eBestBuild.get(iIndex);
}


int CvCityAI::AI_countBestBuilds(CvArea* pArea) const
{
	CvPlot* pLoopPlot;
	int iCount;
	int iI;

	iCount = 0;

	for (iI = 0; iI < NUM_CITY_PLOTS; iI++)
	{
		if (iI != CITY_HOME_PLOT)
		{
			pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), iI);

			if (pLoopPlot != NULL)
			{
				if (pLoopPlot->area() == pArea)
				{
					if (AI_getBestBuild(iI) != NO_BUILD)
					{
						iCount++;
					}
				}
			}
		}
	}

	return iCount;
}


// Improved worker AI provided by Blake - thank you!
void CvCityAI::AI_updateBestBuild()
{
	PROFILE_FUNC();

	// reset all data, but do not release the memory if allocated
	m_em_iBestBuildValue.setAll(m_em_iBestBuildValue.getDefault());
	m_em_eBestBuild     .setAll(m_em_eBestBuild     .getDefault());

	// Casual: the reforestation target is computed once per pass (not saved, same on all machines)
	m_pCasualReforestPlot = NULL;
	m_iCasualReforestState = 0;

	FOREACH(CityPlot)
	{
		if (eLoopCityPlot != CITY_HOME_PLOT)
		{
			CvPlot* pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), eLoopCityPlot);

			if (NULL != pLoopPlot && pLoopPlot->getWorkingCity() == this)
			{
				// Due to lazy memory allocation, it's not possible to get a reference to data in an EnumMap
				// To get around this limitation, use a buffer.
				int iBestBuildValue = m_em_iBestBuildValue.get(eLoopCityPlot);
				BuildTypes eBestBuildType = m_em_eBestBuild.get(eLoopCityPlot);

				AI_bestPlotBuild(pLoopPlot, &iBestBuildValue, &eBestBuildType);

				// write the buffer back into the EnumMap
				m_em_iBestBuildValue.set(eLoopCityPlot, iBestBuildValue);
				m_em_eBestBuild.set(eLoopCityPlot, eBestBuildType);

				if (iBestBuildValue > 0)
				{
					FAssert(eBestBuildType != NO_BUILD);
				}
				if (eBestBuildType != NO_BUILD)
				{
					FAssert(iBestBuildValue > 0);
				}
			}
		}
	}
	// Casual: end of the pass, other callers compute the target directly
	m_pCasualReforestPlot = NULL;
	m_iCasualReforestState = -1;

	// release unused memory
	m_em_iBestBuildValue.hasContent();
	m_em_eBestBuild.hasContent();
}

// Protected Functions...

void CvCityAI::AI_doHurry(bool bForce)
{
	PROFILE_FUNC();
	FAssert(!isHuman() || isProductionAutomated());

	// Previously hurried builds must have been processed before considering another hurry
	FAssert(!m_bHasHurried);

	// TODO: Cache this
	HurryTypes eGoldHurry = NO_HURRY;
	for (int i = FIRST_HURRY; i < GC.getNumHurryInfos(); ++i)
	{
		if (GC.getHurryInfo((HurryTypes)i).getGoldPerProduction() > 0)
		{
			eGoldHurry = (HurryTypes)i;
			break;
		}
	}

	const BuildingTypes eCurrentBuilding = getProductionBuilding();

	typedef std::pair<int, BuildingTypes> BuildingHurryCost;
	std::vector<BuildingHurryCost> buildingHurryCostList;

	for (BuildingClassTypes eBuildingClass = FIRST_BUILDINGCLASS; eBuildingClass < NUM_BUILDINGCLASS_TYPES; ++eBuildingClass)
	{
		const BuildingTypes eLoopBuilding = GC.getCivilizationInfo(getCivilizationType()).getCivilizationBuildings(eBuildingClass);

		if (!canConstruct(eLoopBuilding))
			continue;

		// Only consider buildings that are "hammer complete"
		if (getBuildingProduction(eLoopBuilding) >= getYieldProductionNeeded(eLoopBuilding, YIELD_HAMMERS) &&
			!checkRequiredYields(ORDER_CONSTRUCT, eLoopBuilding, YIELD_HAMMERS))
		{
			// Need to push the order to make the hurry computation correct since only the current build is considered
			pushOrderInternal(eLoopBuilding);
			const int iHurryCost = hurryGold(eGoldHurry);
			buildingHurryCostList.push_back(std::make_pair(iHurryCost, eLoopBuilding));
			popOrderInternal();
		}
	}

	if (!buildingHurryCostList.empty())
	{
		const BuildingHurryCost bhc = *std::min_element(buildingHurryCostList.begin(), buildingHurryCostList.end());
		const BuildingTypes eHurryBuilding = bhc.second;

		// Need to push the order for the hurry functions to process the correct build
		pushOrder(ORDER_CONSTRUCT, eHurryBuilding, -1, false, false, false);

		if (!canHurry(eGoldHurry))
		{
			// If we can't hurry anything, restore the old build if appropriate
			if (eCurrentBuilding != NO_BUILDING)
			{
				pushOrder(ORDER_CONSTRUCT, eCurrentBuilding, -1, false, false, false);

				if (gCityLogLevel >= 2)
				{
					logBBAI(" Player %S City %S restoring (no hurry) production of %S", GET_PLAYER(getOwnerINLINE()).getCivilizationDescription(),
						getName().GetCString(), GC.getBuildingInfo(eCurrentBuilding).getDescription());
				}
			}
		}
		else
		{
			// TODO: Log that we can't hurry
			//pushOrder(ORDER_CONSTRUCT, eHurryBuilding, -1, false, false, false);
			hurry(eGoldHurry);
			m_bHasHurried = true;
			// Return here so we don't attempt to rush more than a single build per turn
			return;
		}
	}

	const UnitTypes eCurrentUnit = getProductionUnit();

	typedef std::pair<int, UnitTypes> UnitHurryCost;
	std::vector<UnitHurryCost> unitHurryCostList;

	for (UnitClassTypes eUnitClass = FIRST_UNITCLASS; eUnitClass < NUM_UNITCLASS_TYPES; ++eUnitClass)
	{
		const UnitTypes eLoopUnit = GC.getCivilizationInfo(getCivilizationType()).getCivilizationUnits(eUnitClass);

		if (!canTrain(eLoopUnit))
			continue;

		// Only consider buildings that are "hammer complete"
		if (getUnitProduction(eLoopUnit) >= getYieldProductionNeeded(eLoopUnit, YIELD_HAMMERS) &&
			!checkRequiredYields(ORDER_TRAIN, eLoopUnit, YIELD_HAMMERS))
		{
			// Need to push the order to make the hurry computation correct since only the current build is considered
			pushOrderInternal(eLoopUnit);
			const int iHurryCost = hurryGold(eGoldHurry);
			unitHurryCostList.push_back(std::make_pair(iHurryCost, eLoopUnit));
			popOrderInternal();
		}
	}

	if (!unitHurryCostList.empty())
	{
		const UnitHurryCost uhc = *std::min_element(unitHurryCostList.begin(), unitHurryCostList.end());
		const UnitTypes eHurryUnit = uhc.second;

		pushOrder(ORDER_TRAIN, eHurryUnit, NO_UNITAI, false, false, false);

		if (!canHurry(eGoldHurry, true))
		{
			// If we can't hurry anything, restore the old build if appropriate
			if (eCurrentUnit != NO_UNIT)
			{
				pushOrder(ORDER_TRAIN, eCurrentUnit, NO_UNITAI, false, false, false);

				if (gCityLogLevel >= 2)
				{
					logBBAI(" Player %S City %S restoring (no hurry) production of %S", GET_PLAYER(getOwnerINLINE()).getCivilizationDescription(),
						getName().GetCString(), GC.getUnitInfo(eCurrentUnit).getDescription());
				}
			}
		}
		else
		{
			hurry(eGoldHurry);
			m_bHasHurried = true;
			return;
		}
	}
}

void CvCityAI::AI_doNativeTrade()
{
	//Each turn a random yield (weighted by quantity) will be
	//instantly delivered to a random city (weighted inversely by quantity)

	int iBestYieldValue = 0;
	YieldTypes eBestYield = NO_YIELD;

	for (int iI = 0; iI < NUM_YIELD_TYPES; iI++)
	{
		YieldTypes eYield = (YieldTypes)iI;

		// TAC - AI Native Hammer Bugfix - START
		//if (GC.getYieldInfo(eYield).getNativeSellPrice() == -1)
		if ((GC.getYieldInfo(eYield).getNativeSellPrice() == -1) && (eYield != YIELD_HAMMERS))
		// TAC - AI Native Hammer Bugfix - END
		{
			int iValue = getYieldStored(eYield);
			if (iValue > 0)
			{
				int iProduced = getRawYieldProduced(eYield);
				if (iValue > AI_getRequiredYieldLevel(eYield) || iProduced > 0)
				{
					if (eYield == YIELD_FOOD)
					{
						iValue /= 5;
					}
					else if ((eYield == YIELD_HORSES) || (eYield == YIELD_MUSKETS))
					{
						iValue *= 2;
					}
					else if (eYield == YIELD_LUMBER)
					{
						iValue *= 2;
					}

					iValue = 1 + GC.getGameINLINE().getSorenRandNum(iValue, "AI best Yield to Trade");
					if (iValue > iBestYieldValue)
					{
						iBestYieldValue = iValue;
						eBestYield = eYield;
					}
				}
			}
		}
	}

	if (eBestYield == NO_YIELD)
	{
		return;
	}

	CvCity* pBestCity = NULL;
	int iBestCityValue = 0;

	CvYieldInfo& kBestYield = GC.getYieldInfo(eBestYield);
	CvPlayer& kOwner = GET_PLAYER(getOwnerINLINE());
	int iLoop;
	CvCity* pLoopCity;
	for (pLoopCity = kOwner.firstCity(&iLoop); pLoopCity != NULL; pLoopCity = kOwner.nextCity(&iLoop))
	{
		if (pLoopCity != this)
		{
			int iValue = 10 * branchless::max(0, pLoopCity->AI_getRequiredYieldLevel(eBestYield) - pLoopCity->getYieldStored(eBestYield));

			iValue = branchless::max(iValue, pLoopCity->getMaxYieldCapacity() - pLoopCity->getTotalYieldStored());

			if (eBestYield == YIELD_HORSES)
			{
				iValue *= 3 + pLoopCity->foodDifference();
				iValue /= 3;
			}
			if (iValue > 0)
			{
				int iYieldNeeded = pLoopCity->AI_getRequiredYieldLevel(eBestYield) - pLoopCity->getYieldStored(eBestYield);
				if (iYieldNeeded > 0)
				{
					iValue *= 5;
					if (pLoopCity->getYieldStored(eBestYield) > 0)
					{
						//HUGELY bias in favor of nearly-full cities
						iValue *= (88 / iYieldNeeded);
					}
				}
				int iDistance = plotDistance(getX_INLINE(), getY_INLINE(), pLoopCity->getX_INLINE(), pLoopCity->getY_INLINE());

				iValue *= 50 + GC.getGameINLINE().getSorenRandNum(50, "AI best city to trade yield to");
				iValue /= 5 + iDistance;


				if (iValue > iBestCityValue)
				{
					iBestCityValue = iValue;
					pBestCity = pLoopCity;
				}
			}
		}
	}

	if (pBestCity == NULL)
	{
		return;
	}
	int iChange = 0;
	if (pBestCity->AI_getRequiredYieldLevel(eBestYield) > pBestCity->getYieldStored(eBestYield))
	{
		iChange = pBestCity->AI_getRequiredYieldLevel(eBestYield) - pBestCity->getYieldStored(eBestYield);
		iChange = branchless::min(iChange, getYieldStored(eBestYield));
	}
	else
	{
		iChange = getYieldStored(eBestYield) - AI_getRequiredYieldLevel(eBestYield);
		if (AI_getRequiredYieldLevel(eBestYield) == 0)
		{
			iChange /= 2;
		}
	}

	changeYieldStored(eBestYield, -iChange);
	pBestCity->changeYieldStored(eBestYield, iChange);
}

void CvCityAI::AI_doNative()
{
	AI_doNativeTrade();

	FAssert(isNative());
	CvPlayer& kPlayer = GET_PLAYER(getOwnerINLINE());
	for (int iI = 0; iI < NUM_YIELD_TYPES; iI++)
	{
		YieldTypes eYield = (YieldTypes)iI;
		if ((eYield != YIELD_FOOD) && (eYield != YIELD_HORSES) && (eYield != YIELD_MUSKETS))
		{
			int iTotalStored = kPlayer.countTotalYieldStored(eYield);
			int iMaxStored = kPlayer.getNumCities() * GC.getGameINLINE().getCargoYieldCapacity();
			iMaxStored *= GC.getYieldInfo(eYield).getNativeConsumptionPercent();

			int iDestructionModifier = 50 + ((50 * iTotalStored) / iMaxStored);

			int iAmountLost = 0;
			int iPercent = 3;
			iPercent += GC.getGame().getSorenRandNum(8, "AI doNative destroy yield percent");

			iAmountLost += ((getYieldStored(eYield) * iPercent) + 50) / 100;


			if (GC.getGame().getSorenRandNum(100, "AI doNative destroy more yield") < (iDestructionModifier / 3))
			{
				iAmountLost += branchless::min(getYieldStored(eYield), getPopulation());
			}

			iAmountLost = branchless::min(iAmountLost, getYieldStored(eYield));

			if (iAmountLost > 0)
			{
				changeYieldStored(eYield, -iAmountLost);
				int iSellPrice = GC.getYieldInfo(eYield).getNativeSellPrice();
				if (iSellPrice > 0)
				{
					kPlayer.changeGold(((iAmountLost * iSellPrice) * 4) / 100);
				}
			}
		}
	}
//
//	AreaAITypes eAreaAI = area()->getAreaAIType(getTeam());
//
//	if (eAreaAI != AREAAI_NEUTRAL)
//	{
//		int iLowestPopulation = getHighestPopulation();
//
//		if (eAreaAI == AREAAI_OFFENSIVE)
//		{
//			iLowestPopulation *= 49;
//		}
//		else if (eAreaAI == AREAAI_BALANCED)
//		{
//			iLowestPopulation *= 85;
//		}
//		else if (eAreaAI == AREAAI_DEFENSIVE)
//		{
//			iLowestPopulation *= 64;
//		}
//		else
//		{
//			iLowestPopulation *= 100;
//		}
//		iLowestPopulation /= 100;
//
//		iLowestPopulation = std::max(iLowestPopulation, AI_getTargetSize() - ((eAreaAI == AREAAI_OFFENSIVE) ? 1 : 0));
//
//		if (getPopulation() > iLowestPopulation)
//		{
//			ProfessionTypes eBraveProfession = GET_PLAYER(getOwnerINLINE()).AI_idealProfessionForUnitAIType(UNITAI_DEFENSIVE, this);
//			if (eBraveProfession != NO_PROFESSION)
//			{
//				for (int i = 0; i < getPopulation(); ++i)
//				{
//					CvUnit* pUnit = getPopulationUnitByIndex(i);
//					if (pUnit != NULL)
//					{
//						if (pUnit->canHaveProfession(eBraveProfession, false))
//						{
//							alterUnitProfession(pUnit->getID(), eBraveProfession);
//							break;
//						}
//					}
//				}
//			}
//		}
//	}

}

void CvCityAI::AI_resetTradedYields()
{
	m_em_iTradeBalance.reset();
}

//This should only be called once per turn.
void CvCityAI::AI_doTradedYields()
{

	int iDiscountPercent = 100 - 100 / YIELD_DISCOUNT_TURNS;
	iDiscountPercent -= 2;

	for (int i = 0; i < NUM_YIELD_TYPES; i++)
	{
		YieldTypes eLoopYield = (YieldTypes)i;

		if (GC.getYieldInfo(eLoopYield).isCargo())
		{
			const int eTmp = (m_em_iTradeBalance.get(eLoopYield) * iDiscountPercent);
			m_em_iTradeBalance.set(eLoopYield, eTmp / 100);
		}
	}
}

// Improved use of emphasize by Blake, to go with his whipping strategy - thank you!
void CvCityAI::AI_doEmphasize()
	{
	PROFILE_FUNC();

	FAssert(!isHuman());

	for (int iI = 0; iI < GC.getNumEmphasizeInfos(); iI++)
	{
		AI_setEmphasize(((EmphasizeTypes)iI), false);
	}
}

// Erik: Split this into two functions, one that finds the best build and another that queues the build
bool CvCityAI::AI_chooseBuild()
{
	//These are now directly comparable.
	int iBestValue = 0;
	BuildingTypes eBestBuilding = NO_BUILDING;
	UnitTypes eBestUnit = NO_UNIT;
	int iFocusFlags = 0;

	CvPlayer& kOwner = GET_PLAYER(getOwnerINLINE());
	for (BuildingClassTypes eBuildingClass = FIRST_BUILDINGCLASS; eBuildingClass < NUM_BUILDINGCLASS_TYPES; ++eBuildingClass)
	{
		BuildingTypes eLoopBuilding = GC.getCivilizationInfo(getCivilizationType()).getCivilizationBuildings(eBuildingClass);

		if ((eLoopBuilding != NO_BUILDING) && (!isHasConceptualBuilding(eLoopBuilding)))
		{
			if (canConstruct(eLoopBuilding))
			{
				int iValue = AI_buildingValue(eLoopBuilding, iFocusFlags);

				if (iValue > 0)
				{
					int iTurnsLeft = getProductionTurnsLeft(eLoopBuilding, 0);


					iValue *= (GC.getGameINLINE().getSorenRandNum(25, "AI Best Building") + 100);
					iValue /= 100;

					iValue += getBuildingProduction(eLoopBuilding);


					FAssert((MAX_INT / 1000) > iValue);
					iValue *= 1000;
					iValue /= branchless::max(1, (iTurnsLeft + 3));

					iValue = branchless::max(1, iValue);

					if (iValue > iBestValue)
					{
						iBestValue = iValue;
						eBestBuilding = eLoopBuilding;
					}
				}
			}
		}
	}

	for (UnitClassTypes eUnitClass = FIRST_UNITCLASS; eUnitClass < NUM_UNITCLASS_TYPES; ++eUnitClass)
	{
		UnitTypes eLoopUnit = GC.getCivilizationInfo(getCivilizationType()).getCivilizationUnits(eUnitClass);

		if (eLoopUnit != NO_UNIT)
		{
			if (canTrain(eLoopUnit))
			{
				UnitAITypes eUnitAI = NO_UNITAI;
				int iValue = GET_PLAYER(getOwnerINLINE()).AI_unitEconomicValue(eLoopUnit, &eUnitAI, this);

				iValue *= (GC.getGameINLINE().getSorenRandNum(25, "AI Best Unit") + 100);
				iValue /= 100;

//				iValue *= (GET_PLAYER(getOwnerINLINE()).getNumCities() * 2);
//				iValue /= (GET_PLAYER(getOwnerINLINE()).getUnitClassCountPlusMaking((UnitClassTypes)iI) + GET_PLAYER(getOwnerINLINE()).getNumCities() + 1);

				FAssert((MAX_INT / 1000) > iValue);
				iValue *= 1000;

				iValue /= branchless::max(1, (4 + getProductionTurnsLeft(eLoopUnit, 0)));

				iValue = branchless::max(1, iValue);

				if (iValue > iBestValue)
				{
					iBestValue = iValue;
					eBestUnit = eLoopUnit;
					eBestBuilding = NO_BUILDING;
				}
			}
		}
	}

	if (eBestBuilding != NULL)
	{
		FAssert(eBestUnit == NULL);
		pushOrder(ORDER_TRAIN, eBestUnit, NO_UNITAI, false, false, false);

	}
	else if (eBestUnit != NULL)
	{
		FAssert(eBestBuilding == NULL);
		pushOrder(ORDER_CONSTRUCT, eBestBuilding, -1, false, false, false);

	}

	return false;

}

bool CvCityAI::AI_chooseUnit(UnitAITypes eUnitAI, bool bPickAny)
{
	UnitTypes eBestUnit;

	if (eUnitAI != NO_UNITAI)
	{
		eBestUnit = AI_bestUnitAI(eUnitAI);
	}
	else
	{
		eBestUnit = AI_bestUnit(false, &eUnitAI, bPickAny);
	}

	if (eBestUnit != NO_UNIT)
	{
		pushOrder(ORDER_TRAIN, eBestUnit, eUnitAI, false, false, false);
		return true;
	}

	return false;
}

bool CvCityAI::AI_chooseUnit(UnitTypes eUnit, UnitAITypes eUnitAI)
{
	if (eUnit != NO_UNIT)
	{

		pushOrder(ORDER_TRAIN, eUnit, eUnitAI, false, false, false);
		return true;
	}
	return false;
}


bool CvCityAI::AI_chooseDefender()
{

	if (plot()->plotCheck(PUF_isUnitAIType, UNITAI_DEFENSIVE, -1, getOwnerINLINE()) == NULL)
	{
		if (AI_chooseUnit(UNITAI_DEFENSIVE))
		{
			return true;
		}
	}

	if (AI_chooseUnit(UNITAI_COUNTER))
	{
		return true;
	}

	return false;
}

bool CvCityAI::AI_chooseLeastRepresentedUnit(UnitTypeWeightArray &allowedTypes)
{
	int iValue;

	UnitTypeWeightArray::iterator it;

 	std::multimap<int, UnitAITypes, std::greater<int> > bestTypes;
 	std::multimap<int, UnitAITypes, std::greater<int> >::iterator best_it;


	for (it = allowedTypes.begin(); it != allowedTypes.end(); ++it)
	{
		iValue = (*it).second;
		iValue *= 750 + GC.getGameINLINE().getSorenRandNum(250, "AI choose least represented unit");
		iValue /= 1 + GET_PLAYER(getOwnerINLINE()).AI_totalAreaUnitAIs(area(), (*it).first);
		bestTypes.insert(std::make_pair(iValue, (*it).first));
	}

 	for (best_it = bestTypes.begin(); best_it != bestTypes.end(); ++best_it)
 	{
		if (AI_chooseUnit(best_it->second))
		{
			return true;
		}
 	}
	return false;
}

bool CvCityAI::AI_bestSpreadUnit(bool bMissionary, int iBaseChance, UnitTypes* eBestSpreadUnit, int* iBestSpreadUnitValue) const
{
	CvPlayerAI& kPlayer = GET_PLAYER(getOwnerINLINE());
	CvTeamAI& kTeam = GET_TEAM(getTeam());
	CvGame& kGame = GC.getGame();

	FAssert(eBestSpreadUnit != NULL && iBestSpreadUnitValue != NULL);

	return (*eBestSpreadUnit != NULL);
}

bool CvCityAI::AI_chooseBuilding(int iFocusFlags, int iMaxTurns, int iMinThreshold)
{
	BuildingTypes eBestBuilding;

	eBestBuilding = AI_bestBuildingThreshold(iFocusFlags, iMaxTurns, iMinThreshold);

	if (eBestBuilding != NO_BUILDING)
	{
		pushOrder(ORDER_CONSTRUCT, eBestBuilding, -1, false, false, false);
		return true;
	}

	return false;
}

//TAC - AI produces FF Points - koma13 - START
bool CvCityAI::AI_chooseConvince()
{
	if (GET_PLAYER(getOwnerINLINE()).getParent() == NO_PLAYER)
	{
		return false;
	}

	FatherPointTypes eBestFatherPoint;

	eBestFatherPoint = AI_bestFatherPoint();

	if (eBestFatherPoint != NO_FATHER_POINT_TYPE)
	{
		if (canConvince(eBestFatherPoint))
		{
			pushOrder(ORDER_CONVINCE,  eBestFatherPoint, -1 ,false, false, false);
			return true;
		}
	}

	return false;
}

FatherPointTypes CvCityAI::AI_bestFatherPoint() const
{
	CvTeam& kTeam = GET_TEAM(getTeam());

	FatherPointTypes eBestTotalPoint = NO_FATHER_POINT_TYPE;

	int iBestTotalValue = MAX_INT;

	for (int iFather = 0; iFather < GC.getNumFatherInfos(); ++iFather)
	{
		FatherTypes eFather = (FatherTypes) iFather;
		if ((eFather != NO_FATHER) && (GC.getGameINLINE().getFatherTeam(eFather) == NO_TEAM))
		{
			if (!kTeam.isFatherIgnore(eFather))
			{
				FatherPointTypes eBestPoint = NO_FATHER_POINT_TYPE;
				int iBestValue = 0;
				int iTotalValue = 0;
				for (int iI = 0; iI < GC.getNumFatherPointInfos(); iI++)
				{
					FatherPointTypes ePoint = (FatherPointTypes) iI;
					if ((ePoint != NO_FATHER_POINT_TYPE) && (canConvince(ePoint)))
					{
						if (kTeam.getFatherPointCost(eFather, ePoint) > 0)
						{
							int iValue = kTeam.getFatherPointCost(eFather, ePoint) - kTeam.getFatherPoints(ePoint);

							if (iValue > iBestValue)
							{
								iBestValue = iValue;
								eBestPoint = ePoint;
							}
							iTotalValue += branchless::max(0, iValue);
						}
					}
				}
				if ((iTotalValue > 0) && (iTotalValue < iBestTotalValue))
				{
					iBestTotalValue = iTotalValue;
					eBestTotalPoint = eBestPoint;
				}
			}
		}
	}

	return eBestTotalPoint;
}
//TAC - AI produces FF Points - koma13 - END

// Returns true if a worker was added to a plot...
bool CvCityAI::AI_addBestCitizen()
{
	PROFILE_FUNC();

	bool bAvoidGrowth = AI_avoidGrowth();
	bool bIgnoreGrowth = AI_ignoreGrowth();

	int iUnitId = getNextFreeUnitId();
	CvUnit* pUnit = getPopulationUnitById(iUnitId);
	ProfessionTypes eCurrentProfession = pUnit->getProfession();
	if ((NO_PROFESSION == eCurrentProfession) || !GC.getProfessionInfo(eCurrentProfession).isWorkPlot() || (GC.getProfessionInfo(eCurrentProfession).isWorkPlot()))
	{
		int iBestValue = 0;
		CityPlotTypes eBestPlot = NO_CITY_PLOT;
		ProfessionTypes eBestProfession = NO_PROFESSION;

		for (int i=0;i<GC.getNumProfessionInfos();i++)
		{
			ProfessionTypes eLoopProfession = (ProfessionTypes) i;
			if (GC.getCivilizationInfo(getCivilizationType()).isValidProfession(eLoopProfession))
			{
				if (GC.getProfessionInfo(eLoopProfession).isCitizen())
				{
					if (pUnit->canHaveProfession(eLoopProfession, false))
					{
						if (GC.getProfessionInfo(eLoopProfession).isWorkPlot())
						{
							FOREACH(CityPlot)
							{
								if (eLoopCityPlot != CITY_HOME_PLOT)
								{
									CvPlot* pLoopPlot = getCityIndexPlot(eLoopCityPlot);

									if (pLoopPlot != NULL)
									{
										if (!isPlotProducingYields(eLoopCityPlot) || (getUnitWorkingPlot(eLoopCityPlot) == pUnit))
										{
											if (canWork(pLoopPlot))
											{
												int iValue = AI_professionValue(eLoopProfession, pUnit, pLoopPlot, NULL);

												if (iValue > iBestValue)
												{
													eBestProfession = eLoopProfession;
													iBestValue = iValue;
													eBestPlot = eLoopCityPlot;
												}
											}
										}
									}
								}
							}
						}
						else
						{
							int iValue = AI_professionValue(eLoopProfession, pUnit, NULL, NULL);
							if (iValue > iBestValue)
							{
								eBestProfession = eLoopProfession;
								iBestValue = iValue;
								eBestPlot = NO_CITY_PLOT;
							}
						}
					}
				}
			}
		}

		pUnit->setProfession(eBestProfession);
		eCurrentProfession = pUnit->getProfession();
		if(eCurrentProfession == NO_PROFESSION)
		{
			//FAssertMsg(false, "Could not assign citizen any profession.");
			return false;
		}

		if (eBestPlot != NO_CITY_PLOT)
		{
			FAssert(GC.getProfessionInfo(eCurrentProfession).isWorkPlot());
			if (getUnitWorkingPlot(eBestPlot) != pUnit)
			{
				setUnitWorkingPlot(eBestPlot, iUnitId);
			}
		}
		return true;
	}

	//already assigned to valid indoor profession
	if(!GC.getProfessionInfo(eCurrentProfession).isWorkPlot())
	{
		return true;
	}

	CityPlotTypes eBestPlot = (CityPlotTypes)AI_bestProfessionPlot(eCurrentProfession, pUnit);

	if (eBestPlot != NO_CITY_PLOT)
	{
		if (getUnitWorkingPlot(eBestPlot) != pUnit)
		{
			setUnitWorkingPlot(eBestPlot, iUnitId);
		}
		return true;
	}

	return false;
}


// Returns true if a worker was removed from a plot...
bool CvCityAI::AI_removeWorstCitizen()
{
	CvPlot* pLoopPlot;
	bool bAvoidGrowth;
	bool bIgnoreGrowth;
	CityPlotTypes eWorstPlot;
	int iValue;
	int iWorstValue;

	bAvoidGrowth = AI_avoidGrowth();
	bIgnoreGrowth = AI_ignoreGrowth();

	iWorstValue = MAX_INT;
	eWorstPlot = NO_CITY_PLOT;

	// check all the plots we working
	FOREACH(CityPlot)
	{
		if (eLoopCityPlot != CITY_HOME_PLOT)
		{
			if (isPlotProducingYields(eLoopCityPlot))
			{
				pLoopPlot = getCityIndexPlot(eLoopCityPlot);

				if (pLoopPlot != NULL)
				{
					CvUnit* pUnit = getUnitWorkingPlot(eLoopCityPlot);
					if (pUnit == NULL)
					{
						FAssert(false);
					}
					iValue = AI_citizenProfessionValue(pUnit->getProfession(), *pUnit, pLoopPlot, NULL);

					if (iValue < iWorstValue)
					{
						iWorstValue = iValue;
						eWorstPlot = eLoopCityPlot;
					}
				}
			}
		}
	}

	if (eWorstPlot != NO_CITY_PLOT)
	{
		clearUnitWorkingPlot(eWorstPlot);
		return true;
	}

	return false;
}

bool CvCityAI::AI_removeWorstPopulationUnit(bool bDelete)
{
	for (int i = (int) m_aPopulationUnits.size() - 1; i >= 0; --i)
	{
		ProfessionTypes eEjectProfession = GC.getCivilizationInfo(getCivilizationType()).getDefaultProfession();
		if (m_aPopulationUnits[i]->canHaveProfession(eEjectProfession, false))
		{
			if (removePopulationUnit(CREATE_ASSERT_DATA, m_aPopulationUnits[i], bDelete, eEjectProfession))
			{
				return true;
			}
		}
	}

	return false;
}

CvUnit* CvCityAI::AI_bestPopulationUnit(UnitAITypes eUnitAI, ProfessionTypes eProfession)
{
	CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());
	if (eProfession == NO_PROFESSION)
	{
		eProfession = kOwner.AI_idealProfessionForUnitAIType(eUnitAI, this);
	}

	FAssert(eProfession != NO_PROFESSION);
	if (eProfession == NO_PROFESSION)
	{
		return NULL;
	}

	FAssert(!GC.getProfessionInfo(eProfession).isCitizen());

	int iBestValue = 0;
	CvUnit* pBestUnit = NULL;
	for (uint i = 0; i < m_aPopulationUnits.size(); ++i)
	{
		CvUnit* pLoopUnit = getPopulationUnitByIndex(i);
		if (pLoopUnit->canHaveProfession(eProfession, false))
		{
			int iValue = kOwner.AI_professionSuitability(pLoopUnit, eProfession, plot(), eUnitAI);

			if (iValue > iBestValue)
			{
				iBestValue = iValue;
				pBestUnit = pLoopUnit;
			}
		}
	}
	if (pBestUnit != NULL)
	{
		removePopulationUnit(CREATE_ASSERT_DATA, pBestUnit, false, eProfession);
		pBestUnit->AI_setUnitAIType(eUnitAI);
	}

	return pBestUnit;
}

void CvCityAI::AI_juggleCitizens()
{
	return; //do not juggle citizens...

	bool bAvoidGrowth = AI_avoidGrowth();
	bool bIgnoreGrowth = AI_ignoreGrowth();

	// one at a time, remove the worst citizen, then add the best citizen
	// until we add back the same one we removed
	for (int iPass = 0; iPass < 2; iPass++)
	{
		bool bCompletedChecks = false;
		int iCount = 0;

		std::vector<CityPlotTypes> aWorstPlots;

		while (!bCompletedChecks)
		{
			int iLowestValue = MAX_INT;
			CityPlotTypes eWorstPlot = NO_CITY_PLOT;
			int iValue;

			FOREACH(CityPlot)
			{
				if (eLoopCityPlot != CITY_HOME_PLOT)
				{
					if (isPlotProducingYields(eLoopCityPlot))
					{
						CvPlot* pLoopPlot = getCityIndexPlot(eLoopCityPlot);

						if (pLoopPlot != NULL)
						{
								iValue = AI_plotValue(pLoopPlot, bAvoidGrowth, /*bRemove*/ true, /*bIgnoreFood*/ false, bIgnoreGrowth, (iPass == 0));

								// use <= so that we pick the last one that is lowest, to avoid infinite loop with AI_addBestCitizen
								if (iValue <= iLowestValue)
								{
									iLowestValue = iValue;
									eWorstPlot = eLoopCityPlot;
								}
							}
						}
					}
				}

			// if no worst plot, or we looped back around and are trying to remove the first plot we removed, stop
			if (eWorstPlot == NO_CITY_PLOT || std::find(aWorstPlots.begin(), aWorstPlots.end(), eWorstPlot) != aWorstPlots.end())
			{
				bCompletedChecks = true;
			}
			else
			{
				// if this the first worst plot, remember it
				aWorstPlots.push_back(eWorstPlot);

				clearUnitWorkingPlot(eWorstPlot);

				if (AI_addBestCitizen())
				{
					if (isPlotProducingYields(eWorstPlot))
					{
						bCompletedChecks = true;
					}
				}
			}

			iCount++;
			if (iCount > (NUM_CITY_PLOTS + 1))
			{
				FAssertMsg(false, "infinite loop");
				break; // XXX
			}
		}

		if ((iPass == 0) && (foodDifference() >= 0))
		{
			//good enough, the starvation code
			break;
		}
	}
}

struct BestJob
{
	BestJob() :
		iBestValue(0), iBestPlot(-1), eBestProfession(NO_PROFESSION), iID(-1) {};

	BestJob(int iBestValue_, int iBestPlot_, ProfessionTypes eBestProfession_, int iID_) :
		iBestValue(iBestValue_), iBestPlot(iBestPlot_), eBestProfession(eBestProfession_), iID(iID_) {};

	BestJob& operator=(const BestJob& rhs)
	{
		if (this == &rhs)
			return *this;

		iBestValue = rhs.iBestValue;
		iBestPlot = rhs.iBestPlot;
		eBestProfession = rhs.eBestProfession;
		iID = rhs.iID;
		return *this;
	}

	int iBestValue;
	int iBestPlot;
	ProfessionTypes eBestProfession;
	int iID;
};

// Note: cannot be a member since it must be called from the functor
BestJob AI_findBestJob(const CvCityAI& kCity, ProfessionTypes eProfession, const CvUnit& kUnit, bool bIndoorOnly)
{
	int iBestValue = 0;
	CityPlotTypes eBestPlot = NO_CITY_PLOT;
	ProfessionTypes eBestProfession = NO_PROFESSION;

	// TODO: Get this out of the parallel loop so we don't launch taks with almost nothing to do
	// We can accomplish this by having a "pre-filtered" list of valid citizen professions
	if (kCity.canHaveCitizenProfession(kUnit, eProfession, true))
	{
		if (GC.getProfessionInfo(eProfession).isWorkPlot() && !bIndoorOnly)
		{
			FOREACH(CityPlot)
			{
				if (eLoopCityPlot != CITY_HOME_PLOT)
				{
					const CvPlot* const pLoopPlot = kCity.getCityIndexPlot(eLoopCityPlot);

					if (pLoopPlot != NULL && kCity.canWork(pLoopPlot))
					{
						int iValue = kCity.AI_citizenProfessionValue(eProfession, kUnit, pLoopPlot, NULL);

						bool bValid = true;

						if (pLoopPlot->isBeingWorked())
						{
							CvUnit* pWorkingUnit = kCity.getUnitWorkingPlot(eLoopCityPlot);
							FAssert(pWorkingUnit != &kUnit);
							// TAC - AI Economy - koma13 - START
							if (pWorkingUnit != NULL && !pWorkingUnit->isColonistLocked())
							{
								iValue = kCity.AI_citizenProfessionValue(eProfession, kUnit, pLoopPlot, pWorkingUnit);
							}
							// TAC - AI Economy - koma13 - END
							if ((pWorkingUnit->isColonistLocked() || (iValue <= kCity.AI_citizenProfessionValue(pWorkingUnit->getProfession(), *pWorkingUnit, pLoopPlot, NULL))))
							{
								bValid = false;
							}
						}
						// TAC - AI Economy - koma13 - START
						//if (bValid)
						if (bValid && (iValue > iBestValue))
							// TAC - AI Economy - koma13 - END
						{
							eBestProfession = eProfession;
							iBestValue = iValue;
							eBestPlot = eLoopCityPlot;
						}
					}
				}
			}
		}
		else
		{
			int iValue = kCity.AI_citizenProfessionValue(eProfession, kUnit, NULL, NULL);
			bool bValid = true;
			if (!kCity.canHaveCitizenProfession(kUnit, eProfession, false))
			{
				CvUnit* pWorstUnit = kCity.AI_getWorstProfessionUnit(eProfession);
				// R&R, ray, removed unnecessary Assert from developing feature
				// FAssert(pWorstUnit != pUnit && pWorstUnit != NULL);
				// TAC - AI Economy - koma13 - START
				if (pWorstUnit != NULL && !pWorstUnit->isColonistLocked())
				{
					iValue = kCity.AI_citizenProfessionValue(eProfession, kUnit, NULL, pWorstUnit);
				}
				// TAC - AI Economy - koma13 - END
				if (pWorstUnit == NULL || pWorstUnit->isColonistLocked() || (iValue <= kCity.AI_citizenProfessionValue(eProfession, *pWorstUnit, NULL, NULL)))
				{
					bValid = false;
				}
			}

			// TAC - AI Economy - koma13 - START
			//if (bValid)
			if (bValid && iValue > iBestValue)
				// TAC - AI Economy - koma13 - END
			{
				eBestProfession = eProfession;
				iBestValue = iValue;
				eBestPlot = NO_CITY_PLOT;
			}
		}
	}

	return BestJob(iBestValue, eBestPlot, eBestProfession, kUnit.getID());
}

struct FindBestJob
{
	FindBestJob(const std::vector<std::vector<ProfessionTypes> >& groups_,
		const CvCityAI& kCity_,
		const CvUnit& kUnit_,
		bool bIndoorOnly_) :
		groups(groups_), kCity(kCity_), kUnit(kUnit_), bIndoorOnly(bIndoorOnly_), bestJob() {}

	FindBestJob(const FindBestJob& x, tbb::split) :
		groups(x.groups), kCity(x.kCity), kUnit(x.kUnit), bIndoorOnly(x.bIndoorOnly), bestJob() {}

	// operator() processes each sub-vector in [r.begin(), r.end())
	void operator()(const tbb::blocked_range<size_t>& r)
	{
		for (size_t groupIndex = r.begin(); groupIndex < r.end(); ++groupIndex)
		{
			const std::vector<ProfessionTypes>& group = groups[groupIndex];
			// Process each profession in this group serially.
			for (size_t i = 0; i < group.size(); ++i)
			{
				const ProfessionTypes eProf = group[i];
				const BestJob currentBestJob = AI_findBestJob(kCity, eProf, kUnit, bIndoorOnly);
				update(currentBestJob);
			}
		}
	}

	// Join operation merges partial results from two sub-reductions.
	void join(const FindBestJob& rhs)
	{
		update(rhs.bestJob);
	}

	// Final result after reduction.
	BestJob bestJob;

private:

	// Update the partial best with a new candidate using a two-level tie-breaker.
	void update(const BestJob& potentialBestJob)
	{
		// If the potential job has a higher value, choose it.
		if (potentialBestJob.iBestValue > bestJob.iBestValue)
		{
			bestJob = potentialBestJob;
		}
		// If the values are equal, we need to break the tie.
		else if (potentialBestJob.iBestValue == bestJob.iBestValue)
		{
			// If our current best is not set (i.e. NO_PROFESSION), update it.
			if (bestJob.eBestProfession == NO_PROFESSION)
			{
				bestJob = potentialBestJob;
			}
			// Otherwise, if both are valid, apply the tie-breaker.
			else if (potentialBestJob.eBestProfession != NO_PROFESSION)
			{
				// First tie-breaker: lower profession ID wins.
				if (potentialBestJob.eBestProfession < bestJob.eBestProfession)
				{
					bestJob = potentialBestJob;
				}
				// Second tie-breaker: if profession IDs are equal, choose the one with lower citizenId.
				else if (potentialBestJob.eBestProfession == bestJob.eBestProfession)
				{
					if (potentialBestJob.iID < bestJob.iID)
					{
						bestJob = potentialBestJob;
					}
				}
			}
		}
	}

	const std::vector<std::vector<ProfessionTypes> >& groups;
	const CvCityAI& kCity;
	const CvUnit& kUnit;
	bool bIndoorOnly;
};


CvUnit* CvCityAI::AI_parallelAssignToBestJob(CvUnit& kUnit, bool bIndoorOnly)
{
	FindBestJob fbj(GET_PLAYER(getOwnerINLINE()).m_professionGroups, *this, kUnit, bIndoorOnly);

	// Get the rng state prior to starting a concurrent operation
	unsigned long rngStatePrior = GC.getGameConst().getSorenRand().peek();

	// TODO: Determine if 8 bits are enough
	// TODO: Split in two ranges to better balance the workload (plot vs. building workers) ?
	// TODO: Maybe set grainsize to the number of professions that we expect to iterate through divided by the
	Threads::parallel_reduce(tbb::blocked_range<size_t>(0, GET_PLAYER(getOwnerINLINE()).m_professionGroups.size()), fbj, tbb::auto_partitioner());

	// Assert that the rng state is the same after the concurrent operation has completed
	unsigned long rngStatePost = GC.getGameConst().getSorenRand().peek();

	FAssertMsg(rngStatePrior == rngStatePost, "It looks like at least one random number has been generated between the invokation of tbb::* !");

	const int iBestValue = fbj.bestJob.iBestValue;
	const CityPlotTypes eBestPlot = (CityPlotTypes)fbj.bestJob.iBestPlot;
	const ProfessionTypes eBestProfession = fbj.bestJob.eBestProfession;

	// Do the regular serial code here

	jobMutex.lock();

	if (eBestProfession == NO_PROFESSION)
	{
		if (getPopulation() > 1)
		{
			bool bSuccess = removePopulationUnit(CREATE_ASSERT_DATA, &kUnit, false, GC.getCivilizationInfo(getCivilizationType()).getDefaultProfession());
			FAssertMsg(bSuccess, "Failed to remove useless citizen");
		}
		jobMutex.unlock();
		return NULL;
	}

	CvUnit* pDisplacedUnit = NULL;

	if (!GC.getProfessionInfo(eBestProfession).isWorkPlot())
	{
		// Slot worker has no plot
		FAssert(eBestPlot == NO_CITY_PLOT);

		if (!kUnit.canHaveProfession(eBestProfession, false))
		{
			pDisplacedUnit = AI_getWorstProfessionUnit(eBestProfession);
			FAssert(pDisplacedUnit != NULL);
			// TAC - AI Economy - koma13 - STARTf
			const int iCurrentProfessionValue = AI_citizenProfessionValue(eBestProfession, kUnit, NULL, pDisplacedUnit);
			const int iDisplacedUnitProfessionValue = AI_citizenProfessionValue(pDisplacedUnit->getProfession(), *pDisplacedUnit, NULL, NULL);
			FAssert(iCurrentProfessionValue > iDisplacedUnitProfessionValue);
			// TAC - AI Economy - koma13 - END
			if (iCurrentProfessionValue <= iDisplacedUnitProfessionValue)
			{
				while (true)
				{
					volatile int iCurrentProfessionValue = AI_citizenProfessionValue(eBestProfession, kUnit, NULL, pDisplacedUnit);
 					volatile int iDisplacedUnitProfessionValue = AI_citizenProfessionValue(pDisplacedUnit->getProfession(), *pDisplacedUnit, NULL, NULL);
				}
			}
		}
	}
	else
	{
		FAssertMsg(eBestPlot >= 0, "ePlotIndex expected to be >= 0");
		FAssertMsg(eBestPlot < NUM_CITY_PLOTS, "ePlotIndex expected to be < NUM_CITY_PLOTS");

		if (isPlotProducingYields(eBestPlot))
		{
			pDisplacedUnit = getUnitWorkingPlot(eBestPlot);
			FAssert(pDisplacedUnit != NULL);
			// TAC - AI Economy - koma13 - START
			const int iCurrentProfessionValue = AI_citizenProfessionValue(eBestProfession, kUnit, getCityIndexPlot(eBestPlot), pDisplacedUnit);
			const int iDisplacedUnitProfessionValue = AI_citizenProfessionValue(pDisplacedUnit->getProfession(), *pDisplacedUnit, getCityIndexPlot(eBestPlot), NULL);

			FAssert(iCurrentProfessionValue > iDisplacedUnitProfessionValue);
			if (iCurrentProfessionValue <= iDisplacedUnitProfessionValue)
			{
				while (true)
				{
					 volatile int iCurrentProfessionValue = AI_citizenProfessionValue(eBestProfession, kUnit, getCityIndexPlot(eBestPlot), pDisplacedUnit);
					 volatile int iDisplacedUnitProfessionValue = AI_citizenProfessionValue(pDisplacedUnit->getProfession(), *pDisplacedUnit, getCityIndexPlot(eBestPlot), NULL);
				}
			}
			// TAC - AI Economy - koma13 - END
			clearUnitWorkingPlot(eBestPlot);
		}
	}

	if (pDisplacedUnit != NULL)
	{
		pDisplacedUnit->setProfession(NO_PROFESSION);
	}

	kUnit.setProfession(eBestProfession);

	FAssert(!isUnitWorkingAnyPlot(&kUnit));
	if (eBestPlot != NO_CITY_PLOT)
	{
		setUnitWorkingPlot(eBestPlot, kUnit.getID());
	}

	FAssert(eBestPlot != NO_CITY_PLOT || !GC.getProfessionInfo(eBestProfession).isWorkPlot());
	FAssert(eBestPlot == NO_CITY_PLOT || isUnitWorkingAnyPlot(&kUnit));

	jobMutex.unlock();

	return pDisplacedUnit;

}

//Returns the displaced unit, if any.
CvUnit* CvCityAI::AI_assignToBestJob(CvUnit* pUnit, bool bIndoorOnly)
{
	int iBestValue = 0;
	CityPlotTypes eBestPlot = NO_CITY_PLOT;
	ProfessionTypes eBestProfession = NO_PROFESSION;

	for (int i = 0; i<GC.getNumProfessionInfos(); i++)
	{
		ProfessionTypes eLoopProfession = (ProfessionTypes)i;
		if (GC.getCivilizationInfo(getCivilizationType()).isValidProfession(eLoopProfession) && GC.getProfessionInfo(eLoopProfession).isCitizen())
		{
			if (pUnit->canHaveProfession(eLoopProfession, true))
			{
				if (GC.getProfessionInfo(eLoopProfession).isWorkPlot() && !bIndoorOnly)
				{
					FOREACH(CityPlot)
					{
						if (eLoopCityPlot != CITY_HOME_PLOT)
						{
							CvPlot* pLoopPlot = getCityIndexPlot(eLoopCityPlot);

							if (pLoopPlot != NULL && canWork(pLoopPlot))
							{
								int iValue = AI_citizenProfessionValue(eLoopProfession, *pUnit, pLoopPlot, NULL);
								//if (iValue > iBestValue)	// TAC - AI Economy - koma13
								{
									bool bValid = true;

									if (pLoopPlot->isBeingWorked())
									{
										CvUnit* pWorkingUnit = getUnitWorkingPlot(eLoopCityPlot);
										FAssert(pWorkingUnit != pUnit);
										// TAC - AI Economy - koma13 - START
										if (pWorkingUnit != NULL && !pWorkingUnit->isColonistLocked())
										{
											iValue = AI_citizenProfessionValue(eLoopProfession, *pUnit, pLoopPlot, pWorkingUnit);
										}
										// TAC - AI Economy - koma13 - END
										if ((pWorkingUnit->isColonistLocked() || (iValue <= AI_citizenProfessionValue(pWorkingUnit->getProfession(), *pWorkingUnit, pLoopPlot, NULL))))
										{
											bValid = false;
										}
									}
									// TAC - AI Economy - koma13 - START
									//if (bValid)
									if (bValid && (iValue > iBestValue))
										// TAC - AI Economy - koma13 - END
									{
										eBestProfession = eLoopProfession;
										iBestValue = iValue;
										eBestPlot = eLoopCityPlot;
									}
								}
							}
						}
					}
				}
				else
				{
					int iValue = AI_citizenProfessionValue(eLoopProfession, *pUnit, NULL, NULL);
					//if (iValue > iBestValue)	// TAC - AI Economy - koma13
					{
						bool bValid = true;
						if (!pUnit->canHaveProfession(eLoopProfession, false))
						{
							CvUnit* pWorstUnit = AI_getWorstProfessionUnit(eLoopProfession);
							// R&R, ray, removed unnecessary Assert from developing feature
							// FAssert(pWorstUnit != pUnit && pWorstUnit != NULL);
							// TAC - AI Economy - koma13 - START
							if (pWorstUnit != NULL && !pWorstUnit->isColonistLocked())
							{
								iValue = AI_citizenProfessionValue(eLoopProfession, *pUnit, NULL, pWorstUnit);
							}
							// TAC - AI Economy - koma13 - END
							if (pWorstUnit == NULL || pWorstUnit->isColonistLocked() || (iValue <= AI_citizenProfessionValue(eLoopProfession, *pWorstUnit, NULL, NULL)))
							{
								bValid = false;
							}
						}

						// TAC - AI Economy - koma13 - START
						//if (bValid)
						if (bValid && iValue > iBestValue)
							// TAC - AI Economy - koma13 - END
						{
							eBestProfession = eLoopProfession;
							iBestValue = iValue;
							eBestPlot = NO_CITY_PLOT;
						}
					}
				}
			}
		}
	}

	if (eBestProfession == NO_PROFESSION)
	{
		if (getPopulation() > 1)
		{
			bool bSuccess = removePopulationUnit(CREATE_ASSERT_DATA, pUnit, false, GC.getCivilizationInfo(getCivilizationType()).getDefaultProfession());
			FAssertMsg(bSuccess, "Failed to remove useless citizen");
		}
		return NULL;
	}

	CvUnit* pDisplacedUnit = NULL;

	if (!GC.getProfessionInfo(eBestProfession).isWorkPlot())
	{
		if (!pUnit->canHaveProfession(eBestProfession, false))
		{
			pDisplacedUnit = AI_getWorstProfessionUnit(eBestProfession);
			FAssert(pDisplacedUnit != NULL);
			// TAC - AI Economy - koma13 - START
			//FAssert(AI_professionValue(eBestProfession, pUnit, getCityIndexPlot(iBestPlot), NULL) > AI_professionValue(pDisplacedUnit->getProfession(), pDisplacedUnit, getCityIndexPlot(iBestPlot), NULL));
			FAssert(AI_citizenProfessionValue(eBestProfession, *pUnit, getCityIndexPlot(eBestPlot), pDisplacedUnit) > AI_citizenProfessionValue(pDisplacedUnit->getProfession(), *pDisplacedUnit, getCityIndexPlot(eBestPlot), NULL));
			// TAC - AI Economy - koma13 - END
		}
	}
	else
	{
		FAssert(eBestPlot != NO_CITY_PLOT);
		if (isPlotProducingYields(eBestPlot))
		{
			pDisplacedUnit = getUnitWorkingPlot(eBestPlot);
			FAssert(pDisplacedUnit != NULL);
			// TAC - AI Economy - koma13 - START
			//FAssert(AI_professionValue(eBestProfession, pUnit, getCityIndexPlot(iBestPlot), NULL) > AI_professionValue(pDisplacedUnit->getProfession(), pDisplacedUnit, getCityIndexPlot(iBestPlot), NULL));
			FAssert(AI_citizenProfessionValue(eBestProfession, *pUnit, getCityIndexPlot(eBestPlot), pDisplacedUnit) > AI_citizenProfessionValue(pDisplacedUnit->getProfession(), *pDisplacedUnit, getCityIndexPlot(eBestPlot), NULL));
			// TAC - AI Economy - koma13 - END
			clearUnitWorkingPlot(eBestPlot);
		}
	}

	if (pDisplacedUnit != NULL)
	{
		pDisplacedUnit->setProfession(NO_PROFESSION);
	}

	pUnit->setProfession(eBestProfession);

	FAssert(!isUnitWorkingAnyPlot(pUnit));
	if (eBestPlot != NO_CITY_PLOT)
	{
		setUnitWorkingPlot(eBestPlot, pUnit->getID());
	}

	FAssert(eBestPlot != NO_CITY_PLOT || !GC.getProfessionInfo(eBestProfession).isWorkPlot());
	FAssert(eBestPlot == NO_CITY_PLOT || isUnitWorkingAnyPlot(pUnit));

	return pDisplacedUnit;
}

//iValueA1 - Value of passed unit with original profession.
//iValueA2 - Value of passed unit with loop profession.
//iValueB1  - Value of loop unit with original profession.
//iValueB2 - Value of loop unit with loop profession.

CvUnit* CvCityAI::AI_juggleColonist(CvUnit* pUnit)
{
	const ProfessionTypes eProfession = pUnit->getProfession();
	CvPlot* const pPlot = getPlotWorkedByUnit(pUnit);

	CvUnit* pBestUnit = NULL;
	int iBestValue = 0;

	//AI_setWorkforceHack(true);

	for (uint i = 0; i < m_aPopulationUnits.size(); ++i)
	{
		CvUnit* const pLoopUnit = m_aPopulationUnits[i];
		if ((pLoopUnit != NULL) && (pUnit != pLoopUnit))
		{
			// Need to check for NO_PROFESSION since a citizen may be unassigned
			if (!pLoopUnit->isColonistLocked() && pLoopUnit->getProfession() != NO_PROFESSION)
			{
				CvPlot* pLoopPlot = getPlotWorkedByUnit(pLoopUnit);
				ProfessionTypes eLoopProfession = pLoopUnit->getProfession();

				if (canHaveCitizenProfession(*pLoopUnit, eProfession, true) && canHaveCitizenProfession(*pUnit, eLoopProfession, true))
				{
					const int iValueA1 = AI_citizenProfessionValue(eProfession, *pUnit, pPlot, pLoopUnit);
					const int iValueB1 = AI_citizenProfessionValue(eLoopProfession, *pLoopUnit, pLoopPlot, pUnit);

					const int iValueA2 = AI_citizenProfessionValue(eLoopProfession, *pUnit, pLoopPlot, pLoopUnit);
					const int iValueB2 = AI_citizenProfessionValue(eProfession, *pLoopUnit, pPlot, pUnit);

					//if ((iValueA2 > iValueA1 && iValueB2 >= iValueB1) || (iValueA2 >= iValueA1 && iValueB2 > iValueB1))
					{
						int iValue = (iValueA2 - iValueA1) + (iValueB2 - iValueB1);
						if (iValue > iBestValue)
						{
							iBestValue = iValue;
							pBestUnit = pLoopUnit;
						}
					}
				}
			}
		}
	}

	//AI_setWorkforceHack(false);

	if (pBestUnit != NULL)
	{
		tbb::mutex::scoped_lock lock(jobMutex);
		AI_swapUnits(pUnit, pBestUnit);
	}

	return pBestUnit;

}

void CvCityAI::AI_swapUnits(CvUnit* pUnitA, CvUnit* pUnitB)
{
	ProfessionTypes eProfessionA = pUnitA->getProfession();
	CvPlot* pPlotA = getPlotWorkedByUnit(pUnitA);

	ProfessionTypes eProfessionB = pUnitB->getProfession();
	CvPlot* pPlotB = getPlotWorkedByUnit(pUnitB);

	//remove from plot
	if (pPlotA != NULL)
	{
		clearUnitWorkingPlot(pPlotA);
	}
	if (pPlotB != NULL)
	{
		clearUnitWorkingPlot(pPlotB);
	}

	//remove from building

	pUnitA->setProfession(NO_PROFESSION);
	pUnitB->setProfession(NO_PROFESSION);

	// Casual: a swap that is not possible used to loop forever
	if (!pUnitA->canHaveProfession(eProfessionB, false) || !pUnitB->canHaveProfession(eProfessionA, false))
	{
		pUnitA->setProfession(eProfessionA);
		if (pPlotA != NULL)
		{
			setUnitWorkingPlot(pPlotA, pUnitA->getID());
		}
		pUnitB->setProfession(eProfessionB);
		if (pPlotB != NULL)
		{
			setUnitWorkingPlot(pPlotB, pUnitB->getID());
		}
		return;
	}

	const bool bResA = pUnitA->setProfession(eProfessionB);
	if (pPlotB != NULL)
	{
		setUnitWorkingPlot(pPlotB, pUnitA->getID());
	}

	const bool bResB = pUnitB->setProfession(eProfessionA);

	if (pPlotA != NULL)
	{
		setUnitWorkingPlot(pPlotA, pUnitB->getID());
	}

	if (!(bResA && bResB))
	{
		CvWString szTempBuffer;
		szTempBuffer.Format(L"Units: %s and %s in city: %s failed to swap!", pUnitA->getNameAndProfession().GetCString(), pUnitB->getNameAndProfession().GetCString(), getName().GetCString());
		std::string s(szTempBuffer.begin(), szTempBuffer.end());
		FAssertMsg(false, s.c_str());
	}
}

namespace
{
	// max number of distinct input yields any profession can consume
	static const int MAX_INPUT_YIELDS = 2;
	// max number of distinct output yields any profession can produce
	static const int MAX_OUTPUT_YIELDS = 2;

	struct ProfessionValue
	{
		int iYieldOutput;
		int iExtraYieldOutput;
		int iYieldInput;
		int iNetYield;
		int iNetValue;
	};
}

// Returns an estimate of the economic output value of pUnit in eProfession,
// or zero if no input or job is available.  pPlot is mandatory for plot workers
// but optional for slot workers.  pDisplaceUnit if non-null is the existing
// plot worker to be compared against (ignored for slot-workers).
int CvCityAI::AI_citizenProfessionValue(
	ProfessionTypes eProfession,
	const CvUnit& kUnit,
	const CvPlot* pPlot,
	const CvUnit* pDisplaceUnit) const
{
	if (eProfession == NO_PROFESSION)
		return 0;

	const CvProfessionInfo& kProfInfo = GC.getProfessionInfo(eProfession);

	// TODO: Get rid of this
	const CvUnit* const pUnit = &kUnit;

	// 1) off-map feasibility
	if (!pUnit->isOnMap())
	{
		if (!pUnit->canHaveProfession(eProfession,
			(pDisplaceUnit != NULL), pPlot))
		{
			return 0;
		}
	}

	// 2) only citizen professions
	if (!kProfInfo.isCitizen())
		return 0;

	// Casual: human role cities keep the tools their build queue / role list still needs (no gunsmith on them)
	if (m_bCasualCitizenRules && m_bCasualKeepTools && casualProfessionConsumes(kProfInfo, YIELD_TOOLS))
		return 0;

	// 3) gather consumed yields
	YieldTypes inYields[MAX_INPUT_YIELDS];
	int numIn = 0;
	for (int i = 0; i < kProfInfo.getNumYieldsConsumed(); ++i)
	{
		YieldTypes y = (YieldTypes)kProfInfo.getYieldsConsumed(i);
		if (y != NO_YIELD && numIn < MAX_INPUT_YIELDS)
			inYields[numIn++] = y;
	}

	// 4) build output list
	ProfessionYieldList yieldsOut;
	if (kProfInfo.isWorkPlot())
	{
		if (pPlot == NULL)
			return 0;
		yieldsOut = pPlot->calculatePotentialProfessionYieldAmount(
			eProfession, pUnit, false);
	}
	else
	{
		int actual = getProfessionActualOutput(eProfession, *pUnit);
		if (actual > 0)
		{
			YieldTypes y = (YieldTypes)kProfInfo.getYieldsProduced(0);
			yieldsOut.yields[0] = YieldAmount(y, actual);
			yieldsOut.count = 1;
		}
	}
	if (yieldsOut.count == 0)
		return 0;

	// 5) total input for indoors
	int totalInput = 0;
	if (!kProfInfo.isWorkPlot() && numIn > 0)
		totalInput = getProfessionInput(eProfession, pUnit);

	// 6) multi-input guard: all inYields must be available this turn
	for (int i = 0; i < numIn; ++i)
	{
		YieldTypes y = inYields[i];
		int avail = getRawYieldProduced(y) + getYieldStored(y);
		if (avail <= 0)
			return 0;
	}

	// 7) per-yield evaluation
	ProfessionValue vals[MAX_OUTPUT_YIELDS];
	CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());
	for (int j = 0; j < yieldsOut.count && j < MAX_OUTPUT_YIELDS; ++j)
	{
		ProfessionValue& pv = vals[j];
		YieldTypes eY = yieldsOut.yields[j].eYield;

		// a) adjusted output
		pv.iYieldOutput = yieldsOut.yields[j].iAmount
			* getBaseYieldRateModifier(eY) / 100;
		if (pv.iYieldOutput < 1) pv.iYieldOutput = 1;

		// b) no extra double-count
		pv.iExtraYieldOutput = 0;

		// c) input
		pv.iYieldInput = kProfInfo.isWorkPlot() ? 0 : totalInput;

		// d) net yield
		if (kProfInfo.isWorkPlot())
			pv.iNetYield = pv.iYieldOutput - pPlot->getYield(eY);
		else
			pv.iNetYield = pv.iYieldOutput - pv.iYieldInput;
		if (pv.iNetYield != 0)
		{
			pv.iNetYield = pv.iNetYield
				* getBaseYieldRateModifier(eY) / 100;
			if (pv.iNetYield < 1) pv.iNetYield = 1;
		}

		// e) displacement penalty
		if (kProfInfo.isWorkPlot() && pPlot->isBeingWorked())
		{
			CvPlot* pWorked = getPlotWorkedByUnit(pUnit);
			if (pWorked != NULL && pWorked != pPlot)
				pv.iNetYield -= pPlot->getYield(eY);
		}

		// f) convert to AI value
		int iOutputValue = 0;
		int iInputValue = 0;
		if (numIn == 0)
		{
			// Casual: human role cities value goods in one unit (gold x100, CasualEconomy), hammers like tools
			iOutputValue = 100
				* (m_bCasualCitizenRules ? AI_casualYieldValue(eY, pv.iYieldOutput, false) : AI_estimateYieldValue(eY, pv.iYieldOutput));
		}
		else
		{
			int realInput = pv.iYieldInput;
			if (pDisplaceUnit != NULL &&
				pDisplaceUnit->getProfession() == eProfession)
			{
				realInput += getProfessionOutput(eProfession, pDisplaceUnit);
			}
			if (pUnit->getProfession() == eProfession)
			{
				realInput += getProfessionInput(eProfession, pUnit);
			}
			int useInput = branchless::min(realInput, pv.iYieldInput);
			iOutputValue = 100
				* (m_bCasualCitizenRules ? AI_casualYieldValue(eY, 1, false) : AI_estimateYieldValue(eY, 1))
				* pv.iYieldOutput
				* useInput
				/ branchless::max(1, pv.iYieldInput);
			// subtract total value of all inputs (assuming single‐type or sum of inYields)
			int inValue = 0;
			// Casual: in human role cities an input costs what it would sell for raw (own market price)
			for (int k = 0; k < numIn; ++k)
				inValue += m_bCasualCitizenRules ? AI_casualYieldValue(inYields[k], useInput, true) : AI_estimateYieldValue(inYields[k], useInput);
			iInputValue = 100 * inValue;
		}

		// … other AI tweaks (culture, cargo, etc.) unchanged …

		// Casual: citizen rules 2-4 (Entwurf 6.2), only for human cities with a confirmed role
		if (m_bCasualCitizenRules)
		{
			if (numIn > 0)
			{
				// rule 4: a processor counts only as far as stock + production cover its input
				const int iCover = AI_casualInputCoverPercent(eProfession, kUnit, pDisplaceUnit, totalInput);
				iOutputValue = iOutputValue * iCover / 100;
				iInputValue = iInputValue * iCover / 100;
			}
			iOutputValue = AI_casualCitizenValue(eProfession, kUnit, pDisplaceUnit, eY, iOutputValue);
		}

		// g) final net for this yield
		pv.iNetValue = iOutputValue - iInputValue;
	}

	// 8) combine multi-output: sum each net value
	int combined = 0;
	for (int j = 0; j < yieldsOut.count && j < MAX_OUTPUT_YIELDS; ++j)
		combined += vals[j].iNetValue;

	// Casual: rule 5 (basic supply) is no longer a bonus here but AI_casualBasicNeedsFollowUp after the assignment

	// Casual 0.19: human cities below size 4 take a statesman only as the last resort (Entwurf 6.2 rule 5). The old
	// estimate values a bell at about 13.75 (0 % rebels) and a food at 5, so a size 1 colony put its only citizen
	// into the new town hall.
	// Casual 0.20: an expert statesman keeps his normal value (he stays in his trade)
	if (combined > 0 && isHuman() && getPopulation() < CASUAL_STATESMAN_MIN_POP && !kProfInfo.isWorkPlot() && casualProfessionProduces(kProfInfo, YIELD_BELLS)
		&& kProfInfo.LbD_getExpert() != (int)kUnit.getUnitClassType())
		return 1;

	return branchless::max(0, combined);
}

int CvCityAI::AI_professionBasicOutput(ProfessionTypes eProfession, UnitTypes eUnit, const CvPlot* pPlot) const
{
	FAssert(NO_PROFESSION != eProfession);
	if (NO_PROFESSION == eProfession)
	{
		return 0;
	}

	CvProfessionInfo& kProfessionInfo = GC.getProfessionInfo(eProfession);

	// R&R, ray , MYCP partially based on code of Aymerick - START
	YieldTypes eYieldProduced = (YieldTypes)kProfessionInfo.getYieldsProduced(0);
	// R&R, ray , MYCP partially based on code of Aymerick - END
	if (NO_YIELD == eYieldProduced)
	{
		return 0;
	}

	int iProfessionOutput = 0;
	if (kProfessionInfo.isWorkPlot())
	{
		iProfessionOutput = pPlot->calculatePotentialYield(eYieldProduced, getOwnerINLINE(), pPlot->getImprovementType(), true, pPlot->getRouteType(), eUnit, false);
		if (pPlot->getFeatureType() != NO_FEATURE)
		{
			iProfessionOutput = branchless::max(iProfessionOutput, pPlot->calculatePotentialYield(eYieldProduced, getOwnerINLINE(), pPlot->getImprovementType(), false, pPlot->getRouteType(), eUnit, false));
		}
	}
	else
	{

		SpecialBuildingTypes eSpecialBuilding = (SpecialBuildingTypes)kProfessionInfo.getSpecialBuilding();
		if (eSpecialBuilding == NO_SPECIALBUILDING)
		{
			return 0;
		}

		int iModifier = 100;
		int iExtra = 0;
		// TAC - AI Economy - koma13 - START
		//if (eUnit != NULL)
		if (eUnit != NO_UNIT)
			// TAC - AI Economy - koma13 - END
		{
			iModifier += GC.getUnitInfo(eUnit).getYieldModifier(eYieldProduced);
			iExtra += GC.getUnitInfo(eUnit).getYieldChange(eYieldProduced);
		}

		// WTP, ray, refactored according to advice of Nightinggale
		for (BuildingTypes eBuilding = FIRST_BUILDING; eBuilding < NUM_BUILDING_TYPES; ++eBuilding)
		{
			if (GC.getBuildingInfo(eBuilding).getSpecialBuildingType() == eSpecialBuilding)
			{
				if (isHasBuilding(eBuilding))
				{
					int iBuildingOutput = (GC.getBuildingInfo(eBuilding).getProfessionOutput() + iExtra) * iModifier / 100;
					if (iBuildingOutput > iProfessionOutput)
					{
						iProfessionOutput = iBuildingOutput;
					}
				}
			}
		}
	}


	return iProfessionOutput;
}

CvUnit* CvCityAI::AI_getWorstProfessionUnit(ProfessionTypes eProfession) const
{
	int iWorstOutput = MAX_INT;
	CvUnit* pWorstUnit = NULL;
	for (uint i = 0; i < m_aPopulationUnits.size(); ++i)
	{
		CvUnit* pOldUnit = m_aPopulationUnits[i];
		if (pOldUnit->getProfession() == eProfession)
		{
			int iOutput = getProfessionOutput(eProfession, pOldUnit);
			if (iOutput < iWorstOutput)
			{
				iWorstOutput = iOutput;
				pWorstUnit = pOldUnit;
			}
		}
	}

	return pWorstUnit;
}

int CvCityAI::AI_unitJoinCityValueInternal(const CvUnit& kUnit, ProfessionTypes* peNewProfession) const
{
	int iBestValue = 0;
	CityPlotTypes eBestPlot = NO_CITY_PLOT;
	ProfessionTypes eBestProfession = NO_PROFESSION;

	for (int i=0;i<GC.getNumProfessionInfos();i++)
	{
		ProfessionTypes eLoopProfession = (ProfessionTypes) i;
		if (GC.getCivilizationInfo(getCivilizationType()).isValidProfession(eLoopProfession))
		{
			if (GC.getProfessionInfo(eLoopProfession).isCitizen())
			{
				if (canHaveCitizenProfession(kUnit, eLoopProfession, false))
				{
					if (GC.getProfessionInfo(eLoopProfession).isWorkPlot())
					{
						FOREACH(CityPlot)
						{
							if (eLoopCityPlot != CITY_HOME_PLOT)
							{
								CvPlot* const pLoopPlot = getCityIndexPlot(eLoopCityPlot);

								if (pLoopPlot != NULL)
								{
									if (!isPlotProducingYields(eLoopCityPlot))
									{
										if (canWork(pLoopPlot))
										{
											int iValue = AI_citizenProfessionValue(eLoopProfession, kUnit, pLoopPlot, NULL);

											if (iValue > iBestValue)
											{
												eBestProfession = eLoopProfession;
												iBestValue = iValue;
												eBestPlot = eLoopCityPlot;
											}
										}
									}
								}
							}
						}
					}
					else
					{
						int iValue = AI_citizenProfessionValue(eLoopProfession, kUnit, NULL, NULL);
						if (iValue > iBestValue)
						{
							eBestProfession = eLoopProfession;
							iBestValue = iValue;
							eBestPlot = NO_CITY_PLOT;
						}
					}
				}
			}
		}
	}

	int iFood = 0;
	FOREACH(CityPlot)
	{
		CvPlot* pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), eLoopCityPlot);
		if (pLoopPlot != NULL)
		{
			iFood += branchless::max(0, pLoopPlot->getYield(YIELD_FOOD) - GLOBAL_DEFINE_FOOD_CONSUMPTION_PER_POPULATION);
		}
	}
	if (iFood < getPopulation())
	{
		iBestValue *= 6 + iFood;
		iBestValue /= 6 + getPopulation() * GLOBAL_DEFINE_FOOD_CONSUMPTION_PER_POPULATION;
	}
	else if (iFood > getPopulation())
	{
		iBestValue *= 4 + iFood;
		iBestValue /= 4 + getPopulation() * GLOBAL_DEFINE_FOOD_CONSUMPTION_PER_POPULATION;
	}

	if (peNewProfession != NULL)
	{
		*peNewProfession = eBestProfession;
	}

	return iBestValue;
}

int CvCityAI::AI_unitJoinReplaceValue(CvUnit* pUnit, CvUnit** pReplaceUnit) const
{
	int iBestValue = 0;
	CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());
	for (int i = 0; i < getPopulation(); ++i)
	{
		CvUnit* pLoopUnit = getPopulationUnitByIndex(i);
		FAssert(pLoopUnit != NULL);

		if (pLoopUnit->getProfession() != NO_PROFESSION)
		{


			CvPlot* pPlot = getPlotWorkedByUnit(pLoopUnit);
			if (pPlot == NULL)
			{
				pPlot = plot();
			}

			int iExistingValue = kOwner.AI_professionSuitability(pLoopUnit, pLoopUnit->getProfession(), pPlot);

			int iNewValue = kOwner.AI_professionSuitability(pUnit, pLoopUnit->getProfession(), pPlot);

			int iValue = iNewValue - iExistingValue;

			if (iValue > iBestValue)
			{
				iBestValue = iValue;
				if (pReplaceUnit != NULL)
				{
					*pReplaceUnit = pLoopUnit;
				}
			}
		}
	}

	return iBestValue;
}

ProfessionTypes CvCityAI::AI_bestPlotProfession(const CvUnit* pUnit, const CvPlot* pPlot) const
{
	FAssert(pUnit != NULL);
	FAssert(pPlot != NULL);

	ProfessionTypes eBestProfession = NO_PROFESSION;
	int iBestValue = -1;
	for (int iI = 0; iI < GC.getNumProfessionInfos(); iI++)
	{
		ProfessionTypes eLoopProfession = (ProfessionTypes)iI;
		if (GC.getCivilizationInfo(getCivilizationType()).isValidProfession(eLoopProfession))
		{
			if (GC.getProfessionInfo(eLoopProfession).isWorkPlot())
			{
				int iValue = AI_citizenProfessionValue(eLoopProfession, *pUnit, pPlot, NULL);
				if (iValue > iBestValue)
				{
					eBestProfession = eLoopProfession;
					iBestValue = iValue;
				}
			}
		}
	}

	return eBestProfession;
}

int CvCityAI::AI_bestProfessionPlot(ProfessionTypes eProfession, const CvUnit* pUnit) const
{
	FAssert(pUnit != NULL);
	FAssert(eProfession != NO_PROFESSION);

	int iBestValue = 0;
	CityPlotTypes eBestPlot = NO_CITY_PLOT;
	FOREACH(CityPlot)
	{
		if (eLoopCityPlot != CITY_HOME_PLOT)
		{
			CvPlot* pLoopPlot = getCityIndexPlot(eLoopCityPlot);

			if (pLoopPlot != NULL)
			{
				if (!isPlotProducingYields(eLoopCityPlot) || (getUnitWorkingPlot(eLoopCityPlot) == pUnit))
				{
					if (canWork(pLoopPlot))
					{
						int iValue = AI_citizenProfessionValue(eProfession, *pUnit, pLoopPlot, NULL);

						// Erik: Make sure that we pick a plot even if it has no apparent economic value
						// since the caller of this function cannot deal with the case that no plot was found
						if (iValue >= iBestValue)
						{
							iBestValue = iValue;
							eBestPlot = eLoopCityPlot;
						}
					}
				}
			}
		}
	}

	return eBestPlot;
}


bool CvCityAI::AI_canMakeGift() const
{
	return (AI_getGiftTimer() <= 0);
}

int CvCityAI::AI_getGiftTimer() const
{
	return m_iGiftTimer;
}

void CvCityAI::AI_setGiftTimer(int iNewValue)
{
	m_iGiftTimer = iNewValue;
	FAssert(AI_getGiftTimer() >= 0);
}

void CvCityAI::AI_changeGiftTimer(int iChange)
{
	if (iChange != 0)
	{
		AI_setGiftTimer(AI_getGiftTimer() + iChange);
	}
}

// R&R, ray, Natives Trading - START
bool CvCityAI::AI_canMakeTrade() const
{
	return (AI_getTradeTimer() <= 0);
}

int CvCityAI::AI_getTradeTimer() const
{
	return m_iTradeTimer;
}

void CvCityAI::AI_setTradeTimer(int iNewValue)
{
	m_iTradeTimer = iNewValue;
	FAssert(AI_getTradeTimer() >= 0);
}

void CvCityAI::AI_changeTradeTimer(int iChange)
{
	if (iChange != 0)
	{
		AI_setTradeTimer(AI_getTradeTimer() + iChange);
	}
}
// R&R, ray, Natives Trading - END

int CvCityAI::AI_maxGoldTrade(PlayerTypes ePlayer) const
{
	CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());
		return kOwner.AI_maxGoldTrade(ePlayer);
	}

int CvCityAI::AI_calculateAlarm(PlayerTypes eIndex) const
{
	FAssertMsg(eIndex >= 0, "eIndex expected to be >= 0");
	FAssertMsg(eIndex < MAX_PLAYERS, "eIndex expected to be < MAX_PLAYERS");

	AlarmTypes eAlarm = (AlarmTypes) GC.getLeaderHeadInfo(GET_PLAYER(getOwnerINLINE()).getLeaderType()).getAlarmType();
	if (eAlarm == NO_ALARM)
	{
		return 0;
	}

	CvAlarmInfo& kAlarm = GC.getAlarmInfo(eAlarm);

	int iPositiveAlarm = 0;
	int iNegativeAlarm = 0;

	int iRange = kAlarm.getRange();
	for (int iX = -iRange; iX <= iRange; iX++)
	{
		for (int iY = -iRange; iY <= iRange; iY++)
		{
			int iDistance = plotDistance(iX, iY, 0, 0);
			if (iDistance <= iRange)
			{
				CvPlot* pLoopPlot = (coord() + RelCoordinates(iX, iY)).plot();
				if (pLoopPlot != NULL)
				{
					int iPlotAlarm = 0;
					CvCity* pLoopCity = pLoopPlot->getPlotCity();
					if (pLoopCity != NULL)
					{
						if (pLoopCity->getOwnerINLINE() == eIndex)
						{
							iPlotAlarm += kAlarm.getColony();
							iPlotAlarm += pLoopCity->getPopulation() * kAlarm.getPopulation();
						}
					}

					iPlotAlarm = iPlotAlarm * branchless::max(0, iRange - iDistance + 1) / branchless::max(1, iRange + 1);

					iPositiveAlarm += iPlotAlarm;
				}
			}
		}
	}

	//Religion
	if (getMissionaryPlayer() != NO_PLAYER)
	{
		if (GET_PLAYER(getMissionaryPlayer()).getCivilizationType() == GET_PLAYER(eIndex).getCivilizationType())
		{
			int iModifier = 100 + GET_PLAYER(eIndex).getMissionaryRateModifier() + GET_PLAYER(getOwnerINLINE()).getMissionaryRateModifier();
			iNegativeAlarm += getMissionaryRate() * kAlarm.getMissionary() * iModifier / 100;
		}
	}

	int iModifier = 100;
	iModifier += GET_PLAYER(eIndex).getNativeAngerModifier();
	iModifier = branchless::max(0, iModifier);

	iPositiveAlarm *= iModifier;
	iPositiveAlarm /= 100;

	return (iPositiveAlarm + iNegativeAlarm);
}

const int YIELD_BELLS_BASE_VALUE = 10;
const int YIELD_HAMMERS_BASE_VALUE = 10;
const int YIELD_TOOLS_BASE_VALUE = 10;



int CvCityAI::AI_estimateYieldValue(YieldTypes eYield, int iAmount) const
{
	int iValue = iAmount * GET_PLAYER(getOwnerINLINE()).AI_yieldValue(eYield);

	switch (eYield)
	{
		case YIELD_FOOD:
		// Strategic resource, no reduction
		case YIELD_HORSES:
		case YIELD_COFFEE:
		case YIELD_CHEESE:
		case YIELD_CIGARS:
		case YIELD_CLOTH:
		case YIELD_COLOURED_CLOTH:
		case YIELD_FESTIVE_CLOTHES:
		case YIELD_WOOL_CLOTH:
		case YIELD_COLOURED_WOOL_CLOTH:
		case YIELD_EVERYDAY_CLOTHES:
		case YIELD_LEATHER:
		case YIELD_PADDED_LEATHER_COATS:
		case YIELD_COATS:
		case YIELD_PREMIUM_COATS:
		case YIELD_SALT:
		case YIELD_SPICES:
		case YIELD_BEER:
		case YIELD_RUM:
		case YIELD_WINE:
		case YIELD_OLIVE_OIL:
		case YIELD_WHALE_OIL:
		case YIELD_FURNITURE:
		case YIELD_PADDED_FURNITURE:
		case YIELD_FIELD_WORKER_TOOLS:
		case YIELD_HOUSEHOLD_GOODS:
			break;
		// We punish overproduction of input yields
		case YIELD_LUMBER:
		case YIELD_STONE:
		case YIELD_CLAY:
		case YIELD_HEMP:
		case YIELD_ORE:
		case YIELD_COAL:
		case YIELD_SHEEP:
		case YIELD_CATTLE:
		case YIELD_CHICKEN:
		case YIELD_COCA_LEAVES:
		case YIELD_MAPLE_SIRUP:
		case YIELD_COFFEE_BERRIES:
		case YIELD_TOBACCO:
		case YIELD_COTTON:
		case YIELD_INDIGO:
		case YIELD_WOOL:
		case YIELD_HIDES:
		case YIELD_DOWNS:
		case YIELD_FUR:
		case YIELD_PREMIUM_FUR:
		case YIELD_RAW_SALT:
		case YIELD_RED_PEPPER:
		case YIELD_BARLEY:
		case YIELD_SUGAR:
		case YIELD_GRAPES:
		case YIELD_OLIVES:
		case YIELD_WHALE_BLUBBER:
		case YIELD_VALUABLE_WOOD:
			{
				PlayerTypes eParent = GET_PLAYER(getOwnerINLINE()).getParent();

				if (eParent != NO_PLAYER)
				{
					CvPlayer& kParent = GET_PLAYER(eParent);

					// We value the yield by what we would have had to pay for it in
					// a port as long as we only have a small amount of it
					const int iBaselineAmount = GC.getGameINLINE().getCargoYieldCapacity()*2;

					// We want to encourage the production of a least a small
					// amount of any given yield since that makes it more
					// likely that it can be used as input
					if (getYieldStored(eYield) <= iBaselineAmount)
					{
						//const int iBestBuyPrice = std::min(kParent.getYieldSellPrice(eYield), kParent.getYieldAfricaSellPrice(eYield));
						//iValue = iAmount * iBestBuyPrice;
						break; // Use the default player level values
					}
					else
					{
						// Erik: For every 100 units in excess of the maintain level + baseline,
						// decrement the estimated value by 1 to "punish" overproduction
						// Note: This should only be applied to input yields and
						// not final products like muskets etc.
						const int iExcessSurplus = branchless::max(0, getYieldStored(eYield) - getMaintainLevel(eYield)) - iBaselineAmount;
						const int iReductionFactor = iExcessSurplus / 100;
						// TODO: Consider domestic prices as well
						const int iBestSellPrice = branchless::max(kParent.getYieldBuyPrice(eYield), kParent.getYieldAfricaBuyPrice(eYield));
						iValue = iAmount * branchless::max(1, iBestSellPrice - iReductionFactor);
					}
				}
			}
			break;
		// These are strategic yields and their price is never reduced
		case YIELD_BAKERY_GOODS:
		case YIELD_SAILCLOTH:
			break;
		case YIELD_TOOLS:
			{
				const int populationMultiplier = branchless::max(1U, m_aPopulationUnits.size() / 5);
				iValue = static_cast<int>(iAmount * YIELD_TOOLS_BASE_VALUE + populationMultiplier);

				if (AI_isPort() || AI_isMajorCity())
				{
					iValue *= 150;
					iValue /= 100;
				}
			}
			break;
		case YIELD_MUSKETS:
		// Precious metals are never reduced in value
		case YIELD_GOLD:
		case YIELD_GEMS:
		case YIELD_LUXURY_GOODS:
			break;
		case YIELD_HAMMERS:
			{
				const int populationMultiplier = branchless::max(1U, m_aPopulationUnits.size() / 5);
				iValue = static_cast<int>(iAmount * YIELD_HAMMERS_BASE_VALUE + populationMultiplier);

				if (AI_isPort() || AI_isMajorCity())
				{
					iValue *= 150;
					iValue /= 100;
				}
			}
			break;
		case YIELD_BELLS:
			{
				// Erik: Estimate the value of bells based on this formula:
				// If rebel sentiment is <50%:
				//   Liberty bell value = (10 + pop/5 ) * (150% - rebel sentiment%)
				// Else
				//  Liberty bell value = (10 + pop/5)

				// Note that the doubles are necessary for the calculation to round correctly
				const int rebelPercent = getRebelPercent();
				const double rebelFactor = (125 - getRebelPercent()) / (double)100;
				const double populationMultiplier = branchless::max(1U, m_aPopulationUnits.size() / 5);

				iValue = static_cast<int>(iAmount * ((YIELD_BELLS_BASE_VALUE + populationMultiplier) * (getRebelPercent() < 50 ? rebelFactor : 1.0)));
			}
			break;
		case YIELD_CROSSES:
			break;
		case YIELD_CULTURE:
			break;
		case YIELD_HEALTH:
			break;
		case YIELD_EDUCATION:
			break;
		case YIELD_HAPPINESS: // WTP, ray, Happiness - START
			break;
		case YIELD_UNHAPPINESS: // WTP, ray, Happiness - START
			break;
		case YIELD_LAW: // WTP, ray, Crime and Law - START
			break;
		case YIELD_CRIME: // WTP, ray, Crime and Law - START
			break;
		case YIELD_BLACK_POWDER:
			break;
		case YIELD_CANNONS:
			// Erik: Since the AI cannot use this yield for military purposes, I've decided to
			// block it so that production is not diverted to it. (cannons are usually just sold in Europe
			// without this fix)
			iValue = 0;
			break;
		default:
			FAssert(false);
	}

	return iValue;
}

//Note that 0 means the camp should be disbanded in some way...
int CvCityAI::AI_getTargetSize() const
{
	return m_iTargetSize;
}

void CvCityAI::AI_setTargetSize(int iNewValue)
{
	m_iTargetSize = iNewValue;
}

//Yield inflow is the weight to put on delivering goods here
int CvCityAI::AI_getYieldOutputWeight(YieldTypes eYield) const
{
	FAssertMsg(eYield > NO_YIELD, "Index out of bounds");
	FAssertMsg(eYield < NUM_YIELD_TYPES, "Index out of bounds");

	return m_em_iYieldOutputWeight.get(eYield);
}

void CvCityAI::AI_setYieldOutputWeight(YieldTypes eYield, int iNewValue)
{
	FAssertMsg(eYield > NO_YIELD, "Index out of bounds");
	FAssertMsg(eYield < NUM_YIELD_TYPES, "Index out of bounds");
	FAssertMsg(iNewValue >= 0, "Weight should be positive");

	m_em_iYieldOutputWeight.set(eYield, iNewValue);
}

int CvCityAI::AI_getNeededYield(YieldTypes eYield) const
{
	FAssertMsg(eYield > NO_YIELD, "Index out of bounds");
	FAssertMsg(eYield < NUM_YIELD_TYPES, "Index out of bounds");

	return m_em_iNeededYield.get(eYield);

}

void CvCityAI::AI_setNeededYield(YieldTypes eYield, int iNewValue)
{
	FAssertMsg(eYield > NO_YIELD, "Index out of bounds");
	FAssertMsg(eYield < NUM_YIELD_TYPES, "Index out of bounds");
	FAssertMsg(iNewValue > 0, "Negative needed yield makes no sense");

	m_em_iNeededYield.set(eYield, iNewValue);
}


int CvCityAI::AI_getTradeBalance(YieldTypes eYield) const
{
	FAssertMsg(eYield > NO_YIELD, "Index out of bounds");
	FAssertMsg(eYield < NUM_YIELD_TYPES, "Index out of bounds");

	int iAdjustment = 100 + 300 / (2 + YIELD_DISCOUNT_TURNS);

	return (m_em_iTradeBalance.get(eYield)* iAdjustment) / (YIELD_DISCOUNT_TURNS * 100);
}

void CvCityAI::AI_changeTradeBalance(YieldTypes eYield, int iAmount)
{
	FAssertMsg(eYield > NO_YIELD, "Index out of bounds");
	FAssertMsg(eYield < NUM_YIELD_TYPES, "Index out of bounds");

	m_em_iTradeBalance.add(eYield, iAmount);
}

int CvCityAI::AI_getYieldAdvantage(YieldTypes eYield) const
{
	FAssertMsg(eYield > NO_YIELD, "Index out of bounds");
	FAssertMsg(eYield < NUM_YIELD_TYPES, "Index out of bounds");
	return m_em_iYieldAdvantage.get(eYield);
}

void CvCityAI::AI_setYieldAdvantage(YieldTypes eYield, int iNewValue)
{
	FAssertMsg(eYield > NO_YIELD, "Index out of bounds");
	FAssertMsg(eYield < NUM_YIELD_TYPES, "Index out of bounds");
	m_em_iYieldAdvantage.set(eYield, iNewValue);
}

void CvCityAI::AI_assignDesiredYield()
{
	YieldTypes eBestYield = NO_YIELD;

	if (isNative())
	{
		CvGame& kGame = GC.getGameINLINE();
		int iBestValue = 0;
		for (YieldTypes eYield = FIRST_YIELD; eYield < NUM_CARGO_YIELD_TYPES; ++eYield)
		{
			const CvYieldInfo& kInfo = GC.getYieldInfo(eYield);
			int iValue = kInfo.getNativeBuyPrice();
			if (iValue > 0)
			{
				if ((getYieldStored(eYield) == 0) && !canProduceYield(eYield))
				{
					iValue += 10 + kInfo.getNativeHappy();
					iValue *= 1 + kGame.getSorenRandNum(100, "City Desired Yield");
					if (iValue > iBestValue)
					{
						iBestValue = iValue;
						eBestYield = eYield;
					}
				}
			}
		}
	}

	if (m_eDesiredYield != eBestYield)
	{
		m_eDesiredYield = eBestYield;
		setBillboardDirty(true);

		if (eBestYield != NO_YIELD)
		{
			CvWString szMessage = gDLL->getText("TXT_KEY_DESIRED_YIELD_CHANGE", GET_PLAYER(getOwnerINLINE()).getCivilizationAdjectiveKey(), getNameKey(), GC.getYieldInfo(eBestYield).getTextKeyWide());
			for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
			{
				CvPlayer& kPlayer = GET_PLAYER(ePlayer);
				if (kPlayer.isAlive() && kPlayer.getID() != getOwnerINLINE())
				{
					if (isScoutVisited(kPlayer.getTeam()))
					{
						gDLL->UI().addPlayerMessage(ePlayer, false, GC.getEVENT_MESSAGE_TIME(), szMessage, "AS2D_POSITIVE_DINK", MESSAGE_TYPE_MINOR_EVENT, GC.getYieldInfo(eBestYield).getButton(), COLOR_WHITE, getX_INLINE(), getY_INLINE(), true, true);
					}
				}
			}
		}
	}
}

YieldTypes CvCityAI::AI_getDesiredYield() const
{
	return m_eDesiredYield;
}

void CvCityAI::AI_updateNeededYields()
{
	//This function has been updated to be invariant of the current workforce allocation.

	m_em_iNeededYield.reset();


	for (uint i = 0; i < m_aPopulationUnits.size(); ++i)
	{
		CvUnit* pLoopUnit = m_aPopulationUnits[i];
		if (pLoopUnit != NULL)
		{
			if (pLoopUnit->isColonistLocked())
			{
				if (pLoopUnit->getProfession() != NO_PROFESSION)
				{
					// R&R, ray , MYCP partially based on code of Aymerick - START
					YieldTypes eConsumedYield = (YieldTypes)GC.getProfessionInfo(pLoopUnit->getProfession()).getYieldsConsumed(0);
					// R&R, ray , MYCP partially based on code of Aymerick - END
					if (eConsumedYield != NO_YIELD)
					{
						m_em_iNeededYield.add(eConsumedYield, getProfessionInput(pLoopUnit->getProfession(), pLoopUnit));
					}
				}
			}
			else
			{
				ProfessionTypes eIdealProfession = pLoopUnit->AI_getIdealProfession();

				if (eIdealProfession != NO_PROFESSION && pLoopUnit->canHaveProfession(eIdealProfession, true, NULL))
				{
					// R&R, ray , MYCP partially based on code of Aymerick - START
					YieldTypes eConsumedYield = (YieldTypes)GC.getProfessionInfo(eIdealProfession).getYieldsConsumed(0);
					// R&R, ray , MYCP partially based on code of Aymerick - END
					if (eConsumedYield != NO_YIELD)
					{
						m_em_iNeededYield.add(eConsumedYield, getProfessionInput(eIdealProfession, pLoopUnit));
					}
				}
			}
		}
	}

	//Now, buildings.
	for (int iI = 0; iI < GC.getNumProfessionInfos(); iI++)
	{
		ProfessionTypes eLoopProfession = (ProfessionTypes)iI;
		if (GC.getCivilizationInfo(getCivilizationType()).isValidProfession(eLoopProfession))
		{
			CvProfessionInfo& kLoopProfession = GC.getProfessionInfo(eLoopProfession);
			if (kLoopProfession.isCitizen())
			{
				if (!kLoopProfession.isWorkPlot())
				{
					// R&R, ray , MYCP partially based on code of Aymerick - START
					YieldTypes eYieldProduced = (YieldTypes)kLoopProfession.getYieldsProduced(0);
					YieldTypes eYieldConsumed = (YieldTypes)kLoopProfession.getYieldsConsumed(0);
					// R&R, ray , MYCP partially based on code of Aymerick - END
					if (eYieldConsumed != NO_YIELD)
					{
						if (AI_getYieldAdvantage(eYieldProduced) == 100)
						{
							m_em_iNeededYield.set(eYieldProduced, branchless::max(m_em_iNeededYield.get(eYieldProduced), getNumProfessionBuildingSlots(eLoopProfession) * getProfessionInput(eLoopProfession, NULL)));
						}
					}
				}
			}
		}
	}
}

bool CvCityAI::AI_shouldImportYield(YieldTypes eYield) const
{
	if (AI_getNeededYield(eYield) > 0)
	{
		int iInput = getYieldStored(eYield) / 10;
		if (iInput < 10)
		{
			if ((iInput + getRawYieldProduced(eYield) - getRawYieldConsumed(eYield)) < AI_getNeededYield(eYield))
			{
				return true;
			}
		}
	}

	return false;
}

bool CvCityAI::AI_shouldExportYield(YieldTypes eYield) const
{
	if (GET_PLAYER(getOwnerINLINE()).AI_isYieldFinalProduct(eYield))
	{
		return true;
	}

	// TAC - AI Economy - koma13 - START
	if (GET_PLAYER(getOwnerINLINE()).AI_isYieldForSale(eYield))
	{
		return true;
	}
	// TAC - AI Economy - koma13 - END

	// WTP, ray small correction to not hardcode Lumber, Stone and Hardwood
	if ((GET_PLAYER(getOwnerINLINE()).AI_shouldBuyFromEurope(eYield)) || GC.getYieldInfo(eYield).isIgnoredForStorageCapacity())
	{
		return false;
	}

	if ((getYieldStored(eYield) * 100) / GC.getGameINLINE().getCargoYieldCapacity() > 75)
	{
		if (AI_getNeededYield(eYield) == 0)
		{
			return true;
		}
		else
		{
			if (getRawYieldProduced(eYield) > getRawYieldConsumed(eYield))
			{
				return true;
			}
		}
	}
	return false;
}

int CvCityAI::AI_getTransitYield(YieldTypes eYield) const
{
	//This could(should?) be cached.
	int iTotal = 0;
	CvPlayer& kOwner = GET_PLAYER(getOwnerINLINE());
	CvUnit* pLoopUnit;
	int iLoop;
	for (pLoopUnit = kOwner.firstUnit(&iLoop); pLoopUnit != NULL; pLoopUnit = kOwner.nextUnit(&iLoop))
	{
		if (pLoopUnit->getYield() == eYield && pLoopUnit->getYieldStored() > 0)
		{
			if (AI_shouldImportYield(eYield))
			{
				FAssert(pLoopUnit->isCargo());
				CvUnit* pTransport = pLoopUnit->getTransportUnit();
				if (pTransport != NULL)
				{
					CvPlot* pMissionPlot = pTransport->getGroup()->AI_getMissionAIPlot();
					MissionAITypes eMissionAI = pTransport->getGroup()->AI_getMissionAIType();
					if ((eMissionAI == MISSIONAI_TRANSPORT) || (eMissionAI == MISSIONAI_TRANSPORT_SEA))
					{
						if (pMissionPlot == plot())
						{
							iTotal += pLoopUnit->getYieldStored();
						}
					}
				}
			}
		}
	}

	return iTotal;
}

int CvCityAI::AI_getFoodGatherable(int iPop, int iPlotFoodThreshold) const
{
	if (iPop == -1)
	{
		iPop = MAX_INT;
	}
	std::vector<int> yields;
	int iTotal = 0;
	for (int iI = 0; iI < NUM_CITY_PLOTS; iI++)
	{
		CvPlot* pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), iI);
		if (pLoopPlot != NULL)
		{
			if (iI == CITY_HOME_PLOT)
			{
				iTotal += pLoopPlot->getYield(YIELD_FOOD);
			}
			else
			{
				if ((pLoopPlot->getBonusType() == NO_BONUS) || GC.getBonusInfo(pLoopPlot->getBonusType()).getYieldChange(YIELD_FOOD) > 0)
				{
					if (canWork(pLoopPlot))
					{
						int iYield = pLoopPlot->getYield(YIELD_FOOD);
						yields.push_back(iYield);
					}
				}
			}
		}
	}

	std::sort(yields.begin(), yields.end(), std::greater<int>());
	for (int iI = 0; iI < (int)yields.size(); iI++)
	{
		if (iI > iPop)
		{
			break;
		}
		else
		{
			iTotal += yields[iI];
		}
	}
	return iTotal;
}

bool CvCityAI::AI_isPort() const
{
	return m_bPort;
}

void CvCityAI::AI_setPort(bool iNewValue)
{
	m_bPort = iNewValue;
}

bool CvCityAI::AI_potentialPlot(const EnumMap<YieldTypes, short>& em_iYields) const
{
	int iNetFood = em_iYields.get(YIELD_FOOD) - GLOBAL_DEFINE_FOOD_CONSUMPTION_PER_POPULATION;

	if (iNetFood < 0)
	{
 		if (em_iYields.get(YIELD_FOOD) == 0)
		{
			return false;
		}
	}

	return true;
}

int CvCityAI::AI_getFoundValue()
{
	return m_iFoundValue;
}

int CvCityAI::AI_getRequiredYieldLevel(YieldTypes eYield)
{
	FAssertMsg(eYield > NO_YIELD, "Index out of bounds");
	FAssertMsg(eYield < NUM_YIELD_TYPES, "Index out of bounds");

	if (getTotalYieldStored() > getMaxYieldCapacity() / 2)
	{
		int iCargoYields = 0;
		for (int iYield = 1; iYield < NUM_YIELD_TYPES; iYield++)
		{
			if ((getYieldStored((YieldTypes)iYield) > 0) && (GC.getYieldInfo(eYield).isCargo()))
			{iCargoYields++;}
		}
		if (iCargoYields < 1)
		{
			iCargoYields = 1;
		}
		return (getMaintainLevel(eYield) / iCargoYields);
	}
	return getMaintainLevel(eYield);
}

void CvCityAI::AI_updateRequiredYieldLevels()
{
	int aiLevels[NUM_YIELD_TYPES];
	for (int iI = 0; iI < NUM_YIELD_TYPES; ++iI)
	{
		aiLevels[iI] = 0;
	}
	CvPlayerAI& kPlayer = GET_PLAYER(getOwnerINLINE());

	// TAC - AI Economy - koma13 - START
	/*
	int iBestValue = 0;
	ProfessionTypes eBestProfession = NO_PROFESSION;

	for (int iI = 0; iI < GC.getNumProfessionInfos(); ++iI)
	{
		ProfessionTypes eLoopProfession = (ProfessionTypes)iI;
		CvProfessionInfo& kProfession = GC.getProfessionInfo(eLoopProfession);

		if (!(kProfession.isCitizen() || kProfession.isWorkPlot()))
		{
			if (GC.getCivilizationInfo(getCivilizationType()).isValidProfession(eLoopProfession))
			{
				int iValue = kPlayer.AI_professionValue(eLoopProfession, UNITAI_DEFENSIVE);
				if (iValue > iBestValue)
				{
					iBestValue = iValue;
					eBestProfession = eLoopProfession;
				}
				for (int iI = 0; iI < NUM_YIELD_TYPES; ++iI)
				{
					YieldTypes eYield = (YieldTypes)iI;

					int iRequired = GET_PLAYER(getOwnerINLINE()).getYieldEquipmentAmount(eLoopProfession, eYield);
					int iPercent = 0;

					if (kPlayer.AI_isStrategy(STRATEGY_REVOLUTION_PREPARING))
					{
						if (eYield == YIELD_MUSKETS || eYield == YIELD_HORSES)
						{
							iPercent = 50;
							if (kPlayer.AI_isStrategy(STRATEGY_REVOLUTION_DECLARING))
							{
								iPercent = 75;
							}
						}
					}
					iRequired = std::max(iRequired, getMaxYieldCapacity() * iPercent / 100);
					iRequired = std::min(iRequired, getMaxYieldCapacity());
					aiLevels[eYield] = std::max(aiLevels[eYield], iRequired);
				}
			}
		}
	}

	if (eBestProfession != NO_PROFESSION)
	{
		int iNeeded = AI_neededDefenders();
		iNeeded -= AI_numDefenders(true, false);

		iNeeded = std::max(1, iNeeded);

		for (int iI = 0; iI < NUM_YIELD_TYPES; ++iI)
		{
			YieldTypes eYield = (YieldTypes)iI;

			int iRequired = GET_PLAYER(getOwnerINLINE()).getYieldEquipmentAmount(eBestProfession, eYield);

			aiLevels[eYield] = std::max(aiLevels[eYield], iRequired * iNeeded);
		}
	}
	*/

	int iPercent = 60;

	// R&R, ray, fix for new storage capacity
	aiLevels[YIELD_MUSKETS] = getMaxYieldCapacity() / 5 * iPercent / 100;

	//for (int iPass = 0; iPass < 2; ++iPass)
	{
		//BuildingTypes eBuilding = (iPass == 0) ? getProductionBuilding() : AI_bestBuildingIgnoreRequirements();
		BuildingTypes eBuilding = getProductionBuilding();
		if (eBuilding != NO_BUILDING)
		{
			CvBuildingInfo& kBuilding = GC.getBuildingInfo(eBuilding);
			for (int i = 0; i < NUM_YIELD_TYPES; ++i)
			{
				int iAmount = kBuilding.getYieldCost(i);
				aiLevels[i] = branchless::max(iAmount, aiLevels[i]);
			}
		}

		UnitTypes eUnit = getProductionUnit();
		if (eUnit != NO_UNIT)
		{
			CvUnitInfo& kUnit = GC.getUnitInfo(eUnit);
			for (YieldTypes eYield = FIRST_YIELD; eYield < NUM_YIELD_TYPES; ++eYield)
			{
				int iAmount = kUnit.getYieldCost(eYield);
				aiLevels[eYield] = branchless::max(iAmount, aiLevels[eYield]);
			}
		}
	}

	/*
	if (AI_getTargetSize() > 3)
	{
		aiLevels[YIELD_LUMBER] = std::max(aiLevels[YIELD_LUMBER], getMaxYieldCapacity() / 2);
	}
	*/
	// TAC - AI Economy - koma13 - END

	for (int i = 0; i < NUM_YIELD_TYPES; ++i)
	{
		setMaintainLevel((YieldTypes)i, branchless::max(getMaintainLevel((YieldTypes)i), aiLevels[i]));
	}
}

bool CvCityAI::AI_foodAvailable(int iExtra) const
{
	PROFILE_FUNC();

	CvPlot* pLoopPlot;
	bool abPlotAvailable[NUM_CITY_PLOTS_2_PLOTS];
	int iFoodCount = 0;
	int iPopulation;
	int iValue;
	int iBestValue;


	FOREACH(CityPlot)
	{
		abPlotAvailable[eLoopCityPlot] = false;
	}

	FOREACH(CityPlot)
	{
		pLoopPlot = getCityIndexPlot(eLoopCityPlot);

		if (pLoopPlot != NULL)
		{
			if (eLoopCityPlot == CITY_HOME_PLOT)
			{
				iFoodCount += pLoopPlot->calculatePotentialYield(YIELD_FOOD, NULL, false);
			}
			else if ((pLoopPlot->getWorkingCity() == this) && AI_potentialPlot(pLoopPlot->getYield()))
			{
				abPlotAvailable[eLoopCityPlot] = true;
			}
		}
	}

	iPopulation = (getPopulation() + iExtra);

	while (iPopulation > 0)
	{
		iBestValue = 0;
		CityPlotTypes eBestPlot = CITY_HOME_PLOT;

		FOREACH(CityPlot)
		{
			if (abPlotAvailable[eLoopCityPlot])
			{
				iValue = getCityIndexPlot(eLoopCityPlot)->calculatePotentialYield(YIELD_FOOD, NULL, false);

				if (iValue > iBestValue)
				{
					iBestValue = iValue;
					eBestPlot = eLoopCityPlot;
				}
			}
		}

		if (eBestPlot != CITY_HOME_PLOT)
		{
			iFoodCount += iBestValue;
			abPlotAvailable[eBestPlot] = false;
		}
		else
		{
			break;
		}

		iPopulation--;
	}

	if (iFoodCount < foodConsumption(iExtra))
	{
		return false;
	}

	return true;
}


int CvCityAI::AI_yieldValue(const EnumMap<YieldTypes, short>& em_iYields, bool bAvoidGrowth, bool bRemove, bool bIgnoreFood, bool bIgnoreGrowth, bool bIgnoreStarvation, bool bWorkerOptimization) const
{
	int iValue = 0;

	for (YieldTypes eYield = FIRST_YIELD; eYield < NUM_YIELD_TYPES; ++eYield)
	{
		int iAmount = em_iYields.get(eYield);
		if (iAmount != 0)
		{
			iValue +=  AI_estimateYieldValue(eYield, iAmount);
		}
	}

	return iValue;
}


int CvCityAI::AI_plotValue(const CvPlot* pPlot, bool bAvoidGrowth, bool bRemove, bool bIgnoreFood, bool bIgnoreGrowth, bool bIgnoreStarvation) const
{
	PROFILE_FUNC();

	EnumMap<YieldTypes, short> em_iYields;
	ImprovementTypes eCurrentImprovement;
	ImprovementTypes eFinalImprovement;
	int iYieldDiff;
	int iValue;
	int iI;
	int iTotalDiff;

	iValue = 0;
	iTotalDiff = 0;

	for (YieldTypes eYield = FIRST_YIELD; eYield < NUM_YIELD_TYPES; ++eYield)
	{
		em_iYields.set(eYield, pPlot->calculatePotentialYield(eYield, NULL, false));
	}

	eCurrentImprovement = pPlot->getImprovementType();
	eFinalImprovement = NO_IMPROVEMENT;

	if (eCurrentImprovement != NO_IMPROVEMENT)
	{
		eFinalImprovement = finalImprovementUpgrade(eCurrentImprovement);
	}

	int iYieldValue = (AI_yieldValue(em_iYields, bAvoidGrowth, bRemove, bIgnoreFood, bIgnoreGrowth, bIgnoreStarvation) * 100);
	if (eFinalImprovement != NO_IMPROVEMENT)
	{
		for (YieldTypes eYield = FIRST_YIELD; eYield < NUM_YIELD_TYPES; ++eYield)
		{
			iYieldDiff = (pPlot->calculateImprovementYieldChange(eFinalImprovement, eYield, getOwnerINLINE()) - pPlot->calculateImprovementYieldChange(eCurrentImprovement, eYield, getOwnerINLINE()));
			em_iYields.add(eYield, iYieldDiff);
		}
		int iFinalYieldValue = (AI_yieldValue(em_iYields, bAvoidGrowth, bRemove, bIgnoreFood, bIgnoreGrowth, bIgnoreStarvation) * 100);

		if (iFinalYieldValue > iYieldValue)
		{
			iYieldValue = (40 * iYieldValue + 60 * iFinalYieldValue) / 100;
		}
		else
		{
			iYieldValue = (60 * iYieldValue + 40 * iFinalYieldValue) / 100;
		}
	}
	// unless we are emph food (and also food not production)
	if (AI_getEmphasizeYieldCount(YIELD_FOOD) <= 0)
	{
		// if this plot is super bad (less than 2 food and less than combined 2 prod
		if (!AI_potentialPlot(em_iYields))
		{
			// undervalue it even more!
			iYieldValue /= 16;
		}
	}
	iValue += iYieldValue;

	if (eCurrentImprovement != NO_IMPROVEMENT)
	{
		if (pPlot->getBonusType() == NO_BONUS) // XXX double-check CvGame::doFeature that the checks are the same...
		{
			for (iI = 0; iI < GC.getNumBonusInfos(); iI++)
			{
					if (GC.getImprovementInfo(eCurrentImprovement).getImprovementBonusDiscoverRand(iI) > 0)
					{
						iValue += 35;
					}
				}
			}
		}

	if ((eCurrentImprovement != NO_IMPROVEMENT) && (GC.getImprovementInfo(pPlot->getImprovementType()).getImprovementUpgrade() != NO_IMPROVEMENT))
	{
		iValue += 200;
		int iUpgradeTime = (GC.getGameINLINE().getImprovementUpgradeTime(eCurrentImprovement));

		if (iUpgradeTime > 0) //assert this?
		{
			int iUpgradePenalty = (100 * (iUpgradeTime - pPlot->getUpgradeProgress()));
			iUpgradePenalty *= (iTotalDiff * 5);
			iUpgradePenalty /= branchless::max(1, GC.getGameSpeedInfo(GC.getGame().getGameSpeedType()).getGrowthPercent());
			iValue -= iUpgradePenalty;
		}
	}

	return iValue;
}


int CvCityAI::AI_experienceWeight() const
{
	return ((getProductionExperience() + getDomainFreeExperience(DOMAIN_SEA)) * 2);
}


int CvCityAI::AI_plotYieldValue(const CvPlot* pPlot, int* piYields) const
{
	FAssert(piYields != NULL);
	int iValue = 0;

	int iBestValue = 0;

	CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());
	for (int iJ = 0; iJ < NUM_YIELD_TYPES; iJ++)
	{
		YieldTypes eYield = (YieldTypes)iJ;

		if (piYields[eYield] > 0)
		{
			// TAC - AI More Food - koma13 - START
			//int iTempValue = (1 + piYields[eYield]) * kOwner.AI_yieldValue(eYield);
			int iTempValue = (1 + piYields[eYield]) * kOwner.AI_yieldValue(eYield, true, 1, true);
			// TAC - AI More Food - koma13 - END

			bool bImportant = false;

			if (pPlot->isBeingWorked())
			{
				if (pPlot->getYield(eYield) > 0)
				{
					iTempValue *= 2;
					bImportant = true;
				}
			}

			iValue += iTempValue;
			iBestValue = branchless::max(iBestValue, iTempValue);
		}
	}
	iValue += iBestValue * 2;

	return iValue;
}

// Improved worker AI provided by Blake - thank you!
void CvCityAI::AI_bestPlotBuild(const CvPlot* pPlot, int* piBestValue, BuildTypes* peBestBuild) const
{
	PROFILE_FUNC();
	CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());

	if (piBestValue != NULL)
	{
		*piBestValue = 0;
	}
	if (peBestBuild != NULL)
	{
		*peBestBuild = NO_BUILD;
	}

	if (pPlot->getWorkingCity() != this)
	{
		return;
	}

	FAssertMsg(pPlot->getOwnerINLINE() == getOwnerINLINE(), "pPlot must be owned by this city's owner");

	BuildTypes eForcedBuild = NO_BUILD;

	{	//If a worker is already building a build, force that Build.
		CLLNode<IDInfo>* pUnitNode;
		CvUnit* pLoopUnit;

		pUnitNode = pPlot->headUnitNode();

		while (pUnitNode != NULL)
		{
			pLoopUnit = pPlot->getUnitNodeLoop(pUnitNode);

			if (pLoopUnit != NULL && pLoopUnit->getBuildType() != NO_BUILD)
			{
				if (GC.getBuildInfo(pLoopUnit->getBuildType()).getImprovement() != NO_IMPROVEMENT)
				{
					eForcedBuild = pLoopUnit->getBuildType();
					break;
				}
			}
		}
	}

	int aiCurrentYields[NUM_YIELD_TYPES];
	for (int iI = 0; iI < NUM_YIELD_TYPES; iI++)
	{
		YieldTypes eYield = (YieldTypes)iI;
		aiCurrentYields[iI] = pPlot->calculateNatureYield(eYield, getTeam(), false);
		if (pPlot->getImprovementType() != NO_IMPROVEMENT)
		{
			aiCurrentYields[iI] += (pPlot->calculateImprovementYieldChange(pPlot->getImprovementType(), eYield, getOwnerINLINE(), false));
		}

		if (pPlot->getRouteType() != NO_ROUTE)
		{
			if (aiCurrentYields[iI] > 0)
			{
				aiCurrentYields[iI] += GC.getRouteInfo(pPlot->getRouteType()).getYieldChange(eYield);
			}
		}
		//Zero out particulary bad yields.
		if (aiCurrentYields[eYield] > 0)
		{
			if ((eYield == YIELD_FOOD) && aiCurrentYields[eYield] <= GLOBAL_DEFINE_FOOD_CONSUMPTION_PER_POPULATION)
			{
				aiCurrentYields[eYield] = 0;
			}
			// R&R, ray, AI builds Improvements wiser - START
			//else if (eYield != YIELD_FOOD)
			else if (eYield != YIELD_FOOD && eYield != YIELD_LUMBER && eYield != YIELD_FUR)
			// R&R, ray, AI builds Improvements wiser - END
			{
				if (aiCurrentYields[eYield] <= (kOwner.AI_getBestPlotYield(eYield) / 2))
				{
					aiCurrentYields[eYield] = 0;
				}
			}
		}
	}

	int iCurrentValue = AI_plotYieldValue(pPlot, aiCurrentYields);

	int iBestValue = 0;
	BuildTypes eBestBuild = NO_BUILD;

	int aiFinalYields[NUM_YIELD_TYPES];
	FeatureTypes eFeature = (FeatureTypes)pPlot->getFeatureType();
	ImprovementTypes eImprovement = pPlot->getImprovementType();

	bool bIgnoreFeature = true;
	if (eFeature != NO_FEATURE)
	{
		CvFeatureInfo& kFeature = GC.getFeatureInfo(eFeature);
		for (int iYield = 0; iYield < NUM_YIELD_TYPES; iYield++)
		{
			YieldTypes eYield = (YieldTypes)iYield;

			if (kFeature.getYieldChange(eYield) > 0)
			{
				int iYield = pPlot->calculateNatureYield(eYield, getTeam(), false);

				if (iYield > ((kOwner.AI_getBestPlotYield(eYield) * 2) / 3))
				{
					bIgnoreFeature = false;
					break;
				}
			}
		}

		if (pPlot->getBonusType() != NO_BONUS)
		{
			CvBonusInfo& kBonus = GC.getBonusInfo(pPlot->getBonusType());
			for (int iYield = 0; iYield < NUM_YIELD_TYPES; iYield++)
			{
				YieldTypes eYield = (YieldTypes)iYield;

				if (kBonus.getYieldChange(eYield) > 0)
				{
					if (kFeature.getYieldChange(eYield) < 0)
					{
						bIgnoreFeature = true;
						break;
					}
					else if (kBonus.isFeature(eFeature))
					{
						bIgnoreFeature = false;
					}
				}
			}
		}
	}

	// Casual: minimum forest and reforestation for human owners (Entwurf 6.5 points 1-3)
	const bool bCasualHuman = isHuman();
	// Casual: the forest minimum and reforestation apply only from size 3 (tiny cities need roads and farms first)
	const bool bCasualForestRules = bCasualHuman && getPopulation() >= CASUAL_FOREST_MIN_POP;
	// Casual: food first (Entwurf 5.7): with negative food a farm may take a forest and nothing is reforested
	const bool bCasualFoodNeeded = bCasualForestRules && foodDifference() < 0;
	bool bCasualForestPlot = false;
	bool bCasualClearAllowed = false;
	bool bCasualSpecialPlot = false;
	bool bCasualBelowMinForest = false;
	int iCasualReforestTarget = -1; // -1 not yet computed, 0 no, 1 yes
	if (bCasualForestRules)
	{
		const int iForest = CasualEconomy::countForestPlots(plot(), getOwnerINLINE()) - AI_casualPendingForestClears(pPlot);
		const int iMinForest = CasualEconomy::cityMinForestPlots(this); // Casual: capped by the land plots (islands)
		bCasualBelowMinForest = (iForest < iMinForest);
		bCasualForestPlot = CasualEconomy::isForestPlot(pPlot);
		if (bCasualForestPlot && iForest > iMinForest)
		{
			// above the minimum: special plots first, other plots only if the value rises by half
			bCasualSpecialPlot = casualIsSpecialForestBonus(pPlot);
			if (bCasualSpecialPlot)
			{
				bCasualClearAllowed = true;
			}
			else
			{
				const int iKeepValue = CasualEconomy::plotValue(pPlot, getOwnerINLINE(), NULL, true);
				const int iClearValue = CasualEconomy::plotValue(pPlot, getOwnerINLINE(), NULL, false);
				bCasualClearAllowed = (iClearValue > iKeepValue && iClearValue * 100 >= iKeepValue * CASUAL_CLEAR_GAIN_PERCENT);
			}
		}
	}

	for (int iI = 0; iI < GC.getNumBuildInfos(); iI++)
	{
		BuildTypes eBuild = (BuildTypes)iI;

		CvBuildInfo& kBuild = GC.getBuildInfo(eBuild);
		bool bValid = GET_PLAYER(getOwnerINLINE()).canBuild(pPlot, eBuild, true, true);

		if (bValid && eForcedBuild != NO_BUILD && eForcedBuild != eBuild)
		{
			CvBuildInfo& kForcedBuild = GC.getBuildInfo(eForcedBuild);

			if ((kBuild.getImprovement() != NO_IMPROVEMENT) && (kForcedBuild.getImprovement() != NO_IMPROVEMENT))
			{
				bValid = false;
			}
			else if ((kBuild.getRoute() != NO_ROUTE) && (kForcedBuild.getRoute() != NO_ROUTE))
			{
				bValid = false;
			}
			else if ((eFeature != NO_FEATURE) && kBuild.isFeatureRemove(eFeature) && kForcedBuild.isFeatureRemove(eFeature))
			{
				bValid = false;
			}
		}

		if (bValid)
		{
			bool bCaution = false;

			ImprovementTypes eImprovement = (ImprovementTypes)kBuild.getImprovement();
			RouteTypes eRoute = (RouteTypes)kBuild.getRoute();
			bool bRemoveFeature = false;
			if (eFeature != NO_FEATURE)
			{
				bRemoveFeature = kBuild.isFeatureRemove(eFeature);
			}

			for (int iYield = 0; iYield < NUM_YIELD_TYPES; iYield++)
			{
				YieldTypes eYield = (YieldTypes)iYield;
				aiFinalYields[eYield] = pPlot->getYieldWithBuild(eBuild, eYield, true);

				//Zero out particulary bad yields.
				if (aiFinalYields[eYield] > 0)
				{
					if ((eYield == YIELD_FOOD) && aiFinalYields[eYield] <= GLOBAL_DEFINE_FOOD_CONSUMPTION_PER_POPULATION)
					{
						aiFinalYields[eYield] = 0;
					}

					// R&R, ray, AI builds Improvements wiser - START
					//else if (eYield != YIELD_FOOD)
					else if (eYield != YIELD_FOOD && eYield != YIELD_LUMBER && eYield != YIELD_FUR)
					// R&R, ray, AI builds Improvements wiser - END
					{
						if (aiFinalYields[eYield] <= (kOwner.AI_getBestPlotYield(eYield) / 2))
						{
							aiFinalYields[eYield] = 0;
						}
					}
				}
			}

			int iValue = AI_plotYieldValue(pPlot, aiFinalYields);

			if (kBuild.getRoute() != NO_ROUTE)
			{
				//WTP, Nightinggale, Large Rivers - START
				if (GC.getRouteInfo((RouteTypes)kBuild.getRoute()).isGraphicalOnly())
				{
					// AI should not build "fake" routes as best build. They are meant for river crossings.
					// Allowing building them here means building IMPROVEMENT_RAFT_STATION without considering if there is anything of interest on the other side of the large river.
					// The AI can use MISSION_ROUTE_TO to make the river crossings while planning routes from city to city.
					bValid = false;
					// Casual: for human owners skip only this build; the break below ends the whole build loop
					// and so hides every later build (reforestation, drain ...) on plots next to large rivers
					if (bCasualHuman)
					{
						continue;
					}
					break;
				}
				//WTP, Nightinggale, Large Rivers - END

				if (pPlot->getCrumbs() > 0)
				{
					bool bValid = true;
					for (int i = 0; i < NUM_CARDINALDIRECTION_TYPES; ++i)
					{
						CvPlot* pLoopPlot = ::plotCardinalDirection(pPlot->getX_INLINE(), pPlot->getY_INLINE(), (CardinalDirectionTypes)i);
						if (pLoopPlot != NULL && pLoopPlot->getCrumbs() > 2 * pPlot->getCrumbs())
						{
							bValid = false;
							break;
						}
					}
					if (bValid)
					{
						iValue += 100;
					}
				}
			}

			if ((eFeature != NO_FEATURE) && bIgnoreFeature && (eImprovement != NO_IMPROVEMENT))
			{
				CvImprovementInfo& kImprovement = GC.getImprovementInfo(eImprovement);
				if (kImprovement.getFeatureMakesValid(eFeature))
				{
					iValue /= 2;
				}
				else if (bRemoveFeature)
				{
					iValue *= 2;
					if (pPlot->getBonusType() != NO_BONUS)
					{
						iValue *= 2;
					}
				}
			}

			// Casual: minimum forest and reforestation for human owners (Entwurf 6.5 points 1-3), from size 3
			if (bCasualForestRules)
			{
				if (bCasualForestPlot && bRemoveFeature)
				{
					// at or below the minimum (or no worthwhile gain): no build that removes the forest,
					// except a farm while the food is negative (food first)
					const bool bCasualFoodFarm = bCasualFoodNeeded && aiFinalYields[YIELD_FOOD] > aiCurrentYields[YIELD_FOOD];
					if (!bCasualClearAllowed && !bCasualFoodFarm)
					{
						continue;
					}
					if (bCasualSpecialPlot)
					{
						iValue = branchless::max(iValue, iCurrentValue + 1) + CASUAL_CLEAR_SPECIAL_VALUE;
					}
				}
				if (casualIsForestBuild(kBuild))
				{
					// reforestation only below the minimum, on the plot with the smallest profit; never while the
					// food is negative (farms first) or while the road to the capital is still missing (road first)
					if (!bCasualBelowMinForest || bCasualFoodNeeded)
					{
						continue;
					}
					const CvCity* pCasualRouteCity = AI_getRouteToCity();
					if (pCasualRouteCity != NULL && pCasualRouteCity == kOwner.getPrimaryCity())
					{
						continue;
					}
					if (iCasualReforestTarget < 0)
					{
						iCasualReforestTarget = AI_casualReforestTarget(pPlot) ? 1 : 0;
					}
					if (iCasualReforestTarget == 0)
					{
						continue;
					}
					iValue = branchless::max(iValue, iCurrentValue + 1) + CASUAL_REFOREST_VALUE;
				}
			}

			if (iValue > iCurrentValue)
			{
				if (bRemoveFeature)
				{
					bool bUnique = true;
					for (int i = 0; i < NUM_CITY_PLOTS; ++i)
					{
						CvPlot* pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), i);
						if (pLoopPlot != NULL && pLoopPlot != pPlot)
						{
							if (pLoopPlot->getFeatureType() == eFeature)
							{
								bUnique = false;
								break;
							}
						}
					}

					if (bUnique)
					{
						CvFeatureInfo& kFeature = GC.getFeatureInfo(eFeature);
						for (int iYield = 0; iYield < NUM_YIELD_TYPES; iYield++)
						{
							YieldTypes eYield = (YieldTypes)iYield;
							if (kFeature.getYieldChange(eYield) > 0)
							{
								int iBestYield = 0;
								CvPlot* pBestYieldPlot = kOwner.AI_getBestWorkedYieldPlot(eYield);
								if (pBestYieldPlot != NULL)
								{
									iBestYield = branchless::max(iBestYield, pBestYieldPlot->calculateBestNatureYield(eYield, getTeam()));
								}

								pBestYieldPlot = kOwner.AI_getBestUnworkedYieldPlot(eYield);
								if (pBestYieldPlot != NULL)
								{
									iBestYield = branchless::max(iBestYield, pBestYieldPlot->calculateBestNatureYield(eYield, getTeam()));
								}

								if (pPlot->calculateBestNatureYield(eYield, getTeam()) >= iBestYield)
								{
									iValue *= 75;
									iValue /= 100;
								}
							}
						}
					}
				}

				if (iValue > iCurrentValue)
				{
					if (!isHuman())
					{
						if (eImprovement != NO_IMPROVEMENT)
						{
							iValue *= branchless::max(0, (GC.getLeaderHeadInfo(getPersonalityType()).getImprovementWeightModifier(eImprovement) + 100));
							iValue /= 100;
						}
					}

					if (eFeature != NO_FEATURE)
					{
						if (kBuild.isFeatureRemove(eFeature))
						{
							CvCity* pCity = NULL;
							for (int iYield = 0; iYield < NUM_YIELD_TYPES; ++iYield)
							{
								YieldTypes eYield = (YieldTypes) iYield;
								if (GC.getYieldInfo(eYield).isCargo())
								{
									iValue += pPlot->getFeatureYield(eBuild, eYield, getTeam(), &pCity) * 2;
								}
							}
							FAssert(pCity == this);
							//XXX update this once chops are saner (likely the chop yield type is defined)

							if (pPlot->getBonusType() != NO_BONUS)
							{
								iValue /= 2;
								//XXX Traditionally in Col, removing a feature destroys the bonus.
							}
						}
					}

					if (eBuild == eForcedBuild)
					{
						iValue *= 125;
						iValue /= 100;
					}

					if (iValue > iBestValue)
					{
						iBestValue = iValue;
						eBestBuild = eBuild;
					}
				}
			}
		}
	}

	if (eBestBuild != NO_BUILD)
	{
		CvBuildInfo& kBestBuild = GC.getBuildInfo(eBestBuild);
		if (eFeature != NO_FEATURE)
		{
			if (kBestBuild.isFeatureRemove(eFeature))
			{
				int iBestTime = kBestBuild.getTime();

				for (int iBuild = 0; iBuild < GC.getNumBuildInfos(); ++iBuild)
				{
					CvBuildInfo& kLoopBuild = GC.getBuildInfo((BuildTypes)iBuild);
					if (kLoopBuild.isFeatureRemove(eFeature))
					{
						if (kLoopBuild.getTime() < iBestTime)
						{
							eBestBuild = (BuildTypes)iBuild;
							iBestTime = kLoopBuild.getTime();
						}
					}
				}
			}
		}
	}

	if (eBestBuild != NO_BUILD)
	{
		FAssertMsg(iBestValue > 0, "iBestValue is expected to be greater than 0");

		if (piBestValue != NULL)
		{
			*piBestValue = iBestValue;
		}
		if (peBestBuild != NULL)
		{
			*peBestBuild = eBestBuild;
		}
	}
}

int CvCityAI::AI_cityValue() const
{

	AreaAITypes eAreaAI = area()->getAreaAIType(getTeam());
    if ((eAreaAI == AREAAI_OFFENSIVE) || (eAreaAI == AREAAI_MASSING) || (eAreaAI == AREAAI_DEFENSIVE))
    {
        return 0;
    }

	int iValue = 0;

	iValue += getYieldRate(YIELD_BELLS);
	iValue += getYieldRate(YIELD_CULTURE);
	iValue += getYieldRate(YIELD_HAMMERS);

	return iValue;
}

int CvCityAI::AI_calculateCulturePressure() const
{
	int iValue = 0;
	for (int iI = 0; iI < NUM_CITY_PLOTS; iI++)
	{
		CvPlot* pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), iI);
		if (pLoopPlot != NULL)
		{
			if (pLoopPlot->getOwnerINLINE() == NO_PLAYER)
			{
			iValue++;
			}
			else
			{
				int iTempValue = pLoopPlot->calculateCulturePercent(getOwnerINLINE());
				if (iTempValue == 100)
				{
					//do nothing
				}
				else if ((iTempValue == 0) || (iTempValue > 75))
				{
					iValue++;
				}
				else
				{
					iTempValue = (100 - iTempValue);
					FAssert(iTempValue > 0);
					FAssert(iTempValue <= 100);

					if (iI != CITY_HOME_PLOT)
					{
						iTempValue *= 4;
						iTempValue /= NUM_CITY_PLOTS;
					}

					if ((iTempValue > 80) && (pLoopPlot->getOwnerINLINE() == getID()))
					{
						//captured territory special case
						iTempValue *= (100 - iTempValue);
						iTempValue /= 100;
					}

					if (pLoopPlot->getTeam() == getTeam())
					{
						iTempValue /= 2;
					}
					else
					{
						iTempValue *= 2;
					}

					iValue += iTempValue;
				}
			}
		}
	}

	return iValue;
}

int CvCityAI::AI_calculateWaterWorldPercent() const
{
	int iI;
	int iWaterPercent = 0;
	int iTeamCityCount = 0;
	int iOtherCityCount = 0;
	for (iI = 0; iI < MAX_TEAMS; iI++)
	{
		if (GET_TEAM((TeamTypes)iI).isAlive())
		{
			if (iI == getTeam())
			{
				iTeamCityCount += GET_TEAM((TeamTypes)iI).countNumCitiesByArea(area());
			}
			else
			{
				iOtherCityCount += GET_TEAM((TeamTypes)iI).countNumCitiesByArea(area());
			}
		}
	}

	if (iOtherCityCount == 0)
	{
		iWaterPercent = 100;
	}
	else
	{
		iWaterPercent = 100 - ((iTeamCityCount + iOtherCityCount) * 100) / branchless::max(1, (GC.getGame().getNumCities()));
	}

	iWaterPercent *= 50;
	iWaterPercent /= 100;

	iWaterPercent += (50 * (2 + iTeamCityCount)) / (2 + iTeamCityCount + iOtherCityCount);

	iWaterPercent = branchless::max(1, iWaterPercent);

	return iWaterPercent;
}

//Please note, takes the yield multiplied by 100
int CvCityAI::AI_getYieldMagicValue(const int* piYieldsTimes100) const
{
	FAssert(piYieldsTimes100 != NULL);

	int iPopEats = GLOBAL_DEFINE_FOOD_CONSUMPTION_PER_POPULATION;
	iPopEats *= 100;

	int iValue = (piYieldsTimes100[YIELD_FOOD] * 100 - iPopEats * 102);
	iValue /= 100;
	return iValue;
}

//The magic value is basically "Look at this plot, is it worth working"
//-50 or lower means the plot is worthless in a "workers kill yourself" kind of way.
//-50 to -1 means the plot isn't worth growing to work - might be okay with emphasize though.
//Between 0 and 50 means it is marginal.
//50-100 means it's okay.
//Above 100 means it's definitely decent - seriously question ever not working it.
//This function deliberately doesn't use emphasize settings.
int CvCityAI::AI_getPlotMagicValue(const CvPlot* pPlot, bool bWorkerOptimization) const
{
	int aiYields[NUM_YIELD_TYPES];
	ImprovementTypes eCurrentImprovement;
	ImprovementTypes eFinalImprovement;
	int iI;
	int iYieldDiff;

	FAssert(pPlot != NULL);

	for (iI = 0; iI < NUM_YIELD_TYPES; iI++)
	{
		if ((bWorkerOptimization) && (pPlot->getWorkingCity() == this) && (AI_getBestBuild(getCityPlotIndex(pPlot)) != NO_BUILD))
		{
			aiYields[iI] = pPlot->getYieldWithBuild(AI_getBestBuild(getCityPlotIndex(pPlot)), (YieldTypes)iI, true);
		}
		else
		{
			aiYields[iI] = pPlot->calculatePotentialYield((YieldTypes)iI, NULL, false) * 100;
		}
	}

	eCurrentImprovement = pPlot->getImprovementType();

	if (eCurrentImprovement != NO_IMPROVEMENT)
	{
		eFinalImprovement = finalImprovementUpgrade(eCurrentImprovement);

		if ((eFinalImprovement != NO_IMPROVEMENT) && (eFinalImprovement != eCurrentImprovement))
		{
			for (iI = 0; iI < NUM_YIELD_TYPES; iI++)
			{
				iYieldDiff = 100 * pPlot->calculateImprovementYieldChange(eFinalImprovement, ((YieldTypes)iI), getOwnerINLINE());
				iYieldDiff -= 100 * pPlot->calculateImprovementYieldChange(eCurrentImprovement, ((YieldTypes)iI), getOwnerINLINE());
				aiYields[iI] += iYieldDiff / 2;
			}
		}
	}

	return AI_getYieldMagicValue(aiYields);
}

//useful for deciding whether or not to grow... or whether the city needs terrain
//improvement.
int CvCityAI::AI_countGoodTiles(bool bUnworkedOnly, int iThreshold, bool bWorkerOptimization) const
{
	CvPlot* pLoopPlot;
	int iI;
	int iCount;

	iCount = 0;
	for (iI = 0; iI < NUM_CITY_PLOTS; iI++)
	{
		pLoopPlot = plotCity(getX_INLINE(),getY_INLINE(), iI);
		if ((iI != CITY_HOME_PLOT) && (pLoopPlot != NULL))
		{
			if (pLoopPlot->getWorkingCity() == this)
			{
				if (!bUnworkedOnly || !(pLoopPlot->isBeingWorked()))
				{
					if (AI_getPlotMagicValue(pLoopPlot) > iThreshold)
					{
						iCount++;
					}
				}
			}
		}
	}
	return iCount;
}

int CvCityAI::AI_calculateTargetCulturePerTurn()
{
	return 1;
}

// +1/+3/+5 plot based on base food yield (1/2/3)
// +4 if being worked.
// +4 if a bonus.
// Unworked ocean ranks very lowly. Unworked lake ranks at 3. Worked lake at 7.
// Worked bonus in ocean ranks at like 11
int CvCityAI::AI_buildingSpecialYieldChangeValue(BuildingTypes eBuilding, YieldTypes eYield) const
{
	int iI;
	CvPlot* pLoopPlot;
	int iValue = 0;
	CvBuildingInfo& kBuilding = GC.getBuildingInfo(eBuilding);
	int iWorkedCount = 0;

	int iYieldChange = kBuilding.getSeaPlotYieldChange(eYield);
	if (iYieldChange > 0)
	{
		int iWaterCount = 0;
		for (iI = 0; iI < NUM_CITY_PLOTS; iI++)
		{
			if (iI != CITY_HOME_PLOT)
			{
				pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), iI);
				if ((pLoopPlot != NULL) && (pLoopPlot->getWorkingCity() == this))
				{
					if (pLoopPlot->isWater())
					{
						iWaterCount++;
						int iFood = pLoopPlot->calculatePotentialYield(YIELD_FOOD, NULL, false);
						iFood += (eYield == YIELD_FOOD) ? iYieldChange : 0;

						iValue += branchless::max(0, iFood * 2 - 1);
						if (pLoopPlot->isBeingWorked())
						{
							iValue += 4;
							iWorkedCount++;
						}
						iValue += ((pLoopPlot->getBonusType() != NO_BONUS) ? 8 : 0);
					}
				}
			}
		}
	}
	if (iWorkedCount == 0)
	{
		if (getPopulation() > 2)
		{
			iValue /= 2;
		}
	}

	return iValue;
}

int CvCityAI::AI_countNumBonuses(BonusTypes eBonus, bool bIncludeOurs, bool bIncludeNeutral, int iOtherCultureThreshold, bool bLand, bool bWater) const
{
	CvPlot* pLoopPlot;
	BonusTypes eLoopBonus;
	int iI;
	int iCount = 0;
	for (iI = 0; iI < NUM_CITY_PLOTS; iI++)
	{
		pLoopPlot = plotCity(getX_INLINE(), getY_INLINE(), iI);
		if (pLoopPlot != NULL)
		{
			if ((pLoopPlot->area() == area()) || (bWater && pLoopPlot->isWater()))
			{
				eLoopBonus = pLoopPlot->getBonusType();
				if (eLoopBonus != NO_BONUS)
				{
					if ((eBonus == NO_BONUS) || (eBonus == eLoopBonus))
					{
						if (bIncludeOurs && (pLoopPlot->getOwnerINLINE() == getOwnerINLINE()) && (pLoopPlot->getWorkingCity() == this))
						{
							iCount++;
						}
						else if (bIncludeNeutral && (!pLoopPlot->isOwned()))
						{
							iCount++;
						}
						else if ((iOtherCultureThreshold > 0) && (pLoopPlot->isOwned() && (pLoopPlot->getOwnerINLINE() != getOwnerINLINE())))
						{
							if ((pLoopPlot->getCulture(pLoopPlot->getOwnerINLINE()) - pLoopPlot->getCulture(getOwnerINLINE())) < iOtherCultureThreshold)
							{
								iCount++;
							}
						}
					}
				}
			}
		}
	}


	return iCount;

}

int CvCityAI::AI_playerCloseness(PlayerTypes eIndex, int iMaxDistance) const
{
	FAssert(GET_PLAYER(eIndex).isAlive());
	FAssert(eIndex != getID());

	if ((m_iCachePlayerClosenessTurn != GC.getGame().getGameTurn())
		|| (m_iCachePlayerClosenessDistance != iMaxDistance))
	{
		AI_cachePlayerCloseness(iMaxDistance);
	}

	return m_em_iPlayerCloseness.get(eIndex);
}

void CvCityAI::AI_cachePlayerCloseness(int iMaxDistance) const
{
	PROFILE_FUNC();
	CvCity* pLoopCity;
	int iI;
	int iLoop;
	int iValue;
	int iTempValue;
	int iBestValue;

	for (iI = 0; iI < MAX_PLAYERS; iI++)
	{
		if (GET_PLAYER((PlayerTypes)iI).isAlive() &&
			((GET_TEAM(getTeam()).isHasMet(GET_PLAYER((PlayerTypes)iI).getTeam()))))
		{
			iValue = 0;
			iBestValue = 0;
			for (pLoopCity = GET_PLAYER((PlayerTypes)iI).firstCity(&iLoop); pLoopCity != NULL; pLoopCity = GET_PLAYER((PlayerTypes)iI).nextCity(&iLoop))
			{
				int iDistance = stepDistance(getX_INLINE(), getY_INLINE(), pLoopCity->getX_INLINE(), pLoopCity->getY_INLINE());
				if (area() != pLoopCity->area())
				{
					iDistance += 1;
					iDistance /= 2;
				}
				if (iDistance <= iMaxDistance)
				{
					if (getArea() == pLoopCity->getArea())
					{
						int iPathDistance = GC.getMap().calculatePathDistance(plot(), pLoopCity->plot());
						if (iPathDistance > 0)
						{
							iDistance = iPathDistance;
						}
						else
						{

						}
					}
					if (iDistance <= iMaxDistance)
					{
						// TAC - AI City Defense - koma13 - START
						// Weight by population of both cities, not just pop of other city
						//iTempValue = 20 + 2*pLoopCity->getPopulation();
						iTempValue = 20 + pLoopCity->getPopulation() + getPopulation();

						iTempValue *= (1 + (iMaxDistance - iDistance));
						iTempValue /= (1 + iMaxDistance);
						// TAC - AI City Defense - koma13 - END

						//reduce for small islands.
						int iAreaCityCount = pLoopCity->area()->getNumCities();
						iTempValue *= branchless::min(iAreaCityCount, 5);
						iTempValue /= 5;
						if (iAreaCityCount < 3)
						{
							iTempValue /= 2;
						}

						iValue += iTempValue;
						iBestValue = branchless::max(iBestValue, iTempValue);
					}
				}
			}
			(const_cast <CvCityAI*> (this))->m_em_iPlayerCloseness.set((PlayerTypes)iI,(iBestValue + iValue / 4));
		}
	}

	// Casual: filled by the interface of one machine it does not count as this turn's value
	m_iCachePlayerClosenessTurn = CxDesyncMonitor::isCurrentlySync() ? GC.getGame().getGameTurn() : -1;
	m_iCachePlayerClosenessDistance = iMaxDistance;
}

int CvCityAI::AI_cityThreat(bool bDangerPercent) const
{
	PROFILE_FUNC();
	int iValue = 0;

	for (int iI = 0; iI < MAX_PLAYERS; iI++)
	{
		if ((iI != getOwnerINLINE()) && GET_PLAYER((PlayerTypes)iI).isAlive())
		{
			int iTempValue = AI_playerCloseness((PlayerTypes)iI, 5);

			// TAC - AI City Defense - koma13 - START
			if (iTempValue > 0)
			{
				if (atWar(getTeam(), GET_PLAYER((PlayerTypes)iI).getTeam()))
				{
					iTempValue *= 300;
				}
/************************************************************************************************/
/* BETTER_BTS_AI_MOD                      01/04/09                                jdog5000      */
/*                                                                                              */
/* War tactics AI                                                                               */
/************************************************************************************************/
				// Beef up border security before starting war, but not too much
				else if ( GET_TEAM(getTeam()).AI_getWarPlan(GET_PLAYER((PlayerTypes)iI).getTeam()) != NO_WARPLAN )
				{
					iTempValue *= 180;
				}
				// Extra trust of Vassals, regardless of relations
//				else if ( GET_TEAM(GET_PLAYER((PlayerTypes)iI).getTeam()).isVassal(getTeam()) )
//				{
//					iTempValue *= 30;
//				}
/************************************************************************************************/
/* BETTER_BTS_AI_MOD                       END                                                  */
/************************************************************************************************/
				else
				{
					switch (GET_PLAYER(getOwnerINLINE()).AI_getAttitude((PlayerTypes)iI))
					{
					case ATTITUDE_FURIOUS:
						iTempValue *= 180;
						break;

					case ATTITUDE_ANNOYED:
						iTempValue *= 130;
						break;

					case ATTITUDE_CAUTIOUS:
						iTempValue *= 100;
						break;

					case ATTITUDE_PLEASED:
						iTempValue *= 50;
						break;

					case ATTITUDE_FRIENDLY:
						iTempValue *= 20;
						break;

					default:
						FAssert(false);
						break;
					}
				}

				iTempValue /= 100;
				iValue += iTempValue;
			}
			// TAC - AI City Defense - koma13 - END
		}
	}

	if (isCoastal(GC.getMIN_WATER_SIZE_FOR_OCEAN()))
	{
		iValue += 6;
	}

	iValue += 2 * GET_PLAYER(getOwnerINLINE()).AI_getPlotDanger(plot(), 3, false);

	return iValue;
}

//Workers have/needed is not intended to be a strict
//target but rather an indication.
//if needed is at least 1 that means a worker
//will be doing something useful
int CvCityAI::AI_getWorkersHave() const
{
	return m_iWorkersHave;
}

int CvCityAI::AI_getWorkersNeeded() const
{
	return m_iWorkersNeeded;
}

void CvCityAI::AI_changeWorkersHave(int iChange)
{
	m_iWorkersHave += iChange;
	m_iWorkersHave = branchless::max(0, m_iWorkersHave);
}

//This needs to be serialized for human workers.
void CvCityAI::AI_updateWorkersNeededHere()
{
	CvPlot* pLoopPlot;

	int iWorkedUnimprovedCount = 0;
	int iUnimprovedBonusCount = 0;

	int iValue = 0;

	FOREACH(CityPlot)
	{
		pLoopPlot = getCityIndexPlot(eLoopCityPlot);

		if (NULL != pLoopPlot && pLoopPlot->getWorkingCity() == this)
		{
			if (pLoopPlot->getArea() == getArea())
			{
				if (eLoopCityPlot != CITY_HOME_PLOT)
				{
					if (AI_getBestBuild(eLoopCityPlot) != NO_BUILD)
					{
						if (pLoopPlot->isBeingWorked())
						{
							iValue += 40;
							if (pLoopPlot->getBonusType() != NO_BONUS)
							{
								iValue += 60;
							}
						}
						else
						{
							if (pLoopPlot->getBonusType() != NO_BONUS)
							{
								iValue += 50;
							}
						}
					}
				}
			}
		}
	}

	if (iValue == 0)
	{
		m_iWorkersNeeded = 0;
	}
	else
	{
		m_iWorkersNeeded = branchless::max(1, iValue / 100);
	}
}

BuildingTypes CvCityAI::AI_bestAdvancedStartBuilding(int iPass) const
{
	return AI_bestBuildingThreshold(0, 0, branchless::max(0, 20 - iPass * 5));
}

void CvCityAI::AI_educateStudent(int iUnitId)
{
	CvPlayerAI& kOwner = GET_PLAYER(getOwnerINLINE());
	UnitTypes eBestUnit = NO_UNIT;
	int iBestValue = 0;
	for (UnitTypes eLoopUnit = FIRST_UNIT; eLoopUnit < NUM_UNIT_TYPES; ++eLoopUnit)
	{
		int iTuition = getSpecialistTuition(eLoopUnit);
		if (GET_PLAYER(getOwnerINLINE()).getGold() >= iTuition && iTuition >= 0)
		{
			const CvUnitInfo& kUnit = GC.getUnitInfo(eLoopUnit);

			const UnitClassTypes eUnitClassType = kUnit.getUnitClassType(); // R&R, ray, changed

			int iValue = 50;

			int iNeeded = kOwner.AI_getNumCityUnitsNeeded(eLoopUnit);
			int iHave = kOwner.getUnitClassCount(eUnitClassType); // R&R, ray, changed

			if (iNeeded < iHave)
			{
				iValue += 100 + 50 * (iNeeded - iHave);

				iValue *= 100 + kUnit.getYieldModifier(YIELD_BELLS);
				iValue /= 100;

				iValue *= 100 + (3 * kUnit.getYieldModifier(YIELD_HAMMERS) / 2);
				iValue /= 100;
			}
			else
			{
				ProfessionTypes eIdealProfession = kOwner.AI_idealProfessionForUnit(eLoopUnit);
				if (eIdealProfession != NO_PROFESSION)
				{
					// R&R, ray , MYCP partially based on code of Aymerick - START
					YieldTypes eYieldProducedType = (YieldTypes)GC.getProfessionInfo(eIdealProfession).getYieldsProduced(0);
					// R&R, ray , MYCP partially based on code of Aymerick - END
					if (eYieldProducedType != NO_YIELD)
					{
						if (eYieldProducedType == YIELD_FOOD)
						{
							iValue *= 2; // R&R, ray, changed
						}
					}
				}
			}

			iValue *= 40 + GC.getGameINLINE().getSorenRandNum(60, "AI best educate unit");

			// TAC - AI Military Buildup - koma13 - START
			if ((iTuition == 0) || !kOwner.AI_isStrategy(STRATEGY_MILITARY_BUILDUP))
			{
				if (iValue > iBestValue)
				{
					iBestValue = iValue;
					eBestUnit = eLoopUnit;
				}
			}
			// TAC - AI Military Buildup - koma13 - END
		}
	}

	if (eBestUnit != NO_UNIT)
	{
		educateStudent(iUnitId, eBestUnit);
	}
}

//This suppresses certain checks to all the workforce allocation algorithm to run
//more smoothly (ignore time-consuming checks and swaps)
void CvCityAI::AI_setWorkforceHack(bool bNewValue)
{
	m_iWorkforceHack += (bNewValue ? 1 : -1);
}

bool CvCityAI::AI_isWorkforceHack() const
{
	return (m_iWorkforceHack > 0);
}


bool CvCityAI::AI_isMajorCity() const
{
	for (int iYield = 0; iYield < NUM_YIELD_TYPES; iYield++)
	{
		if (AI_getYieldAdvantage((YieldTypes)iYield) >= 100)
		{
			return true;
		}
	}

	CvPlayer& kOwner = GET_PLAYER(getOwnerINLINE());
	int iHigherPopulationCount = 0;

	int iLoop;
	for (CvCity* pLoopCity = kOwner.firstCity(&iLoop); pLoopCity != NULL; pLoopCity = kOwner.nextCity(&iLoop))
	{
		if (pLoopCity != this)
		{
			if (pLoopCity->getPopulation() > getPopulation())
			{
				iHigherPopulationCount++;
			}
			else if (pLoopCity->getPopulation() == getPopulation())
			{
				if (pLoopCity->getGameTurnAcquired() < getGameTurnAcquired())
				{
					iHigherPopulationCount++;
				}
			}
		}
	}

	if (100 * iHigherPopulationCount / kOwner.getNumCities() <= 20)
	{
		return true;
	}

	return false;
}


// Choose the yield with the highest export value for the city plot
// TODO: Extend this by considering deficit input yields for slotworkers
void CvCityAI::AI_assignCityPlot()
{
	// Natives are not supported yet
	if (isNative())
		return;

	// WTP, ray, check to not override settings of Human Player - START
	if (isHuman() && getPreferredYieldAtCityPlot() != NO_YIELD)
	{
		return;
	}
	// WTP, ray, check to not override settings of Human Player - END

	int iBestValue = 0;
	YieldTypes eBestYield = NO_YIELD;

	const CvPlayerAI& kPlayer = GET_PLAYER(getOwnerINLINE());

	for (YieldTypes eYield = FIRST_YIELD; eYield < NUM_YIELD_TYPES; ++eYield)
	{
		const int iYield = plot()->calculatePotentialCityYield(eYield, this);

		if (iYield > 0)
		{
			const int iValue = kPlayer.AI_getYieldBestExportPrice(eYield) * iYield;

			if (iValue > iBestValue)
			{
				iBestValue = iValue;
				eBestYield = eYield;
			}

		}
	}

	if (eBestYield != NO_YIELD)
	{
		setPreferredYieldAtCityPlot(eBestYield);
	}
}

// Mostly a stub that returns the max reasonable turns for AI transports
int CvCityAI::AI_getTransportMaxTurns(UnitClassTypes eUnitClassType) const
{
	static const int COASTAL_ROUTE_MAX_TURNS = 5;
	if (eUnitClassType == UNITCLASS_SMALL_COASTAL_SHIP)
		return COASTAL_ROUTE_MAX_TURNS;
	return -1;
}

//
//
//
void CvCityAI::read(FDataStreamBase* pStream)
{
	CvSavegameReaderBase readerbase(pStream);
	CvSavegameReader reader(readerbase);

	read(reader);
}

void CvCityAI::write(FDataStreamBase* pStream)
{
	CvSavegameWriterBase writerbase(pStream);
	CvSavegameWriter writer(writerbase);
	write(writer);
	writerbase.WriteFile();
}

void CvCityAI::AI_doSettlerProfessionCheat()
{
	CvPlayer& kOwner = GET_PLAYER(getOwnerINLINE());

	if (!kOwner.is(CIV_CATEGORY_COLONIAL) || kOwner.isHuman() || getPopulation() <= 3)
		return;

	// Hackish way to cache this compution
	static ProfessionTypes eSettlerProfession = NO_PROFESSION;

	if (eSettlerProfession == NO_PROFESSION)
	{
		for (ProfessionTypes eProfession = FIRST_PROFESSION; eProfession < NUM_PROFESSION_TYPES; ++eProfession)
		{
			const CvProfessionInfo& kProfession = GC.getProfessionInfo(eProfession);

			if (kProfession.canFound() && GC.getCivilizationInfo(kOwner.getCivilizationType()).isValidProfession(eProfession))
			{
				eSettlerProfession = eProfession;
				break;
			}
		}
	}

	if (eSettlerProfession == NO_PROFESSION)
		return;

	//make sure all equipment is available
	if (kOwner.hasContentsYieldEquipmentAmount(eSettlerProfession))
	{
		const CvPlayerAI& king = *kOwner.getParentPlayer();
		for (YieldTypes eYieldType = FIRST_YIELD; eYieldType < NUM_YIELD_TYPES; ++eYieldType)
		{
			const int iYieldRequired = kOwner.getYieldEquipmentAmount(eSettlerProfession, eYieldType);
			const int iYieldsStoredInCity = getYieldStored(eYieldType);

			const int iMissing = iYieldRequired - iYieldsStoredInCity;

			//WTP, ray, Settler Professsion - START
			if (iMissing > iYieldsStoredInCity)
			{
				// we check the required Yields for AI so it can equip Settlers
				const int iYieldAmountToBeAdded = iMissing - iYieldsStoredInCity;

				//I explicitly use Europe Sell Price because Europe Buy Price would be too expensive.
				const int iPriceSettlerYieldPrice = iYieldAmountToBeAdded * king.getYieldSellPrice(eYieldType);

				// we give Yields required for a little gold
				if (kOwner.getGold() > iPriceSettlerYieldPrice)
				{
					changeYieldStored(eYieldType, iYieldAmountToBeAdded);
					kOwner.changeGold(-iPriceSettlerYieldPrice);
				}
			}
			//WTP, ray, Settler Professsion - END
		}
	}
}

// Optimized version of the vanilla (though heavily modified) canHaveProfession that only supports citizens (plot/slot workers)
// Since we don't have to deal with outdoor professions, we can skip many unnecessary checks
bool CvCityAI::canHaveCitizenProfession(const CvUnit& kUnit, ProfessionTypes eProfession, bool bBumpOther) const
{
	FAssert(eProfession != NO_PROFESSION);

	if (GC.getUnitInfo(kUnit.getUnitType()).getProfessionsNotAllowed(eProfession))
	{
		return false;
	}

	const CvPlayer& kOwner = GET_PLAYER(getOwnerINLINE());

	if (!kOwner.isProfessionValid(eProfession, kUnit.getUnitType()))
	{
		return false;
	}

	const CvProfessionInfo& kNewProfession = GC.getProfessionInfo(eProfession);

	// R&R, ray , MYCP partially based on code of Aymerick - START
	// TODO: Can we replace this with a check against PROFESSION_STUDENT?
	for (int i = 0; i < kNewProfession.getNumYieldsProduced(); i++)
	{
		if (kNewProfession.getYieldsProduced(i) == YIELD_EDUCATION)
		{
			if (kUnit.getUnitInfo().getStudentWeight() <= 0)
			{
				return false;
			}
		}
	}

	//check if special building has been built
	if (kNewProfession.getSpecialBuilding() != NO_SPECIALBUILDING)
	{
		if (getProfessionOutput(eProfession, &kUnit) <= 0)
		{
			return false;
		}
	}

	// check against building max
	if (!bBumpOther)
	{
		if (!isAvailableProfessionSlot(eProfession, &kUnit))
		{
			return false;
		}
	}

	// Special case that checks if the unit can transition from an outdoor
	// profession to being a citizen
	if (kUnit.isOnMap())
	{
		if (!kUnit.canJoinCity(plot()))
		{
			return false;
		}
	}
	return true;
}

// ---------------------------------------------------------------------------------
// Casual: automation for human cities (docs/casual/ENTWURF-1.0.md 6.2, 6.3, 6.5).
// Every rule below only runs for human owners; AI players, natives and the king keep the old code.
// No randomness is used here.

// Casual: called under jobMutex at the start of AI_assignWorkingPlots (CasualEconomy uses lazily filled static tables).
void CvCityAI::AI_casualUpdateCitizenRules()
{
	m_bCasualCitizenRules = false;
	if (!isHuman())
	{
		return;
	}
	const CasualRoleTypes eRole = CasualEconomy::getCityRole(this);
	if (eRole == NO_CASUAL_ROLE)
	{
		return;
	}

	for (int iYield = 0; iYield < NUM_YIELD_TYPES; ++iYield)
	{
		m_abCasualRoleYield[iYield] = false;
	}

	// goods of the role: main good, its processed good and the inputs of the role buildings
	YieldTypes eMainYield = NO_YIELD;
	CasualEconomy::suggestRole(this, &eMainYield);
	if (eMainYield > NO_YIELD && eMainYield < NUM_YIELD_TYPES)
	{
		m_abCasualRoleYield[eMainYield] = true;
		const YieldTypes eProcessed = CasualEconomy::processedYield(eMainYield);
		if (eProcessed > NO_YIELD && eProcessed < NUM_YIELD_TYPES)
		{
			m_abCasualRoleYield[eProcessed] = true;
		}
	}

	// Casual: values in one unit (gold x100) for every good, filled here under jobMutex (rules 2-5).
	// Produced goods: value incl. processing; consumed goods: own market price, so that a processor with
	// covered input earns output - raw price > 0. Hammers count like tools (one hammer saves about one tool
	// of building cost). Other non-cargo yields keep the old estimate (-1).
	for (int iYield = 0; iYield < NUM_YIELD_TYPES; ++iYield)
	{
		const YieldTypes eYield = (YieldTypes)iYield;
		m_aiCasualOutputValue[iYield] = -1;
		m_aiCasualInputValue[iYield] = -1;
		if (eYield == YIELD_HAMMERS)
		{
			m_aiCasualOutputValue[iYield] = CasualEconomy::yieldValue(YIELD_TOOLS);
		}
		else if (GC.getYieldInfo(eYield).isCargo())
		{
			m_aiCasualOutputValue[iYield] = CasualEconomy::yieldValue(eYield);
			m_aiCasualInputValue[iYield] = CasualEconomy::marketValue(eYield);
		}
	}

	// Casual: keep the tools while the build queue or a buildable building of the role list needs them
	const CvCivilizationInfo& kCiv = GC.getCivilizationInfo(getCivilizationType());
	const int iNumBuildings = CasualEconomy::roleBuildingCount(eRole, eMainYield, this);
	int iToolsNeeded = 0;
	if (isProduction())
	{
		const int iProductionTools = getProductionNeeded(YIELD_TOOLS); // MAX_INT if nothing is produced
		if (iProductionTools > 0 && iProductionTools < MAX_INT)
		{
			iToolsNeeded = iProductionTools;
		}
	}
	for (int i = 0; i < iNumBuildings; ++i)
	{
		const BuildingClassTypes eClass = CasualEconomy::roleBuilding(eRole, eMainYield, i, this);
		if (eClass == NO_BUILDINGCLASS)
		{
			continue;
		}
		const BuildingTypes eBuilding = kCiv.getCivilizationBuildings(eClass);
		if (eBuilding == NO_BUILDING)
		{
			continue;
		}
		if (!isHasConceptualBuilding(eBuilding) && canConstruct(eBuilding))
		{
			iToolsNeeded = std::max(iToolsNeeded, getYieldProductionNeeded(eBuilding, YIELD_TOOLS));
		}
		const int iSpecial = GC.getBuildingInfo(eBuilding).getSpecialBuildingType();
		if (iSpecial == NO_SPECIALBUILDING)
		{
			continue;
		}
		for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
		{
			const CvProfessionInfo& kProfession = GC.getProfessionInfo((ProfessionTypes)iProf);
			// Casual 0.23: not the inputs of goods that cannot be made (furniture maker: furniture + cloth)
			if (!kProfession.isCitizen() || kProfession.getSpecialBuilding() != iSpecial || CasualEconomy::isProfessionDisabled((ProfessionTypes)iProf))
			{
				continue;
			}
			for (int j = 0; j < kProfession.getNumYieldsConsumed(); ++j)
			{
				const int iYield = kProfession.getYieldsConsumed(j);
				if (iYield > NO_YIELD && iYield < NUM_YIELD_TYPES)
				{
					m_abCasualRoleYield[iYield] = true;
				}
			}
		}
	}

	m_bCasualKeepTools = (iToolsNeeded > 0 && getYieldStored(YIELD_TOOLS) <= iToolsNeeded);

	// Casual: after the declaration of independence the defence goods count as goods of the role: in a city
	// that can make muskets the chain ore -> tools -> muskets, in a city that already breeds horses the horses.
	// The tools reserve for the build list then only holds while a fortification or an artillery is built,
	// so that it does not starve the gunsmith.
	if (GET_TEAM(getTeam()).isInRevolution())
	{
		bool bMuskets = false;
		for (int iProf = 0; iProf < GC.getNumProfessionInfos() && !bMuskets; ++iProf)
		{
			const CvProfessionInfo& kProfession = GC.getProfessionInfo((ProfessionTypes)iProf);
			if (kProfession.isCitizen() && !kProfession.isWorkPlot() && kCiv.isValidProfession((ProfessionTypes)iProf)
				&& casualProfessionProduces(kProfession, YIELD_MUSKETS)
				&& kProfession.getSpecialBuilding() != NO_SPECIALBUILDING && isHasSpecialBuilding(kProfession.getSpecialBuilding()))
			{
				bMuskets = true;
			}
		}
		if (bMuskets)
		{
			m_abCasualRoleYield[YIELD_MUSKETS] = true;
			m_abCasualRoleYield[YIELD_TOOLS] = true;
			m_abCasualRoleYield[YIELD_ORE] = true;
			if (m_bCasualKeepTools && !AI_casualIsDefenceProduction())
			{
				m_bCasualKeepTools = false;
			}
		}
		if (getYieldStored(YIELD_HORSES) > 0 && getRawYieldProduced(YIELD_HORSES) > 0)
		{
			m_abCasualRoleYield[YIELD_HORSES] = true;
		}
	}

	m_bCasualCitizenRules = true;
}

// Casual: rules 2 and 3 (expert, role goods, full storage) for one output yield. Read-only, no randomness.
int CvCityAI::AI_casualCitizenValue(ProfessionTypes eProfession, const CvUnit& kUnit, const CvUnit* pDisplaceUnit, YieldTypes eYield, int iValue) const
{
	if (iValue <= 0)
	{
		return iValue;
	}
	if (eYield > NO_YIELD && eYield < NUM_YIELD_TYPES)
	{
		if (m_abCasualRoleYield[eYield])
		{
			iValue = iValue * CASUAL_ROLE_YIELD_PERCENT / 100;
		}
		// Casual: food beyond the aimed surplus (+2 below the target size, else 0; rule 1) counts half, so that
		// processors with covered input are not pushed out by farmers once the city is fed
		if (eYield == YIELD_FOOD)
		{
			const int iTargetFood = (getPopulation() < CasualEconomy::targetPop(isCapital())) ? CASUAL_FOOD_SURPLUS_TARGET : 0;
			if (foodDifference() >= iTargetFood)
			{
				iValue = iValue * CASUAL_FULL_STORAGE_VALUE_PERCENT / 100;
			}
		}
		// food is always covered fully (Entwurf 5.7)
		if (eYield != YIELD_FOOD && GC.getYieldInfo(eYield).isCargo())
		{
			// Casual: the capacity is shared by all goods; the loss is computed on the total (CvCity::doYields)
			const int iCapacity = getMaxYieldCapacity();
			if (iCapacity > 0 && !GC.getYieldInfo(eYield).isIgnoredForStorageCapacity() && getTotalYieldStored() * 100 > iCapacity * CASUAL_FULL_STORAGE_PERCENT)
			{
				iValue = iValue * CASUAL_FULL_STORAGE_VALUE_PERCENT / 100;
			}
		}
	}
	const int iExpertClass = GC.getProfessionInfo(eProfession).LbD_getExpert();
	if (iExpertClass >= 0 && iExpertClass == (int)kUnit.getUnitClassType())
	{
		iValue = iValue * CASUAL_EXPERT_PERCENT / 100;
	}
	return iValue;
}

// Casual: rule 4, how much of the input the stock and the production cover (0..100, 90 % counts as 100).
int CvCityAI::AI_casualInputCoverPercent(ProfessionTypes eProfession, const CvUnit& kUnit, const CvUnit* pDisplaceUnit, int iInputPerYield) const
{
	const CvProfessionInfo& kProfession = GC.getProfessionInfo(eProfession);
	int iCover = 100;
	for (int i = 0; i < kProfession.getNumYieldsConsumed(); ++i)
	{
		const YieldTypes eInput = (YieldTypes)kProfession.getYieldsConsumed(i);
		if (eInput <= NO_YIELD || eInput >= NUM_YIELD_TYPES)
		{
			continue;
		}
		// demand: this citizen plus all other consumers of the input (the displaced citizen leaves)
		int iDemand = std::max(0, iInputPerYield);
		for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
		{
			const CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
			if (pLoopUnit == NULL || pLoopUnit == &kUnit || pLoopUnit == pDisplaceUnit)
			{
				continue;
			}
			const ProfessionTypes eLoopProfession = pLoopUnit->getProfession();
			if (eLoopProfession == NO_PROFESSION || !casualProfessionConsumes(GC.getProfessionInfo(eLoopProfession), eInput))
			{
				continue;
			}
			iDemand += getProfessionInput(eLoopProfession, pLoopUnit);
		}
		if (iDemand <= 0)
		{
			continue;
		}
		const int iAvailable = std::max(0, getYieldStored(eInput) + getRawYieldProduced(eInput));
		int iPercent = std::min(100, iAvailable * 100 / iDemand);
		if (iPercent >= CASUAL_INPUT_COVERED_PERCENT)
		{
			iPercent = 100;
		}
		iCover = std::min(iCover, iPercent);
	}
	return iCover;
}

// Casual: rule 5, at least one carpenter while something is built and lumber is there, one statesman from size 6.
int CvCityAI::AI_casualBasicNeedBonus(ProfessionTypes eProfession, const CvUnit& kUnit, const CvUnit* pDisplaceUnit) const
{
	const CvProfessionInfo& kProfession = GC.getProfessionInfo(eProfession);
	if (kProfession.isWorkPlot())
	{
		return 0;
	}
	YieldTypes eNeed = NO_YIELD;
	if (casualProfessionProduces(kProfession, YIELD_HAMMERS))
	{
		if (isProduction() && getYieldStored(YIELD_LUMBER) + getRawYieldProduced(YIELD_LUMBER) > 0)
		{
			eNeed = YIELD_HAMMERS;
		}
	}
	else if (casualProfessionProduces(kProfession, YIELD_BELLS))
	{
		if (getPopulation() >= CASUAL_STATESMAN_MIN_POP)
		{
			eNeed = YIELD_BELLS;
		}
	}
	if (eNeed == NO_YIELD)
	{
		return 0;
	}
	for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
	{
		const CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
		if (pLoopUnit == NULL || pLoopUnit == &kUnit || pLoopUnit == pDisplaceUnit)
		{
			continue;
		}
		const ProfessionTypes eLoopProfession = pLoopUnit->getProfession();
		if (eLoopProfession != NO_PROFESSION)
		{
			const CvProfessionInfo& kLoopProfession = GC.getProfessionInfo(eLoopProfession);
			if (!kLoopProfession.isWorkPlot() && casualProfessionProduces(kLoopProfession, eNeed))
			{
				return 0;
			}
		}
	}
	return 1; // Casual: only used as "this is the only carpenter / statesman" (rule 5 is AI_casualBasicNeedsFollowUp)
}

// Casual: rule 1, food follow-up. While the food is negative, the citizen with the lowest value
// moves to the best free food plot. At most one move per citizen; locked citizens are never touched.
// Casual: below the target size (capital 16, others 10) the follow-up continues up to a surplus of +2.
// That second step never moves the only carpenter/statesman of rule 5 nor the only lumberjack feeding
// a carpenter. Moved citizens produce food and are skipped afterwards, so no move is undone.
void CvCityAI::AI_casualFoodFollowUp()
{
	const CvCivilizationInfo& kCiv = GC.getCivilizationInfo(getCivilizationType());
	const int iMaxRounds = getPopulation();
	// Casual: Entwurf 6.2 rule 1, +2 until the target size, above it only >= 0
	const int iTargetFood = (getPopulation() < CasualEconomy::targetPop(isCapital())) ? CASUAL_FOOD_SURPLUS_TARGET : 0;
	for (int iRound = 0; iRound < iMaxRounds; ++iRound)
	{
		const int iFoodDifference = foodDifference();
		if (iFoodDifference >= iTargetFood)
		{
			return;
		}
		// Casual: negative food overrides everything; the +2 step must not break other rules
		const bool bSurplusStep = (iFoodDifference >= 0);

		CvUnit* pBestUnit = NULL;
		int iBestUnitValue = MAX_INT;
		bool bBestProtected = true;
		CityPlotTypes eBestPlot = NO_CITY_PLOT;
		ProfessionTypes eBestProfession = NO_PROFESSION;

		for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
		{
			CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
			if (pLoopUnit == NULL || pLoopUnit->isColonistLocked() || pLoopUnit->getProfession() == NO_PROFESSION)
			{
				continue;
			}
			if (casualProfessionProduces(GC.getProfessionInfo(pLoopUnit->getProfession()), YIELD_FOOD))
			{
				continue;
			}
			const bool bProtected = AI_casualIsFoodSurplusProtected(*pLoopUnit);
			if (bSurplusStep && bProtected)
			{
				continue;
			}

			// best free food plot for this citizen
			int iBestFood = 0;
			CityPlotTypes eUnitPlot = NO_CITY_PLOT;
			ProfessionTypes eUnitProfession = NO_PROFESSION;
			for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
			{
				const ProfessionTypes eLoopProfession = (ProfessionTypes)iProf;
				const CvProfessionInfo& kProfession = GC.getProfessionInfo(eLoopProfession);
				if (!kProfession.isCitizen() || !kProfession.isWorkPlot() || !casualProfessionProduces(kProfession, YIELD_FOOD))
				{
					continue;
				}
				if (!kCiv.isValidProfession(eLoopProfession) || !canHaveCitizenProfession(*pLoopUnit, eLoopProfession, true))
				{
					continue;
				}
				FOREACH(CityPlot)
				{
					if (eLoopCityPlot == CITY_HOME_PLOT)
					{
						continue;
					}
					const CvPlot* pLoopPlot = getCityIndexPlot(eLoopCityPlot);
					if (pLoopPlot == NULL || pLoopPlot->isBeingWorked() || !canWork(pLoopPlot))
					{
						continue;
					}
					const ProfessionYieldList kYields = pLoopPlot->calculatePotentialProfessionYieldAmount(eLoopProfession, pLoopUnit, false);
					for (int j = 0; j < kYields.count; ++j)
					{
						if (kYields.yields[j].eYield == YIELD_FOOD && kYields.yields[j].iAmount > iBestFood)
						{
							iBestFood = kYields.yields[j].iAmount;
							eUnitPlot = eLoopCityPlot;
							eUnitProfession = eLoopProfession;
						}
					}
				}
			}
			if (iBestFood <= 0)
			{
				continue;
			}

			const int iValue = AI_citizenProfessionValue(pLoopUnit->getProfession(), *pLoopUnit, getPlotWorkedByUnit(pLoopUnit), NULL);
			// Casual 0.21: with negative food the only carpenter/statesman goes to the field last, not when a
			// second lumberjack could go instead
			if (pBestUnit == NULL || (bBestProtected && !bProtected) || (bBestProtected == bProtected && iValue < iBestUnitValue))
			{
				iBestUnitValue = iValue;
				bBestProtected = bProtected;
				pBestUnit = pLoopUnit;
				eBestPlot = eUnitPlot;
				eBestProfession = eUnitProfession;
			}
		}

		if (pBestUnit == NULL)
		{
			return;
		}

		tbb::mutex::scoped_lock lock(jobMutex);
		const ProfessionTypes eOldProfession = pBestUnit->getProfession();
		CvPlot* pOldPlot = getPlotWorkedByUnit(pBestUnit);
		if (pOldPlot != NULL)
		{
			clearUnitWorkingPlot(pOldPlot);
		}
		pBestUnit->setProfession(NO_PROFESSION);
		if (pBestUnit->setProfession(eBestProfession))
		{
			setUnitWorkingPlot(eBestPlot, pBestUnit->getID());
		}
		else
		{
			// could not move: restore and stop
			pBestUnit->setProfession(eOldProfession);
			if (pOldPlot != NULL)
			{
				setUnitWorkingPlot(pOldPlot, pBestUnit->getID());
			}
			return;
		}
	}
}

// Casual: the +2 food step (rule 1) must not break rule 5: it keeps the only carpenter, the only
// statesman and the only lumberjack while a carpenter works. Read-only, no randomness.
bool CvCityAI::AI_casualIsFoodSurplusProtected(const CvUnit& kUnit) const
{
	const ProfessionTypes eProfession = kUnit.getProfession();
	if (eProfession == NO_PROFESSION)
	{
		return false;
	}
	// only carpenter / only statesman (rule 5 gives them the basic need bonus)
	if (AI_casualBasicNeedBonus(eProfession, kUnit, NULL) > 0)
	{
		return true;
	}
	// Casual 0.26: the only miner and the only smith while tools are short
	const YieldTypes eToolStep = casualProfessionProduces(GC.getProfessionInfo(eProfession), YIELD_ORE) ? YIELD_ORE : YIELD_TOOLS;
	if (casualProfessionProduces(GC.getProfessionInfo(eProfession), eToolStep) && AI_casualNeedsToolMakers())
	{
		for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
		{
			const CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
			if (pLoopUnit != NULL && pLoopUnit != &kUnit && pLoopUnit->getProfession() != NO_PROFESSION
				&& casualProfessionProduces(GC.getProfessionInfo(pLoopUnit->getProfession()), eToolStep))
			{
				return false;
			}
		}
		return true;
	}
	if (!isProduction() || !casualProfessionProduces(GC.getProfessionInfo(eProfession), YIELD_LUMBER))
	{
		return false;
	}
	// only lumber producer while a carpenter works
	bool bCarpenter = false;
	for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
	{
		const CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
		if (pLoopUnit == NULL || pLoopUnit == &kUnit)
		{
			continue;
		}
		const ProfessionTypes eLoopProfession = pLoopUnit->getProfession();
		if (eLoopProfession == NO_PROFESSION)
		{
			continue;
		}
		const CvProfessionInfo& kLoopProfession = GC.getProfessionInfo(eLoopProfession);
		if (casualProfessionProduces(kLoopProfession, YIELD_LUMBER))
		{
			return false;
		}
		if (!kLoopProfession.isWorkPlot() && casualProfessionProduces(kLoopProfession, YIELD_HAMMERS))
		{
			bCarpenter = true;
		}
	}
	return bCarpenter;
}

// Casual: tools for a build are ready if they are stored or marked for import (90 % rule if the city makes
// tools itself). Small young colonies keep a reserve for the next pioneer/settler unless tools are imported.
bool CvCityAI::AI_casualToolsReady(int iToolsNeeded) const
{
	if (iToolsNeeded <= 0 || isImport(YIELD_TOOLS))
	{
		return true;
	}
	const int iStored = getYieldStored(YIELD_TOOLS);
	int iReserve = 0;
	if (getPopulation() < CASUAL_TOOLS_RESERVE_MAX_POP && GET_PLAYER(getOwnerINLINE()).getNumCities() < CASUAL_TOOLS_RESERVE_MAX_CITIES)
	{
		iReserve = CASUAL_TOOLS_RESERVE;
	}
	if (iStored - iToolsNeeded >= iReserve)
	{
		return true;
	}
	if (iReserve > 0)
	{
		return false;
	}
	// 90 % rule (Entwurf 5.7): the rest must be able to arrive, i.e. the city makes tools itself
	return iStored * 100 >= iToolsNeeded * 90 && getRawYieldProduced(YIELD_TOOLS) > 0;
}

// Casual: the building to start for eBuilding: itself if it can be built, otherwise a missing building of its
// BuildingClassNeededs (recursively, at most CASUAL_PREREQ_DEPTH steps). Buildings locked by a CivEffect
// (e.g. the GREAT_* buildings for Europeans) are never chosen. NO_BUILDING if nothing fits. Read-only.
BuildingTypes CvCityAI::AI_casualResolveBuilding(BuildingTypes eBuilding, int iDepth) const
{
	if (eBuilding == NO_BUILDING || iDepth > CASUAL_PREREQ_DEPTH || isHasConceptualBuilding(eBuilding))
	{
		return NO_BUILDING;
	}
	const CvPlayerAI& kPlayer = GET_PLAYER(getOwnerINLINE());
	if (!kPlayer.CivEffect().canUseBuilding(eBuilding))
	{
		return NO_BUILDING;
	}
	if (canConstruct(eBuilding))
	{
		return eBuilding;
	}
	const CvBuildingInfo& kBuilding = GC.getBuildingInfo(eBuilding);
	const CvCivilizationInfo& kCiv = GC.getCivilizationInfo(getCivilizationType());
	for (int iClass = 0; iClass < GC.getNumBuildingClassInfos(); ++iClass)
	{
		if (!kBuilding.isBuildingClassNeededInCity((BuildingClassTypes)iClass))
		{
			continue;
		}
		const BuildingTypes eNeeded = kCiv.getCivilizationBuildings((BuildingClassTypes)iClass);
		if (eNeeded == NO_BUILDING || isHasConceptualBuilding(eNeeded))
		{
			continue;
		}
		const BuildingTypes eResult = AI_casualResolveBuilding(eNeeded, iDepth + 1);
		if (eResult != NO_BUILDING)
		{
			return eResult;
		}
	}
	return NO_BUILDING;
}

// Casual: build list of a human city with a confirmed role (Entwurf 6.3). Buildings only, plus a land
// transport if the player has less than 1 per 2 cities with a role. Returns false if nothing fits.
bool CvCityAI::AI_casualChooseProduction()
{
	const CasualRoleTypes eRole = CasualEconomy::getCityRole(this);
	if (eRole == NO_CASUAL_ROLE)
	{
		return false;
	}
	CvPlayerAI& kPlayer = GET_PLAYER(getOwnerINLINE());
	const CvCivilizationInfo& kCiv = GC.getCivilizationInfo(getCivilizationType());

	// Casual: threat - independence declared or a visible enemy land unit within 3 plots: the next tier of
	// the defence chain (stockade -> fort -> fortress, the buildings sharing the stockade's special building
	// type, by priority) comes first. One tier at a time, tools rule as for the other buildings.
	{
		const bool bThreat = AI_casualDefenceThreat();
		const int iStockadeClass = GC.getInfoTypeForString("BUILDINGCLASS_STOCKADE", true);
		if (bThreat && iStockadeClass >= 0 && iStockadeClass < GC.getNumBuildingClassInfos())
		{
			BuildingTypes eStockade = kCiv.getCivilizationBuildings((BuildingClassTypes)iStockadeClass);
			if (eStockade == NO_BUILDING)
			{
				eStockade = (BuildingTypes)GC.getBuildingClassInfo((BuildingClassTypes)iStockadeClass).getDefaultBuildingIndex();
			}
			const int iSpecial = (eStockade != NO_BUILDING) ? GC.getBuildingInfo(eStockade).getSpecialBuildingType() : NO_SPECIALBUILDING;
			// lowest tier this city does not have yet (classes locked by a CivEffect are skipped)
			BuildingTypes eNext = NO_BUILDING;
			for (int iClass = 0; iClass < GC.getNumBuildingClassInfos() && iSpecial != NO_SPECIALBUILDING; ++iClass)
			{
				const BuildingTypes eLoop = kCiv.getCivilizationBuildings((BuildingClassTypes)iClass);
				if (eLoop == NO_BUILDING || GC.getBuildingInfo(eLoop).getSpecialBuildingType() != iSpecial)
				{
					continue;
				}
				if (!kPlayer.CivEffect().canUseBuilding(eLoop) || isHasConceptualBuilding(eLoop))
				{
					continue;
				}
				if (eNext == NO_BUILDING || GC.getBuildingInfo(eLoop).getSpecialBuildingPriority() < GC.getBuildingInfo(eNext).getSpecialBuildingPriority())
				{
					eNext = eLoop;
				}
			}
			if (eNext != NO_BUILDING && canConstruct(eNext))
			{
				const int iTools = getYieldProductionNeeded(eNext, YIELD_TOOLS);
				if (AI_casualToolsReady(iTools)
					&& !(getBuildingProduction(eNext) >= getYieldProductionNeeded(eNext, YIELD_HAMMERS) && getYieldStored(YIELD_TOOLS) < iTools))
				{
					pushOrder(ORDER_CONSTRUCT, eNext, -1, false, false, false);
					return true;
				}
			}
		}
		// Casual: after the fortification step one artillery per role city, if the armory allows it (canTrain)
		// and the city makes hammers; tools rule as for the buildings.
		// Casual: counted per land area, not on the city plot: the owner's artillery on this area plus the
		// artillery queued in its cities of this area, against its role cities of this area. An artillery that
		// marches out of the city therefore does not trigger another one (the threat stays after the declaration).
		if (bThreat && getRawYieldProduced(YIELD_HAMMERS) > 0)
		{
			const int aiArtilleryClass[2] = { GC.getInfoTypeForString("UNITCLASS_LIGHT_ARTILLERY", true), GC.getInfoTypeForString("UNITCLASS_HEAVY_ARTILLERY", true) };
			const CvArea* pArtilleryArea = area();
			int iArtillery = 0;
			int iArtilleryRoleCities = 0;
			int iArtilleryLoop;
			for (CvUnit* pLoopUnit = kPlayer.firstUnit(&iArtilleryLoop); pLoopUnit != NULL; pLoopUnit = kPlayer.nextUnit(&iArtilleryLoop))
			{
				if (pLoopUnit->plot() != NULL && pLoopUnit->area() == pArtilleryArea
					&& ((int)pLoopUnit->getUnitClassType() == aiArtilleryClass[0] || (int)pLoopUnit->getUnitClassType() == aiArtilleryClass[1]))
				{
					++iArtillery;
				}
			}
			for (CvCity* pLoopCity = kPlayer.firstCity(&iArtilleryLoop); pLoopCity != NULL; pLoopCity = kPlayer.nextCity(&iArtilleryLoop))
			{
				if (pLoopCity->area() != pArtilleryArea)
				{
					continue;
				}
				if (CasualEconomy::getCityRole(pLoopCity) != NO_CASUAL_ROLE)
				{
					++iArtilleryRoleCities;
				}
				for (int i = 0; i < 2; ++i)
				{
					if (aiArtilleryClass[i] < 0 || aiArtilleryClass[i] >= GC.getNumUnitClassInfos())
					{
						continue;
					}
					const UnitTypes eQueued = kCiv.getCivilizationUnits((UnitClassTypes)aiArtilleryClass[i]);
					if (eQueued != NO_UNIT && pLoopCity->getFirstUnitOrder(eQueued) >= 0)
					{
						++iArtillery;
					}
				}
			}
			for (int i = 0; i < 2 && iArtillery < iArtilleryRoleCities; ++i)
			{
				if (aiArtilleryClass[i] < 0 || aiArtilleryClass[i] >= GC.getNumUnitClassInfos())
				{
					continue;
				}
				const UnitTypes eArtillery = kCiv.getCivilizationUnits((UnitClassTypes)aiArtilleryClass[i]);
				if (eArtillery == NO_UNIT || !canTrain(eArtillery))
				{
					continue;
				}
				const int iTools = getYieldProductionNeeded(eArtillery, YIELD_TOOLS);
				if (!AI_casualToolsReady(iTools)
					|| (getUnitProduction(eArtillery) >= getYieldProductionNeeded(eArtillery, YIELD_HAMMERS) && getYieldStored(YIELD_TOOLS) < iTools))
				{
					continue;
				}
				return AI_chooseUnit(eArtillery, (UnitAITypes)GC.getUnitInfo(eArtillery).getDefaultUnitAIType());
			}
		}
	}

	// transport is a precondition of the role plan (Entwurf 6.1, 6.4); never forced in a city below size 3.
	// Casual: a wagon only serves its own landmass: count the role cities and transports of this city's land
	// area, and build none if no other own or teammate city stands on it (island)
	const CvArea* pCasualArea = area();
	bool bCasualAreaPartner = false;
	if (pCasualArea != NULL)
	{
		for (int iPlayer = 0; iPlayer < MAX_PLAYERS && !bCasualAreaPartner; ++iPlayer)
		{
			const CvPlayer& kLoopPlayer = GET_PLAYER((PlayerTypes)iPlayer);
			if (!kLoopPlayer.isAlive() || kLoopPlayer.getTeam() != getTeam())
			{
				continue;
			}
			const int iCities = pCasualArea->getCitiesPerPlayer((PlayerTypes)iPlayer) - ((iPlayer == (int)getOwnerINLINE()) ? 1 : 0);
			if (iCities > 0)
			{
				bCasualAreaPartner = true;
			}
		}
	}
	if (getPopulation() >= CASUAL_WAGON_MIN_POP && bCasualAreaPartner)
	{
		int iRoleCities = 0;
		int iLoop;
		for (CvCity* pLoopCity = kPlayer.firstCity(&iLoop); pLoopCity != NULL; pLoopCity = kPlayer.nextCity(&iLoop))
		{
			if (pLoopCity->area() == pCasualArea && CasualEconomy::getCityRole(pLoopCity) != NO_CASUAL_ROLE)
			{
				++iRoleCities;
			}
		}
		// Casual: every land transport counts (oxcart, wagon train, trek, ...): on this land area, or in
		// production in a city of this land area
		int iTransports = 0;
		for (CvUnit* pLoopUnit = kPlayer.firstUnit(&iLoop); pLoopUnit != NULL; pLoopUnit = kPlayer.nextUnit(&iLoop))
		{
			const CvUnitInfo& kUnitInfo = GC.getUnitInfo(pLoopUnit->getUnitType());
			if (kUnitInfo.getDefaultUnitAIType() == UNITAI_WAGON && kUnitInfo.getDomainType() == DOMAIN_LAND
				&& pLoopUnit->plot() != NULL && pLoopUnit->area() == pCasualArea)
			{
				++iTransports;
			}
		}
		for (CvCity* pLoopCity = kPlayer.firstCity(&iLoop); pLoopCity != NULL; pLoopCity = kPlayer.nextCity(&iLoop))
		{
			const UnitTypes eMaking = pLoopCity->getProductionUnit();
			if (pLoopCity->area() == pCasualArea && eMaking != NO_UNIT
				&& GC.getUnitInfo(eMaking).getDefaultUnitAIType() == UNITAI_WAGON && GC.getUnitInfo(eMaking).getDomainType() == DOMAIN_LAND)
			{
				++iTransports;
			}
		}
		if (iTransports < iRoleCities / 2)
		{
			const char* aszTransports[2] = { "UNITCLASS_WAGON_TRAIN", "UNITCLASS_OXCART" };
			for (int i = 0; i < 2; ++i)
			{
				const int iClass = GC.getInfoTypeForString(aszTransports[i], true);
				if (iClass < 0 || iClass >= GC.getNumUnitClassInfos())
				{
					continue;
				}
				const UnitTypes eTransport = kCiv.getCivilizationUnits((UnitClassTypes)iClass);
				if (eTransport == NO_UNIT || !canTrain(eTransport))
				{
					continue;
				}
				const int iTools = getYieldProductionNeeded(eTransport, YIELD_TOOLS);
				if (!AI_casualToolsReady(iTools))
				{
					continue;
				}
				// Casual: hammers done but the tools never came - like buildings, go on with the next item
				if (getUnitProduction(eTransport) >= getYieldProductionNeeded(eTransport, YIELD_HAMMERS) && getYieldStored(YIELD_TOOLS) < iTools)
				{
					continue;
				}
				return AI_chooseUnit(eTransport, UNITAI_WAGON);
			}
		}
	}

	// candidates in order: role list, next town hall level, next warehouse level, from size 8 the tavern
	std::vector<BuildingClassTypes> aeClasses;
	YieldTypes eMainYield = NO_YIELD;
	CasualEconomy::suggestRole(this, &eMainYield);
	const int iNumRole = CasualEconomy::roleBuildingCount(eRole, eMainYield, this);
	for (int i = 0; i < iNumRole; ++i)
	{
		const BuildingClassTypes eClass = CasualEconomy::roleBuilding(eRole, eMainYield, i, this);
		if (eClass != NO_BUILDINGCLASS)
		{
			aeClasses.push_back(eClass);
		}
	}
	// Casual: printing press and newspaper (bells for the rebel sentiment) right after the warehouse
	const char* aszGeneral[9] = {
		"BUILDINGCLASS_VILLAGEHALL", "BUILDINGCLASS_TOWNHALL", "BUILDINGCLASS_CITYHALL",
		"BUILDINGCLASS_WAREHOUSE", "BUILDINGCLASS_PRINTING_PRESS", "BUILDINGCLASS_NEWSPAPER",
		"BUILDINGCLASS_WAREHOUSE_EXPANSION", "BUILDINGCLASS_WAREHOUSE_EXPANSION_2",
		"BUILDINGCLASS_TAVERN" };
	const int iNumGeneral = (getPopulation() >= CASUAL_GENERAL_BUILDINGS_MIN_POP) ? 9 : 8;
	for (int i = 0; i < iNumGeneral; ++i)
	{
		const int iClass = GC.getInfoTypeForString(aszGeneral[i], true);
		if (iClass >= 0 && iClass < GC.getNumBuildingClassInfos())
		{
			aeClasses.push_back((BuildingClassTypes)iClass);
		}
	}

	return AI_casualPushFirstBuilding(aeClasses);
}

// Casual 0.26: the bakers (provisions) start only when the production base stands, college and university in one city.
bool CvCityAI::AI_casualIsTooEarly(BuildingTypes eBuilding) const
{
	const BuildingClassTypes eClass = (BuildingClassTypes)GC.getBuildingInfo(eBuilding).getBuildingClassType();
	if (eClass == BUILDINGCLASS_COLLEGE || eClass == BUILDINGCLASS_UNIVERSITY)
	{
		return !CasualEconomy::isUniversityCity(this);
	}
	if (GC.getBuildingInfo(eBuilding).getSpecialBuildingType() != SPECIALBUILDING_BAKER)
	{
		return false;
	}
	if (getPopulation() < CASUAL_PROVISIONS_MIN_POP)
	{
		return true;
	}
	const BuildingTypes eMill = GC.getCivilizationInfo(getCivilizationType()).getCivilizationBuildings(BUILDINGCLASS_LUMBER_MILL);
	return eMill != NO_BUILDING && !isHasConceptualBuilding(eMill);
}

// Casual 0.26: a workshop without anything to work on: the city neither makes nor imports its raw good nor has a stock
// of it. Small colonies used to put up one workshop after the other. Tools, hammers and weapons do not count here.
// Before lumber mill and blacksmith stand, every workshop but the silversmith waits.
bool CvCityAI::AI_casualIsIdleWorkshop(BuildingTypes eBuilding) const
{
	const int iSpecial = GC.getBuildingInfo(eBuilding).getSpecialBuildingType();
	if (iSpecial == NO_SPECIALBUILDING)
	{
		return false;
	}
	const CvCivilizationInfo& kCiv = GC.getCivilizationInfo(getCivilizationType());
	const BuildingTypes eMill = kCiv.getCivilizationBuildings(BUILDINGCLASS_LUMBER_MILL);
	const BuildingTypes eSmithy = kCiv.getCivilizationBuildings(BUILDINGCLASS_BLACKSMITH_HOUSE);
	const bool bBase = (eMill == NO_BUILDING || isHasConceptualBuilding(eMill)) && (eSmithy == NO_BUILDING || isHasConceptualBuilding(eSmithy));
	bool bWorkshop = false;
	for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
	{
		const CvProfessionInfo& kProf = GC.getProfessionInfo((ProfessionTypes)iProf);
		if (!kProf.isCitizen() || kProf.isWorkPlot() || kProf.getSpecialBuilding() != iSpecial)
		{
			continue;
		}
		const YieldTypes eOutput = (kProf.getNumYieldsProduced() > 0) ? (YieldTypes)kProf.getYieldsProduced(0) : NO_YIELD;
		const YieldTypes eInput = (kProf.getNumYieldsConsumed() > 0) ? (YieldTypes)kProf.getYieldsConsumed(0) : NO_YIELD;
		if (eOutput == NO_YIELD || eInput == NO_YIELD || eOutput == YIELD_HAMMERS || eOutput == YIELD_TOOLS || eOutput == YIELD_MUSKETS
			|| !GC.getYieldInfo(eOutput).isCargo() || !GC.getYieldInfo(eInput).isCargo())
		{
			return false;
		}
		// hammers, then tools, then goods; silver is the exception
		if (!bBase && eInput != YIELD_GOLD)
		{
			bWorkshop = true;
			continue;
		}
		if (getRawYieldProduced(eInput) > 0 || isImport(eInput) || getYieldStored(eInput) >= CASUAL_WORKSHOP_MIN_STOCK)
		{
			return false;
		}
		bWorkshop = true;
	}
	return bWorkshop;
}

// Casual 0.26: hammers first for an automated human city without a confirmed role, then the normal choice goes on.
bool CvCityAI::AI_casualChooseHammerBase()
{
	if (AI_casualDefenceThreat())
	{
		return false;
	}
	std::vector<BuildingClassTypes> aeClasses;
	aeClasses.push_back(BUILDINGCLASS_CARPENTER_SHOP);
	aeClasses.push_back(BUILDINGCLASS_WAREHOUSE);
	aeClasses.push_back(BUILDINGCLASS_LUMBER_MILL);
	aeClasses.push_back(BUILDINGCLASS_BLACKSMITH_HOUSE);
	aeClasses.push_back(BUILDINGCLASS_MARKET); // cheap culture: the borders grow
	return AI_casualPushFirstBuilding(aeClasses);
}

bool CvCityAI::AI_casualPushFirstBuilding(const std::vector<BuildingClassTypes>& aeClasses)
{
	const CvCivilizationInfo& kCiv = GC.getCivilizationInfo(getCivilizationType());
	// the first entry that can be built - or whose missing prerequisite can be built (Casual: no longer
	// order-fragile, e.g. lumber mill -> town hall, city hall -> lumber mill) - and whose tools are ready
	for (uint i = 0; i < aeClasses.size(); ++i)
	{
		const BuildingTypes eBuilding = AI_casualResolveBuilding(kCiv.getCivilizationBuildings(aeClasses[i]), 0);
		if (eBuilding == NO_BUILDING || AI_casualIsTooEarly(eBuilding))
		{
			continue;
		}
		if (!AI_casualToolsReady(getYieldProductionNeeded(eBuilding, YIELD_TOOLS)))
		{
			continue;
		}
		// Casual: hammers are done but the tools never came (import without delivery): do not
		// pick the same building forever, go on with the next one
		if (getBuildingProduction(eBuilding) >= getYieldProductionNeeded(eBuilding, YIELD_HAMMERS)
			&& getYieldStored(YIELD_TOOLS) < getYieldProductionNeeded(eBuilding, YIELD_TOOLS))
		{
			continue;
		}
		pushOrder(ORDER_CONSTRUCT, eBuilding, -1, false, false, false);
		return true;
	}
	return false;
}

// Casual: defence threat of a role city: independence declared, a visible enemy land unit able to attack within
// CASUAL_THREAT_RANGE plots, or a visible enemy ship with cargo within CASUAL_THREAT_SEA_RANGE. Read-only.
bool CvCityAI::AI_casualDefenceThreat() const
{
	if (GET_TEAM(getTeam()).isInRevolution())
	{
		return true;
	}
	const int iRange = std::max(CASUAL_THREAT_RANGE, CASUAL_THREAT_SEA_RANGE);
	for (int iDX = -iRange; iDX <= iRange; ++iDX)
	{
		for (int iDY = -iRange; iDY <= iRange; ++iDY)
		{
			const CvPlot* pLoopPlot = plotXY(getX_INLINE(), getY_INLINE(), iDX, iDY);
			if (pLoopPlot == NULL || !pLoopPlot->isVisible(getTeam(), false))
			{
				continue;
			}
			const int iDist = std::max(std::abs(iDX), std::abs(iDY));
			CLLNode<IDInfo>* pUnitNode = pLoopPlot->headUnitNode();
			while (pUnitNode != NULL)
			{
				const CvUnit* pLoopUnit = pLoopPlot->getUnitNodeLoop(pUnitNode);
				if (pLoopUnit == NULL || !::atWar(pLoopUnit->getTeam(), getTeam()))
				{
					continue;
				}
				if (pLoopUnit->getDomainType() == DOMAIN_LAND && iDist <= CASUAL_THREAT_RANGE && pLoopUnit->canAttack())
				{
					return true;
				}
				if (pLoopUnit->getDomainType() == DOMAIN_SEA && iDist <= CASUAL_THREAT_SEA_RANGE && pLoopUnit->hasCargo())
				{
					return true;
				}
			}
		}
	}
	return false;
}

// Casual: the production queue makes a building of the defence chain (stockade special building) or an artillery.
bool CvCityAI::AI_casualIsDefenceProduction() const
{
	const BuildingTypes eBuilding = getProductionBuilding();
	if (eBuilding != NO_BUILDING)
	{
		const int iStockadeClass = GC.getInfoTypeForString("BUILDINGCLASS_STOCKADE", true);
		if (iStockadeClass < 0 || iStockadeClass >= GC.getNumBuildingClassInfos())
		{
			return false;
		}
		const BuildingTypes eStockade = (BuildingTypes)GC.getBuildingClassInfo((BuildingClassTypes)iStockadeClass).getDefaultBuildingIndex();
		return eStockade != NO_BUILDING && GC.getBuildingInfo(eStockade).getSpecialBuildingType() != NO_SPECIALBUILDING
			&& GC.getBuildingInfo(eBuilding).getSpecialBuildingType() == GC.getBuildingInfo(eStockade).getSpecialBuildingType();
	}
	const UnitTypes eUnit = getProductionUnit();
	if (eUnit != NO_UNIT)
	{
		const int iClass = (int)GC.getUnitInfo(eUnit).getUnitClassType();
		return iClass == GC.getInfoTypeForString("UNITCLASS_LIGHT_ARTILLERY", true) || iClass == GC.getInfoTypeForString("UNITCLASS_HEAVY_ARTILLERY", true);
	}
	return false;
}

// Casual: reforestation target = the plot of this city with the smallest profit (Entwurf 6.5 point 3).
// Inside an AI_updateBestBuild pass the target is computed once (it does not change during the pass).
bool CvCityAI::AI_casualReforestTarget(const CvPlot* pPlot) const
{
	const CvPlot* pTarget = NULL;
	if (m_iCasualReforestState >= 0)
	{
		if (m_iCasualReforestState == 0)
		{
			m_pCasualReforestPlot = AI_casualFindReforestTarget();
			m_iCasualReforestState = 1;
		}
		pTarget = m_pCasualReforestPlot;
	}
	else
	{
		pTarget = AI_casualFindReforestTarget();
	}
	return pTarget != NULL && pTarget == pPlot;
}

const CvPlot* CvCityAI::AI_casualFindReforestTarget() const
{
	const PlayerTypes eOwner = getOwnerINLINE();
	CvPlayerAI& kOwner = GET_PLAYER(eOwner);
	const CvPlot* pBestPlot = NULL;
	int iBestValue = MAX_INT;
	FOREACH(CityPlot)
	{
		if (eLoopCityPlot == CITY_HOME_PLOT)
		{
			continue;
		}
		const CvPlot* pLoopPlot = getCityIndexPlot(eLoopCityPlot);
		if (pLoopPlot == NULL || pLoopPlot->getWorkingCity() != this || pLoopPlot->isWater())
		{
			continue;
		}
		// never on special plots, improvements or existing forest
		if (pLoopPlot->getBonusType() != NO_BONUS || pLoopPlot->getImprovementType() != NO_IMPROVEMENT || CasualEconomy::isForestPlot(pLoopPlot))
		{
			continue;
		}
		bool bCanPlant = false;
		for (int iBuild = 0; iBuild < GC.getNumBuildInfos() && !bCanPlant; ++iBuild)
		{
			if (casualIsForestBuild(GC.getBuildInfo((BuildTypes)iBuild)) && kOwner.canBuild(pLoopPlot, (BuildTypes)iBuild, true, true))
			{
				bCanPlant = true;
			}
		}
		if (!bCanPlant)
		{
			continue;
		}
		const int iValue = CasualEconomy::plotValue(pLoopPlot, eOwner, NULL, true);
		if (iValue < iBestValue)
		{
			iBestValue = iValue;
			pBestPlot = pLoopPlot;
		}
	}
	return pBestPlot;
}

// Casual: value of iAmount units of eYield for the citizen rules (gold x100). Produced goods use the value
// incl. processing, consumed goods their own market price; yields without a table value (bells, crosses ...)
// keep the old estimate. Only reads members filled under jobMutex: safe in the parallel job search.
int CvCityAI::AI_casualYieldValue(YieldTypes eYield, int iAmount, bool bInput) const
{
	if (eYield <= NO_YIELD || eYield >= NUM_YIELD_TYPES)
	{
		return 0;
	}
	const int iUnitValue = bInput ? m_aiCasualInputValue[eYield] : m_aiCasualOutputValue[eYield];
	if (iUnitValue < 0)
	{
		return AI_estimateYieldValue(eYield, iAmount);
	}
	return iAmount * iUnitValue;
}

// Casual: first citizen building profession of this civilization that makes eYield (carpenter, statesman).
ProfessionTypes CvCityAI::AI_casualIndoorProfession(YieldTypes eYield) const
{
	const CvCivilizationInfo& kCiv = GC.getCivilizationInfo(getCivilizationType());
	for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
	{
		const ProfessionTypes eProfession = (ProfessionTypes)iProf;
		const CvProfessionInfo& kProfession = GC.getProfessionInfo(eProfession);
		if (kProfession.isCitizen() && !kProfession.isWorkPlot() && kCiv.isValidProfession(eProfession) && casualProfessionProduces(kProfession, eYield))
		{
			return eProfession;
		}
	}
	return NO_PROFESSION;
}

// Casual: rule 5 - which basic job is missing: a carpenter while something is built and the lumber supply
// (stock + production) covers one more carpenter to 90 %, at least one; one statesman from size 6.
ProfessionTypes CvCityAI::AI_casualNextBasicNeed() const
{
	if (isProduction())
	{
		const ProfessionTypes eCarpenter = AI_casualIndoorProfession(YIELD_HAMMERS);
		if (eCarpenter != NO_PROFESSION)
		{
			int iCarpenters = 0;
			int iDemand = 0;
			for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
			{
				const CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
				if (pLoopUnit != NULL && pLoopUnit->getProfession() != NO_PROFESSION)
				{
					const CvProfessionInfo& kLoopProfession = GC.getProfessionInfo(pLoopUnit->getProfession());
					if (!kLoopProfession.isWorkPlot() && casualProfessionProduces(kLoopProfession, YIELD_HAMMERS))
					{
						++iCarpenters;
						iDemand += getProfessionInput(pLoopUnit->getProfession(), pLoopUnit);
					}
				}
			}
			// Casual: only a tenth of the stock counts, so that a full store does not pull every
			// citizen into the carpenter shop for a few turns and back again
			const int iSupply = getYieldStored(YIELD_LUMBER) / 10 + getRawYieldProduced(YIELD_LUMBER);
			if (iCarpenters == 0)
			{
				if (iSupply > 0)
				{
					return eCarpenter;
				}
			}
			else if ((iDemand + iDemand / iCarpenters) * CASUAL_INPUT_COVERED_PERCENT <= iSupply * 100)
			{
				return eCarpenter;
			}
		}
	}
	if (getPopulation() >= CASUAL_STATESMAN_MIN_POP)
	{
		const ProfessionTypes eStatesman = AI_casualIndoorProfession(YIELD_BELLS);
		if (eStatesman != NO_PROFESSION)
		{
			// Casual: one statesman from size 4, plus one per 6 population while the city's own rebel
			// percentage is below 60 % (a full town hall stops the move: AI_casualPickCitizen finds nobody)
			int iWanted = 1;
			if (getRebelPercent() < CASUAL_STATESMAN_REBEL_TARGET)
			{
				iWanted += getPopulation() / CASUAL_STATESMAN_POP_STEP;
			}
			int iStatesmen = 0;
			for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
			{
				const CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
				if (pLoopUnit != NULL && pLoopUnit->getProfession() != NO_PROFESSION)
				{
					const CvProfessionInfo& kLoopProfession = GC.getProfessionInfo(pLoopUnit->getProfession());
					if (!kLoopProfession.isWorkPlot() && casualProfessionProduces(kLoopProfession, YIELD_BELLS))
					{
						++iStatesmen;
					}
				}
			}
			if (iStatesmen < iWanted)
			{
				return eStatesman;
			}
		}
	}
	return NO_PROFESSION;
}

// Casual: the citizen that takes a basic job: an expert of the job first, otherwise the one with the lowest
// value. Never a locked citizen, a carpenter/statesman, a lumber producer while something is built, nor a
// food producer whose move would make the food negative. Ties: lower position. Read-only, no randomness.
CvUnit* CvCityAI::AI_casualPickCitizen(ProfessionTypes eProfession) const
{
	const CvProfessionInfo& kTarget = GC.getProfessionInfo(eProfession);
	const int iExpertClass = kTarget.LbD_getExpert();
	const int iFoodDifference = foodDifference();
	CvUnit* pBestUnit = NULL;
	bool bBestExpert = false;
	int iBestValue = MAX_INT;
	int iLumberjacks = 0;
	CvUnit* pSpareLumberjack = NULL;
	for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
	{
		CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
		if (pLoopUnit != NULL && pLoopUnit->getProfession() != NO_PROFESSION && GC.getProfessionInfo(pLoopUnit->getProfession()).isWorkPlot()
			&& casualProfessionProduces(GC.getProfessionInfo(pLoopUnit->getProfession()), YIELD_LUMBER))
		{
			++iLumberjacks;
			const bool bLoopExpert = (GC.getProfessionInfo(pLoopUnit->getProfession()).LbD_getExpert() == (int)pLoopUnit->getUnitClassType());
			if (!bLoopExpert && pSpareLumberjack == NULL && !pLoopUnit->isColonistLocked() && canHaveCitizenProfession(*pLoopUnit, eProfession, kTarget.isWorkPlot()))
			{
				pSpareLumberjack = pLoopUnit;
			}
		}
		if (pLoopUnit == NULL || pLoopUnit->isColonistLocked() || pLoopUnit->getProfession() == NO_PROFESSION || pLoopUnit->getProfession() == eProfession)
		{
			continue;
		}
		const CvProfessionInfo& kProfession = GC.getProfessionInfo(pLoopUnit->getProfession());
		if (!kProfession.isWorkPlot() && (casualProfessionProduces(kProfession, YIELD_HAMMERS) || casualProfessionProduces(kProfession, YIELD_BELLS)))
		{
			continue;
		}
		// Casual 0.20: young colonies without a role keep experts in their trade (an expert fisherman is not
		// turned into a lumberjack); role cities keep the old pick (their rules may need an expert's place)
		if (!m_bCasualCitizenRules && kProfession.LbD_getExpert() >= 0 && kProfession.LbD_getExpert() == (int)pLoopUnit->getUnitClassType())
		{
			continue;
		}
		if (isProduction() && casualProfessionProduces(kProfession, YIELD_LUMBER))
		{
			continue;
		}
		// Casual 0.26: miner and smith need each other, neither replaces the other
		if ((!kTarget.isWorkPlot() && casualProfessionProduces(kTarget, YIELD_TOOLS) && casualProfessionProduces(kProfession, YIELD_ORE))
			|| (kTarget.isWorkPlot() && casualProfessionProduces(kTarget, YIELD_ORE) && casualProfessionProduces(kProfession, YIELD_TOOLS)))
		{
			continue;
		}
		const CvPlot* pWorkedPlot = getPlotWorkedByUnit(pLoopUnit);
		if (pWorkedPlot != NULL && casualProfessionProduces(kProfession, YIELD_FOOD) && iFoodDifference - pWorkedPlot->getYield(YIELD_FOOD) < 0)
		{
			continue;
		}
		if (!canHaveCitizenProfession(*pLoopUnit, eProfession, kTarget.isWorkPlot()))
		{
			continue;
		}
		const bool bExpert = (iExpertClass >= 0 && iExpertClass == (int)pLoopUnit->getUnitClassType());
		const int iValue = AI_citizenProfessionValue(pLoopUnit->getProfession(), *pLoopUnit, pWorkedPlot, NULL);
		if (pBestUnit == NULL || (bExpert && !bBestExpert) || (bExpert == bBestExpert && iValue < iBestValue))
		{
			pBestUnit = pLoopUnit;
			bBestExpert = bExpert;
			iBestValue = iValue;
		}
	}
	// Casual 0.21: nobody else is free, but at least two cut wood: one of them becomes the carpenter. Before, a
	// colony of farmers and lumberjacks piled up lumber without a carpenter.
	if (pBestUnit == NULL && iLumberjacks >= 2 && !kTarget.isWorkPlot() && casualProfessionProduces(kTarget, YIELD_HAMMERS))
	{
		return pSpareLumberjack;
	}
	return pBestUnit;
}

// Casual 0.26: an expert works outside his trade while somebody else does his job: the two change places
// (the rancher was the carpenter and the master carpenter cut the wood). Never locked citizens, never an
// expert out of his own trade, never below zero food. Deterministic: list order, no randomness.
void CvCityAI::AI_casualSwapExperts()
{
	for (uint iExpert = 0; iExpert < m_aPopulationUnits.size(); ++iExpert)
	{
		CvUnit* pExpert = m_aPopulationUnits[iExpert];
		if (pExpert == NULL || pExpert->isColonistLocked() || pExpert->getProfession() == NO_PROFESSION)
		{
			continue;
		}
		const int iExpertClass = (int)pExpert->getUnitClassType();
		const ProfessionTypes eExpertOld = pExpert->getProfession();
		if (GC.getProfessionInfo(eExpertOld).LbD_getExpert() == iExpertClass)
		{
			continue;
		}
		for (uint iOther = 0; iOther < m_aPopulationUnits.size(); ++iOther)
		{
			CvUnit* pOther = m_aPopulationUnits[iOther];
			if (iOther == iExpert || pOther == NULL || pOther->isColonistLocked() || pOther->getProfession() == NO_PROFESSION)
			{
				continue;
			}
			const ProfessionTypes eOtherOld = pOther->getProfession();
			// a pupil stays at school (his job names the free colonist as expert)
			if (!GC.getProfessionInfo(eOtherOld).LbD_isUsed() || GC.getProfessionInfo(eOtherOld).LbD_getExpert() != iExpertClass || (int)pOther->getUnitClassType() == iExpertClass)
			{
				continue;
			}
			if (!canHaveCitizenProfession(*pExpert, eOtherOld, true) || !canHaveCitizenProfession(*pOther, eExpertOld, true))
			{
				continue;
			}
			const int iOldFood = foodDifference();
			if (AI_casualExchangeJobs(pExpert, pOther))
			{
				if (foodDifference() < std::min(0, iOldFood))
				{
					AI_casualExchangeJobs(pExpert, pOther); // back again
					continue;
				}
				break;
			}
		}
	}
}

// Casual 0.26: two citizens change profession and field. Restores on failure.
bool CvCityAI::AI_casualExchangeJobs(CvUnit* pFirst, CvUnit* pSecond)
{
	tbb::mutex::scoped_lock lock(jobMutex);
	const ProfessionTypes eFirst = pFirst->getProfession();
	const ProfessionTypes eSecond = pSecond->getProfession();
	CvPlot* pFirstPlot = getPlotWorkedByUnit(pFirst);
	CvPlot* pSecondPlot = getPlotWorkedByUnit(pSecond);
	if (pFirstPlot != NULL)
	{
		clearUnitWorkingPlot(pFirstPlot);
	}
	if (pSecondPlot != NULL)
	{
		clearUnitWorkingPlot(pSecondPlot);
	}
	pFirst->setProfession(NO_PROFESSION);
	pSecond->setProfession(NO_PROFESSION);
	const bool bDone = pFirst->setProfession(eSecond) && pSecond->setProfession(eFirst);
	if (!bDone)
	{
		pFirst->setProfession(NO_PROFESSION);
		pSecond->setProfession(NO_PROFESSION);
		pFirst->setProfession(eFirst);
		pSecond->setProfession(eSecond);
	}
	CvPlot* pNewFirstPlot = bDone ? pSecondPlot : pFirstPlot;
	CvPlot* pNewSecondPlot = bDone ? pFirstPlot : pSecondPlot;
	if (pNewFirstPlot != NULL)
	{
		setUnitWorkingPlot(pNewFirstPlot, pFirst->getID());
	}
	if (pNewSecondPlot != NULL)
	{
		setUnitWorkingPlot(pNewSecondPlot, pSecond->getID());
	}
	return bDone;
}

// Casual: move one citizen to a job (same lock discipline as the food follow-up). Restores on failure.
bool CvCityAI::AI_casualMoveCitizen(CvUnit* pUnit, ProfessionTypes eProfession, CityPlotTypes ePlot)
{
	if (pUnit == NULL || eProfession == NO_PROFESSION)
	{
		return false;
	}
	tbb::mutex::scoped_lock lock(jobMutex);
	const ProfessionTypes eOldProfession = pUnit->getProfession();
	CvPlot* pOldPlot = getPlotWorkedByUnit(pUnit);
	if (pOldPlot != NULL)
	{
		clearUnitWorkingPlot(pOldPlot);
	}
	pUnit->setProfession(NO_PROFESSION);
	if (pUnit->setProfession(eProfession))
	{
		if (ePlot != NO_CITY_PLOT)
		{
			setUnitWorkingPlot(ePlot, pUnit->getID());
		}
		return true;
	}
	// could not move: restore
	pUnit->setProfession(eOldProfession);
	if (pOldPlot != NULL)
	{
		setUnitWorkingPlot(pOldPlot, pUnit->getID());
	}
	return false;
}

// Casual: rule 5 needs lumber: without lumber production and with a small stock one citizen goes to the best
// free lumber plot, so that the carpenter has something to work with.
// Casual 0.20: pForceUnit (optional) is the citizen to move instead of the normal pick (the carpenter of a
// small colony that switches back to lumber, see AI_casualSmallColonyLumber).
bool CvCityAI::AI_casualAddLumberjack(CvUnit* pForceUnit)
{
	return AI_casualAddPlotWorker(YIELD_LUMBER, pForceUnit);
}

// Casual 0.26: the same for any raw good of the land (tools need ore)
bool CvCityAI::AI_casualAddPlotWorker(YieldTypes eYield, CvUnit* pForceUnit)
{
	const CvCivilizationInfo& kCiv = GC.getCivilizationInfo(getCivilizationType());
	for (int iProf = 0; iProf < GC.getNumProfessionInfos(); ++iProf)
	{
		const ProfessionTypes eProfession = (ProfessionTypes)iProf;
		const CvProfessionInfo& kProfession = GC.getProfessionInfo(eProfession);
		if (!kProfession.isCitizen() || !kProfession.isWorkPlot() || !kCiv.isValidProfession(eProfession) || !casualProfessionProduces(kProfession, eYield))
		{
			continue;
		}
		CvUnit* pUnit = NULL;
		if (pForceUnit != NULL)
		{
			if (!pForceUnit->isColonistLocked() && canHaveCitizenProfession(*pForceUnit, eProfession, true))
			{
				pUnit = pForceUnit;
			}
		}
		else
		{
			pUnit = AI_casualPickCitizen(eProfession);
		}
		if (pUnit == NULL)
		{
			continue;
		}
		int iBestAmount = 0;
		CityPlotTypes eBestPlot = NO_CITY_PLOT;
		FOREACH(CityPlot)
		{
			if (eLoopCityPlot == CITY_HOME_PLOT)
			{
				continue;
			}
			const CvPlot* pLoopPlot = getCityIndexPlot(eLoopCityPlot);
			if (pLoopPlot == NULL || pLoopPlot->isBeingWorked() || !canWork(pLoopPlot))
			{
				continue;
			}
			const ProfessionYieldList kYields = pLoopPlot->calculatePotentialProfessionYieldAmount(eProfession, pUnit, false);
			for (int j = 0; j < kYields.count; ++j)
			{
				if (kYields.yields[j].eYield == eYield && kYields.yields[j].iAmount > iBestAmount)
				{
					iBestAmount = kYields.yields[j].iAmount;
					eBestPlot = eLoopCityPlot;
				}
			}
		}
		if (eBestPlot != NO_CITY_PLOT)
		{
			return AI_casualMoveCitizen(pUnit, eProfession, eBestPlot);
		}
	}
	return false;
}

// Casual 0.26: this colony makes its own tools at the moment (smithy stands, stock below CASUAL_TOOLS_TARGET)
bool CvCityAI::AI_casualNeedsToolMakers() const
{
	if (!isHuman() || getPopulation() < CASUAL_TOOLMAKER_MIN_POP || isImport(YIELD_TOOLS) || getYieldStored(YIELD_TOOLS) >= CASUAL_TOOLS_TARGET)
	{
		return false;
	}
	const BuildingTypes eSmithy = GC.getCivilizationInfo(getCivilizationType()).getCivilizationBuildings(BUILDINGCLASS_BLACKSMITH_HOUSE);
	return eSmithy != NO_BUILDING && isHasConceptualBuilding(eSmithy);
}

// Casual 0.26: after the hammers the tools. While the stock is below CASUAL_TOOLS_TARGET one citizen digs ore and one
// works as blacksmith; only then the others turn to goods. No randomness, locked citizens are never moved.
void CvCityAI::AI_casualToolMakers()
{
	const ProfessionTypes eSmith = AI_casualIndoorProfession(YIELD_TOOLS);
	if (eSmith == NO_PROFESSION || !AI_casualNeedsToolMakers())
	{
		return;
	}
	bool bMiner = false;
	bool bSmith = false;
	for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
	{
		const CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
		if (pLoopUnit == NULL || pLoopUnit->getProfession() == NO_PROFESSION)
		{
			continue;
		}
		const CvProfessionInfo& kLoopProfession = GC.getProfessionInfo(pLoopUnit->getProfession());
		if (kLoopProfession.isWorkPlot() && casualProfessionProduces(kLoopProfession, YIELD_ORE))
		{
			bMiner = true;
		}
		else if (!kLoopProfession.isWorkPlot() && casualProfessionProduces(kLoopProfession, YIELD_TOOLS))
		{
			bSmith = true;
		}
	}
	if (!bMiner && !isImport(YIELD_ORE) && getYieldStored(YIELD_ORE) < CASUAL_ORE_MIN_STOCK)
	{
		bMiner = AI_casualAddPlotWorker(YIELD_ORE, NULL);
	}
	if (!bSmith && (bMiner || getYieldStored(YIELD_ORE) >= CASUAL_SMITH_MIN_ORE))
	{
		CvUnit* pUnit = AI_casualPickCitizen(eSmith);
		if (pUnit != NULL)
		{
			AI_casualMoveCitizen(pUnit, eSmith, NO_CITY_PLOT);
		}
	}
}

// Casual 0.20: human colony without a role (0.21: any size). From size 2 always a lumberjack and a carpenter;
// food producers move only while the food stays >= 0 and experts stay in their trade (AI_casualPickCitizen).
// If only one citizen is free (size 1, or the others are needed for food) it swings between lumber and
// carpentry with hysteresis: carpenter from CASUAL_LUMBER_MIN_STOCK lumber, back to lumber only when the stock
// no longer covers one turn of the carpenter. bHadCarpenter: a carpenter worked before this assignment (unit
// professions are synced state). No randomness; locked citizens are never moved.
void CvCityAI::AI_casualSmallColonyLumber(bool bHadCarpenter)
{
	if (!isProduction())
	{
		return;
	}
	const ProfessionTypes eCarpenter = AI_casualIndoorProfession(YIELD_HAMMERS);
	if (eCarpenter == NO_PROFESSION)
	{
		return;
	}
	CvUnit* pCarpenter = NULL;
	CvUnit* pLumberjack = NULL;
	int iLumberjacks = 0;
	for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
	{
		CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
		if (pLoopUnit == NULL || pLoopUnit->getProfession() == NO_PROFESSION)
		{
			continue;
		}
		const CvProfessionInfo& kLoopProfession = GC.getProfessionInfo(pLoopUnit->getProfession());
		if (!kLoopProfession.isWorkPlot() && casualProfessionProduces(kLoopProfession, YIELD_HAMMERS))
		{
			if (pCarpenter == NULL)
			{
				pCarpenter = pLoopUnit;
			}
		}
		else if (kLoopProfession.isWorkPlot() && casualProfessionProduces(kLoopProfession, YIELD_LUMBER))
		{
			++iLumberjacks;
			pLumberjack = pLoopUnit;
		}
	}
	int iThreshold = CASUAL_LUMBER_MIN_STOCK;
	if (bHadCarpenter)
	{
		const CvUnit* pRefUnit = (pCarpenter != NULL) ? pCarpenter : (m_aPopulationUnits.empty() ? NULL : m_aPopulationUnits[0]);
		iThreshold = std::max(1, (pRefUnit != NULL) ? getProfessionInput(eCarpenter, pRefUnit) : 1);
	}
	const bool bWantCarpenter = (getYieldStored(YIELD_LUMBER) >= iThreshold);

	// 1. lumberjack: from size 2 always, at size 1 only while the stock is low
	if (iLumberjacks == 0 && (getPopulation() >= 2 || !bWantCarpenter))
	{
		if (!AI_casualAddLumberjack() && !bWantCarpenter && pCarpenter != NULL)
		{
			// the only free citizen is the carpenter: back to lumber
			if (AI_casualAddLumberjack(pCarpenter))
			{
				return;
			}
		}
	}

	// 2. carpenter: when lumber is produced now or the stock carries him
	if (pCarpenter == NULL && (bWantCarpenter || getRawYieldProduced(YIELD_LUMBER) > 0))
	{
		CvUnit* pUnit = AI_casualPickCitizen(eCarpenter);
		if (pUnit == NULL && bWantCarpenter && iLumberjacks == 1 && !pLumberjack->isColonistLocked() && canHaveCitizenProfession(*pLumberjack, eCarpenter, false))
		{
			// the only free citizen is the lumberjack and the stock carries a carpenter
			pUnit = pLumberjack;
		}
		if (pUnit != NULL)
		{
			AI_casualMoveCitizen(pUnit, eCarpenter, NO_CITY_PLOT);
		}
	}

	// 3. Casual 0.26: more than enough lumber in stock: the lumberjacks (no experts) work as carpenters until it is used up
	if (getYieldStored(YIELD_LUMBER) >= CASUAL_LUMBER_PLENTY)
	{
		for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
		{
			CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
			if (pLoopUnit == NULL || pLoopUnit->isColonistLocked() || pLoopUnit->getProfession() == NO_PROFESSION)
			{
				continue;
			}
			const CvProfessionInfo& kLoopProfession = GC.getProfessionInfo(pLoopUnit->getProfession());
			if (kLoopProfession.isWorkPlot() && casualProfessionProduces(kLoopProfession, YIELD_LUMBER)
				&& kLoopProfession.LbD_getExpert() != (int)pLoopUnit->getUnitClassType() && canHaveCitizenProfession(*pLoopUnit, eCarpenter, false))
			{
				AI_casualMoveCitizen(pLoopUnit, eCarpenter, NO_CITY_PLOT);
			}
		}
	}
}

// Casual: rule 5 as a separate step after the assignment (independent of the value scale): as many carpenters
// as the lumber supply carries (at least one, with a lumberjack if there is no lumber), one statesman from
// size 6. Bounded (one move per citizen and round), no randomness, locked citizens are never touched.
void CvCityAI::AI_casualBasicNeedsFollowUp(bool bHadCarpenter)
{
	AI_casualBasicNeeds(bHadCarpenter);
	AI_casualToolMakers();
}

void CvCityAI::AI_casualBasicNeeds(bool bHadCarpenter)
{
	if (!m_bCasualCitizenRules)
	{
		// Casual 0.20: human colony without a role (0.21: any size): lumberjack and one carpenter, nothing else;
		// statesmen of such a colony stay with the normal assignment or the player
		AI_casualSmallColonyLumber(bHadCarpenter);
		return;
	}
	if (isProduction() && getRawYieldProduced(YIELD_LUMBER) <= 0 && getYieldStored(YIELD_LUMBER) < CASUAL_LUMBER_MIN_STOCK
		&& AI_casualIndoorProfession(YIELD_HAMMERS) != NO_PROFESSION)
	{
		AI_casualAddLumberjack();
	}
	const int iMaxRounds = getPopulation();
	for (int iRound = 0; iRound < iMaxRounds; ++iRound)
	{
		const ProfessionTypes eNeed = AI_casualNextBasicNeed();
		if (eNeed == NO_PROFESSION)
		{
			return;
		}
		CvUnit* pUnit = AI_casualPickCitizen(eNeed);
		if (pUnit == NULL || !AI_casualMoveCitizen(pUnit, eNeed, NO_CITY_PLOT))
		{
			// the building is full or nobody can move: try the statesman alone, then stop
			if (casualProfessionProduces(GC.getProfessionInfo(eNeed), YIELD_HAMMERS) && getPopulation() >= CASUAL_STATESMAN_MIN_POP)
			{
				const ProfessionTypes eStatesman = AI_casualIndoorProfession(YIELD_BELLS);
				bool bHasStatesman = false;
				for (uint iUnit = 0; iUnit < m_aPopulationUnits.size(); ++iUnit)
				{
					const CvUnit* pLoopUnit = m_aPopulationUnits[iUnit];
					if (pLoopUnit != NULL && pLoopUnit->getProfession() != NO_PROFESSION && !GC.getProfessionInfo(pLoopUnit->getProfession()).isWorkPlot()
						&& casualProfessionProduces(GC.getProfessionInfo(pLoopUnit->getProfession()), YIELD_BELLS))
					{
						bHasStatesman = true;
					}
				}
				if (eStatesman != NO_PROFESSION && !bHasStatesman)
				{
					AI_casualMoveCitizen(AI_casualPickCitizen(eStatesman), eStatesman, NO_CITY_PLOT);
				}
			}
			return;
		}
	}
}

// Casual: forest plots of this city on which a unit is already removing the forest.
int CvCityAI::AI_casualPendingForestClears(const CvPlot* pExcludePlot) const
{
	int iCount = 0;
	FOREACH(CityPlot)
	{
		if (eLoopCityPlot == CITY_HOME_PLOT)
		{
			continue;
		}
		const CvPlot* pLoopPlot = getCityIndexPlot(eLoopCityPlot);
		if (pLoopPlot == NULL || pLoopPlot == pExcludePlot || !CasualEconomy::isForestPlot(pLoopPlot))
		{
			continue;
		}
		const FeatureTypes eFeature = pLoopPlot->getFeatureType();
		// Casual: a clear already chosen for another plot in this pass counts too, so that several
		// pioneers cannot take the forest below the minimum together
		const BuildTypes ePlanned = m_em_eBestBuild.get(eLoopCityPlot);
		if (ePlanned != NO_BUILD && eFeature != NO_FEATURE && GC.getBuildInfo(ePlanned).isFeatureRemove(eFeature))
		{
			++iCount;
			continue;
		}
		CLLNode<IDInfo>* pUnitNode = pLoopPlot->headUnitNode();
		while (pUnitNode != NULL)
		{
			const CvUnit* pLoopUnit = pLoopPlot->getUnitNodeLoop(pUnitNode);
			if (pLoopUnit != NULL && pLoopUnit->getBuildType() != NO_BUILD && GC.getBuildInfo(pLoopUnit->getBuildType()).isFeatureRemove(eFeature))
			{
				++iCount;
				break;
			}
		}
	}
	return iCount;
}
