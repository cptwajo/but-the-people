#include "CvGameCoreDLL.h"
#include "CyGame.h"
#include "CvRandom.h"
#include "CyCity.h"
#include "CyPlot.h"
#include "CyReplayInfo.h"

#include <boost/python/class.hpp>
#include <boost/python/manage_new_object.hpp>

//
// published python interface for CyGame
//

void CyGamePythonInterface3(python::class_<CyGame>& x)
{
	OutputDebugString("Python Extension Module - CyGamePythonInterface3\n");

	x
		.def("saveReplay", &CyGame::saveReplay)
		.def("addPlayer", &CyGame::addPlayer, "void (int eNewPlayer, int eLeader, int eCiv)")
		.def("setPlotExtraYield", &CyGame::setPlotExtraYield, "void (int iX, int iY, int /*YieldTypes*/ eYield, int iExtraYield)")
		.def("isCivEverActive", &CyGame::isCivEverActive, "bool (int /*CivilizationTypes*/ eCivilization)")
		.def("isLeaderEverActive", &CyGame::isLeaderEverActive, "bool (int /*LeaderHeadTypes*/ eLeader)")
		.def("isUnitEverActive", &CyGame::isUnitEverActive, "bool (int /*UnitTypes*/ eUnit)")
		.def("isBuildingEverActive", &CyGame::isBuildingEverActive, "bool (int /*BuildingTypes*/ eBuilding)")
		.def("isEventActive", &CyGame::isEventActive, "bool (int /*EventTriggerTypes*/ eTrigger)")
		.def("getFatherTeam", &CyGame::getFatherTeam, "int (int /*FatherTypes*/ eFather)")
		.def("getFatherGameTurn", &CyGame::getFatherGameTurn, "int (int /*FatherTypes*/ eFather)")
		.def("setFatherTeam", &CyGame::setFatherTeam, "void (int /*FatherTypes*/ eFather, int /*TeamTypes*/ eTeam)")
		.def("getFatherCategoryPosition", &CyGame::getFatherCategoryPosition, "int (int /*FatherTypes*/ eFather)")
		.def("getBarbarianPlayer", &CyGame::getBarbarianPlayer, "int /*PlayerTypes*/ ()") // < JAnimals Mod Start >
		.def("hasBarbarianPlayer", &CyGame::hasBarbarianPlayer, "bool ()") // < JAnimals Mod Start >
		.def("setBarbarianPlayer", &CyGame::setBarbarianPlayer, "void (int /*PlayerTypes*/ eNewValue)") // < JAnimals Mod Start >
		.def("isBarbarianPlayer", &CyGame::isBarbarianPlayer, "bool (int /*PlayerTypes*/ ePlayer)") // < JAnimals Mod Start >
		.def("getNextPlayerType", &CyGame::getNextPlayerType, "int /*PlayerTypes*/ ()") // < JAnimals Mod Start >
		.def("getChurchPlayer", &CyGame::getChurchPlayer, "int /*PlayerTypes*/ ()") // R&R, ray, the Church - START
		.def("hasChurchPlayer", &CyGame::hasChurchPlayer, "bool ()") // R&R, ray, the Church - START
		.def("setChurchPlayer", &CyGame::setChurchPlayer, "void (int /*PlayerTypes*/ eNewValue)") // R&R, ray, the Church - START
		.def("isChurchPlayer", &CyGame::isChurchPlayer, "bool (int /*PlayerTypes*/ ePlayer)") // R&R, ray, the Church - START
		// Casual: settlement plan (display only)
		.def("getCasualSiteCount", &CyGame::getCasualSiteCount, "int (int /*PlayerTypes*/ ePlayer)")
		.def("getCasualSitePlot", &CyGame::getCasualSitePlot, python::return_value_policy<python::manage_new_object>(), "CyPlot* (int /*PlayerTypes*/ ePlayer, int iIndex)")
		.def("getCasualSiteRole", &CyGame::getCasualSiteRole, "int /*CasualRoleTypes*/ (int /*PlayerTypes*/ ePlayer, int iIndex)")
		.def("isCasualSiteCapital", &CyGame::isCasualSiteCapital, "bool (int /*PlayerTypes*/ ePlayer, int iIndex)")
		.def("getCasualSiteMainYield", &CyGame::getCasualSiteMainYield, "int /*YieldTypes*/ (int /*PlayerTypes*/ ePlayer, int iIndex)")
		.def("getCasualSiteValue", &CyGame::getCasualSiteValue, "int (int /*PlayerTypes*/ ePlayer, int iIndex) - expected gold per turn at target size")
		.def("getCasualYieldValue", &CyGame::getCasualYieldValue, "int (int /*YieldTypes*/ eYield) - gold per unit x100")
		.def("getCasualBuild", &CyGame::getCasualBuild, "int () - Casual: DLL build number (CASUAL_DLL_BUILD)")
		.def("getCasualDynamics", &CyGame::getCasualDynamics, "int (int iKey, int iIndex) - Casual: crown orders, markets, silver, milestones (CasualDynamics::ValueKeys)")
		.def("isCasualLandSighted", &CyGame::isCasualLandSighted, "bool (int /*PlayerTypes*/ ePlayer) - Casual: a land plot of the plan region is revealed")
		.def("getCasualSameAreaCities", &CyGame::getCasualSameAreaCities, "int (int /*PlayerTypes*/ ePlayer) - Casual: largest number of the player's cities sharing one land area")
		.def("getCasualSiteForeignPlots", &CyGame::getCasualSiteForeignPlots, "int (int /*PlayerTypes*/ ePlayer, int iIndex) - Casual: work area plots owned by others")
		;
}
