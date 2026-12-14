# economy_check.py [MOD_ROOT] [-v]
# Casual 1.0 economy: lists every place in the XML where a removed good can still enter or
# leave the game (produced, consumed, built with, stored, demanded, traded). Exit code 1 if any.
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
