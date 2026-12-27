"""Pack existing painted pavers and their matched height maps, without repainting."""
import hashlib
import json
from pathlib import Path
import struct
import numpy as np
from PIL import Image
from scipy import ndimage
from layout import ATLAS, corner, EDGE_SPLIT

# The seven original pairs are authoring inputs. Only the packed pair ships.
SOURCES_ROOT = Path.home() / "Desktop/Working Files/3D Art/Decals/CSC_ALL_Decals/Sources"
SOURCES = ['CSC_ALL_Stage_3_Cobbles_Sq','CSC_ALL_Stage_3_Cobbles_02',
           'CSC_TAILORS_Tailor_Cobbles','CSC_ALL_Stage_4_Cobbles','CSC_ALL_Stage_4_Garden_Path',
           'CSC_APOTHECARIES_Alchemist_Cobbles']
NAMES = ['square','running','exposed edges','rings','limestone','steps A','steps B',
         'road corner L','road corner R']


def source(root, name, channel, manifest):
    path=root/'Textures'/f'{name}_{channel}.dds'
    data=path.read_bytes()
    manifest[path.name]=hashlib.sha256(data).hexdigest()
    h,w=struct.unpack_from('<II',data,12)
    assert data[:4]==b'DDS ' and struct.unpack_from('<5I',data,88)==(32,255,65280,16711680,4278190080)
    return np.frombuffer(data,'u1',w*h*4,128).reshape(h,w,4)


def edge_pair(root, manifest):
    """Pack two existing painted verges, solid sides out and soil towards the centre."""
    def crop(name, rows, cols):
        b,h = [source(root,name,c,manifest)[rows,cols] for c in 'BH']
        return np.dstack((b,np.clip(h[:,:,0],90,99)))

    # Keep whole staggered ends from the Stage 3 paintings. Both edges face
    # into the slot, so a minified sample never wraps into the other paving.
    rect = crop(SOURCES[1],slice(735,1195),slice(89,899))[:,::-1]
    square = crop(SOURCES[0],slice(1039,1559),slice(1689,1949))[:,::-1]
    # Register the Alchemist's painted soil fringe to the outside of each
    # stone mask. Sample the colour, falloff and height together. The final
    # column of the source is transparent. No change to the interior paint.
    soil = crop(SOURCES[-1],slice(230,414),slice(968,991))
    def verge(strip, soil_width, width):
        alpha = strip[:,:,3]
        distance = ndimage.distance_transform_edt(alpha < 128)
        column = np.clip(np.rint((distance-1)*21/soil_width).astype(int),0,soil.shape[1]-1)
        row = np.arange(len(strip))*len(soil)//len(strip)
        fringe = soil[row[:,None],column]
        painted = np.where((alpha>=128)[:,:,None],strip,fringe)
        return resize(painted,(width,320))

    # Leave transparent guard texels on both sides of the internal seam.
    return np.concatenate((verge(rect,32,EDGE_SPLIT),
                           verge(square,18,320-EDGE_SPLIT)),axis=1)


def patches(root, manifest):
    for i,name in enumerate(SOURCES):
        b,h=[source(root,name,c,manifest) for c in 'BH']
        # The old square donor disagrees at a few edge texels outside the
        # crop. Use colour alpha for both outputs, check the selected region.
        area=np.s_[779:1403,675:1299] if i==0 else np.s_[:,:]
        assert np.array_equal(b[area][:,:,3],h[area][:,:,3])
        # Do not amplify the relief when sharing the same decal shader.
        both=np.dstack((b,np.clip(h[:,:,0],90,99)))
        if i==0:
            yield both[779:1403,675:1299]
        elif i==1:
            # One running field. The other cell holds both edge profiles.
            yield both[781:1241,449:1169]
            yield edge_pair(root,manifest)
        elif i==2:
            yield both
        elif i==3:
            # Undo the old 30-degree alignment before isolating five by eight setts.
            raw=np.stack([np.asarray(Image.fromarray(a).rotate(30,Image.Resampling.BICUBIC))
                          for a in both.transpose(2,0,1)],axis=2)
            yield raw[169:301,166:331]
        elif i==4:
            # Group the artist's original alpha islands into two reusable runs.
            # Nearest-island assignment keeps antialiasing on slanted edges.
            labels,_=ndimage.label(b[:,:,3]>100)
            nearest=ndimage.distance_transform_edt(labels==0,return_distances=False,return_indices=True)
            owners=labels[tuple(nearest)]
            for left,top,pts in [(146,0,[(215,35),(189,77),(275,80),(243,117)]),
                                 (183,136,[(238,161),(224,202),(303,196),(277,247)])]:
                ids=[labels[y,x] for x,y in pts]
                assert len(set(ids))==4 and min(ids)>0
                crop=both.copy()
                crop[~np.isin(owners,ids),3]=0
                yield crop[top:top+(148 if top==0 else 138),left:left+176]
        else:
            # Reuse the painted bevels of the return instead of tracing
            # every outer stone with its own vertices.
            yield both[437:667,22:472]
            yield both[437:667,562:1012]


def mip_cells(cells, level):
    # Filter each live block before extending the gutters. Use independent
    # tiles through mip 8, after which nine regions cannot be represented.
    width=1024>>level
    result=np.zeros((width,width,5),np.uint8)
    result[:,:,4]=90
    if width<4:
        raise ValueError('Use the preceding mip for the final 2x2 and 1x1 levels')
    edges=np.rint(np.array([0,342,682,1024])*width/1024).astype(int)
    for i,cell in enumerate(cells):
        x,y=i%3,i//3
        start=corner(i)
        lo=np.maximum([edges[x],edges[y]],np.floor(start/2**level+.5).astype(int))
        hi=np.minimum([edges[x+1],edges[y+1]],np.floor((start+320)/2**level+.5).astype(int))
        hi=np.maximum(hi,lo+1)
        tile=resize(cell,tuple(hi-lo))
        # Butt-jointed paving repeats across the guard band. Isolated shapes
        # have a transparent perimeter so their silhouettes can never wrap.
        pad=((lo[1]-edges[y],edges[y+1]-hi[1]),(lo[0]-edges[x],edges[x+1]-hi[0]),(0,0))
        result[edges[y]:edges[y+1],edges[x]:edges[x+1]]=np.pad(
            tile,pad,mode='wrap' if i in (0,1,4) else 'edge')
    return result


def resize(cell, size):
    if cell.shape[:2]==size[::-1]:
        return cell.copy()
    method=Image.Resampling.LANCZOS if min(size)>=320 else Image.Resampling.BOX
    rgba=np.array(Image.fromarray(cell[:,:,:4]).resize(size,method))
    height=np.array(Image.fromarray(cell[:,:,4]).resize(size,method)).clip(90,99)
    return np.dstack((rgba,height))


def build(root,out):
    d=out/'publish/Textures'
    d.mkdir(parents=True,exist_ok=True)
    manifest={}
    cells=[resize(src,(320,320)) for src in patches(SOURCES_ROOT,manifest)]
    for i,cell in enumerate(cells):
        if i in (0,1,4):
            assert cell[:,:,3].min()>249,(i,cell[:,:,3].min())
        else:
            # Extend edge colours under transparent texels to prevent dark seams.
            # Low-alpha Lanczos ringing can have arbitrary RGB after
            # unpremultiplication. Dilate from stable painted colours only.
            cell[cell[:,:,3]<11,3]=0
            empty=cell[:,:,3]<64
            near=ndimage.distance_transform_edt(empty,return_distances=False,return_indices=True)
            cell[empty,:3]=cell[tuple(near)][:,:,:3][empty]
            cell[empty,4]=cell[tuple(near)][:,:,4][empty]
    assert len(cells)==len(NAMES)
    levels=[mip_cells(cells,n) for n in range(9)]
    for width in (2,1):
        levels.append(resize(levels[-1],(width,width)))
    for channel in 'BH':
        stem=ATLAS+'_'+channel
        donor=root/'Textures'/('CSC_ALL_Court_'+channel)
        ref=donor.with_suffix('.dds').read_bytes()
        with (d/(stem+'.dds')).open('wb') as fp:
            fp.write(ref[:128])
            for i,arr in enumerate(levels):
                pix=arr[:,:,:4] if channel=='B' else arr[:,:,[4,4,4,3]]
                if i==0:
                    Image.fromarray(pix).save(out/(stem+'.png'))
                fp.write(pix.tobytes())
        assert (d/(stem+'.dds')).stat().st_size==len(ref)
        (d/(stem+'.tex')).write_bytes(donor.with_suffix('.tex').read_bytes().replace(b'CSC_ALL_Court',ATLAS.encode()))
    mat=root/'Materials/CSC_ALL_Court.mtl'
    (d.parent/'Materials').mkdir(exist_ok=True)
    (d.parent/'Materials'/(ATLAS+'.mtl')).write_bytes(mat.read_bytes().replace(b'CSC_ALL_Court',ATLAS.encode()))
    (out/'donors.json').write_text(json.dumps(manifest,indent=2))
