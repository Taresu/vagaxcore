// Persistent theme mode (dark/light/system) and color palette switcher.
(function () {
  var STORAGE_KEY = 'vagaxcore-theme';
  var PALETTE_KEY = 'vagaxcore-palette';
  var FONT_KEY = 'vagaxcore-font';
  var VALID_PALETTES = ['teal', 'ocean', 'indigo', 'purple', 'fuchsia', 'emerald', 'lime', 'amber', 'orange', 'red', 'rose', 'mono'];
  var VALID_FONTS = ['system', 'ibm-plex', 'space-jakarta', 'geist', 'jakarta'];
  var PALETTE_BRAND = {
    teal: ['#14b8a6', '#2dd4bf'],
    ocean: ['#60a5fa', '#93c5fd'],
    indigo: ['#818cf8', '#a5b4fc'],
    purple: ['#c084fc', '#d8b4fe'],
    fuchsia: ['#e879f9', '#f0abfc'],
    emerald: ['#10b981', '#34d399'],
    lime: ['#a3e635', '#bef264'],
    amber: ['#f59e0b', '#fbbf24'],
    orange: ['#fb923c', '#fdba74'],
    red: ['#f87171', '#fca5a5'],
    rose: ['#fb7185', '#fda4af'],
    mono: ['#cbd5e1', '#ffffff'],
  };

  function updateFavicon(palette) {
    var link = document.querySelector('link[rel="icon"]');
    if (!link) return;
    var pair = PALETTE_BRAND[palette] || PALETTE_BRAND.teal;
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
      + '<rect x="1" y="1" width="62" height="62" rx="14" fill="#0e151b" stroke="#22323f" stroke-width="2"/>'
      + '<path d="M19 13 C24.8 22.8 27.6 27.4 27.6 32 C27.6 36.6 24.8 41.2 19 51" fill="none" stroke="#e2e8f0" stroke-width="6.4" stroke-linecap="round"/>'
      + '<path d="M45 13 C39.2 22.8 36.4 27.4 36.4 32 C36.4 36.6 39.2 41.2 45 51" fill="none" stroke="' + pair[0] + '" stroke-width="6.4" stroke-linecap="round"/>'
      + '<circle cx="32" cy="32" r="6.8" fill="#0e151b"/>'
      + '<circle cx="32" cy="32" r="4.3" fill="' + pair[1] + '"/>'
      + '</svg>';
    link.setAttribute('href', 'data:image/svg+xml,' + encodeURIComponent(svg));
  }

  function readStorage(key) {
    try {
      return window.localStorage.getItem(key);
    } catch (_err) {
      return null;
    }
  }

  function writeStorage(key, value) {
    try {
      window.localStorage.setItem(key, value);
    } catch (_err) {
      // Ignore storage restrictions.
    }
  }

  function getThemeMode() {
    var saved = readStorage(STORAGE_KEY);
    if (saved === 'light' || saved === 'dark' || saved === 'system') return saved;
    return 'system';
  }

  function resolveTheme(mode) {
    if (mode === 'light' || mode === 'dark') return mode;
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches) {
      return 'light';
    }
    return 'dark';
  }

  function getPalette() {
    var saved = readStorage(PALETTE_KEY);
    if (saved && VALID_PALETTES.indexOf(saved) >= 0) return saved;
    return 'teal';
  }

  function getFont() {
    var saved = readStorage(FONT_KEY);
    if (saved && VALID_FONTS.indexOf(saved) >= 0) return saved;
    return 'system';
  }

  function updateToggleLabel(theme) {
    var btn = document.getElementById('theme-toggle');
    if (!btn) return;
    var label = theme === 'light' ? 'Alternar para tema escuro' : 'Alternar para tema claro';
    btn.setAttribute('aria-label', label);
    btn.setAttribute('title', label);
  }

  function applyAppearance() {
    var mode = getThemeMode();
    var theme = resolveTheme(mode);
    var palette = getPalette();
    var font = getFont();
    document.documentElement.dataset.theme = theme;
    document.documentElement.style.colorScheme = theme;
    document.documentElement.dataset.palette = palette;
    document.documentElement.dataset.font = font;
    updateFavicon(palette);
    updateToggleLabel(theme);
    try {
      window.dispatchEvent(new CustomEvent('vagaxcore:appearance-change', {
        detail: { mode: mode, theme: theme, palette: palette, font: font },
      }));
    } catch (_err) {
      // Ignore environments without CustomEvent.
    }
  }

  window.toggleVagaXcoreTheme = function () {
    var next = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light';
    writeStorage(STORAGE_KEY, next);
    applyAppearance();
  };

  window.setVagaXcoreThemeMode = function (mode) {
    if (mode !== 'dark' && mode !== 'light' && mode !== 'system') return;
    writeStorage(STORAGE_KEY, mode);
    applyAppearance();
  };

  window.getVagaXcoreThemeMode = function () {
    return getThemeMode();
  };

  window.setVagaXcorePalette = function (palette) {
    if (VALID_PALETTES.indexOf(palette) < 0) return;
    writeStorage(PALETTE_KEY, palette);
    applyAppearance();
  };

  window.getVagaXcorePalette = function () {
    return getPalette();
  };

  window.setVagaXcoreFont = function (font) {
    if (VALID_FONTS.indexOf(font) < 0) return;
    writeStorage(FONT_KEY, font);
    applyAppearance();
  };

  window.getVagaXcoreFont = function () {
    return getFont();
  };

  applyAppearance();
  if (window.matchMedia) {
    var mql = window.matchMedia('(prefers-color-scheme: light)');
    var onSystemChange = function () {
      if (getThemeMode() === 'system') applyAppearance();
    };
    if (typeof mql.addEventListener === 'function') {
      mql.addEventListener('change', onSystemChange);
    } else if (typeof mql.addListener === 'function') {
      mql.addListener(onSystemChange);
    }
  }
  document.addEventListener('DOMContentLoaded', function () {
    updateFavicon(getPalette());
    updateToggleLabel(document.documentElement.dataset.theme || 'dark');
  });
})();
