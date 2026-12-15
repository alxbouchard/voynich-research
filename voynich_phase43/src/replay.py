import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]

def main():
    files=list(json.loads((ROOT/'FREEZE.json').read_text())['files'])+['FREEZE.json','src/verify.py']
    with tempfile.TemporaryDirectory(prefix='voynich43-replay-') as tmp:
        dest=Path(tmp)
        for name in files:
            out=dest/name;out.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,out)
        (dest/'results').mkdir()
        for script in ['audit.py','verify.py']:
            subprocess.run([sys.executable,str(dest/'src'/script)],check=True,capture_output=True)
        checks={n:(dest/'results'/n).read_bytes()==(ROOT/'results'/n).read_bytes() for n in ['AUDIT.json','verification.json']}
        assert all(checks.values()),checks
    result={'passed':True,'fresh_directory':True,'byte_identical_outputs':checks}
    (ROOT/'results/replay.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()
