from kit import *
X = 80

def ticker(s, t, bg, fg):
    s.rect(0, 212, W, 66, bg); w = s.width("COMMENTARY   ", 44); x = -(t * 130) % w - w
    while x < W: s.text("COMMENTARY", x, 261, 44, fg); x += w

def person(s, x, y, r, col, up=0.):
    c = s.c; s.col(col); y -= up
    c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(x, y + r * 3.1); c.scale(r * 1.75, r * 1.9); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.close_path(); c.fill()
    c.rectangle(x - r * 1.75, y + r * 3.05, r * 3.5, r * 4 + up); c.fill()

def crowd(s, t, top, cols, rows=5, k=1.):
    n = 0
    for j in range(rows):
        r = 34 + j * 7; step = r * 3.7; y = top + j * 118; m = int(W / step) + 2
        for i in range(m):
            n += 1
            if ((i * 7 + j * 13) % 20) / 20 > k: continue
            up = 13 * abs(math.sin(math.pi * t / BEAT + (i * 1.7 + j) % 3 * .5))
            person(s, i * step - (step / 2 if j % 2 else 0) + 12, y, r, cols[(i + j * 2) % len(cols)], up)

def hook(s, t):
    s.fill(ORANGE); crowd(s, t, 1210, (INK, "2A1A14", INK, TEAL))
    ticker(s, t, INK, PAPER)
    s.text("LABELS AB VIEWS NAHI,", X, 440, 140, INK, maxw=920); s.text("CROWD DEKH", X, 660, 200, PAPER, maxw=920); s.text("RAHE HAIN", X, 865, 200, PAPER, maxw=920)
    s.rect(80, 920, 920, 180, INK); s.text("SAHI YA GALAT?", 540, 1060, 132, PAPER, align="c", maxw=840)

def kisne(s, t):
    s.fill(PAPER); ticker(s, t + 3.1, INK, PAPER)
    s.rise("KISNE KAHA?", X, 420, 96, "8A857B", p(t, 0, .35))
    s.rise("KEVIN GRIFFIN", X, 595, 190, INK, p(t, .12, .4), maxw=920)
    s.rise("Better Than Ezra ke singer", X, 670, 50, INK, p(t, .35, .4), "Poppins Medium"); s.rise("Playlisted podcast pe", X, 738, 50, INK, p(t, .45, .4), "Poppins Medium")
    k = out(p(t, 1.1, .45)); s.rect(80, 810, 920 * k, 560, TEAL)
    if k > .7:
        s.text("VIEWS BANAYE", 130, 970, 150, INK, maxw=820); s.text("JA SAKTE HAIN.", 130, 1130, 150, INK, maxw=820)
        s.rise("CROWD NAHI.", 130, 1310, 170, PAPER, p(t, 2.0, .35), maxw=820)
    s.rise("Unki baat, hamare shabdon mein", X, 1445, 42, "5B5852", p(t, 2.5, .4), "Poppins Medium")

def verdict(s, t):
    s.fill(INK); ticker(s, t + 8, ORANGE, INK)
    s.rise("HAMARA VERDICT", X, 430, 110, "B9B5AC", p(t, 0, .35))
    k = back(p(t, .25, .45)) if t > .25 else 0
    if k > 0: s.disc(540, 850, 330 * max(.01, k), ang=0, gap=26 * io(p(t, .9, .5)), left=TEAL, right="34322F")
    s.rise("AADHA SAHI", 540, 1430, 230, PAPER, p(t, .9, .4), align="c", maxw=920)

def dono(s, t):
    s.fill(PAPER); ticker(s, t + 11.2, INK, PAPER)
    s.rise("KYUNKI DONO KA KAAM ALAG HAI", X, 420, 104, INK, p(t, 0, .35), maxw=920)
    for i, (a, l1, l2, bg, fg, st) in enumerate((("VIEWS", "MEETING DILA", "SAKTE HAIN", TEAL, INK, .5), ("CROWD", "DEAL KO STRONG", "KARTA HAI", ORANGE, INK, 1.7))):
        y = 490 + i * 490; k = out(p(t, st, .45)); s.rect(80, y, 920 * k, 460, bg)
        if k > .75:
            s.text(a, 125, y + 200, 190, PAPER); s.text(l1, 125, y + 315, 100, fg, maxw=600); s.text(l2, 125, y + 420, 100, fg, maxw=600)
            if i == 0:
                c = s.c; c.save(); c.translate(830, y + 170); s.col(INK); c.move_to(-120, 0); c.curve_to(-60, -100, 60, -100, 120, 0); c.curve_to(60, 100, -60, 100, -120, 0); c.fill()
                c.arc(0, 0, 46, 0, 2 * math.pi); s.col(PAPER); c.fill(); c.arc(0, 0, 20, 0, 2 * math.pi); s.col(INK); c.fill(); c.restore()
            else:
                c = s.c; c.save(); c.rectangle(690, y + 30, 290, 178); c.clip()
                for dx, dy, col in ((-78, 20, "2A1A14"), (78, 20, "2A1A14"), (0, 60, INK)): person(s, 835 + dx, y + 72 + dy, 30, col, 7 * abs(math.sin(math.pi * t / BEAT + dx)))
                c.restore()

def karo(s, t):
    s.fill(TEAL); ticker(s, t + 16.2, INK, PAPER)
    s.rise("AGLE GIG PE", X, 460, 175, INK, p(t, 0, .35)); s.rise("YEH KAR", X, 645, 175, PAPER, p(t, .15, .35))
    for i, (a, b) in enumerate((("VENUE CHHOTA RAKH", "bhara hua room zyada bolta hai"), ("50 LOG KHUD LA", "jo sirf tere liye aaye"), ("SABOOT SAVE KAR", "crowd ka video + ticket count"))):
        st = .7 + i * .8; y = 830 + i * 205; k = p(t, st, .4)
        s.rect(80, y - 86, 98 * out(k), 98, INK, r=14 if k > .3 else 0); s.tick(105, y - 37, 48, PAPER, p(t, st + .25, .35))
        s.rise(a, 215, y, 108, INK, k, maxw=780); s.rise(b, 215, y + 66, 45, INK, p(t, st + .12, .4), "Poppins Medium", maxw=780)

def end(s, t):
    s.fill(INK); crowd(s, t, 1290, ("1E1D1B", "262421", "1E1D1B", ORANGE), k=.95); ticker(s, t + 21.2, TEAL, INK)
    s.rise("TERE LAST GIG MEIN", X, 450, 132, PAPER, p(t, 0, .35), maxw=920); s.rise("KITNE LOG", X, 680, 240, ORANGE, p(t, .15, .35), maxw=920); s.rise("SIRF TERE LIYE AAYE?", X, 830, 132, PAPER, p(t, .3, .35), maxw=920)
    k = out(p(t, 1.2, .4)); s.rect(80, 900, 920 * k, 150, PAPER)
    if k > .7: s.text("COMMENT MEIN NUMBER LIKH", 540, 1008, 96, INK, align="c", maxw=850)
    s.rise("Poori baat sunni hai? @playlistedpod", X, 1125, 44, PAPER, p(t, 1.8, .4), "Poppins Medium", maxw=900); s.rise("@lastkushinc", X, 1185, 40, "B9B5AC", p(t, 1.9, .4), "Poppins Medium")

SCENES = [(hook, 5), (kisne, 8), (verdict, 5), (dono, 8), (karo, 8), (end, 7)]
