"""Commentary on a licensed clip: his video and voice first, then our take."""
import json, subprocess, sys
from kit import *
SRC = "footage/jayz_nyt/"; A0, A1 = 3.62, 14.72          # what he says, uncut
C1 = A1 - A0; C2 = C1 + 4.4; C3 = C2 + 6.4; END = C3 + 4.4
PX, PY, PW, PH = 0, 278, 1080, 900
WORDS = [(a - A0, b - A0, w) for a, b, w in json.load(open(SRC + "clip_1929_1948.words.json")) if A0 <= a < A1]
CHUNKS = [["My", "first", "album"], ["came", "out", "when"], ["I", "was", "26,"], ["so", "I", "was", "already"], ["a", "different", "artist."],
          ["You", "know,"], ["a", "lot", "of", "people"], ["come", "out,"], ["they", "17,", "18,"], ["so", "their", "subject", "matter"], ["is", "that", "of", "a"], ["17", "or", "18", "year", "old."]]
HINGLISH = [(0, "Mera pehla album 26 ki umar mein aaya,"), (1.95, "toh main pehle se hi ek alag artist tha."), (4.1, "Bahut log 17-18 mein aate hain,"), (6.8, "toh unki baatein bhi 17-18 waali hoti hain.")]


def frames(path, start, n, cx, vf="", w=PW, h=PH, speed=1.0):
    cw, ch = int(1080 * w / h), 1080
    if cw > 1920: cw, ch = 1920, int(1920 * h / w) // 2 * 2
    x = max(0, min(1920 - cw, int(cx - cw / 2)))
    f = f"setpts=PTS/{speed},fps=30,crop={cw}:{ch}:{x}:0,scale={w}:{h}:flags=lanczos{vf}"
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(start), "-i", path, "-vf", f, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr0", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 4)


def put(s, fr, y):
    h, w = fr.shape[:2]; im = cairo.ImageSurface.create_for_data(bytearray(fr.tobytes()), cairo.FORMAT_RGB24, w, h, w * 4)
    s.c.set_source_surface(im, PX, y); s.c.paint()


def ticker(s, t, word, bg, fg):
    s.rect(0, 212, W, 66, bg); w = s.width(word + "   ", 44); x = -(t * 130) % w - w
    while x < W: s.text(word, x, 261, 44, fg); x += w


def credit(s, y):
    s.rect(28, y - 42, 268, 88, INK, .72, 8)
    s.text("The New York Times", 42, y - 8, 24, PAPER, "Poppins Medium"); s.text("CC BY 3.0", 42, y + 28, 24, PAPER, "Poppins Medium")


def timed():
    out_, i = [], 0
    flat = [w for _, _, w in WORDS]
    clean = lambda x: "".join(c for c in x.lower() if c.isalnum())
    for ch in CHUNKS:
        got = []
        for w in ch:
            j = i
            while j < len(flat) and clean(flat[j]) not in (clean(w), clean(w) + "old") and not clean(w).startswith(clean(flat[j]) or "#"): j += 1
            if j >= len(flat): j = min(i, len(flat) - 1)
            got.append((WORDS[j][0], w)); i = min(j + 1, len(flat))
        out_.append(got)
    return out_
CAP = timed()


def caption(s, t):
    cur = [c for c in CAP if c[0][0] <= t + .04]
    if not cur: return
    c = cur[-1]; size = 92; txt = [w.upper() for _, w in c]; sp = 24
    wid = [s.width(w, size) for w in txt]; tot = sum(wid) + sp * (len(txt) - 1)
    k = min(1, 940 / tot); size *= k; sp *= k; x = 540 - tot * k / 2
    s.rect(x - 26, 1040, tot * k + 52, 116, INK, .86, 10)
    for (st, _), w, ww in zip(c, txt, wid):
        s.text(w, x, 1132, size, ORANGE if st <= t + .04 else PAPER); x += ww * k + sp


def draw(s, t, V, B1, B2):
    if t < C1:
        s.fill(INK); put(s, V[min(len(V) - 1, int(t * FPS))], PY); ticker(s, t, "JAY-Z", ORANGE, INK); credit(s, 340); caption(s, t)
        s.text("PEHLA ALBUM", X, 1318, 122, PAPER); s.text("26 KI UMAR MEIN", X, 1450, 122, ORANGE)
        h = [x for x in HINGLISH if x[0] <= t][-1]; s.rise(h[1], X, 1518, 42, "D8D5CE", p(t, h[0], .25) if h[0] else 1, "Poppins Medium", maxw=920)
    elif t < C2:
        u = t - C1; s.fill(ORANGE); put(s, B1[min(len(B1) - 1, int(u * FPS))], PY); ticker(s, t, "HAMARI RAI", INK, PAPER); credit(s, 340)
        s.rise("LATE START NUKSAAN NAHI,", X, 1318, 122, INK, p(u, .1, .35), maxw=920); s.rise("KAHANI HAI.", X, 1490, 170, PAPER, p(u, .9, .35), maxw=920)
    elif t < C3:
        u = t - C2; s.fill(PAPER); put(s, B2[min(len(B2) - 1, int(u * FPS))], PY); ticker(s, t, "HAMARI RAI", INK, PAPER); credit(s, 340)
        s.rise("AAJ YEH 3 CHEEZEIN LIKH", X, 950, 116, INK, p(u, 0, .35), maxw=920)
        for i, l in enumerate(("JO TU 18 PE NAHI JAANTA THA", "JIS GALTI NE TUJHE BADLA", "JO SIRF TU GAA SAKTA HAI")):
            st = .7 + i * 1.0; y = 1000 + i * 172; k = out(p(u, st, .4)); s.rect(80, y, 920 * k, 155, (ORANGE, TEAL, INK)[i])
            if k > .75: s.text(str(i + 1), 115, y + 122, 118, (INK, INK, ORANGE)[i]); s.text(l, 205, y + 113, 88, (INK, INK, PAPER)[i], maxw=755)
    else:
        u = t - C3; s.fill(INK); ticker(s, t, "HAMARI RAI", TEAL, INK)
        s.rise("TUNE KIS UMAR MEIN", X, 460, 140, PAPER, p(u, 0, .35), maxw=920); s.rise("SHURU KIYA?", X, 690, 220, ORANGE, p(u, .15, .35), maxw=920)
        k = out(p(u, .8, .4)); s.rect(80, 770, 920 * k, 170, PAPER)
        if k > .7: s.text("COMMENT MEIN UMAR LIKH", 540, 892, 104, INK, align="c", maxw=850)
        s.rise("Clip: Jay-Z and Dean Baquet, in Conversation", X, 1060, 36, "D8D5CE", p(u, 1.2, .4), "Poppins Medium", maxw=920)
        s.rise("The New York Times, CC BY 3.0. Edited by us.", X, 1112, 36, "D8D5CE", p(u, 1.3, .4), "Poppins Medium", maxw=920); s.rise("@lastkushinc", X, 1200, 44, PAPER, p(u, 1.4, .4), "Poppins Medium")
X = 80


def build(path="media/r05_jayz_26.mp4", stills=None):
    bw = ",hue=s=0,eq=contrast=1.12"
    V = frames(SRC + "clip_1929_1948.mp4", A0, math.ceil(C1 * FPS), 1056)
    # The first 0.85 s of the excerpt shows the interviewer, so open on the close-up from just before it.
    n0 = round((4.4667 - A0) * FPS); V = np.concatenate([frames(SRC + "clip_1929_1948.mp4", 3.06 - n0 / FPS, n0, 1056), V[n0:]])
    B1 = frames(SRC + "clip_389_404.mp4", .3, math.ceil(4.4 * FPS), 1010, bw, speed=.8)
    B2 = frames(SRC + "clip_389_404.mp4", 4.6, math.ceil(6.4 * FPS), 960, bw, h=540, speed=.8)
    s = Pen()
    if stills:
        for i, t in enumerate(stills): draw(s, t, V, B1, B2); s.surf.write_to_png(f"out/j{i}.png")
        return
    n = round(END * FPS); tmp = "out/r05v.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "18", "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", tmp], stdin=subprocess.PIPE)
    for f in range(n): draw(s, f / FPS, V, B1, B2); s.surf.flush(); ff.stdin.write(s.surf.get_data())
    ff.stdin.close(); assert ff.wait() == 0
    beat_track(END, [C1, C2, C3], "out/r05b.wav", 43.65, 5)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-ss", str(A0), "-t", str(C1), "-i", SRC + "clip_1929_1948.mp4", "-i", "out/r05b.wav", "-filter_complex",
        f"[1:a]loudnorm=I=-15:TP=-2,aresample=44100,afade=t=in:d=0.04,afade=t=out:st={C1-.08}:d=0.08,apad=whole_dur={END}[v];[2:a]aresample=44100,volume='if(lt(t,{C1}),0.07,0.5)':eval=frame[b];[v][b]amix=2:normalize=0,alimiter=limit=0.89[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-t", str(END), "-movflags", "+faststart", path], check=True)


if __name__ == "__main__":
    build(stills=[float(x) for x in sys.argv[1:]] or None)
