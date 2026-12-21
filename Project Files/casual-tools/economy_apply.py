# economy_apply.py [MOD_ROOT]
# Casual 1.0 economy (docs/casual/PLAN-1.0.md, section G): 24 goods instead of 63.
# The DLL has the list of goods compiled in, so nothing is deleted from the XML type lists.
# Removed goods, professions, buildings and units are switched off instead:
#   - goods: no price anywhere (not tradable), natives neither buy nor sell them, no plot,
#     feature, bonus, improvement, trait, event or demand yields them any more;
#   - professions, buildings: CIV_EFFECT_DEFAULT_ALL forbids them (iAllow -50);
#   - units: not for sale, no immigration, natives do not teach them, ships cannot be built.
# Building and unit costs are paid in hammers and tools only.
# Runs on the files as they are and changes only what still needs changing (safe to rerun).
# Keeps bytes, line endings and indentation of every file.
import sys, os, re

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
XML = os.path.join(ROOT, 'Assets', 'XML')

KEEP = set("""FOOD BEER BAKERY_GOODS LUMBER FURNITURE ORE TOOLS MUSKETS CANNONS HORSES GOLD
SUGAR RUM TOBACCO CIGARS COTTON CLOTH FESTIVE_CLOTHES FUR COATS HOUSEHOLD_GOODS
PADDED_FURNITURE LUXURY_GOODS PADDED_LEATHER_COATS
HAMMERS BELLS CROSSES CULTURE HEALTH EDUCATION HAPPINESS UNHAPPINESS LAW CRIME""".split())

REMOVED_PROFESSIONS = """VALUABLE_WOOD_LUMBERJACK STONECUTTER CLAY_CUTTER COAL_MINER GEMSTONES_MINER PEARLS_HUNTER
INDIGO_PLANTER FUR_TRAPPER FUR_TRAPPER_WATER BARLEY_FARMER GRAPES_PICKER HEMP_PLANTER OLIVES_PLANTER
COCA_COLLECTOR MAPLE_SIRUP_COLLECTOR COFFEE_PLANTER RED_PEPPER_PLANTER SALT_MINER SALT_PANNER
COFFEE_ROASTER SALT_TRADER WEAVER_WOOL DYER WOOL_DYER EVERYDAY_CLOTHES_TAILOR BAKER_SALT
PREMIUM_FUR_TRADER TANNER WINE_MAKER SAILCLOTH_MAKER WHALE_OIL_COOKER FIELD_WORKER_TOOLS_TRADER
HOUSEHOLD_GOODS_TRADER SHEPHERD CHICKEN_BREEDER COWBOY BUTCHER_SHEEP BUTCHER_CATTLE BUTCHER_CHICKEN
MILKMAID_CATTLE MILKMAID_SHEEP PROSTITUTE OLIVE_OIL_TRADER FIREWORKER""".split()

# new inputs of the professions that stay (output stays as it is, except the silversmith)
PROFESSION_INPUTS = {
	'BREWER': ['FOOD'],
	'BAKER_BARLEY': ['FOOD'],
	'FURNITURE_MAKER': ['LUMBER'],
	'PADDED_FURNITURE_MAKER_DOWNS': ['FURNITURE', 'CLOTH'],
	'LEATHER_PADDER_COATS_DOWNS': ['COATS', 'CLOTH'],
	'FESTIVE_CLOTHES_TAILOR': ['CLOTH'],
	'GUNSMITH': ['TOOLS'],
	'CANNONSMITH': ['TOOLS'],
	'SPICE_TRADER': ['GOLD', 'TOOLS'],
}
PROFESSION_OUTPUTS = {
	'SPICE_TRADER': ['LUXURY_GOODS'],	# silversmith: silver + tools -> silverware
}

REMOVED_BUILDING_CLASSES = """FIREWORKERS_HOUSE FIREWORKERS_SHOP FIREWORKERS_FACTORY DYERS_HOUSE DYERY LARGE_DYERY
TANNERS_HOUSE TANNERY LEATHER_FACTORY BUTCHERS_HOUSE BUTCHERY SLAUGHTERHOUSE OIL_TRADER_HOUSE OIL_TRADER_SHOP
OIL_TRADER_FACTORY ROASTER_HOUSE ROASTER_SHOP ROASTER_FACTORY WHALE_OIL_HOUSE WHALE_OIL_FACTORY
VINTAGERS_HOUSE WINERY WINE_FACTORY""".split()
DISABLED_PREREQ = 'BUILDINGCLASS_WHALE_OIL_HOUSE'	# a removed building: ships that need it cannot be built

REMOVED_EXPERTS = """STONECUTTER CLAY_CUTTER COAL_MINER INDIGO_PLANTER TRAPPER HEMP_PLANTER OLIVES_PLANTER
GRAPES_PICKER COCA_COLLECTOR MAPLE_SIRUP_COLLECTOR COFFEE_PLANTER RED_PEPPER_PLANTER DYER ROASTER
MILK_MAID TANNER WINE_MAKER OIL_TRADER SAILCLOTH_MAKER WHALE_OIL_COOKER BREEDER HERDER BUTCHER
POULTRY_BUTCHER FIREWORKER HOUSEHOLD_TRADER HARLOT""".split()
REMOVED_SHIPS = """SMALL_COASTAL_SHIP BIG_COASTAL_SHIP FLUYT CARRACK BRIGANTINE WEST_INDIAMAN SLOOP SCHOONER
CORVETTE NAVAL_BRIG SHIP_OF_THE_LINE COLONIAL_MAN_O_WAR FISHING_BOAT WHALING_BOAT""".split()

# gifts of removed units (founding fathers, events) become the nearest unit that still exists
REPLACEMENT = {
	'INDIGO_PLANTER': 'COTTON_PLANTER', 'HEMP_PLANTER': 'COTTON_PLANTER', 'COFFEE_PLANTER': 'TOBACCO_PLANTER',
	'COCA_COLLECTOR': 'TOBACCO_PLANTER', 'RED_PEPPER_PLANTER': 'TOBACCO_PLANTER', 'GRAPES_PICKER': 'SUGAR_PLANTER',
	'OLIVES_PLANTER': 'SUGAR_PLANTER', 'MAPLE_SIRUP_COLLECTOR': 'SUGAR_PLANTER', 'TRAPPER': 'HUNTER',
	'STONECUTTER': 'MINER', 'CLAY_CUTTER': 'MINER', 'COAL_MINER': 'MINER',
	'BUTCHER': 'RANCHER', 'POULTRY_BUTCHER': 'RANCHER', 'MILK_MAID': 'RANCHER', 'HERDER': 'RANCHER', 'BREEDER': 'RANCHER',
	'TANNER': 'WEAVER', 'DYER': 'WEAVER', 'ROASTER': 'DISTILLER', 'OIL_TRADER': 'DISTILLER', 'WINE_MAKER': 'BREWER',
	'FIREWORKER': 'GUNSMITH', 'SAILCLOTH_MAKER': 'CARPENTER', 'WHALE_OIL_COOKER': 'CARPENTER',
	'HOUSEHOLD_TRADER': 'FURNITURE_MAKER', 'HARLOT': 'ENTERTAINER',
	'SLOOP': 'PRIVATEER', 'SCHOONER': 'PRIVATEER', 'BRIGANTINE': 'PRIVATEER', 'CORVETTE': 'PRIVATEER', 'NAVAL_BRIG': 'PRIVATEER',
	'SHIP_OF_THE_LINE': 'FRIGATE', 'COLONIAL_MAN_O_WAR': 'FRIGATE', 'FLUYT': 'MERCHANTMAN', 'CARRACK': 'MERCHANTMAN',
	'WEST_INDIAMAN': 'MERCHANTMAN', 'BIG_COASTAL_SHIP': 'MERCHANTMAN', 'SMALL_COASTAL_SHIP': 'CARAVEL',
	'FISHING_BOAT': 'CARAVEL', 'WHALING_BOAT': 'CARAVEL',
	'STAGECOACH': 'WAGON_TRAIN', 'CARRIER': 'WAGON_TRAIN', 'TRAIN': 'WAGON_TRAIN',
}

# national experts give way to the general expert of their class (PLAN-1.0.md G3)
NATIONAL_EXPERTS = {'UNIT_JARNSMED': 'UNIT_BLACKSMITH', 'UNIT_TIMMERMAN': 'UNIT_CARPENTER', 'UNIT_DANSK_FISKER': 'UNIT_FISHERMAN',
	'UNIT_SIBERIAN_LUMBERJACK': 'UNIT_LUMBERJACK', 'UNIT_ESCAVADOR': 'UNIT_PROSPECTOR', 'UNIT_FRENCH_FURRIER': 'UNIT_FUR_TRADER',
	'UNIT_COLONIAL_DISTILLER': 'UNIT_DISTILLER', 'UNIT_RUSSIAN_PRIEST': 'UNIT_PREACHER'}

def national_experts():
	rel = 'Civilizations/CIV4CivilizationInfos.xml'
	s = load(rel)
	n = 0
	for old, new in NATIONAL_EXPERTS.items():
		a = '<UnitType>%s</UnitType>' % old
		n += s.count(a)
		s = s.replace(a, '<UnitType>%s</UnitType>' % new)
	save(rel, s)
	log.append('national experts replaced by the general ones: %d' % n)

# start ships of colonial nations of a removed class (Dutch fluyt, Portuguese carrack; start without "Fair Start") become the standard caravel
def start_ships():
	rel = 'Civilizations/CIV4CivilizationInfos.xml'
	s = load(rel)
	n = [0]
	def fn(b, t):
		if '<eCivCategory>CIV_CATEGORY_COLONIAL</eCivCategory>' not in b:
			return b	# the kings keep their warships
		def rep(m):
			if m.group(2) in REMOVED_SHIPS:
				n[0] += 1
				return m.group(1) + 'UNITCLASS_CARAVEL' + m.group(3)
			return m.group(0)
		return re.sub(r'(<FreeUnitClass>\s*<UnitClassType>)UNITCLASS_(\w+)(</UnitClassType>)', rep, b)
	s, c = map_entries(s, 'CivilizationInfo', fn)
	save(rel, s)
	log.append('start ships of removed classes replaced by the caravel: %d' % n[0])

def gifts():
	n = 0
	for rel, tags in (('GameInfo/CIV4FatherInfos.xml', ('UnitClass',)), ('Events/CIV4EventInfos.xml', ('UnitClass',))):
		s = load(rel)
		for tag in tags:
			for old, new in REPLACEMENT.items():
				a = '<%s>UNITCLASS_%s</%s>' % (tag, old, tag)
				n += s.count(a)
				s = s.replace(a, '<%s>UNITCLASS_%s</%s>' % (tag, new, tag))
		save(rel, s)
	log.append('gifts of removed units replaced: %d' % n)

# experts that work city plots: all for sale in Africa; in Europe only farmer, fisherman, lumberjack
AFRICA_EXPERTS = {
	'UNIT_FARMER': 600, 'UNIT_FISHERMAN': 600, 'UNIT_DANSK_FISKER': 600, 'UNIT_LUMBERJACK': 600,
	'UNIT_SIBERIAN_LUMBERJACK': 600, 'UNIT_MINER': 800, 'UNIT_PROSPECTOR': 1000, 'UNIT_ESCAVADOR': 1000,
	'UNIT_SUGAR_PLANTER': 1000, 'UNIT_TOBACCO_PLANTER': 1000, 'UNIT_COTTON_PLANTER': 1000,
	'UNIT_HUNTER': 800, 'UNIT_SEALS_HUNTER': 800, 'UNIT_RANCHER': 1000,
}
EUROPE_PLOT_EXPERTS = set(['UNIT_FARMER', 'UNIT_FISHERMAN', 'UNIT_DANSK_FISKER', 'UNIT_LUMBERJACK', 'UNIT_SIBERIAN_LUMBERJACK'])

# building costs: stone and clay become half as many hammers, gold (now silver) becomes tools
# unit costs: materials become hammers, weapons become tools
BUILDING_COST_MAP = {'STONE': ('HAMMERS', 50), 'CLAY': ('HAMMERS', 50), 'GOLD': ('TOOLS', 100)}
UNIT_COST_MAP = {'SAILCLOTH': ('HAMMERS', 100), 'LUMBER': ('HAMMERS', 100), 'CATTLE': ('HAMMERS', 100),
	'HORSES': ('HAMMERS', 100), 'CANNONS': ('TOOLS', 100), 'BLACK_POWDER': ('TOOLS', 100), 'MUSKETS': ('TOOLS', 100)}

# ships that stay, building cost in hammers / tools (PLAN-1.0.md G5)
SHIP_COSTS = {'CARAVEL': (100, 40), 'CARAVELA_REDONDA': (140, 50), 'MERCHANTMAN': (160, 60),
	'GALLEON': (240, 100), 'PRIVATEER': (160, 80), 'FRIGATE': (240, 120)}

# ships that stay but are bought, never built (PLAN-1.0.md G5: slave barque, Africa only). Same form as the Port
# Royal ships: no building needed and no building cost, so canTrain refuses them. Not DISABLED_PREREQ, because the
# help text of a ship one can still buy would then ask for a building that is gone.
BOUGHT_ONLY_SHIPS = ['SLAVE_BARQUE']

log = []

def path(rel):
	return os.path.join(XML, rel)

def load(rel):
	return open(path(rel), 'rb').read().decode('utf-8')

def save(rel, s):
	open(path(rel), 'wb').write(s.encode('utf-8'))

def nl_of(s):
	return '\r\n' if '\r\n' in s else '\n'

def map_entries(s, tag, fn):
	"apply fn(block, type) to every <tag> entry, return new text and number of changed entries"
	n = [0]
	def rep(m):
		b = m.group(0)
		t = re.search(r'<Type>(\w+)</Type>', b)
		nb = fn(b, t.group(1) if t else '')
		if nb != b:
			n[0] += 1
		return nb
	return re.sub(r'<%s>.*?</%s>' % (tag, tag), rep, s, flags=re.S), n[0]

ALL_YIELDS = re.findall(r'<Type>YIELD_(\w+)</Type>', load('Terrain/CIV4YieldInfos.xml'))
REMOVED = [y for y in ALL_YIELDS if y not in KEEP]
REMOVED_RE = '(?:' + '|'.join(REMOVED) + ')'

def drop_pairs(b):
	"""remove every small element that names a removed yield plus numbers only, e.g.
	<YieldIntegerPair><YieldType>YIELD_HEMP</YieldType><iValue>3</iValue></YieldIntegerPair>
	(also when several of them stand on one line)"""
	pat = re.compile(r'<(\w+)>(?:\s*<(?:BuildingClass|BuildingClassType|ImprovementType|TerrainType|FeatureType)>\w+</\w+>)?\s*<YieldType>YIELD_' + REMOVED_RE + r'</YieldType>(?:\s*<i\w+>-?\d+</i\w+>)+\s*</\1>', re.S)
	while True:
		nb = pat.sub('', b)
		if nb == b:
			break
		b = nb
	# lines left empty by the removal go, other lines keep their layout
	return re.sub(r'\r?\n[ \t]+(?=\r?\n)', '', b) if b.count('\n') else b

def drop_list_items(b):
	"remove bare list entries <YieldType>YIELD_X</YieldType> (or <eYield>) of removed yields"
	return re.sub(r'[ \t]*<(YieldType|eYield|Yield)>YIELD_' + REMOVED_RE + r'</\1>[ \t]*\r?\n', '', b)

def empty_to_short(b, tag):
	"<Tag>\n\t\t</Tag> left empty -> <Tag/>"
	return re.sub(r'<%s>\s*</%s>' % (tag, tag), '<%s/>' % tag, b)

# ---------------------------------------------------------------- 1. goods: prices
def goods():
	rel = 'Terrain/CIV4YieldInfos.xml'
	s = load(rel)
	def fn(b, t):
		y = t[6:]
		if y in KEEP or '<bCargo>1</bCargo>' not in b:
			return b
		for tag in ('iBuyLow', 'iBuyHigh', 'iBuyLowInit', 'iBuyHighInit'):
			b = re.sub(r'(<%s>)-?\d+(</%s>)' % (tag, tag), r'\g<1>0\g<2>', b)
		for tag in ('iNativeBuyPrice', 'iNativeSellPrice'):
			b = re.sub(r'(<%s>)-?\d+(</%s>)' % (tag, tag), r'\g<1>-1\g<2>', b)
		return b
	s, n = map_entries(s, 'YieldInfo', fn)
	save(rel, s)
	log.append('goods: %d removed goods made untradable' % n)

# ---------------------------------------------------------------- 2. yields on the map and in bonuses of all kinds
def strip_file(rel, tag):
	s = load(rel)
	def fn(b, t):
		b2 = drop_pairs(b)
		for inner in ('BuildingExtraYields', 'Yields', 'YieldChanges', 'RiverYieldIncreases', 'YieldIncreases', 'PrereqNatureYields',
				'YieldModifiers', 'BuildingYields', 'CityExtraYields', 'TaxYieldModifiers', 'ExtraYieldThresholds',
				'BuildingRequiredYieldModifiers', 'BuildingExtraYields', 'PlotExtraYields', 'YieldDemands',
				'BonusYieldChanges', 'YieldsGatherable', 'YieldEquipedNums', 'YieldProduced', 'YieldPoints'):
			b2 = empty_to_short(b2, inner)
		return b2
	s, n = map_entries(s, tag, fn)
	save(rel, s)
	log.append('%s: removed goods dropped from %d entries' % (rel, n))

# ---------------------------------------------------------------- 3. bonuses that only gave removed goods are not placed
def bonuses():
	rel = 'Terrain/CIV4BonusInfos.xml'
	s = load(rel)
	before = dict((t, re.findall(r'YIELD_(\w+)', b)) for b, t in
		[(b, re.search(r'<Type>(\w+)', b).group(1)) for b in re.findall(r'<BonusInfo>.*?</BonusInfo>', s, re.S)])
	off = []
	def fn(b, t):
		ys = [y for y in before.get(t, []) if y not in ('NONE',)]
		if ys and all(y not in KEEP for y in ys):
			off.append(t)
			b = re.sub(r'(<iPlacementOrder>)-?\d+(</iPlacementOrder>)', r'\g<1>-1\g<2>', b)
			b = re.sub(r'(<iConstAppearance>)-?\d+(</iConstAppearance>)', r'\g<1>0\g<2>', b)
		return b
	s, n = map_entries(s, 'BonusInfo', fn)
	# silver: the bonus on hills and peaks is its only steady source (a river adds nothing to a plot without silver)
	def place(b, t):
		for tag, v in BONUS_PLACEMENT.get(t, {}).items():
			b = re.sub(r'(<%s>)-?\d+(</%s>)' % (tag, tag), r'\g<1>%d\g<2>' % v, b, count=1)
		return b
	s, c = map_entries(s, 'BonusInfo', place)
	save(rel, s)
	log.append('bonuses not placed any more: %d (%s)' % (len(off), ' '.join(x[6:] for x in off)))
	log.append('bonus placement: %s' % ' '.join(sorted(BONUS_PLACEMENT)))

# silver deposits (BONUS_GOLD gives silver): one per 10 suitable land plots instead of 20, about twice as many
# Casual 0.28: base appearance 25 instead of 10 (silver deposits) and 20 instead of 10 (mineral resources), so that a map
# has silver near most colonies. Changed by hand in the XML in 0.28 together with YIELD_GOLD iPeakChange 1 (every mountain
# gives 1 silver) and the silver penalty of the features set to 0 (CIV4FeatureInfos.xml); this script does not set those two.
BONUS_PLACEMENT = {'BONUS_GOLD': {'iTilesPer': 10, 'iConstAppearance': 25}, 'BONUS_MINERALS': {'iConstAppearance': 20}}

# ---------------------------------------------------------------- 4. professions
def professions():
	rel = 'Units/CIV4ProfessionInfos.xml'
	s = load(rel)
	nl = nl_of(s)
	def yield_list(tag, ys, indent):
		if not ys:
			return '<%s/>' % tag
		inner = ''.join('%s\t<YieldType>YIELD_%s</YieldType>%s' % (indent, y, nl) for y in ys)
		return '<%s>%s%s%s</%s>' % (tag, nl, inner, indent, tag)
	def fn(b, t):
		p = t[11:]
		if p in PROFESSION_INPUTS:
			ind = re.search(r'([ \t]*)<YieldsConsumed', b).group(1)
			b = re.sub(r'<YieldsConsumed>.*?</YieldsConsumed>|<YieldsConsumed/>', yield_list('YieldsConsumed', PROFESSION_INPUTS[p], ind), b, count=1, flags=re.S)
		if p in PROFESSION_OUTPUTS:
			ind = re.search(r'([ \t]*)<YieldsProduced', b).group(1)
			b = re.sub(r'<YieldsProduced>.*?</YieldsProduced>|<YieldsProduced/>', yield_list('YieldsProduced', PROFESSION_OUTPUTS[p], ind), b, count=1, flags=re.S)
		# equipment with removed goods (black powder) is dropped
		b = drop_pairs(b)
		b = empty_to_short(b, 'YieldEquipedNums')
		return b
	s, n = map_entries(s, 'ProfessionInfo', fn)
	save(rel, s)
	log.append('professions: %d changed (new inputs, no black powder)' % n)

# ---------------------------------------------------------------- 5. costs in hammers and tools only
def convert_costs(b, cmap):
	m = re.search(r'([ \t]*)<YieldCosts>(.*?)</YieldCosts>', b, re.S)
	if not m:
		return b
	costs = re.findall(r'<YieldCost>\s*<YieldType>YIELD_(\w+)</YieldType>\s*<iCost>(-?\d+)</iCost>\s*</YieldCost>', m.group(2), re.S)
	if not any(y in cmap for y, c in costs):
		return b
	total = {}
	order = []
	for y, c in costs:
		c = int(c)
		if y in cmap:
			ny, pct = cmap[y]
			y, c = ny, c * pct // 100
		if y not in total:
			total[y] = 0
			order.append(y)
		total[y] += c
	for y in ('HAMMERS', 'TOOLS'):
		if y in order:
			order.remove(y)
	order = [y for y in ('HAMMERS', 'TOOLS') if y in total] + order
	ind = m.group(1)
	nl = '\r\n' if '\r\n' in b else '\n'
	inner = ''.join('%s\t<YieldCost>%s%s\t\t<YieldType>YIELD_%s</YieldType>%s%s\t\t<iCost>%d</iCost>%s%s\t</YieldCost>%s'
		% (ind, nl, ind, y, nl, ind, total[y], nl, ind, nl) for y in order if total[y] > 0)
	return b[:m.start()] + '%s<YieldCosts>%s%s%s</YieldCosts>' % (ind, nl, inner, ind) + b[m.end():]

def buildings():
	rel = 'Buildings/CIV4BuildingInfos.xml'
	s = load(rel)
	def fn(b, t):
		b = convert_costs(b, BUILDING_COST_MAP)
		b = drop_pairs(b)
		# a building that stays must not need a removed one
		for c in REMOVED_BUILDING_CLASSES:
			b = re.sub(r'[ \t]*<BuildingClassNeeded>\s*<BuildingClassType>BUILDINGCLASS_%s</BuildingClassType>\s*<bNeededInCity>\d</bNeededInCity>\s*</BuildingClassNeeded>[ \t]*\r?\n' % c, '', b)
		b = empty_to_short(b, 'BuildingClassNeededs')
		b = empty_to_short(b, 'YieldModifiers')
		b = empty_to_short(b, 'YieldChanges')
		return b
	s, n = map_entries(s, 'BuildingInfo', fn)
	# old typo: the granary named the building instead of its class
	s = s.replace('<BuildingClassType>BUILDING_TOWNHALL</BuildingClassType>', '<BuildingClassType>BUILDINGCLASS_TOWNHALL</BuildingClassType>')
	save(rel, s)
	log.append('buildings: %d changed (costs in hammers and tools)' % n)

# ---------------------------------------------------------------- 6. units
def set_or_insert(b, tag, value, after):
	if re.search(r'<%s>' % tag, b):
		return re.sub(r'(<%s>)-?\d+(</%s>)' % (tag, tag), r'\g<1>%d\g<2>' % value, b, count=1)
	m = re.search(r'([ \t]*)<%s>[^<]*</%s>(\r?\n)' % (after, after), b)
	assert m, (tag, after)
	return b[:m.end()] + '%s<%s>%d</%s>%s' % (m.group(1), tag, value, tag, m.group(2)) + b[m.end():]

# master craftsmen whose bonus was on a removed good: the master silversmith (spice trader) lost spices +100 %
EXPERT_MODIFIERS = {'UNIT_SPICE_TRADER': [('LUXURY_GOODS', 100)]}

def units():
	rel = 'Units/CIV4UnitInfos.xml'
	s = load(rel)
	def fn(b, t):
		c = re.search(r'<Class>UNITCLASS_(\w+)</Class>', b).group(1)
		b = convert_costs(b, UNIT_COST_MAP)
		if c in SHIP_COSTS:
			h, w = SHIP_COSTS[c]
			b = re.sub(r'(<YieldType>YIELD_HAMMERS</YieldType>\s*<iCost>)\d+', r'\g<1>%d' % h, b, count=1)
			b = re.sub(r'(<YieldType>YIELD_TOOLS</YieldType>\s*<iCost>)\d+', r'\g<1>%d' % w, b, count=1)
		b = drop_pairs(b)
		for tag in ('YieldDemands', 'YieldChanges', 'BonusYieldChanges', 'YieldModifiers', 'YieldsGatherable'):
			b = empty_to_short(b, tag)
		gone = c in REMOVED_EXPERTS or c in REMOVED_SHIPS
		if gone:
			for tag in ('iEuropeCost', 'iAfricaCost', 'iPortRoyalCost'):
				if re.search(r'<%s>' % tag, b):
					b = re.sub(r'(<%s>)-?\d+(</%s>)' % (tag, tag), lambda m: m.group(1) + (m.group(0)[len(m.group(1)):-len(m.group(2))] if m.group(0)[len(m.group(1)):-len(m.group(2))].startswith('-') else '-1') + m.group(2), b, count=1)
			b = re.sub(r'(<iImmigrationWeight>)\d+(</iImmigrationWeight>)', r'\g<1>0\g<2>', b)
		if c in REMOVED_SHIPS:
			b = re.sub(r'<PrereqBuilding>\w+</PrereqBuilding>', '<PrereqBuilding>%s</PrereqBuilding>' % DISABLED_PREREQ, b, count=1)
		if c in BOUGHT_ONLY_SHIPS:
			b = re.sub(r'<PrereqBuilding>\w+</PrereqBuilding>', '<PrereqBuilding>NONE</PrereqBuilding>', b, count=1)
			b = re.sub(r'<YieldCosts>.*?</YieldCosts>', '<YieldCosts/>', b, count=1, flags=re.S)
		if t in AFRICA_EXPERTS:
			# schema order: Europe, Port Royal, Africa - a wrong order stops the game at "XML Load Error"
			b = re.sub(r'([ \t]*<iAfricaCost>[^<]*</iAfricaCost>\r?\n[ \t]*<iAfricaCostIncrease>[^<]*</iAfricaCostIncrease>\r?\n)([ \t]*<iPortRoyalCost>[^<]*</iPortRoyalCost>\r?\n[ \t]*<iPortRoyalCostIncrease>[^<]*</iPortRoyalCostIncrease>\r?\n)', r'\2\1', b)
			after = 'iEuropeCostIncrease'
			if '<iPortRoyalCostIncrease>' in b:
				after = 'iPortRoyalCostIncrease'
			b = set_or_insert(b, 'iAfricaCost', AFRICA_EXPERTS[t], after)
			b = set_or_insert(b, 'iAfricaCostIncrease', 100, 'iAfricaCost')
			if t not in EUROPE_PLOT_EXPERTS:
				b = re.sub(r'(<iEuropeCost>)-?\d+(</iEuropeCost>)', r'\g<1>-1\g<2>', b)
				b = re.sub(r'(<iImmigrationWeight>)\d+(</iImmigrationWeight>)', r'\g<1>0\g<2>', b)
			# Port Royal no longer sells field experts: Africa is the place for them
			b = re.sub(r'(<iPortRoyalCost>)-?\d+(</iPortRoyalCost>)', r'\g<1>-1\g<2>', b)
		if t in EXPERT_MODIFIERS:
			ind = re.search(r'([ \t]*)<YieldModifiers', b).group(1)
			b = re.sub(r'<YieldModifiers>.*?</YieldModifiers>|<YieldModifiers/>',
				lambda m: yield_modifiers_xml(ind, nl_of(b), EXPERT_MODIFIERS[t], 'iYieldMod'), b, count=1, flags=re.S)
		return b
	s, n = map_entries(s, 'UnitInfo', fn)
	save(rel, s)
	log.append('units: %d changed' % n)

# ---------------------------------------------------------------- 7. CivEffect: forbid professions, buildings, units, goods
# pioneer orders that make nothing any more (their goods are gone) or only add depth.
# Reforestation is allowed again (1.0, design section 8); the AI stays locked out via DEFAULT_AI as in the original.
REMOVED_BUILDS = """QUARRY CLAY_PIT SALINA VINEYARD COLLECTORS_POST COLLECTORS_POST2 DESERT_IRRIGATION""".split()

def civeffect():
	rel = 'CivEffects/CIV4CivEffectsInfos.xml'
	s = load(rel)
	nl = nl_of(s)
	m = re.search(r'<CivEffectInfo>\s*<Type>CIV_EFFECT_DEFAULT_ALL</Type>.*?</CivEffectInfo>', s, re.S)
	b = m.group(0)
	def group(outer, inner, key, prefix, items):
		rows = ''.join('\t\t\t\t<%s>%s\t\t\t\t\t<%s>%s%s</%s>%s\t\t\t\t\t<iAllow>-50</iAllow>%s\t\t\t\t</%s>%s'
			% (inner, nl, key, prefix, it, key, nl, nl, inner, nl) for it in items)
		return '\t\t\t<%s>%s%s\t\t\t</%s>%s' % (outer, nl, rows, outer, nl)
	bonus = '\t\t\t\t<AllowBuildingClass>%s\t\t\t\t\t<eBuildingClass>BUILDINGCLASS_BONUS</eBuildingClass>%s\t\t\t\t\t<iAllow>-50</iAllow>%s\t\t\t\t</AllowBuildingClass>%s' % (nl, nl, nl, nl)
	bld = group('AllowBuildingClasses', 'AllowBuildingClass', 'eBuildingClass', 'BUILDINGCLASS_', REMOVED_BUILDING_CLASSES)
	bld = bld.replace('<AllowBuildingClasses>' + nl, '<AllowBuildingClasses>' + nl + bonus, 1)
	tg = ('\t\t<TagGroupAllow>' + nl
		+ group('AllowBuilds', 'AllowBuild', 'eBuild', 'BUILD_', REMOVED_BUILDS)
		+ bld
		+ group('AllowProfessions', 'AllowProfession', 'eProfession', 'PROFESSION_', REMOVED_PROFESSIONS)
		+ group('AllowUnitClasses', 'AllowUnitClass', 'eUnitClass', 'UNITCLASS_', REMOVED_EXPERTS)
		+ group('AllowYields', 'AllowYield', 'eYield', 'YIELD_', REMOVED)
		+ '\t\t</TagGroupAllow>' + nl)
	nb = re.sub(r'[ \t]*<TagGroupAllow>.*?</TagGroupAllow>[ \t]*\r?\n', lambda x: tg, b, count=1, flags=re.S)
	s = s[:m.start()] + nb + s[m.end():]
	save(rel, s)
	log.append('CivEffect DEFAULT_ALL: forbids %d pioneer orders' % len(REMOVED_BUILDS))
	log.append('CivEffect DEFAULT_ALL: forbids %d building classes, %d professions, %d unit classes, %d goods'
		% (len(REMOVED_BUILDING_CLASSES), len(REMOVED_PROFESSIONS), len(REMOVED_EXPERTS), len(REMOVED)))

# ---------------------------------------------------------------- 8. natives teach only experts that still exist
def natives():
	rel = 'Civilizations/CIV4CivilizationInfos.xml'
	s = load(rel)
	gone = REMOVED_EXPERTS
	def fn(b, t):
		for c in gone:
			b = re.sub(r'[ \t]*<TeachUnitClass>\s*<UnitClassType>UNITCLASS_%s</UnitClassType>\s*<i\w+>-?\d+</i\w+>\s*</TeachUnitClass>[ \t]*\r?\n' % c, '', b)
		b = empty_to_short(b, 'TeachUnitClasses')
		b = drop_pairs(b)
		return b
	s, n = map_entries(s, 'CivilizationInfo', fn)
	save(rel, s)
	log.append('civilizations: %d changed (teaching, free goods)' % n)

# ---------------------------------------------------------------- 9. events that ask for or give removed goods do not happen
def events():
	ev = load('Events/CIV4EventInfos.xml')
	bad = set()
	for b in re.findall(r'<EventInfo>.*?</EventInfo>', ev, re.S):
		if re.search(r'YIELD_' + REMOVED_RE + r'\b', b):
			bad.add(re.search(r'<Type>(\w+)</Type>', b).group(1))
	rel = 'Events/CIV4EventTriggerInfos.xml'
	s = load(rel)
	off = []
	def fn(b, t):
		evs = re.findall(r'<Event>(\w+)</Event>', b)
		if evs and all(e in bad for e in evs):
			off.append(t)
			b = re.sub(r'(<iWeight>)-?\d+(</iWeight>)', r'\g<1>0\g<2>', b, count=1)
			b = re.sub(r'(<iPercentGamesActive>)-?\d+(</iPercentGamesActive>)', r'\g<1>0\g<2>', b, count=1)
		return b
	s, n = map_entries(s, 'EventTriggerInfo', fn)
	save(rel, s)
	# events of triggers that still run: drop the removed goods from their extra yields
	strip_file('Events/CIV4EventInfos.xml', 'EventInfo')
	log.append('events: %d events name removed goods, %d triggers switched off' % (len(bad), len(off)))
	# events that only switched-off triggers can start never happen
	live = set()
	for b in re.findall(r'<EventTriggerInfo>.*?</EventTriggerInfo>', s, re.S):
		if re.search(r'<Type>(\w+)</Type>', b).group(1) not in off:
			live.update(re.findall(r'<Event>(\w+)</Event>', b))
	return sorted(e for e in bad if e not in live)

# events that stay but would give a removed good: the amount (generic parameter of the Python callback) becomes 0
EVENT_PARAMS = {
	('EVENT_SECONDCOLONY_1', 1): 0,	# applySecondCity1: sailcloth (tools and horses stay)
}

def event_params():
	rel = 'Events/CIV4EventInfos.xml'
	s = load(rel)
	def fn(b, t):
		for (ev, i), v in EVENT_PARAMS.items():
			if ev == t:
				b = re.sub(r'(<iGenericParameter%d>)-?\d+(</iGenericParameter%d>)' % (i, i), r'\g<1>%d\g<2>' % v, b, count=1)
		return b
	s, n = map_entries(s, 'EventInfo', fn)
	save(rel, s)
	log.append('event parameters set (no removed goods): %d' % n)

# ---------------------------------------------------------------- 9b. popups of the first turns that block the turn and change nothing
# Events stay on: the design uses them (EVENT_SECONDCOLONY_1 gives the wagon, crown quests, PLAN.md "Lebendig").
# Off: the Pacific quest (turn 1, nobody can reach it on the strip map) and the two mood pieces of the first
# turns, which are achievements (ACHIEVE_ATLANTIC "Ein Traum von Ruhm und Glorie", ACHIEVE_LANDFALL "Eine Neue Welt").
# Achievement popups open in single player games only (CvPlayer::gainAchievement); the oath of the first colony
# (EVENTTRIGGER_FIRSTCOLONY) stays, it is a real choice (crosses, bells or food in the town hall).
# 0.18: also the mood pieces "Richtfest" (ACHIEVE_FOUNDING, right before the oath) and "Religioese Rettung fuer die
# Wilden" (ACHIEVE_FIRST_*_MISSIONARY, from turn 2 with the missionary a nation starts with) - seen as event popups
# on turns 2-3 in a test game; achievements only record the turn and give nothing.
FLAVOUR_TRIGGERS = ['EVENTTRIGGER_PACIFIC']
ACHIEVES_OFF = ['ACHIEVE_ATLANTIC', 'ACHIEVE_LANDFALL', 'ACHIEVE_FOUNDING', 'ACHIEVE_FIRST_CHRISTIAN_MISSIONARY', 'ACHIEVE_FIRST_CHRISTIAN_MISSIONARY_PROT', 'ACHIEVE_FIRST_RUSSIAN_MISSIONARY']

def flavour_off():
	rel = 'Events/CIV4EventTriggerInfos.xml'
	s = load(rel)
	def fn(b, t):
		if t in FLAVOUR_TRIGGERS:
			b = re.sub(r'(<iWeight>)-?\d+(</iWeight>)', r'\g<1>0\g<2>', b, count=1)
			b = re.sub(r'(<iPercentGamesActive>)-?\d+(</iPercentGamesActive>)', r'\g<1>0\g<2>', b, count=1)
		return b
	s, n = map_entries(s, 'EventTriggerInfo', fn)
	save(rel, s)
	rel = 'Events/CIV4AchieveInfos.xml'
	s = load(rel)
	def fa(b, t):
		if t in ACHIEVES_OFF:
			b = re.sub(r'(<bActive>)\d(</bActive>)', r'\g<1>0\g<2>', b, count=1)
		return b
	s, m = map_entries(s, 'AchieveInfo', fa)
	save(rel, s)
	log.append('flavour popups off: %d triggers, %d achievements' % (len(FLAVOUR_TRIGGERS), len(ACHIEVES_OFF)))

def disabled_list(dead_events):
	units = re.findall(r'<Type>(UNIT_\w+)</Type>\s*<Class>UNITCLASS_(\w+)</Class>', load('Units/CIV4UnitInfos.xml'))
	dead_units = [t for t, c in units if c in REMOVED or c in REMOVED_EXPERTS or c in REMOVED_SHIPS]
	out = ['# written by economy_apply.py: entries that cannot occur in a game any more'] \
		+ ['PROFESSION_' + p for p in REMOVED_PROFESSIONS] + dead_units + dead_events
	open(os.path.join(ROOT, 'Project Files', 'casual-tools', 'economy_disabled.txt'), 'w').write('\n'.join(out) + '\n')
	log.append('economy_disabled.txt: %d entries' % (len(out) - 1))

# ---------------------------------------------------------------- 10. new names (PLAN-1.0.md G1, G9)
# 0.14: where silver comes from, and what trade goods are for. names() only adds missing texts; names_apply.py
# writes these two into the existing entries (FIX), so both places use the same wording.
SILVER_PEDIA = ('Silver comes from silver deposits on hills and mountains. A colonist mines it there as a silver miner, an expert prospector mines much more. A river alone gives no silver. You can also buy silver from the natives or in Europe. Europe pays well for it, and a silversmith turns it into silverware with tools.',
	'Silber kommt aus Silbervorkommen auf Hügeln und Bergen. Dort schürft es ein Kolonist im Beruf Schürfer (Silber), ein Erfahrener Schürfer deutlich mehr. Ein Fluss allein bringt kein Silber. Silber kann man auch bei den Ureinwohnern oder in Europa kaufen. Europa zahlt gut dafür, und ein Silberschmied macht daraus mit Werkzeug Silberwaren.')
TRADE_GOODS_PEDIA = ('Trade goods come from Europe only; no colony makes them. Buy them in Europe for trade with native villages: the natives pay a little more than Europe asks, most in a village that wants them, less once a village has plenty.',
	'Handelswaren gibt es nur in Europa, keine Kolonie stellt sie her. Man kauft sie in Europa für den Handel mit den Dörfern der Ureinwohner: Die Ureinwohner zahlen etwas mehr, als Europa verlangt, am meisten in einem Dorf, das sie sich wünscht, weniger, wenn ein Dorf schon viele hat.')
TEXTS = [
	('TXT_KEY_CASUAL_YIELD_SILVER', 'Silver', 'Silber'),
	('TXT_KEY_CASUAL_YIELD_SILVER_PEDIA', SILVER_PEDIA[0],
		SILVER_PEDIA[1]),
	('TXT_KEY_CASUAL_YIELD_TRADE_GOODS', 'Trade Goods', 'Handelswaren'),
	('TXT_KEY_CASUAL_YIELD_TRADE_GOODS_PEDIA', TRADE_GOODS_PEDIA[0],
		TRADE_GOODS_PEDIA[1]),
	('TXT_KEY_CASUAL_YIELD_SILVERWARE', 'Silverware', 'Silberwaren'),
	('TXT_KEY_CASUAL_YIELD_SILVERWARE_PEDIA', 'A silversmith makes silverware from silver and tools. It is worth more in Europe than the silver alone.',
		'Ein Silberschmied fertigt Silberwaren aus Silber und Werkzeug. In Europa sind sie mehr wert als das Silber allein.'),
	('TXT_KEY_CASUAL_YIELD_LINED_COATS', 'Lined Coats', 'Gefütterte Mäntel'),
	('TXT_KEY_CASUAL_YIELD_LINED_COATS_PEDIA', 'A padder lines coats with cloth in the padding workshop. Lined coats fetch a higher price than plain coats.',
		'Ein Polsterer füttert Mäntel in der Polsterei mit Stoff. Gefütterte Mäntel bringen mehr Geld als einfache Mäntel.'),
	('TXT_KEY_CASUAL_PROFESSION_SILVERSMITH', 'Silversmith:Silversmiths', 'Silberschmied:Silberschmiede'),
	('TXT_KEY_CASUAL_PROFESSION_SILVERSMITH_PEDIA', 'The silversmith works in the silversmithy and makes silverware from silver and tools.',
		'Der Silberschmied arbeitet in der Silberschmiede und fertigt Silberwaren aus Silber und Werkzeug.'),
	('TXT_KEY_CASUAL_BUILDING_SILVERSMITH_HOUSE', "Silversmith's House", 'Haus des Silberschmieds'),
	('TXT_KEY_CASUAL_BUILDING_SILVERSMITHY', 'Silversmithy', 'Silberschmiede'),
	('TXT_KEY_CASUAL_BUILDING_SILVERWORKS', 'Silverworks', 'Silbermanufaktur'),
	('TXT_KEY_CASUAL_BUILDING_SILVERSMITH_PEDIA', 'Silversmiths work here, turning silver and tools into silverware. Each level offers more workplaces.',
		'Hier arbeiten Silberschmiede und machen aus Silber und Werkzeug Silberwaren. Jede Stufe bietet mehr Arbeitsplätze.'),
]
RENAME = [	# file, entry tag, entry type, text key prefix (Description, Civilopedia)
	('Terrain/CIV4YieldInfos.xml', 'YieldInfo', 'YIELD_GOLD', 'TXT_KEY_CASUAL_YIELD_SILVER'),
	('Terrain/CIV4YieldInfos.xml', 'YieldInfo', 'YIELD_HOUSEHOLD_GOODS', 'TXT_KEY_CASUAL_YIELD_TRADE_GOODS'),
	('Terrain/CIV4YieldInfos.xml', 'YieldInfo', 'YIELD_LUXURY_GOODS', 'TXT_KEY_CASUAL_YIELD_SILVERWARE'),
	('Terrain/CIV4YieldInfos.xml', 'YieldInfo', 'YIELD_PADDED_LEATHER_COATS', 'TXT_KEY_CASUAL_YIELD_LINED_COATS'),
	('Units/CIV4ProfessionInfos.xml', 'ProfessionInfo', 'PROFESSION_SPICE_TRADER', 'TXT_KEY_CASUAL_PROFESSION_SILVERSMITH'),
	('Buildings/CIV4BuildingInfos.xml', 'BuildingInfo', 'BUILDING_SPICE_TRADERS_HOUSE', ('TXT_KEY_CASUAL_BUILDING_SILVERSMITH_HOUSE', 'TXT_KEY_CASUAL_BUILDING_SILVERSMITH_PEDIA')),
	('Buildings/CIV4BuildingInfos.xml', 'BuildingInfo', 'BUILDING_SPICE_TRADERS_POST', ('TXT_KEY_CASUAL_BUILDING_SILVERSMITHY', 'TXT_KEY_CASUAL_BUILDING_SILVERSMITH_PEDIA')),
	('Buildings/CIV4BuildingInfos.xml', 'BuildingInfo', 'BUILDING_SPICE_TRADERS_HALL', ('TXT_KEY_CASUAL_BUILDING_SILVERWORKS', 'TXT_KEY_CASUAL_BUILDING_SILVERSMITH_PEDIA')),
]

def names():
	rel = 'Text/CIV4GameText_Colonization_utf8.xml'
	s = load(rel)
	nl = nl_of(s)
	add = ''
	for tag, en, de in TEXTS:
		if '<Tag>%s</Tag>' % tag in s:
			continue
		add += ('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t\t<French>%s</French>\n\t\t<German>%s</German>\n'
			'\t\t<Italian>%s</Italian>\n\t\t<Spanish>%s</Spanish>\n\t</TEXT>\n' % (tag, en, en, de, en, en)).replace('\n', nl)
	m = re.search(r'<Civ4GameText[^>]*>\r?\n', s)
	s = s[:m.end()] + add + s[m.end():]
	save(rel, s)
	for rel, tag, typ, key in RENAME:
		d, pedia = key if isinstance(key, tuple) else (key, key + '_PEDIA')
		s = load(rel)
		def fn(b, t):
			if t != typ:
				return b
			b = re.sub(r'<Description>\w+</Description>', '<Description>%s</Description>' % d, b, count=1)
			return re.sub(r'<Civilopedia>\w+</Civilopedia>', '<Civilopedia>%s</Civilopedia>' % pedia, b, count=1)
		s, n = map_entries(s, tag, fn)
		save(rel, s)
	log.append('names: %d new texts, %d entries renamed' % (add.count('<TEXT>'), len(RENAME)))

# ---------------------------------------------------------------- 11. founding father bonuses on removed workshops move to a chain that stays
TRAIT_REMAP = {	# trait: ([old classes], [new classes], new yield)
	'TRAIT_JOHN_WINTHROP_THE_YOUNGER': (['FIREWORKERS_HOUSE', 'FIREWORKERS_SHOP', 'FIREWORKERS_FACTORY'], ['ARMORY', 'MAGAZINE', 'ARSENAL'], 'MUSKETS'),
	'TRAIT_EUSEBIO_FRANCISO_KINO': (['OIL_TRADER_HOUSE', 'OIL_TRADER_SHOP', 'OIL_TRADER_FACTORY'], ['DISTILLERS_HOUSE', 'DISTILLERY', 'RUM_FACTORY'], 'RUM'),
	'TRAIT_HUMPHREY_GILBERT': (['OIL_TRADER_HOUSE', 'OIL_TRADER_SHOP', 'OIL_TRADER_FACTORY'], ['TOBACCONIST_HOUSE', 'TOBACCONIST_SHOP', 'CIGAR_FACTORY'], 'CIGARS'),
	'TRAIT_SAMUEL_BLOMMAERT': (['DYERS_HOUSE', 'DYERY', 'LARGE_DYERY'], ['WEAVERS_HOUSE', 'WEAVERS_SHOP', 'TEXTILE_MILL'], 'CLOTH'),
	'TRAIT_WILLIAM_STRACHEY': (['TANNERS_HOUSE', 'TANNERY', 'LEATHER_FACTORY'], ['FUR_TRADERS_HOUSE', 'FUR_TRADING_POST', 'FUR_FACTORY'], 'COATS'),
	'TRAIT_GABRIEL_LALLEMANT': (['VINTAGERS_HOUSE', 'WINERY', 'WINE_FACTORY'], ['BREWERS_HOUSE', 'BREWERY', 'BEER_FACTORY'], 'BEER'),
	'TRAIT_GABRIEL_DE_CLIEU': (['ROASTER_HOUSE', 'ROASTER_SHOP', 'ROASTER_FACTORY'], ['BAKER_HOUSE', 'BAKER_SHOP', 'BAKERY'], 'BAKERY_GOODS'),
	'TRAIT_JAKOB_FUGGER': (['SPICE_TRADERS_HOUSE', 'SPICE_TRADERS_POST', 'SPICE_TRADERS_HALL'], ['SPICE_TRADERS_HOUSE', 'SPICE_TRADERS_POST', 'SPICE_TRADERS_HALL'], 'LUXURY_GOODS'),
}

def trait_remap():
	rel = 'Civilizations/CIV4TraitInfos.xml'
	s = load(rel)
	n = [0]
	def fn(b, t):
		if t not in TRAIT_REMAP:
			return b
		olds, news, y = TRAIT_REMAP[t]
		for o, nw in zip(olds, news):
			pat = r'(<BuildingClassType>)BUILDINGCLASS_%s(</BuildingClassType>\s*<BuildingYields>\s*<YieldChange>\s*<YieldType>)YIELD_\w+(</YieldType>)' % o
			b, k = re.subn(pat, r'\g<1>BUILDINGCLASS_%s\g<2>YIELD_%s\g<3>' % (nw, y), b)
			n[0] += k
		return b
	s, c = map_entries(s, 'TraitInfo', fn)
	save(rel, s)
	log.append('founding father bonuses moved to remaining workshops: %d' % n[0])

# ---------------------------------------------------------------- 12. less depth (KOMPLEXITAET.md 2 and 4), colonial players only
# 4th and 5th steps of a building chain, and three of six land transports. Locked in DEFAULT_EUROPEAN, not DEFAULT_ALL,
# because natives use the classes GREAT_BASTION (native wall) and CUSTOM_OFFICE (chickee) for their own buildings.
SLIM_BUILDING_CLASSES = """GREAT_TOOL_FACTORY GREAT_ARSENAL GREAT_WHEELWRIGHTS_WORKSHOP GREAT_CATHEDRAL MINSTER
GREAT_UNIVERSITY GREAT_SHIPYARD CITADEL GREAT_BASTION CUSTOM_OFFICE CENTRAL_CITY_MARKET TRAIN_STATION""".split()
# the trek (4 slots, needs a lumber mill) stays as the big wagon
SLIM_UNIT_CLASSES = """STAGECOACH CARRIER TRAIN""".split()

def slim():
	rel = 'CivEffects/CIV4CivEffectsInfos.xml'
	s = load(rel)
	nl = nl_of(s)
	m = re.search(r'<CivEffectInfo>\s*<Type>CIV_EFFECT_DEFAULT_EUROPEAN</Type>.*?</CivEffectInfo>', s, re.S)
	b = m.group(0)
	def group(outer, inner, key, prefix, items):
		rows = ''.join('\t\t\t\t<%s>%s\t\t\t\t\t<%s>%s%s</%s>%s\t\t\t\t\t<iAllow>-50</iAllow>%s\t\t\t\t</%s>%s'
			% (inner, nl, key, prefix, it, key, nl, nl, inner, nl) for it in items)
		return '\t\t\t<%s>%s%s\t\t\t</%s>%s' % (outer, nl, rows, outer, nl)
	for outer in ('AllowBuildingClasses', 'AllowUnitClasses'):
		b = re.sub(r'[ \t]*<%s>.*?</%s>[ \t]*\r?\n' % (outer, outer), '', b, flags=re.S)
	b = b.replace('\t\t\t<AllowConqueringCities>', group('AllowBuildingClasses', 'AllowBuildingClass', 'eBuildingClass', 'BUILDINGCLASS_', SLIM_BUILDING_CLASSES) + '\t\t\t<AllowConqueringCities>', 1)
	b = b.replace('\t\t\t<iAllowFoundCity>', group('AllowUnitClasses', 'AllowUnitClass', 'eUnitClass', 'UNITCLASS_', SLIM_UNIT_CLASSES) + '\t\t\t<iAllowFoundCity>', 1)
	s = s[:m.start()] + b + s[m.end():]
	save(rel, s)
	# the governor's statue needed the regional market; the town market will do
	rel = 'Buildings/CIV4BuildingInfos.xml'
	s = load(rel)
	def fn(b, t):
		if t != 'BUILDING_STATUE_GOVERNOR':
			return b
		return b.replace('<BuildingClassType>BUILDINGCLASS_CENTRAL_CITY_MARKET</BuildingClassType>', '<BuildingClassType>BUILDINGCLASS_TOWN_MARKET</BuildingClassType>')
	s, n = map_entries(s, 'BuildingInfo', fn)
	save(rel, s)
	log.append('less depth: colonial players cannot build %d buildings and %d land transports' % (len(SLIM_BUILDING_CLASSES), len(SLIM_UNIT_CLASSES)))

# ---------------------------------------------------------------- 13. price gaps (ENTWURF-1.0.md 5.2 "Preisabstände")
# Every processing step must pay: the finished good sells for at least 1.5 times, better about 2 times,
# the value of the raw goods one unit consumes (economy_check.py fails below 1.5).
# Silver was the outlier (39.5 raw against 16 for silverware): silver comes down, silverware and the
# two-input goods (padded furniture, lined coats: 2 inputs of about 10 each) go up, muskets a little.
# per location: (iBuyLow, iBuyHigh, iBuyLowInit, iBuyHighInit); iSellPriceDifference stays as it is
PRICE_GAPS = {
	'GOLD':                 {'EUROPE': (6, 13, 11, 13), 'AFRICA': (6, 12, 11, 12), 'PORT_ROYAL': (6, 13, 12, 13)},
	'LUXURY_GOODS':         {'EUROPE': (18, 38, 36, 38), 'AFRICA': (19, 40, 38, 40), 'PORT_ROYAL': (19, 40, 38, 40)},
	'PADDED_FURNITURE':     {'EUROPE': (19, 39, 37, 39), 'AFRICA': (18, 38, 36, 38), 'PORT_ROYAL': (18, 39, 37, 39)},
	'PADDED_LEATHER_COATS': {'EUROPE': (19, 39, 37, 39), 'AFRICA': (17, 37, 35, 37), 'PORT_ROYAL': (17, 37, 35, 37)},
	'MUSKETS':              {'EUROPE': (6, 13, 12, 13)},
	# 0.14: festive clothes were +195 % over cloth (29.5 against 10); now about +100 % like the other second steps
	'FESTIVE_CLOTHES':      {'EUROPE': (8, 21, 19, 21), 'AFRICA': (19, 20, 19, 20), 'PORT_ROYAL': (19, 20, 19, 20)},
	# 0.14: Africa and Port Royal paid more for food (5-6) and lumber (4-5) than for cash crops (3-4)
	'FOOD':                 {'AFRICA': (2, 3, 2, 3), 'PORT_ROYAL': (2, 3, 2, 3)},
	'LUMBER':               {'AFRICA': (2, 3, 2, 3), 'PORT_ROYAL': (2, 3, 2, 3)},
}
# natives sold silver for 20 when Europe paid 39.5: keep about half of the Europe price
# trade goods (no producer, Europe sells them for about 15): natives paid 9 (11 when wanted), a sure loss; now 18
NATIVE_PRICE_GAPS = {'GOLD': {'iNativeSellPrice': 6}, 'HOUSEHOLD_GOODS': {'iNativeBuyPrice': 18}}

def price_gaps():
	rel = 'Terrain/CIV4YieldInfos.xml'
	s = load(rel)
	def fn(b, t):
		y = t[6:]
		for loc, vals in PRICE_GAPS.get(y, {}).items():
			def table(m):
				p = m.group(0)
				for tag, v in zip(('iBuyLow', 'iBuyHigh', 'iBuyLowInit', 'iBuyHighInit'), vals):
					p = re.sub(r'(<%s>)-?\d+(</%s>)' % (tag, tag), r'\g<1>%d\g<2>' % v, p, count=1)
				return p
			b = re.sub(r'<PriceTable>\s*<location>TRADE_LOCATION_%s</location>.*?</PriceTable>' % loc, table, b, count=1, flags=re.S)
		for tag, v in NATIVE_PRICE_GAPS.get(y, {}).items():
			b = re.sub(r'(<%s>)-?\d+(</%s>)' % (tag, tag), r'\g<1>%d\g<2>' % v, b, count=1)
		return b
	s, n = map_entries(s, 'YieldInfo', fn)
	save(rel, s)
	log.append('price gaps: %d goods changed (%d with new prices)' % (n, len(PRICE_GAPS)))

# ---------------------------------------------------------------- 14. buildings whose workplaces nobody can fill any more
# market (household goods / field tools traders), docks (sailcloth maker), stables (milkmaids): every profession of their
# special building type is removed. The slots go (economy_check.py checks it); storage, market, harbour and horse modifiers stay.
NO_WORKER_BUILDINGS = """MARKET TOWN_MARKET DOCK DRYDOCK SHIPYARD STABLE RANCH HORSE_MARKET""".split()
# third steps of a chain get +50 % on their product; the silverworks lost it with spices and salt
THIRD_TIER_MODIFIERS = {'SPICE_TRADERS_HALL': [('LUXURY_GOODS', 50)]}

def yield_modifiers_xml(ind, nl, mods, value_tag):
	rows = ''.join('%s\t<YieldModifier>%s%s\t\t<YieldType>YIELD_%s</YieldType>%s%s\t\t<%s>%d</%s>%s%s\t</YieldModifier>%s'
		% (ind, nl, ind, y, nl, ind, value_tag, v, value_tag, nl, ind, nl) for y, v in mods)
	return '<YieldModifiers>%s%s%s</YieldModifiers>' % (nl, rows, ind)

def building_slots():
	rel = 'Buildings/CIV4BuildingInfos.xml'
	s = load(rel)
	nl = nl_of(s)
	def fn(b, t):
		name = t[9:]
		if name in NO_WORKER_BUILDINGS:
			for tag in ('iMaxWorkers', 'iProfessionOutput'):
				b = re.sub(r'(<%s>)-?\d+(</%s>)' % (tag, tag), r'\g<1>0\g<2>', b, count=1)
		if name in THIRD_TIER_MODIFIERS:
			ind = re.search(r'([ \t]*)<YieldModifiers', b).group(1)
			b = re.sub(r'<YieldModifiers>.*?</YieldModifiers>|<YieldModifiers/>',
				lambda m: yield_modifiers_xml(ind, nl, THIRD_TIER_MODIFIERS[name], 'iModifier'), b, count=1, flags=re.S)
		return b
	s, n = map_entries(s, 'BuildingInfo', fn)
	save(rel, s)
	log.append('buildings: %d without workplaces, %d third steps with +50 %%' % (len(NO_WORKER_BUILDINGS), len(THIRD_TIER_MODIFIERS)))

# ---------------------------------------------------------------- 15. cargo units carry the name of their good (ship and wagon tooltips)
def cargo_names():
	ys = load('Terrain/CIV4YieldInfos.xml')
	desc = {}
	for b in re.findall(r'<YieldInfo>.*?</YieldInfo>', ys, re.S):
		y = re.search(r'<Type>YIELD_(\w+)</Type>', b).group(1)
		if y in KEEP and '<bCargo>1</bCargo>' in b:
			desc['UNIT_' + y] = re.search(r'<Description>(\w+)</Description>', b).group(1)
	rel = 'Units/CIV4UnitInfos.xml'
	s = load(rel)
	def fn(b, t):
		if t not in desc:
			return b
		return re.sub(r'<Description>\w+</Description>', '<Description>%s</Description>' % desc[t], b, count=1)
	s, n = map_entries(s, 'UnitInfo', fn)
	save(rel, s)
	log.append('cargo units named like their good: %d changed' % n)

# ---------------------------------------------------------------- 16. founding fathers whose bonus was only on removed goods, or on locked steps
# trait: {list tag: [(class or None, yield or unit class, value)]}; the list is written as given (replaces the old one)
FATHER_BONUS = {
	# hemp and sailcloth in the docks -> production in the docks (ships are built there)
	'TRAIT_ROBERT_MORRIS': {'BuildingYieldChanges': [('DOCK', 'HAMMERS', 1), ('DRYDOCK', 'HAMMERS', 2), ('SHIPYARD', 'HAMMERS', 3)]},
	# wool and wool cloth at the weaver -> the seamstress: formal clothes at the tailor
	'TRAIT_BETSY_ROSS': {'BuildingYieldChanges': [('TAILOR_HOUSE', 'FESTIVE_CLOTHES', 1), ('TAILOR_SHOP', 'FESTIVE_CLOTHES', 2), ('TAILOR_FACTORY', 'FESTIVE_CLOTHES', 3)]},
	# cheese in the stables -> horses in the stables
	'TRAIT_JOHN_MAURICE': {'BuildingYieldChanges': [('STABLE', 'HORSES', 1), ('RANCH', 'HORSES', 2), ('HORSE_MARKET', 'HORSES', 3)]},
	# cattle and sheep +20 % -> horses +20 % (the breeder)
	'TRAIT_ROBERT_BAKEWELL': {'YieldModifiers': [(None, 'HORSES', 20)]},
	# chicken +20 % -> food +10 % (he saved starving Jamestown)
	'TRAIT_THOMAS_WEST_DE_LA_WARR': {'YieldModifiers': [(None, 'FOOD', 10)]},
	# coca leaves +35 % -> health +25 % (the physician)
	'TRAIT_NICOLAS_MONARDES': {'YieldModifiers': [(None, 'HEALTH', 25)]},
	# whale oil +25 %, whaling boats +1 move -> caravels +1 move (his free whaling boats are caravels now)
	'TRAIT_WILLEM_BARENTS': {'YieldModifiers': [], 'UnitMoveChanges': [(None, 'CARAVEL', 1)]},
}
# locked 4th and 5th steps (SLIM_BUILDING_CLASSES, SLIM_UNIT_CLASSES): a father's bonus moves to the highest step that stays;
# a yield bonus there rises to the value of the first locked step
LOCKED_STEP = {'GREAT_UNIVERSITY': 'UNIVERSITY', 'GREAT_CATHEDRAL': 'CATHEDRAL', 'MINSTER': 'CATHEDRAL',
	'GREAT_ARSENAL': 'ARSENAL', 'GREAT_TOOL_FACTORY': 'TOOL_FACTORY', 'GREAT_SHIPYARD': 'SHIPYARD',
	'CENTRAL_CITY_MARKET': 'TOWN_MARKET', 'CUSTOM_OFFICE': 'CUSTOM_HOUSE', 'GREAT_WHEELWRIGHTS_WORKSHOP': 'WHEELWRIGHTS_WORKSHOP',
	'CITADEL': 'STRONGHOLD', 'STAGECOACH': 'TREK', 'CARRIER': 'TREK', 'TRAIN': 'TREK'}

def trait_list_xml(tag, rows, ind, nl):
	if not rows:
		return '<%s/>' % tag
	i1, i2, i3, i4 = ind + '\t', ind + '\t\t', ind + '\t\t\t', ind + '\t\t\t\t'
	out = []
	for c, y, v in rows:
		if tag == 'BuildingYieldChanges':
			out.append('%s<BuildingYieldChange>%s%s<BuildingClassType>BUILDINGCLASS_%s</BuildingClassType>%s%s<BuildingYields>%s'
				'%s<YieldChange>%s%s<YieldType>YIELD_%s</YieldType>%s%s<iYieldChange>%d</iYieldChange>%s%s</YieldChange>%s'
				'%s</BuildingYields>%s%s</BuildingYieldChange>%s'
				% (i1, nl, i2, c, nl, i2, nl, i3, nl, i4, y, nl, i4, v, nl, i3, nl, i2, nl, i1, nl))
		elif tag == 'YieldModifiers':
			out.append('%s<YieldModifier>%s%s<YieldType>YIELD_%s</YieldType>%s%s<iYield>%d</iYield>%s%s</YieldModifier>%s'
				% (i1, nl, i2, y, nl, i2, v, nl, i1, nl))
		elif tag == 'UnitMoveChanges':
			out.append('%s<UnitMoveChange>%s%s<UnitClass>UNITCLASS_%s</UnitClass>%s%s<iChange>%d</iChange>%s%s</UnitMoveChange>%s'
				% (i1, nl, i2, y, nl, i2, v, nl, i1, nl))
	return '<%s>%s%s%s</%s>' % (tag, nl, ''.join(out), ind, tag)

def locked_steps(b):
	"move bonuses on locked classes to the highest step that stays (only father traits)"
	# yields per building: the step that stays gets the value of the first locked step if that is higher
	entries = re.findall(r'<BuildingYieldChange>\s*<BuildingClassType>BUILDINGCLASS_(\w+)</BuildingClassType>\s*<BuildingYields>(.*?)</BuildingYields>', b, re.S)
	have = dict((c, dict(re.findall(r'<YieldType>YIELD_(\w+)</YieldType>\s*<iYieldChange>(-?\d+)<', ys))) for c, ys in entries)
	for c, ys in entries:
		new = LOCKED_STEP.get(c)
		if not new or new not in have:
			continue
		for y, v in re.findall(r'<YieldType>YIELD_(\w+)</YieldType>\s*<iYieldChange>(-?\d+)<', ys):
			cur = have[new].get(y)
			if cur is not None and int(v) > int(cur) and not have[new].get('_raised_' + y):
				b = re.sub(r'(<BuildingClassType>BUILDINGCLASS_%s</BuildingClassType>\s*<BuildingYields>.*?<YieldType>YIELD_%s</YieldType>\s*<iYieldChange>)-?\d+' % (new, y),
					r'\g<1>%s' % v, b, count=1, flags=re.S)
				have[new][y] = v
				have[new]['_raised_' + y] = True	# first locked step only
	for inner, key in (('BuildingYieldChange', 'BuildingClassType'), ('BuildingProductionModifier', 'BuildingClass'),
			('UnitMoveChange', 'UnitClass'), ('UnitStrengthModifier', 'UnitClass')):
		prefix = 'UNITCLASS_' if key == 'UnitClass' else 'BUILDINGCLASS_'
		present = set(re.findall(r'<%s>\s*<%s>%s(\w+)</%s>' % (inner, key, prefix, key), b))
		for c in sorted(present):
			new = LOCKED_STEP.get(c)
			if not new:
				continue
			pat = r'[ \t]*<%s>\s*<%s>%s%s</%s>.*?</%s>[ \t]*\r?\n' % (inner, key, prefix, c, key, inner)
			if new in present or inner == 'BuildingYieldChange':
				b = re.sub(pat, '', b, count=1, flags=re.S)	# the step that stays has its own bonus already
			else:
				b = b.replace('<%s>%s%s</%s>' % (key, prefix, c, key), '<%s>%s%s</%s>' % (key, prefix, new, key), 1)
				present.add(new)
	return b

def father_bonuses():
	fathers = set(re.findall(r'<Trait>(\w+)</Trait>', load('GameInfo/CIV4FatherInfos.xml')))
	rel = 'Civilizations/CIV4TraitInfos.xml'
	s = load(rel)
	nl = nl_of(s)
	def fn(b, t):
		for tag, rows in FATHER_BONUS.get(t, {}).items():
			ind = re.search(r'([ \t]*)<%s[ />]' % tag, b).group(1)
			b = re.sub(r'<%s>.*?</%s>|<%s/>' % (tag, tag, tag), lambda m: trait_list_xml(tag, rows, ind, nl), b, count=1, flags=re.S)
		if t in fathers:
			b = locked_steps(b)
			for tag in ('BuildingYieldChanges', 'BuildingProductionModifiers', 'UnitMoveChanges', 'UnitStrengthModifiers'):
				b = empty_to_short(b, tag)
		return b
	s, n = map_entries(s, 'TraitInfo', fn)
	save(rel, s)
	log.append('founding fathers: %d traits changed (new bonus or locked steps)' % n)

# ---------------------------------------------------------------- 16b. ship bonuses of traits (fathers, nations, leaders) on removed ships
# Moves and strength on a removed ship class go to the ship of the same kind that stays (trade ships -> caravel,
# merchantman or galleon, warships -> frigate); an entry whose new class is already listed is dropped.
# Entries with the wrong prefix (UNIT_SMALL_COASTAL_SHIP in TRAIT_SEAFARERS) never worked and are dropped.
TRAIT_SHIP = {'SMALL_COASTAL_SHIP': 'CARAVEL', 'FISHING_BOAT': 'CARAVEL', 'WHALING_BOAT': 'CARAVEL',
	'BIG_COASTAL_SHIP': 'MERCHANTMAN', 'FLUYT': 'MERCHANTMAN', 'CARRACK': 'MERCHANTMAN', 'SCHOONER': 'MERCHANTMAN',
	'BRIGANTINE': 'MERCHANTMAN', 'WEST_INDIAMAN': 'GALLEON',
	'SLOOP': 'FRIGATE', 'CORVETTE': 'FRIGATE', 'NAVAL_BRIG': 'FRIGATE', 'SHIP_OF_THE_LINE': 'FRIGATE', 'COLONIAL_MAN_O_WAR': 'FRIGATE'}

def trait_ships():
	rel = 'Civilizations/CIV4TraitInfos.xml'
	s = load(rel)
	n = [0]
	def fn(b, t):
		for outer, inner in (('UnitMoveChanges', 'UnitMoveChange'), ('UnitStrengthModifiers', 'UnitStrengthModifier')):
			present = re.findall(r'<%s>\s*<UnitClass>(\w+)</UnitClass>' % inner, b)
			for c in present:
				pat = r'[ \t]*<%s>\s*<UnitClass>%s</UnitClass>.*?</%s>[ \t]*\r?\n' % (inner, c, inner)
				if c.startswith('UNIT_') and not c.startswith('UNITCLASS_'):
					b = re.sub(pat, '', b, count=1, flags=re.S)
					n[0] += 1
					continue
				new = TRAIT_SHIP.get(c[len('UNITCLASS_'):])
				if not new:
					continue
				now = re.findall(r'<%s>\s*<UnitClass>(\w+)</UnitClass>' % inner, b)
				if 'UNITCLASS_' + new in now:
					b = re.sub(pat, '', b, count=1, flags=re.S)
				else:
					b = b.replace('<UnitClass>%s</UnitClass>' % c, '<UnitClass>UNITCLASS_%s</UnitClass>' % new, 1)
				n[0] += 1
			b = empty_to_short(b, outer)
		return b
	s, c = map_entries(s, 'TraitInfo', fn)
	save(rel, s)
	log.append('trait ship bonuses on removed ships: %d entries moved or dropped in %d traits' % (n[0], c))

# ---------------------------------------------------------------- 16c. custom house in the mid game (sells the surplus by itself)
# Ships never sail by themselves; the custom house sells what spoils. BTP: after the second warehouse expansion,
# 550 hammers and 200 tools. Casual: after the first expansion, 300 hammers and 100 tools (XML values, the game
# speed scales them). Shipyard and palace stay needed (the port is the capital).
CUSTOM_HOUSE_COST = [('HAMMERS', 300), ('TOOLS', 100)]

def custom_house():
	rel = 'Buildings/CIV4BuildingInfos.xml'
	s = load(rel)
	def fn(b, t):
		if t != 'BUILDING_CUSTOM_HOUSE':
			return b
		for y, v in CUSTOM_HOUSE_COST:
			b = re.sub(r'(<YieldType>YIELD_%s</YieldType>\s*<iCost>)\d+' % y, r'\g<1>%d' % v, b, count=1)
		return b.replace('<BuildingClassType>BUILDINGCLASS_WAREHOUSE_EXPANSION_2</BuildingClassType>',
			'<BuildingClassType>BUILDINGCLASS_WAREHOUSE_EXPANSION</BuildingClassType>', 1)
	s, n = map_entries(s, 'BuildingInfo', fn)
	save(rel, s)
	log.append('custom house: needs the first warehouse expansion, costs %s (%d changed)' % (', '.join('%d %s' % (v, y.lower()) for y, v in CUSTOM_HOUSE_COST), n))

# ---------------------------------------------------------------- 17. element order as the schema wants it (schemacheck.py)
# CIV4CivEffectsInfosSchema.xml: TagGroupGrowth = iLearningByDoingModifier, then iNumUnitsOnDockChange
# (upstream Juan de Pareja had them the other way round)
def schema_order():
	rel = 'CivEffects/CIV4CivEffectsInfos.xml'
	s = load(rel)
	s, n = re.subn(r'([ \t]*<iNumUnitsOnDockChange>[^<]*</iNumUnitsOnDockChange>\r?\n)([ \t]*<iLearningByDoingModifier>[^<]*</iLearningByDoingModifier>\r?\n)', r'\2\1', s)
	save(rel, s)
	log.append('schema order fixed: %d' % n)

trait_remap()
schema_order()
goods()
price_gaps()
for rel, tag in [('Terrain/CIV4TerrainInfos.xml', 'TerrainInfo'), ('Terrain/CIV4FeatureInfos.xml', 'FeatureInfo'),
		('Terrain/CIV4ImprovementInfos.xml', 'ImprovementInfo'), ('Units/CIV4BuildInfos.xml', 'BuildInfo'),
		('Civilizations/CIV4TraitInfos.xml', 'TraitInfo'), ('GameInfo/CIV4CivicInfos.xml', 'CivicInfo'),
		('GameInfo/CIV4EmphasizeInfo.xml', 'EmphasizeInfo'), ('Events/CIV4AchieveInfos.xml', 'AchieveInfo')]:
	strip_file(rel, tag)
bonuses()
strip_file('Terrain/CIV4BonusInfos.xml', 'BonusInfo')
professions()
buildings()
units()
civeffect()
natives()
national_experts()
start_ships()
gifts()
disabled_list(events())
event_params()
flavour_off()
slim()
names()
building_slots()
cargo_names()
father_bonuses()
trait_ships()
custom_house()
for l in log:
	print(l)
