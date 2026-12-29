"""Second wall depth measurement. Include the full 4-point proxy and two distinct denser grids."""
from pathlib import Path as P
import sys,json
if not __debug__:raise SystemExit('assertions required')
root,tools=[P(x).resolve()for x in sys.argv[1:3]]
pkg=P(__file__).resolve().parent
sys.path[:0]=list(map(str,[root/'analysis-native',pkg/'recipe',pkg,tools,tools/'tools']))
from geo import *
from penn_support import profile,k
report={}
for side in ('before','after'):
    rows=[]
    for l in range(3):
        r=[profile(root/side,l,g)for g in (0,15,40)]
        rows.append(r)
        z=r[-1]['behind_1_7mm_to_96_7mm']
        print(side,l,r[-1]['count'],z['no_physical'][0],z['no_facing'][0],z['coplanar'][0],r[-1]['edges']['interior'],flush=True)
    report[side]=rows
if (pkg/'support.json').is_file():assert j(pkg/'support.json')==report
else:savej(root/'support.json',report)
