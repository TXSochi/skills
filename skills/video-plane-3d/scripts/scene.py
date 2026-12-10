"""Aviation Flight Explainer 3D - procedural Blender scene (Workbench, 1080x1920).

Usage:
  python3 scene.py preview 12.5 30.0 ...      -> preview PNGs at those seconds
  python3 scene.py render START END OUTDIR   -> JPEG frames START..END-1
  python3 scene.py save out.blend
"""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T
import flow as F

FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def col(h, a=1.0):
    return (*srgb(h), a)


PAL = dict(
    body="#f6f7f9", wing="#dfe4ea", surf="#cfd6de", navy="#1d3557", dark="#1b2430",
    engine="#c9d1da", gear="#8b95a1", tire="#2b2f36", hl="#ff6b35",
    ground="#9ad68c", grass2="#8bcb7e", runway="#4a5260", mark="#ffffff",
    tree="#3f8f5a", tree2="#5aa86c", cloud="#ffffff", bldg="#e9ecef", bldg2="#adb5bd",
    thrust="#ffb703", drag="#e63946", lift="#3a86ff", weight="#8338ec",
    tunnel_bg="#10213a", airfoil="#f1f3f5", fast="#ff7b54", slow="#4cc9f0", neutral="#dbe4ee",
    down="#c77dff",
)

# --------------------------------------------------------------------------- utils

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def new_obj(name, mesh, parent=None, color="#ffffff", smooth=False):
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    ob.color = col(color) if isinstance(color, str) else color
    if smooth and mesh is not None and hasattr(mesh, "polygons"):
        for p in mesh.polygons:
            p.use_smooth = True
    return ob


def empty(name, parent=None, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    return ob


def mesh_from_bm(bm, name):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def loft(sections, name, cap=True):
    """sections: list of lists of Vector, same length, closed loops."""
    bm = bmesh.new()
    rings = [[bm.verts.new(v) for v in s] for s in sections]
    n = len(sections[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    return mesh_from_bm(bm, name)


def ico(bm, center, r, sub=2):
    m = Matrix.Translation(center) @ Matrix.Diagonal((r[0], r[1], r[2], 1)) if isinstance(r, tuple) else \
        Matrix.Translation(center) @ Matrix.Scale(r, 4)
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0, matrix=m)


def uv_sphere_mesh(name, seg=24, rings=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    return mesh_from_bm(bm, name)


def cyl_mesh(name, r1, r2, depth, seg=24, axis="Z", base=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    if base:
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, depth / 2))
    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.radians(90), 3, "Y"))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.radians(90), 3, "X"))
    return mesh_from_bm(bm, name)


def box_mesh(name, sx, sy, sz):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1)))
    return mesh_from_bm(bm, name)


def text_obj(name, body, size=1.0, color="#ffffff", parent=None, align="CENTER", extrude=0.03):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.color = col(color)
    return ob


# --------------------------------------------------------------------------- airfoil

def naca(u, t=0.13, m=0.02, p=0.4):
    yt = 5 * t * (0.2969 * math.sqrt(u) - 0.1260 * u - 0.3516 * u ** 2 + 0.2843 * u ** 3 - 0.1036 * u ** 4)
    if m == 0:
        yc = 0.0
    elif u < p:
        yc = m / p ** 2 * (2 * p * u - u * u)
    else:
        yc = m / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * u - u * u)
    return yc, yt


def profile(u0, u1, t, m, n=10):
    us = [u0 + (u1 - u0) * (1 - math.cos(math.pi * k / n)) / 2 for k in range(n + 1)]
    up = [(u, naca(u, t, m)[0] + naca(u, t, m)[1]) for u in us]
    lo = [(u, naca(u, t, m)[0] - naca(u, t, m)[1]) for u in reversed(us)]
    pts = up + lo
    # drop duplicate end points where thickness is zero
    clean = []
    for q in pts:
        if not clean or (abs(q[0] - clean[-1][0]) > 1e-6 or abs(q[1] - clean[-1][1]) > 1e-6):
            clean.append(q)
    if abs(clean[0][0] - clean[-1][0]) < 1e-6 and abs(clean[0][1] - clean[-1][1]) < 1e-6:
        clean.pop()
    return clean


class Surface:
    """A lifting surface defined by root & tip leading edge, chords, chord and thickness dirs."""

    def __init__(self, le0, le1, c0, c1, d, n, t, m):
        self.le0, self.le1 = Vector(le0), Vector(le1)
        self.c0, self.c1 = c0, c1
        self.d, self.n = Vector(d), Vector(n)
        self.t, self.m = t, m

    def at(self, s):
        return self.le0.lerp(self.le1, s), self.c0 + (self.c1 - self.c0) * s

    def point(self, s, u, y):
        le, c = self.at(s)
        return le + self.d * (u * c) + self.n * (y * c)

    def piece(self, name, s0, s1, u0, u1, parent, color, nspan=1, plate=None):
        secs = []
        for k in range(nspan + 1):
            s = s0 + (s1 - s0) * k / nspan
            if plate:
                us = [u0 + (u1 - u0) * i / 6 for i in range(7)]
                top = [(u, sum(naca(u, self.t, self.m)) + plate[0]) for u in us]
                bot = [(u, sum(naca(u, self.t, self.m)) + plate[0] - plate[1]) for u in reversed(us)]
                pts = top + bot
            else:
                pts = profile(u0, u1, self.t, self.m)
            secs.append([self.point(s, u, y) for u, y in pts])
        me = loft(secs, name)
        return new_obj(name, me, parent, color)

    def hinge_frame(self, s0, s1, u, ref_y):
        a = self.point(s0, u, naca(u, self.t, self.m)[0])
        b = self.point(s1, u, naca(u, self.t, self.m)[0])
        y = (b - a).normalized()
        if y.dot(Vector(ref_y)) < 0:
            y = -y
        x = self.d - y * self.d.dot(y)
        x.normalize()
        z = x.cross(y)
        R = Matrix((x, y, z)).transposed().to_4x4()
        return Matrix.Translation(a) @ R


MOVERS = {}


def hinged(ob, frame):
    """Re-express mesh in hinge frame so we can rotate about local Y."""
    inv = frame.inverted()
    ob.data.transform(inv)
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_basis = frame
    MOVERS[ob.name] = frame


def set_hinge(ob, angle_deg, slide=(0, 0, 0)):
    fr = MOVERS[ob.name]
    ob.matrix_basis = fr @ Matrix.Translation(slide) @ Matrix.Rotation(math.radians(angle_deg), 4, "Y")


# --------------------------------------------------------------------------- aircraft

PARTS = {}


def build_aircraft():
    root = empty("PlaneRoot")
    body = empty("Body", root, (0.5, 0, 2.2))
    PARTS["root"], PARTS["body"] = root, body

    # fuselage
    sec = [(7.6, 0.03, -0.10), (7.45, 0.33, -0.12), (7.1, 0.62, -0.09), (6.5, 0.86, -0.04), (5.7, 0.99, 0.0),
           (4.5, 1.0, 0.0), (-3.0, 1.0, 0.0), (-4.4, 0.88, 0.14), (-5.6, 0.62, 0.36), (-6.6, 0.32, 0.58),
           (-7.15, 0.08, 0.68)]
    rings = []
    seg = 28
    for x, r, zc in sec:
        rings.append([Vector((x, r * math.cos(2 * math.pi * i / seg), zc + r * math.sin(2 * math.pi * i / seg)))
                      for i in range(seg)])
    new_obj("Fuselage", loft(rings, "Fuselage"), body, PAL["body"], smooth=True)
    # belly fairing
    bf = new_obj("BellyFairing", uv_sphere_mesh("bf"), body, PAL["body"], smooth=True)
    bf.location = (-0.4, 0, -0.72)
    bf.scale = (3.5, 1.28, 0.56)
    # cockpit glass
    ck = new_obj("Cockpit", uv_sphere_mesh("ck"), body, PAL["dark"], smooth=True)
    ck.location = (6.55, 0, 0.36)
    ck.scale = (0.55, 0.74, 0.22)
    ck.rotation_euler = (0, math.radians(18), 0)
    # cabin windows
    wm = uv_sphere_mesh("win", 10, 6)
    for side in (1, -1):
        for i in range(22):
            w = new_obj(f"Win{side}_{i}", wm, body, PAL["dark"], smooth=True)
            w.location = (-3.2 + i * 0.4, side * 0.965, 0.3)
            w.scale = (0.1, 0.06, 0.13)
    # tail stripe on fin is done via fin colour

    # wings
    for side, tag in ((-1, "R"), (1, "L")):
        S = Surface(le0=(2.3, side * 0.5, -0.55), le1=(-1.5, side * 7.6, 0.18), c0=4.3, c1=1.4,
                    d=(-1, 0, 0), n=(0, 0, 1), t=0.13, m=0.02)
        PARTS["wing" + tag] = S
        S.piece(f"WingMain{tag}", 0.0, 1.0, 0.12, 0.72, body, PAL["wing"])
        S.piece(f"WingTEa{tag}", 0.60, 0.665, 0.72, 1.0, body, PAL["wing"])
        S.piece(f"WingTEb{tag}", 0.95, 1.0, 0.72, 1.0, body, PAL["wing"])
        # winglet
        tip_le, tip_c = S.at(1.0)
        wl = Surface(le0=tip_le, le1=tip_le + Vector((-0.9, side * 0.25, 1.4)), c0=tip_c, c1=0.55,
                     d=(-1, 0, 0), n=(0, side * -1.0, 0), t=0.10, m=0.0)
        wl.piece(f"Winglet{tag}", 0, 1, 0, 1, body, PAL["navy"])
        # slats
        sl = S.piece(f"Slat{tag}", 0.08, 0.98, 0.0, 0.12, body, PAL["surf"])
        hinged(sl, S.hinge_frame(0.08, 0.98, 0.12, (0, -1, 0)))
        # flaps
        fl = S.piece(f"Flap{tag}", 0.0, 0.60, 0.72, 1.0, body, PAL["surf"])
        hinged(fl, S.hinge_frame(0.0, 0.60, 0.72, (0, -1, 0)))
        # aileron
        ai = S.piece(f"Aileron{tag}", 0.665, 0.95, 0.72, 1.0, body, PAL["surf"])
        hinged(ai, S.hinge_frame(0.665, 0.95, 0.72, (0, -1, 0)))
        # spoilers (upper-surface plates)
        for k, (s0, s1) in enumerate(((0.13, 0.33), (0.34, 0.55))):
            sp = S.piece(f"Spoiler{tag}{k}", s0, s1, 0.50, 0.71, body, PAL["surf"], plate=(0.006, 0.016))
            hinged(sp, S.hinge_frame(s0, s1, 0.50, (0, -1, 0)))
        # engine
        le, c = S.at(0.33)
        cx, cy, cz = le.x + 0.35, le.y, le.z - 0.98
        eng = empty(f"Engine{tag}", body, (cx, cy, cz))
        PARTS["engine" + tag] = eng
        prof_f = [(1.75, 0.50), (1.62, 0.64), (1.3, 0.68), (0.0, 0.66)]
        prof_s = [(0.0, 0.66), (-0.9, 0.58), (-1.45, 0.40), (-1.6, 0.30)]
        segn = 28

        def nac(prof, name, color):
            rr = [[Vector((x, r * math.cos(2 * math.pi * i / segn), r * math.sin(2 * math.pi * i / segn)))
                   for i in range(segn)] for x, r in prof]
            return new_obj(name, loft(rr, name), eng, color, smooth=True)

        nac(prof_f, f"NacelleF{tag}", PAL["engine"])
        sleeve = nac(prof_s, f"Sleeve{tag}", PAL["engine"])
        PARTS["sleeve" + tag] = sleeve
        core = new_obj(f"Core{tag}", cyl_mesh("core", 0.56, 0.5, 1.4, 24, "X"), eng, PAL["dark"], smooth=True)
        core.location = (-0.55, 0, 0)
        intake = new_obj(f"Intake{tag}", cyl_mesh("intk", 0.52, 0.52, 0.05, 28, "X"), eng, PAL["dark"])
        intake.location = (1.68, 0, 0)
        spin = new_obj(f"Spinner{tag}", cyl_mesh("spin", 0.16, 0.0, 0.35, 16, "X"), eng, PAL["engine"], smooth=True)
        spin.location = (1.85, 0, 0)
        cone = new_obj(f"ExhaustCone{tag}", cyl_mesh("exc", 0.05, 0.26, 0.7, 16, "X"), eng, PAL["gear"], smooth=True)
        cone.location = (-1.85, 0, 0)
        pylon = new_obj(f"Pylon{tag}", box_mesh("py", 2.4, 0.18, 0.9), eng, PAL["wing"])
        pylon.location = (-0.2, 0, 0.78)
        # reverser arrows (hidden until deployed)
        for k, ang in enumerate((40, 140, 220, 320)):
            a = new_obj(f"RevArrow{tag}{k}", arrow_mesh(1.6, 0.07, 0.2), eng, PAL["drag"])
            a.rotation_mode = "XYZ"
            PARTS.setdefault("revarrows", []).append((a, ang, tag))

        # main gear
        gy = side * 1.85
        mg = empty(f"MainGear{tag}", body, (-0.5, gy, -0.62))
        PARTS["mgear" + tag] = (mg, side)
        st = new_obj(f"MGStrut{tag}", cyl_mesh("mgs", 0.11, 0.11, 1.15, 12, base=True), mg, PAL["gear"])
        st.rotation_euler = (math.pi, 0, 0)
        for dx in (-0.48, 0.48):
            wh = new_obj(f"MGWheel{tag}{dx}", cyl_mesh("whl", 0.45, 0.45, 0.32, 20, "Y"), mg, PAL["tire"], smooth=True)
            wh.location = (dx, 0, -1.13)
            hub = new_obj(f"MGHub{tag}{dx}", cyl_mesh("hub", 0.2, 0.2, 0.34, 14, "Y"), mg, PAL["gear"])
            hub.location = (dx, 0, -1.13)
        bogie = new_obj(f"MGBogie{tag}", box_mesh("bg", 1.1, 0.14, 0.12), mg, PAL["gear"])
        bogie.location = (0, 0, -1.13)

    # nose gear
    ng = empty("NoseGear", body, (5.5, 0, -0.78))
    PARTS["ngear"] = ng
    st = new_obj("NGStrut", cyl_mesh("ngs", 0.09, 0.09, 1.05, 12, base=True), ng, PAL["gear"])
    st.rotation_euler = (math.pi, 0, 0)
    for dy in (-0.2, 0.2):
        wh = new_obj(f"NGWheel{dy}", cyl_mesh("nwh", 0.38, 0.38, 0.22, 20, "Y"), ng, PAL["tire"], smooth=True)
        wh.location = (0, dy, -1.04)

    # horizontal stabiliser
    for side, tag in ((-1, "R"), (1, "L")):
        H = Surface(le0=(-4.5, side * 0.35, 0.42), le1=(-6.35, side * 3.5, 0.78), c0=2.3, c1=0.95,
                    d=(-1, 0, 0), n=(0, 0, 1), t=0.10, m=0.0)
        H.piece(f"Stab{tag}", 0, 1, 0, 0.62, body, PAL["wing"])
        el = H.piece(f"Elevator{tag}", 0.04, 1, 0.62, 1.0, body, PAL["surf"])
        hinged(el, H.hinge_frame(0.04, 1, 0.62, (0, -1, 0)))
    # vertical fin
    V = Surface(le0=(-4.1, 0, 0.55), le1=(-6.5, 0, 4.3), c0=3.0, c1=1.25, d=(-1, 0, 0), n=(0, 1, 0), t=0.10, m=0.0)
    V.piece("Fin", 0, 1, 0, 0.62, body, PAL["navy"], nspan=1)
    ru = V.piece("Rudder", 0.05, 1, 0.62, 1.0, body, PAL["navy"])
    hinged(ru, V.hinge_frame(0.05, 1, 0.62, (0, 0, 1)))

    # force arrows + labels
    fa = {}
    specs = dict(
        thrust=((3.6, -3.4, -1.27), (0, math.radians(90), 0), 4.0, "THRUST", (-1.2, 0, -1.3)),
        drag=((-7.4, 0, 0.6), (0, math.radians(-90), 0), 3.0, "DRAG", (0.3, 0, 1.4)),
        lift=((-0.2, 0, 1.25), (0, 0, 0), 8.0, "LIFT", (0, 0, 1.2)),
        weight=((-0.2, 0, -1.3), (math.pi, 0, 0), 6.5, "WEIGHT", (0, 0, -1.2)),
    )
    for k, (loc, rot, L, label, loff) in specs.items():
        piv = empty(f"F_{k}", body, loc)
        a = new_obj(f"Arrow_{k}", arrow_mesh(L, 0.2, 0.55), piv, PAL[k])
        a.rotation_euler = rot
        tip = Vector(loc) + (Matrix.Rotation(rot[0], 3, "X") @ Matrix.Rotation(rot[1], 3, "Y") @ Vector((0, 0, L)))
        tx = text_obj(f"Lbl_{k}", label, 1.35, PAL[k], None)
        tx["local"] = tuple(tip + Vector(loff))
        fa[k] = (piv, tx)
    PARTS["forces"] = fa
    return root


def arrow_mesh(L, r, rh, seg=16):
    bm = bmesh.new()
    head = min(L * 0.3, rh * 2.2)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=L - head,
                          matrix=Matrix.Translation((0, 0, (L - head) / 2)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=rh, radius2=0.0, depth=head,
                          matrix=Matrix.Translation((0, 0, L - head / 2)))
    return mesh_from_bm(bm, "arrow")


# --------------------------------------------------------------------------- world

def build_world():
    rnd = random.Random(7)
    scroll = empty("Scroll")
    PARTS["scroll"] = scroll
    g = new_obj("Ground", box_mesh("g", 60000, 60000, 0.1), None, PAL["ground"])
    g.location = (0, 0, -0.06)

    def runway(name, x0, x1):
        L = x1 - x0
        rw = new_obj(name, box_mesh(name, L, 22, 0.06), scroll, PAL["runway"])
        rw.location = ((x0 + x1) / 2, 0, 0.0)
        dm = box_mesh("dash", 5.5, 0.45, 0.07)
        x = x0 + 30
        while x < x1 - 20:
            d = new_obj(f"{name}_d", dm, scroll, PAL["mark"])
            d.location = (x, 0, 0.01)
            x += 13
        em = box_mesh("edge", L - 4, 0.35, 0.07)
        for y in (-10.2, 10.2):
            e = new_obj(f"{name}_e", em, scroll, PAL["mark"])
            e.location = ((x0 + x1) / 2, y, 0.01)
        km = box_mesh("key", 9, 0.9, 0.07)
        for xx in (x0 + 6,):
            for i in range(8):
                for sgn in (1, -1):
                    k = new_obj(f"{name}_k", km, scroll, PAL["mark"])
                    k.location = (xx, sgn * (1.6 + i * 1.05), 0.01)

    runway("Runway1", -70, T.G_LO + 160)
    runway("Runway2", T.G_TD - 170, T.G_END + 160)

    # airport buildings
    def buildings(x, side):
        b = new_obj("Terminal", box_mesh("term", 70, 16, 9), scroll, PAL["bldg"])
        b.location = (x + 40, side * 52, 4.5)
        roof = new_obj("TermRoof", box_mesh("tr", 72, 18, 1.0), scroll, PAL["navy"])
        roof.location = (x + 40, side * 52, 9.3)
        tw = new_obj("Tower", cyl_mesh("tw", 2.0, 1.6, 20, 16, base=True), scroll, PAL["bldg"])
        tw.location = (x + 100, side * 44, 0)
        cab = new_obj("TowerCab", cyl_mesh("cab", 3.4, 3.8, 3.2, 16, base=True), scroll, PAL["dark"])
        cab.location = (x + 100, side * 44, 20)
        for i in range(3):
            h = new_obj("Hangar", box_mesh("hg", 22, 18, 10), scroll, PAL["bldg2"])
            h.location = (x - 60 + i * 26, side * 48, 5)

    buildings(-20, 1)
    buildings(T.G_TD + 20, 1)

    # trees
    t1 = cyl_mesh("tree1", 2.2, 0.0, 7.0, 8, base=True)
    bm = bmesh.new()
    ico(bm, Vector((0, 0, 3.2)), 2.6, 1)
    t2 = mesh_from_bm(bm, "tree2")
    x0, x1 = -150, T.G_END + 300
    for i in range(1700):
        x = rnd.uniform(x0, x1)
        y = rnd.choice((-1, 1)) * rnd.uniform(30, 320)
        if abs(y) < 75 and ((-40 < x < 220) or (T.G_TD - 60 < x < T.G_TD + 160)) and y > 0:
            continue
        m = t1 if rnd.random() < 0.55 else t2
        tr = new_obj("Tree", m, scroll, PAL["tree"] if m is t1 else PAL["tree2"], smooth=m is t2)
        s = rnd.uniform(0.8, 1.6)
        tr.location = (x, y, 0)
        tr.scale = (s, s, s)
    # fields (lighter patches)
    pm = box_mesh("patch", 1, 1, 0.05)
    for i in range(160):
        p = new_obj("Patch", pm, scroll, PAL["grass2"])
        p.location = (rnd.uniform(x0, x1), rnd.choice((-1, 1)) * rnd.uniform(40, 400), -0.02)
        p.scale = (rnd.uniform(40, 120), rnd.uniform(30, 90), 1)

    # clouds
    variants = []
    for v in range(6):
        bm = bmesh.new()
        n = rnd.randint(4, 7)
        for k in range(n):
            r = rnd.uniform(2.5, 5.5)
            ico(bm, Vector((rnd.uniform(-7, 7), rnd.uniform(-3, 3), rnd.uniform(0, 2.5) + r * 0.3)), r, 2)
        variants.append(mesh_from_bm(bm, f"cloud{v}"))

    def cloud(x, y, z, s):
        c = new_obj("Cloud", rnd.choice(variants), scroll, PAL["cloud"], smooth=True)
        c.location = (x, y, z)
        c.scale = (s * rnd.uniform(1.0, 1.8), s, s * rnd.uniform(0.6, 0.9))

    # main layer for climb / cruise / descent
    for i in range(520):
        x = rnd.uniform(T.G_LO + 50, T.G_TD - 80)
        y = rnd.uniform(-320, 320)
        if abs(y) < 14:
            y += 30 * (1 if y >= 0 else -1)
        cloud(x, y, rnd.uniform(40, 58), rnd.uniform(1.2, 2.6))
    # intro region (plane at H_INTRO), keep the camera side (-y) clear
    for i in range(130):
        x = rnd.uniform(T.X_INTRO - 200, T.X_INTRO + V_INTRO_END + 300)
        y = rnd.uniform(-200, 450)
        z = rnd.uniform(25, 60) if y < 70 else rnd.uniform(55, 125)
        cloud(x, y, z, rnd.uniform(1.4, 3.0))
    # a few high wisps for cruise parallax
    for i in range(80):
        cloud(rnd.uniform(T.G_LO + 200, T.G_TD - 200), rnd.uniform(40, 400), rnd.uniform(95, 140), rnd.uniform(1.5, 3))


V_INTRO_END = T.V_INTRO * T.E["cut_runway"]

# --------------------------------------------------------------------------- tunnel set

TZ = 10000.0


def build_tunnel():
    tun = empty("Tunnel", None, (0, 0, TZ))
    PARTS["tunnel"] = tun
    bg = new_obj("TunnelBG", box_mesh("tbg", 200, 1, 200), tun, PAL["tunnel_bg"])
    bg.location = (0, 8, 0)
    # airfoil (display: x = -S * x_flow, z = S * y_flow)
    af = empty("AirfoilPivot", tun, (0, 0, 0))
    PARTS["af_pivot"] = af
    out = F.airfoil_outline(140)
    S = F.SCALE
    pts = [(-S * p.real, S * p.imag) for p in out]
    secs = [[Vector((x, y0, z)) for x, z in pts] for y0 in (-0.6, 0.6)]
    new_obj("Airfoil", loft(secs, "airfoil"), af, PAL["airfoil"])
    # chord line (rotates with airfoil) for AoA
    ch = new_obj("ChordLine", box_mesh("chl", 1, 0.05, 0.06), af, PAL["thrust"])
    ch.location = (0.4, -0.7, 0)
    ch.scale = (S * 4.0 + 2.5, 1, 1)
    PARTS["chord"] = ch
    # free-stream reference (dashes)
    fs = []
    for i in range(9):
        d = new_obj("FSDash", box_mesh("fsd", 0.5, 0.05, 0.06), tun, PAL["neutral"])
        d.location = (3.6 - i * 0.85, -0.7, 0)
        fs.append(d)
    PARTS["fs"] = fs
    # angle wedge (rebuilt per frame)
    me = bpy.data.meshes.new("wedge")
    n = 24
    verts = [(0, 0, 0)] + [(0, 0, 0)] * (n + 1)
    faces = [(0, i + 1, i + 2) for i in range(n)]
    me.from_pydata(verts, [], faces)
    wedge = new_obj("Wedge", me, tun, PAL["thrust"])
    wedge.location = (0, -0.75, 0)
    PARTS["wedge"] = wedge
    # particles: head + 3 trail dots each
    N = len(F.LINES) * F.PER_LINE
    head = uv_sphere_mesh("ph", 10, 6)
    parts = []
    for i in range(N):
        row = []
        for k, sc in enumerate((0.13, 0.10, 0.075, 0.055)):
            o = new_obj(f"P{i}_{k}", head, tun, PAL["neutral"], smooth=True)
            o.scale = (sc, sc, sc)
            row.append(o)
        parts.append(row)
    PARTS["particles"] = parts
    # labels and arrows
    lab = {}
    lab["low"] = text_obj("T_low", "TEKANAN RENDAH", 0.62, PAL["fast"], tun)
    lab["low"].location = (0.2, -1.0, 2.9)
    lab["high"] = text_obj("T_high", "TEKANAN TINGGI", 0.62, PAL["slow"], tun)
    lab["high"].location = (0.2, -1.0, -2.9)
    lab["fast"] = text_obj("T_fast", "udara lebih cepat", 0.42, PAL["neutral"], tun)
    lab["fast"].location = (0.2, -1.0, 2.25)
    lab["down"] = text_obj("T_down", "UDARA DIBELOKKAN\nKE BAWAH", 0.62, PAL["down"], tun)
    lab["down"].location = (-1.9, -1.0, -4.0)
    lab["lift"] = text_obj("T_lift", "LIFT", 0.75, PAL["lift"], tun)
    lab["aoa"] = text_obj("T_aoa", "ANGLE OF ATTACK", 0.55, PAL["thrust"], tun)
    lab["aoa"].location = (4.2, -1.0, 1.3)
    lab["flow"] = text_obj("T_flow", "ARAH UDARA  ←", 0.42, PAL["neutral"], tun)
    lab["flow"].location = (2.4, -1.0, -6.3)
    for o in lab.values():
        o.rotation_euler = (math.radians(90), 0, 0)
    PARTS["tlabels"] = lab
    dn = new_obj("DownArrow", arrow_mesh(2.6, 0.09, 0.26), tun, PAL["down"])
    dn.location = (-2.7, -0.9, -0.15)
    dn.rotation_euler = (0, math.radians(-155), 0)
    PARTS["downarrow"] = dn
    la = empty("LiftArrowPiv", tun, (0.3, -0.9, 0.55))
    new_obj("LiftArrow", arrow_mesh(1.0, 0.11, 0.32), la, PAL["lift"])
    PARTS["liftarrow"] = la
    cam = bpy.data.cameras.new("TunnelCam")
    cam.lens = 35
    tc = bpy.data.objects.new("TunnelCam", cam)
    bpy.context.scene.collection.objects.link(tc)
    tc.location = (0, -15.5, TZ + 0.3)
    tc.rotation_euler = (math.radians(90), 0, 0)
    PARTS["tcam"] = tc


# --------------------------------------------------------------------------- setup

def setup_scene():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = 100
    sc.render.fps = T.FPS
    sc.frame_start, sc.frame_end = 0, T.NFRAMES - 1
    sc.display.render_aa = "FXAA"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = 0.15
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.studio_light = "outdoor.sl"
    sh.color_type = "OBJECT"
    sh.show_shadows = True
    sh.shadow_intensity = 0.22
    sh.show_cavity = True
    sh.cavity_type = "WORLD"
    sh.cavity_ridge_factor = 0.6
    sh.cavity_valley_factor = 0.9
    sh.show_object_outline = True
    sh.object_outline_color = srgb("#1d3557")
    sh.show_specular_highlight = True
    sc.display.light_direction = (-0.35, 0.45, 0.82)
    sc.display.shadow_shift = 0.1
    sc.display.shadow_focus = 0.9
    w = bpy.data.worlds.new("World")
    sc.world = w
    cam = bpy.data.cameras.new("Cam")
    cam.lens = 32
    cam.clip_start = 0.3
    cam.clip_end = 30000
    co = bpy.data.objects.new("Cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    PARTS["cam"] = co
    tc = PARTS["tcam"].data
    tc.clip_end = 300


def look_at(obj, target):
    d = (Vector(target) - obj.location).normalized()
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


SIM = None
BASE_COLORS = {}


def tint(ob, key, k):
    if ob.name not in BASE_COLORS:
        BASE_COLORS[ob.name] = tuple(ob.color)
    b = BASE_COLORS[ob.name]
    h = col(PAL["hl"])
    ob.color = tuple(b[i] + (h[i] - b[i]) * k for i in range(4))


def apply(t):
    sc = bpy.context.scene
    O = bpy.data.objects
    f = int(round(t * T.FPS))
    tunnel = T.in_tunnel(t)
    sc.camera = PARTS["tcam"] if tunnel else PARTS["cam"]
    sc.display.shading.show_shadows = not tunnel
    sc.display.shading.show_object_outline = not tunnel

    # aircraft pose
    root = PARTS["root"]
    root.location = (0, 0, T.altitude(t))
    root.rotation_mode = "XYZ"
    root.rotation_euler = (math.radians(T.roll(t)), -math.radians(T.pitch(t)), -math.radians(T.yaw(t)))
    PARTS["scroll"].location = (-T.scroll_x(t), 0, 0)

    fl, sl = T.flaps(t), T.slats(t)
    hl = T.highlight(t)
    for tag in "RL":
        set_hinge(O["Flap" + tag], 17 * fl, (0.55 * min(fl, 1.0) + 0.15 * max(fl - 1, 0), 0, -0.06 * fl))
        tint(O["Flap" + tag], "flaps", hl["flaps"])
        set_hinge(O["Slat" + tag], -14 * min(sl, 1), (-0.32 * min(sl, 1), 0, -0.10 * min(sl, 1)))
        tint(O["Slat" + tag], "slats", hl["slats"])
        a = T.aileron(t) * (-1 if tag == "R" else 1)
        set_hinge(O["Aileron" + tag], a)
        tint(O["Aileron" + tag], "ail", hl["aileron"])
        set_hinge(O["Elevator" + tag], T.elevator(t))
        tint(O["Elevator" + tag], "elev", hl["elevator"])
        for k in range(2):
            sp = O[f"Spoiler{tag}{k}"]
            set_hinge(sp, -58 * T.spoilers(t))
            tint(sp, "spoiler", hl["spoiler"])
        rv = T.reverser(t)
        PARTS["sleeve" + tag].location = (-0.75 * rv, 0, 0)
        tint(PARTS["sleeve" + tag], "rev", hl["reverser"])
        tint(O["NacelleF" + tag], "eng", hl["engine"])
        # main gear
        g = T.gear(t)
        mg, side = PARTS["mgear" + tag]
        mg.rotation_euler = (side * -math.radians(90) * (1 - g), 0, 0)
        mg.location = (-0.5, side * 1.85, -0.62 + 0.18 * (1 - g))
        for ch in mg.children:
            tint(ch, "gear", hl["gear"]) if ch.name.startswith("MGStrut") else None
    set_hinge(O["Rudder"], T.rudder(t))
    tint(O["Rudder"], "rud", hl["rudder"])
    g = T.gear(t)
    ng = PARTS["ngear"]
    ng.rotation_euler = (0, -math.radians(90) * (1 - g), 0)
    ng.location = (5.5, 0, -0.78 + 0.38 * ss01(1 - g))
    tint(O["NGStrut"], "gear", hl["gear"])
    rv = T.reverser(t)
    for a, ang, tag in PARTS["revarrows"]:
        r = math.radians(ang)
        a.location = (-0.9, 0.7 * math.cos(r), 0.7 * math.sin(r))
        # point forward and outward
        out = Vector((0.0, math.cos(r), math.sin(r)))
        d = (Vector((1.0, 0, 0)) + out * 0.75).normalized()
        a.rotation_euler = d.to_track_quat("Z", "X").to_euler()
        s = rv if rv > 0.02 else 0.0
        a.scale = (s, s, s)
    # forces
    fz = T.forces(t)
    for k, (piv, tx) in PARTS["forces"].items():
        s = fz[k]
        piv.scale = (s, s, s) if s > 0.01 else (0, 0, 0)
        tx.scale = (s, s, s) if s > 0.01 else (0, 0, 0)

    # camera
    off, tgt, lens = T.camera(t)
    P = Vector(root.location)
    cam = PARTS["cam"]
    cam.location = P + Vector(off)
    look_at(cam, P + Vector(tgt))
    cam.data.lens = lens
    # billboard force labels (world space, facing camera)
    bpy.context.view_layer.update()
    bmw = PARTS["body"].matrix_world
    for k, (piv, tx) in PARTS["forces"].items():
        wp = bmw @ Vector(tx["local"])
        tx.location = wp
        tx.rotation_euler = (cam.location - wp).to_track_quat("Z", "Y").to_euler()

    sc.world.color = T.sky(t)

    if tunnel:
        apply_tunnel(t, f)


def ss01(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def apply_tunnel(t, f):
    global SIM
    if SIM is None:
        SIM = F.simulate()
    if f not in SIM:
        f = min(SIM.keys(), key=lambda k: abs(k - f))
    p, spd, trails, _ = SIM[f]
    S = F.SCALE
    a = F.alpha_deg(t)
    PARTS["af_pivot"].rotation_euler = (0, -math.radians(a), 0)  # nose (+x) up
    cf, cs, cn = srgb(PAL["fast"]), srgb(PAL["slow"]), srgb(PAL["neutral"])
    show_p = T.ramp(t, T.E["tunnel1"], 0.3)
    color_on = T.ramp(t, T.E["atas"] - 0.2, 0.6)
    for i, row in enumerate(PARTS["particles"]):
        pts = [p[i]] + [tr[i] for tr in trails]
        v = spd[i]
        if v > 1.0:
            k = min(1.0, (v - 1.0) / 0.35)
            c = [cn[j] + (cf[j] - cn[j]) * k for j in range(3)]
        else:
            k = min(1.0, (1.0 - v) / 0.25)
            c = [cn[j] + (cs[j] - cn[j]) * k for j in range(3)]
        c = [cn[j] + (c[j] - cn[j]) * color_on for j in range(3)]
        for k, ob in enumerate(row):
            q = pts[k]
            ob.location = (-S * q.real, -0.8, S * q.imag)
            ob.color = (*c, 1)
            jump = abs(pts[k] - pts[0]) > 2.0
            base = (0.15, 0.115, 0.085, 0.06)[k] * show_p
            ob.scale = (0, 0, 0) if jump else (base, base, base)
    lab = PARTS["tlabels"]

    def vis(ob, k):
        ob.scale = (k, k, k) if k > 0.01 else (0, 0, 0)

    seg1 = t < T.E["back1"]
    vis(lab["low"], T.ramp(t, T.E["tekanan"], 0.4) if seg1 else 0)
    vis(lab["high"], T.ramp(t, T.E["tekanan"] + 0.3, 0.4) if seg1 else 0)
    vis(lab["fast"], T.ramp(t, T.E["atas"] + 0.5, 0.4) if seg1 else 0)
    vis(lab["down"], T.ramp(t, T.E["belok"] + 0.3, 0.4) if seg1 else 0)
    vis(PARTS["downarrow"], T.ramp(t, T.E["belok"], 0.5) if seg1 else 0)
    vis(lab["flow"], 1.0 if seg1 else 0)
    # lift arrow: length ~ CL
    cl = F.lift_coeff(math.radians(a))
    show_lift = T.ramp(t, T.E["dorong"], 0.5) if seg1 else 1.0
    L = 2.3 * cl
    la = PARTS["liftarrow"]
    la.scale = (show_lift, show_lift, L * show_lift) if show_lift > 0.01 else (0, 0, 0)
    lab["lift"].location = (0.3, -1.0, 0.55 + L * show_lift + 0.6)
    vis(lab["lift"], show_lift)
    # AoA indicator (segment 2)
    aoa_on = 0.0 if seg1 else T.ramp(t, T.E["tunnel2"] + 0.1, 0.4)
    vis(PARTS["chord"], aoa_on)
    for d in PARTS["fs"]:
        vis(d, aoa_on)
    vis(lab["aoa"], aoa_on)
    wd = PARTS["wedge"]
    if aoa_on > 0.01:
        me = wd.data
        n = 24
        R1 = 3.4
        me.vertices[0].co = (0, 0, 0)
        for i in range(n + 1):
            ang = math.radians(a) * i / n
            me.vertices[i + 1].co = (R1 * math.cos(ang), 0, R1 * math.sin(ang))
        me.update()
        wd.scale = (1, 1, 1)
        lab["aoa"].location = (2.2, -1.0, 0.35 + 3.4 * math.sin(math.radians(a)) + 0.9)
    else:
        wd.scale = (0, 0, 0)


def build():
    reset()
    build_aircraft()
    build_world()
    build_tunnel()
    setup_scene()


def render_frame(f, path):
    t = f / T.FPS
    apply(t)
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    build()
    if args[0] == "preview":
        os.makedirs("prev", exist_ok=True)
        sc = bpy.context.scene
        pct = int(os.environ.get("PCT", "50"))
        sc.render.resolution_percentage = pct
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 88
        for a in args[1:]:
            f = int(round(float(a) * T.FPS))
            render_frame(f, os.path.abspath(f"prev/t{float(a):06.2f}.jpg"))
    elif args[0] == "render":
        a, b, out = int(args[1]), int(args[2]), args[3]
        os.makedirs(out, exist_ok=True)
        sc = bpy.context.scene
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 93
        for f in range(a, b):
            p = os.path.join(out, f"f{f:05d}.jpg")
            if os.path.exists(p):
                continue
            render_frame(f, os.path.abspath(p + ".tmp.jpg"))
            os.replace(p + ".tmp.jpg", p)
    elif args[0] == "save":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[1]))
