#!/usr/bin/env python3
"""A tiny kitchen robot proudly hoists an enormous lopsided sourdough loaf."""

import math
import os
from PIL import Image, ImageDraw, ImageFilter

W = H = 1024


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(size, top, bottom):
    img = Image.new("RGB", size, top)
    d = ImageDraw.Draw(img)
    for y in range(size[1]):
        d.line([(0, y), (size[0], y)], fill=lerp(top, bottom, y / max(1, size[1] - 1)))
    return img


def soft_ellipse(base, box, color, blur=18):
    # Seed the layer with the shape's own hue at zero alpha so the blur
    # feathers the colour instead of mixing in transparent black (grey fringes).
    layer = Image.new("RGBA", base.size, (color[0], color[1], color[2], 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box, fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)


def puff(base, cx, cy, r, alpha=150):
    for dx, dy, rr in [(-r * 0.55, 8, r * 0.62), (0, -r * 0.25, r * 0.78),
                       (r * 0.55, 10, r * 0.58), (r * 0.15, r * 0.25, r * 0.55)]:
        soft_ellipse(base, [cx + dx - rr, cy + dy - rr * 0.72,
                            cx + dx + rr, cy + dy + rr * 0.72],
                     (255, 252, 244, alpha), blur=14)


def steam_curl(d, x, y, scale=1.0, color=(255, 250, 238, 210), width=9):
    pts = []
    for i in range(41):
        t = i / 40.0
        pts.append((x + math.sin(t * math.pi * 2.2) * 22 * scale * (0.4 + t),
                    y - t * 105 * scale))
    d.line(pts, fill=color, width=max(3, int(width * scale)), joint="curve")
    for px, py in (pts[0], pts[-1]):
        r = width * scale / 2
        d.ellipse([px - r, py - r, px + r, py + r], fill=color)


def main():
    img = vertical_gradient((W, H), (255, 214, 166), (246, 166, 116)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    # Warm window on the left, kept simple and low contrast.
    d.rounded_rectangle([62, 92, 318, 438], radius=34, fill=(255, 236, 190, 150),
                        outline=(190, 112, 70, 110), width=10)
    d.line([(190, 100), (190, 430)], fill=(190, 112, 70, 95), width=8)
    d.line([(70, 265), (310, 265)], fill=(190, 112, 70, 95), width=8)
    d.ellipse([96, 122, 178, 204], fill=(255, 205, 105, 175))
    soft_ellipse(img, [40, 70, 390, 500], (255, 226, 160, 70), blur=55)
    d = ImageDraw.Draw(img, "RGBA")

    # Minimal shelf silhouettes on the right.
    d.rounded_rectangle([716, 238, 968, 258], radius=9, fill=(166, 96, 62, 105))
    for x, h, c in [(752, 74, (196, 128, 84, 105)), (822, 96, (176, 112, 78, 105)),
                    (900, 64, (204, 140, 92, 105))]:
        d.rounded_rectangle([x, 238 - h, x + 44, 238], radius=12, fill=c)
        d.rectangle([x + 8, 238 - h - 12, x + 36, 238 - h + 4], fill=c)
    # Hanging utensil hints.
    for x in (760, 836, 912):
        d.line([(x, 300), (x, 382)], fill=(150, 88, 58, 85), width=7)
        d.ellipse([x - 18, 378, x + 18, 430], outline=(150, 88, 58, 85), width=7)

    # Wooden counter / floor.
    d.rectangle([0, 792, W, H], fill=(176, 108, 66, 255))
    for i, y in enumerate(range(812, H, 48)):
        d.line([(0, y), (W, y + 8)], fill=(146, 82, 48, 120), width=5)
    for x in range(-80, W, 190):
        d.line([(x, 792), (x + 70, H)], fill=(146, 82, 48, 70), width=4)
    d.rectangle([0, 784, W, 800], fill=(214, 144, 88, 255))

    # Ground shadow and flour footprints.
    soft_ellipse(img, [300, 850, 740, 950], (105, 52, 32, 105), blur=24)
    d = ImageDraw.Draw(img, "RGBA")
    for cx, cy, ang in [(330, 942, -18), (402, 968, 14), (650, 950, 18), (716, 924, -12)]:
        for dx, dy in [(0, 0), (-13, -18), (13, -18)]:
            d.ellipse([cx + dx - 13, cy + dy - 8, cx + dx + 13, cy + dy + 8],
                      fill=(255, 250, 240, 120))

    # Tipped flour bag at the robot's feet, spilling a white pile.
    soft_ellipse(img, [118, 842, 390, 956], (110, 56, 34, 80), blur=18)
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(168, 918), (196, 800), (292, 776), (338, 862), (302, 928)],
              fill=(238, 214, 178, 255), outline=(176, 132, 92, 255))
    d.polygon([(196, 800), (292, 776), (318, 824), (222, 850)], fill=(250, 232, 198, 255))
    d.ellipse([282, 850, 430, 938], fill=(255, 252, 246, 255))
    d.ellipse([318, 828, 402, 902], fill=(255, 255, 252, 255))
    # Simple wheat-stalk mark on the bag (no text anywhere in the scene):
    # a stem with pointed grain leaves angled up on both sides.
    d.line([(242, 916), (254, 834)], fill=(186, 138, 80, 255), width=6)
    for i in range(4):
        wy = 896 - i * 17
        d.polygon([(248, wy), (216, wy - 20), (222, wy + 6)], fill=(220, 178, 110, 255))
        d.polygon([(252, wy), (284, wy - 20), (278, wy + 6)], fill=(220, 178, 110, 255))

    # Stubby arms stretched up, straining under the board (behind body/board).
    for side in (-1, 1):
        shoulder = (512 + side * 118, 668)
        hand = (512 + side * 205, 408)
        d.line([shoulder, (512 + side * 185, 545), hand], fill=(64, 150, 148, 255),
               width=52, joint="curve")
        d.line([shoulder, (512 + side * 185, 545), hand], fill=(92, 184, 178, 255),
               width=34, joint="curve")
        d.ellipse([hand[0] - 34, hand[1] - 28, hand[0] + 34, hand[1] + 30],
                  fill=(255, 238, 205, 255), outline=(196, 142, 96, 255), width=4)
        for fx in (-18, 0, 18):
            d.ellipse([hand[0] + fx - 10, hand[1] - 38, hand[0] + fx + 10, hand[1] - 12],
                      fill=(255, 244, 218, 255))

    # Tiny feet planted wide.
    for cx in (402, 622):
        d.rounded_rectangle([cx - 72, 866, cx + 72, 918], radius=28,
                            fill=(54, 128, 130, 255))
        d.rounded_rectangle([cx - 72, 866, cx + 40, 892], radius=24,
                            fill=(82, 168, 166, 255))
        d.ellipse([cx - 48, 874, cx + 8, 892], fill=(150, 220, 212, 170))

    # Rounded cream body with teal trim.
    d.rounded_rectangle([382, 596, 642, 884], radius=96, fill=(255, 238, 205, 255),
                        outline=(196, 142, 96, 255), width=6)
    # Teal side panels peeking out from behind the too-big apron.
    d.rounded_rectangle([382, 640, 430, 880], radius=24, fill=(92, 184, 178, 255))
    d.rounded_rectangle([594, 640, 642, 880], radius=24, fill=(92, 184, 178, 255))
    soft_ellipse(img, [560, 640, 680, 900], (214, 150, 96, 70), blur=30)
    d = ImageDraw.Draw(img, "RGBA")

    # Too-big apron, dusted with flour, with a flour handprint.
    d.polygon([(434, 646), (590, 646), (640, 884), (384, 884)],
              fill=(255, 252, 244, 255), outline=(202, 176, 148, 255))
    d.line([(452, 646), (486, 590)], fill=(255, 252, 244, 255), width=20)
    d.line([(572, 646), (538, 590)], fill=(255, 252, 244, 255), width=20)
    d.rounded_rectangle([452, 792, 572, 862], radius=18, outline=(214, 192, 166, 255), width=5)
    for cx, cy, r in [(462, 706, 34), (566, 748, 28), (500, 838, 24), (590, 668, 18)]:
        d.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], fill=(255, 255, 255, 165))
    # Handprint: palm plus four fingers, in soft flour white on the apron.
    hx, hy = 528, 724
    d.ellipse([hx - 24, hy - 8, hx + 24, hy + 34], fill=(246, 226, 196, 220))
    for dx, dy in [(-26, -22), (-9, -32), (9, -32), (26, -20)]:
        d.rounded_rectangle([hx + dx - 7, hy + dy, hx + dx + 7, hy + 8], radius=7,
                            fill=(246, 226, 196, 220))

    # Head: cream dome, teal ear caps, flour puff like a chef hat.
    d.ellipse([386, 438, 638, 668], fill=(255, 242, 214, 255),
              outline=(196, 142, 96, 255), width=6)
    for cx in (386, 638):
        d.ellipse([cx - 34, 522, cx + 34, 604], fill=(64, 150, 148, 255))
        d.ellipse([cx - 16, 542, cx + 16, 584], fill=(120, 205, 198, 255))
    soft_ellipse(img, [540, 470, 660, 650], (226, 164, 104, 65), blur=28)
    d = ImageDraw.Draw(img, "RGBA")
    # Flour puffed over the top of the head like a little chef hat, plus a
    # dusting across the forehead and one cheek.
    puff(img, 512, 458, 56, alpha=205)
    puff(img, 434, 500, 26, alpha=150)
    puff(img, 594, 508, 24, alpha=140)
    d = ImageDraw.Draw(img, "RGBA")

    # Face: one wide shining eye, one happy squint, rosy cheeks, proud smile.
    d.ellipse([440, 520, 506, 606], fill=(52, 44, 48, 255))
    d.ellipse([452, 528, 486, 570], fill=(255, 255, 255, 255))
    d.ellipse([478, 566, 498, 590], fill=(255, 226, 160, 255))
    d.arc([528, 528, 600, 596], start=200, end=340, fill=(52, 44, 48, 255), width=13)
    d.arc([432, 492, 512, 540], start=205, end=320, fill=(150, 96, 64, 255), width=9)
    d.arc([532, 498, 600, 542], start=215, end=325, fill=(150, 96, 64, 255), width=9)
    for cx in (430, 596):
        soft_ellipse(img, [cx - 42, 584, cx + 42, 634], (248, 138, 128, 165), blur=12)
    d = ImageDraw.Draw(img, "RGBA")
    d.arc([478, 578, 552, 642], start=18, end=152, fill=(120, 64, 52, 255), width=11)
    d.ellipse([500, 612, 534, 634], fill=(244, 150, 138, 255))
    d.ellipse([438, 640, 492, 664], fill=(255, 255, 255, 130))

    # Wooden board, tilted very slightly under the weight.
    board = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(board)
    bd.rounded_rectangle([150, 386, 874, 432], radius=22, fill=(190, 126, 74, 255),
                         outline=(138, 82, 46, 255), width=5)
    for y in (402, 416):
        bd.line([(176, y), (848, y)], fill=(150, 92, 52, 160), width=4)
    bd.ellipse([796, 398, 838, 422], outline=(138, 82, 46, 220), width=5)
    board = board.rotate(2.2, center=(512, 409), resample=Image.BICUBIC)
    img.alpha_composite(board)
    d = ImageDraw.Draw(img, "RGBA")

    # The HUGE lopsided loaf: inflated left dome, sagging right end drooping
    # past the board lip. Built from overlapping crust-toned masses so the
    # silhouette bulges like real dough instead of reading as a flat oval.
    loaf = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(loaf)
    # Main inflated dome (left, proud and tall), sitting ON the board so the
    # board's wooden edge stays visible as a strip beneath the loaf.
    ld.ellipse([176, 96, 716, 404], fill=(214, 140, 68, 255))
    # Sagging shoulder (right, lower and heavier).
    ld.ellipse([548, 172, 896, 414], fill=(206, 128, 60, 255))
    # Flat-ish base resting on the board top.
    ld.rounded_rectangle([214, 300, 852, 398], radius=46, fill=(206, 128, 60, 255))
    # Drooping end: a soft lobe hanging below board level at the right lip.
    ld.ellipse([756, 268, 908, 486], fill=(204, 126, 60, 255))
    soft_ellipse(loaf, [782, 300, 884, 420], (232, 162, 88, 110), blur=28)
    # Toasted underside shading along the base and droop.
    ld.arc([196, 220, 730, 438], start=18, end=162, fill=(172, 96, 44, 255), width=24)
    ld.arc([756, 268, 908, 486], start=300, end=150, fill=(172, 96, 44, 200), width=15)
    # Soft golden highlights, blurred into the crust (no hard inner ovals).
    soft_ellipse(loaf, [250, 116, 600, 296], (250, 196, 116, 150), blur=42)
    soft_ellipse(loaf, [300, 126, 520, 236], (255, 220, 150, 140), blur=36)
    soft_ellipse(loaf, [610, 202, 820, 336], (240, 172, 92, 120), blur=36)
    ld = ImageDraw.Draw(loaf)
    # Scoring slashes: curved pale cuts that open along the dome, drawn as
    # tapered leaf shapes following a gentle arc.
    for x, y, length, lift in [(292, 238, 138, 48), (448, 198, 148, 54),
                               (600, 240, 116, 42)]:
        upper, lower = [], []
        for i in range(21):
            t = i / 20.0
            px = x + length * t
            py = y - lift * t - 14 * math.sin(t * math.pi)
            bulge = 15 * math.sin(t * math.pi)
            upper.append((px, py - bulge))
            lower.append((px, py + bulge * 0.8))
        ld.polygon(upper + lower[::-1], fill=(255, 234, 192, 255))
        ld.line([(x + 10, y - 2), (x + length - 12, y - lift + 2)],
                fill=(186, 112, 52, 220), width=6)
    # Light flour dusting settled on top of the crust.
    for cx, cy, r in [(368, 152, 52), (548, 138, 38), (700, 220, 32)]:
        soft_ellipse(loaf, [cx - r, cy - r // 3, cx + r, cy + r // 3],
                     (255, 248, 232, 130), blur=10)
    loaf = loaf.rotate(3.4, center=(512, 380), resample=Image.BICUBIC)
    img.alpha_composite(loaf)
    d = ImageDraw.Draw(img, "RGBA")

    # Little hands gripping the front edge of the board, fingers curled over.
    for hx in (307, 717):
        d.ellipse([hx - 36, 392, hx + 36, 446], fill=(255, 238, 205, 255),
                  outline=(196, 142, 96, 255), width=4)
        for fx in (-20, 0, 20):
            d.rounded_rectangle([hx + fx - 9, 378, hx + fx + 9, 414], radius=9,
                                fill=(255, 244, 218, 255),
                                outline=(196, 142, 96, 160), width=3)
    # Strain marks by the arms: tiny motion ticks that sell the effort.
    for sx, sy, flip in [(238, 520, -1), (786, 520, 1), (252, 596, -1), (772, 596, 1)]:
        d.line([(sx, sy), (sx + flip * 30, sy - 18)], fill=(255, 244, 220, 200), width=8)
        d.line([(sx, sy + 30), (sx + flip * 34, sy + 24)], fill=(255, 244, 220, 160), width=8)

    # Steam curls, one small heart-shaped puff, and flour clouds at the feet.
    steam_curl(d, 340, 132, 0.95)
    steam_curl(d, 660, 168, 0.8)
    hx, hy = 512, 92
    d.ellipse([hx - 30, hy - 22, hx + 2, hy + 12], fill=(255, 250, 240, 225))
    d.ellipse([hx - 2, hy - 22, hx + 30, hy + 12], fill=(255, 250, 240, 225))
    d.polygon([(hx - 27, hy + 2), (hx + 27, hy + 2), (hx, hy + 40)],
              fill=(255, 250, 240, 225))
    puff(img, 272, 862, 38, alpha=110)
    puff(img, 752, 856, 40, alpha=110)
    puff(img, 512, 948, 46, alpha=90)
    d = ImageDraw.Draw(img, "RGBA")

    # Warm vignette for a cosy film feel.
    vignette = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    vd.ellipse([-260, -200, W + 260, H + 240], fill=(255, 255, 255, 0))
    soft_ellipse(img, [-320, -280, 240, 360], (150, 70, 36, 55), blur=90)
    soft_ellipse(img, [790, -280, 1350, 360], (150, 70, 36, 55), blur=90)
    soft_ellipse(img, [-320, 760, 260, 1300], (120, 56, 30, 70), blur=90)
    soft_ellipse(img, [770, 760, 1350, 1300], (120, 56, 30, 70), blur=90)

    out = img.convert("RGB")
    try:
        os.makedirs("/output", exist_ok=True)
        out.save("/output/entry.png", optimize=True)
    except OSError:
        pass
    out.save("entry.png", optimize=True)
    print("saved entry.png", out.size, os.path.getsize("entry.png"), "bytes")


if __name__ == "__main__":
    main()
