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


def frustum_geometry(bottom_radius, top_radius, height, segments=8):
    geometry = Geometry()
    half_height = height * 0.5
    slope = (bottom_radius - top_radius) / max(height, 0.001)
    normal_length = math.sqrt(1.0 + slope * slope)
    for index in range(segments):
        angle_a = math.tau * index / segments
        angle_b = math.tau * (index + 1) / segments
        normal_a = (
            math.cos(angle_a) / normal_length,
            slope / normal_length,
            math.sin(angle_a) / normal_length,
        )
        normal_b = (
            math.cos(angle_b) / normal_length,
            slope / normal_length,
            math.sin(angle_b) / normal_length,
        )
        bottom_a = geometry.vertex(
            (bottom_radius * math.cos(angle_a), -half_height,
             bottom_radius * math.sin(angle_a)),
            normal_a, (index / segments, 0.0),
        )
        bottom_b = geometry.vertex(
            (bottom_radius * math.cos(angle_b), -half_height,
             bottom_radius * math.sin(angle_b)),
            normal_b, ((index + 1) / segments, 0.0),
        )
        top_a = geometry.vertex(
            (top_radius * math.cos(angle_a), half_height,
             top_radius * math.sin(angle_a)),
            normal_a, (index / segments, 1.0),
        )
        top_b = geometry.vertex(
            (top_radius * math.cos(angle_b), half_height,
             top_radius * math.sin(angle_b)),
            normal_b, ((index + 1) / segments, 1.0),
        )
        geometry.quad(bottom_a, bottom_b, top_b, top_a)

    for is_top in (False, True):
        radius = top_radius if is_top else bottom_radius
        y = half_height if is_top else -half_height
        normal = (0.0, 1.0 if is_top else -1.0, 0.0)
        center = geometry.vertex((0.0, y, 0.0), normal, (0.5, 0.5))
        ring = []
        for index in range(segments):
            angle = math.tau * index / segments
            ring.append(
                geometry.vertex(
                    (radius * math.cos(angle), y, radius * math.sin(angle)),
                    normal,
                    (0.5 + 0.5 * math.cos(angle),
                     0.5 + 0.5 * math.sin(angle)),
                )
            )
        for index in range(segments):
            next_index = (index + 1) % segments
            if is_top:
                geometry.triangle(center, ring[index], ring[next_index])
            else:
                geometry.triangle(center, ring[next_index], ring[index])
    return geometry


def cone_geometry(radius, height, segments=10):
    geometry = Geometry()
    half_height = height * 0.5
    slope = radius / max(height, 0.001)
    normal_length = math.sqrt(1.0 + slope * slope)
    apex = geometry.vertex((0.0, half_height, 0.0), (0.0, 1.0, 0.0), (0.5, 1.0))
    ring = []
    for index in range(segments + 1):
        angle = math.tau * index / segments
        normal = (
            math.cos(angle) / normal_length,
            slope / normal_length,
            math.sin(angle) / normal_length,
        )
        ring.append(
            geometry.vertex(
                (radius * math.cos(angle), -half_height, radius * math.sin(angle)),
                normal,
                (index / segments, 0.0),
            )
        )
    for index in range(segments):
        geometry.triangle(ring[index], ring[index + 1], apex)

    center = geometry.vertex((0.0, -half_height, 0.0), (0.0, -1.0, 0.0), (0.5, 0.5))
    cap_ring = []
    for index in range(segments):
        angle = math.tau * index / segments
        cap_ring.append(
            geometry.vertex(
                (radius * math.cos(angle), -half_height, radius * math.sin(angle)),
                (0.0, -1.0, 0.0),
                (0.5 + 0.5 * math.cos(angle), 0.5 + 0.5 * math.sin(angle)),
            )
        )
    for index in range(segments):
        next_index = (index + 1) % segments
        geometry.triangle(center, cap_ring[next_index], cap_ring[index])
    return geometry


def grass_geometry():
    geometry = Geometry()
    for index in range(16):
        angle = index * 2.399963
        radius = 0.08 + (index % 4) * 0.075
        base_x = math.cos(angle) * radius
        base_z = math.sin(angle) * radius
        width = 0.07 + (index % 3) * 0.018
        height = 0.42 + (index % 5) * 0.09
        direction = angle + 0.7
        dx, dz = math.cos(direction), math.sin(direction)
        normal = (-dz, 0.0, dx)
        left = geometry.vertex(
            (base_x - dx * width * 0.5, 0.0, base_z - dz * width * 0.5),
            normal,
            (0.0, 0.0),
        )
        right = geometry.vertex(
            (base_x + dx * width * 0.5, 0.0, base_z + dz * width * 0.5),
            normal,
            (1.0, 0.0),
        )
        tip = geometry.vertex(
            (base_x + dx * 0.12, height, base_z + dz * 0.12),
            normal,
            (0.5, 1.0),
        )
        geometry.triangle(left, right, tip)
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
        self.texture_name = texture_name
        self.texture_assets = {}
        self.texture_indices = {}
        self.materials = []
        self.material_indices = {}
        self.meshes = []
        self.nodes = [{"name": name, "children": []}]
        self.buffer_views = []
        self.accessors = []
        self.binary = bytearray()
        if texture_png is not None:
            self.add_texture(texture_name, texture_png)

    def add_texture(self, name, png_data):
        if name not in self.texture_assets:
            self.texture_indices[name] = len(self.texture_assets)
            self.texture_assets[name] = png_data
        return self.texture_indices[name]

    def material(
        self, name, color, roughness=0.8, metallic=0.0, emissive=None,
        texture_name=None,
    ):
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
        if texture_name is None and self.texture_name in self.texture_indices:
            texture_name = self.texture_name
        if texture_name:
            if texture_name not in self.texture_indices:
                raise ValueError(f"Unknown texture: {texture_name}")
            material["pbrMetallicRoughness"]["baseColorTexture"] = {
                "index": self.texture_indices[texture_name]
            }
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

    def part(
        self, name, geometry, material_index, translation=(0, 0, 0), scale=None,
        rotation_y=None,
    ):
        mesh_index = self._mesh(name, geometry, material_index)
        node = {
            "name": name,
            "mesh": mesh_index,
            "translation": list(translation),
        }
        if scale is not None:
            node["scale"] = list(scale)
        if rotation_y is not None:
            node["rotation"] = [
                0.0, math.sin(rotation_y * 0.5), 0.0, math.cos(rotation_y * 0.5)
            ]
        self.nodes.append(node)
        self.nodes[0]["children"].append(len(self.nodes) - 1)

    def write(self, path):
        while len(self.binary) % 4:
            self.binary.append(0)
        image_view_indices = {}
        for name, png_data in self.texture_assets.items():
            texture_offset = len(self.binary)
            self.binary.extend(png_data)
            image_view_indices[name] = len(self.buffer_views)
            self.buffer_views.append(
                {
                    "buffer": 0,
                    "byteOffset": texture_offset,
                    "byteLength": len(png_data),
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
        if self.texture_assets:
            document["images"] = [
                {
                    "name": name,
                    "bufferView": image_view_indices[name],
                    "mimeType": "image/png",
                }
                for name in self.texture_assets
            ]
            document["textures"] = [
                {"source": index, "sampler": 0}
                for index in range(len(self.texture_assets))
            ]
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
        "Explorer", texture_bytes("robot_armor.png"), "RobotArmor"
    )
    armor = model.material("RobotArmorWhite", (0.92, 0.95, 1.0), 0.35, 0.15)
    blue = model.material("RobotBlue", (0.05, 0.35, 0.85), 0.3, 0.25)
    dark = model.material("RobotJoints", (0.025, 0.04, 0.07), 0.7)
    visor = model.material(
        "RobotVisor", (0.02, 0.12, 0.35), 0.25, 0.35, (0.02, 0.25, 0.8)
    )
    eye = model.material(
        "RobotEyeGlow", (0.10, 0.80, 1.0), 0.2, 0.1, (0.10, 0.80, 1.0)
    )
    gold = model.material("RobotAccent", (1.0, 0.65, 0.16), 0.4, 0.25)

    model.part("LeftLeg", box_geometry((0.20, 0.58, 0.24)), dark, (-0.18, 0.36, 0))
    model.part("RightLeg", box_geometry((0.20, 0.58, 0.24)), dark, (0.18, 0.36, 0))
    model.part("LeftBoot", box_geometry((0.28, 0.22, 0.40)), armor, (-0.18, 0.12, -0.07))
    model.part("RightBoot", box_geometry((0.28, 0.22, 0.40)), armor, (0.18, 0.12, -0.07))
    model.part("Pelvis", box_geometry((0.48, 0.22, 0.32)), dark, (0, 0.68, 0))
    model.part("Torso", box_geometry((0.58, 0.58, 0.34)), dark, (0, 1.0, 0))
    model.part("ChestArmor", box_geometry((0.66, 0.42, 0.40)), armor, (0, 1.08, -0.02))
    model.part("ChestPanel", box_geometry((0.34, 0.26, 0.06)), blue, (0, 1.08, -0.23))
    model.part(
        "ChestCore", sphere_geometry(0.12, 10, 5), armor, (0, 1.04, -0.275),
        scale=(1.0, 1.0, 0.28),
    )
    model.part(
        "ChestCoreCenter", sphere_geometry(0.065, 8, 4), blue, (0, 1.04, -0.31),
        scale=(1.0, 1.0, 0.25),
    )
    model.part("Abdomen", box_geometry((0.42, 0.16, 0.34)), armor, (0, 0.78, 0))
    model.part("LeftShoulder", box_geometry((0.28, 0.24, 0.38)), armor, (-0.43, 1.27, 0))
    model.part("RightShoulder", box_geometry((0.28, 0.24, 0.38)), armor, (0.43, 1.27, 0))
    model.part("LeftUpperArm", box_geometry((0.18, 0.42, 0.22)), dark, (-0.49, 1.0, 0))
    model.part("RightUpperArm", box_geometry((0.18, 0.42, 0.22)), dark, (0.49, 1.0, 0))
    model.part("LeftForearm", box_geometry((0.24, 0.38, 0.28)), armor, (-0.51, 0.73, 0))
    model.part("RightForearm", box_geometry((0.24, 0.38, 0.28)), armor, (0.51, 0.73, 0))
    model.part("LeftKnee", box_geometry((0.25, 0.18, 0.29)), armor, (-0.18, 0.48, -0.03))
    model.part("RightKnee", box_geometry((0.25, 0.18, 0.29)), armor, (0.18, 0.48, -0.03))
    model.part("LeftHand", box_geometry((0.22, 0.20, 0.24)), dark, (-0.51, 0.49, 0))
    model.part("RightHand", box_geometry((0.22, 0.20, 0.24)), dark, (0.51, 0.49, 0))
    model.part("Neck", cylinder_geometry(0.14, 0.16, 10), dark, (0, 1.36, 0))
    model.part(
        "Head", sphere_geometry(0.31, 12, 6), armor, (0, 1.53, 0),
        scale=(1.0, 0.9, 1.0),
    )
    model.part("LeftHelmet", box_geometry((0.12, 0.28, 0.34)), blue, (-0.28, 1.54, 0))
    model.part("RightHelmet", box_geometry((0.12, 0.28, 0.34)), blue, (0.28, 1.54, 0))
    model.part("HeadCrest", box_geometry((0.12, 0.40, 0.34)), armor, (0, 1.62, -0.01))
    model.part("LeftEar", sphere_geometry(0.11, 8, 4), blue, (-0.32, 1.53, 0), scale=(0.45, 1.0, 1.0))
    model.part("RightEar", sphere_geometry(0.11, 8, 4), blue, (0.32, 1.53, 0), scale=(0.45, 1.0, 1.0))
    model.part("Visor", box_geometry((0.46, 0.20, 0.08)), visor, (0, 1.55, -0.29))
    model.part("LeftEye", box_geometry((0.10, 0.08, 0.04)), eye, (-0.11, 1.56, -0.345))
    model.part("RightEye", box_geometry((0.10, 0.08, 0.04)), eye, (0.11, 1.56, -0.345))
    model.part("Backpack", box_geometry((0.42, 0.45, 0.18)), armor, (0, 1.0, 0.27))
    model.part("BackpackPanel", box_geometry((0.28, 0.25, 0.03)), blue, (0, 1.0, 0.375))
    model.part("ChestAccent", box_geometry((0.12, 0.08, 0.04)), gold, (0, 1.25, -0.24))
    return model


def make_pine():
    model = GLBModel("LayeredPine", texture_bytes("foliage.png"), "Foliage")
    model.add_texture("Bark", texture_bytes("bark.png"))
    needles = model.material("PineNeedles", (0.42, 0.78, 0.52), 0.9)
    light_needles = model.material("PineNeedleTips", (0.68, 1.0, 0.72), 0.85)
    bark = model.material(
        "PineBark", (0.95, 0.82, 0.68), 0.95, texture_name="Bark"
    )
    fruit = model.material(
        "PineFruit", (1.0, 0.38, 0.08), 0.65, texture_name=""
    )
    model.part(
        "Trunk", cylinder_geometry(0.085, 0.34, 8), bark, (0, 0.17, 0)
    )
    model.part(
        "LowerNeedles", cone_geometry(0.34, 0.38, 9), needles, (0, 0.32, 0)
    )
    model.part(
        "MiddleNeedles", cone_geometry(0.28, 0.34, 9), light_needles,
        (0, 0.52, 0), rotation_y=0.18,
    )
    model.part(
        "UpperNeedles", cone_geometry(0.21, 0.30, 9), needles, (0, 0.70, 0)
    )
    model.part(
        "TopNeedles", cone_geometry(0.14, 0.26, 9), light_needles,
        (0, 0.87, 0), rotation_y=0.18,
    )
    model.part(
        "FruitA", sphere_geometry(0.035, 7, 4), fruit, (0.24, 0.43, 0.04)
    )
    model.part(
        "FruitB", sphere_geometry(0.035, 7, 4), fruit, (-0.17, 0.62, -0.12)
    )
    model.part(
        "FruitC", sphere_geometry(0.035, 7, 4), fruit, (0.12, 0.77, 0.08)
    )
    return model


def make_grass():
    model = GLBModel("MeadowGrass", texture_bytes("foliage.png"), "Foliage")
    grass = model.material("MeadowBlades", (0.82, 1.0, 0.58), 0.9)
    model.part("GrassClump", grass_geometry(), grass)
    return model


def make_flower(name="MeadowFlower", petal_color=(0.82, 0.78, 1.0)):
    model = GLBModel(name, texture_bytes("foliage.png"), "Foliage")
    stem = model.material("FlowerStem", (0.42, 0.85, 0.32), 0.9)
    petals = model.material(
        "FlowerPetals", petal_color, 0.75, texture_name=""
    )
    pollen = model.material(
        "FlowerPollen", (1.0, 0.72, 0.16), 0.65, texture_name=""
    )
    model.part(
        "Stem", cylinder_geometry(0.022, 0.72, 6), stem, (0, 0.36, 0)
    )
    model.part(
        "LeafA", sphere_geometry(0.12, 7, 4), stem, (0.10, 0.30, 0),
        scale=(1.35, 0.16, 0.48), rotation_y=-0.45,
    )
    model.part(
        "LeafB", sphere_geometry(0.11, 7, 4), stem, (-0.09, 0.46, 0),
        scale=(1.25, 0.16, 0.45), rotation_y=0.55,
    )
    for index in range(6):
        angle = math.tau * index / 6.0
        model.part(
            f"Petal{index + 1}", sphere_geometry(0.10, 8, 4), petals,
            (math.cos(angle) * 0.11, 0.78, math.sin(angle) * 0.11),
            scale=(1.25, 0.22, 0.55), rotation_y=-angle,
        )
    model.part(
        "Pollen", sphere_geometry(0.072, 8, 4), pollen, (0, 0.80, 0),
        scale=(1.0, 0.45, 1.0),
    )
    return model


def make_canyon():
    model = GLBModel(
        "SandstoneFormation", texture_bytes("sandstone.png"), "Sandstone"
    )
    model.add_texture("Foliage", texture_bytes("foliage.png"))
    sandstone = model.material("SandstoneRock", (1.0, 0.82, 0.68), 0.95)
    dark_sandstone = model.material("SandstoneStrata", (0.82, 0.58, 0.42), 0.95)
    ledge_grass = model.material(
        "CanyonLedgeGrass", (0.55, 0.95, 0.38), 0.9, texture_name="Foliage"
    )
    model.part(
        "Talus", frustum_geometry(0.50, 0.43, 0.18, 7), dark_sandstone,
        (0, 0.09, 0), scale=(1.0, 1.0, 0.78), rotation_y=0.12,
    )
    model.part(
        "CanyonShaft", frustum_geometry(0.43, 0.35, 0.64, 7), sandstone,
        (0.015, 0.50, 0), scale=(1.0, 1.0, 0.78), rotation_y=0.12,
    )
    model.part(
        "UpperStrata", frustum_geometry(0.35, 0.32, 0.16, 7), dark_sandstone,
        (0.015, 0.90, 0), scale=(1.0, 1.0, 0.78), rotation_y=0.12,
    )
    model.part(
        "GrassLedge", cylinder_geometry(0.33, 0.02, 7), ledge_grass,
        (0.015, 0.99, 0), scale=(1.0, 1.0, 0.78), rotation_y=0.12,
    )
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
        "pine.glb": make_pine(),
        "grass.glb": make_grass(),
        "flower.glb": make_flower(),
        "flower_purple.glb": make_flower(
            "PurpleMeadowFlower", (0.58, 0.42, 0.92)
        ),
        "canyon.glb": make_canyon(),
    }
    for filename, model in models.items():
        path = OUTPUT / filename
        model.write(path)
        print(f"{path.relative_to(ROOT)} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
