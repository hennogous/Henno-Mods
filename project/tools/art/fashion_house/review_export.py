"""Audit an isolated overlay. Never publish dependencies from the review folder."""
from pathlib import Path
import sys, json, shutil
from assembly import stage, A, mod
import audit_hero as hero
import companion_maps as companion
from audit_hero import bases, renderer, texture_check


def main(job):
    stage(job)
    source = job/'export'
    spec = json.loads((source/(A+'.json')).read_text())
    review = job/'Review'
    root = review/'mod'
    for folder in ('Assets','Materials','Geometries','Textures','XLPs'):
        shutil.copytree(source/folder,root/folder,dirs_exist_ok=True)
    (root/'ArtDefs').mkdir(exist_ok=True)
    shutil.copy2(mod/'ArtDefs/CSC_Landmarks.artdef',root/'ArtDefs')
    shutil.copy2(mod/'Textures/CSC_Atlas_E_BAKERS.dds',root/'Textures')
    dependencies = [bases.DEBRIS]
    assets = list((source/'Assets').glob('*.ast'))
    for path in assets:
        for p in bases.points(bases.xml(path)):
            n = bases.entry(p)
            if n.startswith('CSC_') and not (source/'Assets'/(n+'.ast')).exists():
                dependencies.append(n)
    for name in set(dependencies):
        path = mod/'Assets'/(name+'.ast')
        shutil.copy2(path,root/'Assets')
        assets.append(path)
    for path in assets:
        for model in bases.models(bases.xml(path)):
            name = bases.text(model,'m_GeoName')
            for ext in ('.fgx','.geo'):
                f = mod/'Geometries'/(name+ext)
                if f.exists() and not (source/'Geometries'/f.name).exists():
                    shutil.copy2(f,root/'Geometries')
    profile = texture_check.profile_for(spec['texture_profile'])
    results = [texture_check.audit(job/'maps'/(k+'.png'),k[0],profile) for k in ('B','B_2','N','G')]
    (review/'paint.json').write_text(json.dumps(results,indent=2))
    for result in results:
        print(result['file'],result['findings'])
    candidate = companion.snapshot(root,spec,companion.bindings(root,spec))
    print('Companions',list(companion.issues(root,spec,candidate=candidate)))
    (review/'maps.json').write_text(json.dumps(candidate,indent=2))
    pantry = renderer.DEFAULT_SDK/'Civ6/pantry'
    issues = hero.audit(root,A,spec,review/'audit',pantry,None)
    print('Native pair',len(issues),'findings')
    for issue in issues:
        print('-',issue)
    # The district checker needs the six saved bases and the other heroes.
    # Overlay their live inputs only in Review, never in the delivery folder.
    shutil.copy2(mod/'ArtDefs/CSC_GamePropertyRanges.artdef',root/'ArtDefs')
    for folder,pattern in [('Assets','*.ast'),('Materials','*.mtl'),('Textures','*TAILORS*.tex'),
                           ('Textures','*TAILORS*.dds')]:
        for path in (mod/folder).glob(pattern):
            if not (source/folder/path.name).exists():
                shutil.copy2(path,root/folder)
    lines, findings = bases.audit(root,'TAILORS',pantry)
    (review/'quarter.log').write_text('\n'.join(lines+findings)+'\n',encoding='utf-8')
    print('Tailors Quarter',len(findings),'findings',*findings,sep='\n')
    if findings or issues or any(result['findings'] for result in results):
        raise SystemExit(1)

if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
