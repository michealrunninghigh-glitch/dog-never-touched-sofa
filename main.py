#!/usr/bin/env python3
"""Golden retriever, exploded cushion, total innocence. Pure-stdlib raster cartoon.
He sits bolt upright before the wreck, eyes fled to the far corner, whistling."""
import math, os, struct, zlib

S = 2
W = H = 1024
img = bytearray(W * S * H * S * 3)
INK = (35, 44, 62)

def C(h):
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def span(y, x0, x1, col):
    y = int(y); x0 = max(0, int(x0)); x1 = min(W*S-1, int(x1))
    if 0 <= y < H*S and x1 >= x0:
        i = (y*W*S + x0)*3
        img[i:i+(x1-x0+1)*3] = bytes(col)*(x1-x0+1)

def rect(x, y, w, h, col, r=0):
    for yy in range(int(y*S), int((y+h)*S)):
        v = yy/S - y; inset = 0
        if r:
            d = min(v, h-v)
            if d < r:
                inset = r - math.sqrt(max(0.0, r*r-(r-d)**2))
        span(yy, (x+inset)*S, (x+w-inset)*S, col)

def orect(x, y, w, h, col, r=24, ow=7):
    rect(x-ow, y-ow, w+2*ow, h+2*ow, INK, r+ow)
    rect(x, y, w, h, col, r)

def ell(cx, cy, rx, ry, col, rot=0.0):
    a, b = math.cos(rot), math.sin(rot)
    exty = math.sqrt((rx*b)**2 + (ry*a)**2)
    for yy in range(int((cy-exty)*S), int((cy+exty)*S)+1):
        dy = yy/S - cy
        A = (a/rx)**2 + (b/ry)**2
        B = 2*dy*a*b*(1/rx**2 - 1/ry**2)
        Cc = (dy*b/rx)**2 + (dy*a/ry)**2 - 1
        disc = B*B - 4*A*Cc
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        span(yy, (cx+(-B-sq)/(2*A))*S, (cx+(-B+sq)/(2*A))*S, col)

def oell(cx, cy, rx, ry, col, rot=0.0, ow=6):
    ell(cx, cy, rx+ow, ry+ow, INK, rot)
    ell(cx, cy, rx, ry, col, rot)

def poly(pts, col):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)*S), int(max(ys)*S)+1):
        y = yy/S; xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]+pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            span(yy, xs[i]*S, xs[i+1]*S, col)

def opoly(pts, col, ow=6):
    cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
    big = []
    for x, y in pts:
        dx, dy = x-cx, y-cy; d = math.hypot(dx, dy) or 1
        big.append((x+dx/d*ow, y+dy/d*ow))
    poly(big, INK); poly(pts, col)

def line(p1, p2, w, col):
    n = max(2, int(math.hypot(p2[0]-p1[0], p2[1]-p1[1])*2))
    for i in range(n+1):
        t = i/n
        ell(p1[0]+(p2[0]-p1[0])*t, p1[1]+(p2[1]-p1[1])*t, w/2, w/2, col)

def arc(cx, cy, rx, ry, a0, a1, w, col):
    n = max(8, int(abs(a1-a0)*40))
    for i in range(n+1):
        t = a0 + (a1-a0)*i/n
        ell(cx+rx*math.cos(t), cy+ry*math.sin(t), w/2, w/2, col)

def fluff(cx, cy, r):
    """Stuffing puff: overlapping lobes, cream with warm shade and ink edge."""
    lobes = [(0, 0, 1.0), (-0.62, 0.18, 0.62), (0.62, 0.15, 0.66),
             (-0.3, -0.42, 0.6), (0.34, -0.4, 0.58), (0.05, 0.42, 0.62)]
    for dx, dy, k in lobes:
        ell(cx+dx*r, cy+dy*r, r*k+5, r*k*0.82+5, INK)
    for dx, dy, k in lobes:
        ell(cx+dx*r, cy+dy*r, r*k, r*k*0.82, C("fff6e3"))
    ell(cx-r*0.18, cy+r*0.28, r*0.55, r*0.3, C("f3e2c2"))
    ell(cx-r*0.25, cy-r*0.3, r*0.34, r*0.2, C("ffffff"))
    arc(cx+r*0.1, cy+r*0.05, r*0.42, r*0.26, 0.4, 2.2, 5, C("e3cda3"))

def pawprint(cx, cy, s, col):
    ell(cx, cy, 16*s, 13*s, col)
    for dx, dy in ((-20, -14), (-7, -20), (7, -20), (20, -14)):
        ell(cx+dx*s, cy+dy*s, 7*s, 9*s, col)

def note(cx, cy, s, col):
    ell(cx, cy, 17*s, 12*s, col, -0.35)
    line((cx+15*s, cy-4*s), (cx+15*s, cy-58*s), 7*s, col)
    poly([(cx+15*s, cy-58*s), (cx+44*s, cy-46*s), (cx+44*s, cy-24*s),
          (cx+15*s, cy-36*s)], col)

def draw():
    global img
    img = bytearray(W*S*H*S*3)
    rect(0, 0, W, 660, C("f7e3bd"))
    for x in (150, 874):
        rect(x, 40, 6, 560, C("eed3a4"))
    rect(0, 640, W, 26, C("e8c88f"))
    rect(0, 666, W, H-666, C("b97a45"))
    for y in (726, 796, 872, 952):
        rect(0, y, W, 6, C("a5683a"))
    ell(512, 896, 470, 118, INK)
    ell(512, 896, 462, 110, C("c8554a"))
    ell(512, 896, 392, 86, C("d96a5c"))
    arc(512, 896, 430, 98, 0.15, 2.99, 5, C("f2d5a0"))
    ell(512, 724, 452, 44, C("9c5f33"))
    orect(86, 292, 852, 330, C("2f6d8f"), 46)
    orect(118, 322, 788, 150, C("35799c"), 36)
    orect(140, 330, 330, 196, C("3d84a8"), 34)
    for bx, by in ((225, 395), (385, 395), (305, 462)):
        ell(bx, by, 13, 13, C("245a76")); ell(bx-4, by-4, 5, 5, C("6fb0cc"))
    arc(305, 428, 150, 82, 0, 6.283, 5, C("2c6b8c"))
    orect(500, 330, 386, 196, C("3d84a8"), 34)
    tear = [(560, 360), (640, 340), (690, 392), (770, 352), (820, 420),
            (862, 400), (850, 478), (780, 500), (730, 452), (660, 508),
            (610, 456), (545, 492), (575, 420), (528, 428)]
    opoly(tear, C("173f57"), 7)
    fluff(668, 430, 58); fluff(762, 452, 44)
    flap = [(560, 470), (650, 500), (628, 584), (566, 556), (540, 512)]
    opoly(flap, C("2f6d8f"), 6)
    for t in range(5):
        line((566+t*16, 492+t*4), (578+t*16, 500+t*4), 5, C("cfe8f5"))
    opoly([(806, 452), (862, 420), (884, 510), (828, 540)], C("2f6d8f"), 6)
    pts = [(716+44*math.sin(i/40*math.pi*6), 452-118*i/40) for i in range(41)]
    for p, q in zip(pts, pts[1:]):
        line(p, q, 9, INK)
    for p, q in zip(pts, pts[1:]):
        line(p, q, 4, C("c9d4dd"))
    orect(140, 528, 330, 96, C("35799c"), 30)
    orect(500, 528, 386, 96, C("35799c"), 30)
    arc(305, 576, 140, 40, 0, 6.283, 5, C("2c6b8c"))
    fluff(652, 576, 36)
    orect(110, 612, 804, 92, C("2a6282"), 30)
    for ax in (62, 850):
        orect(ax, 420, 112, 292, C("2f6d8f"), 44)
        ell(ax+56, 448, 44, 30, C("3d84a8"))
    for fx in (150, 842):
        rect(fx, 700, 34, 44, C("6e4525"), 8)
    fluff(812, 366, 50); fluff(566, 356, 38)
    fluff(640, 292, 36); fluff(872, 300, 34)
    fluff(920, 470, 36); fluff(150, 300, 30); fluff(96, 540, 34)
    fluff(660, 618, 44); fluff(842, 652, 38); fluff(210, 668, 36)
    fluff(806, 812, 42); fluff(690, 868, 34); fluff(196, 842, 40)
    fluff(880, 918, 46); fluff(120, 930, 38)
    pawprint(748, 760, 1.0, C("f7e8c8")); pawprint(672, 806, 1.0, C("f7e8c8"))
    pawprint(742, 852, 0.9, C("a8433a")); pawprint(648, 884, 0.9, C("a8433a"))
    orect(706, 830, 168, 96, C("35799c"), 34)
    arc(790, 878, 66, 34, 0, 6.283, 5, C("2c6b8c"))
    hole = [(752, 850), (796, 840), (824, 866), (798, 898), (758, 892), (736, 870)]
    opoly(hole, C("173f57"), 5)
    fluff(788, 870, 32); fluff(716, 922, 26)
    for t in range(4):
        line((724+t*20, 846), (734+t*20, 854), 5, C("cfe8f5"))
    x = 430
    look = -1
    for i in range(15):
        t = i/14
        ell(x-140-168*t, 872-118*t*t, 40-13*t, (34-13*t)*0.78+6, INK, -0.5*t)
    for i in range(15):
        t = i/14
        ell(x-140-168*t, 872-118*t*t, 34-13*t, (34-13*t)*0.78,
            C("e0a04a"), -0.5*t)
    arc(x-336, 738, 30, 56, 2.2, 4.2, 8, INK)
    arc(x-362, 738, 36, 70, 2.3, 4.1, 8, INK)
    oell(x-142, 838, 96, 80, C("e0a04a"))
    oell(x+142, 838, 96, 80, C("e0a04a"))
    oell(x, 706, 172, 218, C("eda94f"))
    ell(x, 744, 112, 158, C("fff0d2"))
    poly([(x-70, 592), (x-34, 652), (x, 600), (x+36, 654), (x+70, 592),
          (x+44, 552), (x-44, 552)], C("fff0d2"))
    for sgn in (-1, 1):
        rect(x+sgn*88-36, 690, 72, 216, INK, 32)
        rect(x+sgn*88-29, 697, 58, 202, C("eda94f"), 26)
        oell(x+sgn*88, 914, 56, 32, C("f4bc68"))
        for t in (-20, 0, 20):
            line((x+sgn*88+t, 930), (x+sgn*88+t, 948), 6, INK)
    for sgn in (-1, 1):
        oell(x+sgn*150, 448, 62, 126, C("c97b2d"), rot=sgn*0.30)
        ell(x+sgn*140, 460, 34, 88, C("a9621f"), rot=sgn*0.30)
        for k in range(3):
            arc(x+sgn*(128+k*16), 520+k*22, 26, 34, 0.4, 2.6, 6, C("a9621f"))
    oell(x, 430, 172, 152, C("f2b45c"))
    ell(x-14, 360, 128, 70, C("f7c474"))
    arc(x-36, 302, 46, 32, 3.4, 5.7, 14, C("d98f36"))
    arc(x+38, 298, 42, 30, 3.5, 5.9, 14, C("d98f36"))
    oell(x+look*10, 506, 104, 68, C("fff0d2"))
    ell(x+look*10, 466, 38, 27, C("33302e"))
    ell(x+look*10-12, 457, 12, 7, C("8a8378"))
    line((x+look*10, 492), (x+look*10, 512), 7, INK)
    oell(x+look*52, 528, 21, 17, C("e08a7a"), ow=5)
    ell(x+look*52, 528, 8, 6, C("8a4a3a"))
    arc(x-6, 516, 58, 40, 0.5, 2.2, 8, INK)
    note(196, 196, 1.05, INK)
    note(292, 128, 0.8, C("2f6d8f"))
    for sgn in (-1, 1):
        ex = x + sgn*72
        oell(ex, 420, 34, 41, C("ffffff"), ow=5)
        ell(ex+look*20, 404, 17, 22, C("2b2118"))
        ell(ex+look*13, 396, 6, 6, C("ffffff"))
        line((ex+sgn*30, 366), (ex-sgn*28, 348), 11, INK)
        ell(x+sgn*124, 488, 27, 15, C("f6a08a"))
    rect(x-94, 560, 188, 32, INK, 15)
    rect(x-88, 566, 176, 20, C("c0392b"), 10)
    oell(x+34, 610, 21, 21, C("f4c542"), ow=4)
    scrap = [(x-78, 580), (x-44, 572), (x-50, 622), (x-72, 634), (x-88, 606)]
    opoly(scrap, C("3d84a8"), 5)
    for sx, sy in ((-72, 590), (-62, 587), (-52, 584)):
        line((x+sx, sy), (x+sx+7, sy-2), 4, C("eaf3fb"))
    line((x-72, 634), (x-62, 662), 4, C("7fb0d4"))
    fluff(x+112, 302, 42)
    fluff(x-168, 520, 30)
    fluff(x-88, 900, 34)
    fluff(x+118, 700, 26)
    arc(x+18, 250, 102, 25, 0, 6.283, 14, C("f7d154"))
    arc(x+18, 250, 102, 25, 3.4, 5.9, 14, C("e0aa2e"))
    return img

def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        r0 = (2*y)*W*S*3; r1 = (2*y+1)*W*S*3
        for xx in range(W):
            i = xx*6
            for c in range(3):
                raw.append((img[r0+i+c]+img[r0+i+3+c]+img[r1+i+c]+img[r1+i+3+c]+2)//4)
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff))
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))

if __name__ == "__main__":
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png_bytes())
