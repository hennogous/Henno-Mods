"""Stage the approved Gallery 29 geometry at +20 CCW for Tailor 13.
Inputs are the reopened Gallery 29 masters (models.json), their original
profile and the approved pre-turn AE assets. Never apply the offset twice.
"""
import json
from pathlib import Path
import math
import shutil
import sys
import numpy as np
from native import ex, main as export
from workshop import rot

A='CSC_TAILORS_Textile_Workshop'
MOD=Path('Civ Supply Chains')
PROFILE=Path(__file__).resolve().parents[1]/'heroes'/(A+'.json')
ANGLE=20

def turn(src,out,baseline=None):
    out.mkdir(exist_ok=True,parents=True)
    # Once the project is at 68 degrees the saved migration inputs are the
    # only valid 48-degree source. An editable rebuild uses the new masters.
    original=baseline/'Civ Supply Chains' if baseline else MOD
    profile=baseline/'project/tools/art/heroes'/PROFILE.name if baseline else PROFILE
    spec=json.loads(profile.read_text())
    assert spec['yaw']==48
    origin=np.array(spec['origin'],float)
    r=rot(ANGLE)
    data=json.loads((src/'models.json').read_text())
    for item in data:
        if item['asset_id'] not in (A,A+'_CON+PIL','WorkshopStock','WorkshopBreakage'):continue
        for mesh in item['meshes']:
            v=np.array(mesh['vertices'])
            v[:,:3]=origin+(v[:,:3]-origin)@r.T
            for k in (3,6,9):v[:,k:k+3]=v[:,k:k+3]@r.T
            mesh['vertices']=v.tolist()
    spec['yaw']+=ANGLE
    (out/'placement.json').write_text(json.dumps(dict(yaw=spec['yaw'],origin=spec['origin'])))
    (out/'models.json').write_text(json.dumps(data,allow_nan=False))
    export(out)
    stage=out.parent/'stage'
    for folder in ('Assets','Geometries','Animations'):(stage/folder).mkdir(exist_ok=True,parents=True)
    for name in (A,A+'_CON+PIL'):
        for ext in ('.fgx','.geo'):
            shutil.copy2(out/'Geometries'/(name+ext),stage/'Geometries')
    for suffix in ('','_2'):
        name=A+suffix+'.ast'
        hero=ex.read_xml(original/'Assets'/name)
        for attach in hero.find(ex.POINTS):
            label=attach.find('m_Name').get('text')
            if label=='Dockmaster':continue
            pos=attach.find('m_position')
            q=10*np.array([float(x.text) for x in pos])
            if label=='CSC_Chimney':
                assert np.allclose(q,origin+rot(48)@[29,12,92],atol=.001)
            q=origin+r@(q-origin)
            for x,val in zip(pos,q):x.text=f'{val/10:.8f}'
            z=attach.find('m_orientation/z')
            z.text=f'{float(z.text)-math.radians(ANGLE):.8f}'
            if label.startswith('Debris_'):
                k=label.split('_',1)[1]
                spec['debris'][k]=[round(q[0],5),round(q[1],5),float(attach.findtext('m_scale')),round(-math.degrees(float(z.text)),4)]
        ex.write_xml(stage/'Assets'/name,hero)
    (stage/(A+'.json')).write_text(json.dumps(spec,indent=2)+'\n')
    # Only the small tree on the Tailor side moves. Preserve all AE companions.
    for path in (original/'Assets').glob('CSC_TAILORS_Classical_Base_0[3-6]*.ast'):
        asset=ex.read_xml(path)
        edited=False
        for ob in asset.find(ex.POINTS):
            if ob.find('m_Name').get('text')!='newAttachmentPoint_21':continue
            if ob.find(".//m_EntryName[@text='Tree_B_Sm_Dirt']") is None:continue
            x,y,z=ob.find('m_position')
            assert np.allclose([float(x.text),float(y.text)],[-10.24784,-1.182895])
            x.text='-9.047840'
            y.text='-0.782895'
            edited=True
        if edited:
            # Preserve the original AE XML formatting and line endings.
            raw=path.read_bytes()
            for a,b in [(b'<x>-10.247840</x>',b'<x>-9.047840</x>'),(b'<y>-1.182895</y>',b'<y>-0.782895</y>')]:
                assert raw.count(a)==1,path
                raw=raw.replace(a,b)
            (stage/'Assets'/path.name).write_bytes(raw)
    shutil.copy2(out.parent/'FinalDelivery/stage/Animations/CSC_TAILORS_Delivery.fgx',stage/'Animations')

if __name__=='__main__':turn(*map(Path,sys.argv[1:]))
