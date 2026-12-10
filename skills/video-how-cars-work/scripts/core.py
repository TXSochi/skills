"""Shared toolkit for 9:16 3D explainer videos (Blender Workbench, no GPU needed).

Import from an episode script:
    import core as C
    C.load_words("words.json")            # word timings from ElevenLabs transcription
    t0 = C.W("piston")                    # start time of first "piston"
    C.run(build, apply, n_frames)         # CLI: preview / render / save
"""
import bpy, bmesh, json, math, os, re, sys
from mathutils import Vector, Matrix

FPS = 30
WORDS = []
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


# ----------------------------------------------------------------- timing
def load_words(path):
    global WORDS
    WORDS = json.load(open(path))
    return WORDS


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def W(word, n=1):
    """Start (s) of the n-th occurrence of `word` in the narration."""
    k = 0
    for w in WORDS:
        if _norm(w["text"]) == _norm(word):
            k += 1
            if k == n:
                return w["start"]
    raise KeyError(f"word '{word}' #{n} not in words.json")


def end_time(tail=1.6):
    return WORDS[-1]["end"] + tail


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ss(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def sss(x):
    x = clamp(x)
    return x * x * x * (x * (x * 6 - 15) + 10)


def ramp(t, a, dur):
    return ss((t - a) / dur)


def window(t, a, b, fade=0.25):
    return ramp(t, a - fade, fade) * (1 - ramp(t, b, fade))


def overshoot(x, k=1.70158):
    """easeOutBack: organic settle for mechanical parts."""
    x = clamp(x) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


def camera_at(t, shots, drift=True):
    """shots: list of (start, offset, target, lens, transition_s); 0 = hard cut."""
    cur = prev = shots[0]
    for i, s in enumerate(shots):
        if t >= s[0]:
            prev, cur = (shots[i - 1] if i else s), s
    k = 1.0 if cur[4] == 0 else sss((t - cur[0]) / cur[4])
    lerp = lambda p, q: tuple(p[j] + (q[j] - p[j]) * k for j in range(3))
    off, tgt = lerp(prev[1], cur[1]), lerp(prev[2], cur[2])
    lens = prev[3] + (cur[3] - prev[3]) * k
    if drift:
        off = (off[0] + 0.25 * math.sin(t * 0.35), off[1], off[2] + 0.15 * math.sin(t * 0.27))
    return off, tgt, lens


# ----------------------------------------------------------------- colours / objects
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def col(h, a=1.0):
    return (*srgb(h), a)


def lerp_col(a, b, k):
    a, b = col(a) if isinstance(a, str) else a, col(b) if isinstance(b, str) else b
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(4))


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def new_obj(name, mesh, parent=None, color="#ffffff", smooth=False):
    ob = link(bpy.data.objects.new(name, mesh))
    ob.parent = parent
    ob.color = col(color) if isinstance(color, str) else color
    if smooth and mesh is not None and hasattr(mesh, "polygons"):
        for p in mesh.polygons:
            p.use_smooth = True
    return ob


def empty(name, parent=None, loc=(0, 0, 0)):
    ob = link(bpy.data.objects.new(name, None))
    ob.parent, ob.location = parent, loc
    return ob


def _bm_mesh(bm, name):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def box_mesh(name, sx, sy, sz):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1)))
    return _bm_mesh(bm, name)


def cyl_mesh(name, r1, r2, depth, seg=32, axis="Z", base=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    if base:
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, depth / 2))
    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.radians(90), 3, "Y"))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.radians(90), 3, "X"))
    return _bm_mesh(bm, name)


def sphere_mesh(name, seg=24, rings=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    return _bm_mesh(bm, name)


def half_tube_mesh(name, r_in, r_out, depth, seg=32, a0=0.0, a1=math.pi):
    """Cutaway shell: tube segment from angle a0..a1 around Z (0 = +X, pi/2 = +Y)."""
    bm = bmesh.new()
    ring = []
    for z in (-depth / 2, depth / 2):
        row = []
        for i in range(seg + 1):
            a = a0 + (a1 - a0) * i / seg
            row.append((bm.verts.new((r_out * math.cos(a), r_out * math.sin(a), z)),
                        bm.verts.new((r_in * math.cos(a), r_in * math.sin(a), z))))
        ring.append(row)
    lo, hi = ring
    for i in range(seg):
        bm.faces.new((lo[i][0], lo[i + 1][0], hi[i + 1][0], hi[i][0]))
        bm.faces.new((lo[i][1], hi[i][1], hi[i + 1][1], lo[i + 1][1]))
        bm.faces.new((lo[i][0], lo[i][1], lo[i + 1][1], lo[i + 1][0]))
        bm.faces.new((hi[i][0], hi[i + 1][0], hi[i + 1][1], hi[i][1]))
    for row in (lo, hi):
        pass
    for e in (0, seg):
        bm.faces.new((lo[e][0], hi[e][0], hi[e][1], lo[e][1]))
    return _bm_mesh(bm, name)


def arrow_mesh(L, r, rh, seg=16):
    bm = bmesh.new()
    head = min(L * 0.3, rh * 2.2)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=L - head,
                          matrix=Matrix.Translation((0, 0, (L - head) / 2)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=rh, radius2=0.0, depth=head,
                          matrix=Matrix.Translation((0, 0, L - head / 2)))
    return _bm_mesh(bm, "arrow")


def text_obj(name, body, size=1.0, color="#ffffff", parent=None, face_minus_y=True):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size = body, size
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.align_x, cu.align_y, cu.extrude = "CENTER", "CENTER", 0.02
    ob = link(bpy.data.objects.new(name, cu))
    ob.parent = parent
    ob.color = col(color)
    if face_minus_y:                      # text faces +Z by default; turn it to a camera on -Y
        ob.rotation_euler = (math.radians(90), 0, 0)
    return ob


def show(ob, k):
    """Scale-in visibility (0 hides)."""
    ob.scale = (k, k, k) if k > 0.01 else (0, 0, 0)


def look_at(obj, target):
    d = (Vector(target) - obj.location).normalized()
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ----------------------------------------------------------------- scene + render
def setup(n_frames, world_rgb=(0.30, 0.62, 0.90), outline="#1d3557"):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n_frames - 1
    sc.display.render_aa = "FXAA"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = 0.15
    sh = sc.display.shading
    sh.light, sh.studio_light, sh.color_type = "STUDIO", "outdoor.sl", "OBJECT"
    sh.show_shadows, sh.shadow_intensity = True, 0.22
    sh.show_cavity, sh.cavity_type = True, "WORLD"
    sh.cavity_ridge_factor, sh.cavity_valley_factor = 0.6, 0.9
    sh.show_object_outline, sh.object_outline_color = True, srgb(outline)
    sh.show_specular_highlight = True
    sc.display.light_direction = (-0.35, 0.45, 0.82)
    w = bpy.data.worlds.new("World")
    w.color = world_rgb
    sc.world = w
    cam = bpy.data.cameras.new("Cam")
    cam.clip_start, cam.clip_end = 0.05, 5000
    co = link(bpy.data.objects.new("Cam", cam))
    sc.camera = co
    return co


def run(build, apply, n_frames):
    """CLI:
      python3 episode.py preview 3.5 10 22      -> prev/tXXX.jpg at 50% (PCT env to change)
      python3 episode.py render 0 N frames/     -> JPEG frames (resumable)
      python3 episode.py save scene.blend
    """
    args = sys.argv[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    sc = bpy.context.scene
    sc.render.image_settings.file_format = "JPEG"

    def frame(f, path):
        apply(f / FPS)
        bpy.context.view_layer.update()
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)

    if args[0] == "preview":
        os.makedirs("prev", exist_ok=True)
        sc.render.resolution_percentage = int(os.environ.get("PCT", "50"))
        sc.render.image_settings.quality = 88
        for a in args[1:]:
            frame(int(round(float(a) * FPS)), os.path.abspath(f"prev/t{float(a):06.2f}.jpg"))
    elif args[0] == "render":
        a, b, out = int(args[1]), int(args[2]), args[3]
        os.makedirs(out, exist_ok=True)
        sc.render.image_settings.quality = 93
        for f in range(a, min(b, n_frames)):
            p = os.path.join(out, f"f{f:05d}.jpg")
            if not os.path.exists(p):
                frame(f, os.path.abspath(p + ".tmp.jpg"))
                os.replace(p + ".tmp.jpg", p)
    elif args[0] == "save":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[1]))
