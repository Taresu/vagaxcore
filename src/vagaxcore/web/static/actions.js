// Runs the handlers named in data-click and data-change, so the pages need no inline event
// attributes and the Content-Security-Policy can refuse any inline script without a nonce.
(() => {
  const allowed = new Set([
    'toggleVagaXcoreTheme',
    'setAppStatusFromBtn',
    'openDiagnostic',
    'toggleDesc',
    'changeStatusFromSelect',
  ]);

  function run(element, name) {
    if (!allowed.has(name) || typeof window[name] !== 'function') return;
    window[name]('arg' in element.dataset ? element.dataset.arg : element);
  }

  document.addEventListener('click', (event) => {
    const element = event.target.closest('[data-click]');
    if (element) run(element, element.dataset.click);
  });
  document.addEventListener('change', (event) => {
    const element = event.target.closest('[data-change]');
    if (element) run(element, element.dataset.change);
  });
})();
