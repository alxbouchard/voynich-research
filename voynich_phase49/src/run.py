"""Run only ciphertext-side optimization; all truth evaluation is separate."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse, hashlib, json, subprocess
from pathlib import Path
from build import ROOT, BUILD, JAVA

def run(out):
    frozen=json.loads((ROOT/'FREEZE.json').read_text())
    for name,digest in frozen['files'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    spec=json.loads((ROOT/'PROTOCOL.json').read_text())
    cases=json.loads((ROOT/'data/CASES.json').read_text())
    out.mkdir(parents=True,exist_ok=True)
    def one(case):
        target=out/(case['id']+'.json')
        assert not target.exists(),'Refuse to overwrite solver output'
        cmd=[str(JAVA/'java'),'-Xmx1g','-cp',str(BUILD/'classes')+':'+str(ROOT/'sources/upstream/src/main/resources'),
             'org.cryptool.ctts.cryptanalysis.AuditHarness','solve',case['language'].upper(),str(case['max_homophones']),
             str(ROOT/'data/controls'/case['id']/'fit.txt'),str(case['solver_seed']),
             str(spec['core']['restarts']),str(spec['core']['rounds_per_restart']),str(target)]
        p=subprocess.run(cmd,capture_output=True,text=True)
        (out/(case['id']+'.log')).write_text(p.stdout+p.stderr)
        if p.returncode: raise RuntimeError(case['id']+': '+p.stderr)
        print(p.stdout.strip(),flush=True)
        return {'id':case['id'],'output_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'exit_code':p.returncode}
    with ThreadPoolExecutor(max_workers=spec['core']['max_parallel_processes']) as pool:
        futures=[pool.submit(one,c) for c in cases]
        results=[f.result() for f in as_completed(futures)]
    (out/'RUN.json').write_text(json.dumps({'truth_supplied':False,'outputs':sorted(results,key=lambda x:x['id'])},indent=2)+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=ROOT/'results/solver')
    run(ap.parse_args().out)
