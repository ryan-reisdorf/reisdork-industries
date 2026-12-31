"""Draw the site's ink illustrations. Run from repo root: python3 tools/draw_art.py
Writes media/art/ink-*.svg. Strokes are variable-width outlines, so they read as pen on paper."""
import math, random

INK = []
R = random.Random(1)


def _smooth(pts, closed):
    """Catmull-Rom through pts, resampled to about 5 units."""
    if len(pts) == 2:
        (x0, y0), (x1, y1) = pts
        n = max(2, int(math.dist(*pts)/7))
        return [(x0+(x1-x0)*i/n, y0+(y1-y0)*i/n) for i in range(n+1)]
    p = [pts[-1]]+list(pts)+list(pts[:2]) if closed else [pts[0]]+list(pts)+[pts[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        n = max(4 if math.dist(b, c) > 6 else 2, int(math.dist(b, c)/7))
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)))
    out.append(p[-2])
    return out


def _d(pts):
    return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)+'Z'


def line(*pts, w=2.6, wob=.9, taper=.55, closed=False):
    """One pen stroke through pts."""
    q = _smooth(pts, closed)
    n = len(q)
    f1, f2, a, b = R.uniform(.25, .45), R.uniform(.7, 1.1), R.uniform(0, 6), R.uniform(0, 6)
    L, S = [], []
    for i, (x, y) in enumerate(q):
        x0, y0 = q[max(i-1, 0)]
        x1, y1 = q[min(i+1, n-1)]
        l = math.hypot(x1-x0, y1-y0) or 1
        nx, ny = -(y1-y0)/l, (x1-x0)/l
        o = wob*(math.sin(i*f1+a)*.7+math.sin(i*f2+b)*.3)
        t = i/max(n-1, 1)
        k = w/2*((1-taper)+taper*math.sin(math.pi*min(max(t, .04), .96))**.5)*(1+.16*math.sin(i*f2*.7+a))
        L.append((x+nx*(o+k), y+ny*(o+k)))
        S.append((x+nx*(o-k), y+ny*(o-k)))
    INK.append(('i', _d(L+S[::-1])))


def shape(*pts, w=2.6, wob=.9, soft=False, tone=False):
    """Closed outline that hides whatever is behind it."""
    INK.append(('t' if tone else 'p', _d(_smooth(pts, True) if soft else pts)))
    if soft:
        line(*pts, pts[0], w=w, wob=wob, taper=.25)
    else:
        for a, b in zip(pts, pts[1:]+pts[:1]):
            line(a, b, w=w, wob=wob*.7, taper=.3)


def ell(cx, cy, rx, ry, a0=0, a1=360, w=2.6, fill=True, n=18, wob=.8):
    p = [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    if fill and a1-a0 >= 360:
        INK.append(('p', _d(p)))
    line(*p, w=w, wob=wob, taper=.3)


def hatch(poly, ang=-55, gap=7, w=1.3, skip=.06):
    """Pen hatching clipped to a convex or simple polygon."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    rot = [(x*c+y*s, -x*s+y*c) for x, y in poly]
    y = min(p[1] for p in rot)+gap*.6
    while y < max(p[1] for p in rot):
        xs = sorted(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]) for a, b in zip(rot, rot[1:]+rot[:1]) if (a[1] > y) != (b[1] > y))
        for a, b in zip(xs[::2], xs[1::2]):
            if b-a > 5 and R.random() > skip:
                a, b = a+R.uniform(1, 4), b-R.uniform(1, 4)
                j = R.uniform(-1, 1)
                line((a*c-y*s, a*s+y*c), (b*c-(y+j)*s, b*s+(y+j)*c), w=w, wob=.5, taper=.8)
        y += gap*R.uniform(.8, 1.2)


def el(cx, cy, rx, ry, n=24, a0=0, a1=360):
    return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n)]


def grass(x, y, n=4, h=10):
    for i in range(n):
        dx = (i-(n-1)/2)*3.5
        line((x+dx*.5, y), (x+dx, y-h*.6), (x+dx*1.9, y-h*R.uniform(.8, 1.2)), w=1.5, wob=.2, taper=.8)


def crown(cx, cy, r, lobes=9, squash=.8):
    p = []
    for i in range(lobes*3):
        a = 2*math.pi*i/(lobes*3)
        k = r*(1+(.07 if i % 3 else -.09)+R.uniform(-.04, .04))
        p.append((cx+k*math.cos(a), cy+k*squash*math.sin(a)))
    shape(*p, soft=True, w=2.5)
    for i in range(7):
        a, d = R.uniform(.1, 2.6), r*R.uniform(.25, .75)
        x, y = cx+d*math.cos(a), cy+d*squash*math.sin(a)
        line((x-8, y-2), (x-2, y+4), (x+6, y+1), w=1.5, wob=.3, taper=.8)


def trunk(x, y0, y1, w=11):
    INK.append(('p', _d([(x-w, y1), (x-w*.6, y0), (x+w*.6, y0), (x+w, y1)])))
    line((x-w*1.5, y1+2), (x-w*.75, y1-14), (x-w*.6, (y0+y1)/2), (x-w*.6, y0), w=2.6)
    line((x+w*1.5, y1+2), (x+w*.75, y1-14), (x+w*.6, (y0+y1)/2), (x+w*.6, y0), w=2.6)
    hatch([(x+1, y0), (x+w*.6, y0), (x+w*.8, y1-6), (x+2, y1-6)], ang=-80, gap=4, w=1.2)


def cloud(x, y, s=1):
    line((x-34*s, y), (x-36*s, y-10*s), (x-22*s, y-15*s), (x-14*s, y-27*s), (x+4*s, y-26*s), (x+13*s, y-15*s), (x+30*s, y-15*s), (x+36*s, y-3*s), (x+28*s, y+1*s), w=2)


# ---------- Drawings (400 x 300) ----------
def restraint():
    """One pear on a wide table."""
    shape((38, 196), (362, 196), (372, 210), (28, 210))
    for a, b in ((62, 54), (338, 346)):
        line((a-5, 211), (b-4, 284), w=2.4); line((a+6, 211), (b+3, 284), w=2.4)
    line((14, 285), (386, 285), w=2, taper=.8)
    hatch([(214, 199), (268, 199), (262, 207), (208, 207)], ang=-15, gap=3.2, w=1.2)
    p = [(200, 98), (211, 104), (215, 122), (224, 142), (234, 164), (229, 186), (210, 197), (190, 197), (171, 186), (166, 164), (176, 142), (185, 122), (189, 104)]
    shape(*p, soft=True, w=3)
    hatch([(214, 124), (224, 144), (232, 165), (227, 185), (211, 194), (206, 192), (218, 176), (217, 158), (209, 140)], ang=-50, gap=5, w=1.4)
    line((200, 100), (202, 88), (208, 78), w=3.4, taper=.2)
    shape((207, 82), (222, 70), (241, 70), (230, 82), (214, 87), soft=True, w=2)
    line((209, 82), (234, 73), w=1.2)


def privacy():
    """A closed front door."""
    line((40, 276), (360, 276), w=2.4, taper=.8)
    shape((128, 40), (272, 40), (272, 276), (128, 276))
    shape((140, 52), (260, 52), (260, 268), (140, 268), w=2.2)
    for y0, y1 in ((66, 118), (130, 182), (194, 254)):
        for x0, x1 in ((152, 194), (206, 248)):
            shape((x0, y0), (x1, y0), (x1, y1), (x0, y1), w=1.8)
            hatch([(x0+3, y1-14), (x1-3, y0+18), (x1-3, y1-3), (x0+3, y1-3)], gap=6, w=1.1)
    ell(250, 162, 4.5, 4.5, w=2.4)
    line((150, 122), (250, 122), w=1.4)
    shape((146, 276), (254, 276), (264, 288), (136, 288), w=2.2)
    hatch([(146, 277), (254, 277), (262, 287), (138, 287)], ang=88, gap=5, w=1.1)
    # pot and small tree
    trunk(316, 178, 236, 4)
    crown(316, 150, 34, squash=1.05)
    shape((296, 234), (336, 234), (331, 275), (301, 275))
    hatch([(318, 237), (334, 237), (330, 273), (318, 273)], gap=5, w=1.2)
    # lamp
    line((100, 104), (100, 92), (88, 88), w=2); shape((80, 104), (100, 104), (96, 128), (84, 128), w=2)
    line((90, 104), (90, 96), w=2)


def figure_rest(x, y):
    """Someone lying back, hat over the eyes. (x, y) is the hip."""
    shape((x-62, y-24), (x-44, y-32), (x-20, y-20), (x+4, y-16), (x+4, y), (x-30, y+1), (x-58, y-6), soft=True)          # torso
    line((x+2, y-14), (x+34, y-44), (x+58, y-2), w=2.8)                                                                  # raised knee
    line((x+2, y-2), (x+24, y-24), (x+34, y-28), (x+46, y-3), w=2.6)
    line((x+4, y-1), (x+40, y-3), w=2.4)
    shape((x+46, y-2), (x+58, y-4), (x+76, y-6), (x+77, y), (x+48, y+1), soft=True, w=2.4)
    ell(x-70, y-34, 14, 13, w=2.6)
    line((x-46, y-29), (x-60, y-48), (x-80, y-44), w=2.6)                                                                # arm behind head
    shape((x-92, y-40), (x-76, y-60), (x-60, y-56), (x-52, y-36), (x-70, y-42), soft=True, w=2.4)                        # hat
    hatch([(x-86, y-44), (x-75, y-57), (x-62, y-54), (x-57, y-42)], gap=4, w=1.2)
    hatch([(x-50, y-10), (x-20, y-10), (x, y-8), (x, y-1), (x-30, y), (x-52, y-6)], gap=5, w=1.2)


def time():
    """Resting under a tree."""
    line((20, 262), (120, 257), (240, 259), (380, 254), w=2.4, taper=.8)
    trunk(116, 120, 260, 14)
    crown(122, 88, 74, 11)
    figure_rest(224, 257)
    hatch([(150, 263), (300, 262), (290, 272), (164, 273)], ang=-8, gap=4, w=1.2)
    for x, y in ((50, 260), (330, 257), (360, 256), (72, 261)):
        grass(x, y)
    cloud(312, 84)
    line((250, 120), (256, 114), (262, 120), (268, 114), (275, 119), w=1.7)


def access():
    """An open gate and the path beyond it."""
    line((10, 150), (80, 118), (150, 140), (220, 104), (300, 138), (390, 112), w=2.2, taper=.7)
    line((200, 114), (240, 128), (262, 124), w=1.4)
    line((10, 164), (390, 160), w=1.6, taper=.8)
    line((150, 286), (178, 232), (212, 196), (204, 162), w=2.4)
    line((262, 286), (250, 232), (244, 196), (214, 162), w=2.4)
    for xs in ((20, 48, 76, 104, 132), (282, 310, 338, 366)):
        line((xs[0]-10, 200), (xs[-1]+8, 200), w=2.4); line((xs[0]-10, 238), (xs[-1]+8, 238), w=2.4)
        for x in xs:
            shape((x-6, 178), (x, 168), (x+6, 178), (x+6, 262), (x-6, 262), w=2.2)
    shape((142, 156), (158, 156), (158, 272), (142, 272)); shape((264, 156), (280, 156), (280, 272), (264, 272))
    ell(150, 149, 7, 7); ell(272, 149, 7, 7)
    # gate swung open towards us
    shape((142, 176), (92, 196), (92, 292), (142, 262), w=2.4)
    for t in (.25, .5, .75):
        x = 142-50*t
        line((x, 176+20*t), (x, 262+30*t), w=2)
    line((142, 252), (92, 206), w=2)
    hatch([(266, 160), (278, 160), (278, 270), (272, 270)], gap=5, w=1.1)
    for x, y in ((182, 280), (292, 276), (340, 274), (36, 276)):
        grass(x, y)
    ell(318, 62, 18, 18, w=2.2)


def remote():
    """A cabin by a lake."""
    line((10, 176), (70, 96), (104, 134), (152, 60), (214, 140), (252, 104), (318, 172), w=2.6)
    hatch([(152, 64), (186, 108), (206, 140), (172, 150), (164, 110)], gap=7, w=1.3)
    hatch([(70, 100), (98, 134), (84, 160), (76, 130)], gap=7, w=1.2)
    line((8, 178), (392, 178), w=2, taper=.7)
    for i, (x, h) in enumerate(((330, 62), (352, 84), (376, 66), (26, 48), (46, 58))):
        line((x, 180), (x, 180-h), w=2)
        for k in range(1, 6):
            t = k/6
            line((x, 180-h*(1.02-t*.1)-0+h*t*.75), (x-13*t-2, 180-h+h*t*.92), w=1.8); line((x, 180-h+h*t*.72), (x+13*t+2, 180-h+h*t*.92), w=1.8)
    shape((206, 186), (206, 136), (246, 104), (286, 136), (286, 186))
    shape((198, 142), (246, 102), (294, 142), (288, 148), (246, 114), (204, 148), w=2.4)
    shape((236, 186), (236, 152), (256, 152), (256, 186), w=2); shape((264, 148), (278, 148), (278, 162), (264, 162), w=1.8); shape((214, 148), (228, 148), (228, 162), (214, 162), w=1.8)
    shape((268, 122), (268, 92), (279, 92), (279, 131), w=2)
    line((273, 86), (268, 74), (278, 64), (272, 50), (282, 38), w=1.8)
    line((110, 188), (200, 187), (300, 188), (392, 192), w=2.4)
    for y, a, b in ((206, 40, 150), (212, 210, 300), (224, 90, 210), (236, 240, 360), (246, 50, 130), (258, 150, 290), (272, 80, 170)):
        line((a, y), ((a+b)/2, y+2), (b, y), w=1.6, taper=.9)
    shape((226, 187), (240, 187), (252, 226), (230, 226), w=2.2)
    for t in (.25, .5, .75):
        line((226+4*t, 187+39*t), (240+12*t, 187+39*t), w=1.3)


def flexible():
    """A hammock between two trees."""
    line((14, 270), (200, 274), (388, 268), w=2.4, taper=.8)
    trunk(66, 78, 270, 12); trunk(334, 78, 268, 12)
    crown(62, 54, 56, 10); crown(338, 54, 56, 10)
    line((74, 146), (112, 166), w=2.2); line((326, 146), (288, 166), w=2.2)
    line((74, 146), (110, 178), w=1.4); line((326, 146), (290, 178), w=1.4)
    # person, then the cloth in front
    ell(140, 172, 13, 13, w=2.6)
    line((130, 163), (140, 157), (151, 163), w=3.6)
    line((152, 182), (190, 188), (222, 184), (250, 164), (272, 172), w=2.8)
    shape((268, 164), (276, 154), (283, 158), (280, 174), soft=True, w=2.2)
    shape((110, 166), (140, 196), (200, 208), (260, 196), (290, 166), (284, 200), (246, 232), (200, 240), (154, 232), (116, 200), soft=True, w=2.8)
    for t in (.2, .4, .6, .8):
        x = 110+180*t
        line((x, 168+38*math.sin(math.pi*t)), (200+(x-200)*.86, 184+52*math.sin(math.pi*t)), w=1.4)
    line((172, 206), (176, 232), (174, 252), w=2.6); line((174, 252), (171, 259), w=2.2); line((174, 252), (178, 259), w=2)
    hatch([(140, 276), (262, 276), (250, 284), (152, 284)], ang=-6, gap=3.6, w=1.2)
    for x, y in ((30, 270), (108, 272), (298, 271), (370, 269)):
        grass(x, y)


def timeoff():
    """A deck chair and parasol by the sea."""
    line((8, 150), (392, 150), w=2, taper=.7)
    ell(86, 78, 22, 22, w=2.4)
    for y, a, b in ((164, 20, 120), (170, 180, 260), (180, 60, 170), (178, 300, 384), (192, 10, 90)):
        line((a, y), ((a+b)/2, y+2), (b, y), w=1.6, taper=.9)
    line((8, 208), (90, 214), (180, 206), (290, 212), (392, 204), w=2.2, taper=.7)
    shape((300, 132), (318, 126), (332, 132), (326, 137), (306, 137), w=1.8); line((317, 126), (317, 104), (330, 124), (317, 124), w=1.6)
    # parasol
    line((262, 78), (246, 272), w=4, taper=.1, wob=.4)
    shape((166, 104), (184, 66), (226, 42), (268, 38), (310, 52), (342, 80), (352, 116), (330, 106), (306, 112), (284, 98), (260, 104), (238, 92), (212, 102), (190, 94), soft=True, w=2.8)
    line((267, 39), (232, 62), (212, 101), w=2); line((267, 39), (258, 70), (260, 103), w=2); line((267, 39), (296, 70), (306, 111), w=2)
    hatch([(266, 42), (298, 72), (306, 108), (285, 97), (262, 101), (260, 70)], gap=5.5, w=1.3)
    hatch([(262, 41), (232, 60), (212, 98), (190, 92), (206, 62)], gap=5.5, w=1.3)
    # deck chair
    line((104, 176), (196, 268), w=3.6, taper=.1); line((196, 214), (124, 270), w=3.6, taper=.1)
    line((118, 170), (210, 262), w=2.4, taper=.1); line((210, 210), (138, 266), w=2.4, taper=.1)
    shape((106, 176), (120, 170), (140, 206), (166, 226), (208, 212), (196, 218), (160, 242), (128, 216), soft=True, w=2.6)
    hatch([(110, 178), (120, 173), (140, 208), (166, 228), (196, 218), (160, 239), (130, 214)], ang=62, gap=5, w=1.2)
    line((60, 272), (200, 278), (340, 272), w=2, taper=.9)
    for x, y in ((40, 240), (300, 246), (334, 236), (70, 252), (356, 258), (290, 262)):
        ell(x, y, 1.6, 1.2, w=1.4, n=5)


def title():
    """A desk with a blank nameplate."""
    shape((40, 176), (360, 176), (376, 192), (24, 192))
    shape((44, 192), (128, 192), (128, 284), (44, 284)); shape((272, 192), (356, 192), (356, 284), (272, 284))
    for x in (44, 272):
        line((x+4, 222), (x+80, 222), w=1.8); line((x+4, 252), (x+80, 252), w=1.8)
        for y in (207, 237, 268):
            line((x+34, y), (x+50, y), w=2.6)
    hatch([(130, 194), (270, 194), (270, 206), (130, 212)], gap=6, w=1.2)
    line((8, 285), (392, 285), w=2, taper=.8)
    # nameplate
    shape((122, 176), (130, 150), (262, 150), (270, 176), w=3)
    shape((133, 171), (138, 155), (254, 155), (259, 171), w=1.5)
    shape((262, 150), (270, 176), (282, 173), w=2.2); hatch([(264, 153), (271, 174), (280, 172)], gap=4, w=1.2)
    # lamp
    shape((304, 176), (308, 169), (336, 169), (340, 176), w=2.2)
    line((322, 168), (316, 120), (330, 82), w=2.8, taper=.1)
    shape((330, 74), (344, 92), (296, 104), (300, 84), (314, 72), w=2.6); hatch([(330, 77), (341, 91), (318, 97)], gap=4.5, w=1.2)
    # mug and pen
    shape((74, 144), (104, 144), (102, 175), (76, 175), w=2.4); line((104, 151), (115, 153), (113, 167), (102, 168), w=2.2)
    line((84, 136), (80, 126), (87, 116), (83, 106), w=1.6); line((95, 136), (91, 124), (98, 114), w=1.6)


def signpost():
    """Crossroads with blank signs. 1000 x 460."""
    line((0, 214), (140, 170), (270, 206), (420, 150), (560, 200), (720, 158), (860, 204), (1000, 176), w=2.6)
    line((420, 154), (470, 184), (520, 190), w=1.6)
    line((0, 246), (330, 236), (1000, 244), w=2, taper=.7)
    line((330, 460), (420, 350), (430, 296), (300, 262), (80, 256), w=2.8); line((620, 460), (580, 356), (612, 300), (760, 268), (960, 262), w=2.8)
    line((440, 288), (505, 270), (600, 292), w=2.4)
    for x, h in ((130, 66), (160, 86), (196, 60), (842, 78), (876, 58), (910, 84)):
        line((x, 246), (x, 246-h), w=2)
        for k in range(1, 7):
            t = k/7
            line((x, 246-h+h*t*.72), (x-15*t-2, 246-h+h*t*.94), w=1.8); line((x, 246-h+h*t*.72), (x+15*t+2, 246-h+h*t*.94), w=1.8)
    shape((492, 60), (510, 60), (511, 404), (491, 404), w=3)
    hatch([(502, 62), (509, 62), (509, 402), (503, 402)], ang=-70, gap=6, w=1.2)
    shape((520, 84), (672, 78), (700, 104), (674, 130), (520, 128), w=3); shape((480, 146), (328, 140), (300, 166), (328, 194), (480, 190), w=3)
    shape((520, 212), (640, 208), (664, 230), (642, 254), (520, 252), w=3)
    for p in ((524, 92), (524, 120), (476, 154), (476, 182), (524, 220), (524, 244)):
        ell(*p, 1.8, 1.8, w=1.6, n=6)
    hatch([(526, 122), (672, 122), (690, 108), (674, 128), (526, 127)], gap=5, w=1.2); hatch([(330, 186), (476, 184), (476, 189), (330, 192)], gap=5, w=1.2)
    for x, y in ((476, 406), (526, 408), (250, 330), (720, 340), (820, 300), (170, 300), (690, 420), (300, 420)):
        grass(x, y, 5, 14)
    cloud(250, 90, 1.3); cloud(800, 76, 1.5)
    line((560, 40), (568, 32), (576, 40), (584, 32), (593, 39), w=2); line((620, 56), (626, 50), (632, 56), (638, 50), (645, 55), w=1.8)


def valley():
    """An undisturbed valley. 1200 x 420."""
    line((0, 210), (120, 120), (190, 168), (330, 58), (450, 176), (540, 128), (660, 206), (800, 96), (910, 176), (1000, 130), (1200, 216), w=3)
    hatch([(330, 64), (400, 130), (446, 176), (380, 190), (352, 130)], gap=9, w=1.5); hatch([(800, 102), (860, 142), (906, 178), (850, 190), (822, 140)], gap=9, w=1.5)
    hatch([(120, 126), (180, 166), (160, 196), (134, 160)], gap=9, w=1.4)
    line((0, 250), (240, 226), (520, 246), (820, 228), (1200, 250), w=2.4, taper=.7)
    line((560, 244), (610, 268), (520, 296), (640, 330), (520, 420), w=3); line((590, 244), (650, 268), (580, 294), (740, 332), (700, 420), w=3)
    for y, a, b in ((354, 640, 712), (376, 612, 690), (398, 580, 660), (314, 612, 668)):
        line((a, y), (b, y+1), w=1.6, taper=.9)
    trunk(212, 250, 352, 12); crown(212, 214, 66, 11)
    for x, r in ((960, 26), (1006, 34), (1056, 24)):
        trunk(x, 262, 292, 4); crown(x, 246, r, 8)
    hatch([(216, 356), (320, 354), (300, 366), (230, 368)], ang=-6, gap=4, w=1.3)
    for x, y in ((60, 330), (110, 380), (330, 390), (420, 330), (800, 360), (880, 330), (960, 390), (1100, 350), (1150, 400), (400, 402), (780, 300), (300, 300)):
        grass(x, y, 5, 14)
    ell(980, 62, 26, 26, w=2.6)
    cloud(560, 70, 1.7); cloud(130, 66, 1.3)
    line((680, 60), (690, 50), (700, 60), (710, 50), (721, 58), w=2.2); line((746, 80), (753, 73), (760, 80), (767, 73), (775, 79), w=2)


def save(fn, w=400, h=300):
    INK.clear()
    R.seed(fn.__name__)
    fn()
    # Merge neighbouring paths of one kind, keeping paint order.
    out, last = [], None
    for k, d in INK:
        if k == last:
            out[-1][1] += d
        else:
            out.append([k, d]); last = k
    body = ''.join(f'<path class="{k}" d="{d}"/>' for k, d in out)
    open(f'media/art/ink-{fn.__name__}.svg', 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><style>.i{{fill:#1d1d1f}}.p{{fill:#fff}}@media(prefers-color-scheme:dark){{.i{{fill:#f5f5f7}}.p{{fill:#000}}}}</style>{body}</svg>\n')


if __name__ == '__main__':
    import os
    os.makedirs('media/art', exist_ok=True)
    for f in (restraint, privacy, time, access, remote, flexible, timeoff, title):
        save(f)
    save(signpost, 1000, 460)
    save(valley, 1200, 420)
