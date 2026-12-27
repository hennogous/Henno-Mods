"""Promote only the reviewed pair. Archive the kit before releasing its filenames."""
from pathlib import Path
import shutil, sys, json, hashlib
import xml.etree.ElementTree as ET
from native import ex
from model import A

MOD=Path("Civ Supply Chains").resolve()
def archive(out):
    original=out/'before'
    original.mkdir(exist_ok=False)
    kit=[A,A+'_CON+PIL',A+'_PIL_Decals']
    files=[MOD/'Assets'/(A+s+'.ast') for s in ('','_2')]
    files.extend(MOD/'Geometries'/(k+ext) for k in kit for ext in ('.fgx','.geo'))
    files.extend(MOD/p.relative_to(out/'publish') for p in (out/'publish').glob('*/*') if p.is_file())
    files.append(MOD/'Civ Supply Chains.civ6proj')
    hashes={}
    for path in set(files):
        if not path.exists():continue
        rel=path.relative_to(MOD)
        (original/rel.parent).mkdir(exist_ok=True)
        shutil.copy2(path,original/rel)
        assert path.read_bytes()==(original/rel).read_bytes()
        hashes[str(rel)]=hashlib.sha256(path.read_bytes()).hexdigest()
    (original/'sha256.json').write_text(json.dumps(hashes,indent=2))
    for src in files[:8]:
        target=src.with_stem(src.stem+'_old')
        assert not target.exists(),target
        if src.suffix=='.fgx':
            shutil.copy2(src,target)
        else:
            doc=ex.read_xml(src)
            ex.set_text(doc,'m_Name',target.stem)
            for tag in doc.iter('m_GeoName'):
                name=tag.get('text')
                if name in kit:tag.set('text',name+'_old')
            for tag in doc.iter('m_RelativePath'):
                if tag.get('text')==src.stem+'.fgx':tag.set('text',target.stem+'.fgx')
            ex.write_xml(target,doc)
    for ext in ('.geo','.fgx'):
        p=MOD/'Geometries'/(A+'_PIL_Decals'+ext)
        assert p.read_bytes()==(original/'Geometries'/p.name).read_bytes()
        p.unlink()

def deploy(out):
    staged=out/'publish'
    archive(out)
    proj=MOD/'Civ Supply Chains.civ6proj'
    raw=proj.read_bytes()
    nl=b'\r\n' if b'\r\n' in raw else b'\n'
    rows=[]
    for src in sorted(staged.glob('*/*')):
        if not src.is_file():continue
        rel=src.relative_to(staged)
        path=MOD/rel
        if not path.exists() or path.read_bytes()!=src.read_bytes():shutil.copy2(src,path)
        if rel.parts[0] in ('Assets','Geometries','Materials') and str(rel).lower().encode() not in raw.lower():
            rows.append(f'    <Content Include="{rel}"><SubType>Content</SubType></Content>'.encode())
    anchor=b'    <Content Include="XLPs\\CSC_Tilebases.xlp">'
    assert raw.count(anchor)==1
    raw=raw.replace(anchor,nl.join(rows+[anchor]))
    ET.fromstring(raw)
    proj.write_bytes(raw)
    shutil.copy2(staged/(A+'.json'),Path(__file__).resolve().parents[1]/'heroes'/(A+'.json'))

if __name__=='__main__':deploy(Path(sys.argv[1]).resolve())
