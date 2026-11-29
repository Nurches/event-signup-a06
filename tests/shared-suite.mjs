// Common black-box test suite for BOTH implementations (Assignment #06, Task #04).
// Each case starts from a FRESH server (sample data only), runs its "given" steps, then the step under test.
// Usage: node tests/shared-suite.mjs code|lowcode
import { spawn, execSync } from 'node:child_process';
import { setTimeout as sleep } from 'node:timers/promises';
import { writeFileSync } from 'node:fs';

const ROOT = new URL('..', import.meta.url).pathname;
const TARGETS = {
  code: { base: 'http://127.0.0.1:3000', cmd: ['node', ['src/server.js'], ROOT + 'code-based'], kill: 'node src/server.js' },
  lowcode: {
    base: 'http://127.0.0.1:1880',
    cmd: ['/home/claude/nodered/node_modules/.bin/node-red', ['-u', '.', '-s', 'settings.js'], ROOT + 'lowcode/userdir'],
    kill: 'node-red',
  },
};
const target = process.argv[2];
const T = TARGETS[target];
if (!T) { console.error('usage: code|lowcode'); process.exit(2); }

const reg = (eventId, name, email) => ({ eventId, name, email });
const CASES = [
  { id: 'T01', area: 'Normal', title: 'Register new student for open event EV-01',
    step: reg('EV-01', 'Nurlan Bek', 'nurlan@example.edu'),
    expect: { status: 201, code: 'REGISTERED', registrationId: 'EV-01-002', seatsLeft: 1 }, seats: { 'EV-01': 1 } },
  { id: 'T02', area: 'Boundary', title: 'Take the LAST seat of EV-01 (capacity 3)',
    given: [reg('EV-01', 'Nurlan Bek', 'nurlan@example.edu')],
    step: reg('EV-01', 'Aliya Kasym', 'aliya@example.edu'),
    expect: { status: 201, code: 'REGISTERED', registrationId: 'EV-01-003', seatsLeft: 0 }, seats: { 'EV-01': 0 } },
  { id: 'T03', area: 'Boundary', title: 'Register for full event EV-02',
    step: reg('EV-02', 'New Person', 'new@example.edu'),
    expect: { status: 409, code: 'EVENT_FULL' }, seats: { 'EV-02': 0 } },
  { id: 'T04', area: 'Repeated op.', title: 'Same e-mail again, different case + spaces',
    step: reg('EV-01', 'Aigerim Nurlan', '  AIGERIM@Example.edu '),
    expect: { status: 409, code: 'ALREADY_REGISTERED', seatsLeft: 2 }, seats: { 'EV-01': 2 } },
  { id: 'T05', area: 'Repeated op.', title: 'Double submit: same request sent twice',
    given: [reg('EV-01', 'Nurlan Bek', 'nurlan@example.edu')],
    step: reg('EV-01', 'Nurlan Bek', 'nurlan@example.edu'),
    expect: { status: 409, code: 'ALREADY_REGISTERED', seatsLeft: 1 }, seats: { 'EV-01': 1 } },
  { id: 'T06', area: 'Rule order', title: 'Existing registrant of FULL event tries again',
    step: reg('EV-02', 'Daniyar Serik', 'daniyar@example.edu'),
    expect: { status: 409, code: 'ALREADY_REGISTERED' }, seats: { 'EV-02': 0 } },
  { id: 'T07', area: 'Boundary', title: 'Name of exactly 50 characters (max)',
    step: reg('EV-01', 'A'.repeat(50), 'long@example.edu'),
    expect: { status: 201, code: 'REGISTERED' }, seats: { 'EV-01': 1 } },
  { id: 'T08', area: 'Invalid input', title: 'Name of 51 characters (max + 1)',
    step: reg('EV-01', 'A'.repeat(51), 'long@example.edu'),
    expect: { status: 400, code: 'INVALID_NAME' }, seats: { 'EV-01': 2 } },
  { id: 'T09', area: 'Invalid input', title: 'Malformed e-mail "nurlan@"',
    step: reg('EV-01', 'Nurlan Bek', 'nurlan@'),
    expect: { status: 400, code: 'INVALID_EMAIL' }, seats: { 'EV-01': 2 } },
  { id: 'T10', area: 'Invalid input', title: 'Missing eventId field',
    step: { name: 'Nurlan Bek', email: 'nurlan@example.edu' },
    expect: { status: 400, code: 'INVALID_INPUT' }, seats: { 'EV-01': 2 } },
  { id: 'T11', area: 'Error feedback', title: 'Unknown event EV-99',
    step: reg('EV-99', 'Nurlan Bek', 'nurlan@example.edu'),
    expect: { status: 404, code: 'EVENT_NOT_FOUND' } },
  { id: 'T12', area: 'Error feedback', title: 'Closed event EV-03',
    step: reg('EV-03', 'Nurlan Bek', 'nurlan@example.edu'),
    expect: { status: 409, code: 'EVENT_CLOSED' }, seats: { 'EV-03': 10 } },
  { id: 'T13', area: 'Error feedback', title: 'Malformed JSON body "{bad"',
    raw: '{bad', expect: { status: 400, code: 'INVALID_INPUT', json: true } },
  { id: 'T14', area: 'Security input', title: 'HTML/script in name <img src=x onerror=alert(1)>',
    step: reg('EV-01', '<img src=x onerror=alert(1)>', 'x@example.edu'),
    expect: { status: 400, code: 'INVALID_NAME' }, seats: { 'EV-01': 2 } },
  { id: 'T15', area: 'Repeated op.', title: '5 different students register for EV-01 at the same moment (2 seats left)',
    concurrent: [1, 2, 3, 4, 5].map((i) => reg('EV-01', 'Student', `s${i}@example.edu`)),
    expect: { created: 2, full: 3 }, seats: { 'EV-01': 0 }, regCount: 3 },
];

let proc;
async function freshServer() {
  try { execSync(`pkill -f "${T.kill}"`); } catch {}
  await sleep(400);
  const [bin, args, cwd] = T.cmd;
  proc = spawn(bin, args, { cwd, stdio: 'ignore', detached: true });
  for (let i = 0; i < 80; i++) {
    try { const r = await fetch(T.base + '/api/events'); if (r.ok) { const j = await r.json(); if (j.events?.length) return; } } catch {}
    await sleep(150);
  }
  throw new Error('server did not start');
}
async function post(body, raw) {
  const res = await fetch(T.base + '/api/register', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: raw ?? JSON.stringify(body),
  });
  const text = await res.text();
  let json = null; try { json = JSON.parse(text); } catch {}
  return { status: res.status, json, text };
}
async function seats() {
  const j = await (await fetch(T.base + '/api/events')).json();
  return Object.fromEntries(j.events.map((e) => [e.id, e.seatsLeft]));
}

const results = [];
for (const c of CASES) {
  await freshServer();
  for (const g of c.given ?? []) await post(g);
  const problems = [];
  let observed;
  if (c.concurrent) {
    const rs = await Promise.all(c.concurrent.map((b) => post(b)));
    const created = rs.filter((r) => r.status === 201).length;
    const full = rs.filter((r) => r.json?.code === 'EVENT_FULL').length;
    const ids = rs.filter((r) => r.status === 201).map((r) => r.json.registrationId);
    observed = `${created}x201, ${full}x EVENT_FULL; ids ${ids.join(',')}`;
    if (created !== c.expect.created) problems.push(`created ${created} != ${c.expect.created}`);
    if (full !== c.expect.full) problems.push(`full ${full} != ${c.expect.full}`);
    if (new Set(ids).size !== ids.length) problems.push('duplicate registration IDs');
  } else {
    const r = await post(c.step, c.raw);
    observed = r.json ? `${r.status} ${r.json.code}` + (r.json.registrationId ? ` ${r.json.registrationId}` : '') +
      (r.json.seatsLeft !== undefined ? ` seatsLeft=${r.json.seatsLeft}` : '') : `${r.status} non-JSON body (${r.text.slice(0, 40).replace(/\s+/g, ' ')}...)`;
    for (const k of ['status']) if (r.status !== c.expect.status) problems.push(`status ${r.status}`);
    if (!r.json) problems.push('response is not JSON');
    else for (const k of ['code', 'registrationId', 'seatsLeft']) if (c.expect[k] !== undefined && r.json[k] !== c.expect[k]) problems.push(`${k}=${r.json[k]}`);
  }
  if (c.seats) {
    const s = await seats();
    for (const [ev, n] of Object.entries(c.seats)) if (s[ev] !== n) problems.push(`state ${ev} seatsLeft=${s[ev]} (expected ${n})`);
    observed += ` | state ${Object.keys(c.seats).map((e) => `${e}:${s[e]}`).join(' ')}`;
  }
  const expected = c.expect.created !== undefined ? `${c.expect.created}x201 + ${c.expect.full}x EVENT_FULL, unique IDs`
    : `${c.expect.status} ${c.expect.code}` + (c.expect.registrationId ? ` ${c.expect.registrationId}` : '') + (c.expect.seatsLeft !== undefined ? ` seatsLeft=${c.expect.seatsLeft}` : '');
  const row = { id: c.id, area: c.area, title: c.title, expected: expected + (c.seats ? ` | state ${Object.entries(c.seats).map(([e, n]) => `${e}:${n}`).join(' ')}` : ''),
    observed, pass: problems.length === 0, problems };
  results.push(row);
  console.log(`${row.pass ? 'PASS' : 'FAIL'} ${c.id} ${c.title} -> ${observed}${problems.length ? '  !! ' + problems.join('; ') : ''}`);
}
try { execSync(`pkill -f "${T.kill}"`); } catch {}
const passed = results.filter((r) => r.pass).length;
console.log(`\n${target}: ${passed}/${results.length} passed`);
const tag = process.argv[3] ?? 'v1';
writeFileSync(`${ROOT}evidence/shared_${target}_${tag}.json`, JSON.stringify({ target, tag, date: new Date().toISOString(), passed, total: results.length, results }, null, 2));
