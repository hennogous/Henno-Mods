"""Stage the Tailor pair independently of the installed assemblies."""
from copy import deepcopy
import sys, json, shutil
from math import radians
from pathlib import Path
from model import A, ROOT, ANGLE, rot
sys.path.insert(0,str(Path(__file__).resolve().parent))
from native import ex
from check_standard import patch, MOD
from sacristan import CART,POS

HERE=Path(__file__).resolve().parent
T='CSC_TAILORS_Textile_Workshop'
SHELL=A+'_CON+PIL'
PAINT=A+'_Paint'

def point(ref, label, owner, pos, yaw=0, scale=1, asset=None):
    item=deepcopy(ref)
    for k,v in zip("xyz",pos):
        item.find("m_position/"+k).text=f"{v/10:.8f}"
    item.find("m_orientation/z").text=f"{-radians(yaw):.8f}"
    item.find("m_scale").text=str(scale)
    for k in ("m_ModelInstanceName","m_BoneName"):
        ex.set_text(item,k,owner)
    ex.set_text(item,"m_Name",label)
    if asset:
        item.find(".//m_EntryName").set("text",asset)
    return item



def build(w):
    revised=(w/'site.json').exists()
    angle=15 if revised else ANGLE
    def world(pos):return ROOT+rot(angle)@pos
    out=w/'publish'
    for folder in ('Assets','Textures','Geometries','Materials','XLPs'):
        (out/folder).mkdir(exist_ok=True,parents=True)
    source=w/'export'
    for p in (source/'Geometries').glob('*.*'):
        shutil.copy2(p,out/'Geometries')
    for p in (w/'Textures').glob('*.*'):
        if 'BAKERS' not in p.name and p.suffix in ('.dds','.tex'):shutil.copy2(p,out/'Textures')
    (w/'Service/Textures').mkdir(exist_ok=True)
    patch(w/'Service','B','CSC_TAILORS_Alt_B','CSC_TAILORS_Alt_B')
    for p in (w/'Service/Textures').glob('*.*'):shutil.copy2(p,out/'Textures')
    data={d['asset_id']:d for d in json.loads((source/'models.json').read_text())}
    poses=json.loads((w/'placements.json').read_text())
    kiosk=A+'_Kiosk'
    guild=kiosk in poses
    canted=False
    spec=json.loads((HERE/'profile.json').read_text())
    spec.update(wear='CSC_ALL_Stage_3_Cobble_Decals',
        wear_states=['Worked','Unworked','Pillaged','Construction','Unbuilt'],
        delivery=CART,road_position=POS[:3],attached_wear={'CSC_ALL_Organic_Patch_S':2},
        debris={},prop_debris={})
    def save(ast,name):
        ex.set_text(ast,'m_Name',name)
        ex.set_text(ast,'m_Description','Tailor • '+('Sacristan' if name.endswith('_2') else name))
        ex.write_xml(out/'Assets'/(name+'.ast'),ast)
    if revised:
        canted=json.loads((w/'site.json').read_text()).get('canted_bay')
        probes='probes16.json' if canted else ('probes15.json' if guild else 'probes13.json')
        spec.update(json.loads((HERE/probes).read_text()))
        if canted:
            spec['props'][kiosk]=1
        apron=json.loads((source/'court.json').read_text())
        spec.update(wear=apron['asset_id'],road_position=poses[CART][:3])
        cobble=ex.model_instance(apron,{'Surface':A+'_Cobbles'},ex.STATES)
        shutil.copy2(w/'Materials'/(A+'_Cobbles.mtl'),out/'Materials')
    else:
        # Early pairs used the kit's square paving. Preserve just its five
        # state bindings here so these studies need no retired AST in the mod.
        cobble=ex.read_xml(HERE/'kit_cobbles.xml')
        sources=Path.home()/'Desktop/Working Files/3D Art/Decals/CSC_ALL_Decals/Sources'
        for folder,pattern in [('Geometries',spec['wear']+'.*'),
                               ('Materials','CSC_ALL_Stage_3_Cobbles_Sq.mtl'),
                               ('Textures','CSC_ALL_Stage_3_Cobbles_Sq_*.*')]:
            files=list((sources/folder).glob(pattern))
            if not files:
                raise FileNotFoundError(sources/folder/pattern)
            for path in files:
                shutil.copy2(path,out/folder)
    for suffix in ('','_2'):
        mat=ex.read_xml(MOD/'Materials'/(T+'_Paint'+suffix+'.mtl'))
        ex.set_text(mat,'m_Name',PAINT+suffix)
        ex.write_xml(out/'Materials'/(PAINT+suffix+'.mtl'),mat)
        master=ex.read_xml(MOD/'Assets'/(T+'.ast'))
        pts=master.find(ex.POINTS)
        refs=list(pts)
        pts.clear()
        # Worked wisp inside the flue and screened smoke in the damaged shop.
        flue=[7,19,92.15 if guild else 96.4] if revised else [-42,18,96.2]
        pts.append(point(refs[0],'CSC_Chimney',A,world(flue),scale=.56 if guild else .7))
        pts.append(point(refs[1],'newAttachmentPoint_1',SHELL,world([-18,3,44] if revised else [4,-6,32])))
        debris=[('Loft',-22,5,89.465,.79),('Store',-43,-16,-.535,.55),
                ('Shop',36,-9,89.465,.72),('Rake',-28,-26,-.535,.49)] if revised else [
                ('Loft',-27,-9,89.465,.94),('Sewing',5,-18,-.535,.78),
                ('Shop',36,4,89.465,.72),('Flight',-38,-41,-.535,.51)]
        for label,x,y,ang,scale in debris:
            p=world((x,y,.15))
            pts.append(point(refs[2],'Debris_'+label,SHELL,p,ang+angle,scale))
            spec['debris'][label]=[float(p[0]),float(p[1]),scale,ang+angle]
        for label,prop,x,y,z,yaw,scale in [
            ('Cutting_Table','CSC_ALL_Workbench_Wide',15,-49,.22,-3,1.1),
            ('Under_Stair','CSC_ALL_Barrel_Classical_Worked',-36.4,-19.4,.24,0,.47),
            ('Orders','DIS_COM_Crate',-5,-19,.05,6,.44),
            ('Cotton','CSC_TAILORS_Basket',5,-19,.28,25,.205),
            ('Wear_Fitting','CSC_ALL_Organic_Patch_S',-21,-36,.14,24,.56),
            ('Wear_Stair','CSC_ALL_Organic_Patch_S',-38,-56,.14,2,.48)]:
            ref=next(p for p in refs if p.find(".//m_EntryName[@text='DIS_COM_Crate']") is not None) if prop=='DIS_COM_Crate' else refs[6]
            if revised:
                x,y={'Under_Stair':(-52,-15.735),'Orders':(-42,-15.735),'Cotton':(-35,-21.4),
                     'Wear_Fitting':(-40,-39),'Wear_Stair':(34,-32)}.get(label,(x,y))
            pts.append(point(ref,label,A,world([x,y,z]),angle+yaw,scale,prop))
        for name,(x,y,z,yaw) in poses.items():
            # One kiosk mesh, two painted assets with identical AE pivots.
            # Only the loaded cart is exclusive to the Sacristan.
            stall=canted and name==kiosk
            child_name=name+suffix if stall else name
            exclusive=name==CART or (name==kiosk and not stall)
            if exclusive and not suffix:continue
            if not suffix or exclusive or stall:
                child=ex.read_xml(MOD/'Assets'/(T+'_Loom.ast'))
                cp=child.find(ex.POINTS)
                cp.clear()
                if not exclusive and not stall:
                    label=name.split('_')[-1]
                    size=.34 if label=='Cutting' else .23
                    cp.append(point(refs[2],'Debris_'+label,name,[0,0,.16],89.465,size))
                    spec['prop_debris'][name]={label:[0,0,size,89.465]}
                cm=child.find(ex.MODELS)
                cm.clear()
                group=ex.model_instance(data[name],{'Surface':PAINT+suffix},['Worked'] if exclusive else ['Worked','Unworked'])
                for flag in group.findall(".//m_ParamName[@text='EmissiveEnabled']/../m_bValue"):flag.text='false'
                cm.append(group)
                save(child,child_name)
            pts.append(point(refs[6],name.split('_')[-1],A,[x,y,z],yaw,1,child_name))
        models=master.find(ex.MODELS)
        standing,shell=list(models)
        for obj in models:
            for tag in ('m_GeoName','m_Name'):
                ex.set_text(obj,tag,obj.find(tag).get('text').replace(T,A))
            groups=obj.find('m_GroupStates')
            for g in list(groups):
                mesh=g.find('m_MeshName').get('text')
                if mesh.startswith('Terrace'):
                    groups.remove(g)
                    continue
                new={T+'_Mesh':'Standing',T+'_Shell':SHELL.replace('_CON+PIL','_Shell'),
                     'WorkshopStock':'TailorStock','WorkshopBreakage':'TailorBreakage'}.get(mesh,mesh)
                ex.set_text(g,'m_MeshName',new)
                for e in g.iter('m_ObjectName'):
                    if e.get('text')==T+'_Paint':e.set('text',PAINT+suffix)
        models.append(deepcopy(cobble))
        save(master,A+suffix)
    (out/(A+'.json')).write_text(json.dumps(spec,indent=2)+'\n')
    xlp=MOD/'XLPs/CSC_Tilebases.xlp'
    raw=xlp.read_bytes()
    for name in sorted(p.stem for p in (out/'Assets').glob('*.ast')):
        if ('m_EntryID text="'+name+'"').encode() in raw:continue
        row=f'\t\t<Element>\r\n\t\t\t<m_EntryID text="{name}"/>\r\n\t\t\t<m_ObjectName text="{name}"/>\r\n\t\t</Element>\r\n'
        raw=raw.replace(b'\t</m_Entries>',row.encode()+b'\t</m_Entries>')
    (out/'XLPs'/xlp.name).write_bytes(raw)
    assert CART in raw.decode('utf-8-sig')

if __name__=='__main__':build(Path(sys.argv[1]).resolve())
