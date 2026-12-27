"""Convert both Fashion House appearances in a scratch directory and audit the readback."""
import json
from pathlib import Path
import sys
from shutil import copy2
from types import SimpleNamespace
import numpy as np
from PIL import Image

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parent), str(here.parent/'apothecaries_delivery')]
from models import convert, ex, renderer
from audit_hero import Surface, inside, architecture_issues, state_ao_issues, spill_issues, falloff_issues
from paint import cells

mod = Path("Civ Supply Chains").resolve()
A = 'CSC_TAILORS_Fashion_House'


def atlas(job, out, slot):
    name = {'E':'CSC_Quarter_Windows_E', 'B_2':'CSC_Atlas_B_TAILORS_2',
            'AO':'CSC_Atlas_AO2_TAILORS'}.get(slot,'CSC_Atlas_'+slot+'_TAILORS')
    src = mod/'Textures'/(name+'.dds')
    raw = bytearray(src.read_bytes())
    original = bytes(raw)
    channels = raw[88]//8
    e = slot == 'E'
    level = 512 if e else 1024
    assert raw[:4]==b'DDS ' and raw[84:88]==bytes(4) and channels in (1,4)
    assert np.frombuffer(raw,'<u4',2,12).tolist()==[level,level]
    img = Image.open(job/'maps'/(slot+'.png'))
    assert img.size==(512,512)
    if e:
        img = img.crop((256,128,384,256))
    offset = 128
    previous = None
    while level:
        size = level*level*channels
        region = np.frombuffer(raw,'uint8',size,offset).reshape(level,level,channels)
        old = np.frombuffer(original,'uint8',size,offset).reshape(region.shape)
        span = level//(4 if e else 2)
        if span:
            x,y = (span*2,span) if e else (0,span)
            sl = np.s_[y:y+span,x:x+span]
            if e and level==512 and old[sl][:,:,:3].any():
                assert (mod/'Materials'/(A+'_Paint.mtl')).exists(), 'Check E cell owner'
            new = img.resize((span,span),Image.Resampling.LANCZOS)
            region[sl] = np.asarray(new.convert('RGBA' if channels==4 else 'L')).reshape(span,span,channels)
            mask = np.ones((level,level),bool)
            mask[sl] = False
            assert np.array_equal(old[mask],region[mask])
        else:
            region[:] = np.rint(previous.reshape(level,2,level,2,channels).mean((1,3)))
        offset += size
        previous = region
        level //= 2
    assert offset==len(raw)
    dest = out/'Textures'/src.name
    dest.write_bytes(raw)
    copy2(src.with_suffix('.tex'),dest.with_suffix('.tex'))
    image = Image.open(dest)
    sample = image.crop((256,128,384,256) if e else (0,512,512,1024))
    # Legacy R8 DDS is decoded as red with empty green and blue by Pillow.
    if channels==1:
        sample = sample.getchannel('R')
    assert np.array_equal(np.asarray(sample.convert('RGB')),np.asarray(img.convert('RGB'))),slot
    print(name,'cell and adjacent mips verified')
    return image


def geometry(job,out):
    data = json.loads((job/'Service/models.json').read_text())
    shell = json.loads((job/'shell.json').read_text())
    shell['meshes'][0]['name'] = A+'_Shell'
    data.append(shell)
    template = ex.read_xml(mod/'Geometries/CSC_APOTHECARIES_Herbalist.geo')
    files = {}
    for model in data:
        n = model['asset_id']
        cn = out/'CN6'/(n+'.cn6')
        path = out/'Geometries'/(n+'.fgx')
        ex.write_cn6(cn,model)
        convert(cn,path)
        geo = ex.geometry(model,template)
        ex.set_text(geo,'m_Description',n)
        ex.write_xml(path.with_suffix('.geo'),geo)
        files[str(path)] = {}
    renderer.prepare_geometry(SimpleNamespace(geometries=files),out/'cache',out)
    native = {}
    for model in data:
        path = out/'Geometries'/(model['asset_id']+'.fgx')
        raw = json.loads(Path(files[str(path)]['extracted']).read_text(encoding='utf-8-sig'))
        assert len(raw['meshes'])==len(model['meshes'])
        for source in model['meshes']:
            n = source['name']
            mesh = next(m for m in raw['meshes'] if m['name']==n)
            native[n] = mesh
            fields = ('position','normal','tangent','binormal','uv','uv2','uv3')
            v = np.array([sum((row[k] for k in fields),[]) for row in mesh['vertices']])
            ref = np.asarray(source['vertices'])
            print(n,len(v),len(mesh['triangles']),np.max(abs(v-ref),0).round(5))
            assert np.array_equal(np.array(mesh['triangles'])[:,:3],np.array(source['triangles'])[:,:3]),n
            np.testing.assert_allclose(v,ref,rtol=1e-6,atol=.00002,err_msg=n)
    (out/'native.json').write_text(json.dumps(native))
    return native


def main(job):
    out = job/'export'
    assert not out.is_relative_to(mod)
    for folder in ('CN6','Geometries','Textures','Materials','Assets','cache'):
        (out/folder).mkdir(exist_ok=True,parents=True)
    data = geometry(job,out)
    textures = {k:atlas(job,out,k) for k in ['B','B_2','N','G','M','AO','E']}
    for suffix in ('','_2'):
        mat = ex.read_xml(mod/'Materials'/('CSC_TAILORS_Tailor_Paint'+suffix+'.mtl'))
        name = A+'_Paint'+suffix
        ex.set_text(mat,'m_Name',name)
        ex.write_xml(out/'Materials'/(name+'.mtl'),mat)
    spec = json.loads((here/'profile.json').read_text())
    live,broken = [Surface(data[k],spec) for k in (A,A+'_Shell')]
    issues = list(architecture_issues(live,broken,spec))
    walls = inside(live.uv,np.array(cells['plaster'])/512)
    issues.extend(spill_issues(live,spec['spill_probes'],walls))
    issues.extend(falloff_issues(np.array(textures['E'].convert('RGB')),spec['spill_probes']))
    ao = np.asarray(textures['AO'].getchannel('R'))
    # Only the two structural meshes have foundations. Check every other
    # object's chart size, separation and baked variation independently.
    structure = {k:data[k] for k in (A,A+'_Shell')}
    issues.extend(state_ao_issues(structure,ao,spec['atlas_rect']))
    used = set()
    for n, mesh in data.items():
        uv = np.array([v['uv2'] for v in mesh['vertices']])
        tris = uv[np.array(mesh['triangles'])[:,:3]] * 1024
        centers = tris.mean(1)
        keys = set(map(tuple,centers.round(3)))
        assert not used.intersection(keys) and inside(uv,spec['atlas_rect']).all(), n
        used.update(keys)
        x,y = centers.astype(int).T
        assert np.ptp(ao[y,x])>=8 and abs(np.linalg.det(tris[:,1:]-tris[:,:1])).min()>=1, n
    print('Native findings',issues)
    assert not issues

if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
