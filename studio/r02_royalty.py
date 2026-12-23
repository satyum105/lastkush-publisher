from kit import *
X = 80

def paper(s, y, rot, hl=0., strike=0., stamp=0.):
    c = s.c; c.save(); c.translate(540, y); c.rotate(rot)
    s.rect(-398, -424, 820, 860, "000000", .28); s.rect(-410, -440, 820, 860, "FFFFFF")
    s.text("AGREEMENT", -350, -330, 84, INK)
    for i, w in enumerate((690, 640, 700)): s.rect(-350, -270 + i * 44, w, 14, "D5D0C6")
    if hl: s.rect(-368, -122, 736 * hl, 190, "FFD84A")
    s.text("Writer apni saari royalty", -350, -50, 52, INK, "Poppins Medium"); s.text("hamesha ke liye chhodta hai.", -350, 26, 52, INK, "Poppins Medium", maxw=700)
    if strike:
        s.rect(-368, -76, 736 * clamp(strike * 2), 13, ORANGE); s.rect(-368, 2, 736 * clamp(strike * 2 - 1), 13, ORANGE)
    for i, w in enumerate((700, 600)): s.rect(-350, 120 + i * 44, w, 14, "D5D0C6")
    s.rect(-350, 330, 320, 6, INK); s.text("Signature", -350, 382, 34, "5B5852", "Poppins Medium")
    c.set_line_width(7); s.col("2446B8"); c.move_to(-330, 312); c.curve_to(-280, 190, -260, 390, -215, 270); c.curve_to(-190, 210, -180, 370, -130, 285); c.curve_to(-100, 240, -90, 330, -45, 280); c.stroke()
    if stamp:
        z = 1 + (1 - out(stamp)) * 1.3; c.translate(170, 235); c.rotate(-.2); c.scale(z, z)
        s.col(ORANGE, clamp(stamp * 3)); c.set_line_width(12); c.rectangle(-190, -98, 380, 190); c.stroke(); s.text("VOID", 0, 66, 165, ORANGE, align="c", a=clamp(stamp * 3))
    c.restore()

def hook(s, t):
    s.fill(ORANGE); paper(s, 1420 + 6 * math.sin(t * 2), -.09)
    s.text("GAANA", X, 420, 225, INK); s.text("BECH DIYA?", X, 640, 225, INK, maxw=920)
    s.rect(0, 700, W, 170, INK); s.text("ROYALTY PHIR BHI BANTI HAI", 540, 822, 104, PAPER, align="c", maxw=940)

def line(s, t):
    s.fill(INK)
    s.rise("CONTRACT MEIN", X, 380, 130, PAPER, p(t, 0, .4)); s.rise("AISI LINE DIKHE?", X, 520, 130, PAPER, p(t, .15, .4), maxw=920)
    paper(s, 1080 + 500 * (1 - out(p(t, .1, .6))), -.03, hl=io(p(t, 1.3, .8)))

def void(s, t):
    s.fill(TEAL)
    s.rise("YEH LINE", X, 380, 130, INK, p(t, 0, .4)); s.rise("CHALTI HI NAHI", X, 520, 130, PAPER, p(t, .15, .4), maxw=920)
    st = p(t, 1.15, .22); sh = 9 * math.sin(t * 70) * (1 - p(t, 1.37, .3)) if t > 1.37 else 0
    paper(s, 1080 + sh, -.03, 1, p(t, .35, .6), st)

def who(s, t):
    s.fill(PAPER)
    s.rise("COPYRIGHT ACT, 1957", X, 380, 104, INK, p(t, 0, .4), maxw=920); s.rise("SECTION 18", X, 555, 170, ORANGE, p(t, .15, .4))
    for i, (a, b) in enumerate((("COMPOSER", "jisne dhun banayi"), ("LYRICIST", "jisne lyrics likhe"))):
        y = 700 + i * 215; k = out(p(t, .8 + i * .4, .45)); s.rect(80, y, 920 * k, 190, (INK, INK)[i])
        if k > .7: s.text(a, 120, y + 122, 104, PAPER); s.text(b, 960, y + 112, 40, "C9C4BA", "Poppins Medium", "r")
    s.rise("ROYALTY MEIN BARABAR KA", X, 1265, 100, INK, p(t, 1.9, .4), maxw=920); s.rise("HISSA. YEH HAQ CHHOOTTA NAHI.", X, 1385, 100, INK, p(t, 2.05, .4), maxw=920)
    s.rise("2012 ke amendment se", X, 1465, 40, "5B5852", p(t, 2.6, .4), "Poppins Medium")

def give(s, t):
    s.fill(INK)
    s.rise("YEH HAQ SIRF DO KO", X, 400, 128, PAPER, p(t, 0, .4), maxw=920); s.rise("DE SAKTA HAI", X, 545, 128, PAPER, p(t, .15, .4))
    for i, (n, a, b, col) in enumerate((("1", "LEGAL HEIRS", "tere waaris", TEAL), ("2", "COPYRIGHT SOCIETY", "jo royalty collect karke baante", ORANGE))):
        y = 660 + i * 390; k = out(p(t, .8 + i * .8, .5)); s.rect(80, y, 920 * k, 350, col)
        if k > .75:
            s.text(n, 120, y + 262, 250, INK); s.text(a, 300, y + 172, 118, INK, maxw=660); s.text(b, 300, y + 248, 40, INK, "Poppins Medium", maxw=660)
    s.rise("Company ko nahi. Chahe contract kuch bhi kahe.", X, 1490, 42, PAPER, p(t, 2.5, .4), "Poppins Medium", maxw=920)

def todo(s, t):
    s.fill(TEAL)
    s.rise("SIGN KARNE", X, 410, 175, INK, p(t, 0, .4)); s.rise("SE PEHLE", X, 595, 175, PAPER, p(t, .15, .4))
    for i, a in enumerate(("ROYALTY CLAUSE PADH", "IPRS MEMBER BAN", "LAWYER KO DIKHA")):
        st = .8 + i * .55; y = 775 + i * 150; k = p(t, st, .4)
        s.rect(80, y - 82, 92 * out(k), 92, INK, r=14 if k > .3 else 0); s.tick(103, y - 36, 46, PAPER, p(t, st + .25, .35)); s.rise(a, 210, y, 98, INK, k, maxw=780)
    k = out(p(t, 2.9, .4)); s.rect(80, 1190, 920 * k, 210, INK)
    if k > .6: s.text("US DOST KO BHEJ", 540, 1285, 84, PAPER, align="c"); s.text("JO SIGN KARNE WALA HAI", 540, 1372, 66, ORANGE, align="c")
    s.mark(INK); s.text("General info, legal advice nahi", 1000, 1500, 32, INK, "Poppins Medium", "r")

SCENES = [(hook, 5), (line, 7), (void, 7), (who, 9), (give, 9), (todo, 9)]
