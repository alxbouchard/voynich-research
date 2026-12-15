"""Build pinned CTTS search with explicit seeded/bounded execution instrumentation."""
import difflib, hashlib, json, shutil, subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
UP=ROOT/'sources/upstream/src/main/java'
BUILD=Path('/private/tmp/voynich-phase49-java')
JAVA=Path('/Library/Java/JavaVirtualMachines/temurin-25.jdk/Contents/Home/bin')

def main():
    target=BUILD/'src'; target.mkdir(parents=True,exist_ok=True)
    for p in UP.rglob('*.java'):
        dest=target/p.relative_to(UP);dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(p.read_bytes())
    path=target/'org/cryptool/ctts/cryptanalysis/Cryptanalysis.java'
    source=path.read_text(); adapted=source
    declaration='public class Cryptanalysis {'
    instrument='''public class Cryptanalysis {
    // Phase49 instrumentation: seed, fixed restarts and capture best mapping.
    static Random auditRandom;
    static int auditCycles;
    static int[] auditBest;
    static long auditEvaluations = 0;
'''
    adapted=adapted.replace(declaration,instrument,1)
    assert source.count('new Random()')==4
    adapted=adapted.replace('new Random()','auditRandom')
    assert source.count('for (int cycle = 0; ; cycle++)')==1
    adapted=adapted.replace('for (int cycle = 0; ; cycle++)','for (int cycle = 0; cycle < auditCycles; cycle++)')
    assert source.count('bestOverall = current;')==3
    adapted=adapted.replace('bestOverall = current;','bestOverall = current; auditBest = Arrays.copyOf(cToP, cToP.length);')
    needle='''        switch (parameters.ngrams) {'''
    # Count evaluations in score only; the stats method has the same switch.
    pos=adapted.index('    private static double score(')
    left,right=adapted[:pos],adapted[pos:]
    right=right.replace(needle,'        auditEvaluations++;\n'+needle,1)
    adapted=left+right;path.write_text(adapted)
    dest=target/'org/cryptool/ctts/cryptanalysis/AuditHarness.java'
    shutil.copy2(ROOT/'src/AuditHarness.java',dest)
    classes=BUILD/'classes';classes.mkdir(parents=True,exist_ok=True)
    subprocess.run([str(JAVA/'javac'),'-encoding','UTF-8','-d',str(classes)]+[str(p) for p in sorted(target.rglob('*.java'))],check=True)
    patch=''.join(difflib.unified_diff(source.splitlines(True),adapted.splitlines(True),fromfile='upstream/Cryptanalysis.java',tofile='instrumented/Cryptanalysis.java'))
    out=ROOT/'results';out.mkdir(exist_ok=True)
    (out/'INSTRUMENTATION.patch').write_text(patch)
    record={'upstream_sha256':hashlib.sha256(source.encode()).hexdigest(),'instrumented_sha256':hashlib.sha256(adapted.encode()).hexdigest(),'changes':['Four Random constructions share one seeded PRNG','Fixed finite restart count','Capture every best mapping including initial assignment','Count score calls'], 'not_changed':['Score functions','Acceptance rule','Moves and capacity checks','Reference normalization','Temporary suggestions restored by upstream code']}
    (out/'BUILD.json').write_text(json.dumps(record,indent=2)+'\n')
    print('Built',len(list(target.rglob('*.java'))),'Java classes from source')

if __name__=='__main__': main()
