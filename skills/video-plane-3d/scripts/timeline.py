"""Timeline: every event is locked to a word start in words.json."""
import json, math, os, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
WORDS = json.load(open(os.path.join(HERE, "words.json")))
END = WORDS[-1]["end"] + 1.6
NFRAMES = int(math.ceil(END * FPS))


def _norm(s):
    return re.sub(r"[^a-z]", "", s.lower())


def W(word, n=1):
    """Start time of the n-th occurrence of `word` in the narration."""
    k = 0
    for w in WORDS:
        if _norm(w["text"]) == word:
            k += 1
            if k == n:
                return w["start"]
    raise KeyError((word, n))


# ---- events (seconds) -------------------------------------------------------
E = dict(
    thrust=W("thrust"), drag=W("drag"), lift=W("lift"), weight=W("weight"),
    cut_runway=W("sebelum") - 0.25,
    flaps1=W("flaps"), slats=W("slats"), sayap=W("sayap"),
    mesin=W("mesin"), speed=W("dua"),
    tunnel1=W("udara") - 0.08, atas=W("atas", 2), tekanan=W("tekanannya"),
    belok=W("membelokkan"), dorong=W("mendorong", 3),
    back1=W("pilot") - 0.08, elevator=W("elevator"), hidung=W("hidung"),
    tunnel2=W("angle") - 0.08, lift2=W("lift", 2),
    back2=W("membesar") + 0.85,
    gear_up=W("roda"), flaps_up=W("flaps", 2), hambatan=W("hambatan"),
    jelajah=W("saat"), aileron=W("aileron"), elevator2=W("elevator", 2),
    rudder=W("rudder"), mendekati=W("mendekati"), throttle_idle=W("mesin", 2),
    flaps_dn=W("flaps", 3), gear_dn=W("roda", 2), sesaat=W("sesaat"),
    flare=W("mengangkat", 2), flare_word=W("flare"),
    touchdown=W("menyentuh", 2) + 0.07, spoiler=W("spoiler"),
    reverser=W("thrust", 2), berhenti=W("berhenti"), end_word=WORDS[-1]["end"],
)
E["liftoff"] = E["back2"] + 0.45
E["stop"] = E["berhenti"] + 0.5

TUNNEL = [(E["tunnel1"], E["back1"]), (E["tunnel2"], E["back2"])]


def in_tunnel(t):
    return any(a <= t < b for a, b in TUNNEL)


# ---- easing -----------------------------------------------------------------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ss(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def sss(x):  # smootherstep
    x = clamp(x)
    return x * x * x * (x * (x * 6 - 15) + 10)


def ramp(t, a, dur):
    return ss((t - a) / dur)


def bump(t, a, b):
    """0 -> 1 -> 0 envelope shaped sin over [a,b]."""
    if t <= a or t >= b:
        return 0.0
    return math.sin(math.pi * (t - a) / (b - a))


def phase(t, a, b):
    return clamp((t - a) / (b - a))


# ---- flight profile ---------------------------------------------------------
VR, V_CLIMB, V_CRUISE, V_TD = 30.0, 52.0, 58.0, 27.0
H_CRUISE, H_INTRO = 90.0, 95.0
CLIMB_END = E["hambatan"] + 1.5
DESC_START = E["mendekati"] + 0.2


def speed(t):
    if t < E["mesin"]:
        return 0.0
    if t < E["liftoff"]:
        return VR * (t - E["mesin"]) / (E["liftoff"] - E["mesin"])
    if t < CLIMB_END:
        return VR + (V_CLIMB - VR) * phase(t, E["liftoff"], CLIMB_END)
    if t < DESC_START:
        return V_CLIMB + (V_CRUISE - V_CLIMB) * ss(phase(t, CLIMB_END, CLIMB_END + 2))
    if t < E["touchdown"]:
        return V_CRUISE + (V_TD - V_CRUISE) * phase(t, DESC_START, E["touchdown"])
    if t < E["stop"]:
        x = phase(t, E["touchdown"], E["stop"])
        return V_TD * (1 - x) ** 1.4
    return 0.0


_ts = np.arange(NFRAMES + 2) / FPS
_G = np.concatenate([[0.0], np.cumsum([speed(t) / FPS for t in _ts[:-1]])])


def ground_dist(t):
    """Distance travelled since the runway start (only meaningful t >= cut_runway)."""
    return float(np.interp(t, _ts, _G))


G_TD = ground_dist(E["touchdown"])
G_LO = ground_dist(E["liftoff"])
G_END = ground_dist(END)
X_INTRO = 5000.0
V_INTRO = 40.0


def scroll_x(t):
    if t < E["cut_runway"]:
        return X_INTRO + V_INTRO * t
    return ground_dist(t)


def altitude(t):
    if t < E["cut_runway"]:
        return H_INTRO
    if t < E["liftoff"]:
        return 0.0
    if t < CLIMB_END:
        x = phase(t, E["liftoff"], CLIMB_END)
        return H_CRUISE * ss(x) ** 1.15
    if t < DESC_START:
        return H_CRUISE
    if t < E["touchdown"]:
        return H_CRUISE * (1 - sss(phase(t, DESC_START, E["touchdown"])))
    return 0.0


def pitch(t):
    th = 0.0
    if E["cut_runway"] <= t < CLIMB_END + 1:
        th = 11.0 * ramp(t, E["hidung"], 3.2) * (1 - ramp(t, CLIMB_END - 2.5, 2.5))
    # cruise pitch manoeuvre: nose up then down
    a, b = E["elevator2"] + 0.4, E["rudder"] - 0.1
    if a < t < b:
        th += 6.0 * math.sin(2 * math.pi * phase(t, a, b)) * (bump(t, a, b) ** 0.3)
    if DESC_START <= t < E["touchdown"] + 3:
        th += -3.0 * ramp(t, DESC_START, 1.5)
        th += 8.0 * ramp(t, E["flare"], E["touchdown"] - E["flare"])
        th -= 5.0 * ramp(t, E["touchdown"] + 0.6, 1.6)
    return th


def roll(t):
    a, b = E["aileron"] + 0.2, E["elevator2"] + 0.2
    return 28.0 * bump(t, a, b) ** 1.2


def yaw(t):
    a, b = E["rudder"] + 0.15, E["mendekati"] - 0.1
    return 12.0 * bump(t, a, b)


# ---- control surfaces & systems ---------------------------------------------
def flaps(t):
    """0 = clean, 1 = takeoff, 1.6 = landing."""
    f = ramp(t, E["flaps1"], 0.9) * (1 - ramp(t, E["flaps_up"], 1.2))
    f += 1.6 * ramp(t, E["flaps_dn"], 1.0)
    if t < E["cut_runway"]:
        f = 0.0
    return f


def slats(t):
    s = ramp(t, E["slats"], 0.8) * (1 - ramp(t, E["flaps_up"], 1.2)) + ramp(t, E["flaps_dn"], 1.0)
    return 0.0 if t < E["cut_runway"] else s


def gear(t):
    """1 = down, 0 = up."""
    if t < E["cut_runway"]:
        return 0.0
    return (1 - ramp(t, E["gear_up"] + 0.1, 1.8)) + ramp(t, E["gear_dn"] + 0.1, 1.8)


def elevator(t):
    d = -18.0 * ramp(t, E["elevator"] + 0.1, 0.6) * (1 - ramp(t, E["liftoff"] + 1.0, 1.5))
    a, b = E["elevator2"] + 0.2, E["rudder"] - 0.1
    if a < t < b:
        d += -16.0 * math.cos(2 * math.pi * phase(t, a, b) - 0.3) * bump(t, a, b) ** 0.4
    d += -14.0 * ramp(t, E["flare"], 0.8) * (1 - ramp(t, E["touchdown"] + 0.5, 1.0))
    return d


def aileron(t):
    a, b = E["aileron"], E["elevator2"] + 0.2
    if a < t < b:
        return 20.0 * math.sin(2 * math.pi * phase(t, a, b)) * bump(t, a, b) ** 0.3
    return 0.0


def rudder(t):
    a, b = E["rudder"], E["mendekati"] - 0.2
    return 22.0 * bump(t, a, b)


def spoilers(t):
    return ramp(t, E["spoiler"] + 0.05, 0.45)


def reverser(t):
    return ramp(t, E["reverser"] + 0.1, 0.6) * (1 - ramp(t, E["stop"] - 0.2, 0.8))


def window(t, a, b, fade=0.25):
    return ramp(t, a - fade, fade) * (1 - ramp(t, b, fade))


def highlight(t):
    return dict(
        flaps=max(window(t, E["flaps1"], E["mesin"] - 0.4), window(t, E["flaps_up"], E["hambatan"]),
                  window(t, E["flaps_dn"], E["flaps_dn"] + 2.2)),
        slats=max(window(t, E["slats"], E["mesin"] - 0.4), window(t, E["flaps_dn"], E["flaps_dn"] + 2.2)),
        elevator=max(window(t, E["elevator"], E["tunnel2"]), window(t, E["elevator2"], E["rudder"] - 0.1)),
        gear=max(window(t, E["gear_up"], E["flaps_up"] - 0.1), window(t, E["gear_dn"], E["gear_dn"] + 2.2)),
        aileron=window(t, E["aileron"], E["elevator2"] - 0.05),
        rudder=window(t, E["rudder"], E["mendekati"] - 0.1),
        spoiler=window(t, E["spoiler"], E["reverser"] - 0.1),
        reverser=window(t, E["reverser"], E["stop"]),
        engine=max(window(t, E["mesin"], E["mesin"] + 2.0), window(t, E["throttle_idle"], E["flaps_dn"] - 0.1)),
    )


def forces(t):
    out = {}
    end = E["cut_runway"] - 0.15
    for k in ("thrust", "drag", "lift", "weight"):
        out[k] = ramp(t, E[k] - 0.05, 0.45) * (1 - ramp(t, end - 0.4, 0.4))
    return out


# ---- camera -----------------------------------------------------------------
# (start, offset from plane root, target offset, lens, transition seconds; 0 = hard cut)
SHOTS = [
    (0.0, (17, -19, 6.5), (0, 0, 2.5), 32, 0),
    (E["thrust"] - 0.7, (-0.6, -41, 3.0), (-0.7, 0, 1.4), 35, 1.0),
    (E["cut_runway"], (-9.5, -12.5, 8.5), (0.6, -4.6, 1.8), 30, 0),
    (E["mesin"] - 0.4, (15, -13, 2.2), (0, 0, 2.4), 30, 1.2),
    (E["speed"] - 0.9, (-13, -13, 1.9), (2.5, 0, 2.6), 30, 2.0),
    (E["back1"], (-7, -29, 2.4), (-0.3, 0, 3.0), 33, 0),
    (E["back2"], (-15, -21, 1.2), (1, 0, 3.2), 30, 0),
    (E["gear_up"] - 0.3, (-3, -17, -1.6), (0.8, 0, 1.2), 30, 1.0),
    (E["flaps_up"] - 0.2, (-11, -12, 6), (0, -4, 2), 30, 1.0),
    (E["hambatan"] - 0.6, (14, -26, -2), (0, 0, 2), 32, 1.8),
    (E["jelajah"] - 0.1, (-26, -3, 6.5), (4, 0, 2), 40, 1.2),
    (E["rudder"] - 0.3, (-17, -9, 15), (2, 0, 1), 36, 0.9),
    (E["mendekati"] - 0.1, (20, -15, -2), (0, 0, 2), 30, 1.1),
    (E["flaps_dn"] - 0.3, (4, -17, -3.0), (-1.2, 0, 1.6), 28, 1.0),
    (E["sesaat"] - 0.2, (-5, -30, 2.2), (0, 0, 2.6), 33, 1.2),
    (E["spoiler"] - 0.5, (-15, -13, 8), (1, -1, 1.5), 30, 1.0),
    (E["reverser"] - 0.3, (-3, -15, 3), (2.5, -4.6, 1.0), 28, 0.9),
    (E["stop"] - 0.6, (14, -30, 10), (0, 0, 2), 30, 2.6),
]


def camera(t):
    cur = SHOTS[0]
    prev = None
    for i, s in enumerate(SHOTS):
        if t >= s[0]:
            prev = SHOTS[i - 1] if i > 0 else s
            cur = s
    a = cur[4]
    k = 1.0 if a == 0 else sss((t - cur[0]) / a)
    lerp = lambda p, q: tuple(p[j] + (q[j] - p[j]) * k for j in range(3))
    off = lerp(prev[1], cur[1])
    tgt = lerp(prev[2], cur[2])
    lens = prev[3] + (cur[3] - prev[3]) * k
    # gentle drift so nothing feels frozen
    dr = 0.6 * math.sin(t * 0.35)
    off = (off[0] + dr, off[1], off[2] + 0.3 * math.sin(t * 0.27))
    return off, tgt, lens


def sky(t):
    lo = np.array([0.30, 0.62, 0.90])
    hi = np.array([0.13, 0.42, 0.80])
    k = clamp(altitude(t) / H_CRUISE)
    return tuple(lo + (hi - lo) * k)


# ---- topic chips (overlay) ---------------------------------------------------
CHIPS = [
    (0.0, E["thrust"] - 0.2, "BAGAIMANA PESAWAT TERBANG?"),
    (E["thrust"] - 0.2, E["cut_runway"], "EMPAT GAYA"),
    (E["cut_runway"], E["mesin"] - 0.2, "FLAPS & SLATS"),
    (E["mesin"] - 0.2, E["tunnel1"], "TAKEOFF ROLL"),
    (E["tunnel1"], E["back1"], "BERNOULLI + NEWTON III"),
    (E["back1"], E["tunnel2"], "ROTATION · ELEVATOR"),
    (E["tunnel2"], E["back2"], "ANGLE OF ATTACK"),
    (E["back2"], E["gear_up"], "LIFTOFF"),
    (E["gear_up"], E["jelajah"], "GEAR UP · FLAPS UP"),
    (E["jelajah"], E["elevator2"], "ROLL · AILERON"),
    (E["elevator2"], E["rudder"], "PITCH · ELEVATOR"),
    (E["rudder"], E["mendekati"], "YAW · RUDDER"),
    (E["mendekati"], E["sesaat"], "APPROACH"),
    (E["sesaat"], E["touchdown"], "FLARE"),
    (E["touchdown"], E["reverser"], "TOUCHDOWN · SPOILER"),
    (E["reverser"], END, "THRUST REVERSER"),
]

if __name__ == "__main__":
    for k, v in sorted(E.items(), key=lambda kv: kv[1]):
        print(f"{v:7.2f} {k}")
    print("END", END, "frames", NFRAMES, "G_LO", G_LO, "G_TD", G_TD, "G_END", G_END)
