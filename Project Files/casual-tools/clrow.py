# clrow.py CHANGELOG.md VERSION "| Punkt | Datei | Alt | Neu |"
# Appends a row to the table "### Version VERSION" at the end of the changelog (creates the section if missing).
import sys, io
p, version, row = sys.argv[1], sys.argv[2], sys.argv[3]
s = io.open(p, encoding='utf-8', newline='').read()
head = '### Version ' + version
if head not in s:
    s = s.rstrip('\r\n') + '\n\n' + head + '\n\n| Punkt | Datei | Alt | Neu |\n| --- | --- | --- | --- |\n'
s = s.rstrip('\r\n') + '\n' + row + '\n'
io.open(p, 'w', encoding='utf-8', newline='').write(s)
