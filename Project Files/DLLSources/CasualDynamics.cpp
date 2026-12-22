// Casual 0.23: crown orders, market cycles, silver rush, milestones. Rules and sync notes: CasualDynamics.h

#include "CvGameCoreDLL.h"
#include "CasualDynamics.h"
#include "CasualEconomy.h"
#include "CvGameAI.h"
#include "CvPlayerAI.h"
#include "CvMap.h"
#include "CvPlot.h"
#include "CvCity.h"
#include "CvUnit.h"
#include "CvDLLInterfaceIFaceBase.h"

namespace
{
	// all turn numbers are for the speed Casual (train percent 50); speedTurns() adapts them to Casual S and Casual L
	const int BASE_TRAIN_PERCENT = 50;

	// market cycles
	const int MARKET_FIRST_TURN = 20;
	const int MARKET_NOTICE_TURNS = 3;		// not scaled: the players need the three turns to load their ships
	const int MARKET_DURATION = 8;
	const int MARKET_PAUSE = 8;
	const int MARKET_PAUSE_RAND = 6;
	const int MARKET_BOOM_CHANCE = 60;
	const int MARKET_BOOM_PERCENT = 150;
	const int MARKET_CRASH_PERCENT = 65;

	// crown orders
	const int ORDER_FIRST_TURN = 25;
	const int ORDER_DURATION = 12;
	const int ORDER_PAUSE = 8;
	const int ORDER_PAUSE_RAND = 6;
	const int ORDER_STEP = 50;
	const int ORDER_MIN = 100;
	const int ORDER_MAX_PER_PLAYER = 400;
	const int ORDER_PRODUCTION_PERCENT = 60;	// share of the production until the end that the crown asks for
	const int ORDER_STOCK_PERCENT = 50;
	const int ORDER_REWARD_PERCENT = 75;		// gold: share of the goods' value, on top of the normal sale
	const int ORDER_GOLD_MIN = 200;				// gold for each player
	const int ORDER_GOLD_MAX = 1200;
	const int ORDER_TRAVEL_TURNS = 3;			// what is produced in the last turns cannot arrive in time
	const int ORDER_TAX_CUT = 4;
	const int ORDER_TAX_PENALTY = 2;
	const int ORDER_MERCY_PERCENT = 50;			// half delivered: no penalty
	const char* const ORDER_EXPERTS[] = { "UNITCLASS_FARMER", "UNITCLASS_LUMBERJACK", "UNITCLASS_CARPENTER" };
	const int NUM_ORDER_EXPERTS = sizeof(ORDER_EXPERTS) / sizeof(ORDER_EXPERTS[0]);

	// silver rush
	const int SILVER_END_PERCENT = 60;			// an opened deposit runs out after 60 to 80 percent of the planned turns
	const int SILVER_END_PERCENT_RAND = 21;
	const int SILVER_MIN_TURNS = 30;			// but a deposit opened late still lasts this long
	const int SILVER_RUSH_TURNS = 20;			// extra silver in the first turns
	const int SILVER_RUSH_BONUS_PERCENT = 50;
	const int SILVER_WARN_TURNS = 12;

	// milestones
	const int MILESTONE_COLONIES_PER_PLAYER = 2;
	const int MILESTONE_TRADE_PER_PLAYER = 1000;
	const int MILESTONE_VARIETY_GOODS = 6;
	const int MILESTONE_BELLS_PER_PLAYER = 400;
	const int MILESTONE_POPULATION_PER_PLAYER = 12;
	const int MILESTONE_GOLD_COLONIES = 200;
	const int MILESTONE_GOLD_TRADE = 300;
	const int MILESTONE_TOOLS = 50;
	const int MILESTONE_TAX_CUT = 3;

	const int SAVE_VERSION = 2;	// 2: silver deposits end at a date (1: after an amount)

	int speedTurns(int iTurns)
	{
		const int iPercent = GC.getGameSpeedInfo(GC.getGameINLINE().getGameSpeedType()).getTrainPercent();
		return std::max(1, (iTurns * iPercent + BASE_TRAIN_PERCENT / 2) / BASE_TRAIN_PERCENT);
	}

	// length of the game as planned by its speed (110, 160, 240 turns); the game may go on longer
	int plannedTurns()
	{
		const CvGameSpeedInfo& kSpeed = GC.getGameSpeedInfo(GC.getGameINLINE().getGameSpeedType());
		int iTurns = 0;
		for (int i = 0; i < kSpeed.getNumTurnIncrements(); ++i)
		{
			iTurns += kSpeed.getGameTurnInfo(i).iNumGameTurnsPerIncrement;
		}
		return iTurns;
	}

	// mineral deposits that also give ore do not count, they stay
	bool isSilverDeposit(const CvPlot* pPlot)
	{
		if (pPlot->getBonusType() == NO_BONUS)
		{
			return false;
		}
		const CvBonusInfo& kBonus = GC.getBonusInfo(pPlot->getBonusType());
		return kBonus.getYieldChange(YIELD_GOLD) > 0 && kBonus.getYieldChange(YIELD_ORE) <= 0;
	}

	// the humans who play together; players who declared independence have no king any more
	bool isTeamPlayer(const CvPlayer& kPlayer, bool bWithRevolution)
	{
		return kPlayer.isAlive() && kPlayer.isHuman() && kPlayer.is(CIV_CATEGORY_COLONIAL) && kPlayer.getParent() != NO_PLAYER
			&& (bWithRevolution || !kPlayer.isInRevolution());
	}

	int countTeamPlayers(bool bWithRevolution)
	{
		int iCount = 0;
		for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
		{
			if (isTeamPlayer(GET_PLAYER(ePlayer), bWithRevolution))
			{
				++iCount;
			}
		}
		return iCount;
	}

	void tellPlayer(PlayerTypes ePlayer, const CvWString& szText, ColorTypes eColor, const CvPlot* pPlot = NULL)
	{
		if (pPlot != NULL)
		{
			gDLL->UI().addPlayerMessage(ePlayer, false, GC.getEVENT_MESSAGE_TIME(), szText, pPlot, "AS2D_CIVIC_ADOPT", MESSAGE_TYPE_MINOR_EVENT, NULL, eColor, true, true);
		}
		else
		{
			gDLL->UI().addPlayerMessage(ePlayer, false, GC.getEVENT_MESSAGE_TIME(), szText, "AS2D_CIVIC_ADOPT", MESSAGE_TYPE_MINOR_EVENT, NULL, eColor);
		}
	}

	void tellTeam(const CvWString& szText, ColorTypes eColor)
	{
		for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
		{
			if (isTeamPlayer(GET_PLAYER(ePlayer), true))
			{
				tellPlayer(ePlayer, szText, eColor);
			}
		}
	}

	// goods the players produce: stock and production of all their colonies, only goods every player may sell in Europe
	struct TeamGood
	{
		YieldTypes eYield;
		int iStock;
		int iNet;
	};

	void collectTeamGoods(std::vector<TeamGood>& aGoods)
	{
		for (YieldTypes eYield = FIRST_YIELD; eYield < NUM_CARGO_YIELD_TYPES; ++eYield)
		{
			if (eYield == YIELD_FOOD || eYield == YIELD_LUMBER || eYield == YIELD_STONE || eYield == YIELD_HORSES
				|| eYield == YIELD_TOOLS || eYield == YIELD_MUSKETS || eYield == YIELD_CANNONS || eYield == YIELD_HOUSEHOLD_GOODS)
			{
				continue;	// what the colonies need themselves or buy in Europe
			}
			TeamGood kGood;
			kGood.eYield = eYield;
			kGood.iStock = 0;
			kGood.iNet = 0;
			bool bTradeable = true;
			for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
			{
				const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
				if (!isTeamPlayer(kPlayer, false))
				{
					continue;
				}
				if (!kPlayer.isYieldEuropeTradable(eYield))
				{
					bTradeable = false;
					break;
				}
				int iLoop;
				for (CvCity* pCity = kPlayer.firstCity(&iLoop); pCity != NULL; pCity = kPlayer.nextCity(&iLoop))
				{
					kGood.iStock += pCity->getYieldStored(eYield);
					kGood.iNet += std::max(0, pCity->calculateNetYield(eYield));
				}
			}
			if (bTradeable && kGood.iNet >= 2)
			{
				aGoods.push_back(kGood);
			}
		}
	}

	UnitTypes unitOfClass(const CvPlayer& kPlayer, const char* szUnitClass)
	{
		const int iClass = GC.getInfoTypeForString(szUnitClass, true);
		if (iClass < 0)
		{
			return NO_UNIT;
		}
		return (UnitTypes)GC.getCivilizationInfo(kPlayer.getCivilizationType()).getCivilizationUnits((UnitClassTypes)iClass);
	}

	UnitTypes orderExpert(const CvPlayer& kPlayer, int iExpert)
	{
		if (iExpert < 0 || iExpert >= NUM_ORDER_EXPERTS)
		{
			return NO_UNIT;
		}
		return unitOfClass(kPlayer, ORDER_EXPERTS[iExpert]);
	}

	void giveEuropeUnit(CvPlayer& kPlayer, UnitTypes eUnit)
	{
		if (eUnit != NO_UNIT)
		{
			kPlayer.initEuropeUnit(eUnit);
			gDLL->getInterfaceIFace()->setDirty(EuropeScreen_DIRTY_BIT, true);
		}
	}

	void cutTax(CvPlayer& kPlayer, int iPoints)
	{
		const int iChange = std::min(iPoints, kPlayer.getTaxRate());
		if (iChange > 0)
		{
			kPlayer.changeTaxRate(-iChange);
		}
	}

	bool hasTeachLevel(int iLevel)
	{
		for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
		{
			const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
			if (!isTeamPlayer(kPlayer, true))
			{
				continue;
			}
			int iLoop;
			for (CvCity* pCity = kPlayer.firstCity(&iLoop); pCity != NULL; pCity = kPlayer.nextCity(&iLoop))
			{
				for (BuildingTypes eBuilding = FIRST_BUILDING; eBuilding < NUM_BUILDING_TYPES; ++eBuilding)
				{
					if (GC.getBuildingInfo(eBuilding).NBMOD_GetTeachLevel() >= iLevel && pCity->isHasRealBuilding(eBuilding))
					{
						return true;
					}
				}
			}
		}
		return false;
	}
}

CasualDynamics::CasualDynamics()
{
	reset();
}

void CasualDynamics::reset()
{
	m_iMarketYield = NO_YIELD;
	m_iMarketPercent = 100;
	m_iMarketStart = -1;
	m_iMarketEnd = -1;
	m_iMarketNext = -1;
	m_iMarketLast = NO_YIELD;

	m_iOrderYield = NO_YIELD;
	m_iOrderTarget = 0;
	m_iOrderDelivered = 0;
	m_iOrderEnd = -1;
	m_iOrderReward = REWARD_GOLD;
	m_iOrderAmount = 0;
	m_iOrderNext = -1;

	m_iSoldTotal = 0;
	m_iBellsTotal = 0;
	for (int i = 0; i < NUM_MILESTONES; ++i)
	{
		m_aiMilestoneTurn[i] = -1;
	}
	m_aiSoldYields.clear();
	m_aMines.clear();
}

void CasualDynamics::doTurn()
{
	const CvGame& kGame = GC.getGameINLINE();
	if (kGame.isOption(GAMEOPTION_MARKET_CYCLES))
	{
		doMarket();
	}
	if (kGame.isOption(GAMEOPTION_CROWN_ORDERS))
	{
		doCrownOrder();
	}
	if (kGame.isOption(GAMEOPTION_SILVER_RUSH))
	{
		doSilver();
	}
	if (kGame.isOption(GAMEOPTION_MILESTONES))
	{
		doMilestones();
	}
}

void CasualDynamics::onTradeInEurope(const CvPlayer& kPlayer, YieldTypes eYield, int iAmount)
{
	// purchases (negative) are subtracted: the goods lose their mark when they are stored or merged, so counting sales
	// alone would let the players meet an order with goods bought in the harbour
	if (!isTeamPlayer(kPlayer, true))
	{
		return;
	}
	if (m_iOrderYield == eYield)
	{
		m_iOrderDelivered += iAmount;
	}
	m_iSoldTotal += iAmount;
	if (iAmount > 0 && std::find(m_aiSoldYields.begin(), m_aiSoldYields.end(), (int)eYield) == m_aiSoldYields.end())
	{
		m_aiSoldYields.push_back(eYield);
	}
}

// ---------------------------------------------------------------------------------
// market cycles: one good at a time is worth more or less in Europe, announced three turns ahead

int CasualDynamics::getMarketPrice(YieldTypes eYield, int iBasePrice, bool bPlayerBuys) const
{
	if (eYield != m_iMarketYield || iBasePrice <= 0)
	{
		return iBasePrice;
	}
	const int iTurn = GC.getGameINLINE().getGameTurn();
	if (iTurn >= m_iMarketEnd)
	{
		return iBasePrice;
	}
	if (bPlayerBuys)
	{
		// the boom counts from its announcement, a slump never does
		return std::max(iBasePrice, (iBasePrice * m_iMarketPercent + 50) / 100);
	}
	if (iTurn < m_iMarketStart)
	{
		return iBasePrice;
	}
	return std::max(1, (iBasePrice * m_iMarketPercent + 50) / 100);	// rounded: raw goods cost only 2 to 5
}

void CasualDynamics::doMarket()
{
	CvGame& kGame = GC.getGameINLINE();
	const int iTurn = kGame.getGameTurn() + 1;	// doTurn runs before the turn number goes up: the turn the players see next

	if (m_iMarketYield != NO_YIELD)
	{
		const wchar* szName = GC.getYieldInfo((YieldTypes)m_iMarketYield).getTextKeyWide();
		const bool bBoom = (m_iMarketPercent > 100);
		if (iTurn == m_iMarketStart)
		{
			tellTeam(gDLL->getText(bBoom ? "TXT_KEY_CASUAL_MARKET_BOOM" : "TXT_KEY_CASUAL_MARKET_CRASH", szName, abs(m_iMarketPercent - 100), m_iMarketEnd - m_iMarketStart), bBoom ? COLOR_GREEN : COLOR_RED);
			gDLL->getInterfaceIFace()->setDirty(EuropeScreen_DIRTY_BIT, true);
		}
		else if (iTurn >= m_iMarketEnd)
		{
			tellTeam(gDLL->getText("TXT_KEY_CASUAL_MARKET_OVER", szName), COLOR_WHITE);
			m_iMarketLast = m_iMarketYield;
			m_iMarketYield = NO_YIELD;
			m_iMarketNext = iTurn + speedTurns(MARKET_PAUSE + kGame.getSorenRandNum(MARKET_PAUSE_RAND, "Casual market pause"));
			gDLL->getInterfaceIFace()->setDirty(EuropeScreen_DIRTY_BIT, true);
		}
		return;
	}

	if (m_iMarketNext < 0)
	{
		m_iMarketNext = kGame.getStartTurn() + speedTurns(MARKET_FIRST_TURN);
	}
	if (iTurn < m_iMarketNext)
	{
		return;
	}

	std::vector<TeamGood> aGoods;
	collectTeamGoods(aGoods);
	for (uint i = 0; i < aGoods.size(); ++i)
	{
		if (aGoods[i].eYield == m_iMarketLast)
		{
			aGoods.erase(aGoods.begin() + i);
			break;
		}
	}
	if (aGoods.empty())
	{
		m_iMarketNext = iTurn + MARKET_NOTICE_TURNS;	// nobody has goods to sell yet
		return;
	}

	m_iMarketYield = aGoods[kGame.getSorenRandNum(aGoods.size(), "Casual market good")].eYield;
	m_iMarketPercent = (kGame.getSorenRandNum(100, "Casual market direction") < MARKET_BOOM_CHANCE) ? MARKET_BOOM_PERCENT : MARKET_CRASH_PERCENT;
	m_iMarketStart = iTurn + MARKET_NOTICE_TURNS;
	m_iMarketEnd = m_iMarketStart + speedTurns(MARKET_DURATION);
	tellTeam(gDLL->getText((m_iMarketPercent > 100) ? "TXT_KEY_CASUAL_MARKET_BOOM_SOON" : "TXT_KEY_CASUAL_MARKET_CRASH_SOON",
		GC.getYieldInfo((YieldTypes)m_iMarketYield).getTextKeyWide(), abs(m_iMarketPercent - 100), MARKET_NOTICE_TURNS), COLOR_YELLOW);
}

// ---------------------------------------------------------------------------------
// crown orders: the crown asks all players together for a good

// Casual 0.24: turns whose production can still arrive in time; silver only as long as a deposit of the players lasts
int CasualDynamics::orderTurns(YieldTypes eYield, int iDuration) const
{
	const int iTurns = std::max(1, iDuration - ORDER_TRAVEL_TURNS);
	if (eYield != YIELD_GOLD || m_aMines.empty())
	{
		return iTurns;
	}
	int iBest = 0;
	for (uint i = 0; i < m_aMines.size(); ++i)
	{
		const CvPlot* pPlot = GC.getMap().plotByIndexINLINE(m_aMines[i].iPlot);
		if (pPlot != NULL && pPlot->getOwnerINLINE() != NO_PLAYER && GET_PLAYER(pPlot->getOwnerINLINE()).isHuman())
		{
			iBest = std::max(iBest, m_aMines[i].iEnd - GC.getGameINLINE().getGameTurn());
		}
	}
	return std::min(iTurns, iBest);
}

void CasualDynamics::doCrownOrder()
{
	CvGame& kGame = GC.getGameINLINE();
	const int iTurn = kGame.getGameTurn() + 1;
	const int iPlayers = countTeamPlayers(false);

	if (m_iOrderYield != NO_YIELD)
	{
		if (iPlayers == 0)
		{
			m_iOrderYield = NO_YIELD;	// everybody declared independence: the order is void
		}
		else if (m_iOrderDelivered >= m_iOrderTarget)
		{
			finishOrder(true);
		}
		else if (iTurn >= m_iOrderEnd)
		{
			finishOrder(false);
		}
		return;
	}
	if (iPlayers == 0)
	{
		return;
	}

	if (m_iOrderNext < 0)
	{
		m_iOrderNext = kGame.getStartTurn() + speedTurns(ORDER_FIRST_TURN);
	}
	if (iTurn < m_iOrderNext)
	{
		return;
	}

	std::vector<TeamGood> aGoods;
	collectTeamGoods(aGoods);
	const int iDuration = speedTurns(ORDER_DURATION);
	// only goods of which the players can deliver the smallest order without buying
	std::vector<TeamGood> aOrders;
	for (uint i = 0; i < aGoods.size(); ++i)
	{
		if (aGoods[i].iStock + aGoods[i].iNet * orderTurns(aGoods[i].eYield, iDuration) >= CasualEconomy::scaleToSpeed(ORDER_MIN) * 3 / 2)
		{
			aOrders.push_back(aGoods[i]);
		}
	}
	if (aOrders.empty())
	{
		m_iOrderNext = iTurn + MARKET_NOTICE_TURNS;
		return;
	}

	const TeamGood kGood = aOrders[kGame.getSorenRandNum(aOrders.size(), "Casual crown order good")];
	int iTarget = kGood.iStock * ORDER_STOCK_PERCENT / 100 + kGood.iNet * orderTurns(kGood.eYield, iDuration) * ORDER_PRODUCTION_PERCENT / 100;
	iTarget = iTarget / ORDER_STEP * ORDER_STEP;
	// Casual 0.41: limits and rewards follow the speed (an order lasts 8, 12 or 18 turns)
	iTarget = std::min(iTarget, CasualEconomy::scaleToSpeed(ORDER_MAX_PER_PLAYER) * iPlayers);
	iTarget = std::max(iTarget, CasualEconomy::scaleToSpeed(ORDER_MIN));

	// value of the goods at the mean price of the kings; the lowest tax decides whether a tax cut is worth anything
	int iPrice = 0;
	int iLowestTax = 100;
	bool bExpert = true;
	const int iExpert = kGame.getSorenRandNum(NUM_ORDER_EXPERTS, "Casual crown order expert");
	for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
	{
		const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
		if (isTeamPlayer(kPlayer, false))
		{
			iPrice += GET_PLAYER(kPlayer.getParent()).getYieldBasePrice(kGood.eYield);
			iLowestTax = std::min(iLowestTax, kPlayer.getTaxRate());
			if (orderExpert(kPlayer, iExpert) == NO_UNIT)
			{
				bExpert = false;
			}
		}
	}

	m_iOrderYield = kGood.eYield;
	m_iOrderTarget = iTarget;
	m_iOrderDelivered = 0;
	m_iOrderEnd = iTurn + iDuration;
	m_iOrderReward = kGame.getSorenRandNum(NUM_REWARDS, "Casual crown order reward");
	if ((m_iOrderReward == REWARD_TAX && iLowestTax < ORDER_TAX_CUT) || (m_iOrderReward == REWARD_EXPERT && !bExpert))
	{
		m_iOrderReward = REWARD_GOLD;
	}
	switch (m_iOrderReward)
	{
	case REWARD_EXPERT:
		m_iOrderAmount = iExpert;
		break;
	case REWARD_TAX:
		m_iOrderAmount = ORDER_TAX_CUT;
		break;
	default:
		// iPrice is the sum over the players, so the division by their number happens twice: mean price and share
		m_iOrderAmount = std::max(CasualEconomy::scaleToSpeed(ORDER_GOLD_MIN), iTarget * iPrice / iPlayers * ORDER_REWARD_PERCENT / 100 / iPlayers);
		m_iOrderAmount = std::min(CasualEconomy::scaleToSpeed(ORDER_GOLD_MAX), m_iOrderAmount) / 10 * 10;
		break;
	}

	for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
	{
		const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
		if (isTeamPlayer(kPlayer, false))
		{
			CvWString szReward;
			if (m_iOrderReward == REWARD_EXPERT)
			{
				szReward = gDLL->getText("TXT_KEY_CASUAL_ORDER_REWARD_EXPERT", GC.getUnitInfo(orderExpert(kPlayer, m_iOrderAmount)).getTextKeyWide());
			}
			else
			{
				szReward = gDLL->getText((m_iOrderReward == REWARD_TAX) ? "TXT_KEY_CASUAL_ORDER_REWARD_TAX" : "TXT_KEY_CASUAL_ORDER_REWARD_GOLD", m_iOrderAmount);
			}
			tellPlayer(ePlayer, gDLL->getText("TXT_KEY_CASUAL_ORDER_NEW", m_iOrderTarget, GC.getYieldInfo(kGood.eYield).getTextKeyWide(), iDuration, szReward.GetCString()), COLOR_YELLOW);
		}
	}
}

void CasualDynamics::finishOrder(bool bSuccess)
{
	CvGame& kGame = GC.getGameINLINE();
	const wchar* szName = GC.getYieldInfo((YieldTypes)m_iOrderYield).getTextKeyWide();
	const bool bMercy = !bSuccess && (m_iOrderDelivered * 100 >= m_iOrderTarget * ORDER_MERCY_PERCENT);

	for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
	{
		CvPlayer& kPlayer = GET_PLAYER(ePlayer);
		if (!isTeamPlayer(kPlayer, false))
		{
			continue;
		}
		if (bSuccess)
		{
			CvWString szReward;
			const UnitTypes eExpert = (m_iOrderReward == REWARD_EXPERT) ? orderExpert(kPlayer, m_iOrderAmount) : NO_UNIT;
			if (eExpert != NO_UNIT)
			{
				szReward = gDLL->getText("TXT_KEY_CASUAL_ORDER_REWARD_EXPERT", GC.getUnitInfo(eExpert).getTextKeyWide());
				giveEuropeUnit(kPlayer, eExpert);
			}
			else if (m_iOrderReward == REWARD_TAX)
			{
				szReward = gDLL->getText("TXT_KEY_CASUAL_ORDER_REWARD_TAX", m_iOrderAmount);
				cutTax(kPlayer, m_iOrderAmount);
			}
			else if (m_iOrderReward == REWARD_GOLD)
			{
				szReward = gDLL->getText("TXT_KEY_CASUAL_ORDER_REWARD_GOLD", m_iOrderAmount);
				kPlayer.changeGold(m_iOrderAmount);
			}
			tellPlayer(ePlayer, gDLL->getText("TXT_KEY_CASUAL_ORDER_DONE", m_iOrderTarget, szName, szReward.GetCString()), COLOR_GREEN);
		}
		else if (bMercy)
		{
			tellPlayer(ePlayer, gDLL->getText("TXT_KEY_CASUAL_ORDER_HALF", std::max(0, m_iOrderDelivered), m_iOrderTarget, szName), COLOR_WHITE);
		}
		else
		{
			const int iPenalty = std::max(0, std::min(ORDER_TAX_PENALTY, kPlayer.NBMOD_GetMaxTaxRate() - kPlayer.getTaxRate()));
			tellPlayer(ePlayer, gDLL->getText("TXT_KEY_CASUAL_ORDER_FAILED", std::max(0, m_iOrderDelivered), m_iOrderTarget, szName, iPenalty), COLOR_RED);
			if (iPenalty > 0)
			{
				kPlayer.changeTaxRate(iPenalty);
			}
		}
	}

	m_iOrderYield = NO_YIELD;
	m_iOrderNext = kGame.getGameTurn() + 1 + speedTurns(ORDER_PAUSE + kGame.getSorenRandNum(ORDER_PAUSE_RAND, "Casual crown order pause"));
}

// ---------------------------------------------------------------------------------
// silver rush: a silver deposit pays extra in the first turns and runs out late in the game

void CasualDynamics::doSilver()
{
	CvGame& kGame = GC.getGameINLINE();
	const int iTurn = kGame.getGameTurn();
	for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
	{
		const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
		if (!kPlayer.isAlive() || !kPlayer.is(CIV_CATEGORY_COLONIAL))
		{
			continue;
		}
		int iLoop;
		for (CvCity* pCity = kPlayer.firstCity(&iLoop); pCity != NULL; pCity = kPlayer.nextCity(&iLoop))
		{
			if (pCity->isOccupation())
			{
				continue;	// produces nothing
			}
			for (CityPlotTypes eCityPlot = FIRST_CITY_PLOT; eCityPlot < NUM_CITY_PLOTS; ++eCityPlot)
			{
				CvPlot* pPlot = pCity->getCityIndexPlot(eCityPlot);
				if (pPlot == NULL || !isSilverDeposit(pPlot))
				{
					continue;
				}
				if (!pCity->isPlotProducingYields(pPlot))
				{
					continue;
				}
				const CvUnit* pUnit = pCity->getUnitWorkingPlot(pPlot);
				if (pUnit == NULL || pUnit->getProfession() == NO_PROFESSION)
				{
					continue;
				}
				const CvProfessionInfo& kProfession = GC.getProfessionInfo(pUnit->getProfession());
				bool bSilver = false;
				for (int i = 0; i < kProfession.getNumYieldsProduced(); ++i)
				{
					if (kProfession.getYieldsProduced(i) == YIELD_GOLD)
					{
						bSilver = true;
					}
				}
				const int iYield = bSilver ? pPlot->calculatePotentialYield(YIELD_GOLD, pUnit, false) : 0;
				if (iYield <= 0)
				{
					continue;
				}

				const int iPlot = GC.getMap().plotNumINLINE(pPlot->getX_INLINE(), pPlot->getY_INLINE());
				int iMine = -1;
				for (uint i = 0; i < m_aMines.size(); ++i)
				{
					if (m_aMines[i].iPlot == iPlot)
					{
						iMine = i;
						break;
					}
				}
				if (iMine < 0)
				{
					SilverMine kNew;
					kNew.iPlot = iPlot;
					kNew.iStart = iTurn;
					const int iPercent = SILVER_END_PERCENT + kGame.getSorenRandNum(SILVER_END_PERCENT_RAND, "Casual silver deposit end");
					kNew.iEnd = std::max(kGame.getStartTurn() + plannedTurns() * iPercent / 100, iTurn + speedTurns(SILVER_MIN_TURNS));
					kNew.iWarned = 0;
					m_aMines.push_back(kNew);
					iMine = m_aMines.size() - 1;
					if (kPlayer.isHuman())
					{
						tellPlayer(ePlayer, gDLL->getText("TXT_KEY_CASUAL_SILVER_RUSH", pCity->getNameKey(), speedTurns(SILVER_RUSH_TURNS), SILVER_RUSH_BONUS_PERCENT, kNew.iEnd - iTurn), COLOR_YELLOW, pPlot);
					}
				}
				if (iTurn < m_aMines[iMine].iStart + speedTurns(SILVER_RUSH_TURNS))
				{
					pCity->changeYieldStored(YIELD_GOLD, std::max(1, (iYield * SILVER_RUSH_BONUS_PERCENT + 50) / 100));
				}
			}
		}
	}

	// an opened deposit runs out on its date, whether it is worked at the moment or not
	for (uint i = 0; i < m_aMines.size(); )
	{
		SilverMine& kMine = m_aMines[i];
		CvPlot* pPlot = GC.getMap().plotByIndexINLINE(kMine.iPlot);
		if (pPlot == NULL || !isSilverDeposit(pPlot))
		{
			m_aMines.erase(m_aMines.begin() + i);	// gone for another reason, for example an event
			continue;
		}
		const int iLeft = kMine.iEnd - iTurn;
		CvCity* pCity = pPlot->getWorkingCity();
		const PlayerTypes eOwner = pPlot->getOwnerINLINE();
		const bool bTell = pCity != NULL && eOwner != NO_PLAYER && GET_PLAYER(eOwner).isHuman();
		if (iLeft <= 0)
		{
			if (bTell)
			{
				tellPlayer(eOwner, gDLL->getText("TXT_KEY_CASUAL_SILVER_EMPTY", pCity->getNameKey()), COLOR_RED, pPlot);
			}
			m_aMines.erase(m_aMines.begin() + i);
			pPlot->setBonusType(NO_BONUS);
			if (pCity != NULL)
			{
				pCity->AI_setAssignWorkDirty(true);
			}
			continue;
		}
		if (kMine.iWarned == 0 && iLeft <= speedTurns(SILVER_WARN_TURNS))
		{
			kMine.iWarned = 1;
			if (bTell)
			{
				tellPlayer(eOwner, gDLL->getText("TXT_KEY_CASUAL_SILVER_LOW", pCity->getNameKey(), iLeft), COLOR_YELLOW, pPlot);
			}
		}
		++i;
	}
}

// ---------------------------------------------------------------------------------
// milestones: reached by all players together, the reward goes to everyone

int CasualDynamics::milestoneTarget(int iMilestone) const
{
	const int iPlayers = std::max(1, countTeamPlayers(true));
	switch (iMilestone)
	{
	case MILESTONE_COLONIES: return MILESTONE_COLONIES_PER_PLAYER * iPlayers;
	case MILESTONE_TRADE: return speedTurns(MILESTONE_TRADE_PER_PLAYER * iPlayers);
	case MILESTONE_VARIETY: return MILESTONE_VARIETY_GOODS;
	case MILESTONE_BELLS: return speedTurns(MILESTONE_BELLS_PER_PLAYER * iPlayers);
	case MILESTONE_POPULATION: return MILESTONE_POPULATION_PER_PLAYER * iPlayers;
	}
	return 1;	// school and university
}

// the number the milestone text names (gold or tools); 0 = the text names none
int CasualDynamics::milestoneReward(int iMilestone) const
{
	switch (iMilestone)
	{
	case MILESTONE_COLONIES: return CasualEconomy::scaleToSpeed(MILESTONE_GOLD_COLONIES);
	case MILESTONE_TRADE: return CasualEconomy::scaleToSpeed(MILESTONE_GOLD_TRADE);
	case MILESTONE_VARIETY: return CasualEconomy::scaleToSpeed(MILESTONE_TOOLS);
	}
	return 0;
}

int CasualDynamics::milestoneProgress(int iMilestone) const
{
	int iCount = 0;
	switch (iMilestone)
	{
	case MILESTONE_COLONIES:
	case MILESTONE_POPULATION:
		for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
		{
			const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
			if (isTeamPlayer(kPlayer, true))
			{
				if (iMilestone == MILESTONE_COLONIES)
				{
					iCount += kPlayer.getNumCities();
				}
				else
				{
					int iLoop;
					for (CvCity* pCity = kPlayer.firstCity(&iLoop); pCity != NULL; pCity = kPlayer.nextCity(&iLoop))
					{
						iCount += pCity->getPopulation();
					}
				}
			}
		}
		return iCount;
	case MILESTONE_SCHOOL: return hasTeachLevel(1) ? 1 : 0;
	case MILESTONE_UNIVERSITY: return hasTeachLevel(3) ? 1 : 0;
	case MILESTONE_TRADE: return std::max(0, m_iSoldTotal);
	case MILESTONE_VARIETY: return m_aiSoldYields.size();
	case MILESTONE_BELLS: return m_iBellsTotal;
	}
	return 0;
}

void CasualDynamics::doMilestones()
{
	if (countTeamPlayers(true) == 0)
	{
		return;
	}
	for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
	{
		const CvPlayer& kPlayer = GET_PLAYER(ePlayer);
		if (isTeamPlayer(kPlayer, true))
		{
			int iLoop;
			for (CvCity* pCity = kPlayer.firstCity(&iLoop); pCity != NULL; pCity = kPlayer.nextCity(&iLoop))
			{
				m_iBellsTotal += std::max(0, pCity->calculateNetYield(YIELD_BELLS));
			}
		}
	}
	for (int i = 0; i < NUM_MILESTONES; ++i)
	{
		if (m_aiMilestoneTurn[i] < 0 && milestoneProgress(i) >= milestoneTarget(i))
		{
			m_aiMilestoneTurn[i] = GC.getGameINLINE().getGameTurn() + 1;
			giveMilestone(i);
		}
	}
}

void CasualDynamics::giveMilestone(int iMilestone)
{
	// the texts name the reward: keep TXT_KEY_CASUAL_MILESTONE_<n> in step with the cases below
	CvWString szKey;
	szKey.Format(L"TXT_KEY_CASUAL_MILESTONE_%d", iMilestone);
	const CvWString szWhat = gDLL->getText(szKey, milestoneTarget(iMilestone), milestoneReward(iMilestone));

	for (PlayerTypes ePlayer = FIRST_PLAYER; ePlayer < NUM_PLAYER_TYPES; ++ePlayer)
	{
		CvPlayer& kPlayer = GET_PLAYER(ePlayer);
		if (!isTeamPlayer(kPlayer, true))
		{
			continue;
		}
		tellPlayer(ePlayer, gDLL->getText("TXT_KEY_CASUAL_MILESTONE_DONE", szWhat.GetCString()), COLOR_GREEN);
		switch (iMilestone)
		{
		case MILESTONE_COLONIES:
			kPlayer.changeGold(CasualEconomy::scaleToSpeed(MILESTONE_GOLD_COLONIES));
			break;
		case MILESTONE_TRADE:
			kPlayer.changeGold(CasualEconomy::scaleToSpeed(MILESTONE_GOLD_TRADE));
			break;
		case MILESTONE_VARIETY:
			if (kPlayer.getCapitalCity() != NULL)
			{
				kPlayer.getCapitalCity()->changeYieldStored(YIELD_TOOLS, CasualEconomy::scaleToSpeed(MILESTONE_TOOLS));
			}
			else
			{
				kPlayer.changeGold(CasualEconomy::scaleToSpeed(MILESTONE_GOLD_COLONIES));
			}
			break;
		case MILESTONE_BELLS:
			if (kPlayer.isInRevolution())
			{
				kPlayer.changeGold(CasualEconomy::scaleToSpeed(MILESTONE_GOLD_TRADE));
			}
			else
			{
				cutTax(kPlayer, MILESTONE_TAX_CUT);
			}
			break;
		case MILESTONE_SCHOOL:
		case MILESTONE_POPULATION:
		case MILESTONE_UNIVERSITY:
			if (!kPlayer.canTradeWithEurope())
			{
				kPlayer.changeGold(CasualEconomy::scaleToSpeed(MILESTONE_GOLD_TRADE));	// nobody sails from Europe any more
			}
			else
			{
				giveEuropeUnit(kPlayer, unitOfClass(kPlayer, (iMilestone == MILESTONE_UNIVERSITY) ? "UNITCLASS_STATESMAN" : "UNITCLASS_COLONIST"));
			}
			break;
		}
	}
}

// ---------------------------------------------------------------------------------
// display and savegame

int CasualDynamics::getOpenOrder(YieldTypes eYield) const
{
	return (eYield != NO_YIELD && m_iOrderYield == eYield) ? std::max(0, m_iOrderTarget - m_iOrderDelivered) : 0;
}

int CasualDynamics::getValue(int iKey, int iIndex) const
{
	switch (iKey)
	{
	case KEY_MARKET_YIELD: return m_iMarketYield;
	case KEY_MARKET_PERCENT: return m_iMarketPercent;
	case KEY_MARKET_START: return m_iMarketStart;
	case KEY_MARKET_END: return m_iMarketEnd;
	case KEY_ORDER_YIELD: return m_iOrderYield;
	case KEY_ORDER_TARGET: return m_iOrderTarget;
	case KEY_ORDER_DELIVERED: return std::max(0, m_iOrderDelivered);
	case KEY_ORDER_END: return m_iOrderEnd;
	case KEY_ORDER_REWARD: return m_iOrderReward;
	case KEY_ORDER_AMOUNT: return m_iOrderAmount;
	case KEY_ORDER_UNIT: return (m_iOrderReward == REWARD_EXPERT && m_iOrderAmount >= 0 && m_iOrderAmount < NUM_ORDER_EXPERTS) ? GC.getInfoTypeForString(ORDER_EXPERTS[m_iOrderAmount], true) : -1;
	case KEY_SILVER_COUNT: return m_aMines.size();
	case KEY_MILESTONE_COUNT: return NUM_MILESTONES;
	}
	if (iKey >= KEY_SILVER_PLOT && iKey <= KEY_SILVER_RUSH && iIndex >= 0 && iIndex < (int)m_aMines.size())
	{
		const SilverMine& kMine = m_aMines[iIndex];
		switch (iKey)
		{
		case KEY_SILVER_PLOT: return kMine.iPlot;
		case KEY_SILVER_TURNS: return std::max(0, kMine.iEnd - GC.getGameINLINE().getGameTurn() + 1);	// with the running turn
		case KEY_SILVER_WARN: return kMine.iWarned;
		case KEY_SILVER_RUSH: return std::max(0, kMine.iStart + speedTurns(SILVER_RUSH_TURNS) - GC.getGameINLINE().getGameTurn());
		}
	}
	if (iKey >= KEY_MILESTONE_TURN && iKey <= KEY_MILESTONE_REWARD && iIndex >= 0 && iIndex < NUM_MILESTONES)
	{
		switch (iKey)
		{
		case KEY_MILESTONE_TURN: return m_aiMilestoneTurn[iIndex];
		case KEY_MILESTONE_PROGRESS: return milestoneProgress(iIndex);
		case KEY_MILESTONE_TARGET: return milestoneTarget(iIndex);
		case KEY_MILESTONE_REWARD: return milestoneReward(iIndex);
		}
	}
	return -1;
}

void CasualDynamics::save(std::vector<int>& aiData) const
{
	aiData.clear();
	aiData.push_back(SAVE_VERSION);
	aiData.push_back(m_iMarketYield);
	aiData.push_back(m_iMarketPercent);
	aiData.push_back(m_iMarketStart);
	aiData.push_back(m_iMarketEnd);
	aiData.push_back(m_iMarketNext);
	aiData.push_back(m_iMarketLast);
	aiData.push_back(m_iOrderYield);
	aiData.push_back(m_iOrderTarget);
	aiData.push_back(m_iOrderDelivered);
	aiData.push_back(m_iOrderEnd);
	aiData.push_back(m_iOrderReward);
	aiData.push_back(m_iOrderAmount);
	aiData.push_back(m_iOrderNext);
	aiData.push_back(m_iSoldTotal);
	aiData.push_back(m_iBellsTotal);
	aiData.push_back(NUM_MILESTONES);
	for (int i = 0; i < NUM_MILESTONES; ++i)
	{
		aiData.push_back(m_aiMilestoneTurn[i]);
	}
	aiData.push_back(m_aiSoldYields.size());
	for (uint i = 0; i < m_aiSoldYields.size(); ++i)
	{
		aiData.push_back(m_aiSoldYields[i]);
	}
	aiData.push_back(m_aMines.size());
	for (uint i = 0; i < m_aMines.size(); ++i)
	{
		aiData.push_back(m_aMines[i].iPlot);
		aiData.push_back(m_aMines[i].iStart);
		aiData.push_back(m_aMines[i].iEnd);
		aiData.push_back(m_aMines[i].iWarned);
	}
}

void CasualDynamics::load(const std::vector<int>& aiData)
{
	reset();
	const uint uiFixed = 17;	// everything before the milestone turns, including their number
	if (aiData.size() < uiFixed || aiData[0] < 1 || aiData[0] > SAVE_VERSION)
	{
		return;	// savegame from before 0.23
	}
	uint i = 1;
	m_iMarketYield = aiData[i++];
	m_iMarketPercent = aiData[i++];
	m_iMarketStart = aiData[i++];
	m_iMarketEnd = aiData[i++];
	m_iMarketNext = aiData[i++];
	m_iMarketLast = aiData[i++];
	m_iOrderYield = aiData[i++];
	m_iOrderTarget = aiData[i++];
	m_iOrderDelivered = aiData[i++];
	m_iOrderEnd = aiData[i++];
	m_iOrderReward = aiData[i++];
	m_iOrderAmount = aiData[i++];
	m_iOrderNext = aiData[i++];
	m_iSoldTotal = aiData[i++];
	m_iBellsTotal = aiData[i++];
	const int iMilestones = aiData[i++];
	for (int j = 0; j < iMilestones && i < aiData.size(); ++j, ++i)
	{
		if (j < NUM_MILESTONES)
		{
			m_aiMilestoneTurn[j] = aiData[i];
		}
	}
	if (i >= aiData.size())
	{
		return;
	}
	const int iSold = aiData[i++];
	for (int j = 0; j < iSold && i < aiData.size(); ++j, ++i)
	{
		m_aiSoldYields.push_back(aiData[i]);
	}
	if (i >= aiData.size())
	{
		return;
	}
	if (aiData[0] < 2)
	{
		return;	// build 1400 and older: the deposits counted amounts, they get their date when they are worked next
	}
	const int iMines = aiData[i++];
	for (int j = 0; j < iMines && i + 3 < aiData.size(); ++j)
	{
		SilverMine kMine;
		kMine.iPlot = aiData[i++];
		kMine.iStart = aiData[i++];
		kMine.iEnd = aiData[i++];
		kMine.iWarned = aiData[i++];
		m_aMines.push_back(kMine);
	}
}
