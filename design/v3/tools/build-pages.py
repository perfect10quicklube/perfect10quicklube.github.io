"""Build the small pages that sit beside the home page: privacy,
accessibility and the not-found page.

They used to be left over from the old site, on the old lettering, the old
icon and a stylesheet that no longer exists. These are generated to match the
home page instead, and the wording describes what version 3 actually does.

    python design/v3/tools/build-pages.py site [--staging]
"""
import pathlib, sys

OUT = pathlib.Path(sys.argv[1])
# The review copy keeps every page out of search and names no canonical
# address, for the reason given at the top of seo.py. The launch copy does the
# opposite: each page says which address is the real one.
STAGING = "--staging" in sys.argv
SITE = "https://perfect10quicklube.com"
UPDATED = "October 24, 2026"
PHONE = "763-783-5700"
TEL = "tel:+17637835700"
ADDRESS = "1001 County Rd 10 NE, Spring Lake Park, MN 55432"

CSS = """
  :root {
    --page: #FFFBF3; --soft: #FFF3DE; --card: #FFFFFF;
    --ink: #1D1A17; --ink-2: #5C554B; --line: #EFE4D2;
    --red: #D7191F; --yellow: #FFC531;
    --shadow: 0 10px 30px rgba(29,26,23,.08);
  }
  :root[data-theme="dark"] {
    --page: #0B0D16; --soft: #141830; --card: #161B30;
    --ink: #FFF6E6; --ink-2: #B9B2A5; --line: #27304F;
    --red: #E62328; --shadow: 0 10px 30px rgba(0,0,0,.4);
  }
  @media (prefers-color-scheme: dark) {
    :root:not([data-theme="light"]) {
      --page: #0B0D16; --soft: #141830; --card: #161B30;
      --ink: #FFF6E6; --ink-2: #B9B2A5; --line: #27304F;
      --red: #E62328; --shadow: 0 10px 30px rgba(0,0,0,.4);
    }
  }
  * { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body {
    margin: 0; background: var(--page); color: var(--ink);
    font: 400 17px/1.65 "Inter", system-ui, sans-serif;
  }
  img { display: block; max-width: 100%; height: auto; }
  .wrap { width: min(760px, calc(100% - 40px)); margin: 0 auto; }
  a { color: var(--red); text-underline-offset: 3px; }
  a:focus-visible, button:focus-visible { outline: 3px solid var(--red); outline-offset: 3px; }

  header.site {
    position: sticky; top: 0; z-index: 10; background: var(--page);
    border-bottom: 1px solid var(--line);
  }
  header.site .wrap {
    display: flex; align-items: center; gap: 16px; min-height: 72px;
  }
  header.site img { width: 118px; }
  header.site .tel {
    margin-left: auto; display: inline-flex; align-items: center; min-height: 44px;
    padding: 0 18px; border-radius: 999px; background: var(--red); color: #fff;
    font: 800 14.5px/1 "Inter", system-ui, sans-serif; text-decoration: none;
  }

  main { padding: 40px 0 10px; }
  .kick {
    margin: 0 0 8px; color: var(--red);
    font: 800 11.5px/1 "Inter", system-ui, sans-serif;
    letter-spacing: .2em; text-transform: uppercase;
  }
  h1 {
    margin: 0 0 6px; font: 400 clamp(38px, 6vw, 54px)/1.05 "Staatliches", Impact, sans-serif;
    letter-spacing: .01em;
  }
  .updated { margin: 0 0 26px; color: var(--ink-2); font-size: 14.5px; }
  .lede {
    margin: 0 0 30px; padding: 18px 20px; border-radius: 18px;
    background: var(--soft); border: 1px solid var(--line); font-size: 17.5px;
  }
  h2 {
    margin: 34px 0 10px; font: 400 25px/1.2 "Staatliches", Impact, sans-serif;
    letter-spacing: .015em;
  }
  p, li { color: var(--ink-2); }
  ul { padding-left: 22px; }
  li { margin-bottom: 7px; }
  dl { margin: 0; }
  dt { margin-top: 16px; font-weight: 700; color: var(--ink); }
  dd { margin: 2px 0 0; }

  footer.site { margin-top: 44px; border-top: 1px solid var(--line); padding: 20px 0 34px; }
  footer.site nav { display: flex; flex-wrap: wrap; gap: 6px 20px; margin-bottom: 10px; }
  footer.site nav a { display: inline-flex; align-items: center; min-height: 36px; }
  footer.site p { margin: 0; font-size: 13.5px; }

  @media (max-width: 640px) {
    body { font-size: 16.5px; }
    main { padding: 28px 0 6px; }
  }
"""

SHELL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{title} | Perfect “10” Quick Lube</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">{canon}
<meta name="theme-color" content="#FFFBF3" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0B0D16" media="(prefers-color-scheme: dark)">
<link rel="icon" href="assets/icon-p10-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="assets/icon-p10.png" sizes="256x256" type="image/png">
<link rel="apple-touch-icon" href="assets/icon-p10.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Staatliches&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<script>
  /* The day or night choice made on the home page carries over to this one. */
  (function () {{
    try {{
      var t = localStorage.getItem('p10c-theme');
      if (t === 'light' || t === 'dark') document.documentElement.setAttribute('data-theme', t);
    }} catch (e) {{}}
  }})();
</script>
<style>{css}</style>
</head>
<body>

<header class="site">
  <div class="wrap">
    <a href="/" aria-label="Perfect “10” Quick Lube home">
      <img src="assets/p10-logo.png" alt="Perfect “10” Quick Lube" width="760" height="246" fetchpriority="high">
    </a>
    <a class="tel" href="{tel}">{phone}</a>
  </div>
</header>

<main>
  <div class="wrap">
{body}
  </div>
</main>

<footer class="site">
  <div class="wrap">
    <nav aria-label="Site">
      <a href="/">Home</a>
      <a href="/privacy">Privacy</a>
      <a href="/accessibility">Accessibility</a>
    </nav>
    <p>© 2026 Perfect “10” Quick Lube · {address} · <a href="{tel}">{phone}</a></p>
  </div>
</footer>

</body>
</html>
"""

PRIVACY = f"""    <p class="kick">Perfect “10” Quick Lube</p>
    <h1>Privacy policy</h1>
    <p class="updated">Last updated {UPDATED}</p>

    <p class="lede">The short version: this website does not ask for your information,
    does not use tracking or advertising cookies, and does not sell anything about you
    to anyone.</p>

    <h2>Who we are</h2>
    <p>Perfect “10” Quick Lube, {ADDRESS}. Phone <a href="{TEL}">{PHONE}</a>.
    This policy covers perfect10quicklube.com.</p>

    <h2>What this website collects</h2>
    <p>Nothing that you type in. There are no forms, sign-ups or accounts, and we do not
    run analytics or advertising trackers.</p>
    <p>Like every website, the pages are delivered by a hosting provider, Cloudflare. To
    send you the page and to protect the site from attacks, it briefly handles technical
    details your browser sends with any request, such as your IP address and browser
    type. We do not use this to identify you.</p>

    <h2>What the site remembers on your device</h2>
    <p>The site saves a few of your own choices in your browser so the page looks the
    same next time. These never leave your device and we cannot read them.</p>
    <dl>
      <dt>Day or night</dt>
      <dd>Which of the two looks you picked.</dd>
      <dt>Animations</dt>
      <dd>Whether you turned the movement on or off.</dd>
      <dt>Season preview</dt>
      <dd>Only set if someone from the shop is previewing a seasonal look. It is
      forgotten when you close the tab.</dd>
    </dl>
    <p>Clearing your browser's site data removes all of them.</p>

    <h2>Things on this site that come from other companies</h2>
    <dl>
      <dt>Google Fonts</dt>
      <dd>The lettering on this site loads from Google, which receives your IP address
      when it does. See <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer">Google's privacy policy</a>.</dd>
      <dt>Links to Facebook, Yelp and Google</dt>
      <dd>Those sites have their own privacy policies, which apply once you follow a
      link to them. Nothing from them loads while you are on this page.</dd>
    </dl>
    <p>The videos on this page are served from this site, not from a video platform, so
    nothing is reported back to anyone when you watch one.</p>

    <h2>When you call or visit</h2>
    <p>If you call us or come in, we use what you tell us, such as your name, phone
    number and vehicle details, to take care of your vehicle. We do not sell it or share
    it for marketing.</p>

    <h2>Children</h2>
    <p>This website is not aimed at children under 13 and does not knowingly collect
    information from them.</p>

    <h2>Changes</h2>
    <p>If this policy changes, we will update it on this page and change the date at the
    top.</p>

    <h2>Questions</h2>
    <p>Call the shop at <a href="{TEL}">{PHONE}</a>, or ask at the counter.</p>
"""

ACCESSIBILITY = f"""    <p class="kick">Perfect “10” Quick Lube</p>
    <h1>Accessibility</h1>
    <p class="updated">Last updated {UPDATED}</p>

    <p class="lede">This page explains how our website works for people with
    disabilities, including people who use a screen reader, navigate by keyboard, or
    need larger text or less motion.</p>

    <h2>Our goal</h2>
    <p>Everyone should be able to find our prices, hours and directions, whatever device
    or assistive technology they use. We aim to meet the Web Content Accessibility
    Guidelines (WCAG) 2.2 at level AA.</p>

    <h2>What we have done</h2>
    <ul>
      <li>Text and buttons are sized and colored for strong contrast against the
      background, in both the day and the night look.</li>
      <li>Everything works with a keyboard alone, and the item you are on is clearly
      outlined.</li>
      <li>Every photo has a text description for screen readers.</li>
      <li>Nothing on the page moves unless you want it to. If your device is set to
      reduce motion, or you are on a phone or tablet, the page is still when it loads.
      There is also a switch in the footer of the home page to turn movement on or
      off yourself, and it remembers your choice.</li>
      <li>No video starts on its own with sound.</li>
      <li>The page adapts to any screen from a small phone to a large monitor, and to
      browser zoom, without sideways scrolling.</li>
      <li>On touch screens, links and buttons are large enough to tap comfortably.</li>
    </ul>

    <h2>Known limits</h2>
    <ul>
      <li>The AMSOIL film in the products section is supplied by AMSOIL and has no
      captions or transcript. If you would like to know what it says, call the shop and
      we will talk you through it.</li>
      <li>That film uses your browser's own video controls, whose appearance we cannot
      change.</li>
    </ul>

    <h2>Tell us if something does not work</h2>
    <p>If any part of this site is hard to use, call us at <a href="{TEL}">{PHONE}</a> or
    let us know at the counter. We will give you the information you need over the phone
    and fix the problem on the site.</p>
"""

NOT_FOUND = f"""    <p class="kick">Error 404</p>
    <h1>Page not found</h1>
    <p class="lede">That page does not exist, but the shop does. Everything you need is
    on the home page: prices, coupons, hours and directions.</p>
    <p><a href="/">Go to the home page</a> or call <a href="{TEL}">{PHONE}</a>.</p>
"""

PAGES = [
    ("privacy.html", "Privacy Policy",
     "How the Perfect “10” Quick Lube website handles your information: no forms, no accounts, no tracking. Spring Lake Park, MN.",
     "index, follow", PRIVACY),
    ("accessibility.html", "Accessibility",
     "How the Perfect “10” Quick Lube website works for people with disabilities, and how to reach us if something does not. Spring Lake Park, MN.",
     "index, follow", ACCESSIBILITY),
    ("404.html", "Page not found",
     "That page does not exist. Find prices, coupons, hours and directions on the Perfect “10” Quick Lube home page.",
     "noindex, follow", NOT_FOUND),
]

for name, title, desc, robots, body in PAGES:
    # The not-found page is never indexed and never has a canonical address:
    # it answers for every address that does not exist.
    listed = robots.startswith("index")
    canon = f'\n<link rel="canonical" href="{SITE}/{name[:-5]}">' if listed and not STAGING else ""
    if STAGING:
        robots = "noindex, nofollow"
    html = SHELL.format(title=title, desc=desc, robots=robots, canon=canon, css=CSS,
                        body=body, tel=TEL, phone=PHONE, address=ADDRESS)
    (OUT / name).write_text(html, encoding="utf-8")
    print(f"  {name:22} {len(html):>6} bytes")
print(f"\n{len(PAGES)} pages built to match the home page")

# The sitemap's lastmod dates tell search engines when a page last changed.
# Maintained by hand they go stale and start asserting something untrue, so
# the build sets them instead.
import datetime, re
_today = datetime.date.today().isoformat()
_sm = OUT / "sitemap.xml"
if _sm.exists():
    _xml = _sm.read_text(encoding="utf-8")
    _new, _n = re.subn(r"<lastmod>[^<]*</lastmod>", f"<lastmod>{_today}</lastmod>", _xml)
    if _new != _xml:
        _sm.write_text(_new, encoding="utf-8")
        print(f"sitemap: {_n} lastmod dates set to {_today}")
    else:
        print(f"sitemap: {_n} lastmod dates already {_today}")
