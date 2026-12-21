import { detectSystem } from './system.js';

const NAMES = { windows: 'Windows', mac: 'macOS', linux: 'Linux' };
const tabs = [...document.querySelectorAll('[role="tab"]')];
const button = document.getElementById('download');
const note = document.getElementById('download-note');

function choose(system, focus = false) {
  for (const tab of tabs) {
    const active = tab.id === `tab-${system}`;
    tab.setAttribute('aria-selected', String(active));
    tab.tabIndex = active ? 0 : -1;
    document.getElementById(tab.getAttribute('aria-controls')).hidden = !active;
    if (active && focus) tab.focus();
  }
}

tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => choose(tab.id.slice(4)));
  tab.addEventListener('keydown', (event) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (!step) return;
    event.preventDefault();
    choose(tabs[(index + step + tabs.length) % tabs.length].id.slice(4), true);
  });
});

document.documentElement.classList.add('js');
const system = detectSystem(navigator);
choose(NAMES[system] ? system : 'windows');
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

// The title changes its verb. Screen readers always get the fixed text.
const VERBS = ['Encontre', 'Compare', 'Priorize', 'Organize', 'Acompanhe'];
const verb = document.getElementById('verb');
const verbToggle = document.getElementById('verb-toggle');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
let paused = false;
let current = 0;

async function nextVerb() {
  if (paused || calm.matches || document.hidden) return;
  const timing = { duration: 260, easing: 'cubic-bezier(.4, 0, .2, 1)', fill: 'forwards' };
  await verb.animate({ transform: ['none', 'translateY(-115%)'] }, timing).finished;
  current = (current + 1) % VERBS.length;
  verb.textContent = VERBS[current];
  verb.animate({ transform: ['translateY(115%)', 'none'] }, timing);
}

const showToggle = () => { verbToggle.hidden = calm.matches; };
showToggle();
calm.addEventListener('change', showToggle);
verbToggle.addEventListener('click', () => {
  paused = !paused;
  verbToggle.classList.toggle('paused', paused);
  verbToggle.setAttribute('aria-label', `${paused ? 'Retomar' : 'Pausar'} a troca de palavras no título`);
});
setInterval(nextVerb, 2400);
