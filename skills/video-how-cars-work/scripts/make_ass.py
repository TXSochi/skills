"""Burn-in overlay for 9:16: word-by-word captions + topic chips + big readouts.

    python3 make_ass.py words.json chips.json overlay.ass

chips.json (times in seconds, or word anchors ["word", n]):
{
  "chips":    [{"from": ["intake", 1], "to": ["compression", 1], "text": "1 · INTAKE"}],
  "readouts": [{"from": 22.3, "to": 24.5, "big": "≈ 2,000 rpm", "small": "typical cruising"}],
  "top_captions": [[24.6, 33.4]]          # windows where captions move to the top
}
Burn with: ffmpeg -i clean.mp4 -vf ass=overlay.ass ... final.mp4
"""
import json, re, sys

HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter,66,&H00FFFFFF,&H00FFFFFF,&H00261A10,&H96000000,1,0,0,0,100,100,0,0,1,5,2,2,90,150,500,1
Style: CapTop,Inter,62,&H00FFFFFF,&H00FFFFFF,&H00261A10,&H96000000,1,0,0,0,100,100,0,0,1,5,2,8,90,150,300,1
Style: Chip,Inter,42,&H00FFFFFF,&H00FFFFFF,&H00573D1D,&H00573D1D,1,0,0,0,100,100,2,0,3,16,0,8,60,60,190,1
Style: Big,Inter,92,&H000AD6FF,&H00FFFFFF,&H00261A10,&H00000000,1,0,0,0,100,100,0,0,1,6,0,8,60,60,300,1
Style: Small,Inter,40,&H00FFFFFF,&H00FFFFFF,&H00261A10,&H00000000,1,0,0,0,100,100,0,0,1,4,0,8,60,60,410,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
HL, NORM = r"{\c&H000AD6FF&}", r"{\c&H00FFFFFF&}"


def ts(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def main(words_path, chips_path, out):
    W = json.load(open(words_path))
    cfg = json.load(open(chips_path)) if chips_path != "-" else {}
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())

    def at(v):
        if isinstance(v, (int, float)):
            return float(v)
        word, n = v
        k = 0
        for w in W:
            if norm(w["text"]) == norm(word):
                k += 1
                if k == n:
                    return w["start"]
        raise KeyError(v)

    top = [(at(a), at(b)) for a, b in cfg.get("top_captions", [])]
    in_top = lambda t: any(a <= t < b for a, b in top)
    chunks, cur = [], []
    for i, w in enumerate(W):
        cur.append(i)
        if re.search(r"[.,!?]$", w["text"]) or len(cur) >= 4 or len(" ".join(W[j]["text"] for j in cur)) > 22:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    ev = []
    for ci, c in enumerate(chunks):
        nxt = W[chunks[ci + 1][0]]["start"] if ci + 1 < len(chunks) else W[c[-1]]["end"] + 1.0
        c_end = min(W[c[-1]]["end"] + 0.25, nxt - 0.08)
        sty = "CapTop" if in_top(W[c[0]]["start"] + 0.01) else "Cap"
        for k, wi in enumerate(c):
            a = W[wi]["start"] if k else W[c[0]]["start"] - 0.02
            b = W[c[k + 1]]["start"] if k + 1 < len(c) else c_end
            txt = " ".join((HL if wj == wi else NORM) + W[wj]["text"].rstrip(".,") for wj in c)
            fx = r"{\fad(60,0)}" if k == 0 else ""
            ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},{sty},,0,0,0,,{fx}{txt}")
    for ch in cfg.get("chips", []):
        ev.append(f"Dialogue: 0,{ts(at(ch['from']))},{ts(at(ch['to']))},Chip,,0,0,0,,{{\\fad(150,150)}} {ch['text']} ")
    for r in cfg.get("readouts", []):
        a, b = ts(at(r["from"])), ts(at(r["to"]))
        ev.append(f"Dialogue: 0,{a},{b},Big,,0,0,0,,{{\\fad(150,120)}}{r['big']}")
        if r.get("small"):
            ev.append(f"Dialogue: 0,{a},{b},Small,,0,0,0,,{{\\fad(150,120)}}{r['small']}")
    open(out, "w").write(HEAD + "\n".join(ev) + "\n")
    print(len(ev), "events ->", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
