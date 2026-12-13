import sys, os, xml.etree.ElementTree as ET
root = sys.argv[1]
bad = 0; n = 0
for dp, dn, fn in os.walk(root):
    for f in fn:
        if f.lower().endswith('.xml'):
            n += 1
            p = os.path.join(dp, f)
            try:
                ET.parse(p)
            except Exception as e:
                bad += 1; print('BAD', p, e)
print(n, 'files,', bad, 'bad')
