#!/usr/bin/env python3
"""Golden retriever, exploded cushion, total innocence. Pure-stdlib raster cartoon."""
import math, os, struct, zlib

S = 2                      # supersample factor, downsampled for clean edges
W = H = 1024
img = bytearray(W * S * H * S * 3)
INK = (38, 48, 66)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

def span(y, x0, x1, col):
    y = int(y); x0 = max(0, int(x0)); x1 = min(W * S - 1, int(x1))
    if 0 <= y < H * S and x1 >= x0:
        i = (y * W * S + x0) * 3
        img[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)

def rect(x, y, w, h, col, r=0):
    for yy in range(int(y * S), int((y + h) * S)):
        v = yy / S - y
        inset = 0
        if r:
            d = min(v, h - v)
            if d < r:
                inset = r - math.sqrt(max(0.0, r * r - (r - d) ** 2))
        span(yy, (x + inset) * S, (x + w - inset) * S, col)

def ell(cx, cy, rx, ry, col, rot=0.0):
    a, b = math.cos(rot), math.sin(rot)
    ext = math.sqrt((rx * a) ** 2 + (ry * b) ** 2)
    exty = math.sqrt((rx * b) ** 2 + (ry * a) ** 2)
    for yy in range(int((cy - exty) * S), int((cy + exty) * S) + 1):
        dy = yy / S - cy
        # solve ((x*a+dy*b)/rx)^2 + ((-x*b+dy*a)/ry)^2 = 1 for x
        A = (a / rx) ** 2 + (b / ry) ** 2
        B = 2 * dy * a * b * (1 / rx ** 2 - 1 / ry ** 2)
        Cc = (dy * b / rx) ** 2 + (dy * a / ry) ** 2 - 1
        disc = B * B - 4 * A * Cc
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        span(yy, (cx + (-B - sq) / (2 * A)) * S, (cx + (-B + sq) / (2 * A)) * S, col)

def oell(cx, cy, rx, ry, col, rot=0.0, ow=6):
    ell(cx, cy, rx + ow, ry + ow, INK, rot)
    ell(cx, cy, rx, ry, col, rot)

def poly(pts, col):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S; xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i] * S, xs[i + 1] * S, col)

def line(p1, p2, w, col):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    n = math.hypot(dx, dy) or 1
    nx, ny = -dy / n * w / 2, dx / n * w / 2
    poly([(p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny),
          (p2[0] - nx, p2[1] - ny), (p1[0] - nx, p1[1] - ny)], col)
    ell(p1[0], p1[1], w / 2, w / 2, col)
    ell(p2[0], p2[1], w / 2, w / 2, col)

def path(pts, w, col):
    for a, b in zip(pts, pts[1:]):
        line(a, b, w, col)

def arc(cx, cy, rx, ry, a0, a1, w, col, n=24):
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / n),
            cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    path(pts, w, col)

def blob(cx, cy, r, seed=1, shade=None):
    """A puff of cushion stuffing: overlapping circles, ink rim, soft shade."""
    bumps = []
    for i in range(7):
        t = seed * 1.7 + i * 2.399963          # golden-angle scatter, deterministic
        d = r * (0.45 + 0.3 * ((seed * (i + 3)) % 5) / 4)
        bumps.append((cx + d * math.cos(t), cy + d * 0.72 * math.sin(t),
                      r * (0.52 + 0.1 * ((seed + i) % 3))))
    for x, y, rr in bumps:
        ell(x, y, rr + 5, rr + 5, INK)
    for x, y, rr in bumps:
        ell(x, y, rr, rr, shade or C("fff8ec"))
    ell(cx - r * .25, cy - r * .3, r * .42, r * .3, C("ffffff"))
    if r > 26:                                # a fibre strand, so it reads as stuffing
        arc(cx - r * .18, cy + r * .22, r * .5, r * .3, .7, 2.2, 4, C("e0d0b2"), 12)

def draw(variant=0):
    global img
    img = bytearray(W * S * H * S * 3)
    dog_x = (415, 640, 512)[variant]
    boom_x = (705, 320, 735)[variant]
    look = -1 if boom_x > dog_x else 1        # eyes slide away from the crime
    # ---- room -------------------------------------------------------------
    rect(0, 0, W, 700, C("f6e3bd"))
    rect(0, 640, W, 384, C("b57943"))
    for i in range(6):                        # floor planks
        rect(0, 668 + i * 62, W, 5, C("96602f"))
    rect(0, 632, W, 14, C("e8cfa0"))          # skirting
    for x in (70, 300, 760, 940):             # wall panelling hints
        rect(x, 60, 6, 520, C("ecd3a4"))
    # late-afternoon sun patch raking in from the left (drawn before the
    # picture and clock so they sit in front of the light, not under it)
    poly([(0, 120), (330, 60), (470, 632), (0, 632)], C("f9e8c4"))
    # crooked picture: it did not survive either
    cx, cy, ang = 168, 205, -0.14
    for sc, col in ((1.0, C("8a5a33")), (0.86, C("fdf3da"))):
        pts = []
        for px, py in ((-95, -75), (95, -75), (95, 75), (-95, 75)):
            pts.append((cx + (px * sc) * math.cos(ang) - (py * sc) * math.sin(ang),
                        cy + (px * sc) * math.sin(ang) + (py * sc) * math.cos(ang)))
        poly(pts, INK if sc == 1.0 else col)
        if sc < 1.0:
            poly(pts, col)
    ell(cx, cy, 34, 20, C("d9a05b"), ang)     # a bone, for the record
    for dx, dy in ((-38, -14), (-38, 14), (38, -14), (38, 14)):
        ell(cx + dx, cy + dy, 15, 15, C("d9a05b"))
    ell(855, 175, 62, 62, INK)                # clock, also crooked hands
    ell(855, 175, 54, 54, C("fff6e0"))
    line((855, 175), (855, 138), 8, INK)
    line((855, 175), (888, 192), 8, INK)
    # the same sun patch continuing across the floorboards
    poly([(0, 700), (470, 632), (640, 1024), (0, 1024)], C("c2844c"))
    oell(512, 905, 455, 105, C("c75b4a"), ow=5)   # rug
    ell(512, 905, 400, 82, C("d96f58"))
    ell(512, 905, 330, 60, C("c75b4a"))
    for fx in range(150, 890, 46):            # rug fringe along the near edge
        fy = 905 + 96 * math.sqrt(max(0.0, 1 - ((fx - 512) / 455) ** 2))
        line((fx, fy), (fx - 6, fy + 20), 5, C("e8cfa0"))
    # ---- sofa -------------------------------------------------------------
    ell(512, 735, 430, 42, C("8a5527"))       # floor shadow
    rect(128, 268, 768, 330, INK, 58)
    rect(136, 276, 752, 314, C("35648f"), 52)
    for i, x in enumerate((168, 512)):        # back cushions
        rect(x, 296, 328, 240, C("40739f") if i == 0 else C("3a6c99"), 40)
        rect(x + 14, 310, 300, 212, C("477ca8") if i == 0 else C("41729e"), 34)
    for x in (250, 412, 592, 754):            # tuft buttons
        for y in (360, 452):
            ell(x, y, 9, 9, C("2c5478"))
    rect(104, 420, 128, 300, INK, 52)         # arms
    rect(792, 420, 128, 300, INK, 52)
    rect(112, 428, 112, 284, C("35648f"), 46)
    rect(800, 428, 112, 284, C("35648f"), 46)
    ell(168, 452, 52, 40, C("477ca8"))
    ell(856, 452, 52, 40, C("477ca8"))
    rect(196, 545, 632, 150, INK, 34)         # seat base
    rect(204, 553, 616, 134, C("2f5b82"), 30)
    # intact cushion (the alibi cushion) and the exploded one
    good_x = 838 - boom_x + 186
    rect(min(good_x, 500) if boom_x > 512 else 512, 520, 300, 118, INK, 30)
    rect((min(good_x, 500) if boom_x > 512 else 512) + 8, 528, 284, 102, C("5288b3"), 26)
    gx = min(good_x, 500) if boom_x > 512 else 512
    for sx in range(gx + 24, gx + 276, 28):   # stitching on the intact cushion,
        line((sx, 542), (sx + 14, 542), 4, C("eaf3fb"))  # same thread as the scrap
    bx = boom_x
    rect(bx - 158, 512, 316, 132, INK, 30)    # the ruined cushion, front and centre
    rect(bx - 150, 520, 300, 116, C("5288b3"), 26)
    rect(bx - 150, 520, 300, 26, C("6ea3c9"), 13)   # cushion top piping light
    # jagged tear: dark interior ringed by torn fabric teeth
    tear = [(bx + dx, 578 + dy) for dx, dy in
            ((-128, 0), (-92, -34), (-58, -8), (-30, -42), (2, -14), (34, -44),
             (66, -10), (98, -36), (128, 2), (92, 30), (52, 12), (18, 38),
             (-22, 14), (-60, 36), (-98, 14))]
    poly(tear, C("16283c"))
    for dx, dy, fx, fy in ((-128, 0, -172, -52), (128, 2, 176, -46),
                           (-58, -8, -96, -84), (66, -10, 104, -88),
                           (2, -14, 6, -96)):        # flaps peeled right back
        poly([(bx + dx, 578 + dy), (bx + fx, 578 + fy),
              (bx + dx + (30 if dx < 0 else -30), 578 + dy - 26)], C("7fb0d4"))
        line((bx + dx, 578 + dy), (bx + fx, 578 + fy), 5, INK)
    # a spring escaping, zig-zag
    pts = [(bx - 96 + i * 15, 560 - (24 if i % 2 else 0) - i * 6) for i in range(6)]
    path(pts, 7, C("c7d6e2"))
    # stuffing bursting up and out of the tear, cushion face still readable
    for dx, dy, r, sd in ((-72, -118, 62, 3), (58, -128, 68, 5), (0, -72, 58, 7),
                          (-138, -58, 46, 11), (142, -64, 50, 13),
                          (-30, -178, 44, 17), (96, -196, 40, 23)):
        blob(bx + dx, 560 + dy, r, sd)
    for dx, dy in ((-110, 66), (118, 70), (20, 84)):   # spilling over the edge
        blob(bx + dx, 560 + dy, 34, dx % 31 + 4)
    for x, y in ((250, 720), (820, 735), (620, 800), (330, 845), (760, 865), (150, 800)):
        blob(x, y, 34, x % 29 + 2)            # fluff drifted across the floor
    for x, y, r, sd in ((205, 300, 30, 31), (905, 330, 36, 37), (640, 215, 28, 41),
                        (120, 520, 26, 43), (940, 560, 30, 47)):
        blob(x, y, r, sd)                     # still airborne
    # ---- the suspect --------------------------------------------------------
    x = dog_x
    # feathery tail curled round on the rug, wagging (motion arcs at its tip)
    path([(x - 125, 852), (x - 238, 884), (x - 298, 806), (x - 292, 742)], 58, INK)
    path([(x - 125, 852), (x - 238, 884), (x - 298, 806), (x - 292, 742)], 42, C("d98f36"))
    path([(x - 160, 874), (x - 252, 892), (x - 300, 824)], 16, C("f4bc68"))
    oell(x - 292, 742, 24, 30, C("e8a94e"), ow=5)      # rounded tail tip
    arc(x - 296, 748, 40, 58, 2.7, 4.3, 8, INK)
    arc(x - 296, 748, 64, 86, 2.8, 4.2, 8, INK)
    for px, py in ((655, 888), (590, 918), (668, 940)):   # guilty paw-print trail
        ell(px, py, 17, 13, C("a34a3a"))
        for dx in (-16, 0, 16):
            ell(px + dx, py - 17, 7, 9, C("a34a3a"))
    oell(x - 128, 838, 86, 72, C("e0a04a"))   # haunches
    oell(x + 128, 838, 86, 72, C("e0a04a"))
    oell(x, 718, 158, 205, C("eda94f"))       # body, sitting very upright
    ell(x, 752, 104, 150, C("fff0d2"))        # cream chest/belly
    poly([(x - 62, 600), (x - 28, 652), (x, 606), (x + 30, 654), (x + 62, 600),
          (x + 40, 566), (x - 40, 566)], C("fff0d2"))   # chest ruff
    for sgn in (-1, 1):                       # front legs, ramrod straight
        rect(x + sgn * 82 - 34, 700, 68, 205, INK, 30)
        rect(x + sgn * 82 - 27, 707, 54, 191, C("eda94f"), 24)
        oell(x + sgn * 82, 912, 52, 30, C("f4bc68"))
        for t in (-18, 0, 18):
            line((x + sgn * 82 + t, 928), (x + sgn * 82 + t, 944), 6, INK)
    # head
    for sgn in (-1, 1):                       # floppy ears
        oell(x + sgn * 138, 452, 56, 112, C("c97b2d"), rot=sgn * .32)
        ell(x + sgn * 130, 462, 30, 76, C("a9621f"), rot=sgn * .32)
    oell(x, 438, 158, 140, C("f2b45c"))
    ell(x, 372, 120, 66, C("f7c474"))         # forehead light
    arc(x - 30, 318, 42, 30, 3.4, 5.6, 13, C("d98f36"))   # head tuft
    arc(x + 34, 314, 38, 28, 3.6, 5.9, 13, C("d98f36"))
    oell(x, 512, 92, 62, C("fff0d2"))         # muzzle
    ell(x, 478, 34, 25, C("33302e"))          # nose
    ell(x - 11, 469, 11, 7, C("7a746e"))
    # smug little smile, tipped up on the side away from the evidence
    arc(x + look * 8, 500, 52, 40, .35, 2.5, 9, INK)
    ell(x + look * 58, 522, 15, 20, C("f28ba0"), rot=look * .4)  # tongue tip
    for sgn in (-1, 1):
        ex = x + sgn * 66
        oell(ex, 428, 34, 40, C("ffffff"), ow=5)
        ell(ex + look * 17, 414, 17, 21, C("2b2118"))       # pupils: elsewhere
        ell(ex + look * 11, 405, 6, 6, C("ffffff"))
        arc(ex, 392, 42, 24, 3.75, 5.65, 11, INK)           # brows, raised high
        ell(x + sgn * 112, 492, 26, 15, C("f6a08a"))        # blush
    rect(x - 88, 566, 176, 30, C("c0392b"), 14)             # collar
    oell(x, 612, 20, 20, C("f4c542"), ow=4)                 # tag
    # evidence he forgot: a scrap of the cushion fabric snagged on his collar,
    # its blue matching the ruined cushion, stitching still attached
    scrap = [(x - 52, 588), (x - 14, 578), (x - 20, 632), (x - 44, 648),
             (x - 62, 620)]
    poly([(px + (4 if px < x - 38 else -4), py + 4) for px, py in scrap], INK)
    poly(scrap, C("5288b3"))
    for sx, sy in ((-48, 596), (-38, 592), (-28, 589)):   # white stitch dashes
        line((x + sx, sy), (x + sx + 6, sy - 2), 4, C("eaf3fb"))
    line((x - 44, 648), (x - 36, 676), 4, C("7fb0d4"))    # dangling thread
    ell(x - 36, 680, 5, 7, C("7fb0d4"))
    # evidence he forgot: fluff on his head, fluff on his paw
    blob(x + 88, 322, 40, 53)
    blob(x - 96, 905, 30, 59)
    blob(x + 150, 640, 26, 61)
    # halo of innocence (he insists)
    arc(x, 268, 96, 24, 0, 6.283, 13, C("f7d154"))
    return img

def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        r0 = (2 * y) * W * S * 3
        r1 = (2 * y + 1) * W * S * 3
        for x in range(W):
            i = x * 6
            for c in range(3):
                raw.append((img[r0 + i + c] + img[r0 + i + 3 + c] +
                            img[r1 + i + c] + img[r1 + i + 3 + c] + 2) // 4)
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))

if __name__ == "__main__":
    draw(0)
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "wb") as f:
        f.write(png_bytes())
