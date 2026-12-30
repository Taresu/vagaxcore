// Serves the static download page in site/ with strict response headers.
const CONTENT_SECURITY_POLICY = [
  "default-src 'none'",
  "base-uri 'none'",
  "frame-ancestors 'none'",
  "form-action 'none'",
  "script-src 'self'",
  "style-src 'self'",
  "img-src 'self'",
  "font-src 'self'",
  'connect-src https://api.github.com',
].join('; ');

export const SECURITY_HEADERS = Object.freeze({
  'Content-Security-Policy': CONTENT_SECURITY_POLICY,
  'Permissions-Policy': 'camera=(), geolocation=(), microphone=(), payment=(), usb=()',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Strict-Transport-Security': 'max-age=31536000',
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
});

// RFC 9116. Renew Expires before it passes (at most a year ahead).
export const SECURITY_TXT = [
  'Contact: https://github.com/Taresu/vagaxcore/security/advisories/new',
  'Expires: 2027-12-26T00:00:00.000Z',
  'Preferred-Languages: pt-BR, en',
  'Canonical: https://vagaxcore.thales-salata.dev/.well-known/security.txt',
  'Policy: https://github.com/Taresu/vagaxcore/blob/main/SECURITY.md',
  '',
].join('\n');

// Static assets default to "public, max-age=0, must-revalidate", and with run_worker_first a
// _headers file does not apply, so repeat visits would revalidate every font and screenshot.
// HTML, CSS and JS keep that default, so a new version of the page shows up at once.
export function cacheControl(pathname) {
  if (pathname.startsWith('/fonts/')) return 'public, max-age=31536000, immutable';
  if (pathname.startsWith('/telas/') || ['/hoje.png', '/fit/og.png', '/favicon.svg'].includes(pathname)) {
    return 'public, max-age=259200';
  }
  return null;
}

function secured(response, cache = null) {
  const copy = new Response(response.body, response);
  for (const [name, value] of Object.entries(SECURITY_HEADERS)) copy.headers.set(name, value);
  if (cache && response.ok) copy.headers.set('Cache-Control', cache);
  return copy;
}

export default {
  async fetch(request, env) {
    if (request.method !== 'GET' && request.method !== 'HEAD') {
      return secured(new Response('Method Not Allowed', { status: 405, headers: { Allow: 'GET, HEAD' } }));
    }
    const { pathname } = new URL(request.url);
    if (pathname === '/.well-known/security.txt') {
      const body = request.method === 'HEAD' ? null : SECURITY_TXT;
      return secured(new Response(body, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } }), 'public, max-age=86400');
    }
    return secured(await env.ASSETS.fetch(request), cacheControl(pathname));
  },
};
