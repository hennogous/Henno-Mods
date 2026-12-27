"""Apply a placement change to the four district-space Workshop masters only.
Run in Blender with -- GALLERY29_STANDARD OUTPUT. Verify with masters.py OUTPUT verify.
The three attachment meshes remain in their original local space.
"""
from pathlib import Path
import math
import json
import shutil
import sys
import bpy
from mathutils import Matrix, Vector

source,target=map(Path,sys.argv[sys.argv.index('--')+1:])
site=json.loads((target/'placement.json').read_text())
pivot=Vector(site['origin'])
degrees=site['yaw']-48
rotation=Matrix.Rotation(math.radians(degrees),4,'Z')
transform=Matrix.Translation(pivot)@rotation@Matrix.Translation(-pivot)
folder=target/'Masters'
folder.mkdir(exist_ok=True)
shutil.copytree(source/'maps',target/'maps',dirs_exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
for path in sorted((source/'Masters').glob('*.blend')):
    if path.stem.endswith(('_Cart','_Rack','_Loom')):
        shutil.copy2(path,folder/path.name)
        continue
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    obj,=[o for o in bpy.context.scene.objects if o.type=='MESH']
    m=obj.data
    normals=[rotation.to_3x3()@n.vector for n in m.corner_normals]
    m.transform(transform)
    m.normals_split_custom_set(normals)
    m.update()
    camera=bpy.context.scene.camera
    camera.location=transform@camera.location
    camera.rotation_euler=(rotation@camera.rotation_euler.to_matrix().to_4x4()).to_euler()
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/path.name),compress=True,relative_remap=False)