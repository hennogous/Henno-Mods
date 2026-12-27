"""Rebuild just the coach AO cell and scale the paired wardrobe from Pair-10.

python coach_stage.py <revision-03> <r047> <new atlas stage> <Pair-10>
"""
import json
from pathlib import Path
import shutil
import sys
import subprocess
import numpy as np
from PIL import Image

tools=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(tools/'blender'),str(tools/'blender/scene_export')]
import export_scene as ex

COACH='CSC_TAILORS_Fashion_Coach'
WARDROBE='CSC_TAILORS_Fashion_House_Wardrobe'
AO='CSC_Props_Shared_01_AO'


def stage(out, old, atlas, pair):
    shutil.copytree(old,atlas)
    source=atlas/'atlas/sources'
    raw=out/'coach-raw-AO1024x512.png'
    shutil.copyfile(raw,source/(COACH+'_RawAO1024x512.png'))
    small=Image.open(raw).convert('RGB').resize((256,128),Image.Resampling.LANCZOS)
    small.save(source/(COACH+'_AO256x128.png'))
    subprocess.run([sys.executable,atlas/'scripts/pack_quarter_ao.py',atlas],check=True)
    sheet=atlas/'textures'/(AO+'.png')
    before=np.array(Image.open(old/'textures'/sheet.name).convert('L'))
    after=np.array(Image.open(sheet).convert('L'))
    before[896:1024,1280:1536]=np.asarray(small.convert('L'))
    assert np.array_equal(before,after)
    shutil.copyfile(sheet,out/'textures'/sheet.name)
    # Copy the game's valid R8 header. Rebuild only the mip footprint of the
    # allocated cell, including the final levels shared with adjacent cells.
    src=tools.parents[1]/'Civ Supply Chains/Textures'/(AO+'.dds')
    raw=bytearray(src.read_bytes())
    spec=dict(format='R8_UNORM',size=[2048,2048],slot='AO')
    ex.validate_dds(src,spec)
    offset=128
    for level in range(12):
        n=2048>>level
        mip=np.frombuffer(raw,'uint8',n*n,offset).reshape(n,n)
        if level==0:
            assert np.array_equal(mip,np.array(Image.open(old/'textures'/sheet.name).convert('L')))
        if level<=7:
            x,y=1280>>level,896>>level
            mip[y:y+(128>>level),x:x+(256>>level)]=np.asarray(
                small.convert('L').resize((256>>level,128>>level),Image.Resampling.LANCZOS))
        else:
            x,y=1280>>level,896>>level
            mip[y,x]=round(previous[2*y:2*y+2,2*x:2*x+2].mean())
        previous=mip
        offset+=n*n
    assert offset==len(raw)
    (out/src.name).write_bytes(raw)
    ex.validate_dds(out/src.name,spec)
    data=json.loads((pair/'Service/models.json').read_text())
    model=next(m for m in data if m['asset_id']==WARDROBE)
    scale=json.loads((pair/'Service/placements.json').read_text())[WARDROBE][-1]
    assert abs(scale-1.681271)<1e-6
    for v in model['meshes'][0]['vertices']:
        v[:3]=[x*scale for x in v[:3]]
    ex.write_cn6(out/(WARDROBE+'.cn6'),model)


if __name__=='__main__':
    stage(*map(Path,sys.argv[1:]))
