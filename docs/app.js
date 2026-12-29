"use strict";
// One script for every page. Each feature looks for its own elements and does nothing on a page
// without them, so a page carries only the markup it needs.
(function () {
  document.documentElement.classList.add("js");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---- Nav background once the page scrolls ----
  const nav = document.getElementById("nav");
  if (nav) {
    const onScroll = () => nav.classList.toggle("scrolled", window.scrollY > 40);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // ---- Reveal on scroll ----
  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !reduced) {
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("in"));
  }

  // ---- Hero video: still frame for reduced motion ----
  // The sources ask for (prefers-reduced-motion: no-preference), so a current browser downloads
  // nothing then; this covers browsers that ignore media on <source>.
  const hero = document.querySelector(".hero-video");
  if (hero && reduced) { hero.removeAttribute("autoplay"); hero.pause(); }

  // ---- Clip reel: plays what is on screen, muted; one clip at a time has sound ----
  const clips = Array.from(document.querySelectorAll(".clip")).filter((c) => c.querySelector("video") && c.querySelector(".sound"));
  let voiced = null;
  function setSound(clip, on) {
    const video = clip.querySelector("video");
    const button = clip.querySelector(".sound");
    video.muted = !on;
    button.setAttribute("aria-pressed", on ? "true" : "false");
    if (on) { voiced = clip; video.play().catch(() => {}); } else if (voiced === clip) voiced = null;
  }
  for (const clip of clips) {
    const video = clip.querySelector("video");
    const toggle = () => {
      const on = voiced !== clip;
      if (voiced && voiced !== clip) setSound(voiced, false);
      setSound(clip, on);
    };
    clip.querySelector(".sound").addEventListener("click", toggle);
    video.addEventListener("click", toggle);
  }
  if ("IntersectionObserver" in window && !reduced) {
    const vio = new IntersectionObserver((entries) => {
      for (const e of entries) {
        const clip = e.target;
        const video = clip.querySelector("video");
        if (e.isIntersecting) video.play().catch(() => {});
        else { video.pause(); if (voiced === clip) setSound(clip, false); }
      }
    }, { threshold: 0.6 });
    clips.forEach((c) => vio.observe(c));
  }

  // ---- Challenge cards: a silent loop of the fight plays while the card is on screen ----
  const loops = document.querySelectorAll(".fight-shot video");
  if ("IntersectionObserver" in window && !reduced) {
    const lio = new IntersectionObserver((entries) => {
      for (const e of entries) if (e.isIntersecting) e.target.play().catch(() => {}); else e.target.pause();
    }, { threshold: 0.25 });
    loops.forEach((v) => lio.observe(v));
  }

  // ---- Slot Theory lightbox ----
  const box = document.getElementById("lightbox");
  const boxImg = document.getElementById("lightbox-img");
  const boxCap = document.getElementById("lightbox-caption");
  const boxClose = document.getElementById("lightbox-close");
  if (box && boxImg && boxCap) {
    document.querySelectorAll(".shot").forEach((shot) => {
      shot.addEventListener("click", () => {
        boxImg.src = shot.dataset.full;
        boxImg.alt = shot.querySelector("img").alt;
        boxCap.textContent = shot.dataset.caption;
        if (box.showModal) box.showModal(); else window.open(shot.dataset.full, "_blank");
      });
    });
    if (boxClose) boxClose.addEventListener("click", () => box.close());
    box.addEventListener("click", (e) => { if (e.target === box) box.close(); });
  }

  // ---- Anonymous click counts (GoatCounter, cookieless): store links, the browser game, the trailer ----
  const count = (name) => {
    try { if (window.goatcounter && window.goatcounter.count) window.goatcounter.count({ path: name, title: name, event: true }); } catch (e) { /* analytics never breaks the page */ }
  };
  // A touch screen without a mouse (the same test as the stylesheet's .touch-only): such a visitor
  // cannot fly, so their play clicks are counted apart.
  const touch = window.matchMedia("(hover: none) and (pointer: coarse)").matches;
  document.addEventListener("click", (e) => {
    const a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    const h = a.href;
    if (h.startsWith("https://store.steampowered.com/app/")) count("click-steam");
    else if (h.startsWith("https://play.google.com/")) count("click-google-play");
    else if (h.startsWith("https://play.7antsgames.com/")) {
      // data-count names a challenge; otherwise the first option of the address (connect, mode, tutorial)
      const name = a.dataset.count || new URL(h).search.replace(/^\?/, "").split("&")[0].split("=")[0] || "web";
      count("click-play-" + name + (touch ? "-touch" : ""));
    }
  });

  // ---- Next-game test pages: "should we make it?", the Discord link, and whether the clip held people ----
  // Counted as want-<idea>, pass-<idea>, discord-<idea> and watch10-<idea> (the clip played 10 s); the
  // privacy page lists them. Nothing is stored in the browser, so a reload can vote again.
  // A page with two versions of its clip (data-variants) shows one: the one the link names (?world= or
  // utm_content=), else one at random. Votes and watch10 are then also counted per version
  // (want-<idea>-<version>), and after voting the visitor can say which version they'd rather play
  // (world-<pick>-<vote>-<idea>).
  document.querySelectorAll("[data-idea]").forEach((box) => {
    const idea = box.dataset.idea;
    const votes = box.querySelectorAll("[data-vote]");
    const thanks = box.querySelector(".idea-thanks");
    const video = box.querySelector("video[data-variants]");
    let version = "";
    if (video) {
      const names = video.dataset.variants.split(" ");
      const q = new URLSearchParams(window.location.search);
      const named = q.get("world") || q.get("utm_content");
      version = names.indexOf(named) >= 0 ? named : names[Math.floor(Math.random() * names.length)];
      if (version !== names[0]) {
        video.poster = "/assets/next/" + idea + "/poster-" + version + ".webp";
        video.src = "/assets/next/" + idea + "/clip-" + version + ".mp4";
      }
      video.dataset.version = version;
    }
    let vote = "";
    votes.forEach((b) => b.addEventListener("click", () => {
      vote = b.dataset.vote;
      count(vote + "-" + idea);
      if (version) count(vote + "-" + idea + "-" + version);
      votes.forEach((x) => { x.disabled = true; });
      b.classList.add("chosen");
      if (thanks) {
        thanks.querySelector("p").textContent = b.dataset.thanks || "Thanks.";
        thanks.hidden = false;
      }
    }));
    const picks = box.querySelectorAll("[data-world]");
    picks.forEach((b) => b.addEventListener("click", () => {
      count("world-" + b.dataset.world + "-" + (vote || "novote") + "-" + idea);
      picks.forEach((x) => { x.disabled = true; });
      b.classList.add("chosen");
    }));
    const discord = box.querySelector("a[data-discord]");
    if (discord) discord.addEventListener("click", () => count("discord-" + idea));
    const play = box.querySelector("a[data-play]");
    if (play) play.addEventListener("click", () => count("play-" + idea));
  });
  // A list marked data-shuffle is shuffled on every visit. The /next/ list was until 2026-12-20; it now keeps
  // a fixed order. Opening a candidate from it is counted as open-<idea>.
  document.querySelectorAll("[data-shuffle]").forEach((list) => {
    const items = Array.from(list.children);
    for (let i = items.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [items[i], items[j]] = [items[j], items[i]];
    }
    items.forEach((li) => list.appendChild(li));
  });
  document.querySelectorAll("a[data-open]").forEach((a) => {
    a.addEventListener("click", () => count("open-" + a.dataset.open));
  });
  document.querySelectorAll("video[data-watch]").forEach((v) => {
    const idea = v.dataset.watch;
    let counted = false;
    v.addEventListener("timeupdate", () => {
      if (!counted && v.currentTime >= 10) {
        counted = true;
        count("watch10-" + idea);
        if (v.dataset.version) count("watch10-" + idea + "-" + v.dataset.version);
      }
    });
    // The clip plays by itself, muted, unless the visitor asked for less motion; the controls stay.
    if (!reduced) { v.muted = true; const p = v.play(); if (p && p.catch) p.catch(() => {}); }
  });

  // ---- "Send me the link": a phone shares the game's address (or copies it) to open on a computer ----
  document.querySelectorAll("[data-share-link]").forEach((button) => {
    const status = button.closest(".phone-cta, .fights") && button.closest(".phone-cta, .fights").querySelector(".share-status");
    const say = (text) => { if (status) status.textContent = text; };
    button.addEventListener("click", async () => {
      const url = button.dataset.shareLink;
      if (navigator.share) {
        try {
          await navigator.share({ title: "Mo Mentum Mo Problems", text: "Free space combat in the browser. Open it on a computer with a keyboard.", url });
          count("phone-share");
          return;
        } catch (err) {
          if (err && err.name === "AbortError") return;  // closed the share sheet
        }
      }
      try {
        await navigator.clipboard.writeText(url);
        say("Link copied: " + url);
        count("phone-copy");
      } catch (err) {
        say("Open " + url + " on a computer.");
      }
    });
  });

  // ---- Live from the zone: play.7antsgames.com/status.json (the game server's own summary, every
  // 10 s): the pub's map, pilots and orbs, the siege's pilots and flags, and the latest kills. It names no human (a human in the
  // feed is "a pilot") and has no count of humans, so the page never shows an empty server. Nothing
  // shows until it answers, and everything goes again if it stops.
  const livePanels = document.querySelectorAll("[data-live]");
  const liveEyebrows = document.querySelectorAll("[data-live-eyebrow]");
  if (livePanels.length || liveEyebrows.length) {
    const MAPS = { hollow: "The Hollow", compass: "The Compass", bulwark: "The Bulwark", drift: "The Drift", redoubt: "The Redoubt" };
    const mapName = (file) => {
      const key = String(file || "").replace(/\.lvl$/i, "").toLowerCase();
      return MAPS[key] || (key ? key.charAt(0).toUpperCase() + key.slice(1) : "");
    };
    const clock = (s) => Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0");
    const ago = (s) => (s < 60 ? s + "s" : Math.floor(s / 60) + "m") + " ago";
    const el = (tag, cls, text) => {
      const e = document.createElement(tag);
      if (cls) e.className = cls;
      if (text !== undefined) e.textContent = text;
      return e;
    };
    const botIcon = () => {
      const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      svg.setAttribute("class", "bot-i");
      svg.setAttribute("viewBox", "0 0 12 12");
      svg.setAttribute("aria-label", "bot");
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", "M5 0h2v2H5zM2 3h8a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1H2a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zm1 2v2h2V5zm4 0v2h2V5z");
      path.setAttribute("fill-rule", "evenodd");
      svg.appendChild(path);
      return svg;
    };
    const pilot = (name, bot) => {
      const span = el("span", bot ? "lk-bot" : "lk-human");
      if (bot) { span.appendChild(botIcon()); span.appendChild(document.createTextNode("@" + name)); }
      else span.textContent = "a pilot";
      return span;
    };
    const eyebrowText = new Map();
    liveEyebrows.forEach((e) => eyebrowText.set(e, e.querySelector("[data-live-text]")?.textContent));
    const hide = () => {
      livePanels.forEach((p) => { p.hidden = true; });
      liveEyebrows.forEach((e) => { const t = e.querySelector("[data-live-text]"); if (t) t.textContent = eyebrowText.get(e); });
    };
    // Who holds what, as one sentence: "Team 2 holds every orb: 1:42 to win." or "Team 1 holds 2 of
    // the 3 flags, Team 2 holds 1."
    const holds = (a, what) => {
      if (!Array.isArray(a.orbs) || !(a.orbs_total > 0)) return ".";
      if (a.hold_side >= 0 && a.hold_left_s > 0) return ". Team " + (a.hold_side + 1) + " holds every " + what + ": " + clock(a.hold_left_s) + " to win.";
      return ". Team 1 holds " + a.orbs[0] + " of the " + a.orbs_total + " " + what + "s, Team 2 holds " + a.orbs[1] + ".";
    };
    const show = (st) => {
      const busiest = (kind) => (st.arenas || []).filter((a) => a.kind === kind).sort((a, b) => b.pilots - a.pilots);
      const pubs = busiest("pub"), sieges = busiest("siege").filter((a) => a.pilots > 0);
      if (!(st.pilots > 0) || !pubs.length) { hide(); return; }
      const pub = pubs[0], siege = sieges[0];
      const feedNames = new Set(pubs.concat(sieges).map((a) => a.name));
      liveEyebrows.forEach((e) => {
        const t = e.querySelector("[data-live-text]");
        if (t) t.textContent = st.pilots + " pilots flying now · free in your browser";
      });
      livePanels.forEach((panel) => {
        const where = panel.querySelector("[data-live-pub]");
        if (where) where.textContent = (mapName(pub.map) || pub.name) + ": " + pub.pilots + " pilots in the fight" + holds(pub, "orb");
        const base = panel.querySelector("[data-live-siege]");
        if (base) {
          base.hidden = !siege;
          if (siege) base.textContent = "The siege on " + (mapName(siege.map) || siege.name) + ": " + siege.pilots + " pilots" + holds(siege, "flag");
        }
        const list = panel.querySelector("[data-live-kills]");
        if (list) {
          list.replaceChildren();
          (st.kills || []).filter((k) => feedNames.has(k.arena)).slice(0, 5).forEach((k) => {
            const li = el("li");
            li.appendChild(pilot(k.victim, k.victim_bot));
            li.appendChild(el("span", "", "destroyed by"));
            li.appendChild(pilot(k.killer, k.killer_bot));
            li.appendChild(el("span", "lk-ago", ago(Math.max(0, k.ago_s | 0))));
            list.appendChild(li);
          });
          list.hidden = !list.children.length;
        }
        panel.hidden = false;
      });
    };
    let timer = 0;
    const load = async () => {
      clearTimeout(timer);
      if (document.hidden) return;
      try {
        const r = await fetch("https://play.7antsgames.com/status.json", { cache: "no-cache", credentials: "omit" });
        if (!r.ok) throw new Error(r.status);
        const st = await r.json();
        if (st.version !== 1) throw new Error("version");
        show(st);
      } catch (e) {
        hide();
      }
      timer = setTimeout(load, 20000);
    };
    document.addEventListener("visibilitychange", () => { if (!document.hidden) load(); });
    load();
  }

  // ---- Slot Theory trailers: hosted here, a video file loads only when someone presses play ----
  document.querySelectorAll("a.trailer").forEach((trailer) => {
    trailer.addEventListener("click", (e) => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) return;  // a new tab, as the link asks
      if (trailer.dataset.failed) return;  // the player failed once: let the link open the file
      e.preventDefault();
      count("trailer-play");
      const player = document.createElement("video");
      const source = document.createElement("source");  // H.264, which plays everywhere
      source.src = trailer.getAttribute("href");
      source.type = "video/mp4";
      player.append(source);
      player.title = trailer.dataset.title || "Slot Theory trailer";
      player.controls = true;
      player.autoplay = true;  // started by the click, so the browser allows the sound
      player.playsInline = true;
      player.preload = "auto";
      // One trailer at a time
      player.addEventListener("play", () => {
        document.querySelectorAll(".trailer video").forEach((v) => { if (v !== player) v.pause(); });
      });
      const frame = document.createElement("div");
      frame.className = "trailer";
      frame.append(player);
      trailer.replaceWith(frame);
      player.focus();
      // The file did not play: put the still poster back, never a broken player
      source.addEventListener("error", () => {
        trailer.dataset.failed = "1";
        const label = trailer.querySelector(".trailer-play");
        if (label) label.lastChild.textContent = "Video will not play here. Open the file";
        frame.replaceWith(trailer);
      });
    });
  });

  // ---- Mo' Mentum toy: a Kestrel chases the pointer, with no brakes ----
  const canvas = document.getElementById("toy");
  const ctx = canvas && canvas.getContext ? canvas.getContext("2d") : null;
  if (!ctx) return;
  const W = canvas.width, H = canvas.height, TILE = 16;
  const speedOut = document.getElementById("toy-speed") || { textContent: "" };
  const sprite = new Image();
  sprite.src = "/assets/momentummoproblems/ships/kestrel.webp";  // from the site root: the toy runs on more than one page

  const TURN = 0.75 * Math.PI * 2;  // the Kestrel turns 0.75 times a second
  const THRUST = 320, MAX_SPEED = 430, BOUNCE = 0.6;
  const ship = { x: W * 0.3, y: H * 0.6, vx: 60, vy: -40, a: 0.6, thrust: false };
  const target = { x: W * 0.7, y: H * 0.4 };
  let pointerAt = -1e9, last = 0, t = 0, visible = true, running = false;
  const sparks = [];
  const stars = Array.from({ length: 90 }, () => ({ x: Math.random() * W, y: Math.random() * H, r: Math.random() < 0.15 ? 2 : 1, p: Math.random() * 6 }));

  function pointer(e) {
    const r = canvas.getBoundingClientRect();
    target.x = (e.clientX - r.left) * (W / r.width);
    target.y = (e.clientY - r.top) * (H / r.height);
    pointerAt = t;
    run();
  }
  canvas.addEventListener("pointermove", pointer);
  canvas.addEventListener("pointerdown", pointer);

  function step(dt) {
    t += dt;
    if (!reduced && t - pointerAt > 2.5) {  // nobody steering: the autopilot picks spots to overshoot
      target.x = W / 2 + Math.cos(t * 0.45) * W * 0.34;
      target.y = H / 2 + Math.sin(t * 0.8) * H * 0.3;
    }
    const dx = target.x - ship.x, dy = target.y - ship.y;
    const want = Math.atan2(dx, -dy);
    let err = want - ship.a;
    err = Math.atan2(Math.sin(err), Math.cos(err));
    const turn = Math.max(-TURN * dt, Math.min(TURN * dt, err));
    ship.a += turn;
    ship.thrust = Math.abs(err) < 0.4 && Math.hypot(dx, dy) > 36;
    if (ship.thrust) {
      ship.vx += Math.sin(ship.a) * THRUST * dt;
      ship.vy -= Math.cos(ship.a) * THRUST * dt;
      const s = Math.hypot(ship.vx, ship.vy);
      if (s > MAX_SPEED) { ship.vx *= MAX_SPEED / s; ship.vy *= MAX_SPEED / s; }
      if (Math.random() < 0.9) sparks.push({ x: ship.x - Math.sin(ship.a) * 12, y: ship.y + Math.cos(ship.a) * 12, vx: ship.vx * 0.4 - Math.sin(ship.a) * 60 + (Math.random() - 0.5) * 40, vy: ship.vy * 0.4 + Math.cos(ship.a) * 60 + (Math.random() - 0.5) * 40, life: 0.5 });
    }
    ship.x += ship.vx * dt;
    ship.y += ship.vy * dt;
    const lo = TILE + 12, hiX = W - TILE - 12, hiY = H - TILE - 12;
    if (ship.x < lo) { ship.x = lo; ship.vx = Math.abs(ship.vx) * BOUNCE; }
    if (ship.x > hiX) { ship.x = hiX; ship.vx = -Math.abs(ship.vx) * BOUNCE; }
    if (ship.y < lo) { ship.y = lo; ship.vy = Math.abs(ship.vy) * BOUNCE; }
    if (ship.y > hiY) { ship.y = hiY; ship.vy = -Math.abs(ship.vy) * BOUNCE; }
    for (let i = sparks.length - 1; i >= 0; i--) {
      const s = sparks[i];
      s.x += s.vx * dt; s.y += s.vy * dt; s.life -= dt;
      if (s.life <= 0) sparks.splice(i, 1);
    }
  }

  function draw() {
    ctx.fillStyle = "#000";
    ctx.fillRect(0, 0, W, H);
    for (const s of stars) {
      ctx.globalAlpha = 0.35 + 0.35 * Math.sin(t * 1.3 + s.p);
      ctx.fillStyle = "#9fb0d0";
      ctx.fillRect(Math.round(s.x), Math.round(s.y), s.r, s.r);
    }
    ctx.globalAlpha = 1;
    // Walls, tiled like the game's
    ctx.fillStyle = "#5b6478";
    for (let x = 0; x < W; x += TILE) { ctx.fillRect(x + 1, 1, TILE - 2, TILE - 2); ctx.fillRect(x + 1, H - TILE + 1, TILE - 2, TILE - 2); }
    for (let y = TILE; y < H - TILE; y += TILE) { ctx.fillRect(1, y + 1, TILE - 2, TILE - 2); ctx.fillRect(W - TILE + 1, y + 1, TILE - 2, TILE - 2); }
    // Target ring
    ctx.strokeStyle = "rgba(242, 201, 76, .55)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(target.x, target.y, 18 + Math.sin(t * 4) * 2, 0, Math.PI * 2);
    ctx.stroke();
    // Exhaust
    for (const s of sparks) {
      ctx.globalAlpha = Math.max(0, s.life * 2);
      ctx.fillStyle = s.life > 0.3 ? "#ffe08a" : "#e07a3a";
      ctx.fillRect(Math.round(s.x) - 2, Math.round(s.y) - 2, 4, 4);
    }
    ctx.globalAlpha = 1;
    // Ship
    ctx.save();
    ctx.translate(Math.round(ship.x), Math.round(ship.y));
    ctx.rotate(ship.a);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    if (sprite.complete && sprite.naturalWidth) ctx.drawImage(sprite, -24, -24, 48, 48);
    ctx.restore();
    // Velocity vector
    ctx.strokeStyle = "rgba(127, 216, 255, .7)";
    ctx.beginPath();
    ctx.moveTo(ship.x, ship.y);
    ctx.lineTo(ship.x + ship.vx * 0.18, ship.y + ship.vy * 0.18);
    ctx.stroke();
    speedOut.textContent = Math.round(Math.hypot(ship.vx, ship.vy)) + " px/s" + (ship.thrust ? " · thrust" : " · drifting");
  }

  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000 || 0);
    last = now;
    step(dt);
    draw();
    // With reduced motion the ship only flies while someone is steering it.
    running = visible && !(reduced && t - pointerAt > 2.5);
    if (running) requestAnimationFrame(frame);
  }

  function run() {
    if (running || !visible) return;
    running = true;
    last = performance.now();
    requestAnimationFrame(frame);
  }

  sprite.onload = draw;
  draw();
  if ("IntersectionObserver" in window) {
    new IntersectionObserver((entries) => {
      visible = entries[0].isIntersecting;
      if (!reduced) run();
    }).observe(canvas);
  }
  if (!reduced) run();
})();
