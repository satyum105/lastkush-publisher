"""Drawing, sound and encoding kit for Last Kush reels. 1080x1920, 30 fps."""
import math, os, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
import cairocffi as cairo
import numpy as np

W, H, FPS = 1080, 1920, 30
BEAT = 60 / 96
INK, PAPER, ORANGE, TEAL, DIM = "0B0B0C", "F6F1E7", "FF4B14", "17B8B4", "8C8A85"


def rgb(h): return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def out(x): return 1 - (1 - clamp(x)) ** 4
def back(x):
    x = clamp(x) - 1
    return 1 + 2.4 * x ** 3 + 1.4 * x ** 2
def io(x):
    x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def p(t, start, dur): return clamp((t - start) / dur)


class Pen:
    def __init__(s):
        s.surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); s.c = cairo.Context(s.surf)
    def fill(s, col): s.c.set_source_rgb(*rgb(col)); s.c.paint()
    def col(s, col, a=1): s.c.set_source_rgba(*rgb(col), a)
    def rect(s, x, y, w, h, col, a=1, r=0):
        c = s.c
        if r:
            c.new_sub_path()
            for cx, cy, st in ((x+w-r, y+r, -90), (x+w-r, y+h-r, 0), (x+r, y+h-r, 90), (x+r, y+r, 180)):
                c.arc(cx, cy, r, math.radians(st), math.radians(st + 90))
            c.close_path()
        else: c.rectangle(x, y, w, h)
        s.col(col, a); c.fill()
    def font(s, size, face="Anton"):
        bold = cairo.FONT_WEIGHT_NORMAL
        s.c.select_font_face(face, cairo.FONT_SLANT_NORMAL, bold); s.c.set_font_size(size)
    def width(s, txt, size, face="Anton"):
        s.font(size, face); return s.c.text_extents(txt)[4]
    def text(s, txt, x, y, size, col, face="Anton", align="l", a=1, maxw=None):
        if maxw:
            w = s.width(txt, size, face)
            if w > maxw: size *= maxw / w
        w = s.width(txt, size, face)
        s.c.move_to(x - (w if align == "r" else w / 2 if align == "c" else 0), y)
        s.col(col, a); s.c.show_text(txt); s.c.new_path()
        return size, w
    def rise(s, txt, x, y, size, col, k, face="Anton", align="l", maxw=None):
        """Line of text sliding up from behind its own baseline."""
        if k <= 0: return
        s.c.save(); s.c.rectangle(0, y - size * 1.12, W, size * 1.38); s.c.clip()
        s.text(txt, x, y + (1 - out(k)) * size * 1.4, size, col, face, align, maxw=maxw); s.c.restore()
    def disc(s, cx, cy, r, ang=0., gap=0., left=ORANGE, right=TEAL, show="both"):
        """The record: one half is the song, the other half is the recording."""
        c = s.c; c.save(); c.translate(cx, cy); c.rotate(ang)
        for side, colr in ((-1, left), (1, right)):
            if show == "left" and side == 1 or show == "right" and side == -1: continue
            c.save(); c.translate(side * gap, 0)
            c.rectangle(0 if side == 1 else -r * 1.05, -r * 1.05, r * 1.05, r * 2.1); c.clip()
            c.arc(0, 0, r, 0, 2 * math.pi); s.col(colr); c.fill()
            c.set_line_width(max(2, r * .008))
            for i in range(9):
                c.arc(0, 0, r * (.47 + i * .055), 0, 2 * math.pi); s.col(INK, .30); c.stroke()
            c.arc(0, 0, r * .36, 0, 2 * math.pi); s.col(INK); c.fill()
            c.arc(0, 0, r * .30, 0, 2 * math.pi); s.col(PAPER); c.fill()
            c.arc(0, 0, r * .045, 0, 2 * math.pi); s.col(INK); c.fill(); c.restore()
        if show == "both" and abs(gap) < .5:   # closed record: one clean label, no seam
            for q, colr in ((.36, INK), (.30, PAPER), (.045, INK)): c.arc(0, 0, r * q, 0, 2 * math.pi); s.col(colr); c.fill()
        c.restore()
    def tick(s, x, y, size, col, k):
        if k <= 0: return
        pts = [(x, y), (x + size * .36, y + size * .36), (x + size, y - size * .42)]
        c = s.c; c.set_line_width(size * .2); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        k = out(k); c.move_to(*pts[0]); a = clamp(k / .35); b = clamp((k - .35) / .65)
        c.line_to(pts[0][0] + (pts[1][0]-pts[0][0])*a, pts[0][1] + (pts[1][1]-pts[0][1])*a)
        if b: c.line_to(pts[1][0] + (pts[2][0]-pts[1][0])*b, pts[1][1] + (pts[2][1]-pts[1][1])*b)
        s.col(col); c.stroke()
    def mark(s, col): s.text("@lastkushinc", 80, 1510, 34, col, "Poppins Medium")


def _scene(args):
    mod, name, i, path = args
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    fn, beats = __import__(mod).SCENES[i]
    tmp = path[:-4] + ".part.mp4"; pen = Pen(); start = sum(b for _, b in __import__(mod).SCENES[:i])
    n = round((start + beats) * BEAT * FPS) - round(start * BEAT * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-vf", "scale=out_color_matrix=bt709", tmp], stdin=subprocess.PIPE)
    for f in range(n):
        fn(pen, f / FPS); pen.surf.flush(); ff.stdin.write(pen.surf.get_data())
    ff.stdin.close()
    if ff.wait(): raise RuntimeError("encode failed")
    os.replace(tmp, path); return path


def still(mod, i, t, path):
    pen = Pen(); __import__(mod).SCENES[i][0](pen, t); pen.surf.write_to_png(path)


def beat_track(total, cuts, path, root=43.65, seed=1):
    """Original beat made from scratch: kick, clap, hats, bass and a plucked minor riff."""
    sr = 44100; n = int(total * sr); L = np.zeros(n + sr * 2); rng = np.random.default_rng(seed)
    def add(sig, at, g):
        i = int(at * sr)
        if i < n: L[i:i + len(sig)] += sig[:len(L) - i] * g
    tt = lambda d: np.arange(int(d * sr)) / sr
    k = tt(.38); kick = np.sin(2*np.pi*(46*k + 95*(1-np.exp(-k*32))/32)) * np.exp(-k*8.5)
    c = tt(.22); clap = np.diff(rng.normal(size=len(c)+1)) * np.exp(-c*22) * .5
    h = tt(.05); hat = np.diff(np.diff(rng.normal(size=len(h)+2))) * np.exp(-h*85) * .3
    def bass(f, d): x = tt(d); return np.tanh(1.7*np.sin(2*np.pi*f*x)) * np.minimum(1, x*200) * np.exp(-x*2.1)
    def pluck(f): x = tt(.8); return sum(np.sin(2*np.pi*f*m*x)/m**1.5*np.exp(-x*(4+2.2*m)) for m in (1,2,3,4)) * np.minimum(1, x*400)
    semi = lambda s: 2 ** (s / 12); riff = [0, 3, 7, 10, 7, 3, 12, 7]; prog = [0, 0, -4, -2]
    beats = int(total / BEAT)
    for b in range(beats):
        at = b * BEAT; bar = b // 4; pr = prog[bar % 4]
        if b % 4 in (0,): add(kick, at, .95); add(bass(root*semi(pr), 1.0), at, .40)
        if b % 4 == 2: add(clap, at, .55); add(kick, at + BEAT/2, .75); add(bass(root*semi(pr), .5), at + BEAT/2, .34)
        for e in range(2): add(hat, at + e*BEAT/2, .34 if e else .22)
        if b % 4 == 3: add(hat, at + BEAT*.75, .25)
        for e in range(2):
            j = (b*2 + e) % 8
            if j not in (3,): add(pluck(root*8*semi(pr + riff[j])), at + e*BEAT/2, .13)
    w = tt(.35); swoosh = np.convolve(rng.normal(size=len(w)), np.ones(9)/9, "same") * (w/.35)**3
    for ct in cuts: add(swoosh, ct - .35, .32)
    L = np.tanh(L[:n] * 1.05); f = int(.5*sr); L[-f:] *= np.linspace(1, 0, f); L *= .82 / np.abs(L).max()
    with wave.open(path, "wb") as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((L*32767).astype("<i2").tobytes())


def render(mod, outpath, root=43.65, seed=1, only=None):
    S = __import__(mod).SCENES; d = f"out/{mod}"; os.makedirs(d, exist_ok=True)
    jobs = [(mod, fn.__name__, i, f"{d}/{i}.mp4") for i, (fn, _) in enumerate(S) if only is None or i in only]
    with ProcessPoolExecutor(2) as ex: list(ex.map(_scene, jobs))
    with open(f"{d}/list.txt", "w") as f: f.writelines(f"file '{i}.mp4'\n" for i in range(len(S)))
    t, cuts = 0, []
    for _, b in S[:-1]: t += b; cuts.append(t * BEAT)
    total = sum(b for _, b in S) * BEAT; beat_track(total, cuts, f"{d}/beat.wav", root, seed)
    tmp = outpath[:-4] + ".part.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", f"{d}/list.txt", "-i", f"{d}/beat.wav",
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5", "-ar", "44100", "-ac", "2", "-c:a", "aac", "-b:a", "160k",
        "-shortest", "-movflags", "+faststart", tmp], check=True); os.replace(tmp, outpath)
