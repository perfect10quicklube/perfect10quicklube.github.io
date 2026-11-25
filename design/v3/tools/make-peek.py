"""Cut the two peek-a-boo heads out of the mascot drawing.

    python design/v3/tools/make-peek.py

Reads site/assets/mascot.webp (Addie's drawing) and writes:

  mascot-peek.webp     for peeking in from the left edge. The neck is cut on
                       a slant and the head turned 45 degrees clockwise, which
                       stands the cut up straight. That cut is the image's left
                       edge, so the neck runs off the side of the screen.
  mascot-peek-up.webp  for rising from the bottom edge. His neck already runs
                       straight down, so it is cut level and nothing is turned.
                       The cut is the image's bottom edge.

Nothing is mirrored: the cap says "Quick Lube" and has to stay readable.
Peeking from the right edge needs a left-facing drawing with the lettering
drawn the right way round.

Run it again if the drawing changes. The numbers below are positions on the
900 x 699 drawing and would need checking against a new one. The script
prints where each neck meets its edge; the page turns each head about that
point (transform-origin in concept-c.html), so update it there if it moves.
"""
import pathlib
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "site" / "assets" / "mascot.webp"

src = Image.open(SRC).convert("RGBA")


def keep_only(poly):
    """The drawing with everything outside the outline made transparent."""
    mask = Image.new("L", src.size, 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    out = src.copy()
    out.putalpha(Image.composite(src.getchannel("A"), Image.new("L", src.size, 0), mask))
    return out


def solid_run(values):
    """First and last index of the fully drawn part of one edge of the image."""
    solid = [i for i, a in enumerate(values) if a > 200]
    return (solid[0], solid[-1]) if solid else (0, 0)


def save(img, name, note):
    path = ROOT / "site" / "assets" / name
    img.save(path, "WEBP", quality=90, method=6)
    print(f"{path.relative_to(ROOT)}: {img.width} x {img.height}, {path.stat().st_size // 1024} KB, {note}")


# ── From the side ────────────────────────────────────────────────────────
# The cut across the neck, upper-left end to lower-right end. Left of it is
# the oil jug, below it the shirt collar. The outline keeps the crest, cap,
# face and beak, and stays clear of the jug, the shirt and the thumb.
CUT_A, CUT_B = (573, 237), (627, 291)
KEEP = [(505, 0), (860, 0), (860, 250), (700, 270), CUT_B, CUT_A, (CUT_A[0], 205), (505, 205)]
TILT = 45          # degrees clockwise; the cut slopes 45 degrees, so this stands it upright
EDGE_TRIM = 2      # rotation softens the cut by a pixel or two; trim it so the neck meets the edge solid

head = keep_only(KEEP)
cx, cy = (CUT_A[0] + CUT_B[0]) / 2, (CUT_A[1] + CUT_B[1]) / 2
size = 1000
canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
canvas.paste(head, (round(size / 2 - cx), round(size / 2 - cy)), head)
turned = canvas.rotate(-TILT, resample=Image.BICUBIC, center=(size / 2, size / 2))
# The cut now stands upright through the middle of the canvas, and nothing
# that was kept lies left of it, so the image starts there.
box = turned.getbbox()
side = turned.crop((size // 2 + EDGE_TRIM, box[1], box[2], box[3]))
a, b = solid_run([side.getpixel((0, y))[3] for y in range(side.height)])
save(side, "mascot-peek.webp", f"neck meets the left edge at {(a + b) / 2 / side.height:.1%} of the height")

# ── From below ───────────────────────────────────────────────────────────
# Cut level across the neck at y=272. Any lower and the thumb reaches the
# bottom edge; the left side stops at x=571, just clear of the jug.
CUT_Y = 272
KEEP_UP = [(505, 0), (860, 0), (860, CUT_Y), (571, CUT_Y), (571, 205), (505, 205)]
up = keep_only(KEEP_UP).crop((0, 0, src.width, CUT_Y))
box = up.getbbox()
up = up.crop((box[0], box[1], box[2], CUT_Y))
a, b = solid_run([up.getpixel((x, up.height - 1))[3] for x in range(up.width)])
save(up, "mascot-peek-up.webp", f"neck meets the bottom edge at {(a + b) / 2 / up.width:.1%} of the width")
