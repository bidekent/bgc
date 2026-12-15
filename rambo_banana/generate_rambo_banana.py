#!/usr/bin/env python3
"""Parametrischer Generator: Banane im Rambo-Look als STL + 4 PNG-Renders.

Erzeugt 'rambo_banana.stl' (Binaer-STL) sowie Renders von vorne, rechts,
hinten und links. Nur Standardbibliothek + numpy + matplotlib noetig.
"""

import struct
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# ----------------- Parameter (mm) -----------------
LENGTH = 120.0        # Spannweite des Bananbogens
ARC_ANGLE = np.pi / 1.6   # Kruemmungswinkel des Bogens (~112 Grad)
BODY_R_MAX = 16.0     # Maximaler Radius der Banane
SEG_ALONG = 140        # Unterteilung entlang des Bogens
SEG_AROUND = 36        # Unterteilung des Umfangs
FACETS = 0            # 0 = runder Querschnitt, >0 = facettiert (z.B. 5)
HEADBAND_R = 3.2      # Radius des Stirnband-Querschnitts (Torusschlauch)
BELT_N = 9            # Anzahl Patronen auf dem Munitionsguertel
BELT_R = 3.0          # Patronenradius
BROW_W, BROW_H, BROW_L = 3.0, 1.2, 9.0   # Augenbrauen (wueteend)
MOUTH_W, MOUTH_H, MOUTH_L = 2.2, 1.2, 10.0  # grimmiger Mund

VERTS = []
TRIS = []
PART_COLORS = []  # Farbe je Dreieck (nur fuer den Render)


def add_mesh(v, t, color=(0.95, 0.85, 0.1)):
    off = len(VERTS)
    VERTS.extend(v)
    n = len(t)
    TRIS.extend(((a + off, b + off, c + off) for a, b, c in t))
    PART_COLORS.extend([color] * n)


def rot(p, ang, axis="z"):
    c, s = np.cos(ang), np.sin(ang)
    if axis == "z":
        return np.stack([p[:, 0] * c - p[:, 1] * s,
                         p[:, 0] * s + p[:, 1] * c, p[:, 2]], axis=1)
    return np.stack([p[:, 0] * c - p[:, 2] * s, p[:, 1],
                     p[:, 0] * s + p[:, 2] * c], axis=1)


def banana_center(t):
    """Mittellinie: Kreisbogen in der y-z-Ebene."""
    R = LENGTH / ARC_ANGLE
    ang = (t - 0.5) * ARC_ANGLE
    return np.array([0.0, R * np.sin(ang), R * (1 - np.cos(ang))])


def banana_radius(t):
    """Radiusprofil: an beiden Enden spitz zulaufend."""
    return BODY_R_MAX * np.sin(np.clip(t, 0, 1) * np.pi) ** 0.8


def make_banana_body():
    vs, ts = [], []
    for i in range(SEG_ALONG + 1):
        t = i / SEG_ALONG
        c = banana_center(t)
        ang = (t - 0.5) * ARC_ANGLE
        # lokales Koordinatensystem des Bogens
        ty = np.array([np.cos(ang), 0.0, 0.0])
        # Tangente
        tang = np.array([0.0, np.cos(ang), np.sin(ang)])
        side = np.array([1.0, 0.0, 0.0])
        up = np.cross(tang, side)
        r = banana_radius(t)
        for j in range(SEG_AROUND):
            a = 2 * np.pi * j / SEG_AROUND
            rr = r if FACETS <= 0 else r * (1 + 0.05 * np.cos(FACETS * a))
            d = side * (np.cos(a) * rr) + up * (np.sin(a) * rr)
            if FACETS > 0:
                a2 = round(a / (2 * np.pi) * FACETS) / FACETS * 2 * np.pi
                d = side * (np.cos(a2) * rr) + up * (np.sin(a2) * rr)
            vs.append(c + d)
    for i in range(SEG_ALONG):
        for j in range(SEG_AROUND):
            a = i * SEG_AROUND + j
            b = i * SEG_AROUND + (j + 1) % SEG_AROUND
            c = (i + 1) * SEG_AROUND + j
            d = (i + 1) * SEG_AROUND + (j + 1) % SEG_AROUND
            ts.append((a, c, b))
            ts.append((b, c, d))
    # Endkappen
    vs.append(banana_center(0.0))
    vs.append(banana_center(1.0))
    c0, c1 = len(vs) - 2, len(vs) - 1
    for j in range(SEG_AROUND):
        ts.append((c0, (j + 1) % SEG_AROUND, j))
        ts.append((c1, SEG_ALONG * SEG_AROUND + j,
                   SEG_ALONG * SEG_AROUND + (j + 1) % SEG_AROUND))
    add_mesh(vs, ts)


def make_torus(center, axis_r, tube_r, seg_major=48, seg_minor=16,
               color=(0.95, 0.85, 0.1)):
    vs, ts = [], []
    for i in range(seg_major):
        a = 2 * np.pi * i / seg_major
        ring_c = center + np.array([np.cos(a) * axis_r, 0.0, np.sin(a) * axis_r])
        for j in range(seg_minor):
            b = 2 * np.pi * j / seg_minor
            d = np.array([np.cos(a) * np.cos(b) * tube_r,
                          np.sin(b) * tube_r,
                          np.sin(a) * np.cos(b) * tube_r])
            vs.append(ring_c + d)
    for i in range(seg_major):
        for j in range(seg_minor):
            a = i * seg_minor + j
            bb = i * seg_minor + (j + 1) % seg_minor
            c = (i + 1) % seg_major * seg_minor + j
            d = (i + 1) % seg_major * seg_minor + (j + 1) % seg_minor
            ts.append((a, c, bb))
            ts.append((bb, c, d))
    add_mesh(vs, ts, color)


def make_cylinder(p0, p1, r, seg=24, caps=True, color=(0.95, 0.85, 0.1)):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    ax = p1 - p0
    ax = ax / np.linalg.norm(ax)
    ref = np.array([1.0, 0.0, 0.0]) if abs(ax[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(ax, ref); u /= np.linalg.norm(u)
    v = np.cross(ax, u)
    vs, ts = [], []
    for i, base in enumerate((p0, p1)):
        for j in range(seg):
            a = 2 * np.pi * j / seg
            vs.append(base + (u * np.cos(a) + v * np.sin(a)) * r)
    for j in range(seg):
        k = (j + 1) % seg
        ts.append((j, k, seg + k))
        ts.append((j, seg + k, seg + j))
    if caps:
        vs.extend([p0, p1])
        c0, c1 = len(vs) - 2, len(vs) - 1
        for j in range(seg):
            k = (j + 1) % seg
            ts.append((c0, k, j))
            ts.append((c1, seg + j, seg + k))
    add_mesh(vs, ts, color)


def make_box(center, size, color=(0.95, 0.85, 0.1)):
    cx, cy, cz = center
    sx, sy, sz = size
    corners = [(cx + dx * sx / 2, cy + dy * sy / 2, cz + dz * sz / 2)
               for dz in (-1, 1) for dy in (-1, 1) for dx in (-1, 1)]
    v = np.array(corners)
    tris = [(0, 1, 3), (0, 3, 2), (4, 7, 5), (4, 6, 7),
            (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6),
            (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    add_mesh(v.tolist(), tris, color)


def build():
    make_banana_body()

    # Stirnband (Rambo!) um das dickere obere Ende, leicht zur Seite geneigt
    t_head = 0.86
    hc = banana_center(t_head)
    hr = banana_radius(t_head) + 1.2
    make_torus(hc + np.array([0, 0, 0]), hr, HEADBAND_R,
               color=(0.75, 0.05, 0.05))
    # Stirnband-Knoten hinten
    make_cylinder(hc + np.array([0, hr * 0.2, hr * 0.75]),
                  hc + np.array([0, hr * 0.1, hr * 1.5]), HEADBAND_R * 0.8,
                  color=(0.75, 0.05, 0.05))

    # Munitionsguertel: Patronen diagonal ueber die Banane
    for i in range(BELT_N):
        t = 0.30 + i * 0.055
        c = banana_center(t)
        r = banana_radius(t)
        ang = (t - 0.5) * ARC_ANGLE
        # Position auf der Vorderseite, diagonal wandernd
        phase = (i / BELT_N) * 2 * np.pi * 0.75
        a = phase
        side = np.array([1.0, 0, 0])
        tang = np.array([0, np.cos(ang), np.sin(ang)])
        up = np.cross(tang, side)
        d = side * np.cos(a) + up * np.sin(a)
        p0 = c + d * (r - BELT_R * 0.4)
        p1 = c + d * (r + BELT_R * 1.6)
        make_cylinder(p0, p1, BELT_R, seg=16, color=(0.35, 0.35, 0.35))

    # Augen: grimmige Brauen + Mund am oberen Drittel, Vorderseite (+x)
    t_eye = 0.78
    ec = banana_center(t_eye)
    er = banana_radius(t_eye)
    for sgn, off in ((-1, 1), (1, 1)):
        c = ec + np.array([er * 0.85, sgn * er * 0.45, er * 0.35])
        make_box(c, (BROW_L, BROW_W, BROW_H), color=(0.2, 0.12, 0.02))
    t_m = 0.66
    mc = banana_center(t_m)
    mr = banana_radius(t_m)
    make_box(mc + np.array([mr * 0.9, 0, -mr * 0.35]),
             (MOUTH_L, MOUTH_W, MOUTH_H), color=(0.2, 0.12, 0.02))


def write_stl(path):
    V = np.array(VERTS)
    with open(path, "wb") as f:
        f.write(b"rambo banana".ljust(80, b"\0"))
        f.write(struct.pack("<I", len(TRIS)))
        for a, b, c in TRIS:
            p0, p1, p2 = V[a], V[b], V[c]
            n = np.cross(p1 - p0, p2 - p0)
            ln = np.linalg.norm(n)
            n = n / ln if ln > 0 else n
            f.write(struct.pack("<3f", *n))
            for p in (p0, p1, p2):
                f.write(struct.pack("<3f", *p))
            f.write(struct.pack("<H", 0))
    print(f"STL: {path}, {len(TRIS)} Dreiecke")


def render(path, elev, azim, title):
    V = np.array(VERTS)
    T = np.array(TRIS)
    polys = V[T]
    n = np.cross(polys[:, 1] - polys[:, 0], polys[:, 2] - polys[:, 0])
    n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
    light = np.array([0.4, -0.6, 0.8]); light /= np.linalg.norm(light)
    lam = np.clip(n @ light, 0, 1) * 0.75 + 0.25
    base = np.array(PART_COLORS)
    cols = base * (lam * 0.8 + 0.2)[:, None]

    fig = plt.figure(figsize=(8, 8), dpi=120)
    ax = fig.add_subplot(projection="3d")
    pc = Poly3DCollection(polys, facecolors=cols, edgecolors="none")
    ax.add_collection3d(pc)
    lo, hi = V.min(axis=0), V.max(axis=0)
    ctr, half = (lo + hi) / 2, (hi - lo).max() / 2 * 1.05
    ax.set_xlim(ctr[0] - half, ctr[0] + half)
    ax.set_ylim(ctr[1] - half, ctr[1] + half)
    ax.set_zlim(ctr[2] - half, ctr[2] + half)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=16, fontweight="bold")
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print("Render:", path)


if __name__ == "__main__":
    build()
    write_stl("rambo_banana.stl")
    render("render_front.png", 8, 90, "Rambo-Banane - Vorderseite")
    render("render_right.png", 8, 0, "Rambo-Banane - Rechte Seite")
    render("render_back.png", 8, -90, "Rambo-Banane - Rueckseite")
    render("render_left.png", 8, 180, "Rambo-Banane - Linke Seite")
    print("Fertig.")
