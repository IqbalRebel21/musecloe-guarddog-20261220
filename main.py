#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

Wordless cartoon: a proud, clueless guard dog happily lifts a sneaky
raccoon up to the kitchen-counter cookie jar instead of guarding it.
Drawn entirely with PIL shapes (no text anywhere), supersampled 2x
for smooth edges, saved as a 1024x1024 PNG.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2                      # supersample factor
W = H = 1024
INK = (59, 35, 20)         # warm dark-brown outline
OW = 9                     # outline width (in 1024-space)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), (255, 232, 184))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # -- primitives (all coordinates in 1024-space) -------------------
    def ellipse(self, x0, y0, x1, y1, fill, outline=INK, width=OW):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=sc(width) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=INK, width=OW):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def rrect(self, x0, y0, x1, y1, rad, fill, outline=INK, width=OW):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(rad),
                                 fill=fill, outline=outline,
                                 width=sc(width) if outline else 1)

    def poly(self, seq, fill, outline=INK, width=OW):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.line(seq + [seq[0]], outline, width)

    def line(self, seq, fill, width=OW):
        self.d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
        for x, y in (seq[0], seq[-1]):          # round caps
            r = width / 2
            self.d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)

    def limb(self, seq, fill, width):
        """Thick outlined limb: ink under-stroke, colour on top."""
        self.line(seq, INK, width + OW * 2)
        self.line(seq, fill, width)

    def arc(self, x0, y0, x1, y1, start, end, fill=INK, width=OW):
        self.d.arc(box(x0, y0, x1, y1), start, end, fill=fill,
                   width=sc(width))

    def pieslice(self, x0, y0, x1, y1, start, end, fill, outline=INK,
                 width=OW):
        self.d.pieslice(box(x0, y0, x1, y1), start, end, fill=fill,
                        outline=outline, width=sc(width) if outline else 1)

    def rot_ellipse(self, cx, cy, w, h, angle, fill, outline=INK,
                    width=OW):
        """Ellipse rotated by `angle` degrees (counter-clockwise)."""
        pad = sc(OW * 2)
        layer = Image.new("RGBA", (sc(w) + pad * 2, sc(h) + pad * 2),
                          (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse([pad, pad, pad + sc(w), pad + sc(h)], fill=fill,
                   outline=outline, width=sc(width) if outline else 1)
        layer = layer.rotate(angle, expand=True,
                             resample=Image.BICUBIC)
        self.img.paste(layer,
                       (int(sc(cx) - layer.width / 2),
                        int(sc(cy) - layer.height / 2)), layer)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def star(self, cx, cy, r, fill):
        seq = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rad = r if i % 2 == 0 else r * 0.45
            seq.append((cx + rad * math.cos(ang),
                        cy + rad * math.sin(ang)))
        self.poly(seq, fill, INK, 6)


# ---------------------------------------------------------------- scene
def kitchen(c):
    # wall tiles (subtle)
    for x in range(0, 1025, 128):
        c.line([(x, 0), (x, 852)], (246, 205, 140), 5)
    for y in range(0, 853, 128):
        c.line([(0, y), (1024, y)], (246, 205, 140), 5)
    # floor
    c.d.rectangle(box(0, 852, 1024, 1024), fill=(196, 110, 72))
    c.line([(0, 852), (1024, 852)], INK, OW)
    for x in range(-200, 1200, 170):
        c.line([(x, 1024), (x + 90, 852)], (172, 92, 58), 6)
    # rug under the dog
    c.ellipse(30, 905, 600, 1010, (64, 145, 160))
    c.ellipse(80, 928, 550, 990, (84, 170, 184), outline=None)

    # counter cabinet (right)
    c.rrect(612, 448, 1012, 856, 18, (43, 128, 140))
    c.rrect(648, 492, 792, 700, 14, (52, 146, 158), width=7)
    c.rrect(828, 492, 976, 700, 14, (52, 146, 158), width=7)
    c.rrect(648, 730, 976, 822, 14, (52, 146, 158), width=7)
    c.circle(768, 596, 13, (255, 209, 102))
    c.circle(852, 596, 13, (255, 209, 102))
    # wooden counter top
    c.rrect(566, 402, 1024, 458, 20, (176, 106, 56))
    c.line([(596, 430), (990, 430)], (150, 86, 42), 6)


def cookie(c, cx, cy, r, chips=((-.35, -.2), (.3, -.35), (.05, .3),
                                  (-.15, .45), (.45, .25))):
    c.circle(cx, cy, r, (222, 160, 84))
    for dx, dy in chips:
        c.circle(cx + dx * r, cy + dy * r, max(5, r * 0.16),
                 (92, 52, 28), outline=None)


def jar(c):
    # open glass cookie jar on the counter, cookies heaped inside
    c.rrect(812, 252, 968, 408, 34, (196, 232, 238))
    for cx, cy, r in ((858, 330, 42), (922, 318, 46), (890, 372, 44),
                      (850, 378, 36), (936, 374, 34)):
        cookie(c, cx, cy, r)
    # glass body outline + shine OVER the cookies so the jar reads
    c.d.rounded_rectangle(box(812, 252, 968, 408), radius=sc(34),
                          outline=(90, 140, 155), width=sc(10))
    c.line([(842, 292), (842, 372)], (255, 255, 255, 170), 16)
    # rim + cookies bursting out of the mouth
    c.ellipse(806, 224, 974, 278, (214, 242, 246))
    c.ellipse(832, 236, 948, 266, (120, 74, 40), outline=None)
    cookie(c, 872, 238, 34)
    cookie(c, 924, 232, 30)
    # lid popped off, hovering just above the jar mouth
    c.line([(830, 196), (858, 178)], INK, 7)
    c.line([(824, 162), (856, 152)], INK, 7)
    c.rot_ellipse(918, 170, 132, 56, -16, (214, 64, 64))
    c.circle(918, 156, 19, (255, 209, 102))


def dog(c):
    gold = (242, 165, 65)
    cream = (255, 238, 205)
    brown = (146, 84, 40)

    # wagging tail (left) + motion arcs
    c.limb([(150, 760), (72, 690), (52, 592)], gold, 62)
    c.circle(52, 584, 34, cream)

    # hind feet
    c.ellipse(66, 872, 300, 968, gold)
    c.ellipse(352, 872, 586, 968, gold)
    for fx in (150, 205, 438, 493):
        c.line([(fx, 902), (fx, 946)], INK, 7)

    # body + cream belly
    c.ellipse(104, 452, 512, 930, gold)
    c.ellipse(196, 606, 448, 908, cream, outline=None)

    # floppy ears (behind head)
    c.rot_ellipse(112, 392, 150, 330, -14, brown)
    c.rot_ellipse(492, 372, 140, 300, 18, brown)

    # head
    c.ellipse(96, 138, 512, 552, gold)
    # forehead tuft
    c.poly([(268, 150), (306, 92), (336, 146), (372, 96), (392, 158)],
           gold)

    # guard cap, tilted proudly
    c.pieslice(168, 66, 452, 252, 180, 360, (52, 92, 168))
    c.rot_ellipse(430, 168, 220, 52, -10, (38, 70, 140))   # brim
    c.star(310, 140, 30, (255, 209, 102))

    # muzzle, nose, huge grin, tongue
    c.ellipse(214, 348, 492, 544, cream)
    c.ellipse(322, 340, 442, 428, (52, 34, 28))
    c.ellipse(346, 354, 392, 382, (255, 255, 255), outline=None)
    c.arc(262, 392, 478, 540, 12, 165, INK, 13)            # grin
    c.line([(382, 428), (382, 460)], INK, 8)
    c.rot_ellipse(392, 516, 94, 132, 10, (244, 120, 140))  # tongue
    c.line([(392, 482), (398, 556)], (214, 84, 110), 7)

    # wide dopey eyes, pupils up-right at the raccoon
    for cx in (216, 372):
        c.ellipse(cx - 52, 238, cx + 52, 352, (255, 255, 255))
        c.circle(cx + 20, 272, 25, (40, 26, 20), outline=None)
        c.circle(cx + 29, 262, 9, (255, 255, 255), outline=None)
    # raised proud brows
    c.arc(158, 196, 276, 262, 200, 330, INK, 12)
    c.arc(316, 196, 434, 262, 200, 330, INK, 12)
    # rosy cheeks
    c.ellipse(128, 392, 206, 452, (250, 160, 130), outline=None)
    c.ellipse(452, 380, 516, 434, (250, 160, 130), outline=None)

    # red collar as a curved band low on the neck + star badge
    c.line([(222, 546), (322, 588), (430, 540)], INK, 52)
    c.line([(222, 546), (322, 588), (430, 540)], (214, 64, 64), 36)
    c.circle(322, 634, 46, (255, 209, 102))
    c.star(322, 634, 34, (245, 166, 35))

    # front arms stretched right, separated, paws = wide platform
    c.limb([(420, 640), (540, 600), (640, 574)], (226, 146, 52), 72)
    c.limb([(432, 586), (552, 540), (648, 522)], gold, 72)
    c.ellipse(576, 500, 772, 574, cream)                   # paw tray


def raccoon(c):
    grey = (138, 147, 166)
    dark = (62, 68, 88)
    cream = (246, 242, 232)

    # striped tail curling up in the wall gap left of the body,
    # many alternating bands so it unmistakably reads as a tail
    tail = [(612, 452), (548, 434), (518, 362), (532, 288), (578, 248)]
    c.line(tail, INK, 66)
    band = 0
    for (x0, y0), (x1, y1) in zip(tail, tail[1:]):
        steps = 3
        for i in range(steps):
            a = (x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps)
            b = (x0 + (x1 - x0) * (i + 1) / steps,
                 y0 + (y1 - y0) * (i + 1) / steps)
            c.line([a, b], dark if band % 2 else grey, 50)
            band += 1
    c.circle(580, 246, 26, dark, outline=None)

    # legs planted on the dog's paw tray
    c.limb([(636, 452), (626, 500)], grey, 50)
    c.limb([(716, 448), (722, 498)], grey, 50)
    c.ellipse(580, 478, 668, 524, dark)
    c.ellipse(680, 476, 766, 522, dark)

    # body leaning toward the jar + cream belly
    c.rot_ellipse(672, 368, 216, 272, -16, grey)
    c.rot_ellipse(688, 398, 140, 196, -16, cream, outline=None)

    # arm reaching deep into the jar mouth
    c.limb([(742, 330), (806, 292), (862, 262)], grey, 48)
    c.circle(868, 260, 30, dark)

    # head
    for ex, flip in ((636, -1), (780, 1)):                 # ears
        c.poly([(ex, 196), (ex + flip * 44, 118), (ex + flip * 86, 188)],
               grey)
        c.poly([(ex + flip * 16, 182), (ex + flip * 42, 140),
                (ex + flip * 64, 180)], (244, 160, 170), outline=None)
    c.circle(708, 248, 104, grey)
    c.ellipse(636, 262, 780, 352, cream, outline=None)     # muzzle
    # bandit mask
    c.rot_ellipse(708, 232, 196, 84, 0, dark, outline=None)
    for cx in (664, 752):                                  # sly eyes
        c.ellipse(cx - 27, 206, cx + 27, 262, (255, 255, 255),
                  width=6)
        c.circle(cx + 10, 232, 13, (30, 26, 24), outline=None)
        c.circle(cx + 15, 226, 5, (255, 255, 255), outline=None)
    c.ellipse(688, 276, 730, 310, (52, 34, 28), outline=None)  # nose
    c.arc(656, 288, 762, 356, 20, 150, INK, 9)             # smug grin
    c.poly([(700, 330), (722, 330), (711, 356)], (255, 255, 255),
           width=5)                                        # tooth

    # other arm hugging a giant cookie, fully visible at its side
    cookie(c, 596, 424, 76)
    c.limb([(652, 352), (664, 412), (648, 464)], grey, 46)
    c.circle(646, 472, 27, dark)
    for dx in (-14, 4, 20):
        c.line([(646 + dx, 454), (646 + dx, 476)], INK, 6)


def loot_sack(c):
    # bulging snack sack on the floor, filling the cabinet's base
    c.poly([(822, 742), (946, 742), (978, 884), (792, 884)],
           (168, 116, 66))
    c.ellipse(812, 706, 956, 772, (190, 138, 82))
    cookie(c, 862, 716, 34)
    cookie(c, 922, 722, 30)
    c.line([(830, 764), (940, 764)], (140, 94, 50), 10)   # tied neck
    c.line([(856, 790), (848, 856)], (140, 94, 50), 7)    # sack folds
    c.line([(918, 790), (928, 856)], (140, 94, 50), 7)


def flying_snacks(c):
    cookie(c, 700, 96, 28)
    cookie(c, 618, 78, 26)
    cookie(c, 846, 470, 30)      # dropped on the counter edge
    cookie(c, 742, 884, 36)      # dropped on the floor
    cookie(c, 640, 936, 28)
    # crumbs only where they fell: counter edge and floor
    for cx, cy, r in ((664, 872, 9), (788, 812, 8), (700, 820, 7)):
        c.circle(cx, cy, r, (222, 160, 84), width=5)
    # sparkles of pure joy around the pair
    for cx, cy, r in ((90, 96, 17), (512, 96, 16)):
        c.star(cx, cy, r, (255, 209, 102))


def main():
    c = Canvas()
    kitchen(c)
    jar(c)
    dog(c)
    raccoon(c)
    loot_sack(c)
    flying_snacks(c)
    img = c.img.resize((W, H), Image.LANCZOS)
    try:
        os.makedirs("/output", exist_ok=True)
        img.save("/output/entry.png")
    except OSError:
        os.makedirs("output", exist_ok=True)
        img.save(os.path.join("output", "entry.png"))


if __name__ == "__main__":
    main()
