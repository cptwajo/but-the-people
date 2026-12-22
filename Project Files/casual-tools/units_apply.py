# units_apply.py [MOD_ROOT]
# Casual 0.40: fewer units (docs/casual/NAMEN.md, table "Einheiten seit 0.40").
# About half of the person units and most soldier professions only differed in small numbers. They are merged:
# every place that gives, sells, requires or modifies a removed unit now names the unit that took over.
# The DLL has the type lists compiled in, so the XML entries stay, but nothing can reach them any more:
#   - every civilization maps the removed classes to NONE, CIV_EFFECT_DEFAULT_ALL forbids them,
#     no price, no immigration, no teaching;
#   - fathers, traits, goodies, events, achievements, defines, promotions, start units use the new classes.
# Run after economy_apply.py (that one rewrites the DEFAULT_ALL lists). Safe to rerun, keeps line endings.
# units_check.py proves that no reachable reference is left.
import sys, os, re

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
XML = os.path.join(ROOT, 'Assets', 'XML')

# removed unit class -> class that takes over
CLASS = {}
def m(new, olds):
	for o in olds.split():
		CLASS[o] = new
m('AFRICAN_SLAVE', 'NATIVE_SLAVE')
m('COLONIST', 'FREED_SLAVE FAILED_MISSIONARY FAILED_TRADER EXPERT_SETTLER')
m('INDENTURED_SERVANT', 'MESTIZZO MULATTO')
m('CRIMINAL', 'PRISONER_OF_WAR')
m('STATESMAN', 'NOBLE GOVERNOR EMIGRANT')
m('CHRISTIAN_MISSIONARY', 'PREACHER BISHOP')
m('EXPERT_TRADER', 'SEASONED_TRADER')
m('CARPENTER', 'ECCENTRIC_ARCHITECT')
m('VETERAN', 'EUROPEAN_LINE_INFANTRY VETERAN_TOWN_GUARD MILITIA HESSIAN CONTINENTAL_GUARD NATIVE_MERC RANGER CONQUISTADOR BUCCANNEER SLAVE_HUNTER SLAVE_MASTER')
m('VETERAN_DRAGOON', 'VETERAN_CAVALRY MOUNTED_CONQUISTADOR')
m('HEAVY_ARTILLERY', 'LIGHT_ARTILLERY MORTAR')
m('GREAT_GENERAL', 'BRAVE_LIEUTENANT')
m('GREAT_ADMIRAL', 'CAPABLE_CAPTAIN')
m('ROYAL_LINE_INFANTRY', 'ROYAL_HALBERDIER ROYAL_LIGHT_INFANTRY')
m('ROYAL_DRAGOON', 'ROYAL_CAVALRY')

# removed units that share a class with one that stays (national variants)
UNIT_VARIANT = {'CHRISTIAN_MISSIONARY_PROT': 'CHRISTIAN_MISSIONARY', 'RUSSIAN_MISSIONARY': 'CHRISTIAN_MISSIONARY',
	'PRIEST': 'CHRISTIAN_MISSIONARY', 'RUSSIAN_PRIEST': 'CHRISTIAN_MISSIONARY', 'EXPLORADOR': 'SCOUT'}
# unit names that differ from their class name
UNIT_OF_CLASS = {'VETERAN': 'VETERAN_INFANTRY', 'HEAVY_ARTILLERY': 'HEAVY_ARTILLERY_VETERAN', 'LIGHT_ARTILLERY': 'LIGHT_ARTILLERY_VETERAN'}
UNIT = dict((UNIT_OF_CLASS.get(o, o), UNIT_OF_CLASS.get(n, n)) for o, n in CLASS.items())
UNIT.update(UNIT_VARIANT)

PROFESSION = {'TOWN_GUARD': 'COLONIAL_MILITIA', 'LINE_INFANTRY': 'COLONIAL_MILITIA', 'HEAVY_CAVALRY': 'DRAGOON',
	'LIGHT_ARTILLERY': 'HEAVY_ARTILLERY', 'ROYAL_HALBERDIER': 'ROYAL_LINE_INFANTRY',
	'ROYAL_LIGHT_INFANTRY': 'ROYAL_LINE_INFANTRY', 'ROYAL_CAVALRY': 'ROYAL_DRAGOON'}

# events that make no sense with the merged units (their trigger would be a normal colonist or no unit at all)
TRIGGERS_OFF = """PRISONER_OF_WAR_AT_MONASTERY PRISONER_OF_WAR_AT_FORT RANGER_BEAR_ATTACK GOVERNOR_LOVER BISHOP_APPOINTMENT
ARCHITECT_BAILIFF ARCHITECT_BAILIFF_FINAL OFFICERS_WIFE OFFICERS_WIFE_ASSIGNMENT OFFICERS_WIFE_UPGRADE
FAILED_TRADER_DAUGHTER FAILED_TRADER_REVENGE FAILED_MISSIONARY_1 DISCOVERY_EVENTS_CHANGE_FAILED_TRADER
DISCOVERY_EVENTS_CHANGE_FAILED_MISSIONARY BUILD_MONASTERY_START SLAVE_HUNTER_OFFERS_SERVICE
SEASONED_TRADER_MEETING SELL_NATIVE_SLAVE""".split()

# achievements that stay although they name a removed unit or profession; the others that do are switched off
ACHIEVES_KEPT = ['ACHIEVE_RELIGIOUS_ZEALOTS', 'ACHIEVE_COLONIAL_CAVALRY', 'ACHIEVE_TWO_SCOUTS']

# number of free units of a father where "same number as before" does not fit: 5 militiamen were weaker than
# veterans; one prepared settler becomes two free colonists (5 + 2)
FATHER_COUNT = {('PAUL_REVERE', 'MILITIA'): 3, ('JUAN_PONCE_DE_LEON', 'EXPERT_SETTLER'): 2}

UNIT_VALUES = {	# unit: [(tag, value, insert after)]
	'UNIT_AFRICAN_SLAVE': [('iPortRoyalCost', 150, 'iEuropeCostIncrease'), ('iPortRoyalCostIncrease', 25, 'iPortRoyalCost')],
	'UNIT_INDENTURED_SERVANT': [('iPortRoyalCost', 300, 'iEuropeCostIncrease'), ('iPortRoyalCostIncrease', 50, 'iPortRoyalCost'),
		('iAfricaCost', 300, 'iPortRoyalCostIncrease'), ('iAfricaCostIncrease', 50, 'iAfricaCost')],
	'UNIT_VETERAN_INFANTRY': [('iPortRoyalCost', 1200, 'iEuropeCostIncrease'), ('iPortRoyalCostIncrease', 300, 'iPortRoyalCost')],
	'UNIT_CHRISTIAN_MISSIONARY': [('iEuropeCost', 2000, None), ('iEuropeCostIncrease', 200, None)],
	'UNIT_TREASURE': [('iBerthSize', 2, None)],	# 3 treasures per galleon (6 holds)
}
# rebels: the class stays (camps and goody huts ask for it), but gives the same unit as the merged one
REBELS = {'REVOLTING_NATIVE_SLAVE': 'REVOLTING_SLAVE', 'REVOLTING_PRISONER_OF_WAR': 'REVOLTING_CRIMINAL'}
SLAVE_YIELDS = {'ORE': 1, 'GOLD': 1, 'SUGAR': 2, 'TOBACCO': 2, 'COTTON': 2}	# both slaves together
PROFESSION_VALUES = {
	'PROFESSION_SETTLER': [('iMovesChange', 1)],
	# the colonies lost the line infantry (10): the king keeps the old ratio of about 1.25
	'PROFESSION_ROYAL_LINE_INFANTRY': [('iCombatChange', 9)],
	'PROFESSION_ROYAL_DRAGOON': [('iCombatChange', 9)],
}

DEFINES = {}
for e in 'EUROPEAN INDIO AFRICAN MESTIZZO MULATTO'.split():	# newborn citizens are always free colonists
	for st in 'FREE INDENTURED ENSLAVED ELITE'.split():
		DEFINES['UNITCLASS_%s_%s' % (e, st)] = 'COLONIST'

# great generals and admirals come from experience only, no lieutenants and captains from single fights
DEFINE_VALUES = {'LIEUTENANT_CHANCE_PER_LAND_COMBAT_IN_PERCENT': 0, 'CAPTAIN_CHANCE_PER_SHIP_COMBAT_IN_PERCENT': 0,
	# offers of special units: at most what the merged unit costs in Europe
	'PRICE_CONTINENTAL_GUARD': 1500, 'PRICE_RANGERS': 1500, 'PRICE_MORTAR': 2200, 'BASE_NOBLE_PRICE': 2000, 'BASE_BISHOP_PRICE': 2000}

EVENT_VALUES = {	# event: [(tag, value)]
	# both offers of the event bring veterans now: the expensive one brings two
	'EVENT_CONFLICT_HIRE_ELITE': [('iNumFreeUnits', 2)],
	# a master carpenter instead of the architect (+200 %), a statesman instead of the governor (+200 %)
	'EVENT_ECCENTRIC_ARCHITECT_1': [('iGold', -1500)],
	'EVENT_GOVERNOR_1': [('iGold', -2000)],
	# veterans instead of militia and rangers
	'EVENT_MAN_FROM_THE_WILDERNESS_3': [('iGold', -800)], 'EVENT_SOLDIERS_SON_IN_FORT_1': [('iGold', -800)],
	'EVENT_TREASURE_PROTECTION_2': [('iGold', -800)], 'EVENT_BRAVE_NATIVE_SLAVE_2': [('iGold', -800)],
}
TRIGGER_VALUES = {'EVENTTRIGGER_ECCENTRIC_ARCHITECT': [('iMinTreasury', 2500)], 'EVENTTRIGGER_GOVERNOR': [('iMinTreasury', 2500)]}

INFANTRY_FATHERS = ['TRAIT_' + t for t in """CHIEF_POWHATAN PAUL_REVERE PEDRO_DE_VALDIVIA FRIEDRICH_WILHELM_VON_STEUBEN
BENJAMIN_LINCOLN BLACKBEARD VELAZQUEZ_DE_CUELLAR OTTO_FRIEDRICH_VON_DER_GROEBEN""".split()]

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
	n = [0]
	def rep(mm):
		b = mm.group(0)
		t = re.search(r'<Type>(\w+)</Type>', b)
		nb = fn(b, t.group(1) if t else '')
		if nb != b:
			n[0] += 1
		return nb
	return re.sub(r'<%s>.*?</%s>' % (tag, tag), rep, s, flags=re.S), n[0]

def new_name(full):
	"UNITCLASS_/UNIT_/PROFESSION_ name -> name that takes over (itself if it stays)"
	for prefix, table in (('UNITCLASS_', CLASS), ('PROFESSION_', PROFESSION), ('UNIT_', UNIT)):
		if full.startswith(prefix):
			return prefix + table.get(full[len(prefix):], full[len(prefix):])
	return full

NAME = r'(?:UNITCLASS|UNIT|PROFESSION)_\w+'

def merge_rows(b, inner, key, count=None):
	"""rows <inner><key>NAME</key>...</inner>: rename; when the new name is listed already the row goes
	(with count: the numbers are added up)"""
	pat = re.compile(r'[ \t]*<%s>\s*<%s>(%s)</%s>.*?</%s>[ \t]*\r?\n' % (inner, key, NAME, key, inner), re.S)
	while True:
		for mm in pat.finditer(b):
			old, new = mm.group(1), new_name(mm.group(1))
			if new == old:
				continue
			row = mm.group(0)
			other = [x for x in pat.finditer(b) if x.group(1) == new]
			if not other:
				b = b[:mm.start()] + row.replace('>%s<' % old, '>%s<' % new, 1) + b[mm.end():]
			else:
				if count:
					num = r'(<%s>)(-?\d+)(</%s>)' % (count, count)
					add = int(re.search(num, row).group(2))
					o = other[0]
					no = re.sub(num, lambda x: x.group(1) + str(int(x.group(2)) + add) + x.group(3), o.group(0), count=1)
					b = b.replace(row, '', 1).replace(o.group(0), no, 1)
				else:
					b = b[:mm.start()] + b[mm.end():]
			break
		else:
			return b

def merge_items(b, outer, item):
	"list <outer><item>NAME</item>...</outer>: rename and drop doubles"
	def rep(mm):
		seen = []
		def one(x):
			n = new_name(x.group(2))
			if n in seen:
				return ''
			seen.append(n)
			return x.group(1) + n + x.group(3)
		if not any(new_name(x) != x for x in re.findall(r'<%s>(%s)<' % (item, NAME), mm.group(0))):
			return mm.group(0)
		return re.sub(r'([ \t]*<%s>)(%s)(</%s>[ \t]*\r?\n)' % (item, NAME, item), one, mm.group(0))
	return re.sub(r'<%s>.*?</%s>' % (outer, outer), rep, b, flags=re.S)

def rename_tags(b, tags):
	return re.sub(r'(<(%s)>)(%s)(</\2>)' % (tags, NAME), lambda x: x.group(1) + new_name(x.group(3)) + x.group(4), b)

def set_value(b, tag, value, after=None):
	if re.search(r'<%s>' % tag, b):
		return re.sub(r'(<%s>)-?\d+(</%s>)' % (tag, tag), r'\g<1>%d\g<2>' % value, b, count=1)
	mm = re.search(r'([ \t]*)<%s>[^<]*</%s>(\r?\n)' % (after, after), b)
	assert mm, (tag, after)
	return b[:mm.end()] + '%s<%s>%d</%s>%s' % (mm.group(1), tag, value, tag, mm.group(2)) + b[mm.end():]

# ---------------------------------------------------------------- civilizations
def civilizations():
	rel = 'Civilizations/CIV4CivilizationInfos.xml'
	s = load(rel)
	nl = nl_of(s)
	def fn(b, t):
		head = re.search(r'<Units>.*?</Units>|<Units/>', b, re.S)
		u = head.group(0)
		if u == '<Units/>':
			u = '<Units>' + nl + '\t\t\t</Units>'
		def rep(x):
			if x.group(2) in CLASS:
				return x.group(1) + x.group(2) + x.group(3) + 'NONE' + x.group(5)
			un = x.group(4)
			return x.group(1) + x.group(2) + x.group(3) + (un if un == 'NONE' else new_name(un)) + x.group(5)
		u = re.sub(r'(<UnitClassType>UNITCLASS_)(\w+)(</UnitClassType>\s*<UnitType>)(\w+)(</UnitType>)', rep, u)
		have = set(re.findall(r'<UnitClassType>UNITCLASS_(\w+)<', u))
		rows = ''.join('\t\t\t\t<Unit>%s\t\t\t\t\t<UnitClassType>UNITCLASS_%s</UnitClassType>%s\t\t\t\t\t<UnitType>NONE</UnitType>%s\t\t\t\t</Unit>%s'
			% (nl, c, nl, nl, nl) for c in sorted(CLASS) if c not in have)
		i = u.rindex('</Units>')
		i = u.rindex('\n', 0, i) + 1
		u = u[:i] + rows + u[i:]
		b = b[:head.start()] + u + b[head.end():]
		# start units; mounted conquistadors and Hessians came without a profession, their successors need one
		def start(x):
			new = CLASS.get(x.group(2), x.group(2))
			prof = x.group(4)
			if prof == 'NONE' and x.group(2) in CLASS:
				prof = {'VETERAN': 'PROFESSION_COLONIAL_MILITIA', 'VETERAN_DRAGOON': 'PROFESSION_DRAGOON'}[new]
				if '<eCivCategory>CIV_CATEGORY_KING</eCivCategory>' in b:
					new, prof = 'ROYAL_LINE_INFANTRY', 'PROFESSION_ROYAL_LINE_INFANTRY'
			elif prof != 'NONE':
				prof = new_name(prof)
			return x.group(1) + new + x.group(3) + prof + x.group(5)
		b = re.sub(r'(<FreeUnitClass>\s*<UnitClassType>UNITCLASS_)(\w+)(</UnitClassType>\s*<FreeUnitProfession>)(\w+)(</FreeUnitProfession>)', start, b)
		return rename_tags(b, 'CapturedCityUnitClass')
	s, n = map_entries(s, 'CivilizationInfo', fn)
	save(rel, s)
	log.append('civilizations: %d changed' % n)

# ---------------------------------------------------------------- founding fathers, traits
def fathers():
	rel = 'GameInfo/CIV4FatherInfos.xml'
	s = load(rel)
	def fn(b, t):
		for (who, old), cnt in FATHER_COUNT.items():
			if t.endswith(who):
				b = re.sub(r'(<UnitClass>UNITCLASS_%s</UnitClass>\s*<iFreeUnits>)\d+' % old, r'\g<1>%d' % cnt, b)
		b = merge_rows(b, 'FreeUnit', 'UnitClass', 'iFreeUnits')
		# the game keeps one number per class: two rows "1 hunter" gave one hunter although the text says two
		pat = re.compile(r'([ \t]*<FreeUnit>\s*<UnitClass>)(\w+)(</UnitClass>\s*<iFreeUnits>)(\d+)(</iFreeUnits>\s*</FreeUnit>[ \t]*\r?\n)')
		rows = pat.findall(b)
		total = {}
		for r in rows:
			total[r[1]] = total.get(r[1], 0) + int(r[3])
		seen = set()
		def one(mm):
			if mm.group(2) in seen:
				return ''
			seen.add(mm.group(2))
			return mm.group(1) + mm.group(2) + mm.group(3) + str(total[mm.group(2)]) + mm.group(5)
		return pat.sub(one, b)
	s, n = map_entries(s, 'FatherInfo', fn)
	save(rel, s)
	log.append('founding fathers: %d changed' % n)

def traits():
	rel = 'Civilizations/CIV4TraitInfos.xml'
	s = load(rel)
	nl = nl_of(s)
	def fn(b, t):
		if t == 'TRAIT_JUAN_PONCE_DE_LEON' and 'UNITCLASS_EXPERT_SETTLER' in b:
			# the bonus of the prepared settler belongs to the profession: otherwise all colonists would be faster
			b = re.sub(r'<UnitMoveChanges>.*?</UnitMoveChanges>', '<UnitMoveChanges/>', b, count=1, flags=re.S)
			b = b.replace('<ProfessionMoveChanges/>', nl.join(['<ProfessionMoveChanges>', '\t\t\t\t<ProfessionMoveChange>',
				'\t\t\t\t\t<ProfessionType>PROFESSION_SETTLER</ProfessionType>', '\t\t\t\t\t<iChange>1</iChange>',
				'\t\t\t\t</ProfessionMoveChange>', '\t\t\t</ProfessionMoveChanges>']), 1)
		if t == 'TRAIT_FRANCISCO_DE_CORONADO' and 'PROFESSION_HEAVY_CAVALRY' in b:
			# unit and profession bonus would add up to +2
			b = re.sub(r'<ProfessionMoveChanges>.*?</ProfessionMoveChanges>', '<ProfessionMoveChanges/>', b, count=1, flags=re.S)
		b = merge_rows(b, 'UnitMoveChange', 'UnitClass')
		b = merge_rows(b, 'UnitStrengthModifier', 'UnitClass')
		if t in INFANTRY_FATHERS:	# eight fathers strengthen the same unit now: 5 % each, at most +40 %
			b = re.sub(r'(<UnitClass>UNITCLASS_VETERAN</UnitClass>\s*<iCombatModifier>)10<', r'\g<1>5<', b)
		b = merge_rows(b, 'ProfessionMoveChange', 'ProfessionType')
		return merge_rows(b, 'ProfessionEquipmentModifier', 'ProfessionType')
	s, n = map_entries(s, 'TraitInfo', fn)
	save(rel, s)
	log.append('traits: %d changed' % n)

# ---------------------------------------------------------------- goodies, promotions, buildings, defines
def small_files():
	rel = 'GameInfo/CIV4GoodyInfo.xml'
	s = load(rel)
	s, n = map_entries(s, 'GoodyInfo', lambda b, t: rename_tags(b, 'UnitClass|TeachUnitClass'))
	save(rel, s)
	rel = 'Units/CIV4PromotionInfos.xml'
	s = load(rel)
	def fp(b, t):
		def part(mm):
			return merge_rows(mm.group(0), mm.group(2), 'UnitClassType')
		return re.sub(r'<(UnitClassAttackMods|UnitClassDefenseMods)>\s*<(\w+)>.*?</\1>', part, b, flags=re.S)
	s, p = map_entries(s, 'PromotionInfo', fp)
	save(rel, s)
	rel = 'Buildings/CIV4BuildingInfos.xml'
	s = load(rel)
	s, w = map_entries(s, 'BuildingInfo', lambda b, t: merge_rows(b, 'AIUnitClassWeight', 'eUnitClass'))
	save(rel, s)
	rel = 'GlobalDefinesAlt.xml'
	s = load(rel)
	d = [0]
	def fd(x):
		new = DEFINES.get(x.group(2))
		new = 'UNITCLASS_' + new if new else new_name(x.group(4))
		if new != x.group(4):
			d[0] += 1
		return x.group(1) + x.group(2) + x.group(3) + new + x.group(5)
	s = re.sub(r'(<DefineName>)(\w+)(</DefineName>\s*<DefineTextVal>)(UNITCLASS_\w+)(</DefineTextVal>)', fd, s)
	for name, v in DEFINE_VALUES.items():
		s = re.sub(r'(<DefineName>%s</DefineName>\s*<iDefineIntVal>)-?\d+' % name, r'\g<1>%d' % v, s)
	save(rel, s)
	log.append('goodies: %d, promotions: %d, building weights: %d, defines: %d changed' % (n, p, w, d[0]))

# ---------------------------------------------------------------- events, achievements
def events():
	rel = 'Events/CIV4EventInfos.xml'
	s = load(rel)
	def fe(b, t):
		b = rename_tags(b, r'UnitClass|iGenericParameter\d')
		for tag, v in EVENT_VALUES.get(t, ()):
			b = set_value(b, tag, v)
		if t == 'EVENT_AFRICA_TRADE_QUEST_INDIGO_DONE_5':	# upstream slip: text and the other quests say soldiers
			b = b.replace('<UnitClass>UNITCLASS_COTTON_PLANTER<', '<UnitClass>UNITCLASS_VETERAN<')
		return merge_rows(b, 'UnitClassPromotion', 'UnitClassType')
	dead = set(re.findall(r'<Type>(EVENT_AFRICA_TRADE_QUEST_\w+_DONE_4)</Type>(?:(?!</EventInfo>).)*?<UnitClass>UNITCLASS_SLAVE_MASTER<', s, re.S))
	s, n = map_entries(s, 'EventInfo', fe)
	save(rel, s)
	rel = 'Events/CIV4EventTriggerInfos.xml'
	s = load(rel)
	off = set('EVENTTRIGGER_' + x for x in TRIGGERS_OFF)
	def ft(b, t):
		b = merge_items(b, 'UnitsRequired', 'UnitClass')
		b = rename_tags(b, 'RequiredUnitClass')
		if t in off:
			b = re.sub(r'(<iWeight>)-?\d+(</iWeight>)', r'\g<1>0\g<2>', b, count=1)
			b = re.sub(r'(<iPercentGamesActive>)-?\d+(</iPercentGamesActive>)', r'\g<1>0\g<2>', b, count=1)
		for tag, v in TRIGGER_VALUES.get(t, ()):
			b = set_value(b, tag, v)
		for e in dead:	# two slave masters: the choice would be the same as the next one
			b = re.sub(r'[ \t]*<Event>%s</Event>[ \t]*\r?\n' % e, '', b)
		return b
	s, k = map_entries(s, 'EventTriggerInfo', ft)
	missing = off - set(re.findall(r'<Type>(\w+)</Type>', s))
	assert not missing, missing
	save(rel, s)
	rel = 'Events/CIV4AchieveInfos.xml'
	s = load(rel)
	def fa(b, t):
		names = re.findall(r'<(?:UnitType|ProfessionType)>(%s)<' % NAME, b)
		if not any(new_name(x) != x for x in names):
			return b
		if t not in ACHIEVES_KEPT:
			return re.sub(r'(<bActive>)\d(</bActive>)', r'\g<1>0\g<2>', b, count=1)
		b = merge_rows(b, 'NumUnit', 'UnitType')
		return merge_rows(b, 'NumProfession', 'ProfessionType')
	s, a = map_entries(s, 'AchieveInfo', fa)
	save(rel, s)
	log.append('events: %d, triggers: %d (%d choices dropped), achievements: %d changed' % (n, k, len(dead), a))

def rebels():
	rel = 'Units/CIV4UnitClassInfos.xml'
	s = load(rel)
	def f(b, t):
		new = REBELS.get(t[len('UNITCLASS_'):])
		return re.sub(r'(<DefaultUnit>)\w+(<)', r'\g<1>UNIT_%s\g<2>' % new, b, count=1) if new else b
	s, n = map_entries(s, 'UnitClassInfo', f)
	save(rel, s)
	log.append('rebel classes: %d changed' % n)

# ---------------------------------------------------------------- units, professions
def units():
	rel = 'Units/CIV4UnitInfos.xml'
	s = load(rel)
	def fn(b, t):
		u = t[len('UNIT_'):]
		b = b.replace('<eCitizenStatus>CITIZEN_STATUS_ELITE</eCitizenStatus>', '<eCitizenStatus>CITIZEN_STATUS_FREE</eCitizenStatus>')
		if u in UNIT:
			for tag in ('iEuropeCost', 'iAfricaCost', 'iPortRoyalCost'):
				b = re.sub(r'(<%s>)-?\d+(</%s>)' % (tag, tag), r'\g<1>-1\g<2>', b)
			for tag, v in (('iImmigrationWeight', 0), ('iTeachLevel', 100), ('iTeacherWeight', 0), ('iAIWeight', 0), ('iNativeLearnTime', -1)):
				b = re.sub(r'(<%s>)-?\d+(</%s>)' % (tag, tag), r'\g<1>%d\g<2>' % v, b, count=1)
			return b
		for tag, v, after in UNIT_VALUES.get(t, ()):
			b = set_value(b, tag, v, after)
		if t == 'UNIT_AFRICAN_SLAVE':
			for y, v in SLAVE_YIELDS.items():
				b = re.sub(r'(<YieldType>YIELD_%s</YieldType>\s*<iChange>)-?\d+' % y, r'\g<1>%d' % v, b, count=1)
		if t == 'UNIT_CHRISTIAN_MISSIONARY':
			nl = nl_of(b)
			b = b.replace('<YieldModifiers/>', nl.join(['<YieldModifiers>', '\t\t\t\t<YieldModifier>', '\t\t\t\t\t<YieldType>YIELD_CROSSES</YieldType>',
				'\t\t\t\t\t<iYieldMod>100</iYieldMod>', '\t\t\t\t</YieldModifier>', '\t\t\t</YieldModifiers>']), 1)
			b = re.sub(r'[ \t]*<YieldChange>\s*<YieldType>YIELD_CROSSES</YieldType>.*?</YieldChange>[ \t]*\r?\n', '', b, count=1, flags=re.S)
		return b
	s, n = map_entries(s, 'UnitInfo', fn)
	save(rel, s)
	rel = 'Units/CIV4ProfessionInfos.xml'
	s = load(rel)
	def fp(b, t):
		b = rename_tags(b, 'ExpertUnit')
		for tag, v in PROFESSION_VALUES.get(t, ()):
			b = set_value(b, tag, v)
		return b
	s, p = map_entries(s, 'ProfessionInfo', fp)
	save(rel, s)
	log.append('units: %d, professions: %d changed' % (n, p))

# ---------------------------------------------------------------- CIV_EFFECT_DEFAULT_ALL
def civeffect():
	rel = 'CivEffects/CIV4CivEffectsInfos.xml'
	s = load(rel)
	nl = nl_of(s)
	mm = re.search(r'<CivEffectInfo>\s*<Type>CIV_EFFECT_DEFAULT_ALL</Type>.*?</CivEffectInfo>', s, re.S)
	b = mm.group(0)
	n = 0
	for outer, inner, key, prefix, names in (('AllowProfessions', 'AllowProfession', 'eProfession', 'PROFESSION_', PROFESSION),
			('AllowUnitClasses', 'AllowUnitClass', 'eUnitClass', 'UNITCLASS_', CLASS)):
		for it in sorted(names):
			if '<%s>%s%s<' % (key, prefix, it) in b:
				continue
			row = '\t\t\t\t<%s>%s\t\t\t\t\t<%s>%s%s</%s>%s\t\t\t\t\t<iAllow>-50</iAllow>%s\t\t\t\t</%s>%s' % (inner, nl, key, prefix, it, key, nl, nl, inner, nl)
			i = b.index('</%s>' % outer)
			i = b.rindex('\n', 0, i) + 1
			b = b[:i] + row + b[i:]
			n += 1
	s = s[:mm.start()] + b + s[mm.end():]
	save(rel, s)
	log.append('CivEffect DEFAULT_ALL: %d locks added' % n)

if __name__ == '__main__':
	civilizations()
	fathers()
	traits()
	small_files()
	events()
	rebels()
	units()
	civeffect()
	for l in log:
		print(l)
