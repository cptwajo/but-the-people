#
# Colonization Casual: a ring of land around an inland sea with Europe in the middle
#
# The map itself is built in Assets/Python/CasualMapCore.py, shared by all fair maps.
#

from CasualMapCore import *

def getDescription():
	return "TXT_KEY_MAP_CASUAL_INLAND_DESCR"

def getWrapY():
	return False

def getGridSize(argsList):
	return shapeGridSize(SHAPE_INLAND, argsList)
