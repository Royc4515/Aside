/**
 * Hero depth stage: feeds the pointer position (--mx, --my, each -1..1) and
 * the scroll offset (--sy, px) to .hero-stage. styles.css turns
 * them into a per-plane drift; this file only measures, at most once a frame,
 * and only while the hero is on screen.
 */
(function () {
  "use strict";

  const hero = document.querySelector(".hero");
  const stage = hero && hero.querySelector(".hero-stage");
  if (!stage) return;

  const still = window.matchMedia("(prefers-reduced-motion: reduce)");
  // Touch has no hover position, and a finger dragging the page would jolt the planes.
  const fine = window.matchMedia("(hover: hover) and (pointer: fine)");
  const clamp = (v) => Math.max(-1, Math.min(1, v));

  let visible = true;
  let queued = false;
  let px = null;   // last pointer position, or null when it is off the hero
  let py = 0;

  function paint() {
    queued = false;
    // How far the stage's center has moved above the viewport's center: zero when
    // the stage is centered on screen, wherever that is on the page, so the planes
    // rest in their designed positions on a phone too, where the stage sits below
    // the copy and is only reached by scrolling.
    const s = stage.getBoundingClientRect();
    const sy = innerHeight / 2 - (s.top + s.height / 2);
    stage.style.setProperty("--sy", Math.max(-innerHeight, Math.min(innerHeight, sy)).toFixed(1));
    if (px === null || !fine.matches) {
      stage.style.setProperty("--mx", "0");
      stage.style.setProperty("--my", "0");
      return;
    }
    // Relative to the stage's center, over half the viewport: the planes lean
    // toward the pointer anywhere in the hero, not only over the picture.
    const mx = clamp((px - (s.left + s.width / 2)) / (innerWidth / 2));
    const my = clamp((py - (s.top + s.height / 2)) / (innerHeight / 2));
    stage.style.setProperty("--mx", mx.toFixed(3));
    stage.style.setProperty("--my", my.toFixed(3));
  }

  function request() {
    if (!visible || still.matches || queued) return;
    queued = true;
    requestAnimationFrame(paint);
  }

  hero.addEventListener("pointermove", (e) => { px = e.clientX; py = e.clientY; request(); }, { passive: true });
  hero.addEventListener("pointerleave", () => { px = null; request(); });
  window.addEventListener("scroll", request, { passive: true });
  window.addEventListener("resize", request, { passive: true });
  still.addEventListener("change", () => {
    if (still.matches) ["--sy", "--mx", "--my"].forEach((v) => stage.style.removeProperty(v));
    request();
  });
  if ("IntersectionObserver" in window) {
    new IntersectionObserver((entries) => { visible = entries[0].isIntersecting; request(); }).observe(hero);
  }
  request();
})();
