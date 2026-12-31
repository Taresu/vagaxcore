import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import test from 'node:test';

import worker, { SECURITY_HEADERS, SECURITY_TXT, cacheControl } from './worker.js';
import { detectSystem, downloadAsset } from '../site/system.js';
import { fold, search, snippet } from '../site/guias/busca.js';
import { SECTIONS } from '../site/guias/textos.js';
import { requirementPoints } from '../site/score.js';

const site = new URL('../site/', import.meta.url);
const guides = readdirSync(new URL('guias/', site), { withFileTypes: true }).filter((entry) => entry.isDirectory());
const pages = ['index.html', 'fit/index.html', 'guias/index.html', ...guides.map(({ name }) => `guias/${name}/index.html`)].map((name) => ({
  base: new URL(name, site),
  html: readFileSync(new URL(name, site), 'utf8'),
}));
const env = { ASSETS: { fetch: async () => new Response('ok', { headers: { ETag: '"x"' } }) } };

test('adds the response headers and keeps the ones from the asset', async () => {
  const response = await worker.fetch(new Request('https://example.test/'), env);
  assert.equal(await response.text(), 'ok');
  assert.equal(response.headers.get('ETag'), '"x"');
  for (const [name, value] of Object.entries(SECURITY_HEADERS)) assert.equal(response.headers.get(name), value);
});

test('accepts only reads', async () => {
  const response = await worker.fetch(new Request('https://example.test/', { method: 'POST' }), env);
  assert.equal(response.status, 405);
});

test('the pages work under their own content policy', () => {
  for (const { base, html } of pages) {
    // A JSON-LD data block is never run by the browser, so script-src 'self' does not need to allow it.
    assert.doesNotMatch(html, /<style|\sstyle=|\son\w+=|<script(?![^>]*\bsrc=)(?! type="application\/ld\+json">)/);
    for (const [, path] of html.matchAll(/(?:src|href)="(\.\.?\/[^"#]*)/g)) assert.ok(existsSync(new URL(path, base)), path);
  }
});

test('every internal link has a target and every tab has a panel', () => {
  const [home, ...others] = pages.map(({ html }) => ({ html, ids: new Set([...html.matchAll(/\sid="([^"]+)"/g)].map((match) => match[1])) }));
  for (const { html, ids } of [home, ...others]) {
    for (const [, id] of html.matchAll(/(?:href="#|aria-controls="|aria-labelledby=")([^"]+)"/g)) assert.ok(ids.has(id), id);
  }
  for (const { html } of others) {
    for (const [, id] of html.matchAll(/href="(?:\.\.\/)+#([^"]+)"/g)) assert.ok(home.ids.has(id), id);
  }
});

test('recognizes each system, including phones that look like computers', () => {
  const windows = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)';
  const mac = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)';
  assert.equal(detectSystem({ userAgent: windows }), 'windows');
  assert.equal(detectSystem({ userAgent: mac, maxTouchPoints: 0 }), 'mac');
  assert.equal(detectSystem({ userAgent: mac, maxTouchPoints: 5 }), 'phone');
  assert.equal(detectSystem({ userAgent: 'Mozilla/5.0 (X11; Linux x86_64)' }), 'linux');
  assert.equal(detectSystem({ userAgent: 'Mozilla/5.0 (Linux; Android 16; Pixel)' }), 'phone');
  assert.equal(detectSystem({ userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 19_0 like Mac OS X)' }), 'phone');
  assert.equal(detectSystem({ userAgent: '' }), null);
  assert.equal(detectSystem({ userAgentData: { platform: 'Windows', mobile: false } }), 'windows');
  assert.equal(detectSystem({ userAgentData: { platform: 'macOS', mobile: false } }), 'mac');
  assert.equal(detectSystem({ userAgentData: { platform: 'Linux', mobile: false } }), 'linux');
  assert.equal(detectSystem({ userAgentData: { platform: 'Android', mobile: true } }), 'phone');
  assert.equal(downloadAsset('windows'), 'vagaxcore-windows.zip');
  assert.equal(downloadAsset('mac'), 'vagaxcore-macos.zip');
  assert.equal(downloadAsset('linux'), 'vagaxcore-linux.zip');
  assert.equal(downloadAsset('phone'), 'vagaxcore.zip');
  assert.equal(downloadAsset(null), 'vagaxcore.zip');
});

test('the example score follows the program', () => {
  // tests/test_launchers_and_release.py checks the same numbers against fit_engine.py.
  const points = (total) => Array.from({ length: total + 1 }, (_, known) => requirementPoints(known, total));
  assert.deepEqual(points(5), [1, 10, 18, 27, 35, 44]);
  assert.deepEqual(points(6), [0, 8, 15, 22, 30, 38, 45]);
});

test('fonts and screenshots are cached, pages are revalidated', async () => {
  assert.equal(cacheControl('/fonts/jetbrains-mono-latin-wght-normal.woff2'), 'public, max-age=31536000, immutable');
  assert.equal(cacheControl('/telas/hoje.webp'), 'public, max-age=259200');
  assert.equal(cacheControl('/hoje.png'), 'public, max-age=259200');
  assert.equal(cacheControl('/fit/og.png'), 'public, max-age=259200');
  for (const path of ['/', '/fit/', '/app.js', '/styles.css', '/sitemap.xml']) assert.equal(cacheControl(path), null, path);
  const font = await worker.fetch(new Request('https://example.test/fonts/a.woff2'), env);
  assert.equal(font.headers.get('Cache-Control'), 'public, max-age=31536000, immutable');
  const missing = { ASSETS: { fetch: async () => new Response('no', { status: 404 }) } };
  assert.equal((await worker.fetch(new Request('https://example.test/fonts/x.woff2'), missing)).headers.get('Cache-Control'), null);
});

test('publishes security.txt with a contact and a future expiry', async () => {
  const response = await worker.fetch(new Request('https://example.test/.well-known/security.txt'), env);
  assert.equal(response.status, 200);
  assert.match(response.headers.get('Content-Type'), /^text\/plain/);
  const text = await response.text();
  assert.equal(text, SECURITY_TXT);
  assert.match(text, /^Contact: https:\/\//m);
  const expires = Date.parse(text.match(/^Expires: (.+)$/m)[1]);
  assert.ok(expires > Date.parse('2026-12-26'));
});

test('the search of the guides ignores accents, case and plurals', () => {
  const urls = (query) => search(query, SECTIONS).map(({ section }) => section.url);
  assert.deepEqual(urls('PLANTAO'), urls('plantão'));
  assert.ok(urls('vagas abusivas')[0].startsWith('./vaga-abusiva/'));
  assert.ok(urls('quantas horas pode ter um estágio')[0].endsWith('#quantas-horas-pode-ter-um-estagio'));
  assert.ok(urls('Gupy').some((url) => url.startsWith('./o-que-e-ats/')));
  assert.deepEqual(urls('xyzxyz'), []);
  assert.deepEqual(urls('   '), []);
  assert.deepEqual(urls('.*+?()['), []);
});

test('the search result shows the place that was found', () => {
  assert.equal(fold('Não İ ﬁ').length, 'Não İ ﬁ'.length);
  for (const query of ['plantão', 'estágio', 'salário', 'C++', '.bat']) {
    for (const result of search(query, SECTIONS)) assert.ok(snippet(result).length <= 260, result.section.url);
  }
  const [first] = search('multa', SECTIONS).filter(({ at }) => at !== -1);
  assert.match(fold(snippet(first)), /multa/);
});
