# schemacheck.py [XML_DIR ...]
# Checks XML files against their XDR schema (the x-schema:... file named in the root element, in the
# same folder), the way the game does when it loads them: for every element whose ElementType is
# content="eltOnly", the child elements must follow the order of the <element>/<group> list, and every
# entry without minOccurs="0" must be there. A wrong order is well-formed XML, but the game stops with
# "XML Load Error" (0.13: iAfricaCost before iPortRoyalCost in CIV4UnitInfos.xml).
# Files whose schema is not in the mod (base game schemas) are skipped.
# Two rules follow what the game is known to accept (XDR model="open" is the default):
#   - a child that is not named in the content model at all is allowed anywhere (open model; e.g. the
#     nested <NumUnits><NumUnits> of CIV4AchieveInfos.xml loads);
#   - maxOccurs is only enforced where the schema writes it (the base game's CIV4Hints.xml has 114
#     <HintInfo> under an <element type="HintInfo"/> without maxOccurs and loads).
# Order and required elements (no minOccurs="0") are always checked; model="closed" is checked strictly.
# Prints file:line: problem for every violation; exit code 1 if there is any.
# Python 3 (development tool, not loaded by the game).
import sys, os, re, glob
import xml.parsers.expat

def load_schema(path):
	"""name -> list of items; item = ('e', name, min, max) or ('g', [items], min, max); max None = unbounded.
	Only eltOnly element types are listed."""
	models = {}
	closed = {}
	stack = []
	cur = [None]
	def start(tag, attrs):
		tag = tag.split(':')[-1]
		if tag == 'ElementType':
			if attrs.get('content', 'mixed') == 'eltOnly' and attrs.get('order', 'seq') == 'seq':
				items = []
				models[attrs['name']] = items
				closed[attrs['name']] = attrs.get('model', 'open') == 'closed'
				stack.append(items)
			else:
				stack.append(None)
		elif tag == 'group':
			g = []
			parent = stack[-1] if stack else None
			if parent is not None:
				parent.append(('g', g, occ(attrs.get('minOccurs'), 1), occ(attrs.get('maxOccurs'), '*')))
			stack.append(g if parent is not None else None)
		elif tag == 'element':
			parent = stack[-1] if stack else None
			if parent is not None:
				parent.append(('e', attrs['type'], occ(attrs.get('minOccurs'), 1), occ(attrs.get('maxOccurs'), '*')))
	def end(tag):
		tag = tag.split(':')[-1]
		if tag in ('ElementType', 'group'):
			stack.pop()
	p = xml.parsers.expat.ParserCreate()
	p.StartElementHandler = start
	p.EndElementHandler = end
	p.Parse(open(path, 'rb').read(), True)
	return models, closed

def occ(v, default):
	if v is None:
		v = default
	if v == '*':
		return None
	return int(v)

def model_regex(items):
	parts = []
	for kind, x, mn, mx in items:
		inner = '(?:%s,)' % re.escape(x) if kind == 'e' else '(?:%s)' % model_regex(x)
		if mx is None:
			q = '*' if mn == 0 else ('{%d,}' % mn)
		elif mn == mx:
			q = '' if mn == 1 else '{%d}' % mn
		else:
			q = '{%d,%d}' % (mn, mx)
		parts.append(inner + q)
	return ''.join(parts)

def first_names(item):
	kind, x, mn, mx = item
	if kind == 'e':
		return [x]
	names = []
	for it in x:
		names += first_names(it)
		if it[2] > 0:
			break
	return names

def explain(items, children):
	"""greedy walk: the first child that does not fit, or the first required entry that is missing"""
	i = 0
	passed = set()
	for item in items:
		kind, x, mn, mx = item
		n = 0
		while i < len(children) and (mx is None or n < mx):
			if kind == 'e':
				if children[i][0] != x:
					break
				i += 1
			else:
				names = [c[0] for c in children[i:]]
				m = re.match(model_regex(x), ''.join(nm + ',' for nm in names))
				if not m or not m.group(0):
					break
				i += m.group(0).count(',')
			n += 1
		passed.update(model_names([item]))
		if n < mn:
			where = children[i] if i < len(children) else None
			if where is not None and where[0] in passed:
				return where[1], '<%s> out of order (the schema wants it before <%s>)' % (where[0], children[i - 1][0])
			if where is not None:
				return where[1], 'missing <%s> before <%s> (or <%s> out of order)' % ('/'.join(first_names(item)), where[0], where[0])
			return None, 'missing <%s> at the end' % '/'.join(first_names(item))
	if i < len(children):
		names = set()
		for item in items:
			names.update(first_names(item) if item[0] == 'g' else [item[1]])
		c = children[i]
		if c[0] in names:
			return c[1], '<%s> out of order (the schema wants it before <%s>)' % (c[0], children[i - 1][0])
		return c[1], '<%s> is not in the schema here' % c[0]
	return None, 'does not match the schema'

def model_names(items):
	names = set()
	for kind, x, mn, mx in items:
		if kind == 'e':
			names.add(x)
		else:
			names |= model_names(x)
	return names

def check_file(path, schemas):
	data = open(path, 'rb').read()
	m = re.search(rb'x-schema:([\w.]+)', data[:2000])
	if not m:
		return None
	spath = os.path.join(os.path.dirname(path), m.group(1).decode())
	if not os.path.isfile(spath):
		return None
	if spath not in schemas:
		schemas[spath] = load_schema(spath)
	models, closed = schemas[spath]
	problems = []
	stack = []
	p = xml.parsers.expat.ParserCreate()
	def start(tag, attrs):
		line = p.CurrentLineNumber
		if stack:
			stack[-1][2].append((tag, line))
		stack.append((tag, line, []))
	def end(tag):
		name, line, children = stack.pop()
		items = models.get(name)
		if items is None:
			return
		if not closed.get(name):
			names = model_names(items)
			children = [c for c in children if c[0] in names]
		seq = ''.join(c[0] + ',' for c in children)
		if re.fullmatch(model_regex(items), seq):
			return
		where, why = explain(items, children)
		problems.append((where or line, '<%s> (line %d): %s' % (name, line, why)))
	p.StartElementHandler = start
	p.EndElementHandler = end
	try:
		p.Parse(data, True)
	except xml.parsers.expat.ExpatError as e:
		problems.append((e.lineno, 'not well-formed: %s' % e))
	return problems

def main(args):
	dirs = args or [os.path.join('Assets', 'XML')]
	schemas = {}
	files = 0
	bad = 0
	for d in dirs:
		paths = [d] if os.path.isfile(d) else sorted(glob.glob(os.path.join(d, '**', '*.xml'), recursive=True))
		for path in paths:
			if 'Schema' in os.path.basename(path):
				continue
			problems = check_file(path, schemas)
			if problems is None:
				continue
			files += 1
			for line, why in problems:
				print('%s:%d: %s' % (path, line, why))
				bad += 1
	print('schemacheck: %d files checked, %d violations' % (files, bad))
	return 1 if bad else 0

if __name__ == '__main__':
	sys.exit(main(sys.argv[1:]))
