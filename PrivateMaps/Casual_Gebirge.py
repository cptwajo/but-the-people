#
# Colonization Casual: a mountain chain with two passes per nation between the coast and the highland
#
# The map itself is built in Assets/Python/CasualMapCore.py, shared by all fair maps.
#

from CasualMapCore import *

def getDescription():
	return "TXT_KEY_MAP_CASUAL_MOUNTAINS_DESCR"

def getWrapY():
	return True

def getGridSize(argsList):
	return shapeGridSize(SHAPE_MOUNTAINS, argsList)
