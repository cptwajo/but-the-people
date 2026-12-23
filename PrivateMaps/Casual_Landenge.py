#
# Colonization Casual: an isthmus between two oceans, one colony site on each coast
#
# The map itself is built in Assets/Python/CasualMapCore.py, shared by all fair maps.
#

from CasualMapCore import *

def getDescription():
	return "TXT_KEY_MAP_CASUAL_ISTHMUS_DESCR"

def getWrapY():
	return True

def getGridSize(argsList):
	return shapeGridSize(SHAPE_ISTHMUS, argsList)
