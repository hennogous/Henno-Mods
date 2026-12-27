"""Stage the loom split against the saved AE layouts. Do not write to the source project."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import numpy as np
from split_flax import A, LOOM, FLAX, PIVOT, HERE
from native import convert, ex
import audit_quarter_bases as bases

MOD = Path('Civ Supply Chains').resolve()


def put(text,tag,value):
    pattern = rf'(<{tag}>)[^<]*(</{tag}>)'
    assert len(re.findall(pattern,text))==1
    return re.sub(pattern,lambda m:m[1]+str(value)+m[2],text)


def location(block,xyz,angles):
    for tag,values in [('m_position',xyz),('m_orientation',angles)]:
        current = re.search(rf'<{tag}>.*?</{tag}>',block,re.S)[0]
        updated = current
        for axis,value in zip('xyz',values):
            updated = put(updated,axis,value)
        block = block.replace(current,updated)
    return block


def points_text(doc):
    return {match[1]:match[0] for match in re.finditer(
        r'(?m)^[ \t]*<Element>\r?\n[ \t]*<m_CookParams>(?:(?!</m_CookParams>).)*</m_CookParams>\s*'
        r'<m_position>.*?</m_orientation>\s*<m_Name text="([^"]+)"\s*/>.*?</m_scale>\s*</Element>',doc,re.S)}


def stage(w,gallery):
    out = w/'Export'
    overlay = w/'PreviewMod'
    for folder in ('CN6','Assets','Geometries','XLPs'):
        (out/folder).mkdir(exist_ok=True)
    spec = json.loads((HERE.parent/'heroes'/(A+'.json')).read_text())
    assert spec['yaw']==68 and spec['origin']==[17,-169,0]
    for name in [A,A+'_2']:
        job = json.loads(next((w/'Rebuilt'/name).glob('*/job.json')).read_text())
        for file,digest in job['signature']['inputs'].items():
            f = Path(file)
            if not f.is_relative_to(MOD):continue
            assert hashlib.sha256(f.read_bytes()).hexdigest()==digest,f
            dest = overlay/f.relative_to(MOD)
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(f,dest)
    mesh = next(m for m in json.loads((gallery/'models.json').read_text()) if m['asset_id']==LOOM)['meshes'][0]
    path = next(Path(v['extracted']) for k,v in job['geometries'].items() if Path(k).stem==LOOM)
    live = json.loads(path.read_text(encoding='utf-8-sig'))['meshes'][0]
    assert np.array_equal(live['triangles'],mesh['triangles'])
    for key,index in [('position',0),('uv',12),('uv2',14),('uv3',16)]:
        points = np.array([v[key] for v in live['vertices']])
        assert np.allclose(points,np.array(mesh['vertices'])[:,index:index+points.shape[1]],atol=.00001)
    template = ex.read_xml(MOD/'Geometries'/(LOOM+'.geo'))
    for data in json.loads((out/'models.json').read_text()):
        name = data['asset_id']
        cn = out/'CN6'/(name+'.cn6')
        ex.write_cn6(cn,data)
        convert(cn,out/'Geometries'/(name+'.fgx'))
        geo = ex.geometry(data,template)
        ex.set_text(geo,'m_Description',name)
        ex.write_xml(out/'Geometries'/(name+'.geo'),geo)
    child = (MOD/'Assets'/(LOOM+'.ast')).read_text().replace(LOOM,FLAX).replace('Debris_Loom','Debris_Flax')
    child = location(child,[0,0,.019],[0,0,'-1.56145882'])
    child = put(child,'m_scale',.18)
    (out/'Assets'/(FLAX+'.ast')).write_text(child,encoding='utf-8',newline='\n')
    spec['props'][FLAX] = 1
    spec['prop_debris'][FLAX] = {'Flax':[0,0,.18,89.465]}
    angle = np.radians(spec['yaw'])
    c,s = np.cos(angle),np.sin(angle)
    world = (np.array(spec['origin'])+np.array([[c,-s,0],[s,c,0],[0,0,1]])@PIVOT)/10
    current = {bases.text(p):p for p in bases.points(bases.xml(MOD/'Assets'/(A+'.ast')))}
    for suffix in ('','_2'):
        rel = Path('Assets')/(A+suffix+'.ast')
        raw = (MOD/rel).read_bytes().decode('utf-8')
        nl = '\r\n' if '\r\n' in raw else '\n'
        blocks = points_text(raw)
        loom = 'CSC_Attach_'+LOOM
        if suffix:
            # Only migrate the artist's five edits from Standard. Protect a
            # later Dockmaster edit from being reset by this one-time step.
            baseline = {bases.text(p):p for p in bases.points(bases.xml(gallery/rel))}
            saved = {bases.text(p):p for p in bases.points(bases.xml(MOD/rel))}
            for label in [loom,'Yard_1','Yard_3','Cotton_1','Cotton_2']:
                p = current[label]
                assert bases.entry(p)==bases.entry(saved[label])
                assert bases.position(baseline[label])==bases.position(saved[label])
                assert baseline[label].findtext('m_orientation/z')==saved[label].findtext('m_orientation/z')
                block = blocks[label]
                updated = location(block,*[[v.text for v in p.find(tag)] for tag in ('m_position','m_orientation')])
                raw = raw.replace(block,updated)
            # AE rounds scales to six decimal places. Preserve the same barrel
            # scale across the pair without touching the delivery or rack.
            barrel = 'Receiving_Barrel'
            scale = current[barrel].findtext('m_scale')
            assert abs(float(saved[barrel].findtext('m_scale'))-float(scale)) < 1e-6
            raw = raw.replace(blocks[barrel],put(blocks[barrel],'m_scale',scale))
        block = points_text(raw)[loom]
        extra = location(block.replace(LOOM,FLAX),[f'{x:.9f}' for x in world],[0,0,f'{-angle:.9f}'])
        (out/rel).write_bytes(raw.replace(block,block+nl+extra).encode('utf-8'))
        assert len(bases.points(bases.xml(out/rel)))==len(bases.points(bases.xml(MOD/rel)))+1
    xlp = Path('XLPs/CSC_Tilebases.xlp')
    raw = (MOD/xlp).read_bytes()
    marker = b'\t</m_Entries>'
    assert raw.count(marker)==1 and FLAX.encode() not in raw
    row = f'\t\t<Element>\r\n\t\t\t<m_EntryID text="{FLAX}"/>\r\n\t\t\t<m_ObjectName text="{FLAX}"/>\r\n\t\t</Element>\r\n'
    (out/xlp).write_bytes(raw.replace(marker,row.encode()+marker))
    (out/(A+'.json')).write_text(json.dumps(spec,indent=2)+'\n')
    for folder in ('Assets','Geometries','XLPs'):
        shutil.copytree(out/folder,overlay/folder,dirs_exist_ok=True)
    print('Flax pivot',world,'radians',-angle)


if __name__=='__main__':
    stage(*map(Path,sys.argv[1:]))
