"""Replay integrity/collation of fixed responses; does not regenerate AI readings."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]

def main():
    files=list(json.loads((ROOT/'FREEZE.json').read_text())['files'])+['FREEZE.json','src/verify.py']
    files+=['readers/reader'+str(i)+'.'+ext for i in range(1,4) for ext in ['json','md']]
    with tempfile.TemporaryDirectory(prefix='voynich44-replay-') as tmp:
        dest=Path(tmp)
        for name in files:
            out=dest/name;out.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,out)
        subprocess.run([sys.executable,str(dest/'src/verify.py')],check=True,capture_output=True)
        checks={n:(dest/'results'/n).read_bytes()==(ROOT/'results'/n).read_bytes()
                for n in ['COLLATION.json','verification.json']}
        assert all(checks.values()),checks
    result={'passed':True,'fresh_directory':True,'byte_identical_outputs':checks,
            'reader_responses_fixed':True,'ai_readings_regenerated':False,
            'palaeographic_accuracy_validated':False}
    (ROOT/'results/replay.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()
