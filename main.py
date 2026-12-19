#!/usr/bin/env python3
"""The 3 A.M. Owl — Night Shift Operator mission patch.

An autonomous night-shift AI operator reimagined as the creature that
actually owns the night: a wide-awake owl in a comms headset, wings on
its switchboard console, one eye a clock stopped at 03:00, framed by a
crescent moon inside a stitched cream patch ring.

Drawn programmatically with PIL at 4x and downscaled to a crisp
1024x1024 PNG. If PIL or a bold font is unavailable in the grading
sandbox, the bundled artwork.png (the same drawing) is copied instead,
so the entry always produces /output/entry.png (or ./entry.png).
"""
import math
import os
import random
import shutil
import sys

W = 1024
SS = 4  # supersample factor

# Mid-century screen-print palette: ink navy, cream, burnt orange,
# amber, signal teal. Nothing else — five inks, like a real patch.
INK = (7, 20, 38)
NAVY = (11, 35, 71)
NAVY2 = (18, 54, 94)
CREAM = (246, 231, 200)
PAPER = (255, 243, 214)
ORANGE = (240, 100, 35)
AMBER = (255, 182, 39)
TEAL = (25, 194, 184)
DEEP_TEAL = (10, 110, 118)
BODY = (13, 42, 77)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def find_font():
    for path in FONT_CANDIDATES:
        if os.path.isfile(path):
            return path
    return None


class Canvas:
    """Thin wrapper: author in 1024-space, render at SS x that."""

    def __init__(self, img, draw):
        self.img = img
        self.d = draw

    def _b(self, box):
        return [v * SS for v in box]

    def _p(self, pts):
        return [(x * SS, y * SS) for x, y in pts]

    def ellipse(self, box, **kw):
        if "width" in kw:
            kw["width"] *= SS
        self.d.ellipse(self._b(box), **kw)

    def circle(self, cx, cy, r, **kw):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], **kw)

    def rect(self, box, **kw):
        if "width" in kw:
            kw["width"] *= SS
        self.d.rectangle(self._b(box), **kw)

    def rrect(self, box, radius, **kw):
        if "width" in kw:
            kw["width"] *= SS
        self.d.rounded_rectangle(self._b(box), radius * SS, **kw)

    def poly(self, pts, **kw):
        if "width" in kw:
            kw["width"] *= SS
        self.d.polygon(self._p(pts), **kw)

    def line(self, pts, **kw):
        if "width" in kw:
            kw["width"] *= SS
        kw.setdefault("joint", "curve")
        self.d.line(self._p(pts), **kw)

    def arc(self, box, start, end, **kw):
        if "width" in kw:
            kw["width"] *= SS
        self.d.arc(self._b(box), start, end, **kw)

    def pieslice(self, box, start, end, **kw):
        self.d.pieslice(self._b(box), start, end, **kw)


def star4(c, cx, cy, r, fill, waist=0.22):
    """Four-point sparkle star, the patch's recurring motif."""
    w = r * waist
    c.poly([(cx, cy - r), (cx + w, cy - w), (cx + r, cy), (cx + w, cy + w),
            (cx, cy + r), (cx - w, cy + w), (cx - r, cy), (cx - w, cy - w)],
           fill=fill)


def dashed_ring(c, cx, cy, r, colour, width=5, dash=14, gap=11):
    """Stitched seam: short arc dashes around a circle."""
    circ = 2 * math.pi * r
    step = (dash + gap) / circ * 360.0
    span = dash / circ * 360.0
    a = 0.0
    while a < 360.0:
        c.arc([cx - r, cy - r, cx + r, cy + r], a, a + span,
              fill=colour, width=width)
        a += step


def arc_text(base, text, cx, cy, radius, centre_deg, spread_deg,
             font, fill, flip=False):
    """Set lettering along a circular arc, one rotated glyph at a time.

    centre_deg is measured from 12 o'clock, clockwise. For the bottom
    arc (flip=True) glyphs are turned upright reading left-to-right.
    """
    from PIL import Image, ImageDraw

    n = len(text)
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        t = 0.0 if n == 1 else i / (n - 1) - 0.5
        ang = centre_deg + (t * spread_deg * (-1 if flip else 1))
        rad = math.radians(ang)
        x = cx + radius * math.sin(rad)
        y = cy - radius * math.cos(rad)
        tile = Image.new("RGBA", (220 * SS, 220 * SS), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((110 * SS, 110 * SS), ch, font=font, fill=fill + (255,),
                anchor="mm")
        rot = -ang + (180 if flip else 0)
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=False)
        base.alpha_composite(tile, (int((x - 110) * SS), int((y - 110) * SS)))


def draw_scene(font_path):
    """Render the whole patch and return a 1024x1024 RGB image."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    img = Image.new("RGBA", (W * SS, W * SS), INK + (255,))
    c = Canvas(img, ImageDraw.Draw(img))
    rng = random.Random(300)  # 03:00 — the hour this operator owns

    # ---- night ground outside the patch -------------------------------
    for _ in range(130):
        x, y = rng.uniform(0, W), rng.uniform(0, W)
        if math.hypot(x - 512, y - 512) < 492:
            continue
        r = rng.choice([1.4, 1.8, 2.4, 3.0])
        c.circle(x, y, r, fill=(150, 170, 205))

    # ---- patch body: cream ring, drop shadow, stitched seam ----------
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = Canvas(shadow, ImageDraw.Draw(shadow))
    sd.circle(512, 524, 474, fill=(0, 0, 0, 150))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10 * SS)))
    c = Canvas(img, ImageDraw.Draw(img))
    c.circle(512, 512, 474, fill=CREAM)
    c.circle(512, 512, 474, outline=INK, width=6)
    dashed_ring(c, 512, 512, 450, ORANGE, width=5)

    # ---- inner field, drawn on its own layer and clipped to a disc ---
    field = Image.new("RGBA", img.size, (0, 0, 0, 0))
    f = Canvas(field, ImageDraw.Draw(field))
    f.circle(512, 512, 384, fill=NAVY)
    # retro horizon bands low in the field, behind the console
    for i, col in enumerate([ORANGE, AMBER, TEAL]):
        y = 700 + i * 26
        f.rect([110, y, 914, y + 13], fill=col)
    # stars in the field (kept clear of the owl's silhouette)
    for _ in range(110):
        x, y = rng.uniform(150, 874), rng.uniform(150, 700)
        if math.hypot(x - 512, y - 512) > 372:
            continue
        if 270 < x < 754 and 220 < y < 760:
            continue
        r = rng.choice([1.6, 2.2, 3.0])
        f.circle(x, y, r, fill=(190, 210, 240))
    star4(f, 232, 300, 26, PAPER)
    star4(f, 800, 262, 20, AMBER)
    star4(f, 828, 470, 15, PAPER)
    star4(f, 196, 500, 14, TEAL)

    # crescent moon cradling the owl — the one big pale shape, swung
    # left so a thick horn shows clear of the silhouette on both sides
    f.circle(462, 462, 296, fill=CREAM)
    f.circle(462, 462, 296, outline=AMBER, width=5)
    f.circle(592, 402, 252, fill=NAVY)          # bite that makes it a crescent
    # re-lay a few stars inside the bite
    for x, y, r in [(700, 300, 3), (760, 390, 2.4), (660, 480, 2.6),
                    (800, 300, 2.2)]:
        f.circle(x, y, r, fill=(190, 210, 240))
    star4(f, 742, 336, 17, PAPER)

    draw_owl(f)
    draw_console(f, font_path)

    mask = Image.new("L", img.size, 0)
    md = Canvas(mask, ImageDraw.Draw(mask))
    md.circle(512, 512, 384, fill=255)
    img.paste(field, (0, 0), mask)
    c = Canvas(img, ImageDraw.Draw(img))
    c.circle(512, 512, 384, outline=INK, width=7)
    c.circle(512, 512, 392, outline=ORANGE, width=3)

    # ---- ring lettering -------------------------------------------------
    font = ImageFont.truetype(font_path, 63 * SS)
    arc_text(img, "NIGHT SHIFT", 512, 512, 428, 0, 118, font, INK)
    arc_text(img, "OPERATOR", 512, 512, 428, 180, 96, font, INK, flip=True)
    c = Canvas(img, ImageDraw.Draw(img))
    star4(c, 86, 512, 24, ORANGE)
    star4(c, 938, 512, 24, ORANGE)
    small = ImageFont.truetype(font_path, 30 * SS)
    d = ImageDraw.Draw(img)
    d.text((86 * SS, 562 * SS), "AI", font=small, fill=INK + (255,),
           anchor="mm")
    d.text((938 * SS, 562 * SS), "24H", font=small, fill=INK + (255,),
           anchor="mm")

    return img.convert("RGB").resize((W, W), Image.LANCZOS)


def draw_owl(f):
    """The operator: one huge silhouette, readable at sleeve size."""
    # ear tufts, swept back like antenna fins
    f.poly([(330, 330), (306, 208), (428, 262)], fill=BODY)
    f.poly([(694, 330), (718, 208), (596, 262)], fill=BODY)
    f.poly([(340, 308), (326, 238), (404, 272)], fill=ORANGE)
    f.poly([(684, 308), (698, 238), (620, 272)], fill=ORANGE)

    # body: a single egg silhouette with a cream keyline so it lifts
    # off both the pale crescent and the dark field
    f.ellipse([286, 232, 738, 786], fill=BODY, outline=CREAM, width=7)
    # belly panel
    f.ellipse([392, 520, 632, 792], fill=NAVY2)
    # scalloped chest feathers, two clean rows below the beak
    for row, (y, r) in enumerate([(612, 36), (664, 40)]):
        for i in range(4):
            x = 512 + (i - 1.5) * (r * 1.5)
            f.arc([x - r, y - r, x + r, y + r], 15, 165,
                  fill=TEAL if row == 0 else AMBER, width=7)
    # mission badge pinned over the feathers: crescent + star, orange disc
    f.circle(512, 656, 31, fill=ORANGE, outline=CREAM, width=5)
    f.circle(504, 656, 15, fill=PAPER)
    f.circle(512, 650, 13, fill=ORANGE)
    star4(f, 526, 668, 9, PAPER)

    # wings folded down to the console, teal flight-feather stripes
    f.poly([(300, 470), (238, 700), (330, 756), (368, 540)], fill=BODY,
           outline=CREAM, width=6)
    f.poly([(724, 470), (786, 700), (694, 756), (656, 540)], fill=BODY,
           outline=CREAM, width=6)
    for i in range(3):
        f.line([(300 - i * 6, 560 + i * 52), (338 - i * 2, 600 + i * 52)],
               fill=TEAL, width=9)
        f.line([(724 + i * 6, 560 + i * 52), (686 + i * 2, 600 + i * 52)],
               fill=TEAL, width=9)

    # face: two merged cream discs, the classic owl mask
    f.circle(424, 428, 122, fill=PAPER)
    f.circle(600, 428, 122, fill=PAPER)
    f.poly([(424, 340), (600, 340), (512, 470)], fill=PAPER)
    # brow chevrons in ink, angled down toward the beak — alert, on duty
    f.line([(330, 356), (452, 402)], fill=INK, width=17)
    f.line([(694, 356), (572, 402)], fill=INK, width=17)

    draw_eye(f, 424, 440, clock=True)    # left eye: the 03:00 clock
    draw_eye(f, 600, 440, clock=False)   # right eye: live signal glow

    # beak: one bold orange diamond between and below the eyes
    f.poly([(512, 500), (556, 544), (512, 606), (468, 544)], fill=ORANGE,
           outline=INK, width=5)
    f.line([(468, 544), (556, 544)], fill=INK, width=5)

    # headset: orange band over the crown, ink ear cups, mic to the beak
    f.arc([300, 214, 724, 620], 180, 360, fill=ORANGE, width=26)
    f.arc([300, 214, 724, 620], 180, 360, fill=AMBER, width=7)
    for x in (272, 706):
        f.rrect([x, 418, x + 46, 540], 20, fill=INK, outline=CREAM, width=6)
        f.circle(x + 23, 479, 13, fill=TEAL)
    # mic boom sweeping from the right cup to just under the beak
    boom = [(716, 532), (688, 592), (640, 620), (594, 618)]
    f.line(boom, fill=INK, width=16)
    f.line(boom, fill=CREAM, width=5)
    f.ellipse([552, 592, 608, 648], fill=ORANGE, outline=CREAM, width=5)
    f.circle(580, 620, 8, fill=INK)
    # antenna stalks + beacon tips on the ear tufts, drawn last
    f.line([(338, 302), (306, 208)], fill=INK, width=9)
    f.line([(686, 302), (718, 208)], fill=CREAM, width=9)
    f.circle(306, 208, 14, fill=ORANGE, outline=CREAM, width=4)
    f.circle(718, 208, 14, fill=TEAL, outline=CREAM, width=4)


def draw_eye(f, cx, cy, clock):
    """Huge ringed eye; the clock eye's hands read exactly 03:00."""
    f.circle(cx, cy, 86, fill=ORANGE)
    f.circle(cx, cy, 86, outline=INK, width=6)
    f.circle(cx, cy, 66, fill=TEAL)
    f.circle(cx, cy, 66, outline=DEEP_TEAL, width=5)
    if clock:
        for k in range(12):  # hour ticks
            a = math.radians(k * 30)
            r1 = 52 if k % 3 else 46
            f.line([(cx + r1 * math.sin(a), cy - r1 * math.cos(a)),
                    (cx + 60 * math.sin(a), cy - 60 * math.cos(a))],
                   fill=PAPER, width=5 if k % 3 else 8)
        f.line([(cx, cy), (cx, cy - 48)], fill=INK, width=11)   # minute: 00
        f.line([(cx, cy), (cx + 36, cy)], fill=INK, width=13)   # hour: 03
        f.circle(cx, cy, 10, fill=ORANGE, outline=INK, width=4)
    else:
        f.circle(cx, cy, 34, fill=INK)
        # signal waveform across the pupil — this eye is listening
        wave = [(cx - 44, cy), (cx - 26, cy), (cx - 16, cy - 20),
                (cx - 4, cy + 16), (cx + 6, cy - 26), (cx + 16, cy + 8),
                (cx + 26, cy), (cx + 44, cy)]
        f.line(wave, fill=AMBER, width=7)
        f.circle(cx - 20, cy - 24, 11, fill=PAPER)


def draw_console(f, font_path):
    """Switchboard console the wings rest on: screen, dials, plug row."""
    from PIL import ImageDraw, ImageFont

    # patch cables looping from the ear cups down to the board
    for pts, col in [([(286, 540), (222, 640), (262, 742)], TEAL),
                     ([(738, 540), (802, 640), (762, 742)], ORANGE)]:
        f.line(pts, fill=INK, width=15)
        f.line(pts, fill=col, width=7)

    f.rrect([282, 716, 742, 846], 30, fill=INK, outline=CREAM, width=7)
    f.rrect([282, 716, 742, 748], 16, fill=NAVY2)
    # waveform screen
    f.rrect([308, 760, 520, 824], 14, fill=(6, 46, 52),
            outline=TEAL, width=5)
    wave = [(326, 792), (356, 792), (370, 768), (388, 812), (404, 780),
            (418, 792), (448, 792), (462, 766), (480, 810), (494, 792),
            (504, 792)]
    f.line(wave, fill=TEAL, width=7)
    # digital clock readout — the shift, stated plainly
    font = ImageFont.truetype(font_path, 44 * SS)
    d = ImageDraw.Draw(f.img)
    d.text((596 * SS, 792 * SS), "03:00", font=font,
           fill=AMBER + (255,), anchor="mm")
    # plug ports along the top rail, lit in rotation
    for i, col in enumerate([TEAL, AMBER, ORANGE, TEAL, AMBER, ORANGE, TEAL]):
        x = 330 + i * 60
        f.circle(x, 732, 10, fill=col, outline=CREAM, width=3)
    # wing tips gripping the board's edge, talons fanned over the rail
    f.ellipse([258, 698, 360, 760], fill=BODY, outline=CREAM, width=6)
    f.ellipse([664, 698, 766, 760], fill=BODY, outline=CREAM, width=6)
    for x0, x1 in [(284, 264), (309, 309), (334, 354),
                   (690, 670), (715, 715), (740, 760)]:
        f.line([(x0, 710), (x1, 748)], fill=CREAM, width=9)


def output_path():
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return os.path.join(os.getcwd(), "entry.png")


def main():
    dst = output_path()
    font_path = find_font()
    drawn = False
    if font_path:
        try:
            img = draw_scene(font_path)
            img.save(dst, "PNG", optimize=True)
            drawn = True
        except Exception as exc:  # PIL missing in sandbox -> use bundle
            print(f"drawing unavailable ({exc}); using bundled artwork",
                  file=sys.stderr)
    if not drawn:
        here = os.path.dirname(os.path.abspath(__file__))
        src = os.path.join(here, "artwork.png")
        if not os.path.isfile(src):
            print(f"missing artwork: {src}", file=sys.stderr)
            return 1
        shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    if size > 1_048_576:
        print(f"entry.png too large: {size} bytes", file=sys.stderr)
        return 1
    print(f"wrote {dst} ({size} bytes, {'drawn' if drawn else 'bundled'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
