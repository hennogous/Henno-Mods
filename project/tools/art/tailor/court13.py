"""Pack the painted concentric setts and derive matching technical height and mips."""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from model import A, ROOT, rot

NAME=A+'_Cobbles'
DONOR='CSC_APOTHECARIES_Alchemist_Cobbles'


def build(folder):
    mod=Path('Civ Supply Chains')
    tex=folder/'Textures'
    mat=folder/'Materials'
    for d in (tex,mat):d.mkdir(exist_ok=True)
    src=Image.open(folder/'Source/Cobbles.png').convert('RGBA')
    assert abs(src.width/src.height-1)<.01
    # Fit the whole painting within the transparent guard band. Do not cut
    # the perimeter stones or generate new colour on any part of the apron.
    diffuse=Image.new('RGBA',(1024,1024))
    diffuse.paste(src.resize((1008,1008),Image.Resampling.LANCZOS),(8,8))
    rgba=np.asarray(diffuse)
    gray=rgba[:,:,:3]@[.299,.587,.114]
    # Match the Apothecary's native 90–99 range. The decal shader amplifies
    # relief enough to turn a full-range luminance map into dark stripes.
    height=np.rint(gaussian_filter(np.clip((gray-92)*.18+90,90,99),2)).astype('uint8')
    assert 90 <= height.min() <= height.max() <= 99
    relief=Image.fromarray(np.dstack([height]*3+[rgba[:,:,3]]))
    for key,image in zip('BH',(diffuse,relief)):
        base=tex/(NAME+'_'+key)
        ref=mod/'Textures'/(DONOR+'_'+key)
        image.save(base.with_suffix('.png'))
        header=ref.with_suffix('.dds').read_bytes()[:128]
        assert np.frombuffer(header,'<u4')[3:5].tolist()==[1024,1024]
        with base.with_suffix('.dds').open('wb') as fp:
            fp.write(header)
            for i in range(11):
                fp.write(image.resize((1024>>i,)*2,Image.Resampling.BOX).tobytes())
        assert np.array_equal(np.asarray(Image.open(base.with_suffix('.dds'))),np.asarray(image))
        base.with_suffix('.tex').write_bytes(ref.with_suffix('.tex').read_bytes().replace(DONOR.encode(),NAME.encode()))
    donor=mod/'Materials'/(DONOR+'.mtl')
    (mat/(NAME+'.mtl')).write_bytes(donor.read_bytes().replace(DONOR.encode(),NAME.encode()))
    layout(folder)


FAN_DIAMETER = 44


def fan_apron():
    """House-space centres, full card widths and turns, in draw order."""
    # Keep one painted stone pitch. Move the centres to follow the road
    # and bury excess courses under the frontage on the narrower sales end.
    street=[(-53,-42,19),(-29,-49.5,-7),(-4,-45.5,31),(14,-38,-18),
            (39,-16,35)]
    # The outer two fans turn around the corners. The inside two bridge
    # the steps between the store, front door and recessed counter.
    wall=[(-48,-6,-23),(-26,-16,7),(12,-16,-31),(43,-5,16)]
    # All three foreground discs are the same size, including the shop.
    front=[(-48,-29,28),(34,-25.5,-12),(-6.5,-39,2)]
    return [(x,y,FAN_DIAMETER,turn) for x,y,turn in street+wall+front]


def layout(folder):
    # One native mesh, one material. Layer complete courses in projection
    # order so the threshold and fitting circle has an unbroken outer rim.
    # Small changes of rotation stop adjacent courses repeating in phase.
    site=json.loads((folder/'site.json').read_text())
    r=rot(site['yaw'])
    vs=[];faces=[]
    courts=[(-41,-22,54,23),(37,-17,53,-28),(12,-34,51,12),(-22,-36,53,-11),(-5,-33,58,0)]
    if site.get('fan_apron'):
        courts=fan_apron()
    elif site.get('canted_bay'):
        # Follow the bend outside the store. Keep the barrel on stone and
        # the road clear. Preserve the threshold and both shop-side discs.
        courts[0]=(-46,-32,54,23)
        courts[3]=(-24,-41,53,-11)
    for level,(x,y,size,angle) in enumerate(courts):
        axes=r@rot(angle)
        i=len(vs)
        for u,v in [(0,1),(1,1),(1,0),(0,0)]:
            pos=ROOT+r@[x,y,24.15+.02*level]+axes@[(u-.5)*size,(.5-v)*size,0]
            vs.append([*pos,0,0,1,*axes[:,0],*axes[:,1],*([u,v]*3)])
        faces.extend([[i,i+1,i+2,0],[i,i+2,i+3,0]])
    receiver=dict(asset_id=NAME+'_Decal',kind='decal',meshes=[dict(name='TailorCourt',
                  materials=[dict(name='Surface')],vertices=vs,triangles=faces)])
    (folder/'court.json').write_text(json.dumps(receiver))


if __name__=='__main__':build(Path(sys.argv[1]))
