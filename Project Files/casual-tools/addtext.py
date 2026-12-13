# addtext.py FILE TAG "English" "German"  -> inserts a TEXT block (UTF-8, CRLF, tabs) right after <Civ4GameText ...>
import sys, re
p, tag, en, de = sys.argv[1:5]
b = open(p, 'rb').read()
assert b'<Tag>' + tag.encode() + b'</Tag>' not in b, 'tag exists'
nl = b'\r\n' if b'\r\n' in b else b'\n'
m = re.search(rb'<Civ4GameText[^>]*>\r?\n', b)
blk = ('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t\t<French>%s</French>\n\t\t<German>%s</German>\n\t\t<Italian>%s</Italian>\n\t\t<Spanish>%s</Spanish>\n\t</TEXT>\n' % (tag, en, en, de, en, en)).encode('utf-8').replace(b'\n', nl)
b = b[:m.end()] + blk + b[m.end():]
open(p, 'wb').write(b)
print('added', tag)
