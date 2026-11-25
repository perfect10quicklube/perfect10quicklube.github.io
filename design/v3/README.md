# Version 3 source

`concept-c.html` is the page you edit. Everything else here turns it into
`../../site/index.html` and the three small pages beside it.

There are two builds, and the difference matters. One command makes either:

    python design/v3/tools/build.py staging    the review copy (pages.dev)
    python design/v3/tools/build.py launch     the copy for perfect10quicklube.com

**The review build** tells search engines to stay away and leaves out the line
that says "the real version of this page lives at perfect10quicklube.com".
Those two together could take the live site out of search, so the review build
never carries the second one.

**The launch build** turns indexing back on and puts the pointer back. Do not
push it while the site is still only a review copy. `LAUNCH.md` at the top of
the repo has the order of launch day.

Every build ends with `launch-check.py`, which refuses a build that is not
what it claims to be. It also regenerates the security policy, which names
each inline script by its hash: a page changed without that step would stop
every script on the site from running.

The steps `build.py` runs, for reference:

- `seo.py` reads the prices and the questions straight off the page and
  rewrites the structured data to match, so the two cannot drift apart.
- `make-type-a.py` swaps in the site's lettering, Yellowtail and Staatliches.
  They began as stand-ins and were kept as the site's own faces.
- `svg-type.py`, `build-pages.py`, `strip-comments.py` and `harden-csp.py`
  finish the pages; the last two take the working notes out of what is
  published and name the scripts in the security policy.

Two tools are run by hand, not by the build:

`scrub.py` strips camera, phone and editing history out of anything in
`site/assets`. Run it over any picture before it goes on the site:

    python design/v3/tools/scrub.py site/assets --write

`make-peek.py` cuts the two peek-a-boo heads (from the side, from below) out of
the mascot drawing. Run it again
if the drawing changes:

    python design/v3/tools/make-peek.py
