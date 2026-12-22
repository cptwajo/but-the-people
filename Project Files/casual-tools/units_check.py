# units_check.py [MOD_ROOT]
# Casual 0.40: proves that nothing can bring back a unit or profession that units_apply.py merged:
# civilizations, start units, prices, immigration, fathers, traits, goodies, events, achievements, defines,
# promotions, DLL and Python code, pedia lists and links in the texts. Exit code 1 if anything is found.
import sys, os, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import units_apply as ua

ROOT, XML = ua.ROOT, ua.XML
OLD = set('UNITCLASS_' + c for c in ua.CLASS) | set('UNIT_' + u for u in ua.UNIT) | set('PROFESSION_' + p for p in ua.PROFESSION)
problems = []

def read(p):
	return open(p, 'rb').read().decode('utf-8', 'replace').replace('\r\n', '\n')

def bad(where, what):
	problems.append('%s: %s' % (where, what))

def entries(rel, tag):
	for b in re.findall(r'<%s>.*?</%s>' % (tag, tag), read(os.path.join(XML, rel)), re.S):
		m = re.search(r'<Type>(\w+)</Type>', b)
		yield (m.group(1) if m else ''), b

# 1. no element outside the definitions, locks and art tables names a removed type
DEFINING = ('CIV4UnitArtStyleTypeInfos.xml', 'CIV4UnitClassInfos.xml', 'CIV4CivEffectsInfos.xml')
for f in glob.glob(os.path.join(XML, '**', '*.xml'), recursive=True):
	name = os.path.basename(f)
	if name in DEFINING or os.sep + 'Text' + os.sep in f:
		continue
	s = re.sub(r'<!--.*?-->', '', read(f), flags=re.S)
	if name == 'CIV4UnitInfos.xml':
		# removed units may say what they like; units that stay may still list removed professions
		s = re.sub(r'<UnitInfo>.*?</UnitInfo>', lambda m: '' if re.search(r'<Type>UNIT_(\w+)<', m.group(0)).group(1) in ua.UNIT
			else re.sub(r'<ProfessionMeshGroups>.*?</ProfessionMeshGroups>|<ProfessionsNotAllowed>.*?</ProfessionsNotAllowed>', '', m.group(0), flags=re.S), s, flags=re.S)
	if name == 'CIV4ProfessionInfos.xml':
		s = re.sub(r'<Type>\w+</Type>', '', s)
	if name == 'CIV4CivilizationInfos.xml':
		s = re.sub(r'<Units>.*?</Units>|<Professions>.*?</Professions>', '', s, flags=re.S)
	if name == 'CIV4AchieveInfos.xml':
		s = re.sub(r'<AchieveInfo>.*?</AchieveInfo>', lambda m: '' if '<bActive>0<' in m.group(0) else m.group(0), s, flags=re.S)
	for m in re.finditer(r'<(\w+)>(%s)</' % ua.NAME, s):
		if m.group(2) in OLD and m.group(1) != 'DefineName':
			bad(name, '<%s>%s' % (m.group(1), m.group(2)))

# 2. every civilization: removed classes give no unit, start units exist
defaults = dict((t, re.search(r'<DefaultUnit>(\w+)<', b).group(1)) for t, b in entries('Units/CIV4UnitClassInfos.xml', 'UnitClassInfo'))
for t, b in entries('Civilizations/CIV4CivilizationInfos.xml', 'CivilizationInfo'):
	units = dict(re.findall(r'<UnitClassType>(\w+)</UnitClassType>\s*<UnitType>(\w+)<', b))
	for c in ua.CLASS:
		if units.get('UNITCLASS_' + c) != 'NONE':
			bad(t, 'class %s still gives %s' % (c, units.get('UNITCLASS_' + c)))
	for c, u in units.items():
		if u in OLD:
			bad(t, '%s gives %s' % (c, u))
	for c, p in re.findall(r'<UnitClassType>(\w+)</UnitClassType>\s*<FreeUnitProfession>(\w+)<', b):
		if units.get(c, defaults.get(c, 'NONE')) == 'NONE':
			bad(t, 'start unit %s does not exist' % c)
		if p in OLD:	# natives start with PROFESSION_COLONIST although it is locked for them: upstream, harmless
			bad(t, 'start profession %s is gone' % p)

# 3. removed units cannot be bought, immigrate or be taught
for t, b in entries('Units/CIV4UnitInfos.xml', 'UnitInfo'):
	if t in OLD:
		for tag in ('iEuropeCost', 'iAfricaCost', 'iPortRoyalCost', 'iImmigrationWeight', 'iNativeLearnTime'):
			for v in re.findall(r'<%s>(-?\d+)<' % tag, b):
				if int(v) not in (0, -1) or (tag.endswith('Cost') and v != '-1'):
					bad(t, '%s = %s' % (tag, v))
	if 'CITIZEN_STATUS_ELITE' in b:
		bad(t, 'status elite')
eff = dict(entries('CivEffects/CIV4CivEffectsInfos.xml', 'CivEffectInfo'))['CIV_EFFECT_DEFAULT_ALL']
for n in ['UNITCLASS_' + c for c in ua.CLASS] + ['PROFESSION_' + p for p in ua.PROFESSION]:
	if '>%s<' % n not in eff:
		bad('CIV_EFFECT_DEFAULT_ALL', 'no lock for ' + n)

# 4. no doubles where the game reads one value per class
for rel, tag, rows in (('GameInfo/CIV4FatherInfos.xml', 'FatherInfo', ('FreeUnit',)),
		('Civilizations/CIV4TraitInfos.xml', 'TraitInfo', ('UnitMoveChange', 'UnitStrengthModifier', 'ProfessionMoveChange', 'ProfessionEquipmentModifier'))):
	for t, b in entries(rel, tag):
		for row in rows:
			names = re.findall(r'<%s>\s*<\w+>(\w+)<' % row, b)
			for n in set(names):
				if names.count(n) > 1:
					bad(t, '%s listed %d times in %s' % (n, names.count(n), row))
trig = dict(entries('Events/CIV4EventTriggerInfos.xml', 'EventTriggerInfo'))
for t in ua.TRIGGERS_OFF:
	b = trig['EVENTTRIGGER_' + t]
	if '<iWeight>0<' not in b or '<iPercentGamesActive>0<' not in b:
		bad(t, 'trigger still active')

# 5. code: DLL, Python (the enum list and the loader of the defines may name them)
CODE_OK = ('HardcodedEnumSetup.h', 'CvXMLLoadUtilitySet.cpp')
NAMED_OK = ('CvCityAI.cpp', 'CvEuropeScreen.py')	# LIGHT_ARTILLERY: looks for units that no longer appear, both guarded
GUARDED = ('UNITCLASS_BRAVE_LIEUTENANT', 'UNITCLASS_CAPABLE_CAPTAIN')	# chance 0 and NO_UNIT checks
for f in glob.glob(os.path.join(ROOT, 'Project Files', 'DLLSources', '*.*')) + glob.glob(os.path.join(ROOT, 'Assets', 'Python', '**', '*.py'), recursive=True):
	name = os.path.basename(f)
	if not name.endswith(('.cpp', '.h', '.py')) or name in CODE_OK:
		continue
	s = read(f)
	if name == 'CvPediaScreen.py':
		for n in OLD:
			if n.startswith('UNIT_') and n[5:] not in ua.UNIT_VARIANT:
				continue
			if not re.search(r'\b%s\b' % n, s):
				bad(name, n + ' not hidden')
		continue
	for i, line in enumerate(s.split('\n')):
		for m in re.finditer(r'(GLOBAL_DEFINE_|getDefineINT\(")?(%s)\b' % ua.NAME, line.split('//')[0]):
			if m.group(1) or m.group(2) not in OLD or m.group(2) in GUARDED:
				continue
			if name in NAMED_OK and 'LIGHT_ARTILLERY' in m.group(2):
				continue
			bad('%s:%d' % (name, i + 1), m.group(2))

# 6. pedia links in the texts that lead to a removed entry (texts of the removed entries themselves do not count)
own = set('TXT_KEY_' + n for n in OLD)
for f in glob.glob(os.path.join(XML, 'Text', '*.xml')):
	for b in re.findall(r'<TEXT>.*?</TEXT>', read(f), re.S):
		tag = re.search(r'<Tag>(\w+)<', b)
		if tag and any(tag.group(1) == o or tag.group(1).startswith(o + '_') for o in own):
			continue
		for lang in ('English', 'German'):
			for x in re.findall(r'<%s>(.*?)</%s>' % (lang, lang), b, re.S):
				for n in re.findall(r'\[LINK=(\w+)\]', x):
					if n in OLD:
						bad(os.path.basename(f), '%s (%s) links %s' % (tag.group(1) if tag else '?', lang, n))

for p in problems[:200]:
	print(p)
print('units_check: %d removed types, %d open problems' % (len(OLD), len(problems)))
sys.exit(1 if problems else 0)
