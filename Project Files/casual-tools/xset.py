# xset.py FILE ENTRY_TAG TYPE TAG VALUE [TAG VALUE ...]
# Sets <TAG>VALUE</TAG> inside the XML entry <ENTRY_TAG> whose <Type> is TYPE.
# TYPE may be "*" for every entry. Keeps bytes, line endings and indentation;
# fails if the tag is missing (it never inserts). Prints what changed.
import sys, re

def main():
    path, entry, typ = sys.argv[1], sys.argv[2], sys.argv[3]
    pairs = sys.argv[4:]
    if not pairs or len(pairs) % 2:
        sys.exit('need TAG VALUE pairs')
    data = open(path, 'rb').read()
    blocks = list(re.finditer(rb'<' + entry.encode() + rb'>.*?</' + entry.encode() + rb'>', data, re.S))
    out, last, hits = [], 0, 0
    for m in blocks:
        b = m.group(0)
        t = re.search(rb'<Type>(.*?)</Type>', b)
        if not t or (typ != '*' and t.group(1).decode() != typ):
            continue
        for i in range(0, len(pairs), 2):
            tag, val = pairs[i].encode(), pairs[i + 1].encode()
            pat = rb'(<' + tag + rb'>)[^<]*(</' + tag + rb'>)'
            if not re.search(pat, b):
                sys.exit('%s: <%s> missing in %s' % (path, pairs[i], t.group(1).decode()))
            b = re.sub(pat, lambda mm: mm.group(1) + val + mm.group(2), b, count=1)
        out.append(data[last:m.start()]); out.append(b); last = m.end(); hits += 1
    if not hits:
        sys.exit('%s: no %s with Type %s' % (path, entry, typ))
    out.append(data[last:])
    open(path, 'wb').write(b''.join(out))
    print('%s: %d %s set' % (path, hits, entry))

main()
