#!/usr/bin/env python3
"""Generate low-poly GLB models with UVs and embedded PNG textures.

Run tools/generate_textures.py first, then run this file with:
python3 tools/generate_models.py
Only Python's standard library is required.
"""

import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "models"


class Geometry:
    def __init__(self):
        self.positions = []
        self.normals = []
        self.texcoords = []
        self.indices = []

    def vertex(self, position, normal, uv=(0.0, 0.0)):
        self.positions.append(tuple(position))
        self.normals.append(tuple(normal))
        self.texcoords.append(tuple(uv))
        return len(self.positions) - 1

    def triangle(self, a, b, c):
        self.indices.extend((a, b, c))

    def quad(self, a, b, c, d):
        self.triangle(a, b, c)
        self.triangle(a, c, d)


def box_geometry(size):
    x, y, z = (value * 0.5 for value in size)
    geometry = Geometry()
    faces = [
        ((1, 0, 0), [(x, -y, -z), (x, y, -z), (x, y, z), (x, -y, z)]),
        ((-1, 0, 0), [(-x, -y, z), (-x, y, z), (-x, y, -z), (-x, -y, -z)]),
        ((0, 1, 0), [(-x, y, -z), (-x, y, z), (x, y, z), (x, y, -z)]),
        ((0, -1, 0), [(-x, -y, z), (-x, -y, -z), (x, -y, -z), (x, -y, z)]),
        ((0, 0, 1), [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]),
        ((0, 0, -1), [(x, -y, -z), (-x, -y, -z), (-x, y, -z), (x, y, -z)]),
    ]
    face_uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for normal, corners in faces:
        vertices = [
            geometry.vertex(point, normal, face_uvs[index])
            for index, point in enumerate(corners)
        ]
        geometry.quad(*vertices)
    return geometry


def cylinder_geometry(radius, height, segments=10):
    geometry = Geometry()
    half_height = height * 0.5
    for index in range(segments):
        angle_a = math.tau * index / segments
        angle_b = math.tau * (index + 1) / segments
        u_a = index / segments
        u_b = (index + 1) / segments
        normal_a = (math.cos(angle_a), 0.0, math.sin(angle_a))
        normal_b = (math.cos(angle_b), 0.0, math.sin(angle_b))
        bottom_a = geometry.vertex(
            (radius * normal_a[0], -half_height, radius * normal_a[2]), normal_a,
            (u_a, 0.0),
        )
        bottom_b = geometry.vertex(
            (radius * normal_b[0], -half_height, radius * normal_b[2]), normal_b,
            (u_b, 0.0),
        )
        top_a = geometry.vertex(
            (radius * normal_a[0], half_height, radius * normal_a[2]), normal_a,
            (u_a, 1.0),
        )
        top_b = geometry.vertex(
            (radius * normal_b[0], half_height, radius * normal_b[2]), normal_b,
            (u_b, 1.0),
        )
        geometry.quad(bottom_a, bottom_b, top_b, top_a)

    for is_top in (False, True):
        y = half_height if is_top else -half_height
        normal = (0.0, 1.0 if is_top else -1.0, 0.0)
        center = geometry.vertex((0.0, y, 0.0), normal, (0.5, 0.5))
        ring = []
        for index in range(segments):
            angle = math.tau * index / segments
            ring.append(
                geometry.vertex(
                    (radius * math.cos(angle), y, radius * math.sin(angle)), normal,
                    (0.5 + 0.5 * math.cos(angle), 0.5 + 0.5 * math.sin(angle)),
                )
            )
        for index in range(segments):
            next_index = (index + 1) % segments
            if is_top:
                geometry.triangle(center, ring[index], ring[next_index])
            else:
                geometry.triangle(center, ring[next_index], ring[index])
    return geometry


def sphere_geometry(radius, segments=10, rings=6):
    geometry = Geometry()
    stride = segments + 1
    for ring in range(rings + 1):
        phi = math.pi * ring / rings
        y = radius * math.cos(phi)
        ring_radius = radius * math.sin(phi)
        for segment in range(stride):
            theta = math.tau * segment / segments
            normal = (
                math.sin(phi) * math.cos(theta),
                math.cos(phi),
                math.sin(phi) * math.sin(theta),
            )
            geometry.vertex(
                (ring_radius * math.cos(theta), y, ring_radius * math.sin(theta)),
                normal,
                (segment / segments, ring / rings),
            )

    def index(ring, segment):
        return ring * stride + segment

    for ring in range(rings):
        for segment in range(segments):
            a = index(ring, segment)
            b = index(ring + 1, segment)
            c = index(ring + 1, segment + 1)
            d = index(ring, segment + 1)
            geometry.quad(a, b, c, d)
    return geometry


class GLBModel:
    def __init__(self, name, texture_png=None, texture_name="Surface"):
        self.name = name
        self.texture_png = texture_png
        self.texture_name = texture_name
        self.materials = []
        self.material_indices = {}
        self.meshes = []
        self.nodes = [{"name": name, "children": []}]
        self.buffer_views = []
        self.accessors = []
        self.binary = bytearray()

    def material(self, name, color, roughness=0.8, metallic=0.0, emissive=None):
        if name in self.material_indices:
            return self.material_indices[name]
        material = {
            "name": name,
            "pbrMetallicRoughness": {
                "baseColorFactor": [color[0], color[1], color[2], 1.0],
                "metallicFactor": metallic,
                "roughnessFactor": roughness,
            },
            "doubleSided": True,
        }
        if self.texture_png is not None:
            material["pbrMetallicRoughness"]["baseColorTexture"] = {"index": 0}
        if emissive is not None:
            material["emissiveFactor"] = list(emissive)
        index = len(self.materials)
        self.materials.append(material)
        self.material_indices[name] = index
        return index

    def _accessor(self, data, component_type, accessor_type, count, target, bounds=None):
        while len(self.binary) % 4:
            self.binary.append(0)
        offset = len(self.binary)
        self.binary.extend(data)
        view_index = len(self.buffer_views)
        self.buffer_views.append(
            {
                "buffer": 0,
                "byteOffset": offset,
                "byteLength": len(data),
                "target": target,
            }
        )
        accessor = {
            "bufferView": view_index,
            "componentType": component_type,
            "count": count,
            "type": accessor_type,
        }
        if bounds is not None:
            accessor["min"] = bounds[0]
            accessor["max"] = bounds[1]
        self.accessors.append(accessor)
        return len(self.accessors) - 1

    def _mesh(self, name, geometry, material_index):
        position_data = b"".join(
            struct.pack("<3f", *position) for position in geometry.positions
        )
        normal_data = b"".join(
            struct.pack("<3f", *normal) for normal in geometry.normals
        )
        texcoord_data = b"".join(
            struct.pack("<2f", *uv) for uv in geometry.texcoords
        )
        minimum = [min(axis) for axis in zip(*geometry.positions)]
        maximum = [max(axis) for axis in zip(*geometry.positions)]
        position_accessor = self._accessor(
            position_data, 5126, "VEC3", len(geometry.positions), 34962, (minimum, maximum)
        )
        normal_accessor = self._accessor(
            normal_data, 5126, "VEC3", len(geometry.normals), 34962
        )
        texcoord_accessor = self._accessor(
            texcoord_data, 5126, "VEC2", len(geometry.texcoords), 34962
        )

        if max(geometry.indices) < 65536:
            index_data = b"".join(struct.pack("<H", index) for index in geometry.indices)
            component_type = 5123
        else:
            index_data = b"".join(struct.pack("<I", index) for index in geometry.indices)
            component_type = 5125
        index_accessor = self._accessor(
            index_data, component_type, "SCALAR", len(geometry.indices), 34963
        )
        mesh_index = len(self.meshes)
        self.meshes.append(
            {
                "name": name + "Mesh",
                "primitives": [
                    {
                        "attributes": {
                            "POSITION": position_accessor,
                            "NORMAL": normal_accessor,
                            "TEXCOORD_0": texcoord_accessor,
                        },
                        "indices": index_accessor,
                        "material": material_index,
                    }
                ],
            }
        )
        return mesh_index

    def part(self, name, geometry, material_index, translation=(0, 0, 0), scale=None):
        mesh_index = self._mesh(name, geometry, material_index)
        node = {
            "name": name,
            "mesh": mesh_index,
            "translation": list(translation),
        }
        if scale is not None:
            node["scale"] = list(scale)
        self.nodes.append(node)
        self.nodes[0]["children"].append(len(self.nodes) - 1)

    def write(self, path):
        while len(self.binary) % 4:
            self.binary.append(0)
        if self.texture_png is not None:
            texture_offset = len(self.binary)
            self.binary.extend(self.texture_png)
            texture_view_index = len(self.buffer_views)
            self.buffer_views.append(
                {
                    "buffer": 0,
                    "byteOffset": texture_offset,
                    "byteLength": len(self.texture_png),
                }
            )
        while len(self.binary) % 4:
            self.binary.append(0)
        document = {
            "asset": {"version": "2.0", "generator": "3D Exploration Demo"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": self.nodes,
            "meshes": self.meshes,
            "materials": self.materials,
            "buffers": [{"byteLength": len(self.binary)}],
            "bufferViews": self.buffer_views,
            "accessors": self.accessors,
        }
        if self.texture_png is not None:
            document["images"] = [
                {
                    "name": self.texture_name,
                    "bufferView": texture_view_index,
                    "mimeType": "image/png",
                }
            ]
            document["textures"] = [{"source": 0, "sampler": 0}]
            document["samplers"] = [
                {
                    "magFilter": 9729,
                    "minFilter": 9987,
                    "wrapS": 10497,
                    "wrapT": 10497,
                }
            ]
        json_data = json.dumps(document, separators=(",", ":")).encode("utf-8")
        json_data += b" " * (-len(json_data) % 4)
        binary_data = bytes(self.binary)
        binary_data += b"\0" * (-len(binary_data) % 4)
        total_length = 12 + 8 + len(json_data) + 8 + len(binary_data)
        with path.open("wb") as output:
            output.write(struct.pack("<III", 0x46546C67, 2, total_length))
            output.write(struct.pack("<II", len(json_data), 0x4E4F534A))
            output.write(json_data)
            output.write(struct.pack("<II", len(binary_data), 0x004E4942))
            output.write(binary_data)


def texture_bytes(filename):
    return (ROOT / "assets" / "textures" / filename).read_bytes()


def make_explorer():
    model = GLBModel(
        "Explorer", texture_bytes("explorer_surface.png"), "ExplorerSurface"
    )
    blue = model.material("ExplorerBlue", (0.18, 0.55, 0.85), 0.65)
    dark = model.material("ExplorerDark", (0.12, 0.22, 0.32), 0.8)
    skin = model.material("ExplorerSkin", (1.0, 0.82, 0.62), 0.75)
    gold = model.material("ExplorerGold", (1.0, 0.75, 0.25), 0.45, 0.25)
    leather = model.material("ExplorerLeather", (0.55, 0.34, 0.18), 0.9)

    model.part("LeftLeg", box_geometry((0.22, 0.65, 0.25)), dark, (-0.18, 0.325, 0))
    model.part("RightLeg", box_geometry((0.22, 0.65, 0.25)), dark, (0.18, 0.325, 0))
    model.part("Torso", box_geometry((0.62, 0.62, 0.36)), blue, (0, 1.0, 0))
    model.part("Belt", box_geometry((0.66, 0.12, 0.40)), gold, (0, 0.72, 0))
    model.part("LeftArm", box_geometry((0.18, 0.58, 0.22)), dark, (-0.42, 1.0, 0))
    model.part("RightArm", box_geometry((0.18, 0.58, 0.22)), dark, (0.42, 1.0, 0))
    model.part("LeftShoulder", box_geometry((0.22, 0.16, 0.40)), gold, (-0.36, 1.25, 0))
    model.part("RightShoulder", box_geometry((0.22, 0.16, 0.40)), gold, (0.36, 1.25, 0))
    model.part("Head", sphere_geometry(0.26, 10, 5), skin, (0, 1.50, 0))
    model.part("Helmet", cylinder_geometry(0.29, 0.12, 10), blue, (0, 1.72, 0))
    model.part("Backpack", box_geometry((0.42, 0.45, 0.18)), leather, (0, 1.0, 0.27))
    return model


def make_pillar():
    model = GLBModel("RuinedPillar", texture_bytes("stone.png"), "StoneSurface")
    stone = model.material("PillarStone", (0.78, 0.82, 0.86), 0.95)
    dark = model.material("PillarDark", (0.48, 0.52, 0.58), 0.95)
    light = model.material("PillarLight", (0.92, 0.94, 0.96), 0.9)
    model.part("Base", cylinder_geometry(0.38, 0.10, 10), dark, (0, 0.05, 0))
    model.part("Shaft", cylinder_geometry(0.22, 0.72, 10), stone, (0, 0.46, 0))
    model.part("Capital", box_geometry((0.62, 0.14, 0.62)), light, (0, 0.89, 0))
    model.part("Top", box_geometry((0.72, 0.04, 0.72)), dark, (0, 0.98, 0))
    return model


def make_rock():
    model = GLBModel("Rock", texture_bytes("stone.png"), "StoneSurface")
    rock = model.material("RockGray", (0.68, 0.72, 0.76), 0.95)
    model.part("Rock", sphere_geometry(0.5, 9, 5), rock, (0, 0.5, 0))
    return model


def make_crate():
    model = GLBModel("SupplyCrate", texture_bytes("wood.png"), "WoodSurface")
    wood = model.material("CrateWood", (0.95, 0.90, 0.82), 0.9)
    dark = model.material("CrateBands", (0.35, 0.25, 0.18), 0.9)
    model.part("Crate", box_geometry((0.92, 1.0, 0.92)), wood, (0, 0.5, 0))
    model.part("LowerBand", box_geometry((1.0, 0.10, 1.0)), dark, (0, 0.25, 0))
    model.part("UpperBand", box_geometry((1.0, 0.10, 1.0)), dark, (0, 0.75, 0))
    model.part("LeftBrace", box_geometry((0.10, 0.92, 0.94)), dark, (-0.41, 0.5, 0))
    model.part("RightBrace", box_geometry((0.10, 0.92, 0.94)), dark, (0.41, 0.5, 0))
    return model


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    models = {
        "explorer.glb": make_explorer(),
        "pillar.glb": make_pillar(),
        "rock.glb": make_rock(),
        "crate.glb": make_crate(),
    }
    for filename, model in models.items():
        path = OUTPUT / filename
        model.write(path)
        print(f"{path.relative_to(ROOT)} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
