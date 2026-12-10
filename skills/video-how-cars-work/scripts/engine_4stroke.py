"""Episode base: four-stroke engine cutaway (single cylinder, crank axis toward camera).

Real slider-crank kinematics, valves driven by a half-speed camshaft, chamber colour by stroke.
Timing: crank angle is keyed to words in words.json (KEYS below). Without words.json a demo
timeline is used so the model can be previewed on its own.

    python3 engine_4stroke.py preview 1 3 5 7 9
    python3 engine_4stroke.py render 0 999999 frames
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import core as C

PAL = dict(bg=(0.80, 0.84, 0.88), block="#aab4bf", cut="#e85d4a", piston="#d9dee4", rod="#6c7a89",
           crank="#56606b", head="#9aa5b1", valve="#f1f3f5", cam="#3d4652", plug="#e9ecef",
           fresh="#4cc9f0", comp="#3a86ff", burn="#ff9f1c", burn2="#e63946", exhaust="#8d99ae",
           spark="#ffd60a", hl="#ff6b35")

R, L = 0.8, 2.6                     # crank radius, rod length
CROWN = 0.6                         # piston pin -> crown
HEAD_Z = R + L + CROWN + 0.08       # head deck (small clearance at TDC)

WORDS = os.environ.get("WORDS", "words.json")
HAVE_WORDS = os.path.exists(WORDS)
if HAVE_WORDS:
    C.load_words(WORDS)
    END = C.end_time()
    # (word, occurrence, crank angle in degrees reached at that word). Edit per script.
    KEYS = [("intake", 1, 0), ("compression", 1, 180), ("power", 1, 360), ("exhaust", 1, 540),
            ("repeats", 1, 720)]
    CRANK = [(C.W(w, n), a) for w, n, a in KEYS]
else:
    END = 14.0
    CRANK = [(0.5, 0), (2.5, 180), (4.5, 360), (6.5, 540), (8.5, 720)]
SPIN_RPS = 2.0                      # after the last key: spin up to this many rev/s (visual)
N_FRAMES = int(math.ceil(END * C.FPS))


def crank_angle(t):
    if t <= CRANK[0][0]:
        return CRANK[0][1]
    for (t0, a0), (t1, a1) in zip(CRANK, CRANK[1:]):
        if t < t1:
            return a0 + (a1 - a0) * (t - t0) / (t1 - t0)
    t_last, a_last = CRANK[-1]
    dt = t - t_last
    ramp = min(dt, 2.0)
    # integrate a smooth spin-up: 0 -> SPIN_RPS over 2 s
    spun = 360 * SPIN_RPS * (ramp * ramp / 4.0 + max(0.0, dt - 2.0))
    return a_last + spun


def piston_z(a_deg):
    a = math.radians(a_deg)
    return R * math.cos(a) + math.sqrt(L * L - (R * math.sin(a)) ** 2)


def valve_lift(a_deg, kind):
    a = a_deg % 720
    lo, hi = (-10, 190) if kind == "in" else (530, 730)
    if a < lo and kind == "ex":
        a += 720
    if lo <= a <= hi:
        return math.sin(math.pi * (a - lo) / (hi - lo))
    if kind == "in" and a > 710:       # intake opens slightly before TDC
        return math.sin(math.pi * (a - 720 - lo) / (hi - lo)) if a - 720 >= lo else 0.0
    return 0.0


def stroke_color(a_deg):
    a = a_deg % 720
    if a < 180:
        return C.lerp_col(PAL["exhaust"], PAL["fresh"], C.ss(a / 40))
    if a < 360:
        return C.lerp_col(PAL["fresh"], PAL["comp"], (a - 180) / 180)
    if a < 540:
        k = (a - 360) / 180
        return C.lerp_col(PAL["burn"], PAL["burn2"], C.ss(k * 1.4)) if k < 0.7 else \
            C.lerp_col(PAL["burn2"], PAL["exhaust"], (k - 0.7) / 0.3)
    return C.col(PAL["exhaust"])


P = {}


def build():
    cam = C.setup(N_FRAMES, world_rgb=PAL["bg"])
    P["cam"] = cam
    root = C.empty("Engine")
    # backdrop
    bd = C.new_obj("Backdrop", C.box_mesh("bd", 60, 1, 60), None, "#dde3ea")
    bd.location = (0, 6, 2)
    # crank (axis along Y, toward camera)
    crank = C.empty("Crank", root)
    P["crank"] = crank
    web = C.new_obj("CrankWeb", C.cyl_mesh("web", 1.15, 1.15, 0.35, 48, "Y"), crank, PAL["crank"], True)
    web.location = (0, 0.45, 0)
    cw = C.new_obj("Counterweight", C.box_mesh("cw", 1.9, 0.36, 0.9), crank, PAL["crank"])
    cw.location = (0, 0.45, -0.75)
    pin = C.new_obj("CrankPin", C.cyl_mesh("pin", 0.24, 0.24, 0.7, 24, "Y"), crank, PAL["cam"], True)
    pin.location = (0, 0.1, R)
    shaft = C.new_obj("MainShaft", C.cyl_mesh("ms", 0.3, 0.3, 2.4, 24, "Y"), root, PAL["cam"], True)
    shaft.location = (0, 0.8, 0)
    # connecting rod (pivot at crank pin)
    rod = C.empty("Rod", root)
    P["rod"] = rod
    bar = C.new_obj("RodBar", C.box_mesh("rb", 0.32, 0.22, L), rod, PAL["rod"])
    bar.location = (0, 0, L / 2)
    C.new_obj("RodBigEnd", C.cyl_mesh("be", 0.42, 0.42, 0.26, 24, "Y"), rod, PAL["rod"], True)
    se = C.new_obj("RodSmallEnd", C.cyl_mesh("se", 0.26, 0.26, 0.26, 24, "Y"), rod, PAL["rod"], True)
    se.location = (0, 0, L)
    # piston
    pis = C.empty("Piston", root)
    P["piston"] = pis
    C.new_obj("PistonBody", C.cyl_mesh("pb", 0.98, 0.98, 1.0, 48, base=True), pis, PAL["piston"], True) \
        .location = (0, 0, CROWN - 1.0)
    for i in range(3):
        rg = C.new_obj(f"Ring{i}", C.cyl_mesh("rg", 0.995, 0.995, 0.05, 48), pis, PAL["cam"], True)
        rg.location = (0, 0, CROWN - 0.12 - i * 0.14)
    # cylinder liner + block, back half only (cutaway, camera at -Y)
    liner_h = HEAD_Z - 1.2
    ln = C.new_obj("Liner", C.half_tube_mesh("ln", 1.0, 1.35, liner_h, 48), root, PAL["block"])
    ln.location = (0, 0, 1.2 + liner_h / 2)
    for x in (-1.75, 1.75):
        wj = C.new_obj("BlockSide", C.box_mesh("bs", 0.8, 1.35, liner_h), root, PAL["block"])
        wj.location = (x, 0.675, 1.2 + liner_h / 2)
    # chamber gas (scaled each frame)
    gas = C.new_obj("Gas", C.cyl_mesh("gas", 0.97, 0.97, 1.0, 48, base=True), root, PAL["fresh"], True)
    P["gas"] = gas
    # cylinder head (cut) with ports
    hd = C.new_obj("Head", C.box_mesh("hd", 4.3, 1.35, 1.25), root, PAL["head"])
    hd.location = (0, 0.675, HEAD_Z + 0.62)
    for kind, sx in (("in", -1), ("ex", 1)):
        port = C.new_obj(f"Port_{kind}", C.cyl_mesh("port", 0.34, 0.34, 2.0, 24), root, "#2b2f36", True)
        port.location = (sx * 1.15, 0.02, HEAD_Z + 0.95)
        port.rotation_euler = (0, math.radians(-sx * 55), 0)
        v = C.empty(f"Valve_{kind}", root, (sx * 0.45, -0.05, HEAD_Z))
        stem = C.new_obj(f"Stem_{kind}", C.cyl_mesh("st", 0.06, 0.06, 1.7, 12, base=True), v, PAL["valve"])
        stem.location = (0, 0, 0.0)
        C.new_obj(f"VHead_{kind}", C.cyl_mesh("vh", 0.34, 0.12, 0.12, 32, base=True), v, PAL["valve"], True)
        P["valve_" + kind] = v
        camo = C.empty(f"Cam_{kind}", root, (sx * 0.45, -0.05, HEAD_Z + 2.15))
        C.new_obj(f"CamShaft_{kind}", C.cyl_mesh("cs", 0.16, 0.16, 1.2, 16, "Y"), camo, PAL["cam"], True)
        lobe = C.new_obj(f"Lobe_{kind}", C.sphere_mesh("lobe"), camo, PAL["cam"], True)
        lobe.scale = (0.32, 0.18, 0.42)
        lobe.location = (0, 0, -0.12)
        P["cam_" + kind] = camo
        # flow arrow in the port
        ar = C.new_obj(f"Flow_{kind}", C.arrow_mesh(1.4, 0.09, 0.24), root, PAL["fresh"] if kind == "in" else PAL["exhaust"])
        if kind == "in":
            ar.location = (-2.1, -0.4, HEAD_Z + 1.7)
            ar.rotation_euler = (0, math.radians(180 - 55), 0)
        else:
            ar.location = (1.05, -0.4, HEAD_Z + 0.55)
            ar.rotation_euler = (0, math.radians(55), 0)
        P["flow_" + kind] = ar
    plug = C.new_obj("Plug", C.cyl_mesh("pl", 0.13, 0.13, 1.4, 16, base=True), root, PAL["plug"], True)
    plug.location = (0, -0.05, HEAD_Z - 0.05)
    spark = C.new_obj("Spark", C.sphere_mesh("sp", 12, 8), root, PAL["spark"], True)
    spark.location = (0, -0.1, HEAD_Z - 0.12)
    P["spark"] = spark
    # labels (face -Y)
    P["lbl"] = {}
    for k, txt, loc, c in (("in", "INTAKE", (-2.4, -1.2, HEAD_Z + 2.7), PAL["fresh"]),
                           ("ex", "EXHAUST", (2.4, -1.2, HEAD_Z + 2.7), "#5c677d")):
        P["lbl"][k] = C.text_obj("L_" + k, txt, 0.5, c)
        P["lbl"][k].location = loc


SHOTS = [
    (0.0, (0.0, -11.0, 3.6), (0.0, 0, 2.7), 35, 0),
]


def apply(t):
    a = crank_angle(t)
    ar = math.radians(a)
    P["crank"].rotation_euler = (0, ar, 0)          # rotate about Y (axis toward camera)
    pin = Vector((R * math.sin(ar), 0, R * math.cos(ar)))
    zp = piston_z(a)
    P["piston"].location = (0, 0, zp)
    d = Vector((0, 0, zp)) - pin
    P["rod"].location = pin + Vector((0, -0.25, 0))
    P["rod"].rotation_euler = (0, math.atan2(d.x, d.z), 0)
    # chamber gas between crown and head
    crown = zp + CROWN
    h = max(0.02, HEAD_Z - crown)
    P["gas"].location = (0, 0, crown)
    P["gas"].scale = (1, 1, h)
    P["gas"].color = stroke_color(a)
    for kind in ("in", "ex"):
        lift = valve_lift(a, kind)
        P["valve_" + kind].location.z = HEAD_Z - 0.42 * lift
        P["cam_" + kind].rotation_euler = (0, ar / 2 + (0 if kind == "in" else math.pi), 0)
        k = C.clamp(lift * 3)
        C.show(P["flow_" + kind], k)
        C.show(P["lbl"][kind], k)
    ph = a % 720
    s = max(0.0, 1 - abs(ph - 356) / 14) if 330 < ph < 390 else 0.0
    C.show(P["spark"], 0.45 * s)
    off, tgt, lens = C.camera_at(t, SHOTS)
    cam = P["cam"]
    cam.location = Vector(off)
    C.look_at(cam, tgt)
    cam.data.lens = lens


if __name__ == "__main__":
    C.run(build, apply, N_FRAMES)
