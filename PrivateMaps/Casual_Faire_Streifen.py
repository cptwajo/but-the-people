#
# Colonization Casual: fair strips, one equal band of land per nation, linked in the west
#
# The map itself is built in Assets/Python/CasualMapCore.py, shared by all fair maps.
#

from CasualMapCore import *

def getDescription():
	return "TXT_KEY_MAP_CASUAL_FAIR_STRIPS_DESCR"

def getWrapY():
	return True

def getGridSize(argsList):
	return shapeGridSize(SHAPE_STRIPS, argsList)
