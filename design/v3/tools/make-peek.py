"""Cut the peek-a-boo head out of the mascot drawing.

    python design/v3/tools/make-peek.py

Reads site/assets/mascot.webp (Addie's drawing) and writes
site/assets/mascot-peek.webp: the head and a stub of neck, tilted so the
bird leans in from the left edge of the screen with his head cocked.

The neck is cut on a slant and the head turned 45 degrees clockwise, which
stands the cut up straight. That cut is the image's left edge, so when the
head is all the way in, the neck runs off the side of the screen and the cut
is never seen.

Nothing is mirrored: the cap says "Quick Lube" and has to stay readable.
Peeking from the right edge needs a left-facing drawing with the lettering
drawn the right way round. Until then he only peeks from the left.

Run it again if the drawing changes. The numbers below are positions on the
900 x 699 drawing and would need checking against a new one.
"""
import pathlib
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "site" / "assets" / "mascot.webp"
OUT = ROOT / "site" / "assets" / "mascot-peek.webp"

# The cut across the neck, upper-left end to lower-right end. Left of it is
# the oil jug, below it the shirt collar.
CUT_A, CUT_B = (573, 237), (627, 291)
# Everything kept: the crest, cap, face and beak, down to that cut. The
# outline stays clear of the jug (left), the shirt and the thumb (below).
KEEP = [(505, 0), (860, 0), (860, 250), (700, 270), CUT_B, CUT_A, (CUT_A[0], 205), (505, 205)]
TILT = 45          # degrees clockwise; the cut slopes 45 degrees, so this stands it upright
EDGE_TRIM = 2      # rotation softens the cut by a pixel or two; trim it so the neck meets the edge solid

src = Image.open(SRC).convert("RGBA")
mask = Image.new("L", src.size, 0)
ImageDraw.Draw(mask).polygon(KEEP, fill=255)
head = src.copy()
head.putalpha(Image.composite(src.getchannel("A"), Image.new("L", src.size, 0), mask))

# Turn about the middle of the cut, on a canvas big enough to lose nothing.
cx, cy = (CUT_A[0] + CUT_B[0]) / 2, (CUT_A[1] + CUT_B[1]) / 2
size = 1000
canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
canvas.paste(head, (round(size / 2 - cx), round(size / 2 - cy)), head)
turned = canvas.rotate(-TILT, resample=Image.BICUBIC, center=(size / 2, size / 2))

# The cut now stands upright through the middle of the canvas. Nothing that
# was kept lies left of it, so the image starts there.
box = turned.getbbox()
out = turned.crop((size // 2 + EDGE_TRIM, box[1], box[2], box[3]))

# Where the neck meets the left edge, as a share of the height. The page
# turns the head about this point, so the neck stays put at the edge.
col = [out.getpixel((0, y))[3] for y in range(out.height)]
solid = [y for y, a in enumerate(col) if a > 200]
neck = (solid[0] + solid[-1]) / 2 / out.height if solid else 0.5

out.save(OUT, "WEBP", quality=90, method=6)
print(f"{OUT.relative_to(ROOT)}: {out.width} x {out.height}, "
      f"{OUT.stat().st_size // 1024} KB, neck at {neck:.1%} of the height "
      f"(rows {solid[0]}-{solid[-1]})")
