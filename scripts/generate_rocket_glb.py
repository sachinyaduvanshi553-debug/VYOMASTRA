"""Generate an original, lightweight educational glTF 2.0 binary (rocket.glb) for VYOMASTRA.

Model Conventions:
- Total length: 16.5 m (x in [-8.25, +8.25] m), diameter: 1.2 m (radius 0.6 m).
- Origin: Geometric midpoint (0, 0, 0).
- Model-forward axis: +X (nose cone tip at x = +8.25 m; engine nozzle at x = -8.25 m).
- Model-up axis (glTF 2.0): +Y (CesiumJS Y_UP_TO_Z_UP maps glTF +X -> Entity +X, glTF +Y -> Entity +Z).
"""
import json
import struct
from pathlib import Path
import numpy as np


def _make_cylinder_frustum(x0: float, x1: float, r0: float, r1: float, segs: int = 24):
    """Build triangle vertices and normals for a frustum along +X."""
    verts = []
    norms = []
    indices = []

    dx = x1 - x0
    dr = r1 - r0
    slope_len = np.hypot(dx, dr) or 1.0
    nx_base = -dr / slope_len
    nr_base = dx / slope_len

    for i in range(segs):
        a0 = 2.0 * np.pi * i / segs
        a1 = 2.0 * np.pi * ((i + 1) % segs) / segs
        c0, s0 = np.cos(a0), np.sin(a0)
        c1, s1 = np.cos(a1), np.sin(a1)

        base_idx = len(verts)
        verts.extend([
            [x0, r0 * c0, r0 * s0],
            [x0, r0 * c1, r0 * s1],
            [x1, r1 * c1, r1 * s1],
            [x1, r1 * c0, r1 * s0],
        ])
        norms.extend([
            [nx_base, nr_base * c0, nr_base * s0],
            [nx_base, nr_base * c1, nr_base * s1],
            [nx_base, nr_base * c1, nr_base * s1],
            [nx_base, nr_base * c0, nr_base * s0],
        ])
        indices.extend([base_idx, base_idx + 1, base_idx + 2, base_idx, base_idx + 2, base_idx + 3])

    return (
        np.array(verts, dtype=np.float32),
        np.array(norms, dtype=np.float32),
        np.array(indices, dtype=np.uint16),
    )


def _make_fin_box(x0: float, x1: float, r_inner: float, r_outer: float, thickness: float, angle_rad: float):
    """Build a thin swept fin along radial angle_rad."""
    ca, sa = np.cos(angle_rad), np.sin(angle_rad)
    tx, ty = -sa * (thickness * 0.5), ca * (thickness * 0.5)
    # 4 corner points in fin plane, extruded by +/- (tx, ty) in Y-Z
    pts = [
        (x0, r_inner * ca, r_inner * sa),
        (x1, r_inner * ca, r_inner * sa),
        (x0 + 0.4 * (x1 - x0), r_outer * ca, r_outer * sa),
        (x0, r_outer * ca, r_outer * sa),
    ]
    verts = []
    norms = []
    indices = []

    # Side 1 (+tangent) & Side 2 (-tangent)
    for sign, n_vec in [(1.0, [0.0, -sa, ca]), (-1.0, [0.0, sa, -ca])]:
        base = len(verts)
        for px, py, pz in pts:
            verts.append([px, py + sign * tx, pz + sign * ty])
            norms.append(n_vec)
        if sign > 0:
            indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])
        else:
            indices.extend([base, base + 2, base + 1, base, base + 3, base + 2])

    return (
        np.array(verts, dtype=np.float32),
        np.array(norms, dtype=np.float32),
        np.array(indices, dtype=np.uint16),
    )


def build_rocket_glb(out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Assemble 4 distinct meshes/primitives with aerospace colors
    # 1. Nose cone (+5.5 to +8.25 m) - Gold/Champagne tip
    v_nose, n_nose, i_nose = _make_cylinder_frustum(5.5, 8.25, 0.60, 0.02, 24)
    # 2. Main cylindrical body (-6.75 to +5.5 m) - Aerospace silver
    v_body, n_body, i_body = _make_cylinder_frustum(-6.75, 5.5, 0.60, 0.60, 24)
    # 3. Engine nozzle (-8.25 to -6.75 m) - Dark graphite
    v_nozzle, n_nozzle, i_nozzle = _make_cylinder_frustum(-8.25, -6.75, 0.48, 0.28, 24)
    # 4. 4 aerodynamic fins (-6.75 to -4.5 m)
    fin_parts = [_make_fin_box(-6.75, -4.5, 0.58, 1.35, 0.06, ang) for ang in (0.0, np.pi / 2, np.pi, 3 * np.pi / 2)]
    v_fins = np.concatenate([p[0] for p in fin_parts], axis=0)
    n_fins = np.concatenate([p[1] for p in fin_parts], axis=0)
    fin_idx_list = []
    offset = 0
    for vp, _, ip in fin_parts:
        fin_idx_list.append(ip + offset)
        offset += len(vp)
    i_fins = np.concatenate(fin_idx_list, axis=0)

    parts = [
        ("NoseCone", v_nose, n_nose, i_nose, 0),
        ("MainBody", v_body, n_body, i_body, 1),
        ("EngineNozzle", v_nozzle, n_nozzle, i_nozzle, 2),
        ("AeroFins", v_fins, n_fins, i_fins, 3),
    ]

    bin_chunks = bytearray()
    buffer_views = []
    accessors = []
    primitives = []

    def _append_bytes(data: bytes) -> tuple[int, int]:
        offset_b = len(bin_chunks)
        bin_chunks.extend(data)
        while len(bin_chunks) % 4 != 0:
            bin_chunks.append(0)
        return offset_b, len(data)

    for _name, verts, norms, idxs, mat_idx in parts:
        # Position accessor
        v_off, v_len = _append_bytes(verts.tobytes())
        bv_v = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": v_off, "byteLength": v_len, "target": 34962})
        acc_v = len(accessors)
        accessors.append({
            "bufferView": bv_v,
            "componentType": 5126,
            "count": int(len(verts)),
            "type": "VEC3",
            "min": [float(x) for x in verts.min(axis=0)],
            "max": [float(x) for x in verts.max(axis=0)],
        })

        # Normal accessor
        n_off, n_len = _append_bytes(norms.tobytes())
        bv_n = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": n_off, "byteLength": n_len, "target": 34962})
        acc_n = len(accessors)
        accessors.append({
            "bufferView": bv_n,
            "componentType": 5126,
            "count": int(len(norms)),
            "type": "VEC3",
        })

        # Index accessor
        i_off, i_len = _append_bytes(idxs.tobytes())
        bv_i = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": i_off, "byteLength": i_len, "target": 34963})
        acc_i = len(accessors)
        accessors.append({
            "bufferView": bv_i,
            "componentType": 5123,
            "count": int(len(idxs)),
            "type": "SCALAR",
        })

        primitives.append({
            "attributes": {"POSITION": acc_v, "NORMAL": acc_n},
            "indices": acc_i,
            "material": mat_idx,
        })

    gltf = {
        "asset": {"version": "2.0", "generator": "VYOMASTRA Educational Rocket Generator"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "VYM_EDU_1"}],
        "meshes": [{"name": "RocketMesh", "primitives": primitives}],
        "materials": [
            {"name": "NoseMat", "pbrMetallicRoughness": {"baseColorFactor": [0.776, 0.651, 0.420, 1.0], "metallicFactor": 0.4, "roughnessFactor": 0.4}},
            {"name": "BodyMat", "pbrMetallicRoughness": {"baseColorFactor": [0.784, 0.816, 0.855, 1.0], "metallicFactor": 0.3, "roughnessFactor": 0.5}},
            {"name": "NozzleMat", "pbrMetallicRoughness": {"baseColorFactor": [0.20, 0.25, 0.33, 1.0], "metallicFactor": 0.7, "roughnessFactor": 0.35}},
            {"name": "FinMat", "pbrMetallicRoughness": {"baseColorFactor": [0.31, 0.655, 0.710, 1.0], "metallicFactor": 0.4, "roughnessFactor": 0.45}},
        ],
        "buffers": [{"byteLength": len(bin_chunks)}],
        "bufferViews": buffer_views,
        "accessors": accessors,
    }

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_chunks)
    with open(out_path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total_len))
        f.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
        f.write(json_bytes)
        f.write(struct.pack("<II", len(bin_chunks), 0x004E4942))
        f.write(bytes(bin_chunks))


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "frontend" / "public" / "models" / "rocket" / "rocket.glb"
    build_rocket_glb(target)
    print(f"Generated {target} ({target.stat().st_size} bytes)")
