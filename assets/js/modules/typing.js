/**
 * Simple typing/rotating word effect for the hero.
 * No dependency, respects reduced motion.
 */
export function initTyping() {
  const el = document.getElementById('typed-word');
  if (!el) return;

  const words = ['красиво', 'бесплатно', 'в HD 1080p', 'с друзьями', 'без лишнего'];
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (reduceMotion) {
    el.textContent = words[0];
    return;
  }

  let wordIndex = 0;
  let charIndex = words[0].length;
  let deleting = false;
  let timer = null;

  // Start from the first word already shown
  el.textContent = words[0];

  function schedule(delay) {
    clearTimeout(timer);
    timer = setTimeout(tick, delay);
  }

  function tick() {
    const current = words[wordIndex];

    if (!deleting) {
      // pause at full word
      if (charIndex >= current.length) {
        deleting = true;
        schedule(1700);
        return;
      }
      charIndex++;
      el.textContent = current.slice(0, charIndex);
      schedule(70 + Math.random() * 35);
      return;
    }

    // deleting
    if (charIndex <= 0) {
      deleting = false;
      wordIndex = (wordIndex + 1) % words.length;
      schedule(260);
      return;
    }

    charIndex--;
    el.textContent = current.slice(0, charIndex);
    schedule(32 + Math.random() * 20);
  }

  // Kick off after a short pause
  schedule(1800);

  // Pause when tab hidden to avoid weird jumps
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      clearTimeout(timer);
    } else {
      // resync to a clean state
      clearTimeout(timer);
      schedule(600);
    }
  });
}
