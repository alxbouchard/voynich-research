"""Replay in a fresh temporary directory. Never access the network or score the manuscript."""
import argparse
from pathlib import Path
import subprocess
import tempfile
from audit import run as recheck
from validate import check,run as bank,HERE

def run(src,jobs):
    if not __debug__:raise RuntimeError('Use normal Python with assertions enabled.')
    with tempfile.TemporaryDirectory(prefix='r13-') as tmp:
        work=Path(tmp)
        out=work/'results'
        private=work/'private'
        for mode in ('development','reserved'):
            bank(out,mode,jobs)
        executable=work/'retention'
        subprocess.run(['c++','-std=c++17','-O3','-ffp-contract=off',str(HERE/'retention.cpp'),
                        '-o',str(executable)],check=True)
        with (out/'retention.csv').open('wb') as f:
            subprocess.run([str(executable)],check=True,stdout=f)
        if src is not None:
            from allocation import main as allocate
            from botanical import collect
            from printed import main as print_scores
            collect(src,out,'prose',private)
            collect(src,out,'images',None)
            allocate(out)
            print_scores(out,private)
            from check_printed import verify
            verify(out,private)
            recheck(out)
        sample=list(sorted(p.name for p in out.iterdir()))
        if src is not None:
            check(sample==sorted(p.name for p in (HERE/'results').iterdir() if p.is_file()),
                  'missing or extra replay output')
        different=[]
        for name in sample:
            a,b=out/name,HERE/'results'/name
            if a.read_bytes()!=b.read_bytes():
                different.append(name)
                print('Byte mismatch:',name)
                for j,(new,old) in enumerate(zip(a.read_text().splitlines(),b.read_text().splitlines()),1):
                    if new!=old:
                        print('First differing line',j,'expected',old[:250],'obtained',new[:250])
                        break
        check(not different,'replay mismatch')
        print('Byte-identical replay:',len(sample),'outputs. Printed controls replayed:',src is not None)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--archives',type=Path,help='directory containing 13 local, pinned Gutenberg ZIPs')
    p.add_argument('--jobs',type=int,default=3,choices=range(1,9))
    a=p.parse_args()
    run(a.archives,a.jobs)
