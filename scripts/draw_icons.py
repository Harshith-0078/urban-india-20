"""Draw the site logo and one small icon per city in docs/icons/ (used in the header and the browser tab).

    python scripts/draw_icons.py

x runs from -28 to 28 around the middle and y runs up from the ground. Shapes are bold so they stay clear when tiny.
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "docs/icons"
GOLD, CREAM, NAVY = "#dcb66b", "#f3ead9", "#17305a"
art = []


def at(x, y):
    return f"{32 + x:.1f} {55 - y:.1f}"


def shape(d, fill):
    art.append(f'<path d="{d}" fill="{fill}"/>')


def poly(points, fill=GOLD):
    shape("M" + "L".join(at(*p) for p in points) + "Z", fill)


def box(cx, y, w, h, fill=GOLD):
    poly([(cx - w / 2, y), (cx + w / 2, y), (cx + w / 2, y + h), (cx - w / 2, y + h)], fill)


def taper(cx, y, w0, w1, h, fill=GOLD):
    poly([(cx - w0 / 2, y), (cx + w0 / 2, y), (cx + w1 / 2, y + h), (cx - w1 / 2, y + h)], fill)


def line(points, w=1.6, col=GOLD):
    art.append(f'<path d="M{"L".join(at(*p) for p in points)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def arch(cx, y, w, h, fill=NAVY):
    r, s = w / 2, y + h - w * .6
    shape(f"M{at(cx - r, y)}L{at(cx - r, s)}Q{at(cx - r, y + h - w * .2)} {at(cx, y + h)}Q{at(cx + r, y + h - w * .2)} {at(cx + r, s)}L{at(cx + r, y)}Z", fill)


def dome(cx, y, w, h, fill=GOLD, tip=True):
    r = w / 2
    shape(f"M{at(cx - r * .82, y)}C{at(cx - r * 1.35, y + h * .45)} {at(cx - r * .55, y + h * .8)} {at(cx, y + h)}C{at(cx + r * .55, y + h * .8)} {at(cx + r * 1.35, y + h * .45)} {at(cx + r * .82, y)}Z", fill)
    if tip: line([(cx, y + h - 1), (cx, y + h + max(2, h * .2))], 1.3, fill)


def minaret(cx, w, h, rings=2, fill=GOLD):
    taper(cx, 0, w, w * .8, h, fill)
    for i in range(1, rings + 1): box(cx, h * i / rings - 1.6, w * 1.6, 1.9, fill)
    dome(cx, h, w * 1.1, w * 1.3, fill)


def merlons(x0, x1, y, n, fill=GOLD):
    s = (x1 - x0) / n
    for i in range(n): box(x0 + s * (i + .5), y, s * .55, 2.4, fill)


def gopuram(cx, y, w, h, tiers=4, fill=GOLD):
    box(cx, y, w, h * .22, fill)
    t = h * .6 / tiers
    for i in range(tiers):
        ww = w * (.9 - .5 * i / tiers)
        taper(cx, y + h * .22 + t * i + .9, ww, ww * .88, t - .9, fill)
    cap = y + h * .82 + .9
    shape(f"M{at(cx - w * .2, cap)}Q{at(cx - w * .3, cap + h * .14)} {at(cx, cap + h * .14)}Q{at(cx + w * .3, cap + h * .14)} {at(cx + w * .2, cap)}Z", fill)
    for k in (-.12, 0, .12): line([(cx + w * k, cap + h * .1), (cx + w * k, cap + h * .2)], 1, fill)
    arch(cx, y, w * .24, h * .16)


def deul(cx, w, h, fill=GOLD, lines=3):
    shape(f"M{at(cx - w / 2, 0)}L{at(cx - w / 2, h * .3)}C{at(cx - w * .55, h * .6)} {at(cx - w * .42, h * .78)} {at(cx - w * .24, h * .82)}L{at(cx + w * .24, h * .82)}C{at(cx + w * .42, h * .78)} {at(cx + w * .55, h * .6)} {at(cx + w / 2, h * .3)}L{at(cx + w / 2, 0)}Z", fill)
    for i in range(lines): x = cx + w * .22 * (i - (lines - 1) / 2); line([(x, h * .3), (cx + (x - cx) * .8, h * .74)], 1, NAVY)
    if lines: line([(cx - w / 2, h * .27), (cx + w / 2, h * .27)], 1.1, NAVY)
    art.append(f'<ellipse cx="{32 + cx:.1f}" cy="{55 - h * .88:.1f}" rx="{w * .36:.1f}" ry="{h * .055:.1f}" fill="{fill}"/>')
    line([(cx, h * .9), (cx, h)], 1.4, fill)


def flag(x, y, h=8):
    line([(x, y), (x, y + h)], 1.3); poly([(x, y + h), (x + 7, y + h - 2.2), (x, y + h - 4.4)])


def ground(w=54):
    box(0, -2.4, w, 2.4)


def home():
    """Taj Mahal behind India Gate, with Qutub Minar, a southern temple tower, an Odisha temple and Charminar."""
    dome(-1, 25, 19, 17)
    box(-1, 20, 19, 7)
    y, w = 0, 7
    for h in (15, 10, 8, 6): taper(-24, y, w, w * .84, h - 1.2); box(-24, y + h - 1.2, w * 1.1, 1.2); y += h; w *= .8
    gopuram(-14.5, 0, 12, 34, 4)
    deul(15.5, 9, 35, GOLD, 0)
    minaret(24.4, 4.4, 31, 3)
    box(0, 0, 25, 22, NAVY)
    box(0, 0, 21, 18, CREAM); box(0, 18, 23, 2, CREAM); box(0, 20.8, 14, 2.4, CREAM)
    arch(0, 0, 9, 14)


def delhi():
    box(0, 0, 40, 30); box(0, 30, 44, 3); box(0, 34.4, 32, 4); box(0, 39.6, 18, 3)
    arch(0, 0, 15, 25)
    for x in (-14, 14): arch(x, 0, 5.5, 12); box(x, 18, 6, 6, NAVY)


def mumbai():
    box(0, 0, 52, 19); merlons(-26, 26, 19, 13)
    box(0, 0, 28, 29); dome(0, 28, 16, 9)
    for x in (-13, -7.5, 7.5, 13): box(x, 0, 3.4, 34); dome(x, 34, 4.4, 5)
    arch(0, 0, 10, 23)
    for x in (-20.5, 20.5): arch(x, 0, 7, 14)


def bengaluru():
    box(0, 0, 54, 17); box(0, 0, 25, 24); box(0, 24, 28, 2.4); box(0, 26.4, 15, 6); dome(0, 32.4, 17, 12)
    for x in (-24, 24): box(x, 0, 7, 20); dome(x, 20, 7, 7)
    for i in range(5): box(-9.2 + 4.6 * i, 3.5, 2, 18, NAVY)
    for x in (-18, -14.8, 14.8, 18):
        for y in (3, 10): box(x, y, 1.8, 4.6, NAVY)


def chennai():
    gopuram(0, 0, 38, 46, 5)


def hyderabad():
    box(0, 0, 34, 25); box(0, 26.2, 36, 6); merlons(-17, 17, 32, 9)
    for x in (-7, 7): minaret(x, 3.4, 36, 1)
    arch(0, 0, 17, 21)
    for i in range(7): box(-10.5 + 3.5 * i, 27.6, 1.5, 3.2, NAVY)
    for x in (-19, 19): box(x, 0, 8, 41, NAVY); minaret(x, 5.6, 40, 4)


def kolkata():
    top = [(-28, 13), (-20, 21), (-13, 35), (-6, 24), (0, 21), (6, 24), (13, 35), (20, 21), (28, 13)]
    line(top, 2.4)
    for x, y in top[1:-1]: line([(x, 11), (x, y)], 1.4)
    for (a, b), (c, d) in zip(top, top[1:]): line([(a, 11), (c, d)] if a < -13 or 0 <= a < 13 else [(a, b), (c, 11)], 1.1)
    box(0, 8, 56, 3.4)
    for x in (-13, 13): box(x, 0, 4, 37); box(x, -2, 9, 4)


def pune():
    for x in (-18, 18): taper(x, 0, 20, 17, 26); merlons(x - 8.5, x + 8.5, 26, 4)
    box(0, 0, 22, 30, NAVY); box(0, 0, 18, 28); box(0, 29.2, 22, 6); poly([(-13, 36), (13, 36), (9, 40), (-9, 40)])
    for i in range(4): box(-7.5 + 5 * i, 30.4, 2.6, 3.8, NAVY)
    arch(0, 0, 11, 21); flag(0, 40, 8)


def ahmedabad():
    shape(f"M{at(-25, 2)}L{at(-25, 17)}A25 25 0 0 1 {at(25, 17)}L{at(25, 2)}Z", GOLD); box(0, -2.4, 54, 3.2)
    line([(0, 2), (0, 30)], 2.4, NAVY)
    for y, l, up in ((7, 17, 7), (14, 16, 9), (21, 12, 9)):
        for s in (-1, 1):
            art.append(f'<path d="M{at(0, y)}Q{at(s * l * .7, y)} {at(s * l, y + up)}" fill="none" stroke="{NAVY}" stroke-width="1.8" stroke-linecap="round"/>')
            for k in (.45, .75, 1): art.append(f'<circle cx="{32 + s * l * k:.1f}" cy="{55 - y - up * k ** 2 - 1.5:.1f}" r="1.9" fill="{NAVY}"/>')
    art.append(f'<circle cx="32" cy="{55 - 32}" r="3.4" fill="{NAVY}"/>')


def surat():
    for i in range(1, 6):
        for s in (-1, 1): line([(0, 18 + i * 5), (s * 5 * i, 12)], 1.3)
    poly([(-5, -2), (-1.6, -2), (1.2, 46), (-1.2, 46)]); poly([(5, -2), (1.6, -2), (-1.2, 46), (1.2, 46)])
    box(0, 9, 56, 3.6)
    for y in (-1, 3.4): art.append(f'<path d="M{at(-26, y)}q4.300 -3 8.700 0t8.700 0t8.700 0t8.700 0t8.700 0t8.700 0" fill="none" stroke="{GOLD}" stroke-width="1.300" opacity=".7"/>')


def jaipur():
    for w, y, n in ((52, 0, 6), (44, 11, 5), (32, 21, 3), (20, 30, 2)):
        box(0, y, w, 9.6)
        for i in range(n): arch((i - (n - 1) / 2) * w / n, y + 1.6, 4.4, 6.4)
    for x, s in ((-6.5, 5), (0, 7), (6.5, 5)): dome(x, 39.6, s, s * .9)
    for x, y in ((-24, 9.6), (24, 9.6), (-19, 20.6), (19, 20.6), (-13, 30.6), (13, 30.6)): dome(x, y, 4, 4)


def lucknow():
    for x in (-22, 22): minaret(x, 6, 27, 3)
    box(0, 0, 34, 20)
    shape(f"M{at(-17, 18)}C{at(-17, 34)} {at(-7, 38)} {at(0, 40)}C{at(7, 38)} {at(17, 34)} {at(17, 18)}Z", GOLD)
    for i in range(9):
        a = math.pi * (i + .5) / 9; line([(15 * math.cos(a), 20 + 17 * math.sin(a)), (20 * math.cos(a), 20 + 23 * math.sin(a))], 1.6)
    arch(0, 0, 23, 31); arch(0, 0, 12, 17, GOLD); arch(0, 0, 7, 12)
    line([(0, 40), (0, 46)], 1.6)


def indore():
    box(0, 0, 54, 17); merlons(-27, 27, 17, 13)
    for x in (-23, -18.5, -14, 14, 18.5, 23):
        for y in (2, 9.5): box(x, y, 2.4, 5, NAVY)
    box(0, 0, 23, 40, NAVY)
    for i in range(5):
        y, w = i * 8, 21 - i * .8
        box(0, y, w, 7)
        if i:
            for k in (-1, 0, 1): box(k * 5.2, y + 1.5, 2.6, 4, NAVY)
    arch(0, 0, 7, 6.4)
    for x in (-7.5, 7.5): dome(x, 39.5, 5, 5)
    poly([(-4, 40), (4, 40), (2.6, 44), (-2.6, 44)])


def nagpur():
    shape(f"M{at(-23, 11)}C{at(-23, 27)} {at(-12, 36)} {at(0, 36)}C{at(12, 36)} {at(23, 27)} {at(23, 11)}Z", GOLD)
    box(0, 0, 52, 9.6)
    for i in range(10): box(-22.5 + 5 * i, 1.6, 2.2, 6, NAVY)
    box(0, 35, 9, 4)
    for i, w in enumerate((9, 6, 3)): box(0, 40 + i * 2.4, w, 1.3)
    line([(0, 38), (0, 48)], 1.3); box(0, 0, 13, 14, NAVY); box(0, 0, 10, 12.5); arch(0, 0, 5.4, 9)


def coimbatore():
    shape(f"M{at(-28, -2)}C{at(-18, 4)} {at(-16, 15)} {at(-6, 16)}L{at(8, 16)}C{at(18, 15)} {at(20, 4)} {at(28, -2)}Z", CREAM)
    gopuram(0, 15, 20, 31, 4)
    for i in range(5): line([(-3 - i * 1.8, 12 - i * 3), (3 - i * 1.8, 12 - i * 3)], 1.4, NAVY)


def visakhapatnam():
    shape(f"M{at(-27, 14)}C{at(-25, 22)} {at(-19, 24)} {at(-12, 24)}L{at(12, 24)}C{at(20, 24)} {at(25, 19)} {at(28, 15)}C{at(24, 8)} {at(18, 6)} {at(12, 6)}L{at(-14, 6)}C{at(-22, 6)} {at(-26, 9)} {at(-27, 14)}Z", GOLD)
    taper(-3, 23, 18, 13, 12); poly([(21, 17), (27, 25), (28, 25), (26, 15), (28, 5), (27, 5), (21, 13)])
    for x, h in ((-6, 11), (-2, 8)): line([(x, 34), (x, 34 + h)], 1.7)
    for i in range(6): box(-16 + 5 * i, 14, 2.4, 2.4, NAVY)
    for x in (-15, 0, 14): taper(x, -2, 6, 4, 8)


def bhubaneswar():
    deul(-5, 25, 47)
    box(17, 0, 18, 9)
    for i in range(4): box(17, 10 + i * 3.4, 18 - i * 4, 2.4)
    dome(17, 23, 5, 4); arch(17, 0, 5, 6.5)


def kochi():
    line([(-20, 0), (-13, 45), (-10, 0)], 2.4); line([(-18, 12), (-11, 12)], 1.6); line([(-16.500, 24), (-11.800, 24)], 1.4)
    line([(-15, 3), (9, 36)], 2.4); line([(-13, 45), (9, 36)], 1.4)
    for x, y in ((-8, 15), (26, 15), (12, 8), (6, 21)): line([(9, 36), (x, y)], 1.4)
    poly([(-8, 15), (12, 8), (26, 15), (6, 21)], CREAM)
    for f in (.33, .66):
        line([(-8 + 20 * f, 15 - 7 * f), (6 + 20 * f, 21 - 6 * f)], .9, NAVY); line([(-8 + 14 * f, 15 + 6 * f), (12 + 14 * f, 8 + 7 * f)], .9, NAVY)
    box(-14, -1, 24, 2.6)


def vijayawada():
    shape(f"M{at(-28, 14)}C{at(-18, 18)} {at(-16, 27)} {at(-6, 27)}C{at(6, 27)} {at(10, 18)} {at(28, 14)}Z", CREAM)
    gopuram(-6, 25, 12, 21, 3)
    box(0, 12, 56, 4); box(0, -2, 56, 14)
    for i in range(6): arch(-23 + 9.2 * i, -2, 6.4, 11.5)


def mysuru():
    box(0, 0, 54, 15); merlons(-27, 27, 15, 13)
    for x, h, s in ((-23, 19, 8), (23, 19, 8), (-13, 23, 9), (13, 23, 9)): box(x, 0, s * .8, h); dome(x, h, s, s)
    box(0, 0, 17, 26, NAVY); box(0, 0, 14, 25); box(0, 25, 16, 2); box(0, 27, 9, 6); dome(0, 33, 11, 11); arch(0, 0, 8, 14)
    for x in (-18, 18): arch(x, 0, 3.4, 9)
    for x in (-3.5, 0, 3.5): box(x, 17, 1.8, 5, NAVY)


def bhopal():
    box(0, 0, 44, 15)
    for x in (-13, 13): dome(x, 15, 13, 13)
    dome(0, 22, 18, 17); box(0, 0, 18, 24, NAVY); box(0, 0, 16, 23); arch(0, 0, 10, 18)
    for x in (-13, 13): arch(x, 0, 5, 10)
    for x in (-24, 24): box(x, 0, 8, 38, NAVY); minaret(x, 5.4, 38, 3)


CITIES = "delhi mumbai bengaluru chennai hyderabad kolkata pune ahmedabad surat jaipur lucknow indore nagpur coimbatore visakhapatnam bhubaneswar kochi vijayawada mysuru bhopal".split()

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ["home", *CITIES]:
        art.clear()
        if name not in ("kolkata", "surat", "vijayawada", "visakhapatnam", "kochi", "coimbatore", "ahmedabad"): ground()
        globals()[name]()
        (OUT / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="{NAVY}"/>{"".join(art)}</svg>\n', encoding="utf-8")
    print(f"docs/icons: {len(CITIES) + 1} icons")
