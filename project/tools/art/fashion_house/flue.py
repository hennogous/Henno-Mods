"""Staged timeline/socket XML and a separate Blender-only plume proxy."""
from pathlib import Path
import xml.etree.ElementTree as ET
import json

def stage(out,standing,position):
    # Borrow the two established timeline bindings and permanent points.
    source=Path(__file__).resolve().parents[4]/'Civ Supply Chains/Assets/CSC_TAILORS_Tailor.ast'
    root=ET.parse(source).find('m_BehaviorData/m_behaviorDataSets')
    points=root.find('m_attachmentPoints/m_Points')
    for p in list(points)[2:]:
        points.remove(p)
    for p,owner,xyz in zip(points,[standing,standing+'_CON+PIL'],[position(-4,38,112.58),position(-15,24,39)]):
        for tag in ('m_BoneName','m_ModelInstanceName'):
            p.find(tag).set('text',owner)
        for tag,val in zip('xyz',xyz):
            p.find('m_position/'+tag).text=f'{val/10:.8f}'
    worked=root.find("m_timelines/m_Timelines/Element")
    fx=worked.findall('m_Triggers/Element')
    socket=points[0].find('m_Name').get('text')
    assert worked.find('m_Name').get('text')=='WORKED_A' and len(fx)==1
    assert fx[0].find('m_AttachmentPointName').get('text')==socket=='CSC_Chimney'
    assert fx[0].find('m_FXName').get('text')=='FXm_Chimney_Smoke_Sml_01'
    points[0].find('m_scale').text='0.560000'
    bundle=ET.Element('effects')
    for tag in ('m_timelineBindings','m_timelines','m_attachmentPoints'):
        bundle.append(root.find(tag))
    for variant in ('Standard','Service'):
        ET.ElementTree(bundle).write(out/variant/'effects.xml',encoding='utf-8',xml_declaration=True)

def preview(out,collection):
    import bpy
    from mathutils import Vector
    fx=ET.parse(out/'effects.xml')
    socket=fx.find('.//m_Points/Element')
    p=bpy.data.objects.new('CSC_Chimney',None)
    collection.objects.link(p)
    p.location=Vector([10*float(socket.findtext('m_position/'+tag)) for tag in 'xyz'])
    p.empty_display_size=2
    p['FX']=fx.find('.//m_FXName').get('text')
    p['FX_scale']=float(socket.findtext('m_scale'))
    p['timeline']='WORKED_A'
    # Review volume only. The native timeline plays the small Firaxis effect.
    clouds=[]
    for i,(x,y,z,r,h,d) in enumerate([(0,0,3,2.4,5,.155),(1,0,8,3.8,6,.10),(4,1,13,5.2,7,.068),
                                        (8,.6,19,6,8,.045),(11,0,25,7,8,.024),(15,-1,30,8,8,.012)]):
        mat=bpy.data.materials.new('Wisp review '+str(i))
        mat.use_nodes=True
        t=mat.node_tree
        t.nodes.clear()
        q=t.nodes.new
        coord=q('ShaderNodeTexCoord')
        distance=q('ShaderNodeVectorMath')
        distance.operation='DISTANCE'
        distance.inputs[1].default_value=(.5,.5,.5)
        fade=q('ShaderNodeMapRange')
        fade.interpolation_type='SMOOTHERSTEP'
        fade.inputs[2].default_value=.5
        fade.inputs[3].default_value=d
        fade.inputs[4].default_value=0
        vol=q('ShaderNodeVolumeScatter')
        vol.inputs[0].default_value=(.92,.88,.84,1)
        t.links.new(coord.outputs['Generated'],distance.inputs[0])
        t.links.new(distance.outputs['Value'],fade.inputs[0])
        t.links.new(fade.outputs[0],vol.inputs['Density'])
        t.links.new(vol.outputs[0],q('ShaderNodeOutputMaterial').inputs['Volume'])
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2)
        o=bpy.context.object
        for c in list(o.users_collection):c.objects.unlink(o)
        collection.objects.link(o)
        o.name='Review only | plume '+str(i)
        o['review_only']=True
        o.parent=p
        o.location=(x,y,z)
        o.scale=(r,r,h)
        o.display_type='WIRE'
        o.visible_shadow=False
        o.data.materials.append(mat)
        clouds.append(o)
    return clouds
