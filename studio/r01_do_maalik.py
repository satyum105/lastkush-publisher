from kit import *
X = 80

def hook(s, t):
    s.fill(INK)
    s.disc(540, 1660, 640, ang=-.5 + t * .55)
    s.text("EK GAANE KE", X, 420, 196, PAPER, maxw=900)
    k = back(p(t, .0, .35)) if t < .35 else 1
    s.text("2 MAALIK", X, 700, 270 * (0.92 + .08 * k), ORANGE, maxw=930)
    s.text("HOTE HAIN", X, 900, 178, PAPER, maxw=900)

def split(s, t):
    s.fill(PAPER)
    g = io(p(t, .25, .8)) * 62
    s.disc(540, 1000, 370, ang=-.5 * (1 - io(p(t, 0, .45))), gap=g)
    s.rise("HAR TRACK MEIN DO CHEEZEIN", 540, 395, 86, INK, p(t, .1, .5), align="c", maxw=920)
    s.rise("GAANA", 90, 610, 118, ORANGE, p(t, .9, .5))
    s.rise("RECORDING", 990, 610, 118, "0E8F8C", p(t, 1.5, .5), align="r")
    s.rise("dhun + lyrics", 90, 1470, 46, INK, p(t, 1.1, .5), "Poppins Medium")
    s.rise("jo file bajti hai", 990, 1470, 46, INK, p(t, 1.7, .5), "Poppins Medium", "r")

def owner(s, t, bg, side, no, title, l1, l2, tag, who, small):
    s.fill(bg)
    s.disc(1080 if side == "left" else 0, 510, 335, ang=0, gap=-40 * (1 - out(p(t, 0, .6))), left=INK, right=INK, show=side)
    al, x = ("l", 80) if side == "left" else ("r", 1000)
    s.rise("MAALIK " + no, x, 420, 96, INK, p(t, .0, .4), align=al)
    s.rise(title, x, 640, 190 if side == "left" else 150, PAPER, p(t, .15, .5), align=al, maxw=560)
    s.rise(l1, 80, 960, 104, INK, p(t, .7, .45), maxw=900)
    s.rise(l2, 80, 1085, 104, INK, p(t, .9, .45), maxw=900)
    k = out(p(t, 1.9, .5))
    if k > 0:
        s.c.save(); s.c.rectangle(80, 1160, 920 * k, 250); s.c.clip()
        s.rect(80, 1160, 920, 250, INK)
        s.text(tag, 125, 1235, 42, PAPER, "Poppins Medium"); s.text(who, 125, 1370, 116, bg, maxw=830); s.c.restore()
    s.rise(small, 80, 1478, 38, INK, p(t, 2.6, .4), "Poppins Medium", maxw=900)

def one(s, t): owner(s, t, ORANGE, "left", "1", "GAANA", "JISNE DHUN BANAYI", "JISNE LYRICS LIKHE", "Royalty collect karta hai", "IPRS", "Sirf members ke liye. Join karna padta hai.")
def two(s, t): owner(s, t, TEAL, "right", "2", "RECORDING", "JISKE PAAS MASTER HAI", "LABEL, YA TU KHUD", "Streaming ka paisa aata hai", "DISTRIBUTOR SE", "Label ke saath hai? Toh label ke through.")

def both(s, t):
    s.fill(INK)
    for i, l in enumerate(("KHUD LIKHA?", "KHUD GAAYA?", "KHUD RELEASE KIYA?")):
        s.rise(l, X, 400 + i * 150, 124, PAPER, p(t, .05 + i * .45, .4), maxw=900)
    g = 200 * (1 - io(p(t, 1.5, .5))); k = out(p(t, 1.35, .4))
    if k > 0:
        s.disc(540, 1075, 285 * (.8 + .2 * k), gap=g, ang=io(p(t, 2.0, 1.2)) * .5)
        if t < 1.5: s.rect(0, 760, W, 640, INK, 1 - k)
    s.rise("TOH DONO MAALIK TU HAI", 540, 1490, 106, ORANGE, p(t, 2.2, .45), align="c", maxw=920)

def todo(s, t):
    s.fill(PAPER)
    s.rise("DONO PAISA", X, 410, 170, INK, p(t, 0, .4)); s.rise("AA RAHA HAI?", X, 590, 170, ORANGE, p(t, .15, .4))
    rows = (("DISTRIBUTOR", "recording ka paisa"), ("IPRS MEMBERSHIP", "gaane ka paisa"), ("SPLIT SHEET", "kisne kitna likha, likhit mein"))
    for i, (a, b) in enumerate(rows):
        st = .8 + i * .65; y = 790 + i * 190; k = p(t, st, .4)
        s.rect(80, y - 82, 92 * out(k), 92, INK, r=14 if k > .3 else 0); s.tick(103, y - 36, 46, (TEAL, ORANGE, PAPER)[i], p(t, st + .25, .35))
        s.rise(a, 210, y, 92, INK, k, maxw=780); s.rise(b, 210, y + 58, 42, "5B5852", p(t, st + .12, .4), "Poppins Medium")
    k = out(p(t, 3.2, .4)); s.rect(80, 1330, 920 * k, 130, INK)
    if k > .6: s.text("SAVE KAR LE", 540, 1430, 84, PAPER, align="c")
    s.mark("5B5852")

SCENES = [(hook, 5), (split, 7), (one, 8), (two, 8), (both, 8), (todo, 10)]
