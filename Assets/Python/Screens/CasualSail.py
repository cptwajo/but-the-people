## Colonization Casual: destination cities for ships that leave Europe, Africa or Port Royal (used by the three screens)
from CvPythonExtensions import *


def getSailEntry(unit, city, startPlots):
	"""Entry for CityPlotList: [city, start plot, wait plot, harbour full], or None if the ship cannot reach the city.
	The wait plot is water next to the city. The ship always sails there first and then into the city, so it ends up
	in front of the harbour if that has no room (left) when it arrives; the pathfinder treats a full harbour as
	impassable, which used to hide the city or drop the order at the edge of the map."""
	group = unit.getGroup()
	cityPlot = city.plot()
	starts = []
	seen = []
	for pStart in startPlots:
		if pStart != None and not pStart.isNone() and not (pStart.getX(), pStart.getY()) in seen:
			seen.append((pStart.getX(), pStart.getY()))
			starts.append(pStart)

	# shortest way first, so that start and wait plot lie on the same side of the city
	routes = []
	for iDirection in range(DirectionTypes.NUM_DIRECTION_TYPES):
		pWait = plotDirection(cityPlot.getX(), cityPlot.getY(), DirectionTypes(iDirection))
		if pWait == None or pWait.isNone() or not pWait.isWater():
			continue
		for iStart in range(len(starts)):
			iDistance = CyMap().calculatePathDistance(starts[iStart], pWait)
			if iDistance >= 0:
				routes.append((iDistance, iStart, iDirection, pWait))
	routes.sort(lambda a, b: cmp(a[:3], b[:3]))
	for (iDistance, iStart, iDirection, pWait) in routes:
		if group.generatePath(starts[iStart], pWait, 0, False, None):
			bFull = not group.generatePath(starts[iStart], cityPlot, 0, False, None)
			return [city, starts[iStart], pWait, bFull]

	# no way to the water next to the city, but one into the city itself
	for pStart in starts:
		if group.generatePath(pStart, cityPlot, 0, False, None):
			return [city, pStart, None, False]
	return None


def getWaitCoords(pWait):
	"The two spare numbers of the SEND_TO_NEW_WORLD_CITY event."
	if pWait == None:
		return (-1, -1)
	return (pWait.getX(), pWait.getY())
