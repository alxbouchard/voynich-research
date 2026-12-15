"""Verify source/crop integrity and collate archived AI readings, not their truth."""
import hashlib
import json
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]

def main():
    frozen=json.loads((ROOT/'FREEZE.json').read_text())['files']
    for name,digest in frozen.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    source_meta=json.loads((ROOT/'SOURCES.json').read_text())
    for record in source_meta['records']:
        data=(ROOT/record['file']).read_bytes()
        assert len(data)==record['bytes'] and hashlib.sha256(data).hexdigest()==record['sha256']
        with Image.open(ROOT/record['file']) as im:
            assert list(im.size)==record['dimensions'] and im.mode==record['mode']
    geometry=json.loads((ROOT/'evidence/GEOMETRY.json').read_text())
    checks=[]
    for tag,source in geometry['sources'].items():
        for label,box in geometry['boxes'].items():
            checks.append((source,tag+'_'+label+'.png',box))
    yale=geometry['yale'];checks.append((yale['source'],yale['card'],yale['box']))
    pixels=0
    for source,card,box in checks:
        with Image.open(ROOT/source) as original,Image.open(ROOT/'evidence'/card) as crop:
            assert crop.mode==original.mode
            x1,y1,x2,y2=box
            assert crop.size==(x2-x1,y2-y1)
            channels=len(original.getbands());width=original.width;raw=original.tobytes()
            expected=b''.join(raw[(y*width+x1)*channels:(y*width+x2)*channels] for y in range(y1,y2))
            assert crop.tobytes()==expected,card
            pixels+=crop.width*crop.height
    readers=[]
    permitted={Path(p).name for p in json.loads((ROOT/'PROTOCOL.json').read_text())['image_inputs']}
    for i in range(1,4):
        path=ROOT/'readers'/('reader'+str(i)+'.json')
        data=json.loads(path.read_text())
        assert all(k in data for k in ['reader','images_seen','groups','complete_reading_supported','limitations'])
        assert isinstance(data['groups'],list) and isinstance(data['complete_reading_supported'],bool)
        assert len(data['images_seen'])==len(permitted) and set(data['images_seen'])==permitted
        readers.append({'file':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                        'response':data})
    sources={}
    for source in ['ZL','IT']:
        raw=(ROOT/'sources'/(source+'.txt')).read_text().splitlines()
        sources[source]=[line for line in raw if line.startswith('<f17r.13,')]
    assert len(sources['ZL'])==1 and sources['IT']==[]
    report={'boundary':'NOT_TRANSLATION','archived_readers':readers,'published_locus':sources,
            'reading_truth_verified':False,'language_identified':False,'decipherment_goal_achieved':False}
    (ROOT/'results').mkdir(exist_ok=True)
    (ROOT/'results/COLLATION.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    verified={'passed':True,'scope':'File integrity, exact native pixels and faithful collation; NOT palaeographic accuracy',
              'frozen_files':len(frozen),'native_crops':len(checks),'crop_pixels':pixels,'reader_json_files':len(readers),
              'source_images':len(source_meta['records']),'reading_truth_verified':False}
    (ROOT/'results/verification.json').write_text(json.dumps(verified,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(verified))

if __name__=='__main__':main()
