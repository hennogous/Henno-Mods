"""Load the actual Service neighbourhood into a review-only collection."""
from pathlib import Path
from runpy import run_path
import json
import bpy
from mathutils import Matrix, Vector
from court import coach_sites

def install_context(pair, old, target):
    job=json.loads((pair.parent/'bases.json').read_text())
    job['output']=str(pair)
    inspector=run_path(str(Path(__file__).resolve().parents[2]/'blender/csc_model/references/render.py'))['Inspector']
    builder=inspector(job,'sv')
    for key in ('Classical_Base_06','Textile_Workshop_2','Tailor_2'):
        builder.assemble(job['roots']['CSC_TAILORS_'+key],Matrix.Identity(4),root=True)
    ct=bpy.data.collections.new('80 | Saved Quarter 06 • context only')
    scene=bpy.context.scene
    scene.collection.children.unlink(old)
    scene.collection.children.link(ct)
    ct.hide_viewport=True
    for i,o in enumerate(builder.objects):
        if o.active_material.get('card'):
            mat=o.matrix_world.copy()
            for v in o.data.vertices:
                p=mat@v.co
                p.z=.055+i*.0006
                v.co=mat.inverted()@p
            o.visible_shadow=False
        scene.collection.objects.unlink(o)
        ct.objects.link(o)
    offset=len(builder.objects)
    for i,p in enumerate(coach_sites(pair.parent)):
        t=Matrix.Translation(Vector(p['position'])*10)@Matrix.Rotation(-p['rotation'][2],4,'Z')@Matrix.Scale(p['scale'],4)
        builder.assemble(p['asset'],t,'Coach '+str(i))
    for o in builder.objects[offset:]:
        scene.collection.objects.unlink(o)
        target.objects.link(o)
    # Replicate the tint used for masks by the approved 04 review rig.
    tint=next(tuple(n.inputs[2].default_value) for o in old.objects if o.active_material and o.active_material.use_nodes for n in o.active_material.node_tree.nodes if n.label=='District tint • mask R')
    for mat in {o.active_material for o in builder.objects}:
        if not mat.use_nodes:continue
        t=mat.node_tree
        mask=t.nodes.get('TintMask')
        bs=t.nodes.get('Principled BSDF')
        if mask and bs:
            red=t.nodes.new('ShaderNodeSeparateColor')
            t.links.new(mask.outputs['Color'],red.inputs[0])
            dest=bs.inputs['Base Color']
            base=dest.links[0].from_socket
            mix=t.nodes.new('ShaderNodeMixRGB')
            mix.blend_type='MULTIPLY'
            mix.inputs[2].default_value=tint
            t.links.new(red.outputs['Red'],mix.inputs[0])
            t.links.new(base,mix.inputs[1])
            t.links.new(mix.outputs[0],dest)
        if mat.get('card') and bs:bs.inputs['Specular IOR Level'].default_value=0.
    return ct
