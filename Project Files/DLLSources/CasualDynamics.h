#pragma once

#ifndef CASUAL_DYNAMICS_H
#define CASUAL_DYNAMICS_H

// Casual 0.23: four systems that make games differ: crown orders for the whole team, market cycles,
// silver rush with mines that run out, and shared milestones. Each one has its own game option.
//
// Sync rules: the state is part of the savegame and changes only in doTurn() and onTradeInEurope(), which run on every
// machine in the same order. Random numbers come from CvGame::getSorenRandNum only. Nothing here reads the active
// player or the interface.

class CvPlayer;
class CvCity;

class CasualDynamics
{
public:
	enum RewardTypes
	{
		REWARD_GOLD,	// amount: gold for each player
		REWARD_EXPERT,	// amount: index of the expert list
		REWARD_TAX,		// amount: percentage points
		NUM_REWARDS
	};

	enum MilestoneTypes
	{
		MILESTONE_COLONIES,
		MILESTONE_SCHOOL,
		MILESTONE_TRADE,
		MILESTONE_VARIETY,
		MILESTONE_BELLS,
		MILESTONE_POPULATION,
		MILESTONE_UNIVERSITY,
		NUM_MILESTONES
	};

	// keys of getValue(), read by Python (CyGame.getCasualDynamics); keep the numbers in step with CasualDashboard.py
	enum ValueKeys
	{
		KEY_MARKET_YIELD = 0,		// NO_YIELD: nothing announced or running
		KEY_MARKET_PERCENT = 1,
		KEY_MARKET_START = 2,
		KEY_MARKET_END = 3,
		KEY_ORDER_YIELD = 10,		// NO_YIELD: no order
		KEY_ORDER_TARGET = 11,
		KEY_ORDER_DELIVERED = 12,
		KEY_ORDER_END = 13,
		KEY_ORDER_REWARD = 14,
		KEY_ORDER_AMOUNT = 15,
		KEY_ORDER_UNIT = 16,		// UnitClassTypes of the expert reward
		KEY_SILVER_COUNT = 20,
		KEY_SILVER_PLOT = 21,
		KEY_SILVER_TURNS = 22,		// turns until it is exhausted
		KEY_SILVER_WARN = 23,		// 1: warning sent
		KEY_SILVER_RUSH = 24,		// turns with extra silver left
		KEY_MILESTONE_COUNT = 30,
		KEY_MILESTONE_TURN = 31,	// -1: not reached
		KEY_MILESTONE_PROGRESS = 32,
		KEY_MILESTONE_TARGET = 33,
		KEY_MILESTONE_REWARD = 34
	};

	CasualDynamics();
	void reset();

	void doTurn();	// once per game turn, from CvGame::doTurn
	void onTradeInEurope(const CvPlayer& kPlayer, YieldTypes eYield, int iAmount);	// iAmount > 0: sold in Europe, < 0: bought in any port

	int getMarketPrice(YieldTypes eYield, int iBasePrice, bool bPlayerBuys) const;	// price with the running market event
	int getValue(int iKey, int iIndex) const;
	int getOpenOrder(YieldTypes eYield) const;	// amount of this good the crown still waits for, 0: none

	void save(std::vector<int>& aiData) const;
	void load(const std::vector<int>& aiData);

private:
	struct SilverMine
	{
		int iPlot;
		int iStart;	// turn in which a colony first worked it
		int iEnd;	// turn in which it is exhausted
		int iWarned;
	};

	void doMarket();
	int orderTurns(YieldTypes eYield, int iDuration) const;
	void doCrownOrder();
	void doSilver();
	void doMilestones();
	void finishOrder(bool bSuccess);
	void giveMilestone(int iMilestone);
	int milestoneTarget(int iMilestone) const;
	int milestoneReward(int iMilestone) const;
	int milestoneProgress(int iMilestone) const;

	// market event
	int m_iMarketYield;
	int m_iMarketPercent;
	int m_iMarketStart;
	int m_iMarketEnd;
	int m_iMarketNext;	// turn of the next announcement, -1: not planned yet
	int m_iMarketLast;	// yield of the last event, not chosen twice in a row

	// crown order
	int m_iOrderYield;
	int m_iOrderTarget;
	int m_iOrderDelivered;
	int m_iOrderEnd;
	int m_iOrderReward;
	int m_iOrderAmount;
	int m_iOrderNext;

	// milestones
	int m_iSoldTotal;
	int m_iBellsTotal;
	int m_aiMilestoneTurn[NUM_MILESTONES];
	std::vector<int> m_aiSoldYields;

	std::vector<SilverMine> m_aMines;
};

#endif
