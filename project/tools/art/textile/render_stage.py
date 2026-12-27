"""Reconstruct the staged AST, with the packed preview shading on its four meshes."""
import json
import bpy
from mathutils import Matrix


def assembly(w, Inspector, state):
    data=json.loads((w/("job-"+state+".json")).read_text())
    assembly=Inspector(data,"sv")
    assembly.assemble(data["root"],Matrix.Identity(4),root=True)
    (w/("instances-"+state+".json")).write_text(json.dumps(assembly.mapping,indent=2))
    for obj,entry in zip(assembly.objects,assembly.mapping):
        if entry["material"] in ("CSC_TAILORS_Textile_Workshop_Paint","CSC_TAILORS_Textile_Workshop_Paint_2"):
            mat="Occupied" if entry["model"]=="CSC_TAILORS_Textile_Workshop" else "Unlit"
            obj.data.materials[0]=bpy.data.materials["Workshop • "+mat]
        if obj.active_material.get("card"):
            # Like review_quarter_base.py, approximate terrain projection in
            # this flat preview. Preserve the native transforms in the report.
            inv=obj.matrix_world.inverted()
            for v in obj.data.vertices:
                p=obj.matrix_world@v.co
                p.z=.17+entry["index"]*.002
                v.co=inv@p
            obj.visible_shadow=False
            bs=obj.active_material.node_tree.nodes.get("Principled BSDF")
            if bs:
                bs.inputs["Specular IOR Level"].default_value=0
    return assembly.objects

