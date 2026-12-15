"""Rebuild generated artifacts in a temporary directory, preserving this delivery."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1]


def main():
    frozen=json.loads((ROOT/'FREEZE.json').read_text())['files']
    with tempfile.TemporaryDirectory(prefix='voynich-phase37-replay-') as tmp:
        target=Path(tmp)
        for rel in [*frozen,'FREEZE.json','src/verify.py']:
            dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(ROOT/rel,dest)
        for script in ['checks.py','generate.py','study.py','verify.py']:
            result=subprocess.run([sys.executable,'-B',str(target/'src'/script)],capture_output=True,text=True)
            assert result.returncode==0,(script,result.stdout,result.stderr)
        files=sorted(p for p in target.rglob('*') if p.is_file()
                     and (p.relative_to(target).parts[0] in ['data','results'] or p.name=='RESULTATS.csv'))
        compared=[]
        for p in files:
            rel=str(p.relative_to(target));assert (ROOT/rel).read_bytes()==p.read_bytes(),rel
            compared.append({'path':rel,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
        evidence={'verified':True,'files_byte_identical':len(compared),
                  'scope':'Fresh generation, both algorithms, known-answer verification, diagnosis and CSV; no historical expertise.',
                  'files':compared}
        (ROOT/'results/replay.json').write_text(json.dumps(evidence,indent=2)+'\n')
        print({'replay_verified':True,'files_byte_identical':len(compared)})


if __name__=='__main__':main()
