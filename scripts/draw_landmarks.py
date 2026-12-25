"""Draw simple line art of well-known places in each city and save it in docs/art.js.

    python scripts/draw_landmarks.py

The drawings are made from basic shapes (arches, domes, towers). They are decoration, not to scale.
x runs left to right from 0 to 1000 and y runs up from the ground.
"""
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "docs/art.js"
H = 520
parts = []


def add(d, w=1.6, solid=True):
    """Keep one path. Solid shapes hide what was drawn behind them."""
    parts.append(f'<path d="{d}" stroke-width="{w}"' + ("" if solid else ' fill="none"') + "/>")


def pt(x, y):
    return f"{x:.1f} {H - 12 - y:.1f}"


def poly(points, w=1.6, close=True, solid=True):
    add("M" + "L".join(pt(*p) for p in points) + ("Z" if close else ""), w, solid and close)


def line(x0, y0, x1, y1, w=.9):
    poly([(x0, y0), (x1, y1)], w, False)


def box(cx, y, w, h, s=1.6):
    poly([(cx - w / 2, y), (cx + w / 2, y), (cx + w / 2, y + h), (cx - w / 2, y + h)], s)


def slab(cx, y, w, h=5):
    box(cx, y, w, h, 1.2)


def arch(cx, y, w, h, s=1.2, point=True):
    """A doorway or window. Pointed (Mughal) or round."""
    r, spring = w / 2, y + h - w * (.62 if point else .5)
    if point:
        top = f"C{pt(cx - r, spring + w * .34)} {pt(cx - r * .45, y + h - w * .1)} {pt(cx, y + h)}C{pt(cx + r * .45, y + h - w * .1)} {pt(cx + r, spring + w * .34)} {pt(cx + r, spring)}"
    else:
        k = r * .552
        top = f"C{pt(cx - r, spring + k)} {pt(cx - k, y + h)} {pt(cx, y + h)}C{pt(cx + k, y + h)} {pt(cx + r, spring + k)} {pt(cx + r, spring)}"
    add(f"M{pt(cx - r, y)}L{pt(cx - r, spring)}{top}L{pt(cx + r, y)}Z", s)


def arcade(x0, x1, y, h, n, fill=.66, s=.9, point=True):
    step = (x1 - x0) / n
    for i in range(n):
        arch(x0 + step * (i + .5), y, step * fill, h, s, point)


def finial(cx, y, h):
    line(cx, y, cx, y + h, 1.3)
    for f, r in ((.18, .13), (.42, .09)):
        x, yy, r = cx, y + h * f, h * r
        add(f"M{pt(x - r, yy)}A{r:.1f} {r:.1f} 0 1 1 {pt(x + r, yy)}A{r:.1f} {r:.1f} 0 1 1 {pt(x - r, yy)}Z", 1)


def dome(cx, y, w, h, bulge=.1, ribs=0, s=1.6, top=.28):
    """An onion dome (bulge above 0) or a plain one (bulge 0)."""
    r, b = w / 2, w * bulge
    side = lambda k: f"C{pt(cx - (r + b * 1.6) * k, y + h * .42)} {pt(cx - r * .62 * k, y + h * .8)} {pt(cx, y + h)}" if bulge else \
        f"C{pt(cx - r * k, y + h * .56)} {pt(cx - r * .56 * k, y + h)} {pt(cx, y + h)}"
    back = f"C{pt(cx + r * .62, y + h * .8)} {pt(cx + r + b * 1.6, y + h * .42)} {pt(cx + r, y)}" if bulge else \
        f"C{pt(cx + r * .56, y + h)} {pt(cx + r, y + h * .56)} {pt(cx + r, y)}"
    add(f"M{pt(cx - r, y)}{side(1)}{back}Z", s)
    for i in range(1, ribs + 1):
        k = 1 - 2 * i / (ribs + 1)
        add(f"M{pt(cx - r * k, y)}{side(k)}", .7, False)
    if top:
        finial(cx, y + h, h * top + 5)


def chhatri(cx, y, w, h, n=3):
    """A small domed pavilion on pillars."""
    slab(cx, y, w * 1.1, h * .06)
    base, tall = y + h * .06, h * .4
    for i in range(n + 1):
        x = cx - w * .42 + w * .84 * i / n
        line(x, base, x, base + tall, 1.1)
    for i in range(n):
        x = cx - w * .42 + w * .84 * (i + .5) / n
        arch(x, base, w * .84 / n * .86, tall * .96, .7)
    poly([(cx - w * .62, base + tall), (cx + w * .62, base + tall), (cx + w * .48, base + tall + h * .08), (cx - w * .48, base + tall + h * .08)], 1.2)
    dome(cx, base + tall + h * .08, w * .8, h * .36, .09, 1, 1.3)


def tower(cx, y, w, h, rings=3, taper=.8, cap=True):
    """A minaret with balconies."""
    top = w * taper
    poly([(cx - w / 2, y), (cx + w / 2, y), (cx + top / 2, y + h), (cx - top / 2, y + h)])
    for k in (-.2, .2):
        line(cx + w * k, y, cx + top * k, y + h, .6)
    for i in range(1, rings + 1):
        yy, ww = y + h * i / rings, w + (top - w) * i / rings
        poly([(cx - ww * .5, yy - 7), (cx + ww * .5, yy - 7), (cx + ww * .78, yy), (cx + ww * .78, yy + 5), (cx - ww * .78, yy + 5), (cx - ww * .78, yy)], 1.1)
    if cap:
        chhatri(cx, y + h + 5, top * 1.05, w * 2.3, 2)


def merlons(x0, x1, y, n, h=8):
    step = (x1 - x0) / n
    d = "".join(f"M{pt(x0 + step * i + step * .1, y)}L{pt(x0 + step * i + step * .1, y + h * .6)}L{pt(x0 + step * (i + .5), y + h)}L{pt(x0 + step * (i + .9), y + h * .6)}L{pt(x0 + step * (i + .9), y)}" for i in range(n))
    add(d, .9, False)


def gopuram(cx, y, w, h, tiers=7):
    """A South Indian temple gateway tower."""
    base = h * .2
    box(cx, y, w, base)
    slab(cx, y + base - 6, w * 1.05, 6)
    for k in (-.42, -.34, -.24, .24, .34, .42):
        line(cx + w * k, y, cx + w * k, y + base - 6, .8)
    arch(cx, y, w * .22, base * .8, 1.3, False)
    yy, body = y + base, h * .64
    heights = [1 - .06 * i for i in range(tiers)]
    unit = body / sum(heights)
    for i, k in enumerate(heights):
        t, ww = unit * k, w * (.93 - .5 * i / tiers)
        nxt = w * (.93 - .5 * (i + .7) / tiers)
        poly([(cx - ww / 2, yy), (cx + ww / 2, yy), (cx + nxt / 2, yy + t * .78), (cx - nxt / 2, yy + t * .78)], 1.3)
        n = max(5, 11 - i) | 1
        for j in range(n):
            x = cx + (j - (n - 1) / 2) * nxt / n
            if j == n // 2:
                arch(x, yy + 1, nxt / n * 1.1, t * .72, 1, False)
            else:
                arch(x, yy + 1, nxt / n * .62, t * .55, .7, False)
        slab(cx, yy + t * .78, nxt * 1.06, t * .2)
        yy += t
    ww, cap = w * .42, h * .13
    add(f"M{pt(cx - ww / 2, yy)}C{pt(cx - ww * .66, yy + cap * .9)} {pt(cx - ww * .4, yy + cap)} {pt(cx - ww * .3, yy + cap)}L{pt(cx + ww * .3, yy + cap)}C{pt(cx + ww * .4, yy + cap)} {pt(cx + ww * .66, yy + cap * .9)} {pt(cx + ww / 2, yy)}Z")
    arch(cx, yy, ww * .3, cap * .8, 1, False)
    for i in range(5):
        finial(cx + ww * .27 * (i - 2) / 2, yy + cap, h * .045 + 5)


def cable_bridge(x0, x1, deck, towers, height, n=9, legs=True):
    poly([(x0, deck), (x1, deck), (x1, deck + 7), (x0, deck + 7)], 1.3)
    for tx, reach in towers:
        for side in (-1, 1):
            for i in range(1, n + 1):
                line(tx, deck + height * (.52 + .45 * i / n), tx + side * reach * i / n, deck + 7, .6)
        if legs:
            poly([(tx - 13, 0), (tx - 7, 0), (tx + 1, deck + height), (tx - 3, deck + height)], 1.4)
            poly([(tx + 7, 0), (tx + 13, 0), (tx + 3, deck + height), (tx - 1, deck + height)], 1.4)
        else:
            box(tx, 0, 9, deck + height, 1.5)


def water(x0, x1, y=0, rows=3):
    for r in range(rows):
        x = x0 + (r * 37) % 60
        while x < x1 - 40:
            add(f"M{pt(x, y - r * 5)}q8 -4 16 0t16 0", .8, False)
            x += 74 + 23 * ((r + int(x)) % 3)


def palm(x, h, lean=10):
    add(f"M{pt(x - 2, 0)}Q{pt(x + lean * .2, h * .5)} {pt(x + lean, h)}", 1.6, False)
    for dx, dy in ((-30, -6), (-26, 10), (-12, 20), (10, 21), (25, 11), (30, -5), (-19, -18), (19, -18)):
        s = h / 130
        add(f"M{pt(x + lean, h)}Q{pt(x + lean + dx * .55 * s, h + (dy + 15) * s)} {pt(x + lean + dx * s, h + dy * s)}", 1, False)


def hill(points, w=1.3):
    d = f"M{pt(*points[0])}"
    for (a, b), (c, e) in zip(points, points[1:]):
        m = (a + c) / 2
        d += f"C{pt(m, b)} {pt(m, e)} {pt(c, e)}"
    add(d + "Z", w)


def ground(x0=30, x1=970):
    line(x0, 0, x1, 0, 1.3)


# ---------------------------------------------------------------- the cities
def delhi():
    # Qutub Minar
    y, w = 0, 62
    for i, h in enumerate((150, 82, 66, 54, 36)):
        nw = w * (.8 if i < 4 else .9)
        poly([(190 - w / 2, y), (190 + w / 2, y), (190 + nw / 2, y + h), (190 - nw / 2, y + h)])
        n = 7 if i < 3 else 3
        for j in range(1, n + 1):
            k = j / (n + 1) - .5
            line(190 + w * k, y, 190 + nw * k, y + h, .7)
        for k in (.35, .7) if i < 3 else (.5,):
            slab(190, y + h * k, w + (nw - w) * k, 6)
        y += h
        poly([(190 - nw * .5, y - 8), (190 + nw * .5, y - 8), (190 + nw * .72, y), (190 + nw * .72, y + 6), (190 - nw * .72, y + 6), (190 - nw * .72, y)], 1.2)
        w = nw * .95
        y += 6
    # India Gate
    box(500, 0, 250, 214); slab(500, 150, 262, 7); slab(500, 214, 268, 9)
    box(500, 223, 226, 34); slab(500, 257, 236, 7); box(500, 264, 150, 14); box(500, 278, 96, 12); dome(500, 290, 60, 12, 0, 0, 1.3, 0)
    arch(500, 0, 112, 186, 1.8, False); arch(500, 0, 96, 176, .8, False)
    for x in (404, 596):
        arch(x, 0, 34, 84, 1.2, False); box(x, 100, 40, 36, .9); slab(x, 86, 60, 5)
        box(x, 168, 36, 34, .8)
    for x in (382, 426, 574, 618):
        line(x, 0, x, 150, .7)
    for i in range(12):
        line(405 + i * 17.3, 229, 405 + i * 17.3, 251, .6)
    # Lotus Temple
    c = 815
    def petal(cx, y, w, h, lean=0, s=1.5):
        add(f"M{pt(cx - w / 2, y)}C{pt(cx - w * .62 + lean * .3, y + h * .5)} {pt(cx - w * .2 + lean, y + h * .86)} {pt(cx + lean, y + h)}C{pt(cx + w * .2 + lean, y + h * .86)} {pt(cx + w * .62 + lean * .3, y + h * .5)} {pt(cx + w / 2, y)}Z", s)
        add(f"M{pt(cx, y)}Q{pt(cx + lean * .4, y + h * .6)} {pt(cx + lean, y + h)}", .6, False)
    for dx, l in ((-46, -8), (46, 8), (0, 0)): petal(c + dx, 20, 84, 168 - abs(dx) * .35, l)
    for dx, l in ((-84, -22), (84, 22), (-34, -6), (34, 6)): petal(c + dx, 12, 78, 122 - abs(dx) * .2, l)
    for dx, l in ((-122, -42), (122, 42), (-66, -18), (66, 18), (0, 0)): petal(c + dx, 6, 74, 74 - abs(dx) * .12, l)
    slab(c, 0, 320, 7)
    ground()


def mumbai():
    # Bandra-Worli Sea Link behind the Gateway
    cable_bridge(20, 985, 62, [(745, 190), (905, 80)], 250, 11)
    for x in range(560, 985, 46): line(x, 0, x, 62, 1)
    # Gateway of India
    c = 300
    box(c, 0, 400, 150); slab(c, 150, 412, 8); merlons(c - 200, c + 200, 158, 34, 7)
    box(c, 0, 176, 214); slab(c, 196, 186, 7); slab(c, 214, 190, 8); merlons(c - 92, c + 92, 222, 16, 8)
    for x in (c - 90, c + 90, c - 58, c + 58):
        box(x, 0, 16, 236, 1.4)
        for y in (50, 100, 150, 200): slab(x, y, 20, 4)
        chhatri(x, 236, 20, 52, 2)
    arch(c, 0, 82, 172, 1.8); arch(c, 0, 66, 158, .8)
    dome(c, 222, 84, 34, .04, 3, 1.3)
    for x in (c - 144, c + 144):
        arch(x, 0, 52, 112, 1.5); arch(x, 0, 40, 100, .7)
        for k in (-38, 38): arch(x + k, 22, 16, 60, .8); arch(x + k, 100, 14, 32, .7)
        for k in (-52, 52): line(x + k, 0, x + k, 150, .8)
    slab(c, -2, 440, 6)
    water(20, 985, 0, 3)


def bengaluru():
    # Vidhana Soudha
    c = 500
    box(c, 0, 860, 30); slab(c, 30, 872, 6)
    for x0, x1 in ((82, 380), (620, 918)):
        m, w = (x0 + x1) / 2, x1 - x0
        box(m, 36, w, 140)
        for y in (36, 82, 128): arcade(x0 + 6, x1 - 6, y + 2, 36, 15, .6, .8, False); slab(m, y + 42, w + 6, 4)
        slab(m, 176, w + 14, 8); merlons(x0, x1, 184, 30, 6)
    for x in (112, 888):
        box(x, 36, 78, 168); slab(x, 204, 92, 8)
        for y in (44, 90, 136): arcade(x - 32, x + 32, y, 36, 3, .66, .9, False)
        box(x, 212, 48, 20, 1.2); dome(x, 232, 50, 40, .08, 3)
    box(c, 36, 260, 176); slab(c, 206, 284, 10)
    for i in range(12):
        x = c - 118 + 236 * i / 11
        poly([(x - 5, 46), (x + 5, 46), (x + 4, 198), (x - 4, 198)], 1)
        slab(x, 196, 15, 6); slab(x, 42, 14, 5)
    slab(c, 216, 230, 7); merlons(c - 112, c + 112, 223, 20, 7)
    box(c, 230, 130, 44); arcade(c - 60, c + 60, 233, 34, 7, .62, .8, False); slab(c, 274, 146, 7)
    for x in (c - 100, c + 100): chhatri(x, 223, 34, 62, 3)
    dome(c, 281, 116, 92, .07, 5, 1.8)
    for i in range(6): slab(c, i * 6, 300 - i * 6, 6)
    ground(40, 960)


def chennai():
    # Chennai Central railway station
    x0, x1 = 430, 960
    box(695, 0, 530, 118); slab(695, 56, 538, 5); slab(695, 118, 544, 7)
    arcade(x0 + 6, x1 - 6, 0, 48, 20, .68, .9, False); arcade(x0 + 6, x1 - 6, 64, 42, 20, .6, .9, False)
    merlons(x0, x1, 125, 44, 6)
    for x in (450, 560, 940):
        box(x, 0, 42, 150); arch(x, 8, 20, 40, 1, False); arch(x, 66, 20, 46, 1, False); slab(x, 150, 50, 6)
        poly([(x - 24, 156), (x + 24, 156), (x, 206)], 1.4); line(x, 206, x, 220)
    t = 760
    box(t, 0, 74, 262)
    for y in (56, 118, 178, 238): slab(t, y, 84, 6)
    for y in (6, 66, 128): arch(t, y, 32, 46, 1, False)
    r = 21
    for rr, s in ((r, 1.5), (r - 5, .7)): add(f"M{pt(t - rr, 211)}a{rr} {rr} 0 1 1 {2 * rr} 0a{rr} {rr} 0 1 1 {-2 * rr} 0Z", s)
    line(t, 211, t, 225, 1.2); line(t, 211, t + 9, 206, 1.2)
    for x in (t - 38, t + 38): box(x, 244, 12, 44, 1.2); poly([(x - 8, 288), (x + 8, 288), (x, 308)], 1.1)
    box(t, 262, 50, 26, 1.2); poly([(t - 32, 288), (t + 32, 288), (t, 352)]); line(t, 352, t, 372)
    # Kapaleeshwarar Temple
    gopuram(220, 0, 270, 440, 7)
    palm(395, 120, -8)
    ground()


def hyderabad():
    # Durgam Cheruvu cable bridge, then Charminar
    cable_bridge(620, 985, 50, [(735, 105), (905, 70)], 190, 9, False); water(620, 985, 6, 3)
    c = 370
    for x in (c - 62, c + 62): tower(x, 0, 24, 300, 4, .85)
    box(c, 0, 250, 176)
    arch(c, 0, 128, 148, 1.9); arch(c, 0, 108, 132, .8)
    for x in (c - 92, c + 92):
        for y in (12, 66, 118): arch(x, y, 26, 42, .9)
    slab(c, 176, 262, 7); box(c, 183, 246, 34); arcade(c - 120, c + 120, 185, 28, 15, .68, .8)
    slab(c, 217, 256, 6); box(c, 223, 240, 22, 1.2); arcade(c - 117, c + 117, 224, 18, 25, .6, .6); slab(c, 245, 250, 5); merlons(c - 122, c + 122, 250, 28, 9)
    for x in (c - 137, c + 137):
        tower(x, 0, 34, 338, 4, .82)
    ground(120, 985)
    for x0, n in ((60, 5), (540, 3)):
        box(x0 + n * 15, 0, n * 30, 62, 1.2); arcade(x0 + 3, x0 + n * 30 - 3, 0, 42, n, .7, .9); slab(x0 + n * 15, 62, n * 30 + 8, 5)


def kolkata():
    # Howrah Bridge
    deck, t0, t1, top = 66, 190, 560, 262
    chord = lambda x: deck + 16 + ((top - deck - 16) * (1 - (t0 - x) / 170) ** 1.5 if x < t0 else
                                   (top - deck - 16) * (((x - t1) / -1 + 170) / 170) ** 1.5 if x > t1 else
                                   62 + (top - deck - 78) * (abs(x - 375) / 185) ** 1.7)
    poly([(20, deck), (730, deck), (730, deck + 9), (20, deck + 9)], 1.4)
    xs = [20 + 24.28 * i for i in range(8)] + [t0 + 23.125 * i for i in range(1, 17)] + [t1 + 24.28 * i for i in range(1, 8)]
    poly([(x, chord(x)) for x in xs], 1.8, False)
    low = lambda x: deck + 9 + (0 if x < t0 or x > t1 else 0)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        line(a, low(a), a, chord(a), .9)
        line(a, low(a) if i % 2 else chord(a), b, chord(b) if i % 2 else low(b), .8)
    for t in (t0, t1):
        for k in (-7, 7): line(t + k, 0, t + k, top + 6, 1.7)
        for y in range(0, 250, 25): line(t - 7, y, t + 7, y + 25, .7); line(t + 7, y, t - 7, y + 25, .7)
        box(t, -4, 44, 20, 1.3)
    water(20, 740, 0, 3)
    # Victoria Memorial
    c = 850
    box(c, 0, 250, 74); slab(c, 74, 260, 6); arcade(c - 122, c - 44, 6, 56, 4, .62, .9, False); arcade(c + 44, c + 122, 6, 56, 4, .62, .9, False)
    for x in (c - 112, c + 112): box(x, 0, 34, 94); arch(x, 8, 16, 52, .9, False); slab(x, 94, 42, 5); box(x, 99, 22, 14, 1.1); dome(x, 113, 24, 22, 0, 1, 1.2)
    box(c, 0, 92, 108); slab(c, 108, 102, 7); arch(c, 0, 46, 88, 1.6, False); arch(c, 0, 34, 76, .7, False)
    for x in (c - 40, c + 40): box(x, 115, 14, 22, 1); dome(x, 137, 16, 15, 0, 0, 1.1)
    box(c, 115, 70, 36); arcade(c - 33, c + 33, 118, 28, 7, .55, .8, False); slab(c, 151, 78, 6)
    dome(c, 157, 72, 62, 0, 5, 1.8, 0); box(c, 218, 13, 14, 1.1); dome(c, 232, 14, 11, 0, 0, 1, 0); line(c, 243, c, 262, 1.5); line(c, 256, c + 11, 262, 1.2)
    ground(715, 985)


def pune():
    # Shaniwar Wada, Delhi Gate
    c = 500
    for x0, x1 in ((40, 330), (670, 960)):
        m, w = (x0 + x1) / 2, x1 - x0
        box(m, 0, w, 128)
        for r in range(1, 9): line(x0, r * 14, x1, r * 14, .5)
        merlons(x0, x1, 128, 15, 17)
    for x, w in ((70, 92), (930, 92), (352, 116), (648, 116)):
        top = 168 if w == 92 else 196
        poly([(x - w * .55, 0), (x + w * .55, 0), (x + w * .48, top), (x - w * .48, top)])
        for r in range(1, top // 16): line(x - w * .53, r * 16, x + w * .53, r * 16, .5)
        slab(x, top, w * 1.08, 7); merlons(x - w * .52, x + w * .52, top + 7, 6, 18)
        for k in (-.25, .25): arch(x + w * k, top - 42, 12, 24, .9)
    box(c, 0, 190, 206); slab(c, 206, 200, 7)
    arch(c, 0, 118, 172, 1.9); arch(c, 0, 96, 152, 1.1)
    line(c, 0, c, 150, 1.3)
    for i in range(6):
        for j in (-36, -20, -7, 7, 20, 36):
            poly([(c + j - 2.4, 18 + i * 19), (c + j + 2.4, 18 + i * 19), (c + j, 25 + i * 19)], .8)
    for x in (c - 76, c + 76): box(x, 40, 22, 60, .8); box(x, 116, 22, 50, .8)
    box(c, 213, 212, 66); slab(c, 213, 220, 5); arcade(c - 100, c + 100, 220, 50, 7, .74, 1.1)
    poly([(c - 124, 279), (c + 124, 279), (c + 100, 306), (c - 100, 306)])
    for i in range(1, 20): line(c - 124 + 248 * i / 20, 279, c - 100 + 200 * i / 20, 306, .6)
    line(c, 306, c, 372, 1.5); poly([(c, 370), (c + 44, 356), (c + 22, 350), (c + 40, 338), (c, 340)], 1.2)
    ground()


def ahmedabad():
    # The Sidi Saiyyed stone screen
    cx, r, y0 = 300, 200, 96
    def screen(rr, s):
        kk = rr * .552
        add(f"M{pt(cx - rr, y0)}L{pt(cx - rr, y0 + 60)}C{pt(cx - rr, y0 + 60 + kk)} {pt(cx - kk, y0 + 60 + rr)} {pt(cx, y0 + 60 + rr)}C{pt(cx + kk, y0 + 60 + rr)} {pt(cx + rr, y0 + 60 + kk)} {pt(cx + rr, y0 + 60)}L{pt(cx + rr, y0)}Z", s)
    box(cx, 0, 460, 400); screen(r + 14, 1.2); screen(r, 1.9); slab(cx, 400, 476, 9); merlons(cx - 230, cx + 230, 409, 24, 14)
    slab(cx, 78, 440, 9); arcade(cx - 220, cx + 220, 0, 62, 11, .6, .8)
    inside = lambda x, y: abs(x - cx) < r - 9 and y > y0 + 6 and (y < y0 + 60 or math.hypot(x - cx, y - y0 - 60) < r - 9)
    # A date palm in the middle, with a flowering tree curling out on each side
    def leaf(x, y, a, n=11):
        tip = (x + n * math.cos(a), y + n * math.sin(a))
        if inside(*tip) and inside(x, y):
            m = lambda t: (x + n * .6 * math.cos(a + t), y + n * .6 * math.sin(a + t))
            add(f"M{pt(x, y)}Q{pt(*m(.6))} {pt(*tip)}Q{pt(*m(-.6))} {pt(x, y)}Z", .8)

    def branch(x, y, a, length, turn, depth, side):
        steps, step = 14, length / 14
        pts = [(x, y)]
        for i in range(steps):
            x += math.cos(a) * step; y += math.sin(a) * step
            a += turn / steps * (.5 + i / steps)
            if not inside(x, y): break
            pts.append((x, y))
            if i % 2: leaf(x, y, a + .9, 10); leaf(x, y, a - .9, 10)
            if depth and i in (4, 9): branch(x, y, a + (.8 if i == 4 else -.8), length * .52, (1.9 if i == 4 else -1.9), depth - 1, side)
        if len(pts) > 2: poly(pts, 1.5 if depth else 1, False)
    for side in (-1, 1):
        add(f"M{pt(cx + side * 14, y0)}C{pt(cx + side * 26, y0 + 40)} {pt(cx + side * 34, y0 + 70)} {pt(cx + side * 30, y0 + 130)}", 2, False)
        for y, a, n, t in ((22, .25, 150, .9), (62, .55, 150, .8), (100, .85, 135, .8), (130, 1.2, 110, .9)):
            branch(cx + side * (20 + y * .11), y0 + y, a if side > 0 else math.pi - a, n, t * side, 1, side)
    poly([(cx - 5, y0), (cx + 5, y0), (cx + 2.5, y0 + 172), (cx - 2.5, y0 + 172)], 1.5)
    for i in range(16): line(cx - 4, y0 + 8 + i * 10, cx + 4, y0 + 12 + i * 10, .7)
    for a in (-.35, 0, .4, .8, 1.2, math.pi / 2, math.pi - 1.2, math.pi - .8, math.pi - .4, math.pi, math.pi + .35):
        ex, ey = cx + 48 * math.cos(a), y0 + 172 + 52 * math.sin(a)
        add(f"M{pt(cx, y0 + 172)}Q{pt(cx + 30 * math.cos(a), y0 + 184 + 46 * math.sin(a))} {pt(ex, ey)}", 1.3, False)
    # Teen Darwaza
    c = 775
    box(c, 0, 330, 168); slab(c, 168, 342, 7); slab(c, 140, 334, 5); merlons(c - 165, c + 165, 175, 24, 13)
    for x, w, h in ((c - 104, 62, 104), (c, 78, 122), (c + 104, 62, 104)): arch(x, 0, w, h, 1.8); arch(x, 0, w - 14, h - 11, .7); arch(x, 146, 18, 18, .7)
    for x in (c - 160, c - 54, c + 54, c + 160):
        poly([(x - 14, 0), (x + 14, 0), (x + 10, 150), (x - 10, 150)], 1.4)
        for y in (28, 58, 88, 118): slab(x, y, 26, 5)
        arch(x, 34, 9, 20, .7); arch(x, 94, 9, 20, .7)
    ground()


def surat():
    # Cable bridge over the Tapi, then Surat Castle
    cable_bridge(400, 985, 78, [(610, 150), (850, 120)], 250, 11)
    for x in range(440, 985, 60): line(x, 0, x, 78, 1)
    water(410, 985, 0, 3)
    for x, w, h in ((90, 116, 196), (390, 116, 196)):
        poly([(x - w * .56, 0), (x + w * .56, 0), (x + w * .48, h), (x - w * .48, h)])
        for r in range(1, 12): line(x - w * .54, r * 16, x + w * .54, r * 16, .5)
        slab(x, h, w * 1.1, 8); merlons(x - w * .53, x + w * .53, h + 8, 8, 15)
        for k in (-.28, 0, .28): arch(x + w * k, h - 46, 13, 26, .9); arch(x + w * k, 70, 11, 22, .8)
    box(240, 0, 200, 146)
    for r in range(1, 9): line(140, r * 16, 340, r * 16, .5)
    slab(240, 146, 206, 7); merlons(140, 340, 153, 14, 15)
    box(240, 0, 88, 182); slab(240, 182, 98, 7); merlons(194, 286, 189, 7, 14); arch(240, 0, 52, 100, 1.8); arch(240, 0, 40, 88, .7)
    for x in (222, 258): arch(x, 122, 15, 34, .9)
    line(240, 189, 240, 268, 1.4); poly([(240, 266), (278, 256), (240, 244)], 1.1)
    ground(20, 460)


def jaipur():
    # Hawa Mahal
    c = 500
    def bay(cx, y, w, h, crown=True):
        """A bay window with small screens and a curved roof."""
        box(cx, y, w, h * .62, 1.2); slab(cx, y - 1, w * 1.12, 4)
        for i in range(3):
            x = cx + w * (i - 1) * .31
            arch(x, y + h * .1, w * .24, h * .45, .8)
            line(x, y + h * .1, x, y + h * .5, .5); line(x - w * .12, y + h * .28, x + w * .12, y + h * .28, .5)
        slab(cx, y + h * .62, w * 1.14, 3.5)
        if crown: dome(cx, y + h * .62 + 3.5, w * .94, h * .27, 0, 1, 1.1, .3)
    rows = [(840, 0, 62), (840, 62, 74), (730, 136, 74), (500, 210, 70), (270, 280, 64)]
    for i, (w, y, h) in enumerate(rows):
        box(c, y, w, h)
        if i == 0:
            arcade(c - w / 2 + 8, c - 60, 0, 48, 9, .6, .9); arcade(c + 60, c + w / 2 - 8, 0, 48, 9, .6, .9)
            arch(c, 0, 64, 54, 1.6); arch(c, 0, 50, 46, .8)
        else:
            n = {1: 13, 2: 11, 3: 7, 4: 3}[i]
            step = w / n
            for j in range(n): bay(c + (j - (n - 1) / 2) * step, y + 7, step * (.76 if (j + n // 2) % 2 else .6), h - 9)
        slab(c, y + h - 3, w + 10, 5)
        if 0 < i < 4:
            nxt = rows[i + 1][0]
            for side in (-1, 1):
                m = (w - nxt) / 4 + nxt / 2
                for k in ((0,) if i < 2 else (-.24, .24)): chhatri(c + side * (m + k * (w - nxt) / 2), y + h + 2, 24, 44, 2)
    for x, s in ((c - 90, 44), (c, 62), (c + 90, 44)): dome(x, 346, s, s * .66, .05, 3)
    ground(50, 950)


def lucknow():
    # Rumi Darwaza
    c = 500
    for side in (-1, 1):
        x = c + side * 300
        box(x, 0, 240, 112); slab(x, 112, 250, 7); merlons(x - 120, x + 120, 119, 18, 11); arcade(x - 114, x + 114, 4, 82, 5, .66, 1.1)
        for i in range(5): arch(x - 91 + 45.6 * i, 20, 18, 48, .7)
        tower(c + side * 196, 0, 40, 232, 4, .78)
        chhatri(c + side * 404, 119, 40, 78, 3)
    box(c, 0, 330, 190)
    r = 165
    add(f"M{pt(c - r, 170)}C{pt(c - r, 290)} {pt(c - 80, 330)} {pt(c, 352)}C{pt(c + 80, 330)} {pt(c + r, 290)} {pt(c + r, 170)}Z", 1.9)
    n = 23
    for i in range(n):
        a = math.pi * (i + .5) / n
        ex, ey = c + math.cos(a) * r * .97, 182 + math.sin(a) * 158 + (12 if abs(math.cos(a)) < .25 else 0)
        ox, oy = ex + math.cos(a) * 22, ey + math.sin(a) * 24
        line(ex, ey, ox, oy, 1.1); add(f"M{pt(ox - 3.4, oy)}a3.4 3.4 0 1 1 6.8 0a3.4 3.4 0 1 1 -6.8 0Z", 1)
        line(c + math.cos(a) * 122, 170 + math.sin(a) * 122, ex, ey, .7)
    for rr, s in ((138, 1), (122, 1.3), (106, .8)):
        add(f"M{pt(c - rr, 0)}L{pt(c - rr, 150)}C{pt(c - rr, 150 + rr * .8)} {pt(c - rr * .5, 150 + rr * 1.12)} {pt(c, 150 + rr * 1.28)}C{pt(c + rr * .5, 150 + rr * 1.12)} {pt(c + rr, 150 + rr * .8)} {pt(c + rr, 150)}L{pt(c + rr, 0)}Z", s)
    slab(c, 104, 212, 6); arcade(c - 104, c + 104, 112, 58, 5, .7, 1); arch(c, 0, 66, 90, 1.7); arch(c, 0, 52, 78, .7)
    for x in (c - 72, c + 72): arch(x, 0, 38, 70, 1.2)
    for i in range(9):
        a = math.pi * (i + 1) / 10
        line(c + math.cos(a) * 22, 186 + math.sin(a) * 20, c + math.cos(a) * 98, 172 + math.sin(a) * 104, .7)
    chhatri(c, 350, 44, 84, 3)
    ground(60, 940)


def indore():
    # Rajwada
    c = 500
    for x0, x1 in ((60, 380), (620, 940)):
        m, w = (x0 + x1) / 2, x1 - x0
        box(m, 0, w, 156)
        for y in (0, 52, 104): arcade(x0 + 4, x1 - 4, y + 2, 42, 9, .7, 1); slab(m, y + 47, w + 6, 5)
        merlons(x0, x1, 156, 20, 10)
    for x in (78, 922):
        poly([(x - 34, 0), (x + 34, 0), (x + 29, 178), (x - 29, 178)])
        for y in (44, 90, 136): arch(x, y, 20, 32, 1); slab(x, y - 6, 62, 4)
        chhatri(x, 178, 54, 88, 3)
    y, w = 0, 250
    for i in range(7):
        h = 62 if i == 0 else 50 - i * 1.5
        box(c, y, w, h)
        if i == 0: arch(c, 0, 76, 58, 1.8); arch(c, 0, 62, 50, .8)
        else:
            n = 5
            arcade(c - w * .34, c + w * .34, y + 5, h - 13, n, .72, 1)
            for j in range(n + 1): line(c - w * .34 + w * .68 * j / n, y + 4, c - w * .34 + w * .68 * j / n, y + h - 5, .7)
        for side in (-1, 1):
            x = c + side * w * .43
            box(x, y, w * .13, h, 1.2); arch(x, y + 9, w * .075, h - 20, .8)
        slab(c, y + h - 4, w + 16, 6)
        y += h; w -= 7
    for x in (c - w * .42, c + w * .42): chhatri(x, y + 2, 36, 62, 2)
    poly([(c - 60, y + 2), (c + 60, y + 2), (c + 40, y + 34), (c - 40, y + 34)]); finial(c, y + 34, 24)
    for i in range(1, 9): line(c - 60 + 120 * i / 9, y + 2, c - 40 + 80 * i / 9, y + 34, .6)
    ground()


def nagpur():
    # Deekshabhoomi
    c = 500
    dome(c, 92, 560, 262, 0, 0, 2, 0)
    for k in (.86, .7, .5, .26): add(f"M{pt(c - 280 * k, 92)}C{pt(c - 280 * k, 238)} {pt(c - 157 * k, 354)} {pt(c, 354)}C{pt(c + 157 * k, 354)} {pt(c + 280 * k, 238)} {pt(c + 280 * k, 92)}", .6, False)
    for y, w in ((140, 554), (196, 520), (252, 452)): add(f"M{pt(c - w / 2, y)}Q{pt(c, y - 20)} {pt(c + w / 2, y)}", .7, False)
    box(c, 350, 74, 30); slab(c, 380, 86, 6)
    for i in range(6): line(c - 30 + 12 * i, 352, c - 30 + 12 * i, 378, .7)
    for i in range(3): slab(c, 392 + i * 17, 62 - i * 17, 5); line(c, 386 + i * 17, c, 400 + i * 17, 1.4)
    finial(c, 430, 26)
    slab(c, 84, 610, 9); box(c, 0, 600, 84)
    for i in range(25): x = c - 288 + 24 * i; line(x, 0, x, 84, .9)
    for i in range(24): arch(c - 276 + 24 * i, 6, 15, 58, .7, False)
    def torana(x, w, h):
        for k in (-.5, .5): box(x + w * k, 0, 14, h, 1.5); slab(x + w * k, h * .62, 20, 5)
        for j in range(3):
            y = h - 6 + j * 21
            add(f"M{pt(x - w * .72, y)}Q{pt(x, y + 13)} {pt(x + w * .72, y)}l0 -9Q{pt(x, y + 22)} {pt(x - w * .72, y + 9)}Z", 1.3)
            if j < 2:
                for m in range(5): line(x - w * .4 + w * .2 * m, y + 12, x - w * .4 + w * .2 * m, y + 26, .8)
        for k in (-.5, 0, .5): finial(x + w * k, h + 51, 18)
    box(c, 0, 124, 96); torana(c, 96, 104); arch(c, 0, 56, 76, 1.4, False)
    for x in (96, 904): torana(x, 100, 118)
    for x0, x1 in ((160, 196), (804, 840), (20, 40), (960, 980)):
        for y in (14, 28, 42): line(x0, y, x1, y, 1.2)
    ground(20, 980)


def coimbatore():
    # The Western Ghats behind Marudamalai temple
    hill([(20, 0), (130, 150), (230, 110), (360, 260), (500, 170), (640, 300), (780, 180), (880, 230), (985, 0)], .9)
    hill([(20, 0), (180, 60), (400, 120), (640, 128), (840, 70), (985, 0)], 1.2)
    for i in range(16): slab(262 + i * 9, 6 + i * 5.4, 60 - i * 1.4, 4)
    base = 104
    box(735, base - 20, 200, 86); slab(735, base + 66, 210, 6); arcade(640, 830, base - 16, 66, 8, .62, .9, False)
    for x in (680, 790):
        box(x, base + 72, 58, 24, 1.2)
        for i in range(3): slab(x, base + 96 + i * 13, 54 - i * 11, 11)
        dome(x, base + 135, 26, 22, .06, 1, 1.2)
    parts.append(f'<g transform="translate(0 {-(base - 14)})">'); gopuram(480, 0, 196, 318, 5); parts.append("</g>")
    for x, h in ((90, 100), (130, 128), (900, 118), (942, 92)): palm(x, h, 8 if x < 500 else -8)
    ground(20, 985)


def visakhapatnam():
    # Dolphin's Nose hill with its lighthouse, then the Kursura submarine
    hill([(560, 0), (640, 96), (760, 178), (880, 190), (960, 128), (990, 0)], 1.6)
    for k in (.35, .55, .75): hill([(600 + 60 * k, 0), (690, 90 * k + 10), (800, 170 * k), (900, 160 * k), (975, 0)], .6)
    x, b = 850, 188
    poly([(x - 15, b), (x + 15, b), (x + 10, b + 112), (x - 10, b + 112)], 1.6)
    for k in (28, 56, 84): slab(x, b + k, 28 - k * .09, 8)
    slab(x, b + 112, 34, 6); box(x, b + 118, 18, 20, 1.3); dome(x, b + 138, 22, 14, 0, 0, 1.3)
    for a in (-10, 0, 10):
        for s in (-1, 1): line(x + s * 16, b + 128 + a * .15, x + s * 92, b + 128 + a * 2.2, .7)
    y = 70
    add(f"M{pt(40, y + 34)}C{pt(60, y + 74)} {pt(120, y + 82)} {pt(190, y + 82)}L{pt(520, y + 82)}C{pt(610, y + 80)} {pt(680, y + 62)} {pt(716, y + 42)}C{pt(680, y + 16)} {pt(600, y + 2)} {pt(520, y)}L{pt(180, y)}C{pt(110, y)} {pt(54, y + 8)} {pt(40, y + 34)}Z", 2)
    add(f"M{pt(52, y + 52)}Q{pt(300, y + 60)} {pt(690, y + 50)}", .8, False); add(f"M{pt(54, y + 20)}Q{pt(300, y + 12)} {pt(660, y + 22)}", .7, False)
    add(f"M{pt(110, y + 80)}L{pt(116, y + 90)}L{pt(600, y + 90)}L{pt(628, y + 72)}", 1.1, False)
    for i in range(22): line(130 + 21 * i, y + 90, 130 + 21 * i, y + 104, .6)
    line(130, y + 104, 571, y + 104, .7)
    add(f"M{pt(296, y + 90)}L{pt(304, y + 152)}Q{pt(306, y + 164)} {pt(322, y + 164)}L{pt(418, y + 164)}Q{pt(438, y + 162)} {pt(446, y + 90)}Z", 1.8)
    for i in range(5): box(332 + 20 * i, y + 142, 10, 9, .9)
    for xx, h in ((336, 62), (352, 84), (376, 50), (394, 70)): line(xx, y + 164, xx, y + 164 + h, 1.7)
    for i in range(17): box(150 + 20 * i, y + 66, 11, 5, .6)
    poly([(690, y + 48), (735, y + 82), (742, y + 82), (722, y + 40), (742, y + 2), (733, y + 2), (690, y + 36)], 1.4)
    for xx in (150, 270, 390, 510, 620): poly([(xx - 22, 0), (xx + 22, 0), (xx + 15, y + 6), (xx - 15, y + 6)], 1.3)
    ground(20, 985)


def bhubaneswar():
    # Lingaraj temple
    def deul(cx, w, h, ribs=9, s=1.8):
        wall = h * .27
        box(cx, 0, w, wall, s)
        for i in range(1, ribs + 1): line(cx - w / 2 + w * i / (ribs + 1), 0, cx - w / 2 + w * i / (ribs + 1), wall, .6)
        for k in (.1, .5, .94): slab(cx, wall * k, w * 1.05, wall * .06)
        t = wall; b = h * .55
        edge = lambda k: f"C{pt(cx + k * w * .53, t + b * .5)} {pt(cx + k * w * .47, t + b * .86)} {pt(cx + k * w * .25, t + b)}"
        add(f"M{pt(cx - w * .5, t)}{edge(-1)}L{pt(cx + w * .25, t + b)}C{pt(cx + w * .47, t + b * .86)} {pt(cx + w * .53, t + b * .5)} {pt(cx + w * .5, t)}Z", s)
        for i in range(1, ribs + 1):
            k = 2 * i / (ribs + 1) - 1
            add(f"M{pt(cx + k * w * .5, t)}{edge(k)}", .7 if i != (ribs + 1) // 2 else 1.1, False)
        rows = int(b / 9)
        for i in range(1, rows):
            f = i / rows; half = w * (.5 + .03 * math.sin(f * math.pi) - .235 * f ** 4.2)
            line(cx - half, t + b * f, cx + half, t + b * f, .45)
        y = t + b
        box(cx, y, w * .34, h * .025, 1.2)
        rr = w * .33
        add(f"M{pt(cx - rr * .8, y + h * .025)}C{pt(cx - rr * 1.25, y + h * .035)} {pt(cx - rr * 1.25, y + h * .075)} {pt(cx - rr * .8, y + h * .085)}L{pt(cx + rr * .8, y + h * .085)}C{pt(cx + rr * 1.25, y + h * .075)} {pt(cx + rr * 1.25, y + h * .035)} {pt(cx + rr * .8, y + h * .025)}Z", 1.5)
        for i in range(-3, 4): line(cx + i * rr * .27, y + h * .028, cx + i * rr * .27, y + h * .082, .7)
        dome(cx, y + h * .085, w * .34, h * .03, 0, 0, 1.2, 0); finial(cx, y + h * .115, h * .06)
    def hall(cx, w, wall, roof, n=9):
        box(cx, 0, w, wall); arch(cx, 0, w * .2, wall * .72, 1.3, False)
        for k in (-.4, -.3, -.2, .2, .3, .4): line(cx + w * k, 0, cx + w * k, wall, .7)
        slab(cx, wall * .86, w * 1.05, wall * .08)
        for i in range(n):
            f = i / n; ww = w * 1.06 * (1 - .74 * f)
            poly([(cx - ww / 2, wall + roof * f), (cx + ww / 2, wall + roof * f), (cx + ww / 2 - 5, wall + roof * (f + .72 / n)), (cx - ww / 2 + 5, wall + roof * (f + .72 / n))], 1.1)
        dome(cx, wall + roof, w * .24, roof * .16, 0, 2, 1.3)
    for x, w, h in ((150, 58, 170), (232, 46, 130), (838, 58, 170), (912, 44, 128)): deul(x, w, h, 5, 1.3)
    deul(420, 176, 480, 11)
    hall(588, 180, 92, 122); hall(738, 140, 72, 70, 6)
    box(500, 0, 930, 26, 1.4); merlons(35, 965, 26, 62, 8)
    ground(20, 980)


def kochi():
    # Chinese fishing nets at Fort Kochi
    def net(x, s, flip=1):
        X = lambda v: x + flip * v * s
        for a, b in ((-60, -44), (30, 14)):
            line(X(a), 0, X(b), 92 * s, 2)
        poly([(X(-86), 40 * s), (X(66), 40 * s), (X(66), 46 * s), (X(-86), 46 * s)], 1.3)
        for v in (-78, -50, -20, 10, 40, 58): line(X(v), 0, X(v), 40 * s, 1.2)
        apex = (X(-20), 330 * s); foot = (X(0), 46 * s)
        line(*foot, *apex, 2.2); line(X(-34), 46 * s, *apex, 2)
        for i in range(1, 9): f = i / 9; line(X(-34 + 14 * f), (46 + 284 * f) * s, X(-20 * f), (46 + 284 * f) * s, .8)
        hub = (X(196), 262 * s)
        line(*foot, *hub, 2); line(*apex, *hub, 1); line(*apex, X(-150), 92 * s, 1.1)
        for i in range(5): xx, yy = X(-120 - 7 * i), (150 - 22 * i) * s; add(f"M{pt(xx - 5, yy)}a5 6 0 1 1 10 0a5 6 0 1 1 -10 0Z", 1)
        corners = [(X(92), 104 * s), (X(170), 66 * s), (X(318), 104 * s), (X(240), 138 * s)]
        for cx, cy in corners:
            add(f"M{pt(*hub)}Q{pt((hub[0] + cx) / 2 + (cx - hub[0]) * .22, (hub[1] + cy) / 2 + 34 * s)} {pt(cx, cy)}", 1.6, False)
        sag = lambda u, v: tuple((corners[0][i] * (1 - u) + corners[1][i] * u) * (1 - v) + (corners[3][i] * (1 - u) + corners[2][i] * u) * v - (0 if i == 0 else 150 * s * u * (1 - u) * v * (1 - v) * 4 * .5) for i in (0, 1))
        for k in range(11):
            for f in (lambda t: sag(k / 10, t), lambda t: sag(t, k / 10)):
                poly([f(t / 10) for t in range(11)], 1.2 if k in (0, 10) else .5, False)
    net(700, .74, 1); net(215, 1.04, 1)
    for x, h, l in ((560, 190, 14), (600, 150, -12), (60, 236, -14)): palm(x, h, l)
    add(f"M{pt(476, 18)}Q{pt(560, -8)} {pt(660, 22)}L{pt(646, 2)}Q{pt(566, -14)} {pt(490, 0)}Z", 1.6)
    water(20, 985, 4, 3)


def vijayawada():
    # Prakasam Barrage below Indrakeeladri hill and Kanaka Durga temple
    hill([(20, 0), (120, 150), (260, 236), (420, 214), (540, 120), (680, 60), (985, 0)], 1.4)
    for k in (.4, .66): hill([(60, 0), (150, 150 * k), (270, 226 * k), (430, 200 * k), (600, 0)], .6)
    parts.append('<g transform="translate(0 -206)">')
    box(330, 0, 210, 44); slab(330, 44, 220, 6); arcade(228, 432, 0, 36, 9, .62, .8, False)
    parts.append('<g transform="translate(0 0)">'); gopuram(262, 0, 104, 196, 5); parts.append("</g>")
    box(382, 50, 62, 26, 1.2)
    for i in range(3): slab(382, 76 + i * 14, 58 - i * 11, 12)
    dome(382, 118, 30, 26, .06, 2, 1.3); parts.append("</g>")
    y = 74
    for i in range(19):
        x = 58 + 49 * i
        box(x, 0, 13, y, 1.3); poly([(x - 11, 0), (x + 11, 0), (x + 7, 16), (x - 7, 16)], 1.1)
        if i < 18:
            box(x + 24.5, 12, 36, 30, .9)
            for k in (20, 28, 36): line(x + 8, k, x + 41, k, .6)
            arch(x + 24.5, 44, 32, 26, 1, False)
    box(500, y, 940, 11, 1.6); slab(500, y + 11, 940, 3)
    for i in range(48): line(34 + 19.8 * i, y + 14, 34 + 19.8 * i, y + 26, .7)
    line(30, y + 26, 970, y + 26, 1)
    for i in range(10): x = 80 + 93 * i; line(x, y + 14, x, y + 62, 1.2); add(f"M{pt(x, y + 62)}q8 -4 14 3", 1.1, False)
    water(30, 970, 0, 3)


def mysuru():
    # Mysore Palace
    c = 500
    box(c, 0, 880, 54); arcade(66, 934, 0, 48, 25, .72, .9); slab(c, 54, 892, 6)
    box(c, 60, 840, 54); arcade(84, 916, 62, 44, 25, .68, .9); slab(c, 114, 852, 6); merlons(80, 920, 120, 60, 6)
    box(c, 120, 560, 48); arcade(226, 774, 122, 40, 17, .68, .9); slab(c, 168, 574, 6); merlons(222, 778, 174, 40, 6)
    for x in (96, 236, 764, 904):
        big = x in (236, 764)
        h = 196 if big else 150
        box(x, 0, 64, h)
        for y in ((6, 62, 124, 158) if big else (6, 62, 116)): arcade(x - 28, x + 28, y, 34 if y > 100 else 44, 3, .66, .8)
        slab(x, h, 78, 6); box(x, h + 6, 50, 14, 1.2); dome(x, h + 20, 56, 52, .09, 3)
        for k in (-32, 32): box(x + k, h + 6, 9, 14, 1); dome(x + k, h + 20, 11, 13, .1, 0, 1)
    for x in (c - 130, c + 130):
        box(x, 120, 52, 96); arcade(x - 23, x + 23, 178, 30, 3, .66, .8); slab(x, 216, 64, 5); dome(x, 221, 48, 44, .09, 3)
    box(c, 0, 168, 182); slab(c, 182, 182, 8); arch(c, 0, 92, 118, 1.8); arch(c, 0, 76, 104, .8)
    for x in (c - 66, c + 66): arch(x, 4, 24, 70, 1)
    arcade(c - 78, c + 78, 128, 44, 7, .7, .9); merlons(c - 84, c + 84, 190, 14, 8)
    box(c, 190, 96, 62); arcade(c - 44, c + 44, 196, 46, 5, .7, .9); slab(c, 252, 110, 6)
    box(c, 258, 72, 52); arcade(c - 33, c + 33, 262, 40, 3, .7, 1); slab(c, 310, 86, 6)
    for x in (c - 38, c + 38): box(x, 316, 9, 18, 1); dome(x, 334, 12, 15, .1, 0, 1)
    box(c, 316, 50, 20, 1.2); dome(c, 336, 60, 66, .1, 5, 1.8, .4)
    ground(40, 960)


def bhopal():
    # Taj-ul-Masajid
    c = 500
    for x in (110, 890):
        box(x, 0, 70, 190)
        for y in (8, 70, 130): arch(x, y, 34, 50, 1.1); arch(x, y, 24, 40, .6)
        slab(x, 190, 82, 6); w = 60
        tower(x, 196, 46, 178, 4, .8)
    for x0, x1 in ((145, 390), (610, 855)):
        m, w = (x0 + x1) / 2, x1 - x0
        box(m, 0, w, 128); arcade(x0 + 6, x1 - 6, 0, 96, 5, .72, 1.3); arcade(x0 + 6, x1 - 6, 0, 84, 5, .54, .6); slab(m, 128, w + 4, 6); merlons(x0, x1, 134, 20, 12)
    for x, s in ((250, 124), (750, 124)):
        box(x, 140, s * .84, 26, 1.3); arcade(x - s * .4, x + s * .4, 142, 21, 9, .6, .7); dome(x, 166, s * .84, s * .8, .09, 5)
    box(c, 146, 176, 46, 1.4); dome(c, 192, 176, 152, .09, 7, 1.9)
    box(c, 0, 220, 196); slab(c, 196, 230, 7); merlons(c - 110, c + 110, 203, 16, 14)
    arch(c, 0, 128, 168, 1.9); arch(c, 0, 110, 152, .9); arch(c, 0, 58, 92, 1.4)
    for i in range(7):
        a = math.pi * (i + 1) / 8; line(c + 30 * math.cos(a), 72 + 26 * math.sin(a), c + 53 * math.cos(a), 92 + 50 * math.sin(a), .6)
    for x in (c - 88, c + 88):
        for y in (10, 74, 138): arch(x, y, 24, 48, .9)
    for x in (c - 112, c + 112): box(x, 0, 15, 214, 1.3); chhatri(x, 214, 22, 50, 2)
    ground(40, 960)


PLACES = {
    "delhi": "Qutub Minar, India Gate and the Lotus Temple", "mumbai": "Gateway of India and the Bandra–Worli Sea Link",
    "bengaluru": "Vidhana Soudha", "chennai": "Kapaleeshwarar Temple and Chennai Central", "hyderabad": "Charminar and the Durgam Cheruvu bridge",
    "kolkata": "Howrah Bridge and the Victoria Memorial", "pune": "Shaniwar Wada", "ahmedabad": "Sidi Saiyyed Mosque's stone screen and Teen Darwaza",
    "surat": "Surat Castle and the Tapi cable bridge", "jaipur": "Hawa Mahal", "lucknow": "Rumi Darwaza", "indore": "Rajwada Palace",
    "nagpur": "Deekshabhoomi", "coimbatore": "Marudamalai Temple", "visakhapatnam": "INS Kursura and Dolphin's Nose lighthouse",
    "bhubaneswar": "Lingaraj Temple", "kochi": "Chinese fishing nets at Fort Kochi", "vijayawada": "Prakasam Barrage and Kanaka Durga Temple",
    "mysuru": "Mysore Palace", "bhopal": "Taj-ul-Masajid"}

if __name__ == "__main__":
    art = {}
    for city, name in PLACES.items():
        parts.clear()
        globals()[city]()
        art[city] = dict(name=name, svg="".join(parts))
    OUT.write_text("const ART = " + json.dumps(art, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"docs/art.js: {len(art)} drawings, {OUT.stat().st_size / 1024:.0f} KB")
