"""Recompute phase42 in a fresh directory and compare output bytes."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
OUTPUTS=['ROWS.json','COUNT_OPTIONS.json','ANALYSIS.json','CANDIDATES.json','SUMMARY.json','controls.json','verification.json']

def main():
    inputs=list(json.loads((ROOT/'FREEZE.json').read_text())['files'])+['FREEZE.json','src/verify.py']
    with tempfile.TemporaryDirectory(prefix='voynich42-replay-') as tmp:
        dest=Path(tmp)
        for name in inputs:
            target=dest/name;target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,target)
        (dest/'results').mkdir()
        subprocess.run([sys.executable,str(dest/'src/study.py')],check=True,capture_output=True)
        control=subprocess.run([sys.executable,str(dest/'src/controls.py')],check=True,capture_output=True)
        (dest/'results/controls.json').write_bytes(control.stdout)
        subprocess.run([sys.executable,str(dest/'src/verify.py')],check=True,capture_output=True)
        compared={name:(dest/'results'/name).read_bytes()==(ROOT/'results'/name).read_bytes() for name in OUTPUTS}
        assert all(compared.values()),compared
    report={'passed':True,'fresh_directory':True,'byte_identical_outputs':compared}
    (ROOT/'results/replay.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__':main()
