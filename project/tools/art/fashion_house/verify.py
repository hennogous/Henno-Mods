"""Apply the native audit's site-local ray tests to the staged chart output."""
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from paint import cells
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from audit_hero import Surface, architecture_issues, inside, spill_issues, falloff_issues

def verify(out):
    spec=json.loads((here/'profile.json').read_text())
    models=json.loads((out/'models.json').read_text())
    counts={}
    for m in models:
        mesh=m['meshes'][0]
        v=np.asarray(mesh['vertices'])
        assert np.isfinite(v).all()
        counts[m['asset_id']]=len(v)
        tri=v[np.asarray(mesh['triangles'])[:,:3]]
        assert np.allclose(np.linalg.norm(v[:,3:6],axis=1),1)
        for i in [12,14]:
            uv=tri[:,:,i:i+2]*1024-[0,512]
            assert uv.min()>=1.99 and uv.max()<=510.01
            area=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))/2
            print(mesh['name'],i,'min texel area',round(area.min(),3))
            assert area.min()>(.499 if i==14 else .0001)
        coverage=np.zeros(len(tri),int)
        for name,(x,y,r,b) in cells.items():
            uv=tri[:,:,12:14]*1024-[0,512]
            use=((uv>=[x+3.99,y+3.99])&(uv<=[r-3.99,b-3.99])).all((1,2))
            coverage+=use
            if name=='tile' and use.any():
                # Rectify for the aspect of the approved 04 flat-tile painting.
                q=uv[use]*[99/184,45.5/168]
                xyz=tri[use,:,:3]
                axes=np.linalg.svd(np.linalg.solve(q[:,1:]-q[:,:1],xyz[:,1:]-xyz[:,:1]),compute_uv=False)
                print('Tile range',axes.min(),axes.max(),len(q))
                assert np.allclose(axes,1,rtol=.01)
        assert np.all(coverage==1)
    main=models[0]['meshes'][0]
    surface=Surface(dict(vertices=[dict(position=v[:3],uv=v[12:14],uv3=v[16:18]) for v in main['vertices']],
                         triangles=main['triangles']),spec)
    damaged=json.loads((out/'shell.json').read_text())['meshes']
    assert all(v[16]<.02 and v[17]>.98 for m in damaged for v in m['vertices'])
    shell=Surface(dict(vertices=[dict(position=v[:3],uv=v[12:14],uv3=v[16:18]) for v in damaged[0]['vertices']],
                       triangles=damaged[0]['triangles']),spec)
    findings=list(architecture_issues(surface,shell,spec))
    maps=out/'maps'
    before,after=[np.array(Image.open(maps/name))/127.5-1 for name in ['N_before.png','N.png']]
    assert np.abs(np.linalg.norm(after,axis=2)-1).max()<.007
    for name,(x,y,r,b) in cells.items():
        def tilt(normal):
            q=normal[y+4:b-4,x+4:r-4]
            return np.degrees(np.arctan2(np.linalg.norm(q[:,:,:2],axis=2),q[:,:,2])).mean()
        print('Mean tilt',name,round(tilt(before),2),round(tilt(after),2))
        assert tilt(after)>=tilt(before)-.03
    rgb=np.asarray(Image.open(out/'maps'/'E.png').convert('RGB'))
    walls=inside(surface.uv,np.array(cells['plaster'])/512)
    findings+=list(spill_issues(surface,spec['spill_probes'],walls))
    findings+=list(falloff_issues(rgb,spec['spill_probes']))
    # The intentionally faint shop stays visible but below the household
    # even after reducing the mask to the first gameplay mip.
    for level in (1,2):
        red=np.asarray(Image.fromarray(rgb).resize((512//level,)*2,Image.Resampling.BOX))[:,:,0]
        for x,y in [(299,195),(294,154),(339,195)]:
            assert red[y//level,x//level]>red[238//level,331//level]>0
        assert red[195//level,339//level]>red[195//level,334//level]>0
        assert red[238//level,331//level]>red[238//level,326//level]>red[238//level,319//level]
    print('Counts',counts,sum(counts.values()))
    print('Findings',findings)
    if (out/'bake.npy').exists():
        ao=np.load(out/'bake.npy')
        miss=np.isnan(ao)
        d,idx=distance_transform_edt(miss,return_indices=True)
        ao[miss]=ao[tuple(idx[:,miss])]
        ao[d>4]=1
        im=Image.fromarray(np.rint(ao*255).astype('uint8'))
        im.resize((512,512),Image.Resampling.BOX).save(out/'maps'/'AO.png')
        print('AO',np.percentile(ao[~miss],[0,10,50,100]),int((~miss).sum()))
    assert not findings

if __name__=='__main__':
    verify(Path(sys.argv[1]))
