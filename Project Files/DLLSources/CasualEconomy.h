#pragma once

#ifndef CASUAL_ECONOMY_H
#define CASUAL_ECONOMY_H

// Casual: profit model ("Gewinnmodell", docs/casual/ENTWURF-1.0.md section 5).
// Pure calculations: every function only reads game state, never changes it and uses no randomness.
// All values are gold x100 unless stated otherwise.

class CvPlot;
class CvCity;
class CvUnit;

// Casual 0.27: faster moving, building and learning for the colonial powers (wish after the test game of 18.12.2026)
#define CASUAL_LAND_MOVE_PERCENT 60      // movement cost on land: travel time x 0.6
#define CASUAL_SEA_MOVE_PERCENT 80       // movement cost at sea: travel time x 0.8
#define CASUAL_WORK_TIME_PERCENT 60      // pioneers: build time x 0.6 (work rate x 100/60)
#define CASUAL_LEARN_TIME_PERCENT 80     // living among the natives: learn time x 0.8
#define CASUAL_LBD_TIME_PERCENT 80       // learning by doing: lead-in rounds x 0.8, chance x 100/80
#define CASUAL_BUILD_COST_PERCENT 50     // gold for improvements and roads x 0.5
#define CASUAL_GROWTH_THRESHOLD_PERCENT 70  // food for the next citizen x 0.7
#define CASUAL_REBEL_BELLS_PERCENT 120   // bells count 1.2 times for the rebel sentiment
#define CASUAL_MISSIONARY_THRESHOLD_PERCENT 50 // missions convert in half the time

enum CasualRoleTypes
{
	NO_CASUAL_ROLE = -1,
	CASUAL_ROLE_PORT,
	CASUAL_ROLE_FOREST,
	CASUAL_ROLE_PLANTATION,
	CASUAL_ROLE_MINING,
	NUM_CASUAL_ROLES
};

namespace CasualEconomy
{
	// Casual 0.23: complexity level "Simple" (GAMEOPTION_SIMPLE_ECONOMY, fixed at game start): silverware, padded
	// furniture, padded coats and festive clothes cannot be made. The four functions are the only place that knows
	// the set; they keep no state (safe to call from the citizen threads) and are false for these goods with the option off.
	// The goods themselves stay tradable (stock, Europe); only making them is off.
	bool isUniversityCity(const CvCity* pCity);               // Casual 0.26: only this city goes on to college and university
	bool isYieldDisabled(YieldTypes eYield);
	bool isProfessionDisabled(ProfessionTypes eProfession);   // makes such a good (CvCivilizationInfo::isValidProfession)
	bool isBuildingDisabled(BuildingTypes eBuilding);         // its citizens could only make such goods (CvPlayer::canConstruct)
	bool isExpertDisabled(UnitTypes eUnit);                   // expert of such professions only (CvPlayer::pickBestImmigrant)

	// Casual 0.26: YIELD_HEALTH, YIELD_LAW and YIELD_CRIME are disabled in every game, with their buildings,
	// professions and experts (see also CvCity::getCityHealth, getCityLaw, getCityCrime).

	// Casual 0.27: the colonial powers (players and their kings) move, build and learn faster; natives and
	// barbarians as before. Read-only, same result on every computer.
	bool isFastPlayer(PlayerTypes ePlayer);
	int scaleToSpeed(int iMediumValue);                      // Casual 0.41: a value set for Casual M, adapted to Casual S (70 %) and L (150 %)
	int movementPercent(const CvUnit& kUnit);                // percent of the movement cost of a plot (land 60, sea 80)

	int dataFingerprint();                                   // Casual 0.26: fingerprint of all global defines, part of CvGame::calculateSyncChecksum
	void updateDataFingerprint();                            // called once at the end of CvXMLLoadUtility::SetPostGlobalsGlobalDefines

	int yieldValue(YieldTypes eYield);                       // gold per unit x100, fixed table, incl. processing (Entwurf 5.2); 0 = removed or disabled good
	int plotValue(const CvPlot* pPlot, PlayerTypes ePlayer, YieldTypes* peBestYield, bool bKeepFeature); // best yield with expert + best allowed improvement, x100
	bool isForestPlot(const CvPlot* pPlot);                   // nature lumber >= 3 with feature
	int countForestPlots(const CvPlot* pCenter, PlayerTypes ePlayer);
	int minForestPlots(CasualRoleTypes eRole);                // 9 for FOREST, else 5 (configured minimum)
	int workableLandPlots(const CvCity* pCity);               // Casual: land plots of the work area the city can use
	int cityMinForestPlots(const CvCity* pCity);              // Casual: min(configured minimum, workable land plots / 2); used by the pioneers and Python
	int siteValue(const CvPlot* pCenter, PlayerTypes ePlayer, int iTargetPop, CasualRoleTypes* peRole, YieldTypes* peMainYield); // Entwurf 5.3/5.4; 0 = not a site
	CasualRoleTypes suggestRole(const CvCity* pCity, YieldTypes* peMainYield);
	CasualRoleTypes getCityRole(const CvCity* pCity);         // from the four emphasize flags, lowest index wins
	EmphasizeTypes roleEmphasize(CasualRoleTypes eRole);      // looked up by type string, cached
	// Casual: pCity (optional) adds the city dependent entries: landing stage/dock for coastal cities, tailor, leather padder
	int roleBuildingCount(CasualRoleTypes eRole, YieldTypes eMainYield, const CvCity* pCity = NULL);
	BuildingClassTypes roleBuilding(CasualRoleTypes eRole, YieldTypes eMainYield, int iIndex, const CvCity* pCity = NULL); // Entwurf 5.4, by type string

	// Casual: helpers for the settlement plan and its display (not part of the shared interface above)
	int targetPop(bool bCapital);                             // 16 for the capital, 10 otherwise
	YieldTypes processedYield(YieldTypes eYield);             // next step of the processing chain used for the value, NO_YIELD if none
	int marketValue(YieldTypes eYield);                       // Casual: gold per unit x100, own mid price without processing (0 = removed good)
	void initTables();                                        // Casual: fills all static tables eagerly; call from game init/load (main thread)

	enum SiteFlags
	{
		SITE_CHECK_CONDITIONS = 1,	// canFound, no bonus under the city, at least one forest plot
		SITE_REQUIRE_PORT = 2,		// coast with ocean access and sea food
		SITE_RELAX_SEA_FOOD = 4,	// with SITE_REQUIRE_PORT: coast is enough
	};

	struct SiteInfo
	{
		int iValue;			// sum of the plot values of the occupation (x100), incl. growth value of food
		int iProfit;		// goods only (x100), what the site earns per turn at target size
		int iForestPlots;	// forest plots that stay
		int iPopulation;	// citizens the food supports, at most the target size
		int iForeignPlots;	// Casual: work area plots owned by others that the city cannot use (natives beyond radius 1)
		int iLandPlots;		// Casual: usable land plots of the work area (the forest minimum is at most half of them)
		CasualRoleTypes eRole;
		YieldTypes eMainYield;
		int aiYieldValue[NUM_YIELD_TYPES];
	};
	bool evaluateSite(const CvPlot* pCenter, PlayerTypes ePlayer, int iTargetPop, int iFlags, SiteInfo& kInfo);
	CasualRoleTypes suggestRoleInfo(const CvCity* pCity, SiteInfo& kInfo);	// suggestRole with the full evaluation of the city

	// Casual: combination goods (Entwurf 5.2): goods made from two inputs, e.g. silverware = silver + tools.
	// abPlanYields: NUM_YIELD_TYPES flags, the goods the plan already brings (raw or processed).
	void addPlanYields(const SiteInfo& kInfo, bool* abPlanYields);
	// bonus (gold x100) for a site that completes a combination good of the plan; NO_YIELD / 0 if none
	int combinationBonus(PlayerTypes ePlayer, const bool* abPlanYields, const SiteInfo& kInfo, YieldTypes* peCombination);

	// plot value cache for one display computation (settlement plan); game logic never turns it on
	void beginPlotCache(PlayerTypes ePlayer);
	void endPlotCache();
}

#endif
