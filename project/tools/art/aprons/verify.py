"""Check repeated painted coverage on each apron and matching DDS mip chains."""
import argparse
import json
from pathlib import Path
import struct
import numpy as np
from layout import ATLAS, FRAMES, EDGE_SPLIT, corner


def check_pitch(key, xy, uv, faces):
    """Measure world distance per painted unit on every triangle, including partial fans."""
    # Running courses contain eight stones. The corner paintings span ten.
    # For garden runs use original paint pixels, for circles the full diameter.
    units = np.array([(12,12), (8,10), (0,10), (1,1), (5,8),
                      (176,148), (176,138), (10,10), (10,10)],float)
    square = key=='Bakery'
    units[2,0] = 5*320/(320-EDGE_SPLIT) if square else 9*320/EDGE_SPLIT
    strips = 0
    if key in ('Apothecary','Alchemist'):
        expected = 160.08 / 1024 * np.array([45,23])
    elif key in ('Tailor','Cafe'):
        expected = [44,44]
    elif square:
        expected = [4.671875,4.671875]
    else:
        expected = None
    for face in faces:
        indices = np.asarray(face[:3])
        tex = uv[indices]*1024
        cell = int(np.floor((tex.mean(0)-2)/340) @ [1,3])
        if cell==2:
            strips += 1
            edge_x=tex[:,0]-corner(2)[0]
            assert (edge_x.min() >= EDGE_SPLIT-.001 if square else
                    edge_x.max() <= EDGE_SPLIT+.001), 'Crossed the edge-strip boundary'
            assert np.min(abs(edge_x-EDGE_SPLIT)) < .001, (key,'Cut off an exposed edge')
        vertices = xy[indices]
        # Solve the local UV-to-ground transform independent of rotation,
        # clipping and triangle shape. A skew can hide behind a correct area.
        axes = np.linalg.solve(tex[1:]-tex[0], vertices[1:]-vertices[0])
        size = np.linalg.norm(axes,axis=1)*320/units[cell]
        if expected is None:
            expected = size
        assert abs(axes[0] @ axes[1]) < 0.0001*np.prod(np.linalg.norm(axes,axis=1)), key
        assert np.allclose(size,expected,rtol=0.0001,atol=0.00001), (key,cell,size,expected)
    if key in ('Apothecary','Alchemist','Bakery'):
        assert strips >= 4, (key,'Missing painted edge strips')
    return np.asarray(expected)


def check_maps(folder):
    b,h = [(folder / f'{ATLAS}_{k}.dds').read_bytes() for k in 'BH']
    for data in b,h:
        assert data[:4] == b'DDS '
        assert struct.unpack_from('<5I',data,12)[:2] == (1024,1024)
        assert struct.unpack_from('<I',data,28)[0] == 11
        assert struct.unpack_from('<5I',data,88) == (32,255,65280,16711680,4278190080)
    offset = 128
    for level in range(11):
        n = 1024 >> level
        rgba, relief = [np.frombuffer(data,'u1',n*n*4,offset).reshape(n,n,4) for data in (b,h)]
        assert np.array_equal(rgba[:,:,3],relief[:,:,3])
        assert (relief[:,:,:3] == relief[:,:,:1]).all()
        assert 90 <= relief[:,:,0].min() <= relief[:,:,0].max() <= 99
        if level == 0:
            alpha = rgba[:,:,3].copy()
        offset += n*n*4
    assert offset == len(b) == len(h)
    print('1024 RGBA, 11 levels, matching alpha and grey height 90-99')
    x,y=corner(2)
    ends=alpha[y:y+320,x:x+320]
    assert ends[:,[0,-1]].min()==255, 'Gap at an interior seam'
    assert not ends[:,EDGE_SPLIT-4:EDGE_SPLIT+4].any(), 'No guard between stone types'
    for band in (ends[:,:EDGE_SPLIT],ends[:,EDGE_SPLIT:][:,::-1]):
        assert np.all(((band>0)&(band<240)).any(axis=1)), 'Hard cutoff at the soil'
        assert np.ptp((band[16::32]>=240).sum(axis=1)) >= 15, 'Lost stagger'
    print('Both edge strips have solid inner joins, staggered ends and a transparent guard')
    return alpha


def coverage(mesh, alpha):
    # Sample off centre so a shared diagonal cannot count as patch reuse.
    uv = np.array(mesh['vertices'])[:,12:14]*1024
    hits = np.zeros_like(alpha)
    for face in mesh['triangles']:
        tri = uv[face[:3]]
        x,y = np.floor(tri.min(0)).astype(int)
        r,b = np.ceil(tri.max(0)).astype(int)
        Y,X = np.ogrid[y:b,x:r]
        inside = True
        for (u,v),(s,t) in zip(tri,np.roll(tri,-1,axis=0)):
            inside = inside & ((X+.371-u)*(t-v) > (Y+.593-v)*(s-u))
        hits[y:b,x:r] += inside
    seen = hits[alpha>127]
    assert seen.max() >= 2
    return seen.max(), np.count_nonzero(seen>1)/np.count_nonzero(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--cook',type=Path)
    args = parser.parse_args()
    alpha = check_maps(args.out/'publish/Textures')
    models = json.loads((args.out/'models.json').read_text())
    assert models.keys() == FRAMES.keys()
    for key,model in models.items():
        mesh = model['meshes'][0]
        verts = np.array(mesh['vertices'])
        pitch = check_pitch(key,verts[:,:2],verts[:,12:14],mesh['triangles'])
        peak,fraction = coverage(mesh,alpha)
        print(f'{key} pitch {pitch}, peak {peak} uses, {fraction:.1%} of sampled opaque texels reused')
    if args.cook:
        names = {p.name for p in (args.cook/'BLPs/SHARED_DATA').iterdir()}
        assert {f'TEXTURE_{ATLAS}_{k}' for k in 'BH'} <= names
        legacy = [n for n in names if 'CSC_' in n and ('Cobbles' in n or 'Garden_Path' in n)]
        assert not legacy, legacy
        print('Cooked shared pair present, no separate CSC cobble or garden path maps')


if __name__ == '__main__':
    main()
