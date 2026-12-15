"""Conditional fixed CTTS searches on manuscript and generated comparison streams."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import argparse,hashlib,json,subprocess
from pathlib import Path
from build import ROOT,BUILD,JAVA

def main(out):
    for freeze in ['FREEZE.json','MANUSCRIPT_FREEZE.json']:
        for name,digest in json.loads((ROOT/freeze).read_text())['files'].items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    for name,digest in json.loads((ROOT/'results/CLASS_HASHES.json').read_text())['classes'].items():
        assert hashlib.sha256((BUILD/'classes'/name).read_bytes()).hexdigest()==digest,name
    assert json.loads((ROOT/'results/SUMMARY.json').read_text())['gate_passed']
    assert json.loads((ROOT/'results/INDEPENDENT_VERIFICATION.json').read_text())['status']=='PASS'
    spec=json.loads((ROOT/'PROTOCOL.json').read_text());cases=json.loads((ROOT/'data/MANUSCRIPT_CASES.json').read_text())
    out.mkdir(parents=True,exist_ok=True)
    def one(c):
        target=out/(c['id']+'.json');assert not target.exists()
        cmd=[str(JAVA/'java'),'-Xmx1g','-cp',str(BUILD/'classes')+':'+str(ROOT/'sources/upstream/src/main/resources'),
             'org.cryptool.ctts.cryptanalysis.AuditHarness','solve',c['language'].upper(),'3',str(ROOT/c['input_directory']/'fit.txt'),
             str(c['solver_seed']),str(spec['core']['restarts']),str(spec['core']['rounds_per_restart']),str(target)]
        p=subprocess.run(cmd,capture_output=True,text=True);(out/(c['id']+'.log')).write_text(p.stdout+p.stderr)
        if p.returncode:raise RuntimeError(c['id']+p.stderr)
        print(c['id']+' finished',flush=True)
        return {'id':c['id'],'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
    with ThreadPoolExecutor(max_workers=2) as pool:
        fs=[pool.submit(one,c) for c in cases];rows=[f.result() for f in as_completed(fs)]
    (out/'RUN.json').write_text(json.dumps({'outputs':sorted(rows,key=lambda x:x['id'])},indent=2)+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=ROOT/'results/manuscript_solver')
    main(ap.parse_args().out)
