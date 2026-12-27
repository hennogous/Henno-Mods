"""First installation of the approved Fashion House pair from a checked export."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
import xml.etree.ElementTree as ET
import numpy as np

A = 'CSC_TAILORS_Fashion_House'
MOD = Path('Civ Supply Chains').resolve()
ART = Path(__file__).resolve().parents[1]
KIT = [A,A+'_CON+PIL',A+'_PIL_Decals']


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_sheet(src,dst):
    # Reject any edits to a neighbour since the pair was staged, down to
    # the last level at which the two cells can still be distinguished.
    light = src.stem=='CSC_Quarter_Windows_E'
    a,b = src.read_bytes(),dst.read_bytes()
    assert a[:128]==b[:128] and len(a)==len(b)
    width = 512 if light else 1024
    channels = a[88]//8
    offset = 128
    while width:
        size = width*width*channels
        extent = width//(4 if light else 2)
        if extent:
            x,y = (2*extent,extent) if light else (0,extent)
            changed = (np.frombuffer(a,'u1',size,offset)!=np.frombuffer(b,'u1',size,offset))
            mask = changed.reshape(width,width,channels)
            mask[y:y+extent,x:x+extent] = False
            assert not mask.any(),(src.name,width)
        offset += size
        width //= 2
    assert offset==len(a)


def install(source,backup):
    pair = source.parent
    assert 'Native pair 0 findings' in (pair/'Review/hero.log').read_text(encoding='utf-8-sig')
    assert not backup.exists()
    assert not backup.is_relative_to(MOD)
    files = {}
    archived = [MOD/'Assets'/(k+'.ast') for k in (A,A+'_2')]
    archived.extend(MOD/'Geometries'/(k+ext) for k in KIT for ext in ('.fgx','.geo'))
    for src in archived:
        old = src.with_stem(src.stem+'_old')
        assert not old.exists(),old
        data = src.read_bytes()
        if src.suffix!='.fgx':
            doc = ET.fromstring(data)
            doc.find('m_Name').set('text',old.stem)
            for tag in doc.iter('m_GeoName'):
                if tag.get('text') in KIT:
                    tag.set('text',tag.get('text')+'_old')
            for tag in doc.iter('m_RelativePath'):
                if tag.get('text')==src.stem+'.fgx':
                    tag.set('text',old.stem+'.fgx')
            data = ET.tostring(doc,encoding='utf-8',xml_declaration=True)
        files[old] = data
    proj = MOD/'Civ Supply Chains.civ6proj'
    raw = proj.read_bytes()
    nl = b'\r\n' if b'\r\n' in raw else b'\n'
    anchor = b'    <Content Include="XLPs\\CSC_Tilebases.xlp">'
    assert raw.count(anchor)==1
    rows = []
    for folder in ('Assets','Geometries','Materials','Textures','XLPs'):
        for src in sorted((source/folder).iterdir()):
            rel = src.relative_to(source)
            dst = MOD/rel
            assert src.is_file() and src.read_bytes()==(pair/'Review/mod'/rel).read_bytes(),rel
            if folder in ('Assets','Geometries','Materials'):
                assert not dst.exists() or dst in archived,dst
            elif folder=='Textures':
                if src.suffix=='.dds':
                    verify_sheet(src,dst)
                else:
                    assert src.read_bytes()==dst.read_bytes()
            else:
                def entries(f):
                    return [(r.find('m_EntryID').get('text'),r.find('m_ObjectName').get('text'))
                            for r in ET.parse(f).findall('m_Entries/Element')]
                before,after = entries(dst),entries(src)
                assert after[:len(before)]==before
                added = set(after[len(before):])
                assert added=={(f.stem,f.stem) for f in (source/'Assets').glob('*.ast')} - set(before)
                assert not any(n.startswith(A) and n.endswith('_old') for n,_ in after)
            if not dst.exists() or dst.read_bytes()!=src.read_bytes():
                files[dst] = src.read_bytes()
            if ('include="'+str(rel).lower()+'"').encode() not in raw.lower():
                rows.append(f'    <Content Include="{rel}"><SubType>Content</SubType></Content>'.encode())
    files[proj] = raw.replace(anchor,nl.join(rows+[anchor]))
    ET.fromstring(files[proj])
    profile = ART/'heroes'/(A+'.json')
    assert not profile.exists()
    files[profile] = (source/profile.name).read_bytes()
    retired = [p for p in archived if p not in files]
    assert len(retired)==2 and all('_PIL_Decals.' in p.name for p in retired)
    # Back up before touching the workspace and reject concurrent saves.
    original = {}
    backup.mkdir(parents=True)
    for path in [*files,*retired]:
        if path.exists():
            target = backup/path.relative_to(MOD.parent)
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(path,target)
            assert target.read_bytes()==path.read_bytes()
            original[path] = target.read_bytes()
    plan = {str(k.relative_to(MOD.parent)):{'before':digest(original[k]) if k in original else None,
            'after':digest(files[k]) if k in files else None} for k in [*files,*retired]}
    (backup/'installation.json').write_text(json.dumps(plan,indent=2))
    for k,data in files.items():
        assert (k.read_bytes() if k.exists() else None)==original.get(k),k
        k.write_bytes(data)
        assert k.read_bytes()==data
    for p in retired:
        assert p.read_bytes()==original[p] and p.with_stem(p.stem+'_old').is_file()
        p.unlink()
    print('Archived',len(archived),'kit files. Wrote',len(files),'files including',len(rows),'new project entries.')
    print('Verified donors and all separable neighbour mips. Backups:',backup)

if __name__=='__main__':
    install(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
