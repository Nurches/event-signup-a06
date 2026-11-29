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
  'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; frame-ancestors 'none'",
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'no-referrer',
};

function send(res, status, body, type = 'application/json; charset=utf-8') {
  res.writeHead(status, { 'Content-Type': type, ...SECURITY_HEADERS });
  res.end(type.startsWith('application/json') ? JSON.stringify(body) : body);
}

function readJsonBody(req) {
  return new Promise((resolve) => {
    let size = 0;
    const chunks = [];
    req.on('data', (chunk) => {
      size += chunk.length;
      if (size > MAX_BODY_BYTES) {
        resolve({ error: [413, 'PAYLOAD_TOO_LARGE', 'Request body is too large.'] });
        req.destroy();
        return;
      }
      chunks.push(chunk);
    });
    req.on('end', () => {
      try {
        resolve({ value: JSON.parse(Buffer.concat(chunks).toString('utf8')) });
      } catch {
        resolve({ error: [400, 'INVALID_INPUT', 'Request body must be valid JSON.'] });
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
        if (body.error) {
          const [status, code, message] = body.error;
          return send(res, status, { ok: false, code, message });
        }
        const checked = validateRegistration(body.value);
        if (!checked.ok) {
          return send(res, 400, { ok: false, code: checked.code, message: checked.message });
        }
        const outcome = register(store, checked.value);
        return send(res, outcome.status, outcome.body);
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
  createServer().listen(PORT, HOST, () => {
    console.log(`Event sign-up (code-based) running at http://${HOST}:${PORT}`);
  });
}

module.exports = { createServer };
