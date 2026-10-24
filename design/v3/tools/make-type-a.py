"""Build a type variant of concept C: Yellowtail script accent, Staatliches
display, Inter body. Stand-ins for Monarch Drive and American Purpose Casual
until the licensed files arrive. The original concept-c.html is untouched."""
import pathlib, re, sys

src = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])
s = src.read_text(encoding="utf-8")

def first(old, new):
    """Replace only the first match: later :root blocks are theme overrides."""
    global s
    i = s.index(old)
    s = s[:i] + new + s[i + len(old):]

def one(old, new):
    global s
    if s.count(old) != 1:
        sys.exit(f"expected 1 of {old[:60]!r}, found {s.count(old)}")
    s = s.replace(old, new)

# 1. Fonts: the stand-ins, with the real names noted for whoever opens this file.
one('<link href="https://fonts.googleapis.com/css2?family=Shrikhand&family=Figtree:wght@400;500;600;700;800&display=swap" rel="stylesheet">',
    '<!-- Stand-ins: Yellowtail for Monarch Drive, Staatliches for American Purpose\n'
    '     Casual. Swap both for the licensed files when they arrive. -->\n'
    '<link href="https://fonts.googleapis.com/css2?family=Yellowtail&family=Staatliches&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">')

# 2. One place to change the three faces later.
first(":root {", ':root {\n  --script: "Yellowtail", cursive;      /* stands in for Monarch Drive */\n'
    '  --display: "Staatliches", Impact, sans-serif;  /* stands in for American Purpose Casual */\n'
    '  --body: "Inter", system-ui, sans-serif;')

# 3. Point every rule at the variables.
s = re.sub(r'"Shrikhand",\s*(?:Georgia,\s*)?serif', "var(--display)", s)
s = re.sub(r'"Figtree",\s*(?:system-ui,\s*)?sans-serif', "var(--body)", s)

# 4. The script carries one phrase only, in red; the rest is condensed caps.
one('<h1><span>Three bays.</span><span class="r">Quality Products.</span><span>Fast Service.</span></h1>',
    '<h1><span class="script">Three bays.</span><span>Quality Products.</span><span>Fast Service.</span></h1>')

# 5. Fit-ups: Staatliches sets smaller and tighter than Shrikhand did, and the
#    script needs room for its descenders.
one("</style>", """
  /* ---- Type variant: fit-ups for the stand-in faces ---- */
  .hero h1 { font-size: clamp(46px, 6.1vw, 82px); line-height: 1.0; letter-spacing: .005em; }
  .hero h1 .script {
    font-family: var(--script); font-size: .92em; line-height: 1.5;
    color: var(--red); letter-spacing: 0; padding-bottom: .06em;
  }
  .h2 { font-size: clamp(40px, 5.7vw, 68px); line-height: 1.0; letter-spacing: .005em; }
  .menu-head b, .stats b { letter-spacing: .01em; }
  .cat h3, .ldr h3, .tx-cap h3, .am .why h3 { font-size: 27px; letter-spacing: .01em; }
  .price { font-size: 31px; letter-spacing: .01em; }
  .steps .badge { font-size: 29px; }
  .ph-img span { font-size: 24px; letter-spacing: .01em; }
  /* Numbers read badly in a condensed caps face (1 looks like I), so figures
     and prices use the body font. */
  .stats b, .steps .badge, .price, .cp .amt, .hours dd, .tx-steps button span { font-family: var(--body); font-weight: 800; letter-spacing: 0; }
  .stats b { font-size: clamp(30px, 3.4vw, 40px); }
  .cp .amt { font-size: 52px; }
  .price { font-size: 27px; }
  .steps .badge { font-size: 23px; }
  /* Inter sets a touch larger on screen than Figtree at the same size. */
  body { font-size: 17px; }
</style>""")

out.write_text(s, encoding="utf-8")
print(f"wrote {out.name}: {s.count('var(--display)')} display rules, {s.count('var(--body)')} body rules")
