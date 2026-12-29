"""Build docs/assets from the game projects' own media.

Sources (local, not in this repo):
  E:/DexSpace/build/media/      Mo Mentum Mo Problems clips and videos (rendered by the game, tools/media/make_media.py)
  E:/DexSpace/tools/art/        the HD fleet, drawn in code by hd_fleet.html
  E:/SlotTheory/promo_images/   Slot Theory's Steam gallery (the 2026-11-18 captures, game 1.9.4) and logo

Needs ffmpeg on PATH, Pillow and Chrome or Edge.
Run: python tools/prepare_media.py [hero clips fights maps ships slot web]   (default: all of them)
`web` only makes the WebP copies from what is already in docs/assets; run it after any other part.
"""
from __future__ import annotations

import base64
import io
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "assets"
DEX = Path("E:/DexSpace")
SLOT = Path("E:/SlotTheory")
CLIPS = DEX / "build/media/clips"
VIDEOS = DEX / "build/media/videos"

# (output name, source clip, caption version, start s, length s)
REEL = [
    ("tutorial-boss", "feature-tutorial-boss", "loud", 0, 30),
    ("momentum", "mech-momentum", "loud", 0, 30),
    ("bot-pilots", "feature-bot-pilots", "plain", 0, 30),
    ("hundred-pilots", "feature-100-pilots", "plain", 0, 30),
    ("burst", "mech-burst", "plain", 0, 30),
    ("orbs", "mech-orbs", "plain", 0, 30),
]
# The "Pick a fight" cards: short silent loops played and filmed by the game (--capture), no HUD, own
# maps only. (name, client options, first tick, seconds). The seeds and ticks are moments picked by eye
# from client 29b334b: a change to the physics or the bots needs new ones.
DRIFT = DEX / "assets/maps/drift.lvl"
FIGHTS = [
    ("legendary", ["--seed", "7", "--mode", "duel", "--ship", "swift", "--opponent", "duelist", "--opponent-ship", "bastion",
                   "--difficulty", "legendary", "--demo", "duelist", "--demo-difficulty", "legendary", "--kills", "50",
                   "--map", str(DRIFT)], 3890, 5),
    ("sudden-death", ["--seed", "11", "--mode", "duel", "--ship", "wraith", "--opponent", "duelist", "--opponent-ship", "shrike",
                      "--difficulty", "hard", "--demo", "duelist", "--demo-difficulty", "legendary", "--kills", "50",
                      "--map", str(DRIFT)], 3150, 5),
    ("boss", ["--seed", "1", "--tutorial", "boss", "--ship", "swift", "--demo", "duelist"], 2300, 5),
    ("orbs", ["--seed", "3", "--mode", "pub", "--pub-map", "hollow", "--ship", "mantis", "--demo", "duelist",
              "--demo-difficulty", "legendary", "--society-epoch", "1800000000", "--camera", "0:ship:21"], 4770, 5),
]
MAPS = [("hollow", 0.30), ("compass", 0.45), ("bulwark", 0.40), ("drift", 0.45)]
# The game's fleet page draws each hull at 64 px in an 80 px cell; here four times that, for the web.
SHIP_CELL, SHIP_MASTER, SHIP_OUTLINE_PX = 320, 256, 3
SHIP_WEB = 240
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]
SLOT_SHOTS = [
    "01_breach_aegis", "02_choose_your_tower", "03_nyx7_bass_drop", "05_astra_singularity",
    "06_draft_your_modifiers", "07_detonator_chain_explosions", "08_rift_warp", "10_warden_lockdown",
]
# (trailer number, second of its poster frame)
SLOT_TRAILERS = [("1", "30.2"), ("2", "14.75")]


def ff(*args: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def caption_gap(name: str, at: float) -> float:
    """The moment between two captions of a clip nearest to the fraction `at` of its length."""
    spec = json.loads((DEX / "tools/media/specs" / f"{name}.json").read_text(encoding="utf-8"))
    cues = spec["captions"]
    gaps = [(a[1] + b[0]) / 2 for a, b in zip(cues, cues[1:]) if b[0] > a[1]]
    return min(gaps, key=lambda t: abs(t - spec["duration_s"] * at))


def render_ships(out: Path) -> None:
    """Draw the game's HD hulls with its own page, nose up, at four times the game's size."""
    page = (DEX / "tools/art/hd_fleet.html").read_text(encoding="utf-8")
    page = page.replace("const CELL = 80, MASTER = 64,", f"const CELL = {SHIP_CELL}, MASTER = {SHIP_MASTER},")
    page, found = re.subn(r"const sheet = document\.getElementById\('view'\);.*?toDataURL\('image/png'\);",
                          "document.getElementById('sheet').textContent = NAMES.map(n => "
                          "n + '=' + cell(n, 0).toDataURL('image/png')).join(' ');", page, flags=re.S)
    if found != 1:
        raise SystemExit("hd_fleet.html: the sheet code has changed")
    browser = next(b for b in BROWSERS if Path(b).exists())
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        path = Path(tmp) / "fleet.html"
        path.write_text(page, encoding="utf-8")
        dom = subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-first-run",
                              f"--user-data-dir={tmp}/profile", "--virtual-time-budget=20000",
                              "--dump-dom", path.as_uri()],
                             capture_output=True, text=True, timeout=300, check=True).stdout
    hulls = re.findall(r"([A-Za-z]+)=data:image/png;base64,([A-Za-z0-9+/=]+)", dom)
    if len(hulls) != 8:
        raise SystemExit(f"hd_fleet.html: expected 8 hulls, got {len(hulls)}")
    for name, data in hulls:
        hull = Image.open(io.BytesIO(base64.b64decode(data))).convert("RGBA")
        # The game's exporter (tools/art/export_assets.py, 2026-12-07) softens each 80 px frame: it
        # blends the paint with a 48x48 sample of the frame and tones down the brightest highlights.
        # The same here: the same 48x48 grid over the cell, so the detail is grouped at the same scale
        # relative to the hull, scaled back up smoothly (at four times the size, the game's nearest
        # scaling would show as blocks the game never draws).
        paint = hull.resize((48, 48), Image.HAMMING).resize(hull.size, Image.BICUBIC)
        weight = paint.getchannel("A").point(lambda a: round(.74 * a))
        colour = Image.composite(paint.convert("RGB"), hull.convert("RGB"), weight)
        colour = colour.point(lambda c: round(c - .15 * max(c - 108, 0)))
        hull.paste(colour, (0, 0), hull.getchannel("A"))
        # The page's outline is one pixel at any size: thicken it to the game's proportion.
        grown = hull.getchannel("A").filter(ImageFilter.MaxFilter(SHIP_OUTLINE_PX * 2 + 1))
        ship = Image.new("RGBA", hull.size, (5, 6, 10, 0))
        ship.paste((5, 6, 10, 255), mask=grown)
        ship.alpha_composite(hull)
        ship.save(out / f"{name.lower()}.png", optimize=True)


def main() -> int:
    parts = set(sys.argv[1:]) or {"hero", "clips", "fights", "maps", "ships", "slot", "web"}
    fo = OUT / "momentummoproblems"
    st = OUT / "slot-theory"
    for d in (fo / "clips", fo / "fights", fo / "maps", fo / "ships", st):
        d.mkdir(parents=True, exist_ok=True)

    # Hero: a busy stretch of a 16 v 16 pub on The Hollow, between two of its captions (38 to 56 s),
    # centre-cropped (the camera follows a pilot, so the action is in the middle), silent, small.
    if "hero" in parts:
        hero_src = VIDEOS / "video-pub-hollow.plain.mp4"
        vf = "crop=1280:720,setsar=1"
        ff("-ss", "38", "-t", "18", "-i", str(hero_src), "-an", "-vf", vf, "-c:v", "libx264",
           "-crf", "27", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           str(fo / "hero.mp4"))
        # Portrait screens crop the 16:9 hero to its middle anyway (object-fit: cover), so they get
        # that middle strip at the same pixel density: about a third of the bytes. The page picks
        # it with <source media="(orientation: portrait)">.
        ff("-ss", "38", "-t", "18", "-i", str(hero_src), "-an", "-vf", vf + ",crop=406:720", "-c:v", "libx264",
           "-crf", "27", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           str(fo / "hero-portrait.mp4"))
        ff("-ss", "42", "-i", str(hero_src), "-frames:v", "1", "-vf", vf, "-q:v", "4", str(fo / "hero.jpg"))

    # Vertical clips: drawn at 540x960 and doubled by the recorder, so 540x960 loses nothing.
    if "clips" in parts:
        for name, src, version, start, length in REEL:
            path = CLIPS / f"{src}.{version}.mp4"
            vf = "scale=540:960:flags=neighbor"
            ff("-ss", str(start), "-t", str(length), "-i", str(path), "-vf", vf, "-c:v", "libx264",
               "-crf", "26", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
               "-movflags", "+faststart", str(fo / "clips" / f"{name}.mp4"))
            ff("-ss", "4", "-i", str(path), "-frames:v", "1", "-vf", vf, "-q:v", "4",
               str(fo / "clips" / f"{name}.jpg"))

    if "fights" in parts:
        client = DEX / "build/msvc-release/src/client/dsb_client.exe"
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            for name, options, tick, seconds in FIGHTS:
                data = Path(tmp) / name
                data.mkdir()
                subprocess.run([str(client), "--capture", str(data / "run"), "--capture-fps", "30", "--capture-scale", "2",
                                "--hud", "none", "--data-dir", str(data), "--settings", str(data / "settings.txt"), *options,
                                "--capture-from-tick", str(tick), "--capture-to-tick", str(tick + seconds * 100)],
                               check=True, stdout=subprocess.DEVNULL, timeout=600)
                crop = "crop=960:600,scale=640:400:flags=area,setsar=1"
                out = fo / "fights" / f"{name}.mp4"
                ff("-i", str(data / "run.mp4"), "-an", "-vf", crop, "-c:v", "libx264", "-crf", "27", "-preset", "slow",
                   "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out))
                ff("-ss", f"{seconds * 0.6:.2f}", "-i", str(out), "-frames:v", "1", "-q:v", "3", str(out.with_suffix(".jpg")))

    # Map stills from the map tours, taken between two captions.
    if "maps" in parts:
        for name, at in MAPS:
            ff("-ss", f"{caption_gap(f'map-{name}', at):.2f}", "-i", str(CLIPS / f"map-{name}.plain.mp4"),
               "-frames:v", "1", "-vf", "scale=540:960:flags=neighbor", "-q:v", "3",
               str(fo / "maps" / f"{name}.jpg"))

    if "ships" in parts:
        render_ships(fo / "ships")

    # Slot Theory: native 2560x1440 Steam captures, resized for the web.
    if "slot" in parts:
        gallery = SLOT / "promo_images/screenshots/steam_gallery_2026_11_18/gallery"
        for shot in SLOT_SHOTS:
            im = Image.open(gallery / f"{shot}.png").convert("RGB")
            im.resize((1600, 900), Image.LANCZOS).save(st / f"{shot}.jpg", quality=84, optimize=True)
            im.resize((640, 360), Image.LANCZOS).save(st / f"{shot}.thumb.jpg", quality=80, optimize=True)
        # The posters of the two 2.0 trailers: a shot without captions from each.
        for n, at in SLOT_TRAILERS:
            ff("-ss", at, "-i", str(SLOT / f"promo/steam_2_0/Slot-Theory-Trailer{n}.mp4"),
               "-frames:v", "1", "-vf", "scale=1600:900", "-q:v", "4", str(st / f"trailer-{n}.jpg"))
        logo = Image.open(SLOT / "promo_images/promo/slot_theory_logo_oneline.png")
        logo.thumbnail((1100, 1100), Image.LANCZOS)
        logo.save(st / "logo.png", optimize=True)
        logo.save(st / "logo.webp", quality=88, method=6)  # a quarter of the PNG; the page offers both

    # WebP copies of the stills above, sized for how the pages show them (phones first). Made from
    # the files in docs/assets, so this part runs without the game projects.
    if "web" in parts:
        def webp(src: Path, dst: Path, width: int | None = None, quality: int = 78) -> None:
            im = Image.open(src)
            im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
            if width and im.width > width:
                im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
            im.save(dst, quality=quality, method=6)
        webp(fo / "hero.jpg", fo / "hero.webp")
        for name, *_ in REEL:
            webp(fo / "clips" / f"{name}.jpg", fo / "clips" / f"{name}.webp")
        for name, *_ in FIGHTS:
            webp(fo / "fights" / f"{name}.jpg", fo / "fights" / f"{name}.webp")
        for name, _ in MAPS:
            webp(fo / "maps" / f"{name}.jpg", fo / "maps" / f"{name}.webp")
        # Fleet cards show hulls at 92 px and the hero's U at most about 120 px: 240 px covers both at 2x.
        for png in sorted((fo / "ships").glob("*.png")):
            webp(png, png.with_suffix(".webp"), SHIP_WEB, quality=85)
        webp(st / "logo.png", st / "logo-720.webp", 720, quality=88)
        for n, _ in SLOT_TRAILERS:
            webp(st / f"trailer-{n}.jpg", st / f"trailer-{n}.webp")
            webp(st / f"trailer-{n}.jpg", st / f"trailer-{n}-800.webp", 800)
        for shot in SLOT_SHOTS:
            webp(st / f"{shot}.thumb.jpg", st / f"{shot}.thumb.webp")
            webp(st / f"{shot}.thumb.jpg", st / f"{shot}.thumb-400.webp", 400)

    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"assets: {total / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
