#
# Colonization Casual: river land, one branched river per nation with a canal to every city site
#
# The map itself is built in Assets/Python/CasualMapCore.py, shared by all fair maps.
#

from CasualMapCore import *

def getDescription():
	return "TXT_KEY_MAP_CASUAL_RIVERS_DESCR"

def getWrapY():
	return True

def getGridSize(argsList):
	return shapeGridSize(SHAPE_RIVERS, argsList)
