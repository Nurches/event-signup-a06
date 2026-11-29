// Repeats test T15 (5 simultaneous sign-ups, 2 seats left) N times on a fresh low-code server each time.
import { spawn, execSync } from 'node:child_process';
import { setTimeout as sleep } from 'node:timers/promises';
const N = Number(process.argv[2] || 10); const base = 'http://127.0.0.1:1880';
let over = 0, dupIds = 0, ok = 0;
for (let t = 0; t < N; t++) {
  try { execSync('pkill -f node-red'); } catch {}
  await sleep(400);
  spawn('/home/claude/nodered/node_modules/.bin/node-red', ['-u', '.', '-s', 'settings.js'], { cwd: new URL('../lowcode/userdir', import.meta.url).pathname, stdio: 'ignore', detached: true });
  for (let i = 0; i < 80; i++) { try { const j = await (await fetch(base + '/api/events')).json(); if (j.events?.length) break; } catch {} await sleep(150); }
  const rs = await Promise.all([1, 2, 3, 4, 5].map((i) => fetch(base + '/api/register', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ eventId: 'EV-01', name: 'Student', email: `s${i}@example.edu` }) }).then((r) => r.json())));
  const ids = rs.filter((r) => r.ok).map((r) => r.registrationId);
  const seats = (await (await fetch(base + '/api/events')).json()).events[0].seatsLeft;
  if (seats < 0 || ids.length > 2) over++; if (new Set(ids).size !== ids.length) dupIds++; if (seats === 0 && ids.length === 2 && new Set(ids).size === 2) ok++;
}
try { execSync('pkill -f node-red'); } catch {}
console.log(`${process.argv[3]}: ${N} trials -> correct ${ok}, overbooked ${over}, duplicate IDs ${dupIds}`);
