import { OTHER_POINTS, requirementPoints } from './score.js';
import { detectSystem } from './system.js';

const NAMES = { windows: 'Windows', mac: 'macOS', linux: 'Linux' };
const button = document.getElementById('download');
const note = document.getElementById('download-note');

// Each tab list shows one of its panels at a time.
function setupTabs(list) {
  const tabs = [...list.querySelectorAll('[role="tab"]')];
  function choose(chosen, focus = false) {
    for (const tab of tabs) {
      const active = tab === chosen;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
      document.getElementById(tab.getAttribute('aria-controls')).hidden = !active;
    }
    if (focus) chosen.focus();
    list.scrollTo({ left: chosen.offsetLeft - (list.clientWidth - chosen.offsetWidth) / 2 });
  }
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => choose(tab));
    // Get the picture ready while the pointer is still on its way to the click.
    tab.addEventListener('pointerenter', () => {
      const image = document.getElementById(tab.getAttribute('aria-controls')).querySelector('img');
      if (image) image.loading = 'eager';
    });
    tab.addEventListener('keydown', (event) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
      if (!step) return;
      event.preventDefault();
      choose(tabs[(index + step + tabs.length) % tabs.length], true);
    });
  });
  choose(tabs[0]);

  // On touch screens, swiping a panel sideways goes to the next one.
  for (const [index, tab] of tabs.entries()) {
    const panel = document.getElementById(tab.getAttribute('aria-controls'));
    let start = null;
    panel.addEventListener('touchstart', (event) => {
      start = event.touches.length === 1 ? event.touches[0] : null;
    }, { passive: true });
    panel.addEventListener('touchend', (event) => {
      if (!start) return;
      const x = event.changedTouches[0].clientX - start.clientX;
      const y = event.changedTouches[0].clientY - start.clientY;
      start = null;
      const next = tabs[index + (x < 0 ? 1 : -1)];
      if (next && Math.abs(x) > 50 && Math.abs(x) > 2 * Math.abs(y)) choose(next);
    }, { passive: true });
  }
  return choose;
}

document.documentElement.classList.add('js');
const system = detectSystem(navigator);
for (const list of document.querySelectorAll('[role="tablist"]')) {
  const choose = setupTabs(list);
  const own = list.querySelector(`#tab-${system}`);
  if (own) choose(own);
}

// The enlarged image follows the theme of the one on screen.
for (const shot of document.querySelectorAll('.shot')) {
  shot.addEventListener('click', () => { shot.href = shot.querySelector('img').currentSrc; });
}

if (NAMES[system]) button.textContent = `Baixar para ${NAMES[system]}`;
if (system === 'phone') {
  note.textContent = 'O VagaXcore roda no computador. Abra esta página nele para baixar: vagaxcore.thales-salata.dev';
}

for (const copy of document.querySelectorAll('[data-copy]')) {
  copy.hidden = !navigator.clipboard;
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(document.getElementById(copy.dataset.copy).textContent);
      copy.textContent = 'Copiado';
    } catch {
      copy.textContent = 'Selecione e copie';
    }
    setTimeout(() => { copy.textContent = 'Copiar'; }, 2000);
  });
}

// The version is a detail: when GitHub does not answer, the page simply does not show it.
fetch('https://api.github.com/repos/Taresu/vagaxcore/releases/latest')
  .then((response) => (response.ok ? response.json() : null))
  .then((release) => {
    const file = release?.assets?.find((asset) => asset.name === 'vagaxcore.zip');
    if (!file || !/^v\d+\.\d+\.\d+$/.test(release.tag_name)) return;
    const size = (file.size / 1024 / 1024).toLocaleString('pt-BR', { maximumFractionDigits: 1 });
    const date = new Date(release.published_at).toLocaleDateString('pt-BR', { dateStyle: 'long' });
    document.getElementById('version').textContent = `Versão ${release.tag_name.slice(1)}, de ${date}. Arquivo .zip de ${size} MB.`;
  })
  .catch(() => {});

// The X-ray in the header answers to what the visitor knows.
function setupXray() {
  const jobItems = [...document.getElementById('xray-job').children];
  const youItems = [...document.getElementById('xray-you').children];
  const names = jobItems.map((item) => item.textContent);
  const known = names.map((_, index) => !jobItems[index].classList.contains('gap'));
  const list = document.getElementById('xray-you');
  list.setAttribute('aria-label', 'Marque o que você sabe');

  const buttons = names.map((name, index) => {
    const skill = document.createElement('button');
    skill.type = 'button';
    skill.textContent = name;
    skill.addEventListener('click', () => {
      known[index] = !known[index];
      update();
      const missing = names.filter((_, i) => !known[i]);
      document.getElementById('xray-status').textContent = `Nota ${score()} de 100. ${missing.length ? `Falta: ${missing.join(', ')}.` : 'Nada em falta.'}`;
    });
    youItems[index].replaceChildren(skill);
    return skill;
  });

  const score = () => OTHER_POINTS + requirementPoints(known.filter(Boolean).length, names.length);
  function update() {
    names.forEach((_, index) => {
      jobItems[index].classList.toggle('gap', !known[index]);
      youItems[index].classList.toggle('gap', !known[index]);
      buttons[index].setAttribute('aria-pressed', String(known[index]));
    });
    document.getElementById('xray-score').textContent = score();
    document.getElementById('xray').style.setProperty('--known', known.filter(Boolean).length / names.length);
  }
  update();
  document.getElementById('xray-note').textContent = 'Toque no que você sabe. Aqui, área, cidade e nível já combinam e somam 55 pontos.';
}
setupXray();

// The title goes through its verbs once and stops, in under 5 seconds (WCAG 2.2.2), so it needs no
// pause button. Screen readers always get the fixed text.
const VERBS = ['Compare', 'Priorize', 'Organize', 'Acompanhe', 'Encontre'];
const verb = document.getElementById('verb');

async function showVerbs() {
  const timing = { duration: 240, easing: 'cubic-bezier(.4, 0, .2, 1)', fill: 'forwards' };
  for (const next of VERBS) {
    await new Promise((resolve) => { setTimeout(resolve, 520); });
    await verb.animate({ transform: ['none', 'translateY(-115%)'] }, timing).finished;
    verb.textContent = next;
    await verb.animate({ transform: ['translateY(115%)', 'none'] }, timing).finished;
  }
}

if (!matchMedia('(prefers-reduced-motion: reduce)').matches) setTimeout(showVerbs, 500);
