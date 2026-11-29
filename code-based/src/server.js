'use strict';
// Layer 3: HTTP adapter + static UI. No external dependencies (Node.js built-ins only).

const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const { createStore } = require('./data');
const { validateRegistration } = require('./validation');
const { register, publicEvents } = require('./registration');

const PORT = Number(process.env.PORT) || 3000;
const HOST = process.env.HOST || '127.0.0.1';
const MAX_BODY_BYTES = 10 * 1024;
const PUBLIC_DIR = path.join(__dirname, '..', 'public');
const STATIC = {
  '/': ['index.html', 'text/html; charset=utf-8'],
  '/app.js': ['app.js', 'text/javascript; charset=utf-8'],
  '/style.css': ['style.css', 'text/css; charset=utf-8'],
};

const SECURITY_HEADERS = {
  'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'",
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'no-referrer',
};

function send(res, status, body, type = 'application/json; charset=utf-8', extraHeaders = {}) {
  if (res.headersSent) return res.destroy(); // R8 guard: never write headers twice
  const isJson = type.startsWith('application/json');
  res.writeHead(status, { 'Content-Type': type, ...SECURITY_HEADERS, ...(isJson ? { 'Cache-Control': 'no-store' } : {}), ...extraHeaders });
  res.end(isJson ? JSON.stringify(body) : body);
}

// Fix R1: oversize -> real 413 (stop reading, answer, then close); aborted/errored body -> settles instead of hanging.
// Fix R2: only application/json is accepted (blocks cross-site "simple" text/plain form posts).
function readJsonBody(req) {
  const type = (req.headers['content-type'] || '').split(';')[0].trim().toLowerCase();
  if (type !== 'application/json') {
    return Promise.resolve({ error: [415, 'UNSUPPORTED_MEDIA_TYPE', 'Content-Type must be application/json.'] });
  }
  if (Number(req.headers['content-length']) > MAX_BODY_BYTES) {
    return Promise.resolve({ error: [413, 'PAYLOAD_TOO_LARGE', 'Request body is too large.'], close: true });
  }
  return new Promise((resolve) => {
    let size = 0;
    let settled = false;
    const chunks = [];
    const finish = (value) => {
      if (settled) return;
      settled = true;
      resolve(value);
    };
    req.on('data', (chunk) => {
      if (settled) return;
      size += chunk.length;
      if (size > MAX_BODY_BYTES) {
        req.pause();
        finish({ error: [413, 'PAYLOAD_TOO_LARGE', 'Request body is too large.'], close: true });
        return;
      }
      chunks.push(chunk);
    });
    req.on('aborted', () => finish({ aborted: true }));
    req.on('error', () => finish({ aborted: true }));
    req.on('end', () => {
      try {
        finish({ value: JSON.parse(Buffer.concat(chunks).toString('utf8')) });
      } catch {
        finish({ error: [400, 'INVALID_INPUT', 'Request body must be valid JSON.'] });
      }
    });
  });
}

function createServer(store = createStore()) {
  return http.createServer(async (req, res) => {
    try {
      const url = new URL(req.url, 'http://localhost');

      if (req.method === 'GET' && url.pathname === '/api/events') {
        return send(res, 200, { ok: true, events: publicEvents(store) });
      }

      if (req.method === 'POST' && url.pathname === '/api/register') {
        const body = await readJsonBody(req);
        if (body.aborted) return res.destroy();
        if (body.error) {
          const [status, code, message] = body.error;
          send(res, status, { ok: false, code, message }, undefined, body.close ? { Connection: 'close' } : {});
          if (body.close) res.on('finish', () => req.destroy());
          return;
        }
        const checked = validateRegistration(body.value);
        if (!checked.ok) {
          return send(res, 400, { ok: false, code: checked.code, message: checked.message });
        }
        const outcome = register(store, checked.value);
        return send(res, outcome.status, outcome.body);
      }

      // Fix R7: known API path with the wrong method -> 405 + Allow header
      const allowed = { '/api/events': 'GET', '/api/register': 'POST' }[url.pathname];
      if (allowed) {
        return send(res, 405, { ok: false, code: 'METHOD_NOT_ALLOWED', message: `Use ${allowed}.` }, undefined, { Allow: allowed });
      }

      if (req.method === 'GET' && STATIC[url.pathname]) {
        const [file, type] = STATIC[url.pathname];
        return send(res, 200, fs.readFileSync(path.join(PUBLIC_DIR, file)), type);
      }

      return send(res, 404, { ok: false, code: 'NOT_FOUND', message: 'Not found.' });
    } catch (err) {
      console.error('Unexpected error:', err.message);
      return send(res, 500, { ok: false, code: 'INTERNAL_ERROR', message: 'Something went wrong. Please try again.' });
    }
  });
}

if (require.main === module) {
  const server = createServer();
  server.requestTimeout = 10_000; // R8: slow clients cannot hold sockets for minutes
  server.headersTimeout = 10_000;
  server.listen(PORT, HOST, () => {
    console.log(`Event sign-up (code-based) running at http://${HOST}:${PORT}`);
  });
}

module.exports = { createServer };
