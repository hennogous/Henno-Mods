"""Build the shared apron atlas and six local receivers into an isolated pantry."""
import argparse
import json
from pathlib import Path
import re
import sys
from types import SimpleNamespace
import numpy as np
from layout import asset, build, ATLAS, BAKERY, FRAMES, ORIGINAL, TAGS
import atlas
from verify import check_pitch

ART = Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ART/'apothecaries_delivery'),str(ART/'tailor')]
from models import convert, ex, renderer

MOD=ART.parents[2]/'Civ Supply Chains'


def geometry(key, model, stage):
    """Preserve priorities, original group names and the two legacy rig names."""
    donor=MOD/'Geometries'/(FRAMES[key]['geometry']+'.geo')
    raw=donor.read_bytes()
    if key=='Bakery':
        # The old kit Tailor still uses this receiver with its own full sheet.
        raw=raw.replace(FRAMES[key]['geometry'].encode(),BAKERY.encode())
    mesh=model['meshes'][0]
    for tag,n in [('m_nVertexCount',len(mesh['vertices'])),('m_nPrims',len(mesh['triangles'])),
                  ('m_nPrimitiveCount',len(mesh['triangles']))]:
        raw,count=re.subn(rb'<'+tag.encode()+rb'>\d+</'+tag.encode()+rb'>',
                          f'<{tag}>{n}</{tag}>'.encode(),raw)
        assert count==1,(tag,donor)
    (stage/'Geometries'/(asset(key)+'.geo')).write_bytes(raw)


def assemblies(key,stage):
    stem=f'CSC_{TAGS[key]}_{key}'
    suffixes=['','_2']+(['_Modern','_Modern_2'] if key=='Bakery' else [])
    for suffix in suffixes:
        path=MOD/'Assets'/(stem+suffix+'.ast')
        data=path.read_bytes()
        def bind(tag,old,new):
            nonlocal data
            pat=rb'(<'+tag.encode()+rb'\s+text=")'+re.escape(old.encode())+b'"'
            data=re.sub(pat,lambda m:m[1]+new.encode()+b'"',data)
        bind('m_ObjectName',ORIGINAL[key],ATLAS)
        if key=='Bakery':
            for tag in ('m_GeoName','m_Name'):
                bind(tag,FRAMES[key]['geometry'],BAKERY)
        dest=stage/'Assets'/path.name
        dest.write_bytes(data)
        root=ex.read_xml(dest)
        receiver,=[m for m in root.find(ex.MODELS) if ex.txt(m,'m_GeoName')==asset(key)]
        assert ex.txt(receiver,'m_Name')==(BAKERY if key=='Bakery' else FRAMES[key]['model'])
        for g in receiver.findall('m_GroupStates/Element'):
            assert ex.txt(g,'m_GroupName')==FRAMES[key]['group']
            assert ex.txt(g,'m_MeshName')==FRAMES[key]['mesh']
            assert g.find('.//m_ObjectName').get('text')==ATLAS


def verify(models,files,stage,out):
    renderer.prepare_geometry(SimpleNamespace(geometries=files),out/'cache',out)
    result={}
    for key,model in models.items():
        fgx=stage/'Geometries'/(asset(key)+'.fgx')
        raw=json.loads(Path(files[str(fgx)]['extracted']).read_text(encoding='utf-8-sig'))
        m,=raw['meshes']
        mesh=model['meshes'][0]
        assert m['name']==mesh['name'] and m['triangles']==mesh['triangles']
        uv=np.array([v['uv'] for v in m['vertices']])
        xyz=np.array([v['position'] for v in m['vertices']])
        vs=np.array(mesh['vertices'])
        assert np.allclose(xyz,vs[:,:3],atol=.00005)
        for i,k in enumerate(('uv','uv2','uv3')):
            assert np.allclose([v[k] for v in m['vertices']],vs[:,12+2*i:14+2*i],atol=.00001)
        ix=np.array(m['triangles'])[:,:3]
        check_pitch(key,xyz[:,:2],uv,ix)
        assert len(np.unique(ix))==len(vs)
        cells=np.floor((uv*1024-2)/340).astype(int)
        assert (np.ptp(cells[ix],axis=1)==0).all()
        live=uv*1024-12-cells*340
        assert live.min()>=-.001 and live.max()<=320.001
        def areas(data):
            a,b,c=data[ix].transpose(1,0,2)
            return np.linalg.det(np.stack([b-a,c-a],1))*.5
        ar=areas(xyz[:,:2])
        pix=-areas(uv*1024)
        assert ar.min()>0 and pix.min()>0
        ratio=ar.sum()/pix.sum()
        assert pix.sum()>320**2, (key,'check actual patch reuse')
        result[key]=dict(vertices=len(vs),triangles=len(ix),cells=sorted(set(map(int,cells@[1,3]))),
                         sampled_cells=round(pix.sum()/320**2,3),density=round(float(ratio**-.5),2))
        print(key,result[key],flush=True)
    (out/'native.json').write_text(json.dumps(result,indent=2))


def main(out):
    stage=out/'publish'
    for folder in ('Assets','Textures','Geometries','Materials'):
        (stage/folder).mkdir(exist_ok=True,parents=True)
    atlas.build(MOD,out)
    models={k:build(k) for k in FRAMES}
    (out/'models.json').write_text(json.dumps(models,allow_nan=False))
    files={}
    for key,model in models.items():
        geometry(key,model,stage)
        assemblies(key,stage)
        cn=out/'CN6'/(asset(key)+'.cn6')
        fgx=stage/'Geometries'/(asset(key)+'.fgx')
        ex.write_cn6(cn,model)
        convert(cn,fgx)
        files[str(fgx)]={}
    verify(models,files,stage,out)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    folder=parser.parse_args().out.resolve()
    if folder.is_relative_to(MOD) or MOD.is_relative_to(folder):
        parser.error('Choose an output outside the mod pantry')
    main(folder)
