"""R10: held-out checks are required on every new run. See METHODS_EN.md."""
import argparse
import csv
import json
from pathlib import Path
from sites import Corpus
from controls import controls, report, decide
from sampling import evaluate,summarize

def table(out,name,rows):
    fields=list(dict.fromkeys(k for row in rows for k in row))
    with (out/(name+'.csv')).open('x',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fields,lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def write(out,name,obj):
    with (out/(name+'.json')).open('x',encoding='utf-8') as f:
        json.dump(obj,f,indent=2,sort_keys=True,ensure_ascii=False)
        f.write('\n')

def calibrate(src,scans,out,part):
    data=Corpus(src,scans,part)
    real,arcs=controls(data)
    table(out,part+'_real',real)
    table(out,part+'_arcs',arcs)
    m=report(real,arcs)
    gates=decide(m)
    info={'part':part,'measurements':m,'criteria':gates,'pass':all(gates.values())}
    print(json.dumps(info,indent=1),flush=True)
    write(out,part+'_gate',info)
    return info['pass']

def run(src,scans,out,mode):
    if not __debug__:
        raise RuntimeError("Run without optimization")
    out.mkdir(parents=True,exist_ok=False)
    part='dev' if mode=='dev' else 'check'
    passed=calibrate(src,scans,out,part)
    if not passed:
        print('STOP. No evaluation sites scored.')
        return
    if mode=='check':
        return
    test='dev' if part=='dev' else 'test'
    c=Corpus(src,scans,test)
    rows,trials=evaluate(c)
    table(out,test+'_positions',rows)
    table(out,test+'_placements',trials)
    info=summarize(rows)
    write(out,test+'_summary',info)
    print(json.dumps(info,indent=1))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--map',required=True,type=Path)
    cli.add_argument('--scans',required=True,type=Path)
    cli.add_argument('--out',required=True,type=Path)
    cli.add_argument('mode',choices=('dev','check','test'))
    a=cli.parse_args()
    run(a.map,a.scans,a.out,a.mode)
