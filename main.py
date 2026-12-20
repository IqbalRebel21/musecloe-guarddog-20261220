#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

One wordless comedy picture, drawn programmatically with Pillow:
a proud guard dog holds the ladder steady (and waves a cheery ta-da)
while a delighted raccoon raids the cookie jar on the kitchen counter.
No text, captions, bubbles, labels or lettering anywhere.
Output: /output/entry.png, 1024x1024.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2                      # supersample factor, downscaled at the end
W = H = 1024

# ---- palette -------------------------------------------------------------
INK      = (58, 38, 32)
WALL     = (247, 214, 160)
WALL_LO  = (238, 192, 128)
FLOOR    = (176, 116, 74)
FLOOR_D  = (150, 94, 58)
NIGHT    = (38, 52, 96)
MOON     = (252, 236, 170)
COUNTER  = (96, 140, 150)
COUNTER_D= (70, 110, 120)
TOP      = (255, 244, 220)
DOG      = (222, 158, 84)
DOG_D    = (188, 120, 58)
DOG_L    = (250, 226, 188)
EAR      = (146, 90, 48)
CAP      = (44, 78, 140)
CAP_D    = (32, 58, 108)
GOLD     = (252, 196, 64)
RED      = (214, 62, 58)
PINK     = (244, 130, 140)
TONGUE   = (238, 110, 128)
RAC      = (128, 134, 146)
RAC_D    = (84, 90, 104)
RAC_L    = (226, 230, 236)
MASK     = (52, 56, 68)
COOKIE   = (206, 142, 78)
CHIP     = (96, 58, 34)
JAR      = (168, 216, 224)
LADDER   = (196, 84, 60)
LADDER_D = (160, 62, 44)
WHITE    = (255, 252, 246)
HEART    = (232, 84, 104)


def sc(v):
    return v * S


class Pen:
    """Thin wrapper: draw in 1024-space, render at supersampled size."""

    def __init__(self, draw):
        self.d = draw

    def box(self, b):
        return [sc(b[0]), sc(b[1]), sc(b[2]), sc(b[3])]

    def pts(self, p):
        return [(sc(x), sc(y)) for x, y in p]

    def ellipse(self, b, fill, outline=None, width=0):
        self.d.ellipse(self.box(b), fill=fill, outline=outline,
                       width=sc(width) if width else 1)

    def circle(self, cx, cy, r, fill, outline=None, width=0):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def rrect(self, b, r, fill, outline=None, width=0):
        self.d.rounded_rectangle(self.box(b), radius=sc(r), fill=fill,
                                 outline=outline,
                                 width=sc(width) if width else 1)

    def rect(self, b, fill, outline=None, width=0):
        self.d.rectangle(self.box(b), fill=fill, outline=outline,
                         width=sc(width) if width else 1)

    def poly(self, p, fill, outline=None, width=0):
        self.d.polygon(self.pts(p), fill=fill)
        if outline and width:
            self.line(p + [p[0]], outline, width)

    def line(self, p, fill, width, joint="curve"):
        self.d.line(self.pts(p), fill=fill, width=sc(width), joint=joint)
        for x, y in (p[0], p[-1]):          # round caps
            self.circle(x, y, width / 2, fill)

    def arc(self, b, a0, a1, fill, width):
        self.d.arc(self.box(b), a0, a1, fill=fill, width=sc(width))

    def pieslice(self, b, a0, a1, fill, outline=None, width=0):
        self.d.pieslice(self.box(b), a0, a1, fill=fill, outline=outline,
                        width=sc(width) if width else 1)

    def bezier(self, p0, p1, p2, p3, fill, width):
        pts = []
        for i in range(41):
            t = i / 40
            mt = 1 - t
            x = (mt**3 * p0[0] + 3 * mt**2 * t * p1[0]
                 + 3 * mt * t**2 * p2[0] + t**3 * p3[0])
            y = (mt**3 * p0[1] + 3 * mt**2 * t * p1[1]
                 + 3 * mt * t**2 * p2[1] + t**3 * p3[1])
            pts.append((x, y))
        self.line(pts, fill, width)


def star(pen, cx, cy, r, fill, outline=None, width=0):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.46
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    pen.poly(pts, fill, outline, width)


def heart(pen, cx, cy, r, fill):
    pen.circle(cx - r * 0.48, cy - r * 0.25, r * 0.55, fill)
    pen.circle(cx + r * 0.48, cy - r * 0.25, r * 0.55, fill)
    pen.poly([(cx - r * 0.95, cy - r * 0.05), (cx + r * 0.95, cy - r * 0.05),
              (cx, cy + r * 1.05)], fill)


def cookie(pen, cx, cy, r, angle=0):
    pen.circle(cx, cy, r, COOKIE, CHIP, 3)
    for dx, dy in ((-0.4, -0.3), (0.35, -0.45), (0.05, 0.15),
                   (-0.45, 0.4), (0.45, 0.35)):
        ca, sa = math.cos(angle), math.sin(angle)
        pen.circle(cx + (dx * ca - dy * sa) * r,
                   cy + (dx * sa + dy * ca) * r, r * 0.16, CHIP)


# ---- scene ---------------------------------------------------------------

def draw_room(pen):
    pen.rect([0, 0, W, 800], WALL)
    pen.rect([0, 640, W, 800], WALL_LO)
    pen.rect([0, 800, W, H], FLOOR)
    for i in range(6):                       # floor boards
        y = 800 + i * 38
        pen.line([(0, y), (W, y)], FLOOR_D, 4)
    for x in range(90, W, 210):
        pen.line([(x, 800), (x - 60, H)], FLOOR_D, 4)
    # window with moon: a night-time raid
    pen.rrect([52, 56, 308, 336], 18, NIGHT, INK, 8)
    pen.circle(228, 138, 44, MOON)
    pen.circle(206, 122, 38, NIGHT)
    for x, y, r in ((104, 112, 6), (150, 196, 5), (96, 262, 6),
                    (262, 262, 5), (188, 300, 4)):
        star(pen, x, y, r * 2.2, MOON)
    pen.line([(180, 56), (180, 336)], INK, 8)
    pen.line([(52, 196), (308, 196)], INK, 8)
    # hanging lamp over the counter
    pen.line([(836, 0), (836, 96)], INK, 7)
    pen.poly([(766, 168), (906, 168), (866, 92), (806, 92)], RED, INK, 6)
    pen.circle(836, 178, 26, MOON, INK, 5)
    for a in range(0, 360, 45):
        x = 836 + 52 * math.cos(math.radians(a))
        y = 178 + 52 * math.sin(math.radians(a))
        pen.line([(836 + 38 * math.cos(math.radians(a)),
                   178 + 38 * math.sin(math.radians(a))), (x, y)], GOLD, 6)


def draw_counter(pen):
    # cupboard body + worktop
    pen.rrect([646, 452, 1030, 806], 10, COUNTER, INK, 7)
    pen.rrect([622, 416, 1030, 462], 12, TOP, INK, 7)
    for x in (700, 836):                     # cupboard doors
        pen.rrect([x, 500, x + 112, 752], 12, COUNTER_D, INK, 5)
        pen.circle(x + 88, 626, 9, GOLD, INK, 4)
    # tipped-open cookie jar, lid off, cookies escaping
    pen.rrect([838, 286, 972, 420], 26, JAR, INK, 7)
    pen.rrect([830, 262, 980, 300], 14, (120, 182, 196), INK, 6)
    cookie(pen, 884, 352, 34, 0.4)
    cookie(pen, 938, 384, 30, 1.2)
    cookie(pen, 902, 244, 30, 0.9)           # one already airborne
    pen.ellipse([966, 396, 1036, 434], RED, INK, 6)   # lid rolled aside
    pen.circle(1000, 404, 9, GOLD, INK, 4)
    pass


def draw_ladder(pen):
    # rails leaning on the counter, rungs between
    top_l, bot_l = (676, 428), (540, 884)
    top_r, bot_r = (768, 428), (646, 884)
    for t in (0.16, 0.36, 0.56, 0.76, 0.94):
        lx = bot_l[0] + (top_l[0] - bot_l[0]) * t
        ly = bot_l[1] + (top_l[1] - bot_l[1]) * t
        rx = bot_r[0] + (top_r[0] - bot_r[0]) * t
        ry = bot_r[1] + (top_r[1] - bot_r[1]) * t
        pen.line([(lx, ly), (rx, ry)], LADDER_D, 20)
        pen.line([(lx, ly - 5), (rx, ry - 5)], (222, 116, 88), 7)
    pen.line([bot_l, top_l], LADDER, 30)
    pen.line([bot_r, top_r], LADDER, 30)
    pen.line([bot_l, top_l], LADDER_D, 30)   # (kept simple; outline below)
    pen.line([(bot_l[0] - 13, bot_l[1]), (top_l[0] - 13, top_l[1])], INK, 5)
    pen.line([(bot_r[0] + 13, bot_r[1]), (top_r[0] + 13, top_r[1])], INK, 5)


def draw_dog(pen):
    # wagging tail sweeping out to the left, motion arcs beside it
    pen.bezier((210, 830), (92, 840), (66, 748), (122, 672), DOG_D, 52)
    pen.bezier((210, 830), (92, 840), (66, 748), (122, 672), DOG, 40)
    for r in (48, 78):
        pen.arc([122 - r, 672 - r, 122 + r, 672 + r], 150, 220, INK, 8)
    # hind feet
    pen.ellipse([168, 866, 322, 934], DOG, INK, 7)
    pen.ellipse([352, 866, 506, 934], DOG, INK, 7)
    for x in (222, 262, 406, 446):
        pen.line([(x, 884), (x, 916)], INK, 6)
    # chubby standing body
    pen.ellipse([178, 548, 500, 916], DOG, INK, 8)
    pen.ellipse([248, 642, 434, 888], DOG_L)
    # arm stretched out, paw wrapped around the ladder rail, holding it
    pen.bezier((452, 660), (528, 668), (572, 678), (596, 688), DOG, 58)
    pen.circle(598, 690, 44, DOG, INK, 7)
    pen.line([(609, 652), (587, 728)], LADDER, 26)      # rail over the paw
    pen.line([(597, 652), (575, 728)], INK, 5)
    pen.line([(621, 652), (599, 728)], INK, 5)
    for dx, dy in ((-13, -27), (-18, 3), (-11, 33)):    # toes over the rail
        pen.ellipse([598 + dx - 20, 690 + dy - 15,
                     598 + dx + 20, 690 + dy + 15], DOG, INK, 5)
    # other arm raised in a cheery ta-da wave, paw pad to the viewer
    pen.bezier((214, 676), (116, 662), (84, 592), (104, 524), DOG, 56)
    pen.circle(110, 462, 58, DOG, INK, 7)
    for dx, dy in ((-42, -38), (-14, -54), (16, -54), (44, -36)):
        pen.circle(110 + dx, 462 + dy, 19, DOG, INK, 5)  # toes
    pen.ellipse([78, 452, 144, 512], PINK, INK, 5)       # main pad
    for dx, dy in ((-34, -22), (0, -32), (34, -22)):
        pen.ellipse([110 + dx - 13, 462 + dy - 16,
                     110 + dx + 13, 462 + dy + 16], PINK, INK, 4)
    # collar + guard badge
    pen.arc([238, 520, 446, 640], 18, 162, RED, 34)
    star(pen, 342, 618, 34, GOLD, INK, 5)
    # floppy ears
    pen.ellipse([150, 330, 262, 566], EAR, INK, 7)
    pen.ellipse([424, 330, 536, 566], EAR, INK, 7)
    pen.ellipse([182, 372, 238, 520], DOG_D)
    pen.ellipse([448, 372, 504, 520], DOG_D)
    # head
    pen.ellipse([196, 262, 492, 572], DOG, INK, 8)
    pen.ellipse([404, 300, 486, 402], DOG_D)            # eye patch spot
    # muzzle
    pen.ellipse([252, 420, 438, 566], DOG_L, INK, 6)
    pen.ellipse([308, 420, 384, 478], INK)              # nose
    pen.ellipse([326, 430, 358, 448], WHITE)
    # huge open grin, tongue lolling
    pen.pieslice([268, 448, 424, 584], 8, 172, (120, 44, 48), INK, 6)
    pen.rrect([316, 516, 380, 596], 30, TONGUE, INK, 6)
    pen.line([(348, 532), (348, 578)], (196, 74, 96), 6)
    pass  # grin stays toothless: tongue does the comedy
    # eyes looking up-right at the raccoon, delighted
    for cx in (282, 408):
        pen.ellipse([cx - 36, 344, cx + 36, 428], WHITE, INK, 6)
        pen.circle(cx + 14, 372, 17, INK)
        pen.circle(cx + 20, 364, 6, WHITE)
    pen.arc([238, 312, 326, 356], 190, 330, INK, 10)    # raised brows
    pen.arc([364, 312, 452, 356], 210, 350, INK, 10)
    # rosy cheeks
    pen.ellipse([216, 452, 282, 500], PINK)
    pen.ellipse([408, 452, 474, 500], PINK)
    # guard cap, tilted proudly
    pen.pieslice([228, 196, 468, 360], 180, 360, CAP, INK, 7)
    pen.rrect([214, 262, 482, 306], 20, CAP_D, INK, 6)
    pen.ellipse([392, 282, 530, 322], CAP_D, INK, 6)   # brim to the side
    star(pen, 348, 238, 26, GOLD, INK, 5)
    # hearts of pure approval
    heart(pen, 548, 300, 26, HEART)
    heart(pen, 596, 386, 18, HEART)


def draw_raccoon(pen):
    # striped tail curling behind, tip up
    pen.bezier((648, 640), (548, 668), (520, 566), (578, 500), RAC, 52)
    for t, (x, y) in enumerate(((560, 632), (540, 578), (556, 528))):
        pen.circle(x, y, 27 - t * 2, RAC_D)
    pen.circle(578, 500, 22, RAC_L)
    # feet planted on a rung
    pen.ellipse([622, 664, 700, 706], RAC_D, INK, 6)
    pen.ellipse([706, 640, 784, 682], RAC_D, INK, 6)
    # body leaning toward the counter
    pen.ellipse([612, 486, 788, 696], RAC, INK, 7)
    pen.ellipse([656, 548, 756, 684], RAC_L)
    # arm hugging a stolen cookie jar haul: armful of cookies
    cookie(pen, 700, 606, 30, 0.5)
    cookie(pen, 742, 576, 27, 1.4)
    pen.bezier((650, 560), (668, 626), (716, 646), (756, 622), RAC, 40)
    pen.circle(758, 620, 22, RAC_D, INK, 5)
    # other arm reaching deep toward the jar
    pen.bezier((756, 520), (820, 486), (856, 448), (878, 402), RAC, 38)
    pen.circle(880, 396, 24, RAC_D, INK, 5)
    for dx, dy in ((-16, -14), (4, -22), (20, -8)):
        pen.circle(880 + dx, 396 + dy, 10, RAC_D, INK, 4)
    # ears
    pen.poly([(636, 420), (622, 352), (692, 384)], RAC, INK, 6)
    pen.poly([(768, 408), (800, 344), (824, 420)], RAC, INK, 6)
    pen.poly([(646, 402), (640, 370), (674, 390)], PINK)
    pen.poly([(780, 398), (796, 366), (806, 404)], PINK)
    # head with stuffed cheeks
    pen.ellipse([620, 372, 836, 560], RAC, INK, 7)
    pen.ellipse([612, 452, 716, 556], RAC_L)            # cheek bulge L
    pen.ellipse([736, 452, 844, 556], RAC_L)            # cheek bulge R
    pen.ellipse([668, 462, 788, 562], RAC_L, INK, 5)    # muzzle
    # bandit mask
    pen.poly([(626, 428), (700, 404), (756, 404), (830, 428),
              (818, 486), (756, 464), (700, 464), (638, 486)], MASK)
    # smug delighted eyes: one wink, one sparkling
    pen.arc([656, 428, 706, 466], 200, 340, WHITE, 9)
    pen.ellipse([748, 420, 792, 472], WHITE, INK, 5)
    pen.circle(772, 442, 11, INK)
    pen.circle(776, 436, 4, WHITE)
    # nose + cookie-crumb grin, a cookie clamped in the teeth
    pen.ellipse([706, 484, 752, 518], INK)
    pen.ellipse([716, 490, 734, 502], WHITE)
    cookie(pen, 728, 552, 34, 0.8)
    pen.arc([676, 500, 782, 566], 25, 155, INK, 8)
    for x, y in ((668, 540), (792, 534), (700, 576)):
        pen.circle(x, y, 5, CHIP)


def draw_loot(pen):
    # sack of already-stolen snacks at the dog's feet
    pen.poly([(508, 936), (528, 820), (636, 820), (660, 936)], (146, 104, 62),
             INK, 7)
    pen.rrect([520, 792, 644, 838], 16, (122, 84, 48), INK, 6)
    cookie(pen, 560, 800, 26, 0.3)
    cookie(pen, 612, 796, 24, 1.1)
    pen.poly([(572, 842), (588, 764), (644, 776), (628, 848)], RED, INK, 5)
    pen.poly([(588, 764), (644, 776), (640, 752), (594, 742)], GOLD, INK, 5)
    pen.circle(608, 808, 17, GOLD, INK, 4)
    # crumb trail from counter to sack
    for x, y, r in ((700, 928, 9), (756, 902, 7), (820, 934, 8),
                    (884, 900, 6), (668, 884, 6)):
        pen.circle(x, y, r, COOKIE, CHIP, 3)


def main():
    img = Image.new("RGB", (W * S, H * S), WALL)
    pen = Pen(ImageDraw.Draw(img))
    draw_room(pen)
    draw_counter(pen)
    draw_ladder(pen)
    draw_dog(pen)
    draw_raccoon(pen)
    draw_loot(pen)
    img = img.resize((W, H), Image.LANCZOS)
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
    img.save(out, "PNG", optimize=True)
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
