"""Verify the delivery manifest (or create it explicitly with --write)."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]


def inventory():
    return [{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,
             'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in sorted(ROOT.rglob('*')) if p.is_file()
            and p.name!='SHA256SUMS.json' and '__pycache__' not in p.parts]


def main():
    path=ROOT/'SHA256SUMS.json';current=inventory()
    if sys.argv[1:]==['--write']:
        path.write_text(json.dumps({'scope':'Entire standalone phase37 except this manifest and bytecode. FREEZE.json separately pins prospective inputs and code.','files':current},indent=2)+'\n')
    else:assert current==json.loads(path.read_text())['files']
    print({'manifest_verified':True,'entries':len(current)})


if __name__=='__main__':main()
