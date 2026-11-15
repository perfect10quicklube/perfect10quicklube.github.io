"""Search engine work for v3: the head tags the preview never had, a band of
neighboring cities, and structured data built from the page's own prices so
the two cannot drift apart.

Safe to run again: it replaces its own blocks rather than stacking them up.
"""
import html as ht
import json, pathlib, re, sys

p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
log = []

# A review copy must not tell search engines that the live site is the real
# version of it. A page that is both "do not index" and "the real one is over
# there" can push the "do not index" onto the live site, which would take the
# real site out of search. So the review build simply leaves the pointer out.
STAGING = "--staging" in sys.argv

SITE = "https://perfect10quicklube.com"
# The shop's own list, in the order it was given, minus the repeat of Blaine.
CITIES = ["Blaine", "Coon Rapids", "Fridley", "Anoka", "Mounds View", "New Brighton",
          "Shoreview", "Circle Pines", "Ham Lake", "Brooklyn Park"]
# Google cuts the snippet around 155 characters. At 171 the half-price car
# wash, which is the strongest hook here, fell off the end.
DESC = ("Oil changes in Spring Lake Park, MN. Walk-ins only, no appointment. "
        "AMSOIL full synthetic, a multi-point inspection, and half off the car wash next door.")


def one(old, new, note):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit(f"expected 1, found {n}: {old[:70]!r}")
    s = s.replace(old, new)
    log.append(note)


def strip(t):
    # The AMSOIL badge is a label on the row, not part of the service name.
    # [^>]* because the badge also carries aria-hidden. Without it the badge
    # text slipped into the name and the offer read "Premium AMSOIL OE AMSOIL".
    t = re.sub(r'<span class="am-tag"[^>]*>.*?</span>', " ", t, flags=re.S)
    # A row's note sits inside its name span, so the lazy match above it
    # swallows the opening tag and the note text with it. Cut it off here or
    # the offer reads "Diesel Fuel Filter Free one-step fuel cleaner with
    # purchase" in the structured data.
    t = re.split(r'<span class="(?:row-)?note"', t)[0]
    return re.sub(r"\s+", " ", ht.unescape(re.sub(r"<[^>]+>", " ", t))).replace(" ", " ").strip()


# ── 1. Read the page, so the markup below describes what is really there ──
services = []
oil = re.search(r'<ul class="oil">(.*?)</ul>', s, re.S)
# Rows in this list are oil changes unless they are marked as an add-on: an
# upgrade is a real offer, but calling it an oil change would be a lie.
for m in re.finditer(r"<li([^>]*)>(.*?)</li>", oil.group(1), re.S):
    attrs, li = m.group(1), m.group(2)
    # Stop at the sub-line, or at the end of the name span when a row has no
    # sub-line. The dots span is what always follows the name, and matching on
    # it steps over the AMSOIL badge's own </span>: stopping at the first
    # </span> left the badge half-captured and the offer read
    # "Premium AMSOIL OE AMSOIL oil change".
    named = re.search(r'<span class="nm">(.*?)(?:<small>|</span><span class="dots">)', li, re.S)
    if not named:
        continue                      # a note row, not a service
    name = strip(named.group(1))
    price = re.search(r'<span class="price">([^<]*)', li).group(1).strip()
    services.append((name if "addon" in attrs else f"{name} oil change", price))
for block in re.findall(r'<div class="cat">(.*?)</div>', s, re.S):
    for li in re.findall(r"<li>(.*?)</li>", block, re.S):
        nm = re.match(r"<span>(.*?)</span>", li, re.S)
        pr = re.search(r'<span class="price">([^<]*)', li)
        if nm and pr:
            services.append((strip(nm.group(1)), pr.group(1).strip()))
# A name that carries a price or a stray badge means the markup moved under the
# patterns above. Both have happened; neither announced itself.
for _n, _p in services:
    if "$" in _n or re.search(r"AMSOIL.*AMSOIL", _n):
        sys.exit(f"service name looks wrong: {_n!r} (from {_p})")

# Read the hourly row's name off the page too, rather than spelling it here.
ldr = re.search(r'<div class="ldr">.*?<h3>(.*?)</h3>.*?<div class="rate"><span class="price">([^<]*)', s, re.S)
if ldr:
    services.append((strip(ldr.group(1)), ldr.group(2).strip()))

faqs = [(strip(q), strip(a)) for q, a in
        re.findall(r"<summary>(.*?)</summary><p>(.*?)</p>", s, re.S)]

if len(services) < 20:
    sys.exit(f"only found {len(services)} services; the markup must have changed")
if len(faqs) < 5:
    sys.exit(f"only found {len(faqs)} FAQ entries")
log.append(f"read {len(services)} services and {len(faqs)} questions off the page")


def offer(name, price):
    amount = re.sub(r"[^\d.]", "", price)
    o = {"@type": "Offer", "itemOffered": {"@type": "Service", "name": name},
         "priceCurrency": "USD", "price": amount,
         "availableAtOrFrom": {"@id": f"{SITE}/#shop"}}
    if price.lower().startswith("from"):
        o["priceSpecification"] = {"@type": "PriceSpecification", "minPrice": amount, "priceCurrency": "USD"}
    return o


graph = [
    {"@type": "WebSite", "@id": f"{SITE}/#site", "url": f"{SITE}/",
     "name": "Perfect “10” Quick Lube", "inLanguage": "en-US",
     "publisher": {"@id": f"{SITE}/#shop"}},
    {"@type": "AutoRepair", "@id": f"{SITE}/#shop",
     "name": "Perfect “10” Quick Lube", "url": f"{SITE}/",
     "description": DESC,
     "image": [f"{SITE}/assets/og-image.jpg", f"{SITE}/assets/bays.jpg", f"{SITE}/assets/interior-bay.jpg"],
     "logo": f"{SITE}/assets/p10-logo.png",
     "telephone": "+1-763-783-5700", "priceRange": "$$",
     "currenciesAccepted": "USD",
     "paymentAccepted": "Cash, Credit Card, Apple Pay, Check",
     "address": {"@type": "PostalAddress", "streetAddress": "1001 County Rd 10 NE",
                 "addressLocality": "Spring Lake Park", "addressRegion": "MN",
                 "postalCode": "55432", "addressCountry": "US"},
     "geo": {"@type": "GeoCoordinates", "latitude": 45.12412, "longitude": -93.24734},
     "hasMap": "https://www.google.com/maps/search/?api=1&query=Perfect+10+Quick+Lube+1001+County+Rd+10+NE+Spring+Lake+Park+MN+55432",
     "openingHoursSpecification": [
         {"@type": "OpeningHoursSpecification",
          "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
          "opens": "08:00", "closes": "18:00"},
         {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "08:00", "closes": "17:00"},
         {"@type": "OpeningHoursSpecification", "dayOfWeek": "Sunday", "opens": "10:00", "closes": "16:00"}],
     "areaServed": [{"@type": "City", "name": c,
                     "containedInPlace": {"@type": "State", "name": "Minnesota"}}
                    for c in ["Spring Lake Park"] + CITIES],
     "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": "Wheelchair accessible", "value": True}],
     "sameAs": ["https://www.facebook.com/people/Perfect-10-Quick-Lube/61588833522079/",
                "https://www.yelp.com/biz/perfect-10-quick-lube-minneapolis",
                "https://www.google.com/search?kgmid=/g/1vc_p_n0"],
     "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Services and pricing",
                         "itemListElement": [offer(n, pr) for n, pr in services]}},
    {"@type": "FAQPage", "@id": f"{SITE}/#faq",
     "mainEntity": [{"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
]
ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)

# ── 2. The head ─────────────────────────────────────────────────────────
ROBOTS = "noindex, nofollow" if STAGING else "index, follow, max-image-preview:large"
CANON = "" if STAGING else f'\n<link rel="canonical" href="{SITE}/">'

HEAD = f"""<meta name="description" content="{DESC}">
<meta name="robots" content="{ROBOTS}">
<meta name="theme-color" content="#FFFBF3" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0B0D16" media="(prefers-color-scheme: dark)">{CANON}
<meta name="geo.region" content="US-MN">
<meta name="geo.placename" content="Spring Lake Park">
<meta name="geo.position" content="45.12412;-93.24734">
<meta name="ICBM" content="45.12412, -93.24734">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Perfect “10” Quick Lube">
<meta property="og:title" content="Oil Change in Spring Lake Park, MN | Perfect “10” Quick Lube">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="{SITE}/">
<meta property="og:image" content="{SITE}/assets/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Perfect “10” Quick Lube in Spring Lake Park, Minnesota.">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Oil Change in Spring Lake Park, MN | Perfect “10” Quick Lube">
<meta name="twitter:description" content="{DESC}">
<meta name="twitter:image" content="{SITE}/assets/og-image.jpg">"""

s = re.sub(r"\n<!-- seo:start -->.*?<!-- seo:end -->", "", s, flags=re.S)
one('<meta name="color-scheme" content="light dark">',
    '<meta name="color-scheme" content="light dark">\n<!-- seo:start -->\n' + HEAD + '\n<!-- seo:end -->',
    "head: description, canonical, sharing cards, theme color")

# ── 3. Structured data ──────────────────────────────────────────────────
s = re.sub(r'\n<script type="application/ld\+json">.*?</script>', "", s, flags=re.S)
one("</head>", f'<script type="application/ld+json">\n{ld}\n</script>\n</head>',
    f"structured data: the shop, {len(services)} priced services, {len(faqs)} questions, "
    f"{len(CITIES) + 1} cities")

# ── 4. The band of neighboring towns ───────────────────────────────────
# An earlier draft gave the towns a band of their own. It was too much
# furniture for a list of place names, so they now sit on one quiet line in
# the footer, where a service area is the normal thing to find.
s = re.sub(r"\n\n *<!-- area:start -->.*?<!-- area:end -->", "", s, flags=re.S)
s = re.sub(r"\n *<p class=\"serving\">.*?</p>", "", s, flags=re.S)
# The list ends open rather than closed: the shop serves plenty of towns not
# worth naming one by one, and a reader from one of them should not come away
# thinking the shop is not for them.
towns = ", ".join(["Spring Lake Park"] + CITIES)
one('    <div class="fine">',
    f'    <p class="serving">Serving {towns} &amp; all surrounding cities.</p>\n    <div class="fine">',
    f"one footer line naming {len(CITIES) + 1} towns")

# The inserted block brings its own leading newline on top of the one already
# in the file, so the removal has to take both. Taking only one left a blank
# line behind on every rebuild, and they stacked up.
s = re.sub(r"\n\n  /\* ==== area ==== \*/.*?/\* ==== end area ==== \*/", "", s, flags=re.S)
one("</style>", """
  /* ==== area ==== */
  /* One quiet line of towns, sitting with the rest of the small print. */
  /* It runs the whole footer width; wrapping inside one column looked odd. */
  .foot .serving { grid-column: 1 / -1; margin: 4px 0 0;
    color: #8E8778; font: 500 13.5px/1.65 "Figtree", sans-serif; }
  /* ==== end area ==== */
</style>""", "band styles")

p.write_text(s, encoding="utf-8")
print("\n".join("  " + x for x in log))
print(f"{len(log)} changes")
