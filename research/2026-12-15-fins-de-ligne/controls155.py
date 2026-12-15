"""Calibration only. Deliberately does not score the observed order."""
from lines155 import read, retained, write, OUT
from orders155 import exhaustive, calibrate

if __name__=="__main__":
    checks = exhaustive()
    write("exhaustive",[checks])
    print(checks)
    rows = []
    for ed,seed in (("ZL",155311),("IT",155411)):
        seq = retained(read(ed),"B")
        rows.extend(dict(edition=ed,seed=seed,**s) for s in calibrate(seq,seed))
    write("calibration",rows)
    print((OUT/"calibration.csv").read_text())
