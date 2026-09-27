#!/usr/bin/env node
/**
 * Convert a Design Component artboard (.dc.html) into a standalone, deployable
 * HTML page.
 *
 * The canvas format wraps page content in <x-dc> and puts document-level CSS
 * and <link> tags inside <helmet>. A browser knows neither. This lifts the
 * helmet into a real <head> and the body content out of <x-dc>, so the result
 * opens in any browser and can be uploaded to any static host as-is.
 *
 * The structured data search engines read (services and prices, FAQ) is taken
 * from the page itself, so it can never disagree with what visitors see.
 *
 *   node build-site.mjs <in.dc.html> <out.html> [--title "..."] [--desc "..."]
 */

import { readFileSync, writeFileSync } from "node:fs";

const args = process.argv.slice(2);
const positional = args.filter((a) => !a.startsWith("--"));
const flag = (name) => {
  const i = args.indexOf(`--${name}`);
  return i === -1 ? null : args[i + 1];
};

const [input, output] = positional;
if (!input || !output) {
  console.error('usage: node build-site.mjs <in.dc.html> <out.html> [--title "..."] [--desc "..."]');
  process.exit(1);
}

const src = readFileSync(input, "utf8");

const pick = (open, close) => {
  const a = src.indexOf(open);
  if (a === -1) return null;
  const b = src.indexOf(close, a + open.length);
  if (b === -1) return null;
  return src.slice(a + open.length, b);
};

const helmet = pick("<helmet>", "</helmet>");
if (helmet === null) {
  console.error(`${input}: no <helmet> block found — is this a .dc.html artboard?`);
  process.exit(1);
}

// Body is everything inside <x-dc> after the helmet closes.
const xdcOpen = src.indexOf("<x-dc>");
const xdcClose = src.lastIndexOf("</x-dc>");
const helmetEnd = src.indexOf("</helmet>") + "</helmet>".length;
if (xdcOpen === -1 || xdcClose === -1) {
  console.error(`${input}: no <x-dc> wrapper found.`);
  process.exit(1);
}
const body = src.slice(helmetEnd, xdcClose).trim();

/**
 * Swap the drawn map placeholder for a real Google Maps embed.
 *
 * The canvas preview blocks third-party iframes, so the artboards carry a
 * hand-drawn SVG map instead. A page served from the shop's own host has no
 * such restriction, so the exported site gets the live embed. The SVG is
 * matched on its viewBox, which differs between the desktop and phone
 * artboards and appears nowhere else.
 */
const liveMap = (html) => {
  const embed = (h) =>
    `<iframe src="https://www.google.com/maps?q=Perfect+10+Quick+Lube+Spring+Lake+Park+MN&amp;output=embed" ` +
    `title="Map to Perfect 10 Quick Lube, Spring Lake Park, Minnesota" ` +
    `width="100%" height="${h}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen ` +
    `style="display: block; border: 0; filter: grayscale(0.25) contrast(1.05);"></iframe>`;

  let out = html
    .replace(/<svg viewBox="0 0 720 320"[\s\S]*?<\/svg>/, embed(340))
    .replace(/<svg viewBox="0 0 350 230"[\s\S]*?<\/svg>/, embed(240));

  // Drop the "map placeholder" caption strip — the map is real now.
  out = out.replace(
    /\s*<div[^>]*>\s*<span class="hole"[^>]*>\[Map placeholder[\s\S]*?<\/span>\s*<\/div>/g,
    ""
  );
  return out;
};

/**
 * Images live beside the page in assets/, but the artboards reference them by
 * bare filename because that is how the canvas resolves its embedded copies.
 * Rewrite to the real path. (Sizes and lazy loading are set on the <img> tags
 * in the design file itself.)
 */
const assetPaths = (html) =>
  html.replace(/src="(?!https?:|data:|assets\/)([^"]+\.(?:jpg|jpeg|png|webp|avif|gif|svg))"/g, 'src="assets/$1"');

// ── Text helpers for reading the page's own content ──────────────────────
const decode = (s) =>
  s
    .replace(/<br\s*\/?>/g, " ")
    .replace(/<[^>]+>/g, "")
    .replace(/&nbsp;/g, " ")
    .replace(/&rsquo;/g, "’").replace(/&lsquo;/g, "‘")
    .replace(/&ldquo;/g, "“").replace(/&rdquo;/g, "”")
    .replace(/&mdash;/g, "—").replace(/&ndash;/g, "–").replace(/&minus;/g, "−")
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"')
    .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n)))
    .replace(/&amp;/g, "&")
    .replace(/\s+/g, " ")
    .trim();
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

/** Every priced service on the page, as schema.org Offers. */
const readOffers = (html) => {
  const offers = [];
  const offer = (name, priceHtml, { from = false, perHour = false } = {}) => {
    const price = Number((priceHtml.match(/\$([\d.]+)/) || [])[1]);
    if (!price) return;
    const o = { "@type": "Offer", itemOffered: { "@type": "Service", name }, priceCurrency: "USD" };
    if (perHour) o.priceSpecification = { "@type": "UnitPriceSpecification", price, priceCurrency: "USD", unitText: "hour" };
    else if (from) o.priceSpecification = { "@type": "PriceSpecification", minPrice: price, priceCurrency: "USD" };
    else o.price = price.toFixed(2);
    offers.push(o);
  };
  // Oil changes: the name is the row's <h3>.
  for (const [, row] of html.matchAll(/class="oil-row[^"]*"[^>]*>([\s\S]*?<span class="anton"[^>]*>\$[\d.]+<\/span>)/g)) {
    const name = decode(row.match(/<h3[^>]*>([\s\S]*?)<\/h3>/)[1]).replace(/●/g, "").trim();
    // The row also says "+$12 per extra qt"; the price is the big figure.
    offer(`${cap(name)} oil change`, row.match(/<span class="anton"[^>]*>(\$[\d.]+)<\/span>/)[1]);
  }
  // Everything else: name on the left, price block on the right.
  for (const [, row] of html.matchAll(/class="prow"[^>]*>([\s\S]*?)<\/div>/g)) {
    const [left, right = ""] = row.split('<span style="text-align: right');
    offer(decode(left.split("<br>")[0]), right, { from: /FROM/.test(right) });
  }
  // Light-duty repair is billed by the hour.
  const repair = html.match(/class="repair[^"]*"[\s\S]*?<h3[^>]*>([^<]+)<\/h3>[\s\S]*?(\$[\d.]+)<\/span><span[^>]*>\/HR/);
  if (repair) offer(decode(repair[1]), repair[2], { perHour: true });
  return offers;
};

/** The FAQ, word for word as it appears on the page. */
const readFaq = (html) =>
  [...html.matchAll(/<summary[^>]*>([^<]+)<span[^>]*>[^<]*<\/span>\s*<\/summary>\s*<p[^>]*>([\s\S]*?)<\/p>/g)].map(([, q, a]) => ({
    "@type": "Question",
    name: decode(q),
    acceptedAnswer: { "@type": "Answer", text: decode(a) },
  }));

const title = flag("title") || "Oil Change in Spring Lake Park, MN | Perfect 10 Quick Lube";
const desc =
  flag("desc") ||
  "Oil changes in Spring Lake Park, MN. Walk-ins only, first come, first served. AMSOIL full synthetic and a 12-point inspection, most done in under 30 minutes.";
const canonical = flag("canonical") || "https://perfect10quicklube.com/";
const origin = canonical.replace(/\/$/, "");
const ogImage = flag("ogimage") || `${origin}/assets/og-image.jpg`;
const ogAlt = "Perfect 10 Quick Lube, Spring Lake Park, MN: three bays, full synthetic, thirty minutes.";

// The hero's "save up to $X" follows the biggest coupon in the Coupons section.
const couponSection = body.slice(body.indexOf('id="coupons"'), body.indexOf("</section>", body.indexOf('id="coupons"')));
const biggestCoupon = Math.max(...[...couponSection.matchAll(/\$(\d+)(?=<)/g)].map((m) => Number(m[1])));
const withDeal = body.replace(/(<span data-max-coupon>)\$\d+(<\/span>)/, (_, a, z) => `${a}$${biggestCoupon}${z}`);

const offers = readOffers(body);
const faq = readFaq(body);
if (offers.length < 20 || faq.length < 5) {
  console.error(`structured data looks incomplete: ${offers.length} offers, ${faq.length} FAQ entries — has the markup changed?`);
  process.exit(1);
}

const mapsUrl = "https://www.google.com/maps/search/?api=1&query=Perfect+10+Quick+Lube+1001+County+Rd+10+Spring+Lake+Park+MN+55432";

// One location — a single AutoRepair node with areaServed listing the
// neighbouring cities customers drive in from, which is how you rank for those
// towns without implying a branch there.
const structuredData = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "WebSite",
      "@id": `${canonical}#website`,
      url: canonical,
      name: "Perfect 10 Quick Lube",
      inLanguage: "en-US",
      publisher: { "@id": `${canonical}#shop` },
    },
    {
      "@type": "AutoRepair",
      "@id": `${canonical}#shop`,
      name: "Perfect 10 Quick Lube",
      description:
        "Walk-in full-service oil changes, first come, first served, with AMSOIL synthetic lubricants, 12-point maintenance inspections, transmission, cooling and fuel system service, and light-duty repair by appointment in Spring Lake Park, Minnesota.",
      url: canonical,
      telephone: "+1-763-783-5700",
      image: [ogImage, `${origin}/assets/bays.jpg`, `${origin}/assets/interior-bay.jpg`],
      logo: `${origin}/assets/icon-512.png`,
      priceRange: "$$",
      currenciesAccepted: "USD",
      paymentAccepted: "Cash, Credit Card, Apple Pay, Check",
      address: {
        "@type": "PostalAddress",
        streetAddress: "1001 County Rd 10",
        addressLocality: "Spring Lake Park",
        addressRegion: "MN",
        postalCode: "55432",
        addressCountry: "US",
      },
      geo: { "@type": "GeoCoordinates", latitude: 45.12412, longitude: -93.24734 },
      hasMap: mapsUrl,
      amenityFeature: [{ "@type": "LocationFeatureSpecification", name: "Wheelchair accessible", value: true }],
      areaServed: ["Spring Lake Park", "Coon Rapids", "Anoka", "Blaine", "Fridley"].map((name) => ({
        "@type": "City",
        name,
        containedInPlace: { "@type": "State", name: "Minnesota" },
      })),
      openingHoursSpecification: [
        { "@type": "OpeningHoursSpecification", dayOfWeek: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], opens: "08:00", closes: "18:00" },
        { "@type": "OpeningHoursSpecification", dayOfWeek: "Saturday", opens: "08:00", closes: "17:00" },
        { "@type": "OpeningHoursSpecification", dayOfWeek: "Sunday", opens: "10:00", closes: "16:00" },
      ],
      sameAs: [
        "https://www.facebook.com/people/Perfect-10-Quick-Lube/61588833522079/",
        "https://www.yelp.com/biz/perfect-10-quick-lube-minneapolis",
        "https://www.google.com/search?kgmid=/g/1vc_p_n0",
      ],
      makesOffer: offers,
    },
    { "@type": "FAQPage", "@id": `${canonical}#faq`, mainEntity: faq },
  ],
};

const page = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<meta name="description" content="${desc}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#0A0B0D">
<link rel="canonical" href="${canonical}">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" href="assets/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">

<meta property="og:type" content="website">
<meta property="og:site_name" content="Perfect 10 Quick Lube">
<meta property="og:title" content="${title}">
<meta property="og:description" content="${desc}">
<meta property="og:url" content="${canonical}">
<meta property="og:image" content="${ogImage}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="${ogAlt}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${title}">
<meta name="twitter:description" content="${desc}">
<meta name="twitter:image" content="${ogImage}">
<meta name="twitter:image:alt" content="${ogAlt}">

<script type="application/ld+json">
${JSON.stringify(structuredData, null, 2)}
</script>

${helmet.trim()}
</head>
<body>
${assetPaths(liveMap(withDeal))}
</body>
</html>
`;

writeFileSync(output, page, "utf8");
console.log(`${input} -> ${output} (${(page.length / 1024).toFixed(1)} KB; ${offers.length} priced services, ${faq.length} FAQ entries in structured data)`);
