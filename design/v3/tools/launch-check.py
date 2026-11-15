"""Refuse to call a build ready unless it is the build it claims to be.

The review copy and the launch copy differ by one word in the page head, and
nothing on screen shows which one is deployed. Put the review copy on the real
domain and the site looks perfect while telling every search engine to stay
away. Nobody would notice for weeks. This is the check that notices.

    python design/v3/tools/launch-check.py site --expect staging
    python design/v3/tools/launch-check.py site --expect launch
    python design/v3/tools/launch-check.py site --expect launch --live https://perfect10quicklube.com

It also holds the rules that are easy to break by accident later: nothing in
the files that says where they came from, nothing loaded from a company that
is not on the list, and the previous owner's address nowhere at all.
"""
import base64, hashlib, json, pathlib, re, struct, sys, time, urllib.error, urllib.request

OUT = pathlib.Path(sys.argv[1])
args = sys.argv[2:]
if "--expect" not in args:
    sys.exit("say --expect staging or --expect launch")
MODE = args[args.index("--expect") + 1]
LIVE = args[args.index("--live") + 1].rstrip("/") if "--live" in args else None
if MODE not in ("staging", "launch"):
    sys.exit("--expect takes staging or launch")

SITE = "https://perfect10quicklube.com"
PHONE_DIGITS = "17637835700"
# Hyphenated, it is the previous owner's site. Built from two halves so this
# file does not trip its own check.
OLD_OWNER = "perfect10" + "-quicklube"
# Every outside address a page may name. A new one means someone added a
# company to the site, and the privacy page has to hear about it first.
HOSTS = {"perfect10quicklube.com", "fonts.googleapis.com", "fonts.gstatic.com", "www.google.com",
         "share.google", "www.facebook.com", "www.yelp.com", "policies.google.com", "schema.org"}
LISTED = {"index.html": "/", "privacy.html": "/privacy", "accessibility.html": "/accessibility"}

results = []


def check(ok, what, detail=""):
    results.append((bool(ok), what, detail))


pages = {p.name: p.read_text(encoding="utf-8") for p in sorted(OUT.glob("*.html"))}
every_page = "".join(pages.values())
ROBOTS = re.compile(r'<meta name="robots" content="([^"]*)">')
CANON = re.compile(r'<link rel="canonical" href="([^"]*)">')

# ---- 1. Is this the build it claims to be? ------------------------------
for name, path in LISTED.items():
    robots = ROBOTS.findall(pages[name])
    canon = CANON.findall(pages[name])
    if MODE == "launch":
        check(len(robots) == 1 and robots[0].startswith("index, follow"),
              f"{name} asks to be indexed", f"robots = {robots}")
        check(canon == [SITE + path], f"{name} names its real address", f"canonical = {canon}")
    else:
        check(len(robots) == 1 and "noindex" in robots[0], f"{name} stays out of search", f"robots = {robots}")
        check(not canon, f"{name} names no canonical address", f"canonical = {canon}")
check("noindex" in "".join(ROBOTS.findall(pages["404.html"])) and not CANON.findall(pages["404.html"]),
      "the not-found page is never indexed")

# ---- 2. What search engines are told outside the pages ------------------
robots_txt = (OUT / "robots.txt").read_text(encoding="utf-8")
check(not re.search(r"^Disallow:[ \t]*/[ \t]*$", robots_txt, re.M | re.I), "robots.txt blocks nothing")
check(f"Sitemap: {SITE}/sitemap.xml" in robots_txt, "robots.txt points at the sitemap on the real domain")
locs = re.findall(r"<loc>([^<]*)</loc>", (OUT / "sitemap.xml").read_text(encoding="utf-8"))
check(sorted(locs) == sorted(SITE + p for p in LISTED.values()),
      "the sitemap lists exactly the indexable pages", str(locs))

headers = (OUT / "_headers").read_text(encoding="utf-8")
block, stray = None, []
for line in headers.splitlines():
    if not line.strip() or line.lstrip().startswith("#"):
        continue
    if not line.startswith((" ", "\t")):
        block = line.strip()
    elif line.strip().lower().startswith("x-robots-tag") and not re.search(r"[.](pages|workers)[.]dev/", block or ""):
        stray.append(block)
check(not stray, "only preview addresses carry a noindex header", f"also on {stray}")
for need in ("Content-Security-Policy", "X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy",
             "Permissions-Policy", "Strict-Transport-Security", "Cross-Origin-Opener-Policy"):
    check(re.search(rf"^[ \t]+{need}:", headers, re.M), f"security header set: {need}")

# ---- 3. The script policy matches the scripts ---------------------------
SCRIPT = re.compile(r"<script(?![^>]*[ ]src=)(?![^>]*ld[+]json)[^>]*>(.*?)</script>", re.S)
want = {"'sha256-" + base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode() + "'"
        for text in pages.values() for body in SCRIPT.findall(text)}
have = set(re.findall(r"'sha256-[^']+'", headers))
check(want == have, "every inline script is named in the policy, and nothing else is",
      f"{len(want - have)} unlisted, {len(have - want)} stale")
check("'unsafe-inline'" not in re.search(r"script-src [^;]+;", headers).group(0),
      "no script may run unless it is named")
check(not re.findall(r"<script[^>]*[ ]src=", every_page), "no script is loaded from a file or another site")

# ---- 4. Nothing that should not be public -------------------------------
texts = dict(pages)
for extra in ("robots.txt", "sitemap.xml", "_headers"):
    texts[extra] = (OUT / extra).read_text(encoding="utf-8")
everything = "\n".join(texts.values())
check(OLD_OWNER not in everything.lower(), "the previous owner's address appears nowhere")
check("<!--" not in every_page, "no working notes left in the page source")
inline = "".join(re.findall(r"<style.*?</style>|<script(?![^>]*ld[+]json).*?</script>", every_page, re.S))
check("/*" not in inline, "no working notes left in the styles or scripts")
check(chr(0x2014) not in every_page, "no em dashes")
local = re.compile(r"[A-Za-z]:[/" + chr(92) * 2 + r"]Users|/Users/[a-z]|/home/[a-z]|localhost|127[.]0[.]0[.]1")
check(not local.search(everything), "no file paths or local addresses")
check(not re.findall(r"[A-Za-z0-9.+-]+@[A-Za-z0-9-]+[.][a-z]{2,}", every_page), "no email addresses in the pages")
hosts = set(re.findall(r"https?://([A-Za-z0-9.-]+)", every_page))
check(hosts <= HOSTS, "no outside company beyond the known list", f"new: {sorted(hosts - HOSTS)}")
blank = re.findall(r'<a [^>]*target="_blank"[^>]*>', every_page)
check(all("noopener" in a for a in blank), "links that open a new tab cannot reach back into this one")

# ---- 5. Files: all present, none spare, none carrying a history ---------
used = set(re.findall(r"assets/([A-Za-z0-9._-]+)", everything))
on_disk = {p.name for p in (OUT / "assets").iterdir() if p.is_file()}
check(used <= on_disk, "every file a page asks for exists", f"missing: {sorted(used - on_disk)}")
check(on_disk <= used, "no file is published that no page uses", f"spare: {sorted(on_disk - used)}")


def baggage(path):
    """The parts of a media file that describe where it has been."""
    b, ext, found = path.read_bytes(), path.suffix.lower(), []
    if ext in (".jpg", ".jpeg"):
        i = 2
        while i + 4 <= len(b) and b[i] == 0xFF and b[i + 1] != 0xDA:
            n = struct.unpack(">H", b[i + 2:i + 4])[0]
            if b[i + 1] in (0xE1, 0xED, 0xEB, 0xFE):
                found.append("comment" if b[i + 1] == 0xFE else f"APP{b[i + 1] - 0xE0}")
            i += 2 + n
    elif ext == ".png":
        i = 8
        while i + 8 <= len(b):
            n, kind = struct.unpack(">I", b[i:i + 4])[0], b[i + 4:i + 8]
            if kind in (b"tEXt", b"iTXt", b"zTXt", b"eXIf", b"tIME", b"caBX"):
                found.append(kind.decode())
            i += 12 + n
    elif ext == ".webp":
        i = 12
        while i + 8 <= len(b):
            n, kind = struct.unpack("<I", b[i + 4:i + 8])[0], b[i:i + 4]
            if kind in (b"EXIF", b"XMP "):
                found.append(kind.decode().strip())
            i += 8 + n + (n & 1)
    elif ext == ".mp4":
        marks = (bytes([0xA9]) + b"xyz", bytes([0xA9]) + b"too", bytes([0xA9]) + b"mak",
                 bytes([0xA9]) + b"mod", b"com.apple.quicktime", b"com.android")
        found = [m.decode("latin1") for m in marks if m in b]
    return found


loaded = {p.name: baggage(p) for p in (OUT / "assets").iterdir() if p.is_file()}
loaded = {k: v for k, v in loaded.items() if v}
check(not loaded, "no photo, logo or video carries camera, location or editing data", str(loaded))

# ---- 6. Name, address and phone say the same thing everywhere ------------
tels = set(re.findall(r'href="tel:[+]?([0-9]+)"', every_page))
check(tels == {PHONE_DIGITS}, "every phone link dials the same number", str(tels))
ld = json.loads(re.search(r'<script type="application/ld[+]json">(.*?)</script>', pages["index.html"], re.S).group(1))
shop = next(n for n in ld["@graph"] if n["@type"] == "AutoRepair")
check(re.sub(r"[^0-9]", "", shop["telephone"]) == PHONE_DIGITS, "the structured data carries the same number")
check(all(shop["address"]["streetAddress"] in t for t in pages.values()), "the street address is on every page")
title = re.search(r"<title>(.*?)</title>", pages["index.html"]).group(1)
desc = re.search(r'<meta name="description" content="([^"]*)">', pages["index.html"]).group(1)
check(len(title) <= 65, f"the title fits a search result ({len(title)} characters)")
check(70 <= len(desc) <= 160, f"the description fits a search result ({len(desc)} characters)")

# ---- 7. What is actually being served -----------------------------------
if LIVE:
    real = LIVE.startswith(SITE)
    for name, path in list(LISTED.items()) + [("404.html", "/no-such-page")]:
        seen = set()
        for _ in range(3):                     # the edge can hand out an old copy, so ask three times
            req = urllib.request.Request(f"{LIVE}{path}?check={time.time_ns()}", headers={"User-Agent": "launch-check"})
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    body, head, status = r.read().decode("utf-8", "replace"), r.headers, r.status
            except urllib.error.HTTPError as e:
                body, head, status = e.read().decode("utf-8", "replace"), e.headers, e.code
            seen.add((status, tuple(ROBOTS.findall(body)), tuple(CANON.findall(body)),
                      head.get("X-Robots-Tag") or "",
                      bool(head.get("Content-Security-Policy") and head.get("Strict-Transport-Security"))))
            time.sleep(.4)
        check(len(seen) == 1, f"live {path}: three fetches agree", str(seen))
        status, robots, canon, tag, secure = sorted(seen)[0]
        if name == "404.html":
            check(status == 404, f"live {path}: answers 404", str(status))
            continue
        if MODE == "launch":
            check(robots and "noindex" not in robots[0] and canon == (SITE + path,),
                  f"live {path}: serving the launch copy", f"{robots} {canon}")
        else:
            check(robots and "noindex" in robots[0] and not canon,
                  f"live {path}: serving the review copy", f"{robots} {canon}")
        if real:
            check("noindex" not in tag, f"live {path}: no noindex header on the real domain", tag)
        else:
            check("noindex" in tag, f"live {path}: the preview address carries the noindex header", tag)
        check(secure, f"live {path}: security headers arrive")

failed = [r for r in results if not r[0]]
for ok, what, detail in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {what}" + (f"   [{detail}]" if detail and not ok else ""))
bar = "=" * 72
if failed:
    print(f"\n{bar}\n  NOT READY: {len(failed)} of {len(results)} checks failed. Do not deploy this build.\n{bar}")
    sys.exit(1)
if MODE == "launch":
    print(f"\n{bar}\n  LAUNCH BUILD. {len(results)} checks passed.\n"
          f"  Search engines are invited in. This is the copy for perfect10quicklube.com.\n{bar}")
else:
    print(f"\n{bar}\n  STAGING BUILD. {len(results)} checks passed.\n"
          f"  Hidden from search. Right for the pages.dev preview, WRONG for the real domain.\n{bar}")
