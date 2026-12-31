// Reisdork Industries: site motion. No storage, no network, no third-party code.
(() => {
const calm = matchMedia('(prefers-reduced-motion:reduce)');
const fine = matchMedia('(hover:hover) and (pointer:fine)');
const $ = (q, r = document) => [...r.querySelectorAll(q)];
const root = document.documentElement;

// Ambient video: plays on screen, rests off screen, with a pause control.
$('video[data-ambient]').forEach(v => {
  let held = calm.matches;
  const btn = v.parentElement.querySelector('[data-pause]');
  const label = () => { if (btn) { btn.setAttribute('aria-label', held ? 'Play video' : 'Pause video'); btn.classList.toggle('off', held); } };
  let seen = false;
  const run = () => { if (seen && !held) v.play().catch(() => {}); else v.pause(); };
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; run(); }).observe(v);
  if (btn) { btn.hidden = false; btn.onclick = () => { held = !held; label(); run(); }; }
  calm.addEventListener('change', () => { held = calm.matches; label(); run(); });
  label();
});

// Scroll reveal for browsers without scroll timelines.
if (!calm.matches && !CSS.supports('animation-timeline:view()')) {
  root.classList.add('io');
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.remove('wait'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -10%' });
  $('.rv').forEach(el => { if (el.getBoundingClientRect().top > innerHeight) { el.classList.add('wait'); io.observe(el); } });
}

// Pinned rail: bring a focused link on screen.
$('[data-rail]').forEach(rail => rail.addEventListener('focusin', e => requestAnimationFrame(() => {
  const track = rail.querySelector('[data-track]');
  const over = track.scrollWidth - innerWidth;
  if (getComputedStyle(rail.firstElementChild).position !== 'sticky' || over <= 0 || !e.target.matches(':focus-visible')) return;
  const panel = e.target.closest('article');
  const x = Math.min(over, Math.max(0, panel.offsetLeft + panel.offsetWidth / 2 - innerWidth / 2));
  const top = rail.getBoundingClientRect().top + scrollY - parseFloat(getComputedStyle(rail.firstElementChild).top);
  scrollTo({ top: top + (rail.offsetHeight - rail.firstElementChild.offsetHeight) * x / over, behavior: 'instant' });
})));

// Interactive ring, loaded as it nears the screen.
$('canvas[data-ring]').forEach(c => new IntersectionObserver((es, io) => {
  if (es[0].isIntersecting) { io.disconnect(); import(new URL('ring.js', document.querySelector('script[src$="motion.js"]').src)).then(m => m.default(c, calm)); }
}, { rootMargin: '600px' }).observe(c));

if (!fine.matches) return;

// Pointer: cursor ring, magnetic buttons, tilt, lens.
const cu = document.createElement('div');
cu.className = 'cu'; cu.setAttribute('aria-hidden', 'true'); cu.innerHTML = '<i></i>';
document.body.append(cu);
const dot = cu.firstChild;
let x = 0, y = 0, cx = 0, cy = 0, raf = 0, live = false;
const step = () => {
  cx += (x - cx) * .2; cy += (y - cy) * .2;
  cu.style.transform = `translate(${cx.toFixed(1)}px,${cy.toFixed(1)}px)`;
  raf = Math.abs(x - cx) + Math.abs(y - cy) > .2 ? requestAnimationFrame(step) : 0;
};
const within = (el, e) => { const r = el.getBoundingClientRect(); return [(e.clientX - r.left) / r.width - .5, (e.clientY - r.top) / r.height - .5, r]; };
const clear = (el, ...ps) => ps.forEach(p => el.style.removeProperty(p));
let mag = null, tilt = null;

addEventListener('pointermove', e => {
  if (calm.matches || e.pointerType !== 'mouse') { cu.classList.remove('on'); return; }
  x = e.clientX; y = e.clientY;
  if (!live) { live = true; cx = x; cy = y; }
  cu.classList.add('on');
  raf ||= requestAnimationFrame(step);
  const t = e.target.nodeType === 1 ? e.target : document.body;
  const hot = t.closest('a,button,summary,label,input,textarea,select');
  const lab = !hot || hot.dataset.cursor ? t.closest('[data-cursor]') : null;
  cu.classList.toggle('hot', !!hot && !lab);
  cu.classList.toggle('lab', !!lab);
  if (lab) dot.textContent = lab.dataset.cursor; else if (dot.textContent) dot.textContent = '';

  const m = t.closest('.pb');
  if (mag && mag !== m) clear(mag, '--mx', '--my');
  if (mag = m) { const [u, v] = within(m, e); m.style.setProperty('--mx', (u * 10).toFixed(1) + 'px'); m.style.setProperty('--my', (v * 8).toFixed(1) + 'px'); }

  const k = t.closest('[data-tilt-area]')?.querySelector('[data-tilt]') || t.closest('[data-tilt]');
  if (tilt && tilt !== k) clear(tilt, '--tx', '--ty');
  if (tilt = k) { const [u, v] = within(k.closest('[data-tilt-area]') || k, e); const a = +k.dataset.tilt || 8; k.style.setProperty('--tx', (u * 2 * a).toFixed(2)); k.style.setProperty('--ty', (v * 2 * a).toFixed(2)); }

  const l = t.closest('[data-lens]');
  if (l) { const [u, v] = within(l, e); l.style.setProperty('--lx', u.toFixed(3)); l.style.setProperty('--ly', v.toFixed(3)); }
}, { passive: true });
root.addEventListener('pointerleave', () => { cu.classList.remove('on'); live = false; [mag, tilt].forEach(el => el && clear(el, '--mx', '--my', '--tx', '--ty')); });
addEventListener('pointerdown', () => cu.classList.add('dn'));
addEventListener('pointerup', () => cu.classList.remove('dn'));
})();
