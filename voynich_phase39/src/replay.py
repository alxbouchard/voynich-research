from pathlib import Path
import hashlib,json,shutil,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1]


def main():
    frozen=json.loads((ROOT/'FREEZE.json').read_text())['files']
    with tempfile.TemporaryDirectory(prefix='voynich-phase39-replay-') as tmp:
        target=Path(tmp)
        for rel in [*frozen,'FREEZE.json','src/verify.py','src/diagnose.py']:
            out=target/rel;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/rel,out)
        for name in ['checks.py','train.py','study.py','verify.py','diagnose.py']:
            print({'running':name},flush=True)
            r=subprocess.run([sys.executable,'-B',str(target/'src'/name)],capture_output=True,text=True)
            assert r.returncode==0,(name,r.stdout[-3000:],r.stderr[-3000:])
        for rel,h in frozen.items():assert hashlib.sha256((target/rel).read_bytes()).hexdigest()==h,rel
        compared=[]
        for p in sorted((target/'results').rglob('*')):
            if p.is_file():
                rel=str(p.relative_to(target));assert p.read_bytes()==(ROOT/rel).read_bytes(),rel
                compared.append({'path':rel,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
        out={'verified':True,'files_byte_identical':len(compared),'frozen_files_unchanged_after_training':len(frozen),
             'scope':'Relearn model from train records, predict held-out inputs, score, independently verify and diagnose. Same pinned JSON source; no new historical annotation.','files':compared}
        (ROOT/'results/replay.json').write_text(json.dumps(out,indent=2)+'\n');print(out['files_byte_identical'],flush=True)


if __name__=='__main__':main()
