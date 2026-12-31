import { ALIASES, AREAS } from './areas.js';
import { OTHER_POINTS, requirementPoints } from './score.js';
import { detectSystem, downloadAsset } from './system.js';
import { getEffectiveTheme } from './theme.js';

const NAMES = { windows: 'Windows', mac: 'macOS', linux: 'Linux' };
const SITE_URL = 'https://vagaxcore.thales-salata.dev/';
const RELEASE_BASE = 'https://github.com/Taresu/vagaxcore/releases/latest/download';
const button = document.getElementById('download');
const note = document.getElementById('download-note');
const lightbox = document.getElementById('lightbox');
const lightboxImg = document.getElementById('lightbox-img');
const lightboxTitle = document.getElementById('lightbox-title');
const lightboxClose = document.getElementById('lightbox-close');

// Keeps screenshot <picture> elements aligned when the visitor overrides the system theme.
function syncPicturesTheme(theme) {
  const manual = document.documentElement.dataset.theme;
  const dark = theme === 'dark';
  for (const picture of document.querySelectorAll('picture[data-shot]')) {
    const slug = picture.dataset.shot;
    const sources = picture.querySelectorAll('source');
    const img = picture.querySelector('img');
    if (sources.length < 3 || !img) continue;
    // The page adds ?v= to each address, so a new screenshot never shows an old saved copy.
    const { search } = new URL(img.src);
    if (manual === 'dark' || manual === 'light') {
      sources[0].media = '(max-width: 520px)';
      sources[0].srcset = dark
        ? `./telas/${slug}-celular-escuro.webp${search}`
        : `./telas/${slug}-celular.webp${search}`;
      sources[1].media = 'not all';
      sources[2].media = 'not all';
      img.src = dark ? `./telas/${slug}-escuro.webp${search}` : `./telas/${slug}.webp${search}`;
    } else {
      sources[0].media = '(max-width: 520px) and (prefers-color-scheme: dark)';
      sources[0].srcset = `./telas/${slug}-celular-escuro.webp${search}`;
      sources[1].media = '(max-width: 520px)';
      sources[1].srcset = `./telas/${slug}-celular.webp${search}`;
      sources[2].media = '(prefers-color-scheme: dark)';
      sources[2].srcset = `./telas/${slug}-escuro.webp${search}`;
      img.src = `./telas/${slug}.webp${search}`;
    }
  }
}

// The screens change by themselves. The line under the active tab is a CSS animation, and the next
// screen comes when it ends, so pausing the line pauses the tour.
function setupTour(list, choose) {
  const section = list.closest('section');
  const tabs = [...list.children];
  const toggle = document.getElementById('tour-toggle');
  const after = (tab, step = 1) => tabs[(tabs.indexOf(tab) + step + tabs.length) % tabs.length];

  function go(step) {
    choose(after(list.querySelector('[aria-selected="true"]'), step));
    list.dispatchEvent(new Event('pick'));
  }
  for (const [id, step] of [['tour-back', -1], ['tour-next', 1]]) {
    const stepButton = document.getElementById(id);
    stepButton.addEventListener('click', () => go(step));
    stepButton.hidden = false;
  }
  document.addEventListener('keydown', (event) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (!step || event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey) return;
    if (lightbox?.open) return;
    const onTourControl = event.target === document.body || Boolean(event.target?.closest?.('.tour-bar'));
    if (!onTourControl || event.target?.getAttribute?.('role') === 'tab') return;
    if (!section.classList.contains('in-view')) return;
    event.preventDefault();
    go(step);
  });
  new IntersectionObserver(([entry]) => section.classList.toggle('in-view', entry.isIntersecting), { threshold: 0.4 }).observe(section);
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  function play(on) {
    section.classList.toggle('touring', on);
    toggle.setAttribute('aria-label', on ? 'Pausar a troca de telas' : 'Retomar a troca de telas');
  }
  list.addEventListener('animationstart', (event) => loadPicture(after(event.target)));
  list.addEventListener('animationend', (event) => choose(after(event.target)));
  list.addEventListener('pick', () => play(false));
  toggle.addEventListener('click', () => play(!section.classList.contains('touring')));
  toggle.hidden = false;
  play(true);
}

function loadPicture(tab) {
  const image = document.getElementById(tab.getAttribute('aria-controls')).querySelector('img');
  if (image) image.loading = 'eager';
}

// Each tab list shows one of its panels at a time.
function setupTabs(list) {
  const tabs = [...list.querySelectorAll('[role="tab"]')];
  function choose(chosen, focus = false) {
    const before = tabs.findIndex((tab) => tab.getAttribute('aria-selected') === 'true');
    const back = before - tabs.indexOf(chosen);
    const section = list.closest('section');
    section.classList.toggle('going-back', back === 1 || back === 1 - tabs.length);
    // Keyboard tab switching is instantaneous (never delay repeated keyboard actions).
    section.classList.toggle('instant', Boolean(focus));
    for (const tab of tabs) {
      const active = tab === chosen;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
      document.getElementById(tab.getAttribute('aria-controls')).hidden = !active;
    }
    if (focus) chosen.focus();
    list.scrollTo({ left: chosen.offsetLeft - (list.clientWidth - chosen.offsetWidth) / 2 });
  }
  function pick(chosen, focus) {
    choose(chosen, focus);
    list.dispatchEvent(new Event('pick'));
  }
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => pick(tab));
    // Get the picture ready while the pointer is still on its way to the click.
    tab.addEventListener('pointerenter', () => loadPicture(tab));
    tab.addEventListener('keydown', (event) => {
      if (event.key === 'Home') {
        event.preventDefault();
        pick(tabs[0], true);
        return;
      }
      if (event.key === 'End') {
        event.preventDefault();
        pick(tabs[tabs.length - 1], true);
        return;
      }
      const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
      if (!step) return;
      event.preventDefault();
      pick(tabs[(index + step + tabs.length) % tabs.length], true);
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
      if (next && Math.abs(x) > 50 && Math.abs(x) > 2 * Math.abs(y)) pick(next);
    }, { passive: true });
  }
  return choose;
}

document.documentElement.classList.add('js');
syncPicturesTheme(getEffectiveTheme());
document.addEventListener('vagaxcore:theme', (event) => syncPicturesTheme(event.detail.theme));

const system = detectSystem(navigator);
let telasTablist = null;
for (const list of document.querySelectorAll('[role="tablist"]')) {
  const choose = setupTabs(list);
  const own = list.querySelector(`#tab-${system}`);
  if (own) choose(own);
  if (list.closest('#telas')) {
    telasTablist = list;
    setupTour(list, choose);
  }
}

// Open screenshots inside an accessible native <dialog> lightbox.
for (const shot of document.querySelectorAll('.shot')) {
  shot.addEventListener('click', (event) => {
    const img = shot.querySelector('img');
    const src = img?.currentSrc || img?.src || shot.href;
    if (!lightbox || typeof lightbox.showModal !== 'function') {
      shot.href = src;
      return;
    }
    event.preventDefault();
    if (telasTablist) telasTablist.dispatchEvent(new Event('pick'));
    const panelName = shot.closest('.panel')?.querySelector('.panel-name')?.textContent;
    lightboxTitle.textContent = panelName || shot.getAttribute('aria-label') || 'Tela do VagaXcore';
    lightboxImg.src = src;
    lightboxImg.alt = img?.alt || lightboxTitle.textContent;
    lightbox.showModal();
  });
}
if (lightbox) {
  lightboxClose?.addEventListener('click', () => lightbox.close());
  lightbox.addEventListener('click', (event) => {
    if (event.target === lightbox) lightbox.close();
  });
}

function renderOtherSystems(current) {
  const others = Object.keys(NAMES).filter((key) => key !== current);
  const nodes = ['Outro sistema: '];
  others.forEach((key, index) => {
    if (index > 0) nodes.push(' · ');
    const link = document.createElement('a');
    link.dataset.os = key;
    link.href = `${RELEASE_BASE}/${downloadAsset(key)}`;
    link.textContent = NAMES[key];
    nodes.push(link);
  });
  nodes.push('.');
  note.replaceChildren(...nodes);
}

if (NAMES[system]) {
  button.textContent = `Baixar para ${NAMES[system]}`;
  button.href = `${RELEASE_BASE}/${downloadAsset(system)}`;
  for (const link of document.querySelectorAll('a[data-download-latest]')) {
    link.href = button.href;
  }
  renderOtherSystems(system);
}
if (system === 'phone') {
  const canShare = typeof navigator.share === 'function';
  const defaultLabel = canShare ? 'Enviar link para o computador' : 'Copiar link para abrir no PC';
  button.textContent = defaultLabel;
  button.href = '#instalar';
  button.addEventListener('click', async (event) => {
    event.preventDefault();
    if (canShare) {
      try {
        await navigator.share({
          title: 'VagaXcore',
          text: 'Agregador local de vagas gratuito e sem login.',
          url: SITE_URL,
        });
        return;
      } catch (err) {
        if (err?.name === 'AbortError') return;
      }
    }
    try {
      await navigator.clipboard.writeText(SITE_URL);
      button.textContent = 'Link copiado! Abra no computador';
    } catch {
      button.textContent = 'Copie o endereço: vagaxcore.thales-salata.dev';
    }
    setTimeout(() => { button.textContent = defaultLabel; }, 3500);
  });

  const fallbackLink = document.createElement('a');
  fallbackLink.href = `${RELEASE_BASE}/vagaxcore.zip`;
  fallbackLink.textContent = 'Baixar .zip mesmo assim';
  note.replaceChildren('O VagaXcore roda no computador (Windows, macOS e Linux). ', fallbackLink, '.');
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

function safeDownloadUrl(raw) {
  return typeof raw === 'string' && raw.startsWith('https://github.com/Taresu/vagaxcore/releases/download/')
    ? raw
    : '';
}

// The version is a detail: when GitHub does not answer, the page simply does not show it.
fetch('https://api.github.com/repos/Taresu/vagaxcore/releases/latest')
  .then((response) => (response.ok ? response.json() : null))
  .then((release) => {
    const assets = release?.assets || [];
    const fallback = assets.find((asset) => asset.name === 'vagaxcore.zip');
    const findAsset = (name) => assets.find((asset) => asset.name === name) || fallback;
    const file = findAsset(downloadAsset(system));
    if (!file || !/^v\d+\.\d+\.\d+$/.test(release.tag_name)) return;
    const safeMainUrl = safeDownloadUrl(file.browser_download_url);
    if (safeMainUrl && system !== 'phone') button.href = safeMainUrl;
    if (safeMainUrl) {
      for (const link of document.querySelectorAll('a[data-download-latest]')) {
        link.href = safeMainUrl;
      }
    }
    const wheelFile = assets.find((asset) => asset.name.endsWith('.whl'));
    const safeWheelUrl = wheelFile ? safeDownloadUrl(wheelFile.browser_download_url) : '';
    if (safeWheelUrl) {
      for (const link of document.querySelectorAll('a[data-wheel]')) {
        link.href = safeWheelUrl;
      }
    }
    for (const link of document.querySelectorAll('a[data-os]')) {
      const osFile = findAsset(downloadAsset(link.dataset.os));
      const safeOsUrl = osFile ? safeDownloadUrl(osFile.browser_download_url) : '';
      if (safeOsUrl) link.href = safeOsUrl;
    }
    const size = (file.size / 1024 / 1024).toLocaleString('pt-BR', { maximumFractionDigits: 1 });
    const date = new Date(release.published_at).toLocaleDateString('pt-BR', { dateStyle: 'long' });
    document.getElementById('version').textContent = `Versão ${release.tag_name.slice(1)}, de ${date}. Arquivo .zip de ${size} MB.`;
  })
  .catch(() => {});

// The X-ray in the header answers to the area and to what the visitor knows.
function setupXray() {
  const xray = document.getElementById('xray');
  const job = document.getElementById('xray-job');
  const you = document.getElementById('xray-you');
  const reset = document.getElementById('xray-reset');
  const SHOWN = 6;
  let area = Object.keys(AREAS)[0];
  let specialty = Object.keys(AREAS[area])[0];
  let touched = false;
  // One list of skills for every area, as in the program: Linux counts wherever a job asks for it.
  const known = new Set();
  let terms = [];

  function seedExample() {
    for (const term of AREAS[area][specialty].slice(0, 4)) known.add(term);
  }

  function update(announce, context = '') {
    for (const { name, wanted, button: skillButton } of terms) {
      wanted.classList.toggle('gap', !known.has(name));
      skillButton.parentElement.classList.toggle('gap', !known.has(name));
      skillButton.setAttribute('aria-pressed', String(known.has(name)));
    }
    const missing = terms.map(({ name }) => name).filter((name) => !known.has(name));
    const matches = SHOWN - missing.length;
    const points = requirementPoints(matches, SHOWN);
    const score = OTHER_POINTS + points;
    document.getElementById('xray-match').textContent = matches || '?';
    document.getElementById('xray-points').textContent = matches ? points : '?';
    document.getElementById('xray-score').textContent = matches ? score : '?';
    const rate = Math.round((100 * matches) / SHOWN);
    document.getElementById('xray-rate').textContent = `${rate}%`;
    xray.style.setProperty('--known', matches / SHOWN);
    xray.classList.toggle('blank', !matches);
    const tier = matches === 0 ? 'none' : matches <= 2 ? 'low' : matches === 3 ? 'mid' : matches === 4 ? 'good' : 'high';
    xray.dataset.fitTier = tier;
    if (reset) reset.textContent = matches ? 'Limpar seleção' : 'Ver exemplo';
    if (announce) {
      const prefix = context ? `${context}. ` : '';
      document.getElementById('xray-status').textContent = !matches
        ? `${prefix}Nenhuma habilidade marcada.`
        : `${prefix}${matches} de ${SHOWN} requisitos, ${rate}% de aderência, Fit ${score} de 100. ${missing.length ? `Falta: ${missing.join(', ')}.` : 'Nada em falta.'}`;
    }
  }

  function show(announce, context = '') {
    terms = AREAS[area][specialty].map((name) => {
      const wanted = document.createElement('li');
      wanted.textContent = name;
      const skillButton = document.createElement('button');
      skillButton.type = 'button';
      skillButton.textContent = name;
      skillButton.addEventListener('click', () => {
        touched = true;
        if (!known.delete(name)) known.add(name);
        update(true);
      });
      const item = document.createElement('li');
      item.append(skillButton);
      return { name, wanted, button: skillButton };
    });
    job.replaceChildren(...terms.map(({ wanted }) => wanted));
    you.replaceChildren(...terms.map(({ button: skillButton }) => skillButton.parentElement));
    update(announce, context);
  }

  const areaSelect = document.getElementById('xray-area-select');
  const specialtySelect = document.getElementById('xray-specialty-select');

  function fillSelect(select, names, selected) {
    const options = names.map((name) => {
      const option = document.createElement('option');
      option.value = name;
      option.textContent = ALIASES[name] ? `${name} (${ALIASES[name]})` : name;
      option.selected = name === selected;
      return option;
    });
    select.replaceChildren(...options);
  }

  function showSpecialties() {
    const names = Object.keys(AREAS[area]);
    [specialty] = names;
    fillSelect(specialtySelect, names, specialty);
  }

  areaSelect.addEventListener('change', () => {
    area = areaSelect.value;
    showSpecialties();
    if (!touched) {
      known.clear();
      seedExample();
    }
    show(true, `${area}, ${specialty}`);
  });

  specialtySelect.addEventListener('change', () => {
    specialty = specialtySelect.value;
    if (!touched) {
      known.clear();
      seedExample();
    }
    show(true, `${area}, ${specialty}`);
  });

  if (reset) {
    reset.addEventListener('click', () => {
      if (known.size > 0) {
        touched = true;
        known.clear();
        update(true, 'Seleção limpa');
      } else {
        touched = false;
        seedExample();
        update(true, 'Exemplo restaurado');
      }
    });
  }

  fillSelect(areaSelect, Object.keys(AREAS), area);
  showSpecialties();
  seedExample();
  you.setAttribute('aria-label', 'Marque o que você sabe');
  document.getElementById('xray-note').textContent = 'Toque nas habilidades para recalcular.';
  show(false);
}
setupXray();

// The title goes through the workflow verbs once in ~4.2s (WCAG 2.2.2), then lets the visitor
// cycle them by click, touch or keyboard. It ends on "Encontre", the verb of the page title and
// description, so the rendered H1 that search engines index says the same thing.
// The button's name is only the verb: an aria-label would be read as part of the heading.
const VERB_CYCLE = ['Filtre', 'Compare', 'Acompanhe', 'Encontre'];
const verb = document.getElementById('verb');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
let verbIndex = reducedMotion ? VERB_CYCLE.length - 1 : 0;
let verbAuto = !reducedMotion;
let verbAnim = null;

async function setVerb(nextIndex, animate = true, duration = 180) {
  verbIndex = (nextIndex + VERB_CYCLE.length) % VERB_CYCLE.length;
  if (verbAnim) {
    verbAnim.cancel();
    verbAnim = null;
  }
  const nextText = VERB_CYCLE[verbIndex];
  if (!animate || reducedMotion) {
    verb.textContent = nextText;
    return;
  }
  const timing = { duration, easing: 'cubic-bezier(0.23, 1, 0.32, 1)', fill: 'forwards' };
  const out = verb.animate({ transform: ['none', 'translateY(-115%)'] }, timing);
  verbAnim = out;
  try {
    await out.finished;
  } catch {
    return;
  }
  verb.textContent = nextText;
  const enter = verb.animate({ transform: ['translateY(115%)', 'none'] }, timing);
  verbAnim = enter;
  try {
    await enter.finished;
  } catch {
    return;
  }
  if (verbAnim === enter) verbAnim = null;
}

async function showVerbs() {
  verb.textContent = VERB_CYCLE[0];
  for (let i = 1; i < VERB_CYCLE.length; i += 1) {
    await new Promise((resolve) => { setTimeout(resolve, 950); });
    if (!verbAuto) return;
    await setVerb(i, true, 220);
    if (!verbAuto) return;
  }
  verb.classList.add('verb-ready');
}

if (verb) {
  verb.addEventListener('click', () => {
    verbAuto = false;
    verb.classList.add('verb-ready');
    setVerb(verbIndex + 1, true, 180);
  });
  if (reducedMotion) {
    verb.classList.add('verb-ready');
  } else {
    showVerbs();
  }
}
