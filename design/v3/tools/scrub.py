"""Strip metadata from the site's assets without touching a single pixel.

Everything here rewrites the container only. No image is re-encoded, so there
is no quality loss and the pixels come out byte for byte the same.
"""
import os, struct, sys

ASSETS = sys.argv[1]
DRY = "--write" not in sys.argv

# ── JPEG ─────────────────────────────────────────────────────────────────
# Drop EXIF and XMP (APP1), the Photoshop block that carries IPTC and the
# edit history (APP13), and any free-text comment (COM). Keep JFIF (APP0),
# the colour profile (APP2) and the Adobe colour-transform flag (APP14), or
# the picture can come back looking different.
JPEG_DROP = {0xE1, 0xED, 0xFE}


def scrub_jpeg(raw):
    if raw[:2] != b"\xff\xd8":
        return raw, []
    out, dropped, i = bytearray(b"\xff\xd8"), [], 2
    while i < len(raw) - 1:
        if raw[i] != 0xFF:
            out += raw[i:]
            break
        marker = raw[i + 1]
        if marker == 0xDA:                       # image data starts; copy the rest
            out += raw[i:]
            break
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            out += raw[i:i + 2]
            i += 2
            continue
        seg_len = struct.unpack(">H", raw[i + 2:i + 4])[0]
        if marker in JPEG_DROP:
            dropped.append(f"APP{marker - 0xE0}" if 0xE0 <= marker <= 0xEF else "COM")
        else:
            out += raw[i:i + 2 + seg_len]
        i += 2 + seg_len
    return bytes(out), dropped


# ── PNG ──────────────────────────────────────────────────────────────────
# Keep what the renderer needs, drop every text, timestamp and EXIF chunk.
PNG_KEEP = {b"IHDR", b"PLTE", b"tRNS", b"gAMA", b"cHRM", b"sRGB", b"iCCP",
            b"bKGD", b"pHYs", b"sBIT", b"IDAT", b"IEND",
            b"acTL", b"fcTL", b"fdAT"}


def scrub_png(raw):
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        return raw, []
    out, dropped, i = bytearray(raw[:8]), [], 8
    while i < len(raw):
        length = struct.unpack(">I", raw[i:i + 4])[0]
        kind = raw[i + 4:i + 8]
        chunk = raw[i:i + 12 + length]
        if kind in PNG_KEEP:
            out += chunk
        else:
            dropped.append(kind.decode("latin1"))
        i += 12 + length
        if kind == b"IEND":
            break
    return bytes(out), dropped


# ── WebP ─────────────────────────────────────────────────────────────────
def scrub_webp(raw):
    if raw[:4] != b"RIFF" or raw[8:12] != b"WEBP":
        return raw, []
    body, dropped, i = bytearray(), [], 12
    while i < len(raw) - 7:
        kind = raw[i:i + 4]
        size = struct.unpack("<I", raw[i + 4:i + 8])[0]
        padded = size + (size & 1)
        if kind in (b"EXIF", b"XMP "):
            dropped.append(kind.decode("latin1").strip())
        else:
            body += raw[i:i + 8 + padded]
        i += 8 + padded
    out = b"RIFF" + struct.pack("<I", len(body) + 4) + b"WEBP" + bytes(body)
    return out, dropped


HANDLERS = {".jpg": scrub_jpeg, ".jpeg": scrub_jpeg, ".png": scrub_png, ".webp": scrub_webp}

total = 0
for name in sorted(os.listdir(ASSETS)):
    ext = os.path.splitext(name)[1].lower()
    if ext not in HANDLERS:
        continue
    path = os.path.join(ASSETS, name)
    raw = open(path, "rb").read()
    out, dropped = HANDLERS[ext](raw)
    saved = len(raw) - len(out)
    if dropped:
        total += 1
        print(f"  {name:28} dropped {', '.join(dropped)}  ({saved} bytes)")
        if not DRY:
            open(path, "wb").write(out)
    else:
        print(f"  {name:28} already clean")
print(f"\n{total} files carried metadata{'' if DRY else ' and have been rewritten'}"
      f"{'  (dry run, pass --write to apply)' if DRY else ''}")
