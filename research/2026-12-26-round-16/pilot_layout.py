"""Document the four pilot rings from the 2,400 pixel overview.
Run from this study directory with the full repository. No pilot ring enters E.
The wraparound coordinate 2401 is the original point, one pixel after the top.
"""
from math import atan2, degrees
from inputs import rows, reg, HERE

PILOT = [
    ('f70v2', 1, 2013, 1725, [75,185,295,406,540,685,827,968,1107,1275,1410,1567,1705,1864,2023,2130,2244,2333,2401]),
    ('f70v2', 2, 2013, 1725, [34,256,515,795,1030,1260,1500,1775,2010,2235]),
    ('f72r2', 2, 5135, 1410, [75,220,392,590,812,1013,1210,1350,1475,1580,1683,1790,1890,2010,2188,2360]),
    ('f72r2', 3, 5135, 1410, [122,360,670,1030,1270,1460,1750,2130,2340])
]

def angle(v):
    h,m = map(int, v.split(':'))
    return h*30 + m/2

def main():
    slots = rows(HERE.parent/'2026-12-15-deux-couronnes/resultats/coverage.csv')
    _, boxes = reg()
    good = seen = 0
    for p, block, cx, cy, w in PILOT:
        seq = [v for v in slots if v['panel']==p and v['block']==str(block)]
        assert len(w) == len(seq)
        def cost(k):
            delta = [abs((w[(i+k)%len(w)]*.15-angle(v['clock'])+180)%360-180)
                     for i,v in enumerate(seq) if v['clock']]
            return round(sum(delta)/len(w), 1)
        offset = min(range(len(w)), key=cost)
        for i,v in enumerate(seq):
            box = boxes.get(v['locus']+'.w1')
            if not box:
                continue
            l,t,u,d = box['ink']
            a = degrees(atan2((l+u)/2-cx, cy-(t+d)/2))%360
            left = w[(i+offset)%len(w)]*.15
            width = (w[(i+offset+1)%len(w)]*.15-left)%360
            loc = ((a-left+180)%360-180)/width
            seen += 1
            good += int(0 <= loc < 1)
            print(v['locus'], round(loc, 3))
    print('Pilot placement', good, '/', seen)
    assert (good, seen) == (24, 25)

if __name__ == '__main__':
    main()
