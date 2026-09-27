# Perfect 10 Quick Lube — website version 3

Work-in-progress redesign of perfect10quicklube.com. It starts as a copy of the
site that is live today (repo: `addiedane/perfect10quicklube`), so this one can
change freely without touching the live site.

**New here? Read [HANDOFF.md](HANDOFF.md) first** — the shop's details, the copy
rules, how the build works, hosting and the open items.

The rest of this file describes the site as copied.

Copy notes: the shop takes no appointments. It is walk-ins only, first come,
first served; light-duty repair is the one service booked by appointment. The
site uses no em dashes (—) anywhere: separators are "·" (or "•" in the
scrolling banner).
The team: a core crew has been there for years, but others come and go, so
never claim "the same crew".

This repository is the single source of truth for the site. The design canvas it
started on (claude.ai) is a reference only — edits made there do not reach the
live site.

## What's here

```
site/                 the website — plain HTML, served as-is
  index.html          the home page, for every screen size (built — don't edit)
  privacy.html        privacy policy          } written by hand, styled
  accessibility.html  accessibility statement } by assets/page.css; served
  404.html            "page not found"        } as /privacy, /accessibility
  robots.txt, sitemap.xml   for search engines
  favicon.ico         browser-tab icon
  _headers            security headers, and keeps workers.dev previews out
                      of search results (read by Cloudflare, never served)
  assets/             photos (bays, interior-bay), AMSOIL logo, the
                      share image (og-image.jpg), app icons, page.css
design/               the sources the site is generated from
  Main.dc.html        the design: desktop layout, plus the rules that fold it
                      into the tablet and phone layouts
  build-site.mjs      turns the design file into site/index.html
  Phone.dc.html       the approved phone design, kept as the reference the
                      phone rules in Main.dc.html were matched to (not built)
  canvas.json         canvas layout
  Neighborhood.dc.html, Precision.dc.html
                      the two design directions that weren't chosen
```

`wrangler.jsonc` (repo root) tells Cloudflare to serve `site/` as the website.

`_archive/` exists on the original machine only — it holds the first draft of
the site and its test screenshots, and is deliberately never uploaded.

## Rebuilding the site

Requires [Node.js](https://nodejs.org). From `design/`:

```bash
node build-site.mjs Main.dc.html ../site/index.html
```

The build adds the page head: title and description, the canonical address,
icons, social-share previews, and the structured data search engines read
(address, map position, hours, phone, payment methods, profile links). Every
price and every FAQ answer in that data is read from the page itself, so
editing a price or an answer in the design updates search engines too. The
build stops with an error if it finds fewer prices or questions than expected.
It also swaps the drawn map for a live Google Maps embed and points images at
`assets/`.

After changing pages, update `<lastmod>` in `site/sitemap.xml`.

## One page, every screen

`Main.dc.html` is written at desktop size. A stylesheet at the end of its
`<helmet>` rearranges it at smaller widths:

| Width | Layout |
|---|---|
| over 1024px | desktop, as designed; the headline scales down slightly below 1316px |
| 961–1024px | tablet: narrower margins, single-column hero, about and FAQ |
| up to 1060px | the link row becomes a menu button |
| up to 900px | stats 2×2, oil-change prices stacked, car wash in one column |
| up to 760px | the phone design: everything stacked, full-width buttons, four reviews |

Touch screens get 44px tap targets at any width. Tested from 320px to 1920px
with no sideways scrolling or overlapping text.

## Status

**Done**

- One responsive page for desktop, tablet and phone
- Address, hours, phone, prices, coupons, payment methods, FAQ
- Photography: exterior, shop floor, AMSOIL dealer mark
- Facebook, Yelp and Google Business links, also declared to search engines
- Canonical address set to perfect10quicklube.com. The hyphenated
  perfect10-quicklube.com belongs to the previous owner and must never appear
  in this site.
- Cloudflare Email Routing forwards to the shop inbox (not published on the site)
- Privacy policy and accessibility statement (drafts — the owner should read
  them before launch); the Terms link was dropped
- Search: favicon and app icons, 1200×630 share image, robots.txt, sitemap,
  structured data for the shop, its services and prices, and the FAQ
- The scrolling banner has a pause button (shown only when animations are on)
- Wheelchair friendly and accessible: FAQ entry, and declared to search
  engines (the Google Business Profile shows it too)
- Coupons reachable from the top: COUPONS in the menu, and a "Coupons & Deals"
  button in the hero whose "save up to" amount the build takes from the
  biggest coupon; Facebook flash-coupon callout under the coupons
- Ready for Cloudflare: `wrangler.jsonc`, security headers, 404 page

**Next**

1. Preview: connect this repo in Cloudflare (steps below). Every push to `main`
   then publishes automatically.
2. Launch: attach perfect10quicklube.com to the Worker (Settings → Domains &
   Routes → Add custom domain). Then, in `wrangler.jsonc`, add
   `"workers_dev": false` so the preview address stops serving.
3. Point the Google Business Profile website link at perfect10quicklube.com.
4. After launch: add the site to Google Search Console and submit the sitemap.
5. Move prices, coupons and hours into one data file, edited through Pages CMS.

## Publishing on Cloudflare

The site is plain files, served by Cloudflare Workers from `site/` (free plan,
static files are unlimited). No build step: Cloudflare runs
`npx wrangler deploy`, which reads `wrangler.jsonc`.

Connecting the repo (once, in the Cloudflare dashboard, signed in as the owner;
checked against Cloudflare's docs on 2026-09-22):

1. **Workers & Pages** → **Create application** → **Import an existing Git
   repository**.
2. Connect **GitHub**. GitHub asks to install the "Cloudflare Workers and
   Pages" app: choose **Only select repositories** → `perfect10quicklube` →
   **Install & Authorize**. (Change or revoke later at
   github.com/settings/installations.)
3. Pick the repository and fill in:
   - Project / Worker name: `perfect10quicklube` (must match `wrangler.jsonc`,
     or the build fails)
   - Branch: `main`
   - Build command: empty
   - Deploy command: `npx wrangler deploy` (default)
   - Preview command: leave the default
   - Root directory: empty
4. **Deploy**. The site appears at
   `https://perfect10quicklube.<account-subdomain>.workers.dev`. If Cloudflare
   asks for a workers.dev subdomain first, that name becomes part of the link.
   Search engines are told not to index workers.dev addresses (`site/_headers`).

Free plan: static files are free and unlimited; builds get 3,000 minutes a
month (each publish takes well under one).

Page addresses: `/`, `/privacy`, `/accessibility`. Links in the files say
`privacy.html` so they also work when opened straight from the folder;
Cloudflare forwards those to the clean address.
