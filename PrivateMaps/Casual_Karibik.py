#
# Colonization Casual: home island, second island and islets per nation, a shared mainland in the west
#
# The map itself is built in Assets/Python/CasualMapCore.py, shared by all fair maps.
#

from CasualMapCore import *

def getDescription():
	return "TXT_KEY_MAP_CASUAL_CARIBBEAN_DESCR"

def getWrapY():
	return True

def getGridSize(argsList):
	return shapeGridSize(SHAPE_CARIBBEAN, argsList)
