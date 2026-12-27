"""Gallery 31. Isolate the three existing sheaves from the artist-positioned loom."""
import json
from pathlib import Path
import sys
import numpy as np

A = 'CSC_TAILORS_Textile_Workshop'
LOOM = A+'_Loom'
FLAX = A+'_Flax'
PIVOT = np.array([-7.35,-35.4,0.])
HERE = Path(__file__).resolve().parent


def models(gallery):
    original = next(o for o in json.loads((gallery/'models.json').read_text()) if o['asset_id']==LOOM)
    mesh = original['meshes'][0]
    v = np.asarray(mesh['vertices'])
    f = np.asarray(mesh['triangles'])
    u,t = (v[:,12:14]*1024).T
    fibre = (u>224)&(u<288)&(t>272)&(t<400)
    assert len(v)==280 and fibre.sum()==60 and not np.ptp(fibre[f[:,:3]].astype(int),axis=1).any()
    # The Gallery 30 sheaves have distinct centres along X. Rotate them
    # rigidly to retain the weave, top caps, taper and tangent basis.
    groups = []
    # Confirm the three source rings remain independently indexed.
    for i in range(3):
        ids = np.where(fibre)[0][20*i:20*(i+1)]
        group = np.isin(np.arange(len(v)),ids)
        assert not np.ptp(group[f[:,:3]].astype(int),axis=1).any()
        assert abs(v[ids[15],0]-[-29,-24,-1][i])<.001
        groups.append(group)
    for i,mask in enumerate(groups):
        block = v[mask].copy()
        rx = np.radians([8.5,12.5,-8.5][i])
        ry = np.radians([0,2.4,-1.7][i])
        c,s = np.cos(rx),np.sin(rx)
        a,b = np.cos(ry),np.sin(ry)
        R = np.array([[a,0,b],[0,1,0],[-b,0,a]]) @ np.array([[1,0,0],[0,c,-s],[0,s,c]])
        for j in (0,3,6,9):
            block[:,j:j+3] = block[:,j:j+3] @ R.T
        # Two sheaves lean on the plaster. The last rests on the face of
        # the projecting shelter post, 3.2 units proud of the wall.
        block[:,0] += [-12.66,-7.43,-2.16][i]-block[15,0]
        block[:,1] += (-33.215 if i==2 else -30.015)-block[:,1].max()
        block[:,2] += -.32-block[:,2].min()
        print('Sheaf',i,block[:,:3].min(0),block[:,:3].max(0))
        block[:,:3] -= PIVOT
        v[mask] = block
    for name,mask in ((LOOM,~fibre),(FLAX,fibre)):
        triangles = f[mask[f[:,0]]].copy()
        triangles[:,:3] = (mask.cumsum()-1)[triangles[:,:3]]
        yield dict(original,asset_id=name,meshes=[dict(mesh,name=name,vertices=v[mask].tolist(),
                                                     triangles=triangles.tolist())])


def masters(gallery,out):
    import bpy
    from mathutils import Vector
    data = list(models(gallery))
    folder = out/'Masters'
    folder.mkdir(exist_ok=True,parents=True)
    (out/'models.json').write_text(json.dumps(data))
    for model in data:
        name = model['asset_id']
        mesh = model['meshes'][0]
        bpy.ops.wm.open_mainfile(filepath=str(gallery/'Masters'/(LOOM+'.blend')),load_ui=False,use_scripts=False)
        bpy.context.preferences.filepaths.save_version = 0
        obj = bpy.data.objects[LOOM]
        obj.name = name
        obj.parent.name = name+'.001'
        obj.parent.data.name = name
        obj['source'] = name+'.fgx'
        obj['source_asset_id'] = name
        mat = obj.active_material
        points = np.asarray(mesh['vertices'])
        geo = bpy.data.meshes.new(name)
        geo.from_pydata(points[:,:3].tolist(),[],[f[:3] for f in mesh['triangles']])
        geo.update()
        assert not geo.validate()
        obj.data = geo
        geo.materials.append(mat)
        for f in geo.polygons:
            f.use_smooth = True
        geo.normals_split_custom_set_from_vertices(points[:,3:6].tolist())
        for i in range(3):
            layer = geo.uv_layers.new(name='UV'+str(i+1))
            for loop in geo.loops:
                u,v = points[loop.vertex_index,12+i*2:14+i*2]
                layer.data[loop.index].uv = (u,1-v)
        geo.uv_layers.active_index = 0
        geo.uv_layers[0].active_render = True
        obj.vertex_groups.clear()
        obj.vertex_groups.new(name='Bone').add(list(range(len(points))),1.,'REPLACE')
        for node in mat.node_tree.nodes:
            if node.type=='TEX_IMAGE':
                import shutil
                (out/'maps').mkdir(exist_ok=True)
                src = gallery/'maps'/(node.label+'.png')
                shutil.copy2(src,out/'maps'/src.name)
                node.image.filepath = '//../maps/'+src.name
        for scene in bpy.data.scenes:
            scene['asset_id'] = name
            if scene.camera:
                scene.camera.location = Vector((points[:,:3].max(0)+points[:,:3].min(0))/2)+Vector((0,-1000,620))
                scene.camera.data.ortho_scale = np.linalg.norm(np.ptp(points[:,:3],axis=0))*1.12
        bpy.context.view_layer.update()
        bpy.ops.wm.save_as_mainfile(filepath=str(folder/(name+'.blend')),compress=True,relative_remap=False)


if __name__=='__main__' and '--' in sys.argv:
    masters(*map(Path,sys.argv[-2:]))
