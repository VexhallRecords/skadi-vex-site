# Publishing the SKAÐI VEX site

Edit the release, film, collection, artwork or audience records in `content/`. Run `python3 tools/build.py` from the checkout, review the diff, and commit the generated pages with the source changes. GitHub Pages serves the resulting static files from the existing publishing branch. The pre-expansion site is preserved on `backup/pre-nordic-dominion`.

Keep the original HTML lyric bodies under `lyrics/<song>/`. The generator refreshes only its marked enrichment and common navigation. Preserve permanent slugs. Use the approved art, native dimensions and verified track, album or playlist URLs. Release dates and track order for the December 2026 launch were reconciled against the artist’s Apple Music Australia catalogue. Spotify matches came from the official artist discography and album track lists, and YouTube playlists and films from the official channel.

For the atlas, add a dated record to `content/pack.json`. Each country uses a Natural Earth ADM0_A3 code, achievement, ISO date and label-confirmed source. Optional cities and charts are lists of verified statements with metric, platform and period. Public source text must contain no personal data. The map geometry comes from Natural Earth 1:110m Admin 0 Countries (public domain). The publication date is calculated from the records. General milestone snapshots do not imply country-level listening.

Add verification tokens for the appropriate search-provider property to `content/verification.json` before regenerating. Submit the live /sitemap.xml from the label’s verified account.

Optional insights are disabled by default. The included example Worker receives only aggregate events. If the label enables it, deploy tools/analytics/worker.js on an approved same-origin route, bind a D1 database as DB, apply tools/analytics/schema.sql and put the route in content/analytics.json. Configure infrastructure log retention separately. Visitors can opt in and withdraw from /privacy/. Return visits are browser-session estimates. Outbound clicks measure departures, not streams. Query daily aggregate counts in the authorised database console. No public admin endpoint is exposed.
