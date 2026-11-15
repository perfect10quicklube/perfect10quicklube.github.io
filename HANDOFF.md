# Handoff: everything a fresh chat needs

This repo is **version 3** of the Perfect 10 Quick Lube website. It starts as an
exact copy of the site that is live today, with its own history, so v3 can be
redesigned without touching the live site.

Read this file first. It carries the decisions, rules and workflow from the
chat that built version 1.

---

## 1. The shop

- **Perfect 10 Quick Lube**, 1001 County Rd 10, Spring Lake Park, MN 55432
- **Phone:** (763) 783-5700 (written as `tel:+17637835700`)
- **Hours:** Mon–Fri 8AM–6PM · Saturday 8AM–5PM · Sunday 10AM–4PM
- **One location only.** Coon Rapids, Anoka, Blaine and Fridley are named as
  places customers drive in from, never as branches.
- **Walk-ins only, first come, first served. No appointments.** The one
  exception is light-duty repair, which is booked.
- **Wheelchair friendly and accessible** (also set on the Google Business
  Profile).
- **Payment:** all credit cards, Apple Pay, cash, local checks. No EBT, no
  Bitcoin.
- Half price at the Perfect 10 Car Wash next door with any service.
- AMSOIL dealer. The owner supplied the logo art in `site/assets/`.
- Family business; a core team has been there for years, but staff come and go.

## 2. Copy rules (learned the hard way)

- **No em dashes (—) anywhere on the site**, including image descriptions and
  code comments. Separators are `·`, or `•` in the scrolling banner. En dashes
  in time ranges (8AM – 6PM) are fine.
- **Never "walk-in only" as a scolding phrase, but the shop *is* walk-ins only.**
  Current wording: "Walk-ins only, first come, first served."
- **Never claim "the same crew".** The About headline is "Same shop. Same
  standards. Same customers." Credit "a core team with years in these bays".
- The owner also hires students and people looking for a second chance. That is
  **not** on the site; ask before publishing it.
- Reviews are real customer quotes: do not edit their wording.
- Prices, coupons and hours are the shop's own data. Never invent a number.

## 3. Current content (as of this copy)

Oil changes: synthetic blend $79.99, high mileage $89.99, full synthetic
$119.99, AMSOIL OE $139.99, AMSOIL XL/Signature $149.99 (all +tax, extra-quart
rates on the page). Full service list is in `design/Main.dc.html`.

Coupons: $30 off all oil changes · $40 off transmission services ("Any
transmission service.") · $40 off radiator flush · $25 off fuel filter ·
Diesel Wednesdays $25 off. Flash coupons are announced on Facebook, and the
page says so.

Links used: Facebook, Yelp, Google Business profile, Google Maps directions.

## 4. How the site is built

```
design/Main.dc.html   the whole page: desktop layout in inline styles, plus a
                      stylesheet at the end of <helmet> that folds it into
                      tablet and phone layouts
design/build-site.mjs turns that into site/index.html
site/                 what gets served
```

Build (needs Node):

```bash
cd design && node build-site.mjs Main.dc.html ../site/index.html
```

The build also:

- writes the page head, share image tags and icons;
- **reads the prices and FAQ answers off the page** into the structured data
  search engines use, so they cannot drift apart. It errors out if it finds
  fewer than expected;
- fills the hero's "save up to $X" from the biggest coupon on the page;
- swaps the drawn map for the live Google Maps embed.

`site/privacy.html`, `site/accessibility.html` and `site/404.html` are written
by hand and share `site/assets/page.css`.

Layout breakpoints: over 1024px desktop · up to 1060px the menu becomes a
button · up to 900px stats 2×2 and prices stacked · up to 760px the phone
layout. Touch screens get 44px tap targets.

## 5. Design notes

- Fonts: Anton (display), Bebas Neue (labels), Work Sans (body), from Google
  Fonts.
- Colours: near-black `#0A0B0D`, panel `#131519`, bone `#F2EFE9`, AMSOIL red
  `#E10E2B` (hot `#FF2C46`).
- Every page declares `color-scheme: dark`. **Do not remove it.** Without it,
  Android's automatic dark mode re-colours the light panels and the AMSOIL
  logo looks broken.
- All motion sits behind `prefers-reduced-motion`. The owner's PC has
  animations switched off, so animations look frozen there; check that setting
  before debugging motion.
- The scrolling banner has a pause button, shown only when animations are on
  (moving content needs a way to stop it).

## 6. Hosting

- **GitHub → Cloudflare Workers**, free plan, static files, unlimited.
  `wrangler.jsonc` points Cloudflare at `site/`.
- v1 repo: `https://github.com/addiedane/perfect10quicklube`, deploying to
  `https://perfect10quicklube.a-dane.workers.dev` (preview; the subdomain
  carries the account name, and the owner knows).
- `site/_headers` carries the security headers and keeps workers.dev previews
  out of search results. The real domain is unaffected.
- Addresses: `/`, `/privacy`, `/accessibility`. Links inside the files use
  `privacy.html` so the pages also work opened straight from the folder;
  Cloudflare forwards those to the clean address.
- **This repo's worker is named `perfect10quicklube-v3`**, so deploying it can
  never overwrite the live site.
- **Version 3 is a Cloudflare Pages project**, `perfect10quicklube-v3`, at
  `https://perfect10quicklube-v3.pages.dev`. It deploys when `main` is pushed.
- **Build version 3 with one command:** `python design/v3/tools/build.py staging`
  (or `launch`). It runs every step in order and checks the result.
- **Launch (not done yet): follow [LAUNCH.md](LAUNCH.md).** It is the ordered
  runbook, including what is deliberately left out of launch day.

## 7. Testing workflow used for v1

- Local preview that behaves like Cloudflare (clean addresses, 404 page,
  `_headers`, no caching): a small Python server; ask and it can be recreated.
- Browser checks run through `playwright-core` (installed under
  `I:/Creative Library/Claude ScrollCraft/node_modules`) driving Microsoft Edge
  at `C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`.
- What was checked each round: layout at 12 widths from 320px to 1920px (no
  sideways scrolling, no overlapping text), tap-target sizes, console errors,
  every link, structured data matching the visible text, layout shift while
  loading, and Android dark-mode simulation.

## 8. Open items carried over

1. The owner should read the privacy policy and accessibility statement before
   launch.
2. Confirm the AMSOIL wording: the site says "Authorized Dealer", while
   AMSOIL's own materials use "Independent AMSOIL Dealer" and a separate
   "Installer" programme.
3. Prices, coupons and hours are still edited in the design file. The plan was
   to move them into one data file edited through Pages CMS (free).
4. A plain-text record of every word on the site was exported for the owner
   (Word file, kept outside the repo).

## 9. Starting v3

Nothing here dictates what v3 should look like. The brief, the copy rules and
the shop's data above still apply; the design is open.
