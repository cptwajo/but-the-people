#
# Colonization Casual: four round islands, one per nation; Europe west and east
#
# The map itself is built in Assets/Python/CasualMapCore.py, shared by all fair maps.
#

from CasualMapCore import *

def getDescription():
	return "TXT_KEY_MAP_CASUAL_ISLANDS_DESCR"

def getWrapY():
	return False

def getGridSize(argsList):
	return shapeGridSize(SHAPE_ISLANDS, argsList)
