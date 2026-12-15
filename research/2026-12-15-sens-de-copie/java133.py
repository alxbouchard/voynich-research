"""Build pinned Timm sources offline. Two lab interventions, no changes upstream."""
from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, os, subprocess, tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
HOME = Path(os.environ["HUM"]).resolve()
PINS = json.loads((BASE/"pinned133.json").read_text())
OUT = BASE/"resultats"
JPATH = "source/src/main/java/de/voynich/text/"
SEEDS = list(range(133001, 133051))
MODES = ("original", "shift", "replace")
def sha(data):
    return hashlib.sha256(data).hexdigest()
def only(data, before, after):
    assert data.count(before) == 1, before
    return data.replace(before, after)
def compile_at(root, shift):
    classes = root/"classes"
    classes.mkdir(parents=True)
    sources = []
    for rel, pin in PINS["sources"].items():
        data = (HOME/"origin"/rel).read_bytes()
        assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==pin
        if rel.endswith("/conf.properties"):
            conf=data
            continue
        assert rel.startswith(JPATH) and rel.endswith(".java")
        if shift and rel.endswith("/PageSourceGroupChooser.java"):
            # Only the in-page, forward branch. The similar paragraph branch stays.
            start=data.index(b"private List<GlyphGroup> chooseFromPage(")
            end=data.index(b"private List<GlyphGroup> chooseFromParagraphInitialLines(")
            data=data[:start]+only(data[start:end], b"ret.add(sourceLine.get(pos + 1));",
                b"int m = sourceLine.size()-1;\n"
                b"            int next = m >= 4 ? 1 + (pos + m/2) % m : pos + 1;\n"
                b"            ret.add(sourceLine.get(next));")+data[end:]
        path=root/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
        sources.append(str(path))
    assert len(sources)==35 and b"save.path=./generate/" in conf
    subprocess.run(["javac","-proc:none","-encoding","UTF-8","-d",str(classes),*sorted(sources)],
                   cwd=root, check=True,timeout=90)
    return classes,conf
def run(classes, conf, mode, seed):
    conf=only(conf,b"method.random.pseudo.seed=19",b"method.random.pseudo.seed="+str(seed).encode())
    if mode=="replace":
        conf=only(conf,b"method.morph.combine_split.probability=30",b"method.morph.combine_split.probability=0")
        conf=only(conf,b"method.morph.replace.probability=50",b"method.morph.replace.probability=80")
    name=f"{mode}-{seed}"
    folder=classes.parent/name
    (folder/"generate").mkdir(parents=True)
    (folder/"conf.properties").write_bytes(conf)
    result=subprocess.run(["java","-Xmx256m","-XX:ActiveProcessorCount=2","-cp",str(classes),
                           "de.voynich.text.SelfCitationTextGenerator"],cwd=folder,
                          capture_output=True,timeout=45)
    if result.returncode:
        raise RuntimeError((name,result.stderr[-800:]))
    data=(folder/"generate"/"generated_text.txt").read_bytes()
    assert f"#method.random.pseudo.seed={seed}".encode() in data
    assert b"#method.sourceChooser=page" in data
    assert b"#method.morph.combine_split.probability="+(b"0" if mode=="replace" else b"30") in data
    body=clean(data)
    if seed==19:
        ref=(BASE.parents[1]/"voynich_phase6/data/timm_generated_text.txt").read_bytes()
        assert sha(ref)=="75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2"
        assert clean(ref)==body
    save=HOME/"runs133"/(name+".txt")
    save.write_bytes(body)
    return name,sha(body)
def clean(data):
    lines=[x.strip() for x in data.splitlines() if x.strip() and not x.startswith(b"#")]
    assert len(lines)==1200
    return b"\n".join(lines)+b"\n"
def main():
    assert __debug__
    OUT.mkdir(exist_ok=True)
    (HOME/"runs133").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=HOME) as tmp:
        first=compile_at(Path(tmp)/"one",False)
        shift=compile_at(Path(tmp)/"two",True)
        results=dict([run(*first,"original",19)])
        args=[(*(shift if mode=="shift" else first),mode,seed) for seed in SEEDS for mode in MODES]
        with ThreadPoolExecutor(max_workers=2) as pool:
            for name,digest in pool.map(lambda x:run(*x),args):
                results[name]=digest
                if len(results)%30==1:
                    print(len(results)-1,flush=True)
    assert len(set(results.values()))==151
    (OUT/"java.json").write_text(json.dumps(results,sort_keys=True,indent=2)+"\n")
if __name__=="__main__":
    main()
