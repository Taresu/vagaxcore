// Search over the guides. It runs in the browser: nothing the person types leaves the page.
const MAX_RESULTS = 12;
const SNIPPET = 170;
const COMMON = new Set('a ao aos as com como da das de do dos e em eu mais na nas no nos o os ou para pela pelo por que se sem ser um uma é'.split(' ').map(fold));

// One output character per input character, so that a position in the folded text is valid in the original.
export function fold(text) {
  return Array.from(text, (char) => {
    const plain = char.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
    return plain.length === char.length ? plain : char;
  }).join('');
}

export function queryWords(query) {
  const words = [...new Set(fold(query).match(/[\p{L}\p{N}][\p{L}\p{N}+#./-]*/gu) ?? [])].map((word) => word.replace(/[./-]+$/, ''));
  const useful = words.filter((word) => !COMMON.has(word));
  // "abusivas" also finds "abusiva".
  return (useful.length ? useful : words).map((word) => (word.length > 4 ? word.replace(/s$/, '') : word));
}

function wordStart(text, word) {
  for (let at = text.indexOf(word); at !== -1; at = text.indexOf(word, at + 1)) {
    if (at === 0 || !/[\p{L}\p{N}]/u.test(text[at - 1])) return at;
  }
  return -1;
}

export function search(query, sections) {
  const words = queryWords(query);
  if (!words.length) return [];
  const found = [];
  for (const section of sections) {
    const heading = fold(section.heading);
    const text = fold(section.text);
    const guide = fold(section.guide);
    let matched = 0;
    let score = 0;
    let at = -1;
    for (const word of words) {
      const inHeading = wordStart(heading, word) !== -1;
      const inText = wordStart(text, word);
      const inGuide = wordStart(guide, word) !== -1;
      if (inHeading || inText !== -1 || inGuide) matched += 1;
      score += (inHeading ? 5 : 0) + (inText !== -1 ? 2 : 0) + (inGuide ? 1 : 0);
      if (inText !== -1 && (at === -1 || inText < at)) at = inText;
    }
    if (matched) found.push({ section, matched, score, at });
  }
  // Only the sections with the most words of the search: all of them, when some section has all.
  const best = Math.max(0, ...found.map((result) => result.matched));
  return found.filter((result) => result.matched === best).sort((a, b) => b.score - a.score);
}

export function snippet({ section, at }) {
  let start = Math.max(0, at - 50);
  if (start) start = section.text.indexOf(' ', start) + 1;
  let end = Math.min(section.text.length, start + SNIPPET);
  if (end < section.text.length) end = Math.max(section.text.lastIndexOf(' ', end), at + 1);
  return `${start ? '… ' : ''}${section.text.slice(start, end)}${end < section.text.length ? ' …' : ''}`;
}

function marked(text, words) {
  const folded = fold(text);
  const nodes = [];
  let done = 0;
  while (done < text.length) {
    let next = null;
    for (const word of words) {
      const at = wordStart(folded.slice(done), word);
      if (at !== -1 && (!next || at < next.at)) next = { at, length: word.length };
    }
    if (!next) break;
    const mark = document.createElement('mark');
    mark.textContent = text.slice(done + next.at, done + next.at + next.length);
    nodes.push(text.slice(done, done + next.at), mark);
    done += next.at + next.length;
  }
  return [...nodes, text.slice(done)];
}

function setup() {
  const form = document.getElementById('busca');
  const field = document.getElementById('busca-campo');
  const status = document.getElementById('busca-estado');
  const list = document.getElementById('busca-resultados');
  const guides = document.getElementById('guias');
  let texts = null;
  // The texts are only downloaded by who searches.
  const load = () => {
    texts ??= import('./textos.js').then((module) => module.SECTIONS).catch((error) => { texts = null; throw error; });
    return texts;
  };

  async function update() {
    const query = field.value.trim();
    if (query.length < 2) {
      list.hidden = true;
      guides.hidden = false;
      status.textContent = '';
      return;
    }
    let sections;
    try {
      sections = await load();
    } catch {
      status.textContent = 'Não foi possível carregar a busca. Tente de novo.';
      return;
    }
    if (query !== field.value.trim()) return;
    const words = queryWords(query);
    const results = search(query, sections);
    list.replaceChildren(...results.slice(0, MAX_RESULTS).map((result) => {
      const item = document.createElement('li');
      const link = document.createElement('a');
      link.href = result.section.url;
      link.append(...marked(result.section.heading, words));
      const from = document.createElement('span');
      from.className = 'small';
      from.textContent = result.section.guide;
      const text = document.createElement('p');
      text.append(...marked(snippet(result), words));
      item.append(link, from, text);
      return item;
    }));
    list.hidden = !results.length;
    guides.hidden = Boolean(results.length);
    if (!results.length) status.textContent = 'Nada encontrado. Tente outra palavra ou escolha um guia abaixo.';
    else if (results.length > MAX_RESULTS) status.textContent = `${results.length} trechos encontrados. Estes são os ${MAX_RESULTS} mais próximos.`;
    else status.textContent = results.length === 1 ? '1 trecho encontrado.' : `${results.length} trechos encontrados.`;
  }

  field.addEventListener('focus', () => { load().catch(() => {}); }, { once: true });
  field.addEventListener('input', update);
  form.addEventListener('submit', (event) => { event.preventDefault(); update(); });
  // The browser may bring the text back when the person returns to the page.
  if (field.value) update();
}

if (typeof document !== 'undefined') setup();
