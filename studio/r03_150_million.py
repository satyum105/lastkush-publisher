from kit import *
X = 80

def ticker(s, t, bg, fg):
    s.rect(0, 212, W, 66, bg); w = s.width("LAST KUSH INC.   ", 44); x = -(t * 130) % w - w
    while x < W: s.text("LAST KUSH INC.", x, 261, 44, fg); x += w

def record(s, cx, y, rx, th, col, top=False):
    c = s.c; ry = rx * .17
    def ell(yy, r=1.):
        c.save(); c.translate(cx, yy); c.scale(rx * r, ry * r); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    ell(y + th); s.col(INK); c.fill(); c.rectangle(cx - rx, y, 2 * rx, th); c.fill()
    ell(y); s.col(col); c.fill()
    ell(y + th * .5); c.set_line_width(max(2, th * .16)); c.save(); c.reset_clip(); c.restore(); s.col(col); c.stroke(); ell(y); s.col(col); c.fill()
    if top:
        ell(y, .42); s.col(INK); c.fill(); ell(y, .34); s.col(PAPER); c.fill(); ell(y, .06); s.col(INK); c.fill()

def stack(s, cx, base, rx, n, th, cols, k=1.):
    m = max(0, int(math.ceil(n * k)))
    for i in range(m): record(s, cx, base - (i + 1) * th, rx, th, cols[i % len(cols)], i == m - 1)
    return base - m * th

def hook(s, t):
    s.fill(PAPER); g = .55 + .45 * out(p(t, 0, 1.3))
    stack(s, 270, 1960, 250, 30, 24, (ORANGE, "FF6B3B"), g); stack(s, 800, 1960, 250, 22, 24, (TEAL, "3CCBC7"), g)
    ticker(s, t, INK, PAPER)
    s.text("$150 MILLION", X, 520, 250, INK, maxw=920)
    s.text("INDIAN GAANON AUR FILMON PE", X, 660, 110, INK, maxw=920)
    s.rect(80, 720, 920, 190, ORANGE); s.text("BOLLYWOOD PE NAHI", 540, 866, 138, INK, align="c", maxw=860)

def kisne(s, t):
    s.fill(INK); ticker(s, t + 3.1, ORANGE, INK)
    s.rise("KISNE LAGAYE?", X, 440, 120, DIM, p(t, 0, .35))
    s.rise("BAIN", X, 720, 300, PAPER, p(t, .15, .4)); s.rise("CAPITAL", X, 1000, 300, PAPER, p(t, .3, .4), maxw=920)
    s.rise("American investment firm", X, 1085, 50, PAPER, p(t, .6, .4), "Poppins Medium")
    k = out(p(t, 1.3, .45)); s.rect(80, 1170, 920 * k, 270, TEAL)
    if k > .7: s.text("IVY ENTERTAINMENT KE THROUGH", 120, 1290, 90, INK, maxw=840); s.text("2020 se ab tak, regional music aur films", 120, 1385, 46, INK, "Poppins Medium", maxw=840)

def kahan(s, t):
    s.fill(TEAL); ticker(s, t + 6.9, INK, PAPER)
    s.rise("PAISA KAHAN GAYA?", X, 440, 120, INK, p(t, 0, .35), maxw=920)
    for i, (w, st) in enumerate((("TELUGU", .35), ("BHOJPURI", .95))):
        k = out(p(t, st, .4)); y = 510 + i * 400
        s.rect(80, y, 920 * k, 370, (ORANGE, INK)[i])
        if k > .75: s.text(w, 540, y + (300 if i == 0 else 285), 300, (INK, PAPER)[i], align="c", maxw=850)
    s.rise("Jaise regional markets mein.", X, 1395, 54, INK, p(t, 1.7, .4), "Poppins Medium"); s.rise("Aur paisa lagane ka plan hai.", X, 1470, 54, INK, p(t, 1.9, .4), "Poppins Medium")

def kyun(s, t):
    s.fill(PAPER); ticker(s, t + 10.6, INK, PAPER)
    s.rise("INDEPENDENT MUSIC", X, 440, 130, INK, p(t, 0, .35), maxw=920); s.rise("BADH RAHA HAI", X, 590, 130, ORANGE, p(t, .15, .35))
    for i, (yr, n, lab) in enumerate((("2023", 35, "<35%"), ("2024", 37, "37%"), ("2025", 43, "43%"))):
        cx = 215 + i * 325; k = out(p(t, .6 + i * .5, .6))
        if k <= 0: continue
        top = stack(s, cx, 1370, 125, n, 13, ((TEAL, "3CCBC7") if i < 2 else (ORANGE, "FF6B3B")), k)
        s.text(lab, cx, top - 45, 92 if i < 2 else 120, INK, align="c"); s.text(yr, cx, 1450, 50, INK, "Poppins Medium", "c")
    s.rise("India ke digital music consumption mein hissa", X, 1520, 40, "5B5852", p(t, .5, .4), "Poppins Medium", maxw=900)

def par(s, t):
    s.fill(ORANGE); ticker(s, t + 15, INK, PAPER)
    s.rise("PAR CREATORS?", X, 460, 160, INK, p(t, 0, .35), maxw=920)
    q = io(p(t, .9, .9)); v = round(60 - 5 * q)
    s.text(f"{v}%", 540, 930, 470, PAPER if q > .02 else INK, align="c")
    s.rise("2023 mein 60%. 2025 mein 55%.", 540, 1030, 52, INK, p(t, .5, .4), "Poppins Medium", "c")
    k = out(p(t, 1.9, .4)); s.rect(80, 1110, 920 * k, 320, INK)
    if k > .7: s.text("ITNE HI CREATORS KA GHAR", 120, 1245, 96, PAPER, maxw=840); s.text("APNE MUSIC SE CHALTA HAI", 120, 1375, 96, PAPER, maxw=840)

def end(s, t):
    s.fill(INK); ticker(s, t + 19.4, TEAL, INK)
    s.rise("PAISA AA RAHA HAI.", X, 460, 140, PAPER, p(t, 0, .35), maxw=920)
    s.rise("TERE GAANE KE RIGHTS", X, 650, 140, ORANGE, p(t, .5, .35), maxw=920); s.rise("KISKE PAAS HAIN?", X, 810, 140, ORANGE, p(t, .65, .35), maxw=920)
    k = out(p(t, 1.7, .4)); s.rect(80, 920, 920 * k, 390, PAPER)
    if k > .7: s.text("COMMENT KAR:", 120, 1040, 84, INK); s.text("TU KIS BHASHA MEIN", 120, 1155, 100, INK, maxw=840); s.text("GAANA BANATA HAI?", 120, 1270, 100, INK, maxw=840)
    s.rise("Sources: Bloomberg, 25 Nov 2026", X, 1400, 36, "B9B5AC", p(t, 2.2, .4), "Poppins Medium"); s.rise("EY-IPRS music creator report, Nov 2026", X, 1450, 36, "B9B5AC", p(t, 2.3, .4), "Poppins Medium")
    s.mark(PAPER) if t > 2.4 else None

SCENES = [(hook, 5), (kisne, 6), (kahan, 6), (kyun, 8), (par, 8), (end, 8)]
