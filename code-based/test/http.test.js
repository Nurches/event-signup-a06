'use strict';
// HTTP-layer tests added after agentic review findings R1, R2, R7, R10.
const test = require('node:test');
const assert = require('node:assert/strict');
const net = require('node:net');
const { createServer } = require('../src/server');

let server, base;
test.before(async () => {
  server = createServer();
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  base = `http://127.0.0.1:${server.address().port}`;
});
test.after(() => server.close());

const post = (body, type = 'application/json') =>
  fetch(base + '/api/register', { method: 'POST', headers: { 'Content-Type': type }, body });

test('R1: oversized body gets a real 413 JSON answer (not a reset connection)', async () => {
  const res = await post(JSON.stringify({ eventId: 'EV-01', name: 'A'.repeat(20000), email: 'a@example.edu' }));
  assert.equal(res.status, 413);
  assert.equal((await res.json()).code, 'PAYLOAD_TOO_LARGE');
});

test('R1: client that aborts mid-body does not break the server', async () => {
  await new Promise((resolve) => {
    const s = net.connect(server.address().port, '127.0.0.1', () => {
      s.write('POST /api/register HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nContent-Length: 5000\r\n\r\n{"a":1');
      setTimeout(() => { s.destroy(); resolve(); }, 50);
    });
  });
  const res = await fetch(base + '/api/events');
  assert.equal(res.status, 200);
});

test('R2: text/plain body (cross-site simple request) is rejected with 415 and changes nothing', async () => {
  const res = await post(JSON.stringify({ eventId: 'EV-01', name: 'Csrf Test', email: 'csrf@example.edu' }), 'text/plain');
  assert.equal(res.status, 415);
  const ev = (await (await fetch(base + '/api/events')).json()).events.find((e) => e.id === 'EV-01');
  assert.equal(ev.seatsLeft, 2);
});

test('R7: API responses are not cacheable; wrong method gives 405', async () => {
  const res = await fetch(base + '/api/events');
  assert.equal(res.headers.get('cache-control'), 'no-store');
  const wrong = await fetch(base + '/api/register');
  assert.equal(wrong.status, 405);
  assert.equal(wrong.headers.get('allow'), 'POST');
});

test('R10: end-to-end status mapping 201 / 409 / 404 / 400 and security headers on UI', async () => {
  assert.equal((await post(JSON.stringify({ eventId: 'EV-01', name: 'Nurlan Bek', email: 'nurlan@example.edu' }))).status, 201);
  assert.equal((await post(JSON.stringify({ eventId: 'EV-01', name: 'Nurlan Bek', email: 'NURLAN@example.edu' }))).status, 409);
  assert.equal((await post(JSON.stringify({ eventId: 'EV-99', name: 'Nurlan Bek', email: 'n@example.edu' }))).status, 404);
  assert.equal((await post('{bad')).status, 400);
  const ui = await fetch(base + '/');
  assert.match(ui.headers.get('content-security-policy'), /frame-ancestors 'none'/);
});
