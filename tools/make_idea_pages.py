"""Write the next-game test pages, docs/next/<idea>/index.html, one per candidate.

Each page shows one candidate's short hook clip (docs/assets/next/<idea>/clip.mp4: the wide cut of a fresh,
purpose-made render, made under E:/trailer-production/<idea>/; see each edit.py there), what the game would be, and asks "Should we make it?". GoatCounter counts the answers
(want-<idea>, pass-<idea>), the Discord click (discord-<idea>), the link to a playable build if there is one
(play-<idea>) and whether the clip held the visitor for
10 seconds (watch10-<idea>); see app.js. An idea with "variants" has one clip per version
(clip-<version>.mp4, poster-<version>.webp; poster.jpg is the share image): each visitor sees one, picked at
random or named by the link (?world=<version> or utm_content=<version>), votes and watch10 are also counted per
version (want-<idea>-<version>), and after voting a second question asks which version they prefer
(world-<pick>-<vote>-<idea>). It also writes docs/next/index.html, the list of all candidates ("card" is
each one's line there), shuffled on every visit; opening one from it counts open-<idea>. The idea pages do
not link back to the list, so a visitor from an ad stays on the idea it was paid for. The pages are noindex
and stay out of the sitemap: ads and posts link to them directly, with utm_ tags, so GoatCounter can tell
the channels apart.

Edit IDEAS below and run: python tools/make_idea_pages.py
"""
from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SITE = "https://7antsgames.com"
DISCORD = "https://discord.com/invite/cEnnAErRvW"
ASSET_V = "14"  # the ?v= of style.css and app.js on every page

IDEAS = [
    {
        "id": "murderbox",
        "title": "Murderbox",
        "tag": "Sixteen squares. One terrible machine.",
        "card": "Draft parts onto a 4x4 war machine and let it fight, until its own heat gets it.",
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
        "card": "A little truck tows everything you own through a dangerous desert, and every trailer makes it harder to steer.",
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
        "tag": "A tower defense game where you grow organisms.",
        "card": "Plant organisms beside the path and grow them. Each enemy is several creatures stacked together, and you kill them one at a time.",
        "page_title": "Meldkin: a tower defense game where you grow organisms",
        "description": "Plant organisms beside the path, grow them along upgrade paths and kill enemies made of several creatures stacked together. Meldkin is a game we might make next.",
        "label": "Playable prototype. The late-wave defense in this clip is set up for the camera; the combat is the game's own.",
        "pitch": "You plant organisms beside the path and grow each one along its own upgrade paths. Each enemy is several creatures stacked together: when you kill the outer one, the next one keeps walking. As the waves get denser you pair organisms that cover each other's weak spots, and what you earn buys upgrades that carry over into later runs.",
        "loop": [
            "Buy an organism and plant it beside the path.",
            "Choose which of its upgrade paths to grow.",
            "Kill the creatures in each enemy stack and deal with their special defenses.",
            "Survive the waves and spend the XP on upgrades for later runs.",
        ],
        "poster_alt": "Meldkin organisms clustered at the centre of a spiral path, attacking a line of stacked enemies",
        "play": ("https://7antsgames.itch.io/meldkin", "Play the prototype free on itch.io", "Windows and Android"),
    },
    {
        "id": "gen-300",
        "title": "GEN 300",
        "tag": "Train the AI pilot that flies your ship.",
        "card": "You train the AI pilot that flies your ship, then send it to fight AIs that other players trained.",
        "page_title": "GEN 300: train an AI pilot, then send it to fight",
        "description": "You train the AI that flies your ship, one generation at a time, then send it to fight AIs that other players trained. GEN 300 is a game we might make next.",
        "label": "Concept film: everything in this clip is staged to show the idea. There is no playable game yet.",
        "pitch": "An AI pilot flies your ship, and you train it. You watch a generation fly, decide what it gets rewarded for (dodging, aiming, keeping its distance) and run the next one. In the clip, generation 1 flies into the walls and generation 300 dodges the bullets. Then it fights the AIs that other players trained.",
        "loop": [
            "Watch how a generation of your pilots flies.",
            "Set what they are rewarded for: dodging, aiming, keeping their range.",
            "Train the next generation and watch the fitness curve climb.",
            "Send your best pilot into the arena against other players' AIs.",
        ],
        "poster_alt": "A trained AI pilot at generation 300 flies its ship through a space arena, with its fitness curve and reward settings beside it",
    },
    {
        "id": "shopkeeper-online",
        "title": "Shopkeeper Online",
        "tag": "A shop game where every customer is a bot.",
        "card": "Run the shop in an MMO where every player is a bot, and every bot follows the patch notes.",
        "page_title": "Shopkeeper Online: run the shop in an MMO full of bots",
        "description": "Run the shop in an MMO where every player is a bot. When a patch nerfs an item they all sell it to you, and when the next patch buffs it they all want it back. Shopkeeper Online is a game we might make next.",
        "label": "Concept film: everything in this clip is staged to show the idea. There is no playable game yet.",
        "pitch": "You run the shop in an online game where every player is a bot, and the bots all follow the patch notes. When a patch nerfs an item, the whole server lines up to dump it at your window for whatever you offer. When the next patch buffs it, they all come back to buy it, at whatever you ask. You set your prices and build up stock before each patch.",
        "loop": [
            "Buy loot cheap from the bots at your WE BUY window.",
            "Sell it back for more at your WE SELL window.",
            "Read each patch: after a nerf the bots sell, after a buff they buy.",
            "Set your prices before the bots arrive, then stock up for the next patch.",
        ],
        "poster_alt": "A crowd of bots jams the WE SELL window of a shop as fire staffs sell for 400 gold",
        "variants": [("fantasy", "Fantasy town"), ("scifi", "Space station")],
        "variant_q": "One more: which world would you rather run the shop in?",
    },
    {
        "id": "collision-course",
        "title": "Collision Course",
        "tag": "An arena game where you throw monsters at each other.",
        "card": "Grab a monster and throw it at the others. The collisions use real physics, so one throw can hit a whole group.",
        "page_title": "Collision Course: throw monsters at each other",
        "description": "Grab a monster and throw it at the others. Bombers explode, Goo sticks to what it touches and Bouncers bounce off the walls. Collision Course is a game we might make next.",
        "label": "Playable prototype. The setup in this clip is staged for the camera; the physics is the game's own.",
        "pitch": "You fight by picking up monsters and throwing them at the other monsters. Bombers explode when they hit something, Goo sticks to whatever it touches and pulls bodies together, and Bouncers bounce off the walls. Crushers are too heavy to pick up, so you hit them with the others. The collisions use real physics, so a throw into a crowd can hit many monsters at once. In the clip, one Bomber hits 18.",
        "loop": [
            "Pick up a monster that is small enough to carry.",
            "Hold the button to charge the throw, aim it and let go.",
            "The monster you throw knocks into the others, and they knock into more.",
            "Kill every monster to clear the arena, then start the next one.",
        ],
        "poster_alt": "A thrown Bomber has set off explosions in a pile of monsters, with the caption ONE THROW HIT 18 MONSTERS",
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
      <video data-watch="{id}"{variants_attr} src="/assets/next/{id}/{clip}" poster="/assets/next/{id}/{poster}" width="1280" height="720" controls muted loop playsinline preload="metadata" aria-label="{title}: a short gameplay clip"></video>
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
{world}          <a class="btn btn-discord" href="{discord}" data-discord>Join the Discord</a>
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


INDEX = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#05060a">
<meta name="robots" content="noindex">
<title>Games we might make next | 7 Ants Games</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{site}/next/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="7 Ants Games">
<meta property="og:title" content="Games we might make next">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{site}/next/">
<meta property="og:image" content="{site}/assets/next/{share}/poster.jpg">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="720">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Games we might make next">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{site}/assets/next/{share}/poster.jpg">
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
<section class="idea" aria-labelledby="next-title">
  <div class="wrap">
    <div class="idea-head">
      <p class="kicker pixel">Our next game</p>
      <h1 id="next-title">Games we might make next<span class="idea-tag">Watch the clips. Tell us which ones you'd play.</span></h1>
    </div>
    <p class="lede">We are choosing our next game. Each candidate has a short clip and asks one question: should we make it? One click on its page tells us.</p>
    <ul class="next-grid" data-shuffle>
{cards}
    </ul>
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
  <span>No cookies. Anonymous page counts by GoatCounter, nothing personal.</span>
</footer>
</body>
</html>
"""

INDEX_DESCRIPTION = ("7 Ants Games is choosing its next game. Watch a short clip of each candidate and tell us "
                     "which ones you would play.")


def card(idea: dict) -> str:
    """One candidate on the /next/ list: its poster, what kind of clip it is, and a line about the game.
    Opening it is counted as open-<idea> (see app.js); the list's order is shuffled on every visit."""
    e = lambda s: html.escape(s, quote=True)
    names = [v for v, _ in idea.get("variants", [])]
    poster = f"poster-{names[0]}.webp" if names else "poster.webp"
    kind = idea["label"].split(":")[0].split(".")[0]          # "Playable prototype" or "Concept film"
    return (f'      <li class="next-card"><a href="/next/{idea["id"]}/" data-open="{idea["id"]}">'
            f'<img src="/assets/next/{idea["id"]}/{poster}" alt="" width="1280" height="720" loading="lazy">'
            f'<span class="next-card-body"><span class="next-kind">{e(kind)}</span>'
            f'<span class="next-name">{e(idea["title"])}</span><span class="next-tag">{e(idea["tag"])}</span>'
            f'<span class="next-line">{e(idea["card"])}</span><span class="next-go">Watch and vote</span>'
            f'</span></a></li>')


def play_block(idea: dict) -> str:
    """Optional link to a playable build (counted as play-<idea>, see app.js)."""
    if "play" not in idea:
        return ""
    url, text, platforms = idea["play"]
    e = lambda s: html.escape(s, quote=True)
    return (f'        <p class="idea-play"><a class="btn btn-ghost" href="{e(url)}" data-play>{e(text)}</a>'
            f'<span>{e(platforms)}</span></p>\n')


def world_block(idea: dict) -> str:
    """For an idea with versions: after the vote, which one would they rather play (see app.js)."""
    if "variants" not in idea:
        return ""
    e = lambda s: html.escape(s, quote=True)
    picks = "".join(
        f'            <button class="idea-world-pick" type="button" data-world="{e(v)}">'
        f'<img src="/assets/next/{idea["id"]}/poster-{e(v)}.webp" alt="" width="1280" height="720" loading="lazy">'
        f'<span>{e(label)}</span></button>\n' for v, label in idea["variants"])
    return (f'          <div class="idea-world">\n            <p class="idea-world-q">{e(idea["variant_q"])}</p>\n'
            f'            <div class="idea-world-row">\n{picks}            </div>\n          </div>\n')


def main() -> None:
    e = lambda s: html.escape(s, quote=True)
    for idea in IDEAS:
        out = DOCS / "next" / idea["id"] / "index.html"
        names = [v for v, _ in idea.get("variants", [])]
        files = ["poster.jpg"] + ([f"clip-{v}.mp4" for v in names] + [f"poster-{v}.webp" for v in names] if names
                                  else ["clip.mp4", "poster.webp"])
        for f in files:
            if not (DOCS / "assets" / "next" / idea["id"] / f).exists():
                raise SystemExit(f"missing docs/assets/next/{idea['id']}/{f}")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(PAGE.format(
            id=idea["id"], title=e(idea["title"]), tag=e(idea["tag"]), page_title=e(idea["page_title"]),
            description=e(idea["description"]), label=e(idea["label"]), pitch=e(idea["pitch"]),
            loop="\n".join(f"          <li>{e(step)}</li>" for step in idea["loop"]),
            poster_alt=e(idea["poster_alt"]), url=f"{SITE}/next/{idea['id']}/", site=SITE, v=ASSET_V,
            want=e(WANT), pass_=e(PASS), discord=DISCORD, play=play_block(idea), world=world_block(idea),
            clip=f"clip-{names[0]}.mp4" if names else "clip.mp4",
            poster=f"poster-{names[0]}.webp" if names else "poster.webp",
            variants_attr=f' data-variants="{" ".join(names)}"' if names else "",
        ), encoding="utf-8", newline="\n")
        print(f"wrote {out.relative_to(ROOT).as_posix()}")
    out = DOCS / "next" / "index.html"
    out.write_text(INDEX.format(
        description=e(INDEX_DESCRIPTION), site=SITE, v=ASSET_V, discord=DISCORD, share=IDEAS[0]["id"],
        cards="\n".join(card(idea) for idea in IDEAS),
    ), encoding="utf-8", newline="\n")
    print(f"wrote {out.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
