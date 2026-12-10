"""Word-by-word captions + topic chips + speed readout as an ASS file (1080x1920)."""
import re
import timeline as T

W = T.WORDS


def ts(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter,66,&H00FFFFFF,&H00FFFFFF,&H00261A10,&H96000000,1,0,0,0,100,100,0,0,1,5,2,2,90,150,500,1
Style: Chip,Inter,42,&H00FFFFFF,&H00FFFFFF,&H00573D1D,&H00573D1D,1,0,0,0,100,100,2,0,3,16,0,8,60,60,190,1
Style: CapTop,Inter,62,&H00FFFFFF,&H00FFFFFF,&H00261A10,&H96000000,1,0,0,0,100,100,0,0,1,5,2,8,90,150,300,1
Style: Big,Inter,92,&H000AD6FF,&H00FFFFFF,&H00261A10,&H00000000,1,0,0,0,100,100,0,0,1,6,0,8,60,60,300,1
Style: Small,Inter,40,&H00FFFFFF,&H00FFFFFF,&H00261A10,&H00000000,1,0,0,0,100,100,0,0,1,4,0,8,60,60,410,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

HL = r"{\c&H000AD6FF&}"   # #FFD60A (yellow) highlight
NORM = r"{\c&H00FFFFFF&}"


def chunks():
    """Group words into short caption chunks (<= 4 words, break at punctuation)."""
    out, cur = [], []
    for i, w in enumerate(W):
        cur.append(i)
        punct = bool(re.search(r"[.,!?]$", w["text"]))
        if punct or len(cur) >= 4 or len(" ".join(W[j]["text"] for j in cur)) > 22:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def main(path="overlay.ass"):
    ev = []
    ch = chunks()
    for ci, c in enumerate(ch):
        c_end = W[c[-1]]["end"]
        nxt = W[ch[ci + 1][0]]["start"] if ci + 1 < len(ch) else c_end + 1.0
        c_end = min(c_end + 0.25, nxt - 0.08)
        for k, wi in enumerate(c):
            a = W[wi]["start"] if k else W[c[0]]["start"] - 0.02
            b = W[c[k + 1]]["start"] if k + 1 < len(c) else c_end
            parts = []
            for wj in c:
                txt = W[wj]["text"].rstrip(".,")
                parts.append((HL if wj == wi else NORM) + txt)
            sty = "CapTop" if T.in_tunnel(W[c[0]]["start"] + 0.01) else "Cap"
            ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},{sty},,0,0,0,,{{\\fad(60,0)}}" + " ".join(parts) if k == 0 else
                      f"Dialogue: 1,{ts(a)},{ts(b)},{sty},,0,0,0,," + " ".join(parts))
    for a, b, text in T.CHIPS:
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Chip,,0,0,0,,{{\\fad(150,150)}} {text} ")
    # speed readout during the take-off roll (narration states it)
    a, b = T.E["speed"], T.E["tunnel1"]
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Big,,0,0,0,,{{\\fad(150,120)}}≈ 270 km/jam")
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Small,,0,0,0,,{{\\fad(150,120)}}kecepatan lepas landas (rata-rata jet komersial)")
    open(path, "w").write(HEAD + "\n".join(ev) + "\n")
    print(len(ev), "events")


if __name__ == "__main__":
    main()
