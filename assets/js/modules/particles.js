/**
 * Soft particle field on a canvas.
 * Lightweight, respects reduced motion and pauses when hidden.
 */
export function initParticles() {
  const canvas = document.getElementById('particle-canvas');
  if (!canvas) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const ctx = canvas.getContext('2d', { alpha: true });
  if (!ctx) return;

  let width = 0;
  let height = 0;
  let dpr = 1;
  let particles = [];
  let rafId = null;
  let running = false;

  const COLORS = [
    'rgba(208, 188, 255, ALPHA)', // primary
    'rgba(125, 211, 252, ALPHA)', // cyan
    'rgba(239, 184, 200, ALPHA)', // pink
    'rgba(230, 224, 233, ALPHA)'  // neutral
  ];

  function rand(min, max) { return Math.random() * (max - min) + min; }
  function pick(arr) { return arr[Math.floor(Math.random() * arr.length)]; }

  function getParticleCount() {
    const area = width * height;
    // ~1 particle per 18000px^2, clamped
    const count = Math.round(area / 18000);
    return Math.max(18, Math.min(70, count));
  }

  function createParticle(randomY = true) {
    const colorTpl = pick(COLORS);
    const alpha = rand(0.12, 0.42);
    return {
      x: rand(0, width),
      y: randomY ? rand(0, height) : height + rand(0, 60),
      r: rand(0.8, 2.6),
      vx: rand(-0.12, 0.12),
      vy: rand(-0.22, -0.06),
      alpha,
      color: colorTpl.replace('ALPHA', alpha.toFixed(3)),
      pulse: rand(0, Math.PI * 2),
      pulseSpeed: rand(0.004, 0.012)
    };
  }

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
    canvas.style.width = width + 'px';
    canvas.style.height = height + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const target = getParticleCount();
    if (particles.length > target) {
      particles = particles.slice(0, target);
    } else {
      while (particles.length < target) particles.push(createParticle(true));
    }
  }

  function step() {
    ctx.clearRect(0, 0, width, height);

    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      p.x += p.vx;
      p.y += p.vy;
      p.pulse += p.pulseSpeed;

      // gentle horizontal drift
      p.x += Math.sin(p.pulse) * 0.08;

      // recycle
      if (p.y < -20 || p.x < -30 || p.x > width + 30) {
        particles[i] = createParticle(false);
        particles[i].x = rand(0, width);
        continue;
      }

      // twinkle
      const tw = 0.75 + Math.sin(p.pulse) * 0.25;
      ctx.globalAlpha = tw;
      ctx.fillStyle = p.color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.globalAlpha = 1;
    rafId = requestAnimationFrame(step);
  }

  function start() {
    if (running) return;
    running = true;
    rafId = requestAnimationFrame(step);
  }

  function stop() {
    running = false;
    if (rafId) {
      cancelAnimationFrame(rafId);
      rafId = null;
    }
  }

  function handleVisibility() {
    if (document.hidden) stop();
    else start();
  }

  // Init
  resize();
  window.addEventListener('resize', () => {
    // debounce-ish via rAF
    window.requestAnimationFrame(resize);
  }, { passive: true });
  document.addEventListener('visibilitychange', handleVisibility);

  start();
}
