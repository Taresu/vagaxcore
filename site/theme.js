const STORAGE_KEY = 'vagaxcore_site_theme';
const DARK_MEDIA = matchMedia('(prefers-color-scheme: dark)');
const REDUCED_MOTION = matchMedia('(prefers-reduced-motion: reduce)');

// Curated brand gradient stops (RGB) interpolated smoothly with page scroll (WCAG 2.2.2 safe).
const SCROLL_PALETTE = [
  { a: [20, 184, 166], b: [56, 189, 248], dot: [45, 212, 191] },   // teal -> sky
  { a: [6, 182, 212], b: [52, 211, 153], dot: [103, 232, 249] },   // cyan -> emerald
  { a: [16, 185, 129], b: [14, 165, 233], dot: [94, 234, 212] },   // emerald -> sky
  { a: [15, 118, 110], b: [56, 189, 248], dot: [45, 212, 191] },   // deep teal -> sky
];

function lerpChannel(start, end, t) {
  return Math.round(start + (end - start) * t);
}

function mixRgb(start, end, t) {
  return `rgb(${lerpChannel(start[0], end[0], t)}, ${lerpChannel(start[1], end[1], t)}, ${lerpChannel(start[2], end[2], t)})`;
}

// Update the 3 SVG leaf nodes directly instead of mutating inherited CSS variables on <html>.
function setupBrandScrollGradient() {
  if (REDUCED_MOTION.matches) return;
  const stopA = document.querySelector('.brand-stop-a');
  const stopB = document.querySelector('.brand-stop-b');
  const core = document.querySelector('.brand-core');
  if (!stopA || !stopB || !core) return;

  const apply = () => {
    const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    const progress = Math.min(1, Math.max(0, window.scrollY / maxScroll));
    const scaled = progress * (SCROLL_PALETTE.length - 1);
    const idx = Math.min(SCROLL_PALETTE.length - 2, Math.floor(scaled));
    const localT = scaled - idx;
    const from = SCROLL_PALETTE[idx];
    const to = SCROLL_PALETTE[idx + 1];
    stopA.style.stopColor = mixRgb(from.a, to.a, localT);
    stopB.style.stopColor = mixRgb(from.b, to.b, localT);
    core.style.fill = mixRgb(from.dot, to.dot, localT);
  };

  let ticking = false;
  const onScroll = () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      apply();
      ticking = false;
    });
  };
  apply();
  window.addEventListener('scroll', onScroll, { passive: true });
}

function readStoredTheme() {
  try {
    const value = localStorage.getItem(STORAGE_KEY);
    return value === 'light' || value === 'dark' ? value : null;
  } catch {
    return null;
  }
}

export function getEffectiveTheme() {
  const explicit = document.documentElement.dataset.theme;
  if (explicit === 'light' || explicit === 'dark') return explicit;
  const stored = readStoredTheme();
  if (stored) return stored;
  return DARK_MEDIA.matches ? 'dark' : 'light';
}

function updateToggleButton(theme) {
  const toggle = document.getElementById('theme-toggle');
  if (!toggle) return;
  const isDark = theme === 'dark';
  toggle.setAttribute('aria-pressed', String(isDark));
  toggle.setAttribute('aria-label', isDark ? 'Mudar para tema claro' : 'Mudar para tema escuro');
}

function emitThemeChange(theme) {
  document.dispatchEvent(new CustomEvent('vagaxcore:theme', { detail: { theme } }));
}

export function applyTheme(theme, persist = false) {
  const valid = theme === 'dark' || theme === 'light' ? theme : null;
  if (valid) {
    document.documentElement.dataset.theme = valid;
    if (persist) {
      try {
        localStorage.setItem(STORAGE_KEY, valid);
      } catch {
        // Storage may be blocked; keep the in-memory theme applied.
      }
    }
  } else {
    delete document.documentElement.dataset.theme;
    if (persist) {
      try {
        localStorage.removeItem(STORAGE_KEY);
      } catch {
        // Ignore storage errors.
      }
    }
  }
  const effective = getEffectiveTheme();
  updateToggleButton(effective);
  emitThemeChange(effective);
  return effective;
}

let initialized = false;

export function setupThemeToggle() {
  const stored = readStoredTheme();
  if (stored) {
    document.documentElement.dataset.theme = stored;
  } else {
    delete document.documentElement.dataset.theme;
  }
  updateToggleButton(getEffectiveTheme());

  if (initialized) return;
  initialized = true;

  const toggle = document.getElementById('theme-toggle');
  if (toggle) {
    toggle.addEventListener('click', () => {
      const next = getEffectiveTheme() === 'dark' ? 'light' : 'dark';
      applyTheme(next, true);
    });
  }

  DARK_MEDIA.addEventListener('change', () => {
    if (readStoredTheme()) return;
    delete document.documentElement.dataset.theme;
    const effective = getEffectiveTheme();
    updateToggleButton(effective);
    emitThemeChange(effective);
  });

  setupBrandScrollGradient();
}

setupThemeToggle();
