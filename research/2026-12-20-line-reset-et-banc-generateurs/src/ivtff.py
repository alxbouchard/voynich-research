#!/usr/bin/env python3
"""Minimal IVTFF (EVA) parser for the Voynich duet. Read-only. Import: from ivtff import load, tokenize."""
import re, pathlib
DEFAULT = pathlib.Path(__file__).resolve().parent / "data" / "ZL3b-n.txt"
PAGE_RE = re.compile(r"^<(f[^>.]+)>\s*(.*)$")
LOCUS_RE = re.compile(r"^<(f[^.>]+)\.([^;,>]+)[,;]([^>]*)>\s*(.*)$")

def tokenize(t, drop_uncertain_words=False):
    """Words of one IVTFF locus text. [a:b] -> first alternative a (unless drop_uncertain_words);
    <-> (drawing intrusion) treated as a word break; <...> comments removed; {...} ligature marks removed;
    split on '.', ',' and whitespace; unreadable '-'/'=' tokens dropped."""
    if drop_uncertain_words:
        t = re.sub(r"\S*\[[^\]]*\]\S*", " ", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = re.sub(r"<->", ".", t)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t)
    t = t.replace("?", "")
    return [w for w in re.split(r"[.,\s]+", t) if w and w not in ("-", "=")]

def load(path=DEFAULT):
    """Returns (pages, loci). pages: {folio_page: {meta}} with IVTFF variables ($L Currier language, $H Davis hand,
    $I illustration type, $Q quire...). loci: list of dicts folio, n, code, text, words, and page meta copied in (L, H, I)."""
    pages, loci, bad = {}, [], []
    for i, ln in enumerate(pathlib.Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if i == 1 or not ln.strip() or ln.startswith("#"):
            continue
        m = LOCUS_RE.match(ln)
        if m:
            f, n, code, text = m.groups()
            meta = pages.get(f, {})
            loci.append(dict(folio=f, n=n, code=code, kind=code[:1], text=text, words=tokenize(text),
                             L=meta.get("L", "?"), H=meta.get("H", "?"), I=meta.get("I", "?"), Q=meta.get("Q", "?"), lineno=i))
            continue
        m = PAGE_RE.match(ln)
        if m:
            pages[m.group(1)] = dict(re.findall(r"\$(\w)=([^\s>]+)", m.group(2)))
            continue
        bad.append((i, ln[:80]))
    if bad:
        raise ValueError(f"unparsed lines: {bad[:5]}")
    return pages, loci

if __name__ == "__main__":
    import collections, hashlib
    p = pathlib.Path(DEFAULT)
    pages, loci = load(p)
    folios = {m.group(1) for f in pages for m in [re.match(r"(f\d+)", f)] if m}
    words = [w for l in loci for w in l["words"]]
    print("file", p, "sha256", hashlib.sha256(p.read_bytes()).hexdigest(), "bytes", p.stat().st_size)
    print("page headers (folio sides/panels):", len(pages), "| distinct folio numbers fNNN:", len(folios), "| other pages:", sorted(f for f in pages if not re.match(r"f\d+", f)))
    print("loci (transcribed lines + labels):", len(loci), "| paragraph-text loci (code P*):", sum(1 for l in loci if l["code"][:1] == "P"))
    print("words:", len(words), "| vocabulary:", len(set(words)))
    print("loci containing uncertain readings [..] or ?:", sum(1 for l in loci if "[" in l["text"] or "?" in l["text"]))
    print("words by Currier $L:", dict(collections.Counter(w for l in loci for w in l["words"] for _ in [0] if True) and collections.Counter({k: sum(len(l["words"]) for l in loci if l["L"] == k) for k in set(l["L"] for l in loci)})))
    print("words by Davis hand $H:", dict(collections.Counter({k: sum(len(l["words"]) for l in loci if l["H"] == k) for k in set(l["H"] for l in loci)})))
    print("words by illustration $I:", dict(collections.Counter({k: sum(len(l["words"]) for l in loci if l["I"] == k) for k in set(l["I"] for l in loci)})))
    print("top words:", collections.Counter(words).most_common(10))
