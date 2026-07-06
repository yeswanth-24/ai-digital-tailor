"""2D -> 3D body reconstruction (parametric).

Builds a lightweight 3D mesh of the subject from the extracted measurements:
the torso is lofted through elliptical cross-sections (hip, waist, chest,
shoulder), the head is a sphere, and each limb is a tapered cylinder scaled
by the measured arm/inseam lengths. This is a measurement-faithful body
*avatar* — a deliberate, documented simplification of SMPL-style model
fitting that requires no learned weights.

Exports Wavefront OBJ; units are centimetres, Y up.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .measurements import Measurements

SEGMENTS = 24  # vertices per cross-section ring


@dataclass
class Mesh:
    vertices: list[tuple[float, float, float]] = field(default_factory=list)
    faces: list[tuple[int, int, int]] = field(default_factory=list)  # 0-indexed

    def add_ring(self, cx: float, cy: float, cz: float, rx: float, rz: float) -> list[int]:
        idx = []
        for i in range(SEGMENTS):
            t = 2 * math.pi * i / SEGMENTS
            self.vertices.append((cx + rx * math.cos(t), cy, cz + rz * math.sin(t)))
            idx.append(len(self.vertices) - 1)
        return idx

    def bridge(self, ring_a: list[int], ring_b: list[int]) -> None:
        n = len(ring_a)
        for i in range(n):
            j = (i + 1) % n
            self.faces.append((ring_a[i], ring_b[i], ring_b[j]))
            self.faces.append((ring_a[i], ring_b[j], ring_a[j]))

    def cap(self, ring: list[int], cy: float) -> None:
        cx = sum(self.vertices[i][0] for i in ring) / len(ring)
        cz = sum(self.vertices[i][2] for i in ring) / len(ring)
        self.vertices.append((cx, cy, cz))
        c = len(self.vertices) - 1
        n = len(ring)
        for i in range(n):
            self.faces.append((ring[i], ring[(i + 1) % n], c))

    def to_obj(self, skin_rgb: tuple[float, float, float] | None = None) -> str:
        """OBJ export; if skin_rgb is given, every vertex carries the sampled
        skin colour (v x y z r g b — supported by Blender/MeshLab) and a
        matching MTL material is referenced."""
        lines = ["# AI Digital Tailor — parametric body reconstruction (cm, Y-up)"]
        if skin_rgb is not None:
            lines += ["mtllib avatar.mtl", "usemtl skin"]
            r, g, b = skin_rgb
            lines += [f"v {x:.2f} {y:.2f} {z:.2f} {r:.4f} {g:.4f} {b:.4f}"
                      for x, y, z in self.vertices]
        else:
            lines += [f"v {x:.2f} {y:.2f} {z:.2f}" for x, y, z in self.vertices]
        lines += [f"f {a+1} {b+1} {c+1}" for a, b, c in self.faces]
        return "\n".join(lines) + "\n"

    @staticmethod
    def skin_mtl(skin_rgb: tuple[float, float, float]) -> str:
        r, g, b = skin_rgb
        return (f"newmtl skin\nKd {r:.4f} {g:.4f} {b:.4f}\n"
                f"Ka {r*0.35:.4f} {g*0.35:.4f} {b*0.35:.4f}\nKs 0.05 0.05 0.05\nNs 8\n")


def _ellipse_radii(circumference_cm: float, depth_ratio: float = 0.75) -> tuple[float, float]:
    """Invert Ramanujan (approximately): given perimeter and b/a ratio, get (a, b)."""
    # p ≈ pi * (a+b) * k with k close to 1; solve iteratively
    a = circumference_cm / (math.pi * (1 + depth_ratio))
    for _ in range(20):
        b = a * depth_ratio
        h = ((a - b) / (a + b)) ** 2
        p = math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))
        a *= circumference_cm / p
    return a, a * depth_ratio


def _tapered_limb(mesh: Mesh, x: float, y_top: float, length: float,
                  r_top: float, r_bot: float, lean_x: float = 0.0) -> None:
    top = mesh.add_ring(x, y_top, 0.0, r_top, r_top)
    bot = mesh.add_ring(x + lean_x, y_top - length, 0.0, r_bot, r_bot)
    mesh.bridge(top, bot)
    mesh.cap(bot, y_top - length)


def reconstruct(m: Measurements) -> Mesh:
    mesh = Mesh()
    h = m.height_cm
    hip_y, waist_y, chest_y, shoulder_y = h * 0.52, h * 0.62, h * 0.72, h * 0.82

    hip_a, hip_b = _ellipse_radii(m.hip_circumference_cm, 0.80)
    waist_a, waist_b = _ellipse_radii(m.waist_circumference_cm, 0.78)
    chest_a, chest_b = _ellipse_radii(m.chest_circumference_cm, 0.72)
    shoulder_a = m.shoulder_width_cm / 2

    rings = [
        mesh.add_ring(0, hip_y, 0, hip_a, hip_b),
        mesh.add_ring(0, waist_y, 0, waist_a, waist_b),
        mesh.add_ring(0, chest_y, 0, chest_a, chest_b),
        mesh.add_ring(0, shoulder_y, 0, shoulder_a, chest_b * 0.9),
    ]
    for a, b in zip(rings, rings[1:]):
        mesh.bridge(a, b)
    mesh.cap(rings[0], hip_y)          # pelvis floor
    mesh.cap(rings[-1], shoulder_y)    # shoulder top

    # head: sphere of ~1/7.5 stature
    head_r = h / 15
    head_c = shoulder_y + head_r * 1.6
    prev = None
    for k in range(7):
        phi = math.pi * k / 6
        ring = mesh.add_ring(0, head_c + head_r * math.cos(phi), 0,
                             max(head_r * math.sin(phi), 0.4), max(head_r * math.sin(phi), 0.4))
        if prev:
            mesh.bridge(prev, ring)
        prev = ring

    # arms (hang from shoulders), legs (from hips)
    arm_r = m.chest_circumference_cm / 30
    _tapered_limb(mesh, -shoulder_a - arm_r, shoulder_y, m.arm_length_cm, arm_r, arm_r * 0.6, -2.0)
    _tapered_limb(mesh, shoulder_a + arm_r, shoulder_y, m.arm_length_cm, arm_r, arm_r * 0.6, 2.0)
    leg_r = m.hip_circumference_cm / 22
    _tapered_limb(mesh, -hip_a * 0.5, hip_y, m.inseam_cm, leg_r, leg_r * 0.45)
    _tapered_limb(mesh, hip_a * 0.5, hip_y, m.inseam_cm, leg_r, leg_r * 0.45)
    return mesh
