# 7 Ants Games

The studio site: **Mo Mentum Mo Problems**, playable in the browser at
[play.7antsgames.com](https://play.7antsgames.com/?connect), and **Slot Theory**
([Steam](https://store.steampowered.com/app/4523160/Slot_Theory/)).

## Open it

Published at [7antsgames.com](https://7antsgames.com) with GitHub Pages from `main` → `/docs`
(`docs/CNAME`; DNS at Cloudflare: CNAME `@` and `www` → `dextrome.github.io`, DNS only). Preview locally by serving `docs`
(`python -m http.server 8080 -d docs`). No build step, no dependencies, no cookies. The only analytics is
cookieless, anonymous GoatCounter (`7antsgames.goatcounter.com`, script tag after `app.js` on each page, click events in `app.js`); fonts are self-hosted (Silkscreen and Space Grotesk, SIL Open Font License). The Slot
Theory trailers are self-hosted (`docs/assets/slot-theory/trailer-1.mp4` and `trailer-2.mp4`, 1080p60 H.264, re-encoded with x264 at CRF 30 from
`promo/steam_2_0` in the game's repo) and load only when someone presses play. The only things from other sites are the GoatCounter script and the live status from our own game server.

Every game and prototype we have made, with its effort and results, is mapped in `PROJECTS.md` (local only:
gitignored, because it holds sales figures; refresh its effort numbers with `python tools/project_map.py`).

## Pages

| URL | File | What it is |
| --- | --- | --- |
| `/` | `docs/index.html` | Studio home: the Mo Mentum Mo Problems hero, clips (first, right under the hero), challenge cards, pilots and toy, a Slot Theory teaser, the studio |
| `/momentummoproblems/` | `docs/momentummoproblems/index.html` | Mo Mentum Mo Problems: intro, fleet cards, the pub, maps, tutorial |
| `/momentummoproblems/momentum-physics/` | `docs/momentummoproblems/momentum-physics/index.html` | Guide: how flight works |
| `/slot-theory/` | `docs/slot-theory/index.html` | Slot Theory: trailer, gallery, how a run works, modes |
| `/slot-theory/how-to-play/` | `docs/slot-theory/how-to-play/index.html` | Guide: a first run |
| `/privacy/` | `docs/privacy/index.html` | Privacy notice: the online zone and this site (source: the game repo's `docs/privacy-notice.md`) |
| (any missing URL) | `docs/404.html` | Not found, not indexed |
| `/fuck-off/`, `/fuck-off/momentum-physics/` | `docs/fuck-off/` | Redirects to the two game pages above: their addresses before the game's rename (2026-12-06). Keep them, so old links and search results still land |

Every page has its own title, description, canonical URL, Open Graph/Twitter tags and JSON-LD
(`@graph`; the studio is `https://7antsgames.com/#organization`). Paths are root-relative
(`/assets/...`). `docs/sitemap.xml` lists the six indexable pages and `docs/robots.txt` points to it:
add a new page to both. Guides state only what the games really do; check facts against the
game before changing them.

## Update it

- Page copy and links: the files above. Play links go to `play.7antsgames.com`
  (`?connect&guest` online as a guest, `?tutorial`, `?mode=duel`). The "Pick a fight" cards use the page's other
  options (`difficulty=legendary`, `kills=1`, `tutorial=boss`; the whitelist is in the game's
  `tools/web/shell.html`). A `data-count` name on a play link names its GoatCounter click
  (`click-play-<name>`); clicks from a touch screen get `-touch` appended. The live zone takes guests
  (`dsb_server --guests`, since 2026-11-29), so online play needs no account; an account keeps the
  name and record. If the zone ever stops taking guests, the "no account" copy must go.
- Desktop download: `MoMentumMoProblems-Setup.exe` on this repo's latest GitHub release, built by the game repo's
  `tools/windows/package.ps1`. The pages link to `releases/latest/download/`, so only a release with a file
  of exactly that name may be "latest". GitHub counts
  the downloads (the site does not: the privacy page lists every click it counts). A protocol bump of the
  zone needs a new release with the deploy. Never push a page with the link before the file is there.
- Live from the pub: `app.js` fetches `https://play.7antsgames.com/status.json` (the game server's
  summary, served by its web gateway; the game repo's `docs/server-plan.md`, phase 6) every 20 s
  while the tab is visible, into `[data-live]` panels (the busiest pub's map, pilots, orbs, the last
  five kills) and `[data-live-eyebrow]` (`<n> pilots flying now`). Nothing shows until it answers,
  and it all goes when it stops. It has no count of humans, and a human in the kill feed is
  "a pilot": never show a number of humans. The privacy page mentions the fetch.
- Phones: `.desktop-only` / `.touch-only` swap on `(hover: none) and (pointer: coarse)`. A touch
  screen gets "Send me the link" (`data-share-link`: the Web Share API, else the clipboard) in place
  of the play buttons, which the game cannot use without a keyboard.
- Styling: `docs/style.css` (shared by every page). Clip reel, lightbox, trailer and the Mo'
  Mentum toy: `docs/app.js`; each feature runs only on pages that have its elements. After
  changing either, bump `?v=` where the pages include them.
- Media: `python tools/prepare_media.py` rebuilds `docs/assets` from the game projects
  (Mo Mentum Mo Problems clips rendered by the game's own `tools/media/make_media.py`, the HD fleet drawn by
  its `tools/art/hd_fleet.html`, Slot Theory's Steam gallery, the portrait hero video for phones).
  Needs ffmpeg, Pillow and Chrome or Edge. Name parts to rebuild only those:
  `python tools/prepare_media.py ships maps web`. The pages show WebP copies of the stills, sized
  for phones (`-400`, `-720`, `-800` widths go in `srcset`); the `web` part makes them from the JPEG/PNG
  files and needs only Pillow, so run it after rebuilding any other part. The homepage clip stills
  are lazy `<img class="clip-poster">` behind each video, not `poster=`, which would load them all up front.
- Profile icons in every footer: `docs/assets/icons/social.svg` (Simple Icons, CC0), one `<symbol>` per
  network. The same profile URLs are the Organization `sameAs` on the homepage; change both together.
- Share images: `python tools/make_og.py` renders `docs/assets/og/*.jpg` (1200x630) and
  `docs/assets/brand/logo.png` with Chrome or Edge and Pillow.
- Fleet cards: `python tools/ship_stats.py` writes them into `docs/momentummoproblems/index.html` from the
  game's `configs/dsb.cfg`. Run it after a balance change; edit the cards there, not in the page.

## Check it

`python tools/check_site.py` (standard library only) checks every page before a push: one H1,
unique titles and descriptions, canonical/OG/Twitter tags, valid JSON-LD with resolving `@id`s,
local links, anchors and images, alt text, sitemap and robots agreement, no em dashes, and
`node --check` on `app.js` when Node is installed. It also serves `docs` and fetches every path over
HTTP. It exits non-zero on any problem.

Copy rule: no em dashes.
