// Persistent theme mode (dark/light/system) and color palette switcher.
(function () {
  var STORAGE_KEY = 'vagaxcore-theme';
  var PALETTE_KEY = 'vagaxcore-palette';
  var VALID_PALETTES = ['teal', 'ocean', 'indigo', 'emerald', 'amber', 'rose'];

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
    document.documentElement.dataset.theme = theme;
    document.documentElement.style.colorScheme = theme;
    document.documentElement.dataset.palette = palette;
    updateToggleLabel(theme);
    try {
      window.dispatchEvent(new CustomEvent('vagaxcore:appearance-change', {
        detail: { mode: mode, theme: theme, palette: palette },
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
    updateToggleLabel(document.documentElement.dataset.theme || 'dark');
  });
})();
