# economy_check.py [MOD_ROOT] [-v]
# Casual 1.0 economy: lists every place in the XML where a removed good can still enter or
# leave the game (produced, consumed, built with, stored, demanded, traded), and every place that
# can still bring back a removed unit, building, profession or pioneer order: events that can
# happen (XML and their Python callbacks), founding fathers, start units, prerequisites.
# Exit code 1 if any.
# The goods that stay are in KEEP; everything else that is cargo is "removed".
import sys, os, re

KEEP = set("""FOOD BEER BAKERY_GOODS LUMBER FURNITURE ORE TOOLS MUSKETS CANNONS HORSES GOLD
SUGAR RUM TOBACCO CIGARS COTTON CLOTH FESTIVE_CLOTHES FUR COATS HOUSEHOLD_GOODS
PADDED_FURNITURE LUXURY_GOODS PADDED_LEATHER_COATS
HAMMERS BELLS CROSSES CULTURE HEALTH EDUCATION HAPPINESS UNHAPPINESS LAW CRIME""".split())

root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
verbose = '-v' in sys.argv
xml = os.path.join(root, 'Assets', 'XML')

def read(p):
    return open(p, 'rb').read().decode('utf-8', 'replace')

ys = read(os.path.join(xml, 'Terrain', 'CIV4YieldInfos.xml'))
ALL = re.findall(r'<Type>YIELD_(\w+)</Type>', ys)
REMOVED = [y for y in ALL if y not in KEEP]

problems = []

def entries(text, tag):
    return re.findall(r'<%s>.*?</%s>' % (tag, tag), text, re.S)

def typ(block):
    m = re.search(r'<Type>(\w+)</Type>', block)
    return m.group(1) if m else '?'

def nonzero_yields(block):
    """removed yields that appear with a value other than 0 (or as a bare list entry)"""
    found = set()
    for y in REMOVED:
        for m in re.finditer(r'YIELD_%s\b' % y, block):
            tail = block[m.end():m.end() + 200]
            v = re.search(r'<i\w*>(-?\d+)</i\w*>', tail)
            # a value of 0 next to the yield is harmless
            if v and int(v.group(1)) == 0 and tail.find('<') == tail.find(v.group(0)) - 0:
                continue
            found.add(y)
    return found

# 1. yield prices: a removed good must not be buyable or sellable anywhere
for b in entries(ys, 'YieldInfo'):
    y = typ(b)[6:]
    if y in KEEP:
        continue
    if re.search(r'<bCargo>1</bCargo>', b):
        for tag in ('iBuyLow', 'iBuyHigh', 'iBuyLowInit', 'iBuyHighInit'):
            for v in re.findall(r'<%s>(-?\d+)</%s>' % (tag, tag), b):
                if int(v) > 0:
                    problems.append(('YieldInfos', y, 'price %s=%s' % (tag, v)))
                    break
        for tag in ('iNativeBuyPrice', 'iNativeSellPrice'):
            for v in re.findall(r'<%s>(-?\d+)</%s>' % (tag, tag), b):
                if int(v) != -1:
                    problems.append(('YieldInfos', y, 'native %s=%s' % (tag, v)))

# 2. every other XML file: references in entries that are still in play
SKIP_DIRS = ('Text',)
CHECKS = [
    # file, entry tag, "is this entry still in play" test
    ('Units/CIV4ProfessionInfos.xml', 'ProfessionInfo', None),
    ('Buildings/CIV4BuildingInfos.xml', 'BuildingInfo', None),
    ('Units/CIV4UnitInfos.xml', 'UnitInfo', None),
    ('Terrain/CIV4TerrainInfos.xml', 'TerrainInfo', None),
    ('Terrain/CIV4FeatureInfos.xml', 'FeatureInfo', None),
    ('Terrain/CIV4BonusInfos.xml', 'BonusInfo', None),
    ('Terrain/CIV4ImprovementInfos.xml', 'ImprovementInfo', None),
    ('Units/CIV4BuildInfos.xml', 'BuildInfo', None),
    ('Events/CIV4EventInfos.xml', 'EventInfo', None),
    ('Civilizations/CIV4TraitInfos.xml', 'TraitInfo', None),
    ('GameInfo/CIV4CivicInfos.xml', 'CivicInfo', None),
    ('GameInfo/CIV4EmphasizeInfo.xml', 'EmphasizeInfo', None),
    ('Events/CIV4AchieveInfos.xml', 'AchieveInfo', None),
    ('Civilizations/CIV4CivilizationInfos.xml', 'CivilizationInfo', None),
]
disabled = set()
dis_file = os.path.join(root, 'Project Files', 'casual-tools', 'economy_disabled.txt')
if os.path.exists(dis_file):
    disabled = set(l.strip() for l in open(dis_file) if l.strip() and not l.startswith('#'))

for rel, tag, _ in CHECKS:
    p = os.path.join(xml, rel)
    if not os.path.exists(p):
        continue
    for b in entries(read(p), tag):
        t = typ(b)
        if t in disabled:
            continue
        ys_found = nonzero_yields(b)
        if ys_found:
            problems.append((rel, t, ','.join(sorted(ys_found))))

# 3. removed units, buildings, professions and pioneer orders (lists in economy_apply.py, read from there)
def apply_lists():
    """the removal lists of economy_apply.py (NAME = \"\"\"...\"\"\".split()), read as text, nothing is run"""
    src = read(os.path.join(root, 'Project Files', 'casual-tools', 'economy_apply.py'))
    return dict((n, v.split()) for n, v in re.findall(r'^(\w+) = """(.*?)"""\.split\(\)', src, re.S | re.M))

L = apply_lists()
unit_xml = read(os.path.join(xml, 'Units', 'CIV4UnitInfos.xml'))
bld_xml = read(os.path.join(xml, 'Buildings', 'CIV4BuildingInfos.xml'))
GONE_UNITCLASSES = set('UNITCLASS_' + c for c in L['REMOVED_EXPERTS'] + L['REMOVED_SHIPS'])
GONE_UNITS = set(t for t, c in re.findall(r'<Type>(UNIT_\w+)</Type>\s*<Class>(UNITCLASS_\w+)</Class>', unit_xml) if c in GONE_UNITCLASSES)
GONE_BUILDINGCLASSES = set('BUILDINGCLASS_' + c for c in L['REMOVED_BUILDING_CLASSES'])
GONE_BUILDINGS = set(t for t, c in re.findall(r'<Type>(BUILDING_\w+)</Type>\s*<BuildingClass>(BUILDINGCLASS_\w+)</BuildingClass>', bld_xml) if c in GONE_BUILDINGCLASSES)
GONE_PROFESSIONS = set('PROFESSION_' + p for p in L['REMOVED_PROFESSIONS'])
GONE_BUILDS = set('BUILD_' + b for b in L['REMOVED_BUILDS'])
GONE_YIELDS = set('YIELD_' + y for y in REMOVED)
GONE_THINGS = GONE_UNITCLASSES | GONE_UNITS | GONE_BUILDINGCLASSES | GONE_BUILDINGS | GONE_PROFESSIONS | GONE_BUILDS
GONE_RE = re.compile(r'\b(?:UNITCLASS|UNIT|BUILDINGCLASS|BUILDING|PROFESSION|BUILD|YIELD)_[A-Z0-9_]+\b')

def gone_in(text, names):
    return sorted(set(n for n in GONE_RE.findall(text) if n in names))

# 3a. events: which triggers can fire, which events can happen
trig_xml = read(os.path.join(xml, 'Events', 'CIV4EventTriggerInfos.xml'))
ev_xml = read(os.path.join(xml, 'Events', 'CIV4EventInfos.xml'))
ev_blocks = dict((typ(b), b) for b in entries(ev_xml, 'EventInfo'))
live_triggers = []
live_events = set()
def needs_gone(b, outer, inner, count_tag, gone):
    """trigger needs units or buildings of which every listed class is removed: it can never fire"""
    m = re.search(r'<%s>(.*?)</%s>' % (outer, outer), b, re.S)
    n = re.search(r'<%s>(-?\d+)</%s>' % (count_tag, count_tag), b)
    listed = re.findall(r'<%s>(\w+)</%s>' % (inner, inner), m.group(1)) if m else []
    return bool(listed) and (n is None or int(n.group(1)) > 0) and all(c in gone for c in listed)

def without_requirements(b):
    """references in the requirement lists only limit a trigger, they never bring anything back"""
    return re.sub(r'<(UnitsRequired|BuildingsRequired)>.*?</\1>', '', b, flags=re.S)

for b in entries(trig_xml, 'EventTriggerInfo'):
    w = re.search(r'<iWeight>(-?\d+)</iWeight>', b)
    a = re.search(r'<iPercentGamesActive>(-?\d+)</iPercentGamesActive>', b)
    if (w and int(w.group(1)) == 0) or (a and int(a.group(1)) == 0):
        continue
    if needs_gone(b, 'UnitsRequired', 'UnitClass', 'iNumUnits', GONE_UNITCLASSES) \
            or needs_gone(b, 'BuildingsRequired', 'BuildingClass', 'iNumBuildings', GONE_BUILDINGCLASSES):
        continue
    live_triggers.append(b)
    m = re.search(r'<Events>(.*?)</Events>', b, re.S)
    if m:
        live_events.update(re.findall(r'<Event>(\w+)</Event>', m.group(1)))
todo = list(live_events)
while todo:    # follow-up events of events that can happen
    b = ev_blocks.get(todo.pop(), '')
    for tag in ('AdditionalEvents', 'EventTimes'):
        m = re.search(r'<%s>(.*?)</%s>' % (tag, tag), b, re.S)
        for e in (re.findall(r'<Event>(\w+)</Event>', m.group(1)) if m else []):
            if e not in live_events:
                live_events.add(e)
                todo.append(e)

for b in live_triggers:
    t = typ(b)
    if t in disabled:
        continue
    found = gone_in(without_requirements(b), GONE_THINGS)
    if found:
        problems.append(('Events/CIV4EventTriggerInfos.xml', t, ','.join(found)))
for e in sorted(live_events):
    b = ev_blocks.get(e, '')
    if e in disabled or not b:
        continue
    found = gone_in(b, GONE_THINGS)
    if found:
        problems.append(('Events/CIV4EventInfos.xml', e, ','.join(found)))

# 3b. founding fathers, start units of the colonial nations, prerequisites of units and buildings that stay
for b in entries(read(os.path.join(xml, 'GameInfo', 'CIV4FatherInfos.xml')), 'FatherInfo'):
    found = gone_in(b, GONE_THINGS)
    if found:
        problems.append(('GameInfo/CIV4FatherInfos.xml', typ(b), ','.join(found)))
for b in entries(read(os.path.join(xml, 'Civilizations', 'CIV4CivilizationInfos.xml')), 'CivilizationInfo'):
    if '<eCivCategory>CIV_CATEGORY_COLONIAL</eCivCategory>' not in b:
        continue    # kings keep their warships, natives have their own units
    m = re.search(r'<FreeUnitClasses>(.*?)</FreeUnitClasses>', b, re.S)
    found = gone_in(m.group(1), GONE_THINGS) if m else []
    if found:
        problems.append(('Civilizations/CIV4CivilizationInfos.xml', typ(b), 'start units ' + ','.join(found)))
for b in entries(unit_xml, 'UnitInfo'):
    if typ(b) in GONE_UNITS:
        continue
    pre = ' '.join(re.findall(r'<(?:PrereqBuilding|BuildingClassType|PrereqProfession)>(\w+)</', b))
    found = gone_in(pre, GONE_BUILDINGCLASSES | GONE_BUILDINGS | GONE_PROFESSIONS)
    if found:
        problems.append(('Units/CIV4UnitInfos.xml', typ(b), 'needs ' + ','.join(found)))
for b in entries(bld_xml, 'BuildingInfo'):
    if typ(b) in GONE_BUILDINGS:
        continue
    m = re.search(r'<BuildingClassNeededs>(.*?)</BuildingClassNeededs>', b, re.S)
    pre = (m.group(1) if m else '') + ' '.join(re.findall(r'<(?:PrereqBuilding|PrereqBuildingClass|VictoryPrereq)>(\w+)</', b))
    found = gone_in(pre, GONE_BUILDINGCLASSES | GONE_BUILDINGS)
    if found:
        problems.append(('Buildings/CIV4BuildingInfos.xml', typ(b), 'needs ' + ','.join(found)))

# 3c. Python callbacks of events that can happen: literal names of removed things
# A name that stays on purpose is listed here with the event parameter that makes it harmless (checked below).
# test '0': the parameter must be 0 (nothing of the removed thing is given or taken);
# test '<0': the event takes that much of a removed good and its trigger asks for twice (or once) the amount
# in stock first - a removed good is never in stock, so the event cannot happen; None: name only looked at.
PY_ALLOWED = {
    # sailcloth gift of the second colony: iGenericParameter1, set to 0 by economy_apply.py
    ('applySecondCity1', 'YIELD_SAILCLOTH'): ('EVENT_SECONDCOLONY_1', 1, '0'),
    ('getHelpSecondCity1', 'YIELD_SAILCLOTH'): ('EVENT_SECONDCOLONY_1', 1, '0'),
    # cattle and sheep, cattle thief, coca, wine theft: need a stock of the removed good
    ('canTriggerCattleAndSheep', 'YIELD_CATTLE'): ('EVENT_CATTLE_AND_SHEEP_1', 1, '<0'),
    ('canTriggerCattleAndSheep', 'YIELD_SHEEP'): ('EVENT_CATTLE_AND_SHEEP_2', 1, '<0'),
    ('applyCattleAndSheep1', 'YIELD_CATTLE'): ('EVENT_CATTLE_AND_SHEEP_1', 1, '<0'),
    ('applyCattleAndSheep1', 'YIELD_HIDES'): ('EVENT_CATTLE_AND_SHEEP_1', 1, '<0'),
    ('getHelpCattleAndSheep1', 'YIELD_CATTLE'): ('EVENT_CATTLE_AND_SHEEP_1', 1, '<0'),
    ('getHelpCattleAndSheep1', 'YIELD_HIDES'): ('EVENT_CATTLE_AND_SHEEP_1', 1, '<0'),
    ('applyCattleAndSheep2', 'YIELD_SHEEP'): ('EVENT_CATTLE_AND_SHEEP_2', 1, '<0'),
    ('applyCattleAndSheep2', 'YIELD_WOOL'): ('EVENT_CATTLE_AND_SHEEP_2', 1, '<0'),
    ('getHelpCattleAndSheep2', 'YIELD_SHEEP'): ('EVENT_CATTLE_AND_SHEEP_2', 1, '<0'),
    ('getHelpCattleAndSheep2', 'YIELD_WOOL'): ('EVENT_CATTLE_AND_SHEEP_2', 1, '<0'),
    ('canTriggerCattlethief', 'YIELD_CATTLE'): ('EVENT_CATTLETHIEF_1', 1, '<0'),
    ('applyCattlethief_1', 'YIELD_CATTLE'): ('EVENT_CATTLETHIEF_2', 1, '<0'),
    ('getHelpCattlethief_1', 'YIELD_CATTLE'): ('EVENT_CATTLETHIEF_2', 1, '<0'),
    ('canTriggerCocaEvent', 'YIELD_COCA_LEAVES'): ('EVENT_COCA_TRADE_1', 1, '<0'),
    ('applyCocaEvent1', 'YIELD_COCA_LEAVES'): ('EVENT_COCA_PROBLEM_1', 1, '<0'),
    ('getHelpCocaEvent1', 'YIELD_COCA_LEAVES'): ('EVENT_COCA_PROBLEM_1', 1, '<0'),
    ('canTriggerWineTheft', 'YIELD_WINE'): ('EVENT_WINE_THEFT_1', 1, '<0'),
    ('applyWineTheft1', 'YIELD_WINE'): ('EVENT_WINE_THEFT_1', 1, '<0'),
    ('getHelpWineTheft1', 'YIELD_WINE'): ('EVENT_WINE_THEFT_1', 1, '<0'),
}
# anti-pirate quest: only counts lost merchant ships and looks for own warships of these types
for u in ('UNIT_FLUYT', 'UNIT_WHALING_BOAT', 'UNIT_CARRACK', 'UNIT_WEST_INDIAMAN', 'UNIT_BRIGANTINE', 'UNIT_SHIP_OF_THE_LINE', 'UNIT_COLONIAL_MAN_O_WAR'):
    PY_ALLOWED[('canTriggerAntiPirate', u)] = None
py_path = os.path.join(root, 'Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py')
py = read(py_path).replace('\r\n', '\n')
py_funcs = {}
for m in re.finditer(r'^def (\w+)\(.*?(?=^def |\Z)', py, re.S | re.M):
    py_funcs[m.group(1)] = m.group(0)
callbacks = {}    # function -> event or trigger that uses it
for b in live_triggers:
    for f in re.findall(r'<Python\w+>(\w+)</Python\w+>', b):
        callbacks.setdefault(f, typ(b))
for e in live_events:
    for f in re.findall(r'<Python\w+>(\w+)</Python\w+>', ev_blocks.get(e, '')):
        callbacks.setdefault(f, e)
for f in sorted(callbacks):
    body = py_funcs.get(f, '')
    for n in gone_in(body, GONE_THINGS | GONE_YIELDS):
        if (f, n) in PY_ALLOWED:
            allow = PY_ALLOWED[(f, n)]
            if allow is None:
                continue
            eb = ev_blocks.get(allow[0], '')
            v = re.search(r'<iGenericParameter%d>(-?\d+)</' % allow[1], eb)
            if v and ((allow[2] == '0' and int(v.group(1)) == 0) or (allow[2] == '<0' and int(v.group(1)) < 0)):
                continue
        problems.append(('Python/CvRandomEventInterface.py', '%s (%s)' % (f, callbacks[f]), n))

# 4. price gaps (ENTWURF-1.0.md 5.2): every processing step pays at least 50 % on its inputs.
# Value = middle of the start price range (iBuyLowInit/iBuyHighInit) at each trade location; one unit
# of every consumed good makes one unit of the product. Products without a price (hammers) are skipped.
MIN_MARGIN_PERCENT = 50
CIVEFFECT_FORBIDDEN = set(re.findall(r'<eProfession>(PROFESSION_\w+)</eProfession>\s*<iAllow>-\d+</iAllow>',
    read(os.path.join(xml, 'CivEffects', 'CIV4CivEffectsInfos.xml'))))

def mid_prices():
    out = {}
    for b in entries(ys, 'YieldInfo'):
        y = typ(b)[6:]
        for loc, p in re.findall(r'<PriceTable>\s*<location>TRADE_LOCATION_(\w+)</location>(.*?)</PriceTable>', b, re.S):
            lo = int(re.search(r'<iBuyLowInit>(-?\d+)<', p).group(1))
            hi = int(re.search(r'<iBuyHighInit>(-?\d+)<', p).group(1))
            if lo > 0 or hi > 0:
                out.setdefault(loc, {})[y] = (lo + hi) / 2.0
    return out

PRICES = mid_prices()
chains = []
for b in entries(read(os.path.join(xml, 'Units', 'CIV4ProfessionInfos.xml')), 'ProfessionInfo'):
    t = typ(b)
    if t in disabled or t in CIVEFFECT_FORBIDDEN:
        continue
    m_in = re.search(r'<YieldsConsumed>(.*?)</YieldsConsumed>', b, re.S)
    m_out = re.search(r'<YieldsProduced>(.*?)</YieldsProduced>', b, re.S)
    ins = re.findall(r'YIELD_(\w+)', m_in.group(1)) if m_in else []
    outs = re.findall(r'YIELD_(\w+)', m_out.group(1)) if m_out else []
    if ins and outs:
        chains.append((t, ins, outs[0]))
for loc in sorted(PRICES):
    pr = PRICES[loc]
    for t, ins, out in chains:
        if out not in pr or any(y not in pr for y in ins):
            continue
        cost = sum(pr[y] for y in ins)
        margin = int(round((pr[out] / cost - 1) * 100))
        if verbose:
            print('    margin %-11s %-40s %s -> %s: %.1f -> %.1f = %+d %%' % (loc, t, '+'.join(ins), out, cost, pr[out], margin))
        if margin < MIN_MARGIN_PERCENT:
            problems.append(('Terrain/CIV4YieldInfos.xml', '%s %s' % (t, loc), 'price gap %+d %% < %d %% (%s %.1f -> %s %.1f)'
                % (margin, MIN_MARGIN_PERCENT, '+'.join(ins), cost, out, pr[out])))

# 5. workplaces nobody can fill: a building that stays and has worker slots needs a profession that is still allowed
# for its special building type (economy_apply.py NO_WORKER_BUILDINGS)
LOCKED_BUILDINGCLASSES = set('BUILDINGCLASS_' + c for c in L.get('SLIM_BUILDING_CLASSES', []))
prof_xml = read(os.path.join(xml, 'Units', 'CIV4ProfessionInfos.xml'))
WORKPLACES = set()
for b in entries(prof_xml, 'ProfessionInfo'):
    t = typ(b)
    m = re.search(r'<SpecialBuilding>(\w+)</SpecialBuilding>', b)
    if m and t not in CIVEFFECT_FORBIDDEN and t not in disabled:
        WORKPLACES.add(m.group(1))
for b in entries(bld_xml, 'BuildingInfo'):
    t = typ(b)
    c = re.search(r'<BuildingClass>(\w+)</BuildingClass>', b)
    if t in GONE_BUILDINGS or (c and c.group(1) in LOCKED_BUILDINGCLASSES):
        continue
    w = re.search(r'<iMaxWorkers>(-?\d+)</iMaxWorkers>', b)
    sb = re.search(r'<SpecialBuildingType>(\w+)</SpecialBuildingType>', b)
    if w and int(w.group(1)) > 0 and sb and sb.group(1) not in WORKPLACES:
        problems.append(('Buildings/CIV4BuildingInfos.xml', t, '%s worker slots, no allowed profession for %s' % (w.group(1), sb.group(1))))

# 6. cargo units of goods that stay carry the name of their good (tooltips of ships and wagons)
YIELD_DESC = {}
for b in entries(ys, 'YieldInfo'):
    y = typ(b)[6:]
    if y in KEEP and '<bCargo>1</bCargo>' in b:
        YIELD_DESC['UNIT_' + y] = re.search(r'<Description>(\w+)</Description>', b).group(1)
for b in entries(unit_xml, 'UnitInfo'):
    t = typ(b)
    if t in YIELD_DESC:
        d = re.search(r'<Description>(\w+)</Description>', b).group(1)
        if d != YIELD_DESC[t]:
            problems.append(('Units/CIV4UnitInfos.xml', t, 'Description %s, its good uses %s' % (d, YIELD_DESC[t])))

# 7. founding father bonuses on locked 4th/5th steps or locked land transports do nothing
LOCKED_UNITCLASSES = set('UNITCLASS_' + c for c in L.get('SLIM_UNIT_CLASSES', []))
father_traits = set(re.findall(r'<Trait>(\w+)</Trait>', read(os.path.join(xml, 'GameInfo', 'CIV4FatherInfos.xml'))))
for b in entries(read(os.path.join(xml, 'Civilizations', 'CIV4TraitInfos.xml')), 'TraitInfo'):
    if typ(b) not in father_traits:
        continue
    found = sorted(set(n for n in re.findall(r'\b(?:BUILDINGCLASS|UNITCLASS)_\w+\b', b) if n in LOCKED_BUILDINGCLASSES | LOCKED_UNITCLASSES))
    if found:
        problems.append(('Civilizations/CIV4TraitInfos.xml', typ(b), 'bonus on locked ' + ','.join(found)))

# 8. unit-class bonuses of any trait (fathers, nations, leaders) on removed or locked units, or on names that are no unit class
for b in entries(read(os.path.join(xml, 'Civilizations', 'CIV4TraitInfos.xml')), 'TraitInfo'):
    classes = re.findall(r'<(?:UnitMoveChange|UnitStrengthModifier)>\s*<UnitClass>(\w+)</UnitClass>', b)
    found = sorted(set(c for c in classes if c in GONE_UNITCLASSES or c in LOCKED_UNITCLASSES or not c.startswith('UNITCLASS_')))
    if found:
        problems.append(('Civilizations/CIV4TraitInfos.xml', typ(b), 'unit bonus on removed ' + ','.join(found)))

by_file = {}
for f, t, what in problems:
    by_file.setdefault(f, []).append((t, what))
for f in sorted(by_file):
    print('%-45s %4d entries' % (f, len(by_file[f])))
    if verbose:
        for t, what in by_file[f]:
            print('    %-40s %s' % (t, what))
print('kept goods %d, removed goods %d, open problems %d' % (len([y for y in ALL if y in KEEP]), len(REMOVED), len(problems)))
sys.exit(1 if problems else 0)
