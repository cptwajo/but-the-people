# dupcheck.py [TEXT_DIR] [-v]
# Lists text tags that occur more than once in Assets/XML/Text (all files together).
# A copy that differs in English or German is a problem: which one the game shows depends on the load order.
# Copies that are identical are only counted (-v lists them too). Exit code 1 if any copies differ.
import sys, os, re, glob

args = [a for a in sys.argv[1:] if not a.startswith('-')]
verbose = '-v' in sys.argv
text_dir = args[0] if args else os.path.join('Assets', 'XML', 'Text')

def lang(block, l):
	m = re.search(r'<%s>(.*?)</%s>' % (l, l), block, re.S)
	if not m:
		return None
	t = re.search(r'<Text>(.*?)</Text>', m.group(1), re.S)
	return (t.group(1) if t else m.group(1)).strip()

seen = {}
for p in sorted(glob.glob(os.path.join(text_dir, '*.xml'))):
	raw = open(p, 'rb').read()
	try:
		s = raw.decode('utf-8')
	except UnicodeDecodeError:
		s = raw.decode('latin-1')
	for m in re.finditer(r'<TEXT>.*?</TEXT>', s, re.S):
		t = re.search(r'<Tag>(\w+)</Tag>', m.group(0))
		if t:
			line = s.count('\n', 0, m.start()) + 1
			seen.setdefault(t.group(1), []).append((os.path.basename(p), line, lang(m.group(0), 'English'), lang(m.group(0), 'German')))

differ = same = 0
for tag in sorted(seen):
	copies = seen[tag]
	if len(copies) < 2:
		continue
	diff = len(set((e, d) for f, l, e, d in copies)) > 1
	if diff:
		differ += 1
	else:
		same += 1
	if diff or verbose:
		print('%s %s' % ('DIFFER' if diff else 'same  ', tag))
		for f, l, e, d in copies:
			print('    %s:%d  EN %s | DE %s' % (f, l, (e or '-')[:60], (d or '-')[:60]))
print('dupcheck: %d tags, %d duplicated with different text, %d duplicated with the same text' % (len(seen), differ, same))
sys.exit(1 if differ else 0)
