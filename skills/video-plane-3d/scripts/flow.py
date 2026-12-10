"""Potential flow around a Joukowski airfoil with the Kutta condition.

Particles are advected in the 'flow frame' (free stream along +x, airfoil
pitched nose-up by alpha with its nose on the -x side). Upper-surface air
genuinely arrives at the trailing edge earlier than lower-surface air, so no
'equal transit time' is ever implied.
"""
import math
import numpy as np
import timeline as T

C = 1.0
MU = complex(-0.09, 0.10)
R = abs(C - MU)
BETA = math.atan2(MU.imag, C - MU.real)
U = 1.0
TIME_SCALE = 2.6     # sim seconds per video second
SCALE = 1.55         # display units per sim unit


def alpha_deg(t):
    a = 4.0
    if t >= T.E["tunnel2"]:
        a += 9.0 * T.ramp(t, T.W("bertambah") - 0.4, 1.4)
    return a


def gamma(alpha):
    return 4 * math.pi * U * R * math.sin(alpha + BETA)


def lift_coeff(alpha):
    return 2 * math.pi * math.sin(alpha + BETA) * (R / (2 * C)) * 2


def zeta_of_z(z):
    s = np.sqrt(z * z - 4 * C * C)
    z1 = (z + s) / 2
    z2 = (z - s) / 2
    return np.where(np.abs(z1 - MU) >= np.abs(z2 - MU), z1, z2)


def vel_airfoil(z, alpha):
    """Complex conjugate velocity w = u - i v in the airfoil frame."""
    zt = zeta_of_z(z)
    d = zt - MU
    G = gamma(alpha)
    wz = U * (np.exp(-1j * alpha) - R * R * np.exp(1j * alpha) / (d * d)) + 1j * G / (2 * math.pi * d)
    dzdz = 1 - C * C / (zt * zt)
    dzdz = np.where(np.abs(dzdz) < 1e-3, 1e-3, dzdz)
    return wz / dzdz, zt


def velocity_flow(p, alpha):
    """p: complex positions in flow frame. Returns complex velocity (u + i v)."""
    rot = np.exp(1j * alpha)           # flow frame -> airfoil frame
    pa = p * rot
    w, zt = vel_airfoil(pa, alpha)
    v_air = np.conj(w)                 # u + i v in airfoil frame
    return v_air / rot, zt


def airfoil_outline(n=120):
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    zt = MU + R * np.exp(1j * th)
    return zt + C * C / zt              # airfoil frame


def to_flow(pa, alpha):
    return pa / np.exp(1j * alpha)


LINES = np.linspace(-2.7, 2.7, 15)
PER_LINE = 7
X0, X1 = -5.2, 5.4


def simulate():
    """Returns dict frame -> (positions complex[N], speed ratio[N]) for tunnel frames."""
    frames = [f for f in range(T.NFRAMES) if T.in_tunnel(f / T.FPS)]
    f0 = frames[0]
    rng = np.random.default_rng(3)
    p = []
    for y in LINES:
        ph = rng.uniform(0, 1)
        for k in range(PER_LINE):
            p.append(complex(X0 + (X1 - X0) * ((k + ph + rng.uniform(-0.15, 0.15)) % PER_LINE) / PER_LINE,
                             y + rng.uniform(-0.05, 0.05)))
    p = np.array(p)
    base_y = np.repeat(LINES, PER_LINE)
    dt = TIME_SCALE / T.FPS
    sub = 4
    out = {}
    hist = []
    # warm-up
    for f in range(f0 - 90, frames[-1] + 1):
        t = f / T.FPS
        a = math.radians(alpha_deg(t))
        for _ in range(sub):
            h = dt / sub
            v1, _ = velocity_flow(p, a)
            v2, _ = velocity_flow(p + v1 * h / 2, a)
            p = p + v2 * h
        v, zt = velocity_flow(p, a)
        inside = np.abs(zt - MU) < R * 1.003
        out_r = p.real > X1
        reset = inside | out_r | (np.abs(p.imag) > 4.5)
        if reset.any():
            p[reset] = X0 + 1j * (base_y[reset] + rng.uniform(-0.05, 0.05, reset.sum()))
            v, zt = velocity_flow(p, a)
        hist.append(p.copy())
        if len(hist) > 7:
            hist.pop(0)
        if f in set(frames):
            out[f] = (p.copy(), np.abs(v) / U, [hist[max(0, len(hist) - 1 - k)] for k in (2, 4, 6)], reset.copy())
    return out


if __name__ == "__main__":
    # Kutta check: velocity at trailing edge (zeta = 1) must vanish in zeta-plane
    a = math.radians(4)
    d = 1 - MU
    wz = U * (np.exp(-1j * a) - R * R * np.exp(1j * a) / (d * d)) + 1j * gamma(a) / (2 * math.pi * d)
    print("Kutta residual", abs(wz))
    # upper surface faster than lower?
    out = airfoil_outline(200)
    mid_up = 0.0 + 0.9j
    mid_lo = 0.0 - 0.9j
    v, _ = velocity_flow(np.array([mid_up, mid_lo]), a)
    print("speed above / below", np.abs(v))
    print("CL(4)", lift_coeff(math.radians(4)), "CL(13)", lift_coeff(math.radians(13)))
    sim = simulate()
    print("tunnel frames", len(sim))
