# Version 3 source

`concept-c.html` is the page you edit. Everything else here turns it into
`../../site/index.html`.

There are two builds, and the difference matters.

**The review build**, which is what is committed here. It tells search engines
to stay away and leaves out the line that says "the real version of this page
lives at perfect10quicklube.com". Those two together could take the live site
out of search, so the review build never carries the second one.

    python design/v3/tools/seo.py          design/v3/concept-c.html --staging
    python design/v3/tools/make-type-a.py  design/v3/concept-c.html design/v3/concept-c-type-a.html
    python design/v3/tools/svg-type.py     design/v3/concept-c-type-a.html
    cp design/v3/concept-c-type-a.html     site/index.html
    python design/v3/tools/build-pages.py  site
    python design/v3/tools/harden-csp.py   site

The last step is not optional. The security policy names each inline script by
its hash, so changing a page without regenerating them stops every script on
the site from running.

**The launch build**, for the day this replaces the live site. Same thing
without `--staging`, which turns indexing back on and puts the pointer back.
Do not run this while the site is still only a review copy.

`seo.py` reads the prices and the questions straight off the page and rewrites
the structured data to match, so the two cannot drift apart. It is safe to run
as often as you like.

`make-type-a.py` swaps in the stand-in lettering. Yellowtail stands in for
Monarch Drive and Staatliches for American Purpose Casual. When the licensed
files arrive, that step goes away and the real faces go into `concept-c.html`.

`scrub.py` strips camera, phone and editing history out of anything in
`site/assets`. Run it over any picture before it goes on the site:

    python design/v3/tools/scrub.py site/assets --write
