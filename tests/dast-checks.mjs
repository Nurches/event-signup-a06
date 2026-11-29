// Safe runtime (DAST-style) checks against OUR OWN servers on 127.0.0.1 only. No third-party systems are scanned.
// Usage: node tests/dast-checks.mjs code|lowcode   (server must already be running)
const base = { code: 'http://127.0.0.1:3000', lowcode: 'http://127.0.0.1:1880' }[process.argv[2]];
const uiPath = { code: '/', lowcode: '/dashboard/signup' }[process.argv[2]];
if (!base) { console.error('usage: code|lowcode'); process.exit(2); }

const out = [];
const check = (id, name, pass, detail) => { out.push({ id, name, pass, detail }); console.log(`${pass ? 'PASS' : 'FAIL'} ${id} ${name} — ${detail}`); };
const post = (body, type = 'application/json') => fetch(base + '/api/register', { method: 'POST', headers: { 'Content-Type': type }, body });

// D1 security headers on the UI page
{
  const r = await fetch(base + uiPath);
  const h = ['content-security-policy', 'x-content-type-options', 'frame-ancestors|x-frame-options'];
  const csp = r.headers.get('content-security-policy');
  const nosniff = r.headers.get('x-content-type-options');
  const frame = (csp && csp.includes('frame-ancestors')) || r.headers.get('x-frame-options');
  check('D1', 'Security headers on UI (CSP, nosniff, anti-framing)', Boolean(csp && nosniff && frame),
    `CSP=${csp ? 'yes' : 'no'}, nosniff=${nosniff ?? 'no'}, anti-framing=${frame ? 'yes' : 'no'}`);
}
// D2 malformed JSON must not leak stack traces / paths
{
  const r = await post('{bad');
  const t = await r.text();
  const leak = /at JSON\.parse|node_modules|\/home\//.test(t);
  check('D2', 'Malformed JSON does not leak stack trace or file paths', !leak, `status ${r.status}, leak=${leak}, body starts "${t.slice(0, 50).replace(/\s+/g, ' ')}"`);
}
// D3 oversized body is rejected
{
  const big = JSON.stringify({ eventId: 'EV-01', name: 'A'.repeat(20000), email: 'a@example.edu' });
  let detail, pass;
  try { const r = await post(big); pass = r.status === 413; detail = `20 KB body -> status ${r.status}`; }
  catch (e) { pass = true; detail = `20 KB body -> connection closed by server (${e.cause?.code ?? e.message})`; }
  check('D3', 'Oversized request body (20 KB) rejected', pass, detail);
}
// D4 script payload in every field is rejected / never reflected unescaped
{
  const p = '<script>alert(1)</script>';
  const r = await post(JSON.stringify({ eventId: p, name: p, email: p }));
  const t = await r.text();
  check('D4', 'Script payload not reflected in API response', !t.includes('<script>'), `status ${r.status}, reflected=${t.includes('<script>')}`);
}
// D5 events endpoint does not expose personal data
{
  const t = await (await fetch(base + '/api/events')).text();
  check('D5', 'GET /api/events exposes no e-mails/names', !/@|Aigerim|Daniyar/.test(t), `contains @ or names: ${/@|Aigerim|Daniyar/.test(t)}`);
}
// D6 cross-site "simple" request (text/plain, as a hostile HTML form could send) must not register anyone
{
  const r = await post(JSON.stringify({ eventId: 'EV-01', name: 'Csrf Test', email: 'csrf@example.edu' }), 'text/plain');
  const j = await r.json().catch(() => null);
  check('D6', 'text/plain cross-site form POST is not accepted', r.status !== 201, `status ${r.status} ${j?.code ?? ''}`);
}
// D7 admin / editor surface requires authentication
{
  const r = await fetch(base + '/flows');
  check('D7', 'Admin/editor API (/flows) not openly readable', r.status !== 200, `GET /flows -> ${r.status}`);
}
// D8 wrong method / unknown path returns controlled error
{
  const r = await fetch(base + '/api/register');
  check('D8', 'GET on POST-only endpoint gives controlled 404/405', [404, 405].includes(r.status), `status ${r.status}`);
}
const passed = out.filter((x) => x.pass).length;
console.log(`\n${process.argv[2]}: ${passed}/${out.length} DAST checks passed`);
import('node:fs').then((fs) => fs.writeFileSync(new URL(`../evidence/dast_${process.argv[2]}_${process.argv[3] ?? 'v1'}.json`, import.meta.url), JSON.stringify(out, null, 2)));
