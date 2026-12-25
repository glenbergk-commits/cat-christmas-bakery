#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Painter for "A Cat Secretly Running a Christmas Bakery".

The bakery is closed, the street outside the window is dark and
snowing, and the staff have all gone home -- all but one.  An
orange tabby in a tall chef's hat and a red neckerchief has let
itself back in, lit the oven, and is standing at the counter in
the warm string-light glow, piping white icing onto a tray of
gingerbread men with the deep concentration of a cat who does
this every night and has simply never been caught.  Its eyes
slide sideways, just once, toward the viewer: caught.

Everything is drawn from fixed coordinates with Pillow at three
times the final size and downscaled once, so every run writes a
byte-identical PNG.  Translucent work -- the glows, the flour,
the window frost -- is painted on its own layers and composited,
because in this environment a translucent colour drawn straight
onto the picture replaces the pixel instead of blending.
"""

import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

S = 3                      # supersample factor
W = 1024                   # final size
SIZE = W * S


def X(v):
    """Scale one final-size coordinate to the working canvas."""
    return v * S


def B(box):
    """Scale a (x0, y0, x1, y1) box."""
    return tuple(v * S for v in box)


def PTS(points):
    return [(x * S, y * S) for (x, y) in points]


# ---------------------------------------------------------------- palette
WALL_TOP = (43, 27, 18)
WALL_MID = (74, 44, 24)
WALL_LOW = (94, 58, 30)
WOOD_DARK = (84, 50, 26)
WOOD = (122, 76, 38)
WOOD_LIGHT = (156, 104, 54)
COUNTER_TOP = (172, 118, 62)
COUNTER_FACE = (110, 66, 32)
CREAM = (247, 240, 222)
PAPER = (250, 246, 236)
CAT = (224, 138, 53)
CAT_DARK = (178, 100, 34)
CAT_DEEP = (146, 76, 24)
MUZZLE = (250, 230, 196)
PINK = (232, 140, 140)
RED = (178, 44, 38)
RED_DEEP = (146, 32, 30)
GREEN = (52, 102, 52)
GREEN_DARK = (36, 76, 40)
GOLD = (232, 178, 74)
BREAD = (206, 148, 78)
BREAD_DARK = (168, 110, 50)
GINGER = (146, 88, 40)
GINGER_DARK = (116, 66, 28)
IRON = (52, 48, 46)
IRON_DARK = (34, 31, 30)
FIRE = (255, 148, 44)
FIRE_CORE = (255, 205, 110)
NIGHT_TOP = (18, 34, 58)
NIGHT_LOW = (10, 18, 34)
SNOW = (238, 244, 250)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(draw, box, top, bottom):
    """Vertical gradient inside a final-size box."""
    x0, y0, x1, y1 = B(box)
    h = max(1, int(y1 - y0))
    for i in range(h):
        t = i / h
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=lerp(top, bottom, t))


def bezier(p0, p1, p2, n=60):
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        out.append((x, y))
    return out


# ---------------------------------------------------------------- base
img = Image.new("RGB", (SIZE, SIZE), WALL_MID)
d = ImageDraw.Draw(img)

# Wall: warm dark gradient, cosier toward the middle band.
for i in range(SIZE):
    t = i / SIZE
    if t < 0.55:
        c = lerp(WALL_TOP, WALL_MID, t / 0.55)
    else:
        c = lerp(WALL_MID, WALL_LOW, (t - 0.55) / 0.45)
    d.line([(0, i), (SIZE, i)], fill=c)

# Floor boards below the counter line, mostly hidden.
for fx in range(0, W + 1, 128):
    d.line(PTS([(fx, 736), (fx, W)]), fill=(70, 40, 20), width=X(3))

# ------------------------------------------------------------- window
# Snowy night window, upper right: the world outside is asleep.
WIN = (712, 60, 986, 396)
d.rounded_rectangle(B((700, 48, 998, 408)), radius=X(18), fill=(58, 34, 18))
vgrad(d, WIN, NIGHT_TOP, NIGHT_LOW)
# Moon: a pale disc with a bite taken out of it.
d.ellipse(B((892, 92, 950, 150)), fill=(232, 238, 246))
d.ellipse(B((872, 82, 922, 132)), fill=NIGHT_TOP)
# Snowy rooftops silhouette along the window bottom.
d.polygon(PTS([(712, 396), (712, 336), (790, 336), (818, 308),
               (876, 308), (906, 340), (986, 340), (986, 396)]),
          fill=(24, 40, 62))
d.polygon(PTS([(712, 344), (712, 336), (790, 336), (818, 308),
               (876, 308), (906, 340), (986, 340), (986, 350)]),
          fill=(210, 224, 238))
# Falling snow outside.
rng = random.Random(20261225)
for _ in range(90):
    sx = rng.uniform(WIN[0] + 8, WIN[2] - 8)
    sy = rng.uniform(WIN[1] + 8, WIN[3] - 40)
    r = rng.uniform(1.6, 3.6)
    d.ellipse(B((sx - r, sy - r, sx + r, sy + r)), fill=(206, 222, 240))
# Window cross frame and a snowy sill.
d.rectangle(B((843, 60, 855, 396)), fill=(58, 34, 18))
d.rectangle(B((712, 222, 986, 234)), fill=(58, 34, 18))
d.rounded_rectangle(B((700, 388, 998, 412)), radius=X(8), fill=(66, 40, 22))
d.rounded_rectangle(B((706, 384, 992, 398)), radius=X(7), fill=SNOW)

# ------------------------------------------------------------- wreath
# A holly wreath on the wall, upper left.
WC = (152, 168)
for ring_r, col in ((92, GREEN_DARK), (84, GREEN)):
    d.ellipse(B((WC[0] - ring_r, WC[1] - ring_r,
                 WC[0] + ring_r, WC[1] + ring_r)), outline=col, width=X(17))
rng2 = random.Random(7)
for _ in range(46):
    a = rng2.uniform(0, 2 * math.pi)
    rr = rng2.uniform(72, 92)
    lx = WC[0] + rr * math.cos(a)
    ly = WC[1] + rr * math.sin(a)
    d.ellipse(B((lx - 9, ly - 5, lx + 9, ly + 5)), fill=GREEN,
              outline=GREEN_DARK)
for bx, by in ((96, 116), (196, 104), (226, 190), (84, 226), (150, 252)):
    for dx, dy in ((0, 0), (13, 7), (5, 14)):
        d.ellipse(B((bx + dx - 8, by + dy - 8, bx + dx + 8, by + dy + 8)),
                  fill=(206, 52, 44), outline=(150, 30, 28))
# Bow at the bottom of the wreath.
d.polygon(PTS([(152, 252), (118, 232), (116, 268)]), fill=RED)
d.polygon(PTS([(152, 252), (186, 232), (188, 268)]), fill=RED)
d.ellipse(B((140, 240, 164, 264)), fill=RED_DEEP)

# ------------------------------------------------------- string lights
glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
bulb_cols = [(255, 196, 92), (226, 84, 66), (120, 190, 110), (255, 226, 160)]
for swag, (p0, p1, p2) in enumerate((
        ((-16, 18), (500, 138), (1040, 8)),
        ((-16, 118), (520, 232), (1040, 104)))):
    curve = bezier(p0, p1, p2)
    d.line(PTS(curve), fill=(30, 20, 12), width=X(4))
    for i, (bx, by) in enumerate(curve):
        if i % 5 != 2:
            continue
        col = bulb_cols[(i // 5 + swag) % len(bulb_cols)]
        gd.ellipse(B((bx - 26, by - 20, bx + 26, by + 34)),
                   fill=col + (70,))
        d.line(PTS([(bx, by), (bx, by + 8)]), fill=(30, 20, 12), width=X(3))
        d.ellipse(B((bx - 7, by + 6, bx + 7, by + 22)), fill=col,
                  outline=(90, 60, 30))
glow = glow.filter(ImageFilter.GaussianBlur(X(16)))
img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
d = ImageDraw.Draw(img)

# ------------------------------------------------------------- shelf
# One small shelf left of the chef's hat: jars and a loaf, the
# night's ingredients waiting their turn.
d.rounded_rectangle(B((316, 276, 496, 292)), radius=X(5), fill=WOOD_DARK)
d.polygon(PTS([(330, 292), (348, 292), (330, 316)]), fill=WOOD_DARK)
d.polygon(PTS([(482, 292), (464, 292), (482, 316)]), fill=WOOD_DARK)
for jx, jw, jh, content in ((330, 44, 58, (214, 120, 60)),
                            (388, 38, 48, (168, 44, 40))):
    d.rounded_rectangle(B((jx, 276 - jh, jx + jw, 276)), radius=X(7),
                        fill=(196, 208, 200), outline=(140, 152, 146))
    d.rounded_rectangle(B((jx + 5, 276 - jh + 14, jx + jw - 5, 276)),
                        radius=X(5), fill=content)
    d.rectangle(B((jx + 3, 276 - jh - 8, jx + jw - 3, 276 - jh + 2)),
                fill=(120, 82, 44))
d.ellipse(B((438, 240, 492, 278)), fill=BREAD)
d.ellipse(B((438, 232, 492, 262)), fill=(222, 170, 96))
for sx in (450, 466, 480):
    d.arc(B((sx - 8, 236, sx + 8, 254)), start=300, end=60, fill=BREAD_DARK,
          width=X(3))

# ------------------------------------------------------------- oven
# The wood oven, left, door ajar on a bed of fire: proof the
# bakery is very much at work.
d.rectangle(B((266, 148, 302, 470)), fill=IRON_DARK)          # stovepipe
d.rounded_rectangle(B((30, 452, 330, 716)), radius=X(16), fill=IRON)
d.rounded_rectangle(B((30, 452, 330, 500)), radius=X(16), fill=(66, 61, 58))
d.rectangle(B((30, 478, 330, 500)), fill=IRON)
# Arched fire door with its glow.
d.pieslice(B((86, 516, 274, 700)), start=180, end=360, fill=IRON_DARK)
d.rectangle(B((86, 608, 274, 700)), fill=IRON_DARK)
d.pieslice(B((104, 532, 256, 692)), start=180, end=360, fill=FIRE)
d.rectangle(B((104, 614, 256, 692)), fill=FIRE)
d.ellipse(B((138, 600, 222, 678)), fill=FIRE_CORE)
for fx, fh in ((150, 44), (180, 58), (206, 40)):
    d.polygon(PTS([(fx - 13, 676), (fx, 676 - fh), (fx + 13, 676)]),
              fill=(255, 226, 140))
d.rounded_rectangle(B((52, 664, 308, 692)), radius=X(8), fill=IRON_DARK)
# A tray of mince pies cooling on the oven top.
d.rounded_rectangle(B((58, 428, 302, 452)), radius=X(8), fill=(24, 22, 21))
for px in (92, 150, 208, 262):
    d.ellipse(B((px - 24, 420, px + 24, 448)), fill=BREAD)
    d.ellipse(B((px - 16, 416, px + 16, 438)), fill=(226, 178, 104))
    d.ellipse(B((px - 4, 424, px + 4, 432)), fill=(150, 44, 40))

# ------------------------------------------------------------- counter
# The counter the cat stands behind, top first, then its face.
d.rectangle(B((0, 690, W, 736)), fill=COUNTER_TOP)
d.rectangle(B((0, 728, W, 742)), fill=WOOD_DARK)
d.rectangle(B((0, 742, W, W)), fill=COUNTER_FACE)
for px in (170, 512, 854):
    d.rounded_rectangle(B((px, 786, px + 300, 972)), radius=X(10),
                        outline=WOOD_DARK, width=X(6))
# A floury paw print on the counter front: the night staff's
# signature, left where anyone could find it.
for tx, ty in ((628, 838), (660, 822), (694, 826), (716, 846)):
    d.ellipse(B((tx - 11, ty - 14, tx + 11, ty + 14)), fill=(238, 228, 208))
d.ellipse(B((648, 856, 706, 908)), fill=(238, 228, 208))

# ------------------------------------------------- things on the counter
# A rolling pin resting on the counter, far left, dusted
# with flour: the night's work is well under way.
d.rounded_rectangle(B((94, 668, 254, 698)), radius=X(14),
                    fill=(219, 181, 122), outline=(120, 78, 38), width=X(3))
d.rectangle(B((98, 680, 250, 685)), fill=(196, 152, 92))
d.rounded_rectangle(B((70, 677, 96, 689)), radius=X(6), fill=WOOD_DARK)
d.rounded_rectangle(B((252, 677, 278, 689)), radius=X(6), fill=WOOD_DARK)
# Plate of mince pies, front left.
d.ellipse(B((238, 694, 428, 726)), fill=(206, 214, 218))
d.ellipse(B((252, 690, 414, 718)), fill=(232, 236, 238))
for px, py in ((292, 694), (338, 688), (384, 694)):
    d.ellipse(B((px - 24, py - 12, px + 24, py + 16)), fill=BREAD_DARK)
    d.ellipse(B((px - 18, py - 15, px + 18, py + 10)), fill=BREAD)
    d.ellipse(B((px - 4, py - 8, px + 4, py)), fill=(150, 44, 40))
# Gingerbread house, far right, already finished and frosted.
d.rectangle(B((892, 600, 1006, 706)), fill=GINGER)
d.polygon(PTS([(878, 606), (1018, 606), (948, 536)]), fill=GINGER_DARK)
d.line(PTS([(884, 602), (948, 542), (1012, 602)]), fill=PAPER, width=X(9))
d.line(PTS([(900, 584), (996, 584)]), fill=PAPER, width=X(4))
for gx, gy, gc in ((900, 596, (226, 84, 66)), (924, 578, GOLD),
                   (948, 566, (120, 190, 110)), (972, 578, (226, 84, 66)),
                   (996, 596, GOLD)):
    d.ellipse(B((gx - 7, gy - 7, gx + 7, gy + 7)), fill=gc)
d.rounded_rectangle(B((928, 646, 968, 706)), radius=X(16), fill=GINGER_DARK)
d.ellipse(B((942, 664, 954, 676)), fill=GOLD)
for wx in (904, 976):
    d.rounded_rectangle(B((wx, 624, wx + 22, 650)), radius=X(4),
                        fill=(255, 214, 120), outline=PAPER, width=X(3))
# The baking tray the cat is working on.
d.rounded_rectangle(B((688, 652, 962, 712)), radius=X(12), fill=(56, 53, 52))
d.rounded_rectangle(B((700, 660, 950, 704)), radius=X(9), fill=(82, 78, 76))

# Round iced cookies waiting on the tray.
for cx in (742, 912):
    d.ellipse(B((cx - 26, 664, cx + 26, 706)), fill=GINGER)
    d.ellipse(B((cx - 19, 669, cx + 19, 701)), fill=PAPER)
    d.ellipse(B((cx - 5, 680, cx + 5, 690)), fill=(206, 52, 44))

# The gingerbread man under the piping bag, mid-decoration.
GB = (824, 668)
d.ellipse(B((GB[0] - 17, GB[1] - 34, GB[0] + 17, GB[1])), fill=GINGER)
d.rounded_rectangle(B((GB[0] - 13, GB[1] - 2, GB[0] + 13, GB[1] + 30)),
                    radius=X(9), fill=GINGER)
d.rounded_rectangle(B((GB[0] - 30, GB[1] + 2, GB[0] - 8, GB[1] + 14)),
                    radius=X(6), fill=GINGER)
d.rounded_rectangle(B((GB[0] + 8, GB[1] + 2, GB[0] + 30, GB[1] + 14)),
                    radius=X(6), fill=GINGER)
d.rounded_rectangle(B((GB[0] - 14, GB[1] + 26, GB[0] - 2, GB[1] + 44)),
                    radius=X(6), fill=GINGER)
d.rounded_rectangle(B((GB[0] + 2, GB[1] + 26, GB[0] + 14, GB[1] + 44)),
                    radius=X(6), fill=GINGER)
for ex in (GB[0] - 7, GB[0] + 7):
    d.ellipse(B((ex - 2.6, GB[1] - 24, ex + 2.6, GB[1] - 19)), fill=PAPER)
d.arc(B((GB[0] - 8, GB[1] - 20, GB[0] + 8, GB[1] - 6)), start=20, end=160,
      fill=PAPER, width=X(3))
for by in (GB[1] + 6, GB[1] + 18):
    d.ellipse(B((GB[0] - 3, by - 3, GB[0] + 3, by + 3)), fill=(206, 52, 44))

# ------------------------------------------------------------- the cat
# Tail first, curling up behind the body on the left.
d.arc(B((392, 540, 560, 724)), start=90, end=265, fill=CAT, width=X(38))
d.arc(B((392, 540, 560, 724)), start=120, end=160, fill=CAT_DEEP, width=X(38))
d.arc(B((392, 540, 560, 724)), start=200, end=235, fill=CAT_DEEP, width=X(38))
# Body: a broad tabby shape rising behind the counter.
d.polygon(PTS([(528, 560), (692, 560), (724, 706), (496, 706)]), fill=CAT)
d.ellipse(B((496, 520, 724, 640)), fill=CAT)
for sx in (516, 700):
    d.line(PTS([(sx, 600), (sx - 6, 648)]), fill=CAT_DARK, width=X(7))
# Apron over the body.
d.polygon(PTS([(560, 566), (660, 566), (676, 706), (544, 706)]), fill=PAPER)
d.line(PTS([(566, 640), (654, 640)]), fill=(206, 198, 178), width=X(4))
d.rectangle(B((588, 656, 632, 690)), outline=(206, 198, 178), width=X(4))
# Neckerchief: red triangle and its knot.
d.polygon(PTS([(566, 540), (654, 540), (610, 592)]), fill=RED)
d.ellipse(B((596, 530, 624, 556)), fill=RED_DEEP)
# Left arm resting on the counter, paw dusted with flour.
d.line(PTS([(528, 584), (466, 672)]), fill=CAT, width=X(36))
d.ellipse(B((428, 664, 492, 700)), fill=CAT)
for tx in (440, 458, 476):
    d.line(PTS([(tx, 672), (tx, 684)]), fill=CAT_DARK, width=X(4))
# Right arm reaching out over the tray, holding the piping bag.
d.line(PTS([(688, 584), (786, 632)]), fill=CAT, width=X(36))
d.ellipse(B((770, 614, 822, 656)), fill=CAT)
# Head.
d.polygon(PTS([(528, 372), (500, 296), (572, 332)]), fill=CAT)
d.polygon(PTS([(692, 372), (720, 296), (648, 332)]), fill=CAT)
d.polygon(PTS([(532, 356), (516, 312), (556, 334)]), fill=PINK)
d.polygon(PTS([(688, 356), (704, 312), (664, 334)]), fill=PINK)
d.ellipse(B((518, 362, 702, 546)), fill=CAT)
for i, sx in enumerate((576, 596, 616, 636)):
    d.line(PTS([(sx, 372), (sx - 3, 398)]), fill=CAT_DARK, width=X(6))
for sy in (452, 478):
    d.line(PTS([(524, sy), (544, sy + 5)]), fill=CAT_DARK, width=X(5))
    d.line(PTS([(696, sy), (676, sy + 5)]), fill=CAT_DARK, width=X(5))
# Muzzle, nose, and a small caught-in-the-act mouth.
d.ellipse(B((556, 470, 664, 542)), fill=MUZZLE)
d.polygon(PTS([(598, 486), (622, 486), (610, 500)]), fill=PINK)
d.arc(B((584, 492, 610, 516)), start=10, end=160, fill=CAT_DEEP, width=X(4))
d.arc(B((610, 492, 636, 516)), start=20, end=170, fill=CAT_DEEP, width=X(4))
d.ellipse(B((601, 516, 619, 534)), fill=(120, 52, 40))
d.ellipse(B((605, 524, 615, 532)), fill=(226, 110, 100))
# Eyes: green, pupils slid sideways toward the viewer. Caught.
for ex in (566, 654):
    d.ellipse(B((ex - 21, 428, ex + 21, 472)), fill=(250, 246, 230))
    d.ellipse(B((ex - 15, 431, ex + 15, 469)), fill=(96, 148, 66))
    d.ellipse(B((ex - 13, 434, ex - 3, 466)), fill=(24, 20, 16))
    d.ellipse(B((ex - 11, 436, ex - 6, 444)), fill=(255, 255, 255))
    d.arc(B((ex - 22, 414, ex + 22, 446)), start=190, end=340,
          fill=CAT_DEEP, width=X(5))
# Whiskers.
for wy, tilt in ((486, -8), (500, 0), (514, 8)):
    d.line(PTS([(560, wy), (486, wy + tilt)]), fill=(240, 232, 214), width=X(3))
    d.line(PTS([(660, wy), (734, wy + tilt)]), fill=(240, 232, 214), width=X(3))
# The chef's hat, tall and slightly too grand.
d.ellipse(B((512, 238, 708, 356)), fill=PAPER)
d.ellipse(B((500, 262, 596, 352)), fill=PAPER)
d.ellipse(B((624, 262, 720, 352)), fill=PAPER)
d.ellipse(B((540, 226, 680, 330)), fill=PAPER)
d.rounded_rectangle(B((524, 322, 696, 366)), radius=X(10), fill=CREAM)
d.line(PTS([(524, 362), (696, 362)]), fill=(214, 206, 188), width=X(4))
# The piping bag, squeezed mid-swirl above the gingerbread man.
d.polygon(PTS([(788, 592), (852, 606), (838, 678)]), fill=(238, 230, 210))
d.polygon(PTS([(788, 592), (852, 606), (846, 628), (796, 616)]),
          fill=(250, 246, 236))
d.polygon(PTS([(784, 578), (806, 596), (788, 606), (772, 592)]),
          fill=(226, 214, 188))
d.polygon(PTS([(832, 676), (844, 676), (838, 690)]), fill=(168, 168, 172))
d.line(PTS([(838, 690), (832, 706), (842, 716)]), fill=PAPER, width=X(6))
d.ellipse(B((818, 700, 850, 722)), fill=PAPER)
d.ellipse(B((826, 694, 844, 708)), fill=PAPER)

# ------------------------------------------------- flour and warm light
soft = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
sd = ImageDraw.Draw(soft)
for fx, fy, fr in ((180, 706, 90), (330, 712, 70), (620, 716, 110),
                   (880, 712, 80), (470, 700, 46)):
    sd.ellipse(B((fx - fr, fy - fr // 3, fx + fr, fy + fr // 3)),
               fill=(250, 244, 228, 120))
for fx, fy in ((452, 690), (466, 696), (610, 706)):
    sd.ellipse(B((fx - 16, fy - 8, fx + 16, fy + 8)), fill=(250, 244, 228, 150))
soft = soft.filter(ImageFilter.GaussianBlur(X(10)))
img = Image.alpha_composite(img.convert("RGBA"), soft).convert("RGB")
d = ImageDraw.Draw(img)

warm = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
wd = ImageDraw.Draw(warm)
wd.ellipse(B((330, 260, 900, 880)), fill=(255, 176, 92, 52))
wd.ellipse(B((60, 480, 360, 760)), fill=(255, 140, 60, 66))
warm = warm.filter(ImageFilter.GaussianBlur(X(90)))
img = Image.alpha_composite(img.convert("RGBA"), warm).convert("RGB")

# Vignette: darken the corners so the secret stays in the middle.
vig = Image.new("RGBA", (SIZE, SIZE), (16, 8, 4, 120))
vd = ImageDraw.Draw(vig)
vd.ellipse(B((70, 40, 954, 984)), fill=(0, 0, 0, 0))
vig = vig.filter(ImageFilter.GaussianBlur(X(110)))
img = Image.alpha_composite(img.convert("RGBA"), vig).convert("RGB")

img = img.resize((W, W), Image.LANCZOS)
out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
img.save(out, format="PNG")
print("wrote", out, img.size)
