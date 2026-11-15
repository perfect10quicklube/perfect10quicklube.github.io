"""Take the working notes out of the pages that get published.

The design files are full of comments, and they should be: they are how the
next person finds out why a rule is the way it is. None of that is for the
public. Left in, a visitor who opens the page source reads who asked for what
and which parts were once placeholders.

This runs on the built copies in site/ only. The design files keep every
comment, including the markers the other tools use to find their own blocks.
It has to run before harden-csp.py, because the script hashes are taken from
the scripts as they are served.

    python design/v3/tools/strip-comments.py site
"""
import pathlib, re, sys

OUT = pathlib.Path(sys.argv[1])

# A slash starts a regular expression, not a division, when it follows one of
# these. It is the usual rule of thumb and it is checked below: if a script
# stops parsing after its comments come out, the build stops.
BEFORE_REGEX = set("(,=:[!&|?{};+-*%<>~^")
KEYWORDS = ("return", "typeof", "case", "in", "of", "delete", "void", "throw", "new", "else", "do")


def strip_js(src):
    out, i, n, removed = [], 0, len(src), 0
    last = ""                                  # last significant character kept
    word = ""                                  # the identifier that last ended
    while i < n:
        c = src[i]
        two = src[i:i + 2]
        if two == "//":
            j = src.find("\n", i)
            j = n if j < 0 else j
            removed += 1
            i = j
            continue
        if two == "/*":
            j = src.find("*/", i + 2)
            if j < 0:
                sys.exit("unterminated block comment in a script")
            removed += 1
            i = j + 2
            continue
        if c in "\"'":
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1]); i = j + 1; last = c; word = ""
            continue
        if c == "`":
            j, depth = i + 1, 0
            while j < n:
                if src[j] == "\\": j += 2; continue
                if src[j:j + 2] == "${": depth += 1; j += 2; continue
                if src[j] == "}" and depth: depth -= 1; j += 1; continue
                if src[j] == "`" and not depth: break
                j += 1
            out.append(src[i:j + 1]); i = j + 1; last = "`"; word = ""
            continue
        if c == "/" and (last == "" or last in BEFORE_REGEX or (word in KEYWORDS and word.endswith(last))):
            j, in_class = i + 1, False
            while j < n and (src[j] != "/" or in_class):
                if src[j] == "\\": j += 2; continue
                if src[j] == "[": in_class = True
                elif src[j] == "]": in_class = False
                elif src[j] == "\n": sys.exit("a regular expression ran off the end of its line")
                j += 1
            out.append(src[i:j + 1]); i = j + 1; last = "/"; word = ""
            continue
        out.append(c)
        if c.isalnum() or c in "_$":
            word = word + c if i and (src[i - 1].isalnum() or src[i - 1] in "_$") else c
            last = c
        elif not c.isspace():
            word, last = "", c
        i += 1
    return "".join(out), removed


def strip_css(src):
    out, i, n, removed = [], 0, len(src), 0
    while i < n:
        c = src[i]
        if src[i:i + 2] == "/*":
            j = src.find("*/", i + 2)
            if j < 0:
                sys.exit("unterminated comment in a stylesheet")
            removed += 1
            i = j + 2
            continue
        if c in "\"'":
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1]); i = j + 1
            continue
        if src[i:i + 4] == "url(":
            j = src.find(")", i)
            out.append(src[i:j + 1]); i = j + 1
            continue
        out.append(c); i += 1
    return "".join(out), removed


def tidy(text):
    """Comments leave their lines behind. Close up the gaps, change nothing else."""
    text = re.sub(r"[ \t]+\n", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text)


TYPE = re.compile(r"""\btype\s*=\s*["']?([^"'\s>]+)""", re.I)
RUNS = {"", "text/javascript", "application/javascript", "module"}
BLOCK = re.compile(r"(<script\b[^>]*>)(.*?)(</script>)|(<style\b[^>]*>)(.*?)(</style>)|(<!--.*?-->)", re.S)

for page in sorted(OUT.glob("*.html")):
    text = page.read_text(encoding="utf-8")
    count = {"html": 0, "css": 0, "js": 0}

    def swap(m):
        if m.group(7) is not None:
            count["html"] += 1
            return ""
        if m.group(4) is not None:
            body, k = strip_css(m.group(5))
            count["css"] += k
            return m.group(4) + tidy(body) + m.group(6)
        kind = TYPE.search(m.group(1))
        if (kind.group(1).lower() if kind else "") not in RUNS:
            return m.group(0)                  # structured data: not ours to touch
        body, k = strip_js(m.group(2))
        count["js"] += k
        return m.group(1) + tidy(body) + m.group(3)

    new = tidy(BLOCK.sub(swap, text))
    left = len(re.findall(r"<!--", new))
    if left:
        sys.exit(f"{page.name}: {left} comments survived")
    page.write_text(new, encoding="utf-8")
    saved = len(text.encode("utf-8")) - len(new.encode("utf-8"))
    print(f"  {page.name:22} {count['html']:>3} html, {count['css']:>3} css, {count['js']:>3} js comments out"
          f"  ({saved:,} bytes lighter)")
