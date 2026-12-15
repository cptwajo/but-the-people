# names_apply.py [MOD_ROOT]
# Casual 1.0 (plan G9): fixes names that still talk about goods that are gone, or that are wrong German.
# Changes only the text inside <English> / <German> of the listed tags, in whatever file under
# Assets/XML/Text holds them. Repeatable: a second run changes nothing.
import sys, os, re, glob

root = sys.argv[1] if len(sys.argv) > 1 else '.'
text_dir = os.path.join(root, 'Assets', 'XML', 'Text')

# tag: (English or None to keep, German or None to keep)
FIX = {
	'TXT_KEY_PROFESSION_GOLD_MINER': ('Miner (Silver):Miners (Silver)', 'Schürfer (Silber):Schürfer (Silber)'),
	'TXT_KEY_PROFESSION_FESTIVE_CLOTHES_TAILOR': (None, 'Schneider (Festliche Kleidung):Schneider (Festliche Kleidung)'),
	'TXT_KEY_PROFESSION_BAKER_BARLEY': ('Baker:Bakers', 'Bäcker:Bäcker'),
	'TXT_KEY_PROFESSION_LEATHER_PADDER_COATS_DOWNS': ('Upholsterer (Coats):Upholsterers (Coats)', 'Polsterer (Mäntel):Polsterer (Mäntel)'),
	'TXT_KEY_PROFESSION_PADDED_FURNITURE_MAKER_DOWNS': ('Upholsterer (Furniture):Upholsterers (Furniture)', 'Polsterer (Möbel):Polsterer (Möbel)'),
	'TXT_KEY_PROFESSION_FUR_TRADER': (None, 'Kürschner:Kürschner'),
	'TXT_KEY_PROFESSION_RANCHER': ('Horse Breeder:Horse Breeders', 'Pferdezüchter:Pferdezüchter'),
	'TXT_KEY_PROFESSION_COLONIST': (None, 'Kolonist:Kolonisten'),
	'TXT_KEY_UNIT_FUR_TRADER': ('Master Furrier:Master Furriers', 'Kürschnermeister:Kürschnermeister'),
	'TXT_KEY_UNIT_LEATHER_TAYLOR': ('Master Upholsterer:Master Upholsterers', 'Polsterermeister:Polsterermeister'),
	'TXT_KEY_UNIT_SPICE_TRADER': ('Master Silversmith:Master Silversmiths', 'Silberschmiedemeister:Silberschmiedemeister'),
	'TXT_KEY_UNIT_RANCHER': ('Expert Horse Breeder:Expert Horse Breeders', 'Erfahrener Pferdezüchter:Erfahrene Pferdezüchter'),
	'TXT_KEY_UNIT_DOCTOR': (None, 'Angesehener Arzt:Angesehene Ärzte'),
	'TXT_KEY_UNIT_NATIVE': (None, 'Ureinwohner:Ureinwohner'),
	'TXT_KEY_UNIT_CARRIER': (None, 'Conestoga-Wagen:Conestoga-Wagen'),
	'TXT_KEY_UNIT_CARAVEL': (None, 'Karavelle:Karavellen'),
	'TXT_KEY_UNIT_MERCHANTMAN': (None, 'Handelsschiff:Handelsschiffe'),
	'TXT_KEY_BUILDING_TOBACCONIST_HOUSE': ("Tobacconist's House", 'Haus des Tabakhändlers'),
	'TXT_KEY_BUILDING_TOBACCONIST_SHOP': ("Tobacconist's Shop", 'Tabakladen'),
	'TXT_KEY_BUILDING_CIGAR_FACTORY': ('Cigar Factory', 'Zigarrenfabrik'),
	'TXT_KEY_BUILDING_HORSE_MARKET': ('Grand Horse Market', 'Großer Pferdemarkt'),
	'TXT_KEY_BUILDING_MINSTER': (None, 'Kathedrale des Erzbischofs'),
	'TXT_KEY_BUILDING_LEATHER_PADDER_HOUSE': ("Upholsterer's House", 'Haus des Polsterers'),
	'TXT_KEY_BUILDING_LEATHER_PADDER_SHOP': ('Upholstery', 'Polsterei'),
	'TXT_KEY_BUILDING_LEATHER_PADDER_FACTORY': ('Upholstery Works', 'Polstermanufaktur'),
}

def set_lang(block, lang, value):
	m = re.search(r'<%s>(.*?)</%s>' % (lang, lang), block, re.S)
	if not m:
		return block, False
	inner = m.group(1)
	t = re.search(r'<Text>(.*?)</Text>', inner, re.S)
	if t:
		if t.group(1) == value:
			return block, False
		new_inner = inner[:t.start(1)] + value + inner[t.end(1):]
	else:
		if inner == value:
			return block, False
		new_inner = value
	return block[:m.start(1)] + new_inner + block[m.end(1):], True

found, changed = set(), 0
for path in sorted(glob.glob(os.path.join(text_dir, '*.xml'))):
	raw = open(path, 'rb').read()
	s = raw.decode('utf-8')
	out, pos, dirty = [], 0, False
	for m in re.finditer(r'<TEXT>.*?</TEXT>', s, re.S):
		tag = re.search(r'<Tag>(\w+)</Tag>', m.group(0))
		if not tag or tag.group(1) not in FIX:
			continue
		found.add(tag.group(1))
		b = m.group(0)
		en, de = FIX[tag.group(1)]
		for lang, v in (('English', en), ('German', de)):
			if v is not None:
				b, c = set_lang(b, lang, v)
				changed += c
				dirty |= c
		out.append(s[pos:m.start()]); out.append(b); pos = m.end()
	if dirty:
		out.append(s[pos:])
		open(path, 'wb').write(''.join(out).encode('utf-8'))
missing = set(FIX) - found
print('names: %d texts changed, %d tags, missing: %s' % (changed, len(found), ' '.join(sorted(missing)) or '-'))
sys.exit(1 if missing else 0)
