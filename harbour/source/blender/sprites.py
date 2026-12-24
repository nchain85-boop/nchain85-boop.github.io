"""Writes the shop's pixel pictures to js/sprites.js, so the page's basket shows the very things on the shelves. python sprites.py"""
import re, json
s = open('cargo.py').read(); ns = {}; exec(re.search(r'^PX = .*$', s, re.M).group(0), ns)
for n in ('ICE', 'TEA', 'MLK', 'SODA', 'COFF', 'RICE', 'NOOD', 'CRSP', 'CATF'): exec(re.search(rf'^{n} = .*$', s, re.M).group(0), ns)
G = dict(crisps='CRSP', noodles='NOOD', rice='RICE', catfood='CATF', cone='ICE', tea='TEA', milk='MLK', soda='SODA', coffee='COFF')
open('../js/sprites.js', 'w').write('// Written by blender/sprites.py. Change the pictures in cargo.py.\nexport const INK = ' + json.dumps(ns['PX']) + ';\nexport const PIX = ' + json.dumps({k: '/'.join(ns[v]) for k, v in G.items()}) + ';\n')
