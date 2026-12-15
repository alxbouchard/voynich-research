"""Recompute the frozen audit in a fresh directory and compare every output."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1]


def main():
    frozen=json.loads((ROOT/'FREEZE.json').read_text())['files']
    with tempfile.TemporaryDirectory(prefix='voynich-phase38-replay-') as tmp:
        target=Path(tmp)
        for rel in [*frozen,'FREEZE.json','src/verify.py']:
            dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(ROOT/rel,dest)
        for script in ['checks.py','study.py','verify.py']:
            print({'running':script},flush=True)
            result=subprocess.run([sys.executable,'-B',str(target/'src'/script)],capture_output=True,text=True)
            assert result.returncode==0,(script,result.stdout[-4000:],result.stderr[-4000:])
        for rel,digest in frozen.items():
            assert hashlib.sha256((target/rel).read_bytes()).hexdigest()==digest,rel
        files=sorted(p for p in target.rglob('*') if p.is_file()
                     and (p.relative_to(target).parts[0] in ['data','results'] or p.name=='RESULTATS.csv'))
        compared=[]
        for p in files:
            rel=str(p.relative_to(target));assert (ROOT/rel).read_bytes()==p.read_bytes(),rel
            compared.append({'path':rel,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
        evidence={'verified':True,'files_byte_identical':len(compared),
                  'scope':'Fresh corpus/lexicon assembly, literal parsing, 199 key evaluations, independent verification and CSV. Archived sources reused; no new generator execution or external linguistic confirmation.',
                  'files':compared}
        (ROOT/'results/replay.json').write_text(json.dumps(evidence,indent=2)+'\n')
        print({'replay_verified':True,'files_byte_identical':len(compared)},flush=True)


if __name__=='__main__':main()
