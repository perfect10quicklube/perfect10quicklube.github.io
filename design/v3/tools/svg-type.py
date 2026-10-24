"""SVG text carries its font in an attribute, so the stylesheet variables do
not reach it. Patch those attributes to match the type variant."""
import pathlib, sys

p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

swaps = [
    ('font-family="Figtree, sans-serif"', 'font-family="Inter, system-ui, sans-serif"', 5),
    # The condensed display face sets smaller, the script face larger.
    ('font-family="Shrikhand, serif" font-size="88"', 'font-family="Staatliches, Impact, sans-serif" font-size="96"', 1),
    ('font-family="Shrikhand, serif" font-size="30"', 'font-family="Yellowtail, cursive" font-size="32"', 1),
]
for old, new, n in swaps:
    if s.count(old) != n:
        sys.exit(f"expected {n} of {old!r}, found {s.count(old)}")
    s = s.replace(old, new)

p.write_text(s, encoding="utf-8")
print(f"patched {sum(n for _, _, n in swaps)} SVG font attributes")
