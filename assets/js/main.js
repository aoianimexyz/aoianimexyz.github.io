/**
 * AOI landing — entry point (ES module)
 * Wires up modules and third-party libraries.
 */
import { initParticles } from './modules/particles.js';
import { initTyping } from './modules/typing.js';
import { initUI } from './modules/ui.js';

function initAOS() {
  const AOS = window.AOS;
  if (!AOS) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  AOS.init({
    duration: reduceMotion ? 0 : 700,
    easing: 'ease-out-cubic',
    once: true,
    offset: 80,
    disable: false
  });
}

function initTilt() {
  const tilt = window.VanillaTilt;
  if (!tilt) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  // Apply subtle tilt to feature cards on pointer devices
  const isCoarse = window.matchMedia('(pointer: coarse)').matches;
  if (isCoarse) return;

  const cards = document.querySelectorAll('.feature-card, .about-card');
  if (!cards.length) return;

  tilt.init(cards, {
    max: 6,
    speed: 500,
    glare: true,
    'max-glare': 0.06,
    scale: 1.01,
    gyroscope: false
  });
}

function init() {
  initUI();
  initParticles();
  initTyping();
  initAOS();
  initTilt();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init();
}
