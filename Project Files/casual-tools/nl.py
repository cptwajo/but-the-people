# usage: nl.py NIGHTLOG.md [--dec "a|b|c|d"]... [--log "a|b|c|d"]...  (time auto-inserted as first cell)
import sys, datetime
path = sys.argv[1]; args = sys.argv[2:]
now = datetime.datetime.now().strftime('%H:%M')
txt = open(path, encoding='utf-8').read().replace('\r\n', '\n')
decs = [args[i+1] for i in range(len(args)) if args[i] == '--dec']
logs = [args[i+1] for i in range(len(args)) if args[i] == '--log']
def row(s): return '| ' + now + ' | ' + ' | '.join(c.strip() for c in s.split('|')) + ' |\n'
if decs:
    i = txt.index('\n## Verlauf')
    txt = txt[:i].rstrip('\n') + '\n' + ''.join(row(d) for d in decs) + txt[i:]
if logs:
    txt = txt.rstrip('\n') + '\n' + ''.join(row(l) for l in logs)
open(path, 'w', encoding='utf-8', newline='\n').write(txt)
