"""Preview CSC ground wear independently of export meshes and record the proposed placements."""

import hashlib
import json
from dataclasses import asdict, dataclass
from math import isfinite, radians
from pathlib import Path

import bpy

from scene_export.export_scene import attachment_transform


@dataclass(frozen=True)
class Patch:
    instance: str
    asset: str
    reason: str
    xy: tuple = (0, 0)
    angle: float = 0
    scale: float = 1

    def placement(self):
        if (
            not self.reason.strip()
            or self.scale <= 0
            or len(self.xy) != 2
            or not all(isfinite(n) for n in (*self.xy, self.angle, self.scale))
        ):
            raise ValueError(f"Invalid ground placement {self.instance}")
        if self.asset == "CSC_Level_1_Decals":
            if tuple(self.xy) != (0, 0) or self.angle or self.scale != 1:
                raise ValueError("Shared Level 1 geometry already includes its placement")
            return dict(kind="model", **asdict(self))
        transform, problems = attachment_transform(
            dict(
                position=[*self.xy, 0],
                rotation_degrees=[0, 0, self.angle],
                scale=[self.scale] * 3,
                support="ground",
            ),
            {},
        )
        if problems:
            raise ValueError(problems)
        return dict(kind="attachment", identity_root=transform, **asdict(self))


def clear_study_wear():
    """Bypass only the old stage's simulated Stonecutter yard in the review copy."""
    tree = bpy.data.objects["Grass"].active_material.node_tree
    socket = tree.nodes["Principled BSDF"].inputs["Base Color"]
    node = socket.links[0].from_node
    if node.type == "VALTORGB":
        return
    if node.type != "MIX_RGB" or [
        p.links[0].from_node.type if p.links else None for p in node.inputs
    ] != ["MAP_RANGE", "VALTORGB", "VALTORGB"]:
        raise ValueError("Unrecognised grass material. Check the stage for preview-only wear.")
    tree.links.new(node.inputs[1].links[0].from_socket, socket)


def preview(fixture, patches, out):
    if not patches or len({p.instance for p in patches}) != len(patches):
        raise ValueError("Give each ground treatment a unique instance name")
    assets = json.loads(fixture.read_text())["assets"]
    mod = Path(__file__).resolve().parents[4] / "Civ Supply Chains"
    clear_study_wear()
    group = bpy.data.collections.new("30 • Ground wear (review only)")
    bpy.context.scene.collection.children.link(group)
    # The stage mixes another 50% transparency into its roads. Sample
    # the card's own alpha once, without changing any road materials.
    mat = bpy.data.materials["Decal_Parts_Ancient_01"].copy()
    mat.name = "Ground wear • source alpha"
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    texture = tree.nodes["Image Texture"]
    tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    tree.links.new(texture.outputs["Alpha"], shader.inputs["Alpha"])
    tree.links.new(shader.outputs[0], tree.nodes["Material Output"].inputs["Surface"])
    report = []
    for patch in patches:
        source = assets[patch.asset]
        for path, digest in source["inputs"].items():
            if hashlib.sha256((mod / path).read_bytes()).hexdigest() != digest:
                raise ValueError(f"Refresh ground fixture for {path}")
        row = patch.placement()
        row.update(vertices=0, triangles=0)
        for card in source["cards"]:
            # Model-space points include off-centre pivots. Flatten only the
            # review copy onto grass, below the existing district roads.
            mesh = bpy.data.meshes.new(card["name"])
            mesh.from_pydata([(*p, 0) for p in card["xy"]], [], card["faces"])
            if mesh.validate():
                raise ValueError("Invalid decal " + card["name"])
            uv = mesh.uv_layers.new(name="UV1")
            for loop in mesh.loops:
                uv.data[loop.index].uv = card["uv"][loop.vertex_index]
            mesh.materials.append(mat)
            obj = bpy.data.objects.new(patch.instance, mesh)
            obj.location = (*patch.xy, 0.005 + len(group.objects) * 0.001)
            obj.rotation_euler.z = radians(patch.angle)
            obj.scale = (patch.scale,) * 3
            obj.visible_shadow = False
            obj["ground_instance"] = patch.instance
            obj["ground_asset"] = patch.asset
            obj["intent"] = patch.reason
            group.objects.link(obj)
            row["vertices"] += len(mesh.vertices)
            row["triangles"] += len(mesh.polygons)
        report.append(row)
    (out / "ground.json").write_text(json.dumps(report, indent=2))
    return group
