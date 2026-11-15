# Launch runbook

Taking version 3 from the private preview to perfect10quicklube.com.
Written 2026-11-15. Nothing in here has been done yet.

The site is a Cloudflare Pages project, `perfect10quicklube-v3`, that deploys
whenever `main` is pushed. The domain's DNS is already in the same Cloudflare
account and currently points at no website, so there is no old site on it to
replace and no old addresses to redirect.

## The one thing that can go wrong quietly

There are two builds, and nothing on screen tells them apart.

| Build   | Command                                   | Says to search engines        |
|---------|-------------------------------------------|-------------------------------|
| staging | `python design/v3/tools/build.py staging` | stay away (noindex)           |
| launch  | `python design/v3/tools/build.py launch`  | index me, here is my address  |

A staging build on the real domain looks perfect and never appears in Google.
Every build ends by printing which one it is, and `launch-check.py` refuses a
build that is not what it claims to be.

## Before launch day

- [ ] Owner has read the prices on paper and signed them off.
- [ ] Owner has confirmed every photo on the site is the shop's own.
- [ ] Owner has read `/privacy` and `/accessibility`.
- [ ] Any copy changes from that review are in and deployed to the preview.

## Launch day, in this order

Steps marked **repo** are run from the repo root. Steps marked **dashboard**
are done by the account owner at dash.cloudflare.com.

1. **repo** Build the launch copy. It must end with `LAUNCH BUILD`.

       python design/v3/tools/build.py launch

2. **repo** Commit and push to `main`. Pages deploys it in about a minute.

3. **repo** Confirm the preview address is now serving the launch copy.

       python design/v3/tools/launch-check.py site --expect launch --live https://perfect10quicklube-v3.pages.dev

4. **dashboard** Workers & Pages → `perfect10quicklube-v3` → Custom domains →
   Set up a custom domain → `perfect10quicklube.com`. Cloudflare adds the DNS
   record itself. Do the same for `www.perfect10quicklube.com`.

5. **dashboard** Send `www` to the bare domain, so the site has one address:
   Rules → Redirect Rules → Create rule → the "Redirect from WWW to root"
   template → Deploy.

6. **dashboard** SSL/TLS → Edge Certificates: turn on Always Use HTTPS, and
   set Minimum TLS Version to 1.2.

7. **repo** Check what the real domain is actually serving. Every line must
   pass. It asks three times per page, because Cloudflare can hand out an old
   copy for a minute or two after a deploy.

       python design/v3/tools/launch-check.py site --expect launch --live https://perfect10quicklube.com

8. **repo** Mark the site as launched and push. From then on `build.py`
   refuses to make a staging build on `main`.

       python design/v3/tools/build.py mark-launched

## Straight after

9. **dashboard** One copy of the site, not three. Two old addresses are still
   answering and both should stop:
   - `perfect10quicklube-v3.pages.dev`: Bulk Redirects → redirect that host to
     `https://perfect10quicklube.com`. Branch previews keep their own
     addresses, so later review copies still work.
   - `perfect10quicklube.a-dane.workers.dev` (version 1): Workers & Pages →
     `perfect10quicklube` → Settings → Domains & Routes → disable workers.dev.

10. **Google Search Console** (search.google.com/search-console): add
    `perfect10quicklube.com` as a Domain property, verify through Cloudflare,
    then Sitemaps → submit `https://perfect10quicklube.com/sitemap.xml`, and
    URL Inspection → the home page → Request indexing.

11. **Bing Webmaster Tools** (bing.com/webmasters): Import from Google Search
    Console. Bing also feeds DuckDuckGo and ChatGPT search.

12. **dashboard** Email → DMARC Management → Enable. The domain has SPF and
    mail routing but no DMARC record, which is what stops someone else sending
    mail that claims to be from the shop.

13. Register the mascot's copyright within three months of launch day. Going
    public is what starts that clock.

## Deliberately not part of launch

- **The Google Business Profile website link stays where it is until December
  2026.** That is a decision already made. Do not change it at launch.
- Web analytics. If it is wanted, it is its own change: the script policy and
  the privacy page both have to change with it.
- Moving the AMSOIL film to R2 so it can be scrubbed. Needs a bucket first.

## If something is wrong after launch

- **The site is broken:** Workers & Pages → `perfect10quicklube-v3` →
  Deployments → the last good one → Rollback. About thirty seconds.
- **Launched too early:** remove the custom domains in the dashboard. The
  site goes back to being a preview only.

## After launch, every change

Edit `design/v3/concept-c.html`, then:

    python design/v3/tools/build.py launch
    git add -A && git commit && git push
    python design/v3/tools/launch-check.py site --expect launch --live https://perfect10quicklube.com

To show the shop a change before it goes live, make it on a branch. Pages
gives every branch its own preview address, hidden from search, and
`build.py staging` is allowed there.
