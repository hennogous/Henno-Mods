"""Create new, editable review objects. Never import or update an AE placement."""

from math import radians

import bpy


def group(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def atlas(skin, name):
    mat = bpy.data.materials.new(name + " • painted patches")
    mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.84
    for ch in ["B", "N"]:
        im = bpy.data.images.load(str(skin / (name + "_" + ch + ".png")))
        im.pack()
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = im
        tex.location = (-630, 200 if ch == "B" else -120)
        if ch == "B":
            nt.links.new(tex.outputs[0], b.inputs["Base Color"])
        else:
            im.colorspace_settings.name = "Non-Color"
            n = nt.nodes.new("ShaderNodeNormalMap")
            n.location = (-315, -120)
            n.inputs["Strength"].default_value = 0.85
            nt.links.new(tex.outputs[0], n.inputs["Color"])
            nt.links.new(n.outputs[0], b.inputs["Normal"])
    return mat


class Assembly:
    def __init__(self, out, name):
        self.main = group("10 • " + name)
        self.extra = group("20 • Service additions")
        self.mat = atlas(out, name)

    def place(self, part, name, xy, angle=0, expanded=False):
        o = bpy.data.objects.new(name, part.mesh(name))
        (self.extra if expanded else self.main).objects.link(o)
        o.data.materials.append(self.mat)
        o.location = (*xy, 0)
        o.rotation_euler.z = radians(angle)
        o["purpose"] = "Procedural study"
        return o

    def objects(self):
        return list(self.main.objects) + list(self.extra.objects)
