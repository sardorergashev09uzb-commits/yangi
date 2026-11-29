#!/usr/bin/env python3
"""
Pure-Python glTF 2.0 (.glb) 3D Mesh Sculpting & Export Library.
Zero external dependencies — produces spec-compliant binary glTF 2.0 files
with PBR metallic-roughness materials, smooth/flat normals, and named scene nodes.
"""

import json
import math
import os
import struct


# ---------------------------------------------------------------------------
# Vector & Transform Helpers
# ---------------------------------------------------------------------------

def v_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def v_cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def v_norm(a):
    l = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    if l < 1e-9:
        return (0.0, 1.0, 0.0)
    return (a[0] / l, a[1] / l, a[2] / l)


def rot_x(v, ang):
    c, s = math.cos(ang), math.sin(ang)
    return (v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c)


def rot_y(v, ang):
    c, s = math.cos(ang), math.sin(ang)
    return (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c)


def rot_z(v, ang):
    c, s = math.cos(ang), math.sin(ang)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2])


def transform_pt(v, pos=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    x, y, z = v[0] * scale[0], v[1] * scale[1], v[2] * scale[2]
    p = (x, y, z)
    if rot[0]:
        p = rot_x(p, rot[0])
    if rot[1]:
        p = rot_y(p, rot[1])
    if rot[2]:
        p = rot_z(p, rot[2])
    return (p[0] + pos[0], p[1] + pos[1], p[2] + pos[2])


# ---------------------------------------------------------------------------
# Mesh Primitive Container
# ---------------------------------------------------------------------------

class MeshPart:
    """Holds geometry for a single material group (triangles + normals)."""

    def __init__(self, material_name):
        self.material_name = material_name
        self.positions = []  # list of (x, y, z)
        self.normals = []    # list of (nx, ny, nz)
        self.indices = []    # list of int (triangle triplets)

    def add_triangles(self, verts, tris, flat=False, pos=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
        t_verts = [transform_pt(v, pos, rot, scale) for v in verts]
        # Detect inverted winding if negative scale product
        flip = (scale[0] * scale[1] * scale[2]) < 0
        if flip:
            tris = [(a, c, b) for (a, b, c) in tris]

        if flat:
            for (i0, i1, i2) in tris:
                p0, p1, p2 = t_verts[i0], t_verts[i1], t_verts[i2]
                n = v_norm(v_cross(v_sub(p1, p0), v_sub(p2, p0)))
                base = len(self.positions)
                self.positions.extend((p0, p1, p2))
                self.normals.extend((n, n, n))
                self.indices.extend((base, base + 1, base + 2))
        else:
            accum = [[0.0, 0.0, 0.0] for _ in range(len(t_verts))]
            for (i0, i1, i2) in tris:
                p0, p1, p2 = t_verts[i0], t_verts[i1], t_verts[i2]
                n = v_cross(v_sub(p1, p0), v_sub(p2, p0))
                for idx in (i0, i1, i2):
                    accum[idx][0] += n[0]
                    accum[idx][1] += n[1]
                    accum[idx][2] += n[2]
            base = len(self.positions)
            for i, p in enumerate(t_verts):
                self.positions.append(p)
                self.normals.append(v_norm(tuple(accum[i])))
            for (i0, i1, i2) in tris:
                self.indices.extend((base + i0, base + i1, base + i2))


# ---------------------------------------------------------------------------
# Sculpting Primitives
# ---------------------------------------------------------------------------

def make_box(sx=1.0, sy=1.0, sz=1.0, bevel=0.0):
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    if bevel <= 0.0:
        verts = [
            (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
            (-hx, -hy,  hz), (hx, -hy,  hz), (hx, hy,  hz), (-hx, hy,  hz),
        ]
        tris = [
            (0, 2, 1), (0, 3, 2),  # -Z
            (4, 5, 6), (4, 6, 7),  # +Z
            (0, 1, 5), (0, 5, 4),  # -Y
            (3, 7, 6), (3, 6, 2),  # +Y
            (0, 4, 7), (0, 7, 3),  # -X
            (1, 2, 6), (1, 6, 5),  # +X
        ]
        return verts, tris
    # Beveled box via 4-ring loft along Y
    b = min(bevel, hx * 0.45, hy * 0.45, hz * 0.45)
    rings = [
        (-hy, hx - b, hz - b),
        (-hy + b, hx, hz),
        (hy - b, hx, hz),
        (hy, hx - b, hz - b),
    ]
    return make_rect_loft(rings, cap_bottom=True, cap_top=True)


def make_rect_loft(rings, cap_bottom=True, cap_top=True):
    """rings: list of (y, hx, hz) or (y, hx, hz, x_off, z_off)."""
    verts = []
    tris = []
    n_rings = len(rings)
    for r in rings:
        if len(r) == 3:
            y, hx, hz = r
            ox, oz = 0.0, 0.0
        else:
            y, hx, hz, ox, oz = r
        verts.extend([
            (ox - hx, y, oz - hz),
            (ox + hx, y, oz - hz),
            (ox + hx, y, oz + hz),
            (ox - hx, y, oz + hz),
        ])
    for i in range(n_rings - 1):
        b0 = i * 4
        b1 = (i + 1) * 4
        for j in range(4):
            jn = (j + 1) % 4
            tris.append((b0 + j, b0 + jn, b1 + jn))
            tris.append((b0 + j, b1 + jn, b1 + j))
    if cap_bottom:
        tris.append((0, 2, 1))
        tris.append((0, 3, 2))
    if cap_top:
        t = (n_rings - 1) * 4
        tris.append((t, t + 1, t + 2))
        tris.append((t, t + 2, t + 3))
    return verts, tris


def make_lathe(profile, segments=16, cap_bottom=True, cap_top=True):
    """
    Surface of revolution around Y axis.
    profile: list of (radius, y) tuples from bottom to top.
    """
    verts = []
    tris = []
    n_rings = len(profile)
    for (r, y) in profile:
        for s in range(segments):
            ang = (2.0 * math.pi * s) / segments
            verts.append((math.cos(ang) * r, y, math.sin(ang) * r))
    for i in range(n_rings - 1):
        b0 = i * segments
        b1 = (i + 1) * segments
        for s in range(segments):
            sn = (s + 1) % segments
            tris.append((b0 + s, b1 + sn, b0 + sn))
            tris.append((b0 + s, b1 + s, b1 + sn))
    if cap_bottom and profile[0][0] > 1e-5:
        c_idx = len(verts)
        verts.append((0.0, profile[0][1], 0.0))
        for s in range(segments):
            sn = (s + 1) % segments
            tris.append((c_idx, s, sn))
    if cap_top and profile[-1][0] > 1e-5:
        c_idx = len(verts)
        verts.append((0.0, profile[-1][1], 0.0))
        top_b = (n_rings - 1) * segments
        for s in range(segments):
            sn = (s + 1) % segments
            tris.append((c_idx, top_b + sn, top_b + s))
    return verts, tris


def make_ellipsoid_loft(rings, segments=14, cap_bottom=True, cap_top=True):
    """
    Sculpted organic loft along arbitrary centerline!
    rings: list of (cx, cy, cz, rx, rz) or (cx, cy, cz, rx, rz, tilt_x).
    """
    verts = []
    tris = []
    n_rings = len(rings)
    for r in rings:
        cx, cy, cz, rx, rz = r[0], r[1], r[2], r[3], r[4]
        tx = r[5] if len(r) > 5 else 0.0
        for s in range(segments):
            ang = (2.0 * math.pi * s) / segments
            lx = math.cos(ang) * rx
            lz = math.sin(ang) * rz
            ly = 0.0
            if tx:
                p = rot_x((lx, ly, lz), tx)
                lx, ly, lz = p
            verts.append((cx + lx, cy + ly, cz + lz))
    for i in range(n_rings - 1):
        b0 = i * segments
        b1 = (i + 1) * segments
        for s in range(segments):
            sn = (s + 1) % segments
            tris.append((b0 + s, b1 + sn, b0 + sn))
            tris.append((b0 + s, b1 + s, b1 + sn))
    if cap_bottom:
        r0 = rings[0]
        c_idx = len(verts)
        verts.append((r0[0], r0[1], r0[2]))
        for s in range(segments):
            sn = (s + 1) % segments
            tris.append((c_idx, s, sn))
    if cap_top:
        r1 = rings[-1]
        c_idx = len(verts)
        verts.append((r1[0], r1[1], r1[2]))
        tb = (n_rings - 1) * segments
        for s in range(segments):
            sn = (s + 1) % segments
            tris.append((c_idx, tb + sn, tb + s))
    return verts, tris


def make_sphere(radius=0.5, seg_u=14, seg_v=10, sx=1.0, sy=1.0, sz=1.0):
    verts = []
    tris = []
    # Bottom pole
    verts.append((0.0, -radius * sy, 0.0))
    for iv in range(1, seg_v):
        phi = -math.pi * 0.5 + math.pi * iv / seg_v
        y = math.sin(phi) * radius * sy
        rr = math.cos(phi) * radius
        for iu in range(seg_u):
            theta = 2.0 * math.pi * iu / seg_u
            verts.append((math.cos(theta) * rr * sx, y, math.sin(theta) * rr * sz))
    # Top pole
    top_idx = len(verts)
    verts.append((0.0, radius * sy, 0.0))

    # Bottom cap
    for iu in range(seg_u):
        iun = (iu + 1) % seg_u
        tris.append((0, 1 + iu, 1 + iun))
    # Middle bands
    for iv in range(seg_v - 2):
        b0 = 1 + iv * seg_u
        b1 = 1 + (iv + 1) * seg_u
        for iu in range(seg_u):
            iun = (iu + 1) % seg_u
            tris.append((b0 + iu, b1 + iun, b0 + iun))
            tris.append((b0 + iu, b1 + iu, b1 + iun))
    # Top cap
    tb = 1 + (seg_v - 2) * seg_u
    for iu in range(seg_u):
        iun = (iu + 1) % seg_u
        tris.append((top_idx, tb + iun, tb + iu))
    return verts, tris


def make_cylinder(r_bottom=0.5, r_top=0.5, height=1.0, segments=14):
    return make_lathe(
        [(r_bottom, -height * 0.5), (r_top, height * 0.5)],
        segments=segments,
        cap_bottom=True,
        cap_top=True,
    )


def make_torus(major_r=0.4, minor_r=0.05, seg_major=20, seg_minor=10):
    verts = []
    tris = []
    for i in range(seg_major):
        u = 2.0 * math.pi * i / seg_major
        cu, su = math.cos(u), math.sin(u)
        for j in range(seg_minor):
            v = 2.0 * math.pi * j / seg_minor
            cv, sv = math.cos(v), math.sin(v)
            r = major_r + minor_r * cv
            verts.append((r * cu, minor_r * sv, r * su))
    for i in range(seg_major):
        inext = (i + 1) % seg_major
        for j in range(seg_minor):
            jnext = (j + 1) % seg_minor
            a = i * seg_minor + j
            b = inext * seg_minor + j
            c = inext * seg_minor + jnext
            d = i * seg_minor + jnext
            tris.append((a, c, b))
            tris.append((a, d, c))
    return verts, tris


def make_blade_curve(points, width_profile, thickness=0.03):
    """
    Builds a curved, double-beveled sword blade along a 2D spine in YZ plane.
    points: list of (y, z) spine points
    width_profile: list of blade widths along spine
    """
    verts = []
    tris = []
    n = len(points)
    for i, ((y, z), w) in enumerate(zip(points, width_profile)):
        # Cross-section diamond: left edge, top spine, right edge, bottom spine
        hw = w * 0.5
        ht = thickness * 0.5 * max(0.2, 1.0 - 0.65 * (i / max(1, n - 1)))
        verts.extend([
            (0.0, y, z - hw),   # sharp front edge
            (ht,  y, z),        # right fuller ridge
            (0.0, y, z + hw),   # back edge
            (-ht, y, z),        # left fuller ridge
        ])
    for i in range(n - 1):
        b0 = i * 4
        b1 = (i + 1) * 4
        for j in range(4):
            jn = (j + 1) % 4
            tris.append((b0 + j, b1 + jn, b0 + jn))
            tris.append((b0 + j, b1 + j, b1 + jn))
    # Cap base
    tris.append((0, 1, 2))
    tris.append((0, 2, 3))
    # Cap tip
    t = (n - 1) * 4
    tris.append((t, t + 2, t + 1))
    tris.append((t, t + 3, t + 2))
    return verts, tris


# ---------------------------------------------------------------------------
# GLB Model Builder
# ---------------------------------------------------------------------------

class GLBModel:
    """Assembles named parts & PBR materials and writes a valid glTF 2.0 .glb file."""

    def __init__(self, name="Model"):
        self.name = name
        self.materials = {}   # mat_name -> dict
        self.nodes = {}       # node_name -> dict of mat_name -> MeshPart

    def add_material(self, name, color, metallic=0.0, roughness=0.75, emissive=None, double_sided=False):
        r, g, b = color[0], color[1], color[2]
        a = color[3] if len(color) > 3 else 1.0
        mat = {
            "name": name,
            "pbrMetallicRoughness": {
                "baseColorFactor": [float(r), float(g), float(b), float(a)],
                "metallicFactor": float(metallic),
                "roughnessFactor": float(roughness),
            },
        }
        if emissive is not None:
            mat["emissiveFactor"] = [float(emissive[0]), float(emissive[1]), float(emissive[2])]
        if double_sided:
            mat["doubleSided"] = True
        self.materials[name] = mat

    def _get_part(self, node_name, mat_name):
        if node_name not in self.nodes:
            self.nodes[node_name] = {}
        if mat_name not in self.nodes[node_name]:
            self.nodes[node_name][mat_name] = MeshPart(mat_name)
        return self.nodes[node_name][mat_name]

    def add(self, node_name, mat_name, geom, pos=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), flat=False):
        verts, tris = geom
        part = self._get_part(node_name, mat_name)
        part.add_triangles(verts, tris, flat=flat, pos=pos, rot=rot, scale=scale)

    def export_glb(self, filepath):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        mat_names = list(self.materials.keys())
        mat_index = {m: i for i, m in enumerate(mat_names)}
        gltf_materials = [self.materials[m] for m in mat_names]

        bin_data = bytearray()
        buffer_views = []
        accessors = []
        gltf_meshes = []
        gltf_nodes = []
        child_node_indices = []

        def append_buffer(raw_bytes, target):
            # 4-byte alignment
            while len(bin_data) % 4 != 0:
                bin_data.append(0)
            offset = len(bin_data)
            bin_data.extend(raw_bytes)
            bv_idx = len(buffer_views)
            buffer_views.append({
                "buffer": 0,
                "byteOffset": offset,
                "byteLength": len(raw_bytes),
                "target": target,
            })
            return bv_idx

        for node_name, parts_by_mat in self.nodes.items():
            primitives = []
            for mat_name, part in parts_by_mat.items():
                if not part.indices:
                    continue

                # Positions
                pos_bytes = bytearray()
                min_p = [1e30, 1e30, 1e30]
                max_p = [-1e30, -1e30, -1e30]
                for (x, y, z) in part.positions:
                    pos_bytes.extend(struct.pack("<fff", x, y, z))
                    if x < min_p[0]: min_p[0] = x
                    if y < min_p[1]: min_p[1] = y
                    if z < min_p[2]: min_p[2] = z
                    if x > max_p[0]: max_p[0] = x
                    if y > max_p[1]: max_p[1] = y
                    if z > max_p[2]: max_p[2] = z
                pos_bv = append_buffer(pos_bytes, 34962)  # ARRAY_BUFFER
                pos_acc = len(accessors)
                accessors.append({
                    "bufferView": pos_bv,
                    "componentType": 5126,  # FLOAT
                    "count": len(part.positions),
                    "type": "VEC3",
                    "min": min_p,
                    "max": max_p,
                })

                # Normals
                nrm_bytes = bytearray()
                for (nx, ny, nz) in part.normals:
                    nrm_bytes.extend(struct.pack("<fff", nx, ny, nz))
                nrm_bv = append_buffer(nrm_bytes, 34962)
                nrm_acc = len(accessors)
                accessors.append({
                    "bufferView": nrm_bv,
                    "componentType": 5126,  # FLOAT
                    "count": len(part.normals),
                    "type": "VEC3",
                })

                # Indices
                use_uint32 = len(part.positions) > 65535
                idx_bytes = bytearray()
                if use_uint32:
                    for idx in part.indices:
                        idx_bytes.extend(struct.pack("<I", idx))
                    comp_type = 5125  # UNSIGNED_INT
                else:
                    for idx in part.indices:
                        idx_bytes.extend(struct.pack("<H", idx))
                    comp_type = 5123  # UNSIGNED_SHORT
                idx_bv = append_buffer(idx_bytes, 34963)  # ELEMENT_ARRAY_BUFFER
                idx_acc = len(accessors)
                accessors.append({
                    "bufferView": idx_bv,
                    "componentType": comp_type,
                    "count": len(part.indices),
                    "type": "SCALAR",
                })

                primitives.append({
                    "attributes": {
                        "POSITION": pos_acc,
                        "NORMAL": nrm_acc,
                    },
                    "indices": idx_acc,
                    "material": mat_index[mat_name],
                })

            if primitives:
                mesh_idx = len(gltf_meshes)
                gltf_meshes.append({"name": node_name, "primitives": primitives})
                node_idx = len(gltf_nodes)
                gltf_nodes.append({"name": node_name, "mesh": mesh_idx})
                child_node_indices.append(node_idx)

        # Root container node
        root_idx = len(gltf_nodes)
        gltf_nodes.append({
            "name": self.name,
            "children": child_node_indices,
        })

        while len(bin_data) % 4 != 0:
            bin_data.append(0)

        gltf = {
            "asset": {
                "version": "2.0",
                "generator": "Alpamish-3D-Sculptor",
            },
            "scene": 0,
            "scenes": [{"name": self.name, "nodes": [root_idx]}],
            "nodes": gltf_nodes,
            "meshes": gltf_meshes,
            "materials": gltf_materials,
            "accessors": accessors,
            "bufferViews": buffer_views,
            "buffers": [{"byteLength": len(bin_data)}],
        }

        json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        while len(json_bytes) % 4 != 0:
            json_bytes += b" "

        total_length = 12 + 8 + len(json_bytes) + 8 + len(bin_data)
        with open(filepath, "wb") as f:
            # GLB header
            f.write(struct.pack("<4sII", b"glTF", 2, total_length))
            # JSON chunk
            f.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
            f.write(json_bytes)
            # BIN chunk
            f.write(struct.pack("<II", len(bin_data), 0x004E4942))
            f.write(bin_data)

        tri_count = sum(
            len(p.indices) // 3
            for parts in self.nodes.values()
            for p in parts.values()
        )
        return total_length, tri_count
