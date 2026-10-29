"""Replace 'unsafe-inline' in the script policy with a hash of each script.

Without this, the policy allows any inline script on the page to run, which is
the one weak spot in it. With it, only these exact scripts may run and an
injected one cannot.

The hashes must match the scripts byte for byte, so this has to run after every
rebuild. It is the last step in the build for that reason.

    python design/v3/tools/harden-csp.py site
"""
import base64, hashlib, pathlib, re, sys

OUT = pathlib.Path(sys.argv[1])
SCRIPT = re.compile(r"<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>", re.S)
TYPE = re.compile(r"""\btype\s*=\s*["']?([^"'\s>]+)""", re.I)
# A script the browser never executes, such as the structured data block, is
# not covered by script-src. Hashing it would only churn the policy every time
# a price or an answer on the page changes.
RUNS = {"", "text/javascript", "application/javascript", "module",
        "text/ecmascript", "application/ecmascript"}


def executable(attrs):
    found = TYPE.search(attrs)
    return (found.group(1).lower() if found else "") in RUNS

hashes, pages = {}, 0
for page in sorted(OUT.glob("*.html")):
    # Text mode normalizes line endings to LF, which is what is served.
    text = page.read_text(encoding="utf-8")
    pages += 1
    for attrs, body in SCRIPT.findall(text):
        if not executable(attrs):
            continue
        digest = base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode()
        hashes.setdefault(f"'sha256-{digest}'", []).append(page.name)

if not hashes:
    sys.exit("no inline scripts found; refusing to write a policy that blocks everything")

headers = OUT / "_headers"
text = headers.read_text(encoding="utf-8")
old = re.search(r"script-src [^;]+;", text)
if not old:
    sys.exit("could not find the script-src rule in _headers")

new = "script-src 'self' " + " ".join(sorted(hashes)) + ";"
if old.group(0) == new:
    print(f"  already current: {len(hashes)} script hashes across {pages} pages")
else:
    headers.write_text(text.replace(old.group(0), new), encoding="utf-8")
    print(f"  script policy now names {len(hashes)} hashes instead of allowing any inline script")

for h, where in sorted(hashes.items()):
    print(f"    {h[1:-1]}  <- {', '.join(sorted(set(where)))}")
