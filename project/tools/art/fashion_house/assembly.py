"""Stage AST, attachment transforms and TileBase XLP for review without live edits."""
from copy import deepcopy
from math import degrees, radians
from pathlib import Path
import sys, json
import numpy as np
from scipy.spatial.transform import Rotation
from native_pair import A, mod, ex, here, renderer
from audit_hero import bases
from court import coach_sites

T = 'CSC_TAILORS_Tailor'
COACH = 'CSC_TAILORS_Fashion_Coach'
LOADED = A+'_Loaded_Coach'
SHELL = A+'_CON+PIL'
PAINT = A+'_Paint'


def point(ref, label, owner, xyz, yaw=0, scale=1, asset=None, tilt=(0,0)):
    p = deepcopy(ref)
    for k,v,r in zip('xyz',xyz,(*tilt,-radians(yaw))):
        p.find('m_position/'+k).text = f'{v/10:.9f}'
        p.find('m_orientation/'+k).text = f'{r:.9f}'
    p.find('m_scale').text = f'{scale:.9f}'
    for key in ('m_ModelInstanceName','m_BoneName'):
        ex.set_text(p,key,owner)
    ex.set_text(p,'m_Name',label)
    if asset:
        p.find('.//m_EntryName').set('text',asset)
    return p


def plants(snapshot, refs, poses, canopy):
    # The source arbor was mirrored. Its structural mesh has that mirror baked
    # in. Keep leaf centres and growth axes, using a right-handed local basis
    # and positive uniform scale for shared assets on AE sockets.
    x,y,z,yaw,_ = poses[A+'_Arbor']
    inv = Rotation.from_euler('z',-yaw,degrees=True).as_matrix()
    for i,(name,record) in enumerate(snapshot['objects'].items()):
        asset = record['asset']
        if not asset or asset==A or name.startswith('Arbour |')!=canopy:
            continue
        t = np.array(record['matrix'])
        a, pos = t[:3,:3], t[:3,3]
        owner = A
        if canopy:
            owner += '_Arbor'
            a = inv @ a @ np.diag([-1.,1.,1.])
            pos = inv @ (pos-[x,y,z])
        scale = np.linalg.det(a)**(1/3)
        assert scale>0
        rot = Rotation.from_matrix(a/scale)
        assert np.allclose(rot.as_matrix()*scale,a,atol=.0013)
        rx,ry,rz = rot.as_euler('xyz')
        ref = refs[asset]
        label = name.split(' | ')[-1] if canopy else f'Hedge_{i:02d}'
        yield point(ref,label,owner,pos,degrees(rz),scale,plant_name(asset),(rx,ry))


def plant_name(asset):
    return 'CSC_TAILORS_Fitting_'+asset.replace('CSC_ALL_','').replace('-','_')


def stage(job):
    out = job/'export'
    folder = out/'Assets'
    data = {a['asset_id']:a for a in json.loads((job/'Service/models.json').read_text())}
    poses = json.loads((job/'Service/placements.json').read_text())
    snapshot = json.loads((job/'approved.json').read_text())
    spec = json.loads((here/'profile.json').read_text())
    spec.update(wear='CSC_ALL_Stage_4_Garden_Path',delivery=LOADED,road_position=poses[A+'_Wardrobe'][:3],
                debris={},prop_debris={},props={},wear_states=[])
    def read(name):
        return ex.read_xml(mod/'Assets'/(name+'.ast'))
    def save(ast,name):
        ex.set_text(ast,'m_Name',name)
        ex.set_text(ast,'m_Description','Fashion House • '+name)
        ex.write_xml(folder/(name+'.ast'),ast)
    old = read(A+'_2')
    refs = {p.find('.//m_EntryName').get('text'):p for p in old.find(ex.POINTS) if p.find('.//m_EntryName') is not None}
    path = next(g for g in read(A).find(ex.MODELS) if g.find('m_GeoName').get('text')==spec['wear'])
    for row in path.find('m_GroupStates'):
        if row.find(".//m_ParamName[@text='Visible']/../m_bValue").text=='true':
            spec['wear_states'].append(row.find('m_StateName').get('text'))
    donor = read(T)
    points = list(donor.find(ex.POINTS))
    debris, prop = points[2], points[6]
    # The original garden variants carry automatic burnt models and decals,
    # including floating debris if a shrub is a flower high on the arbor.
    # Reference only the original live geometry in state-limited TileBases.
    for source in sorted({p['asset'] for p in snapshot['objects'].values()}-{None,A}):
        # Older arbor snapshots label the Pantry bush by its retired CSC wrapper.
        donor = 'PantanalTreeBushA' if source == 'CSC_ALL_Leafy_Bush' else source
        origin = mod if donor.startswith('CSC_') else renderer.DEFAULT_SDK/'Civ6/pantry'
        original = bases.xml(origin/'Assets'/(donor+'.ast'))
        live = [g for g in bases.models(original) if 'Worked' in bases.visible(g)]
        assert len(live)==1
        child = read('CSC_TAILORS_Textile_Workshop_Loom')
        child.find(ex.POINTS).clear()
        groups = child.find(ex.MODELS)
        groups.clear()
        group = live[0]
        for row in group.find('m_GroupStates'):
            if bases.text(row,'m_StateName') not in ('Worked','Unworked'):
                bases.field(row,'Visible').find('m_bValue').text='false'
        groups.append(group)
        save(child,plant_name(source))
        refs[source] = prop
    for name in poses:
        load = name.endswith('_Wardrobe')
        child = read(COACH if load else 'CSC_TAILORS_Textile_Workshop_Loom')
        groups = child.find(ex.MODELS)
        cp = child.find(ex.POINTS)
        if not load:
            groups.clear()
            cp.clear()
            label = name.split('_')[-1]
            scale = dict(Arbor=.39,Gown=.25,Mirror=.19,Screen=.31,Coat=.21)[label]
            cp.append(point(debris,'Debris_'+label,name,[0,0,.16],89.465,scale))
            spec['prop_debris'][name] = {label:[0,0,scale,89.465]}
            spec['props'][name] = 1
            if label=='Arbor':
                cp.extend(plants(snapshot,refs,poses,True))
                assert len(cp)==17
        group = ex.model_instance(data[name],{'Surface':PAINT+('_2' if load else '')},['Worked','Unworked'])
        for flag in group.findall(".//m_ParamName[@text='EmissiveEnabled']/../m_bValue"):
            flag.text = 'false'
        groups.append(group)
        save(child,LOADED if load else name)
    for suffix,variant in [('','Standard'),('_2','Service')]:
        master = deepcopy(donor)
        behavior = master.find('m_BehaviorData/m_behaviorDataSets')
        effects = ex.read_xml(job/variant/'effects.xml')
        for part in effects:
            oldpart = behavior.find(part.tag)
            index = list(behavior).index(oldpart)
            behavior.remove(oldpart)
            behavior.insert(index,deepcopy(part))
        pts = master.find(ex.POINTS)
        for label,x,y,angle,size in [('Arcade',-39,-42,9,.48),('Garden',27,-16,-34,.43),
                                     ('Loft',-23,22,0,.73),('Return',26,27,84,.42)]:
            p = np.array(spec['origin'])+Rotation.from_euler('z',spec['yaw'],degrees=True).apply([x,y,.15])
            ang = angle+spec['yaw']-.535
            pts.append(point(debris,'Debris_'+label,SHELL,p,ang,size))
            spec['debris'][label] = [*p[:2],size,ang]
        for name,(x,y,z,yaw,s) in poses.items():
            if name.endswith('_Wardrobe'):
                continue
            pts.append(point(prop,name.split('_')[-1],A,[x,y,z],yaw,s,name))
        hedge = list(plants(snapshot,refs,poses,False))
        assert len(hedge)==20
        pts.extend(hedge)
        if not suffix:
            for p in hedge:
                name = p.find('.//m_EntryName').get('text')
                spec['props'][name] = spec['props'].get(name,0)+1
        if suffix:
            for i,coach in enumerate(coach_sites(job.parent)):
                p = np.array(coach['position'])*10
                yaw = -degrees(coach['rotation'][2])
                if i:
                    assert np.allclose([*p,yaw,coach['scale']],poses[A+'_Wardrobe'])
                if not i:
                    spec['service_additions'] = {COACH:[*p,coach['rotation'][2]]}
                pts.append(point(prop,'Coach_'+str(i),A,p,yaw,coach['scale'],LOADED if i else COACH))
        models = master.find(ex.MODELS)
        models.remove(models[2])
        for obj in models:
            for tag in ('m_GeoName','m_Name'):
                ex.set_text(obj,tag,obj.find(tag).get('text').replace(T,A))
            for row in obj.find('m_GroupStates'):
                mesh = row.find('m_MeshName').get('text')
                new = {'Standing':A,T+'_Shell':A+'_Shell','TailorStock':'FashionStock',
                       'TailorBreakage':'FashionBreakage','Scaffolding':'Scaffolding'}[mesh]
                ex.set_text(row,'m_MeshName',new)
                ex.set_text(row,'m_GroupName','Surface')
                row.find(".//m_ParamName[@text='Material']/../m_ObjectName").set('text',PAINT+suffix)
        models.append(deepcopy(path))
        save(master,A+suffix)
    (out/(A+'.json')).write_text(json.dumps(spec,indent=2)+'\n')
    xlp = mod/'XLPs/CSC_Tilebases.xlp'
    raw = xlp.read_bytes()
    for name in sorted(p.stem for p in folder.glob('*.ast')):
        entry = ('m_EntryID text="'+name+'"').encode()
        if entry not in raw:
            row = f'\t\t<Element>\r\n\t\t\t<m_EntryID text="{name}"/>\r\n\t\t\t<m_ObjectName text="{name}"/>\r\n\t\t</Element>\r\n'
            raw = raw.replace(b'\t</m_Entries>',row.encode()+b'\t</m_Entries>')
        assert raw.count(entry)==1
    (out/'XLPs').mkdir(exist_ok=True)
    (out/'XLPs'/xlp.name).write_bytes(raw)
    print('Staged',len(list(folder.glob('*.ast'))),'assets. Path:',spec['wear_states'])

if __name__=='__main__':
    stage(Path(sys.argv[1]).resolve())
