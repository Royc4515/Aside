/**
 * Hero depth scene: feeds --sy (pixels the hero has scrolled past the top of
 * the viewport) to the hero, and styles.css turns it into a per-layer drift.
 * All the motion lives in CSS; this file only measures, once per frame at most,
 * and only while the hero is on screen.
 */
(function () {
  "use strict";

  const hero = document.querySelector(".hero");
  const scene = hero && hero.querySelector(".hero-scene");
  if (!scene) return;

  // Fetch the other theme's layers once the page is idle, so the theme toggle
  // fades between two loaded sets instead of flashing an empty sky.
  const warm = () => scene.classList.add("hs-warm");
  const idle = window.requestIdleCallback || ((fn) => setTimeout(fn, 1500));
  if (document.readyState === "complete") idle(warm);
  else window.addEventListener("load", () => idle(warm), { once: true });

  const still = window.matchMedia("(prefers-reduced-motion: reduce)");
  let queued = false;
  let visible = true;

  function paint() {
    queued = false;
    const top = hero.getBoundingClientRect().top;
    // Clamp both ends: above the hero nothing moves, and once it has left the
    // screen there is no point writing a value nobody sees.
    const sy = Math.min(Math.max(-top, 0), hero.offsetHeight);
    hero.style.setProperty("--sy", sy.toFixed(1));
  }

  function onScroll() {
    if (!visible || still.matches || queued) return;
    queued = true;
    requestAnimationFrame(paint);
  }

  if ("IntersectionObserver" in window) {
    new IntersectionObserver((entries) => {
      visible = entries[0].isIntersecting;
      hero.classList.toggle("is-moving", visible && !still.matches);
      if (visible) onScroll();
    }).observe(hero);
  }

  still.addEventListener("change", () => {
    if (still.matches) hero.style.removeProperty("--sy");
    hero.classList.toggle("is-moving", visible && !still.matches);
    onScroll();
  });
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll, { passive: true });
  onScroll();
})();
