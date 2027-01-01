/**
 * UI interactions: header scroll, mobile nav, smooth anchor close,
 * sticky mobile CTA, FAQ accordion behavior, comfort meter.
 */

function initHeader() {
  const header = document.getElementById('site-header');
  if (!header) return;

  const onScroll = () => {
    header.classList.toggle('is-scrolled', window.scrollY > 10);
  };
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });
}

function initMobileNav() {
  const toggle = document.getElementById('nav-toggle');
  const nav = document.getElementById('main-nav');
  if (!toggle || !nav) return;

  const links = nav.querySelectorAll('a[href^="#"]');

  function setOpen(open) {
    toggle.classList.toggle('is-open', open);
    nav.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
    document.body.classList.toggle('nav-open', open);
  }

  toggle.addEventListener('click', () => {
    const isOpen = toggle.classList.contains('is-open');
    setOpen(!isOpen);
  });

  // Close when clicking a local anchor
  links.forEach((link) => {
    link.addEventListener('click', () => setOpen(false));
  });

  // Close on Escape
  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') setOpen(false);
  });

  // Close when clicking outside
  document.addEventListener('click', (e) => {
    if (!toggle.classList.contains('is-open')) return;
    const target = e.target;
    if (target instanceof Node && !nav.contains(target) && !toggle.contains(target)) {
      setOpen(false);
    }
  });

  // Reset on desktop resize
  let lastWide = window.innerWidth > 920;
  window.addEventListener('resize', () => {
    const wide = window.innerWidth > 920;
    if (wide && !lastWide) setOpen(false);
    lastWide = wide;
  }, { passive: true });
}

function initMobileCta() {
  const cta = document.querySelector('.mobile-cta');
  const heroCta = document.getElementById('hero-cta');
  if (!cta || !heroCta) return;

  // Show after scrolling past hero CTA
  function update() {
    const rect = heroCta.getBoundingClientRect();
    const heroCtaGone = rect.bottom < 80;
    const scrolledEnough = window.scrollY > 320;
    cta.classList.toggle('is-visible', heroCtaGone && scrolledEnough);
  }

  update();
  window.addEventListener('scroll', update, { passive: true });
  window.addEventListener('resize', update, { passive: true });
}

function initFaqAccordion() {
  const items = Array.from(document.querySelectorAll('.faq-item'));
  if (items.length === 0) return;

  // Make FAQ behave like an accordion (one open at a time)
  items.forEach((item) => {
    item.addEventListener('toggle', () => {
      if (!item.open) return;
      items.forEach((other) => {
        if (other !== item) other.open = false;
      });
    });
  });
}

function initComfortMeter() {
  const meter = document.getElementById('comfort-meter');
  if (!meter) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) {
    meter.classList.add('is-filled');
    return;
  }

  if (!('IntersectionObserver' in window)) {
    meter.classList.add('is-filled');
    return;
  }

  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        meter.classList.add('is-filled');
        io.disconnect();
      }
    });
  }, { threshold: 0.35 });

  io.observe(meter);
}

function initYear() {
  const el = document.getElementById('year');
  if (el) el.textContent = String(new Date().getFullYear());
}

export function initUI() {
  initHeader();
  initMobileNav();
  initMobileCta();
  initFaqAccordion();
  initComfortMeter();
  initYear();
}
