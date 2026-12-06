"""Write the next-game test pages, docs/next/<idea>/index.html, one per candidate.

Each page shows one candidate's short hook clip (docs/assets/next/<idea>/clip.mp4: the wide cut of a fresh,
purpose-made render, made under E:/trailer-production/<idea>/; see each edit.py there), what the game would be, and asks "Should we make it?". GoatCounter counts the answers
(want-<idea>, pass-<idea>), the Discord click (discord-<idea>), the link to a playable build if there is one
(play-<idea>) and whether the clip held the visitor for
10 seconds (watch10-<idea>); see app.js. The pages are noindex and stay out of the sitemap: ads and posts
link to them directly, with utm_ tags, so GoatCounter can tell the channels apart.

Edit IDEAS below and run: python tools/make_idea_pages.py
"""
from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SITE = "https://7antsgames.com"
DISCORD = "https://discord.com/invite/cEnnAErRvW"
ASSET_V = "12"  # the ?v= of style.css and app.js on every page

IDEAS = [
    {
        "id": "murderbox",
        "title": "Murderbox",
        "tag": "Sixteen squares. One terrible machine.",
        "page_title": "Murderbox: build a tiny war machine",
        "description": "Sixteen squares, one terrible machine. Murderbox is a game we might make next: draft parts onto a 4x4 combat machine and watch it fight.",
        "label": "Playable prototype. The builds and enemy waves in this clip are set up for the camera; the fighting is the game's own.",
        "pitch": "Draft parts onto a tiny 4x4 machine and let it fight for you. Weapons share the energy, power makes heat, and every module changes the ones beside it. A Demon Reactor makes the guns next to it fire faster, until the heat starts cooking its neighbours.",
        "loop": [
            "Draft a module, an upgrade or a mutation.",
            "Fit it on the 4x4 grid, next to the parts it makes stronger.",
            "Watch the machine fight while energy and heat build up.",
            "Survive the wave, then rebuild for the next one.",
        ],
        "poster_alt": "A Murderbox machine on its 4x4 grid sets off an emergency vent blast",
    },
    {
        "id": "tiny-convoy",
        "title": "Tiny Convoy",
        "tag": "Take everything. Regret it later.",
        "page_title": "Tiny Convoy: take everything, regret it later",
        "description": "A little truck tows everything you own through the desert. Tiny Convoy is a game we might make next. Should we?",
        "label": "Concept film: everything in this clip is staged to show the idea. There is no playable game yet.",
        "pitch": "A little truck tows everything you own through a dangerous desert. Every trailer you hitch is useful, and every one makes the convoy heavier, slower and harder to steer. The decisive moment is knowing when to cut something valuable loose to save the rest.",
        "loop": [
            "Drive a small truck along a hostile route.",
            "Hitch the salvage you find and grow the chain.",
            "Handle the weight and swing you just created.",
            "Cut cargo loose when surviving matters more than keeping it.",
        ],
        "poster_alt": "An overloaded Tiny Convoy stalls at a canyon edge with the choice to keep pulling or cut loose",
    },
    {
        "id": "meldkin",
        "title": "Meldkin",
        "tag": "Grow a defense. Peel the enemy apart.",
        "page_title": "Meldkin: grow a living defense",
        "description": "Plant living defenses, grow them along upgrade paths and peel enemies apart layer by layer. Meldkin is a game we might make next.",
        "label": "Playable prototype. The late-wave defense in this clip is set up for the camera; the combat is the game's own.",
        "pitch": "Plant living defenses beside the path and grow each one along its own upgrade paths. Enemies come as stacked bodies: strip the front layer and the next creature keeps walking. Pair organisms that cover each other as the waves get denser, and spend what you earn on upgrades that carry into every future run.",
        "loop": [
            "Buy an organism and plant it beside the path.",
            "Choose which of its upgrade paths to grow.",
            "Strip enemy layers and answer their special defenses.",
            "Survive the waves, earn XP and unlock upgrades for future runs.",
        ],
        "poster_alt": "Meldkin organisms clustered at the centre of a spiral path, attacking a line of layered enemies",
        "play": ("https://7antsgames.itch.io/meldkin", "Play the prototype free on itch.io", "Windows and Android"),
    },
]

WANT = "Thanks! That is exactly what we needed to know. Join the Discord to hear what happens next."
PASS = "Thanks for saying so: that helps just as much. If you want to tell us why, we read everything on the Discord."

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#05060a">
<meta name="robots" content="noindex">
<title>{page_title} | 7 Ants Games</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="7 Ants Games">
<meta property="og:title" content="{page_title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}/assets/next/{id}/poster.jpg">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="720">
<meta property="og:image:alt" content="{poster_alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{page_title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{site}/assets/next/{id}/poster.jpg">
<meta name="twitter:image:alt" content="{poster_alt}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css?v={v}">
<script src="/app.js?v={v}" defer></script>
<script data-goatcounter="https://7antsgames.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav" id="nav">
  <a class="brand" href="/">
    <svg class="brand-mark" viewBox="0 0 32 32" aria-hidden="true"><path d="M7 6h18l-9 21" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linejoin="round"/><circle cx="23.5" cy="21" r="2.6"/><circle cx="26.8" cy="25.6" r="2"/><circle cx="20.6" cy="26.4" r="1.6"/></svg>
    <span>7 Ants Games</span>
  </a>
  <nav aria-label="Main">
    <a href="/momentummoproblems/">Mo Mentum Mo Problems</a>
    <a href="/slot-theory/">Slot Theory</a>
    <a href="/#studio">Studio</a>
  </nav>
</header>

<main id="main">
<section class="idea" aria-labelledby="idea-title" data-idea="{id}">
  <div class="wrap">
    <div class="idea-head">
      <p class="kicker pixel">A game we might make next</p>
      <h1 id="idea-title">{title}<span class="idea-tag">{tag}</span></h1>
    </div>

    <div class="idea-clip">
      <video data-watch="{id}" src="/assets/next/{id}/clip.mp4" poster="/assets/next/{id}/poster.webp" width="1280" height="720" controls muted loop playsinline preload="metadata" aria-label="{title}: a short gameplay clip"></video>
    </div>
    <p class="idea-label">{label}</p>

    <div class="idea-body">
      <div>
        <p>{pitch}</p>
        <h2>How it would play</h2>
        <ol class="idea-loop">
{loop}
        </ol>
{play}      </div>
      <div class="idea-ask">
        <h2>Should we make it?</h2>
        <p>We are choosing our next game, and this is one of the candidates. One click tells us whether to build it.</p>
        <div class="cta-row">
          <button class="btn btn-gold btn-big" type="button" data-vote="want" data-thanks="{want}">I'd play this</button>
          <button class="btn btn-ghost btn-big" type="button" data-vote="pass" data-thanks="{pass_}">Not for me</button>
        </div>
        <div class="idea-thanks" hidden>
          <p role="status"></p>
          <a class="btn btn-discord" href="{discord}" data-discord>Join the Discord</a>
        </div>
      </div>
    </div>
  </div>
</section>
</main>

<footer class="foot">
  <span>© 2026 7 Ants Games</span>
  <nav aria-label="Site">
    <a href="/">Home</a>
    <a href="/slot-theory/">Slot Theory</a>
    <a href="/momentummoproblems/">Mo Mentum Mo Problems</a>
    <a href="{discord}">Discord</a>
    <a href="/privacy/">Privacy</a>
  </nav>
  <span>No cookies. Anonymous page counts by GoatCounter, nothing personal. The clip is hosted here.</span>
</footer>
</body>
</html>
"""


def play_block(idea: dict) -> str:
    """Optional link to a playable build (counted as play-<idea>, see app.js)."""
    if "play" not in idea:
        return ""
    url, text, platforms = idea["play"]
    e = lambda s: html.escape(s, quote=True)
    return (f'        <p class="idea-play"><a class="btn btn-ghost" href="{e(url)}" data-play>{e(text)}</a>'
            f'<span>{e(platforms)}</span></p>\n')


def main() -> None:
    e = lambda s: html.escape(s, quote=True)
    for idea in IDEAS:
        out = DOCS / "next" / idea["id"] / "index.html"
        for f in ("clip.mp4", "poster.jpg", "poster.webp"):
            if not (DOCS / "assets" / "next" / idea["id"] / f).exists():
                raise SystemExit(f"missing docs/assets/next/{idea['id']}/{f}")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(PAGE.format(
            id=idea["id"], title=e(idea["title"]), tag=e(idea["tag"]), page_title=e(idea["page_title"]),
            description=e(idea["description"]), label=e(idea["label"]), pitch=e(idea["pitch"]),
            loop="\n".join(f"          <li>{e(step)}</li>" for step in idea["loop"]),
            poster_alt=e(idea["poster_alt"]), url=f"{SITE}/next/{idea['id']}/", site=SITE, v=ASSET_V,
            want=e(WANT), pass_=e(PASS), discord=DISCORD, play=play_block(idea),
        ), encoding="utf-8", newline="\n")
        print(f"wrote {out.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
