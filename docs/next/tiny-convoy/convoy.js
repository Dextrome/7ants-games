"use strict";
(() => {
  const clips = [...document.querySelectorAll(".tc-clip")];
  const dialog = document.querySelector(".tc-player");
  const player = dialog.querySelector("video");
  const issue = dialog.querySelector(".tc-error");
  const trial = document.querySelector(".tc-trial");
  const spots = [...document.querySelectorAll(".tc-option")];
  const caption = document.querySelector(".tc-compare figcaption");
  let current = 0;
  let choice;

  function playClip(index) {
    current = (index + clips.length) % clips.length;
    const link = clips[current];
    trial.pause();
    dialog.dataset.format = link.dataset.format;
    dialog.querySelector("#tc-now").textContent = link.querySelector("h3").textContent;
    issue.hidden = true;
    issue.querySelector("a").href = link.href;
    player.hidden = false;
    player.src = link.href;
    if (!dialog.open) {
      dialog.showModal();
      player.muted = false;
    }
    player.play().catch(() => { /* Keep native controls if playback needs a second tap. */ });
  }

  // The anchors can still play the video files if the browser lacks a modal player.
  if (typeof dialog.showModal === "function") {
    for (const link of [...clips, document.querySelector("[data-trailer]")]) {
      link.addEventListener("click", event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        playClip(clips.findIndex(clip => clip.href === link.href));
      });
    }
    dialog.querySelector("[data-dismiss]").addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", event => {
      if (event.target !== dialog) return;
      const rect = dialog.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right ||
          event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
    });
    for (const button of dialog.querySelectorAll("[data-step]")) {
      button.addEventListener("click", () => playClip(current + Number(button.dataset.step)));
    }
    dialog.addEventListener("close", () => {
      player.pause();
      player.removeAttribute("src");
      player.load();
    });
    player.addEventListener("error", () => {
      if (!dialog.open || !player.hasAttribute("src")) return;
      player.hidden = true;
      issue.hidden = false;
    });
  }

  // Play the selected run in place. The caption follows the actual outcome.
  for (const spot of spots) {
    spot.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      choice = spot;
      for (const other of spots) other.removeAttribute("aria-current");
      choice.setAttribute("aria-current", "true");
      trial.controls = true;
      trial.src = choice.href;
      trial.play().catch(() => { /* The visitor can use the native player controls. */ });
      const rect = trial.getBoundingClientRect();
      if (rect.bottom > window.innerHeight || rect.top < 68) {
        document.querySelector(".tc-compare").scrollIntoView({block: "center"});
      }
    });
  }
  trial.addEventListener("play", () => {
    caption.textContent = choice === spots[0] ? "We built the bridge at the first stop." : "We moved the truck 3 m closer to the river.";
  });
  trial.addEventListener("ended", () => { caption.textContent = choice.dataset.outcome; });
  trial.addEventListener("error", () => {
    if (!choice) return;
    const link = document.createElement("a");
    link.href = choice.href;
    link.textContent = "Open the video file.";
    caption.replaceChildren(link);
  });

  // app.js handles anonymous votes and the single watch10 event for the player.
  for (const button of document.querySelectorAll("[data-vote]")) {
    button.addEventListener("click", () => document.querySelector(".idea-thanks p").focus({preventScroll: true}));
  }
})();
