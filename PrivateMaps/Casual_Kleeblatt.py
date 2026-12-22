#
# Colonization Casual: four-leaf clover, one leaf per nation; the stems meet in the middle; Europe west and east
#
# The map itself is built in Assets/Python/CasualMapCore.py, shared by all fair maps.
#

from CasualMapCore import *

def getDescription():
	return "TXT_KEY_MAP_CASUAL_CLOVER_DESCR"

def getWrapY():
	return False

def getGridSize(argsList):
	return shapeGridSize(SHAPE_CLOVER, argsList)
