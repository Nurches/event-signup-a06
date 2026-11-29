// Workaround for Node-RED platform restrictions found in testing (Assignment #06).
// Runs BEFORE Node-RED's own body parser for HTTP-in nodes (httpNodeMiddleware).
//  - LC-2: malformed JSON produced an HTML page with a stack trace -> now a JSON 400 without internals
//  - LC-3: default body limit is 5 MB -> now 10 KB with a JSON 413
//  - R2-equivalent: only application/json accepted on POST /api/register (415)
//  - basic security headers for API and dashboard responses
// body-parser skips parsing when req._body is already true, so the flow receives req.body as usual.
const MAX = 10 * 1024;
function json(res, status, code, message) {
  res.status(status).set('Cache-Control', 'no-store').json({ ok: false, code, message });
}
module.exports = function httpGuard(req, res, next) {
  res.set('X-Content-Type-Options', 'nosniff');
  res.set('X-Frame-Options', 'DENY');
  res.set('Referrer-Policy', 'no-referrer');
  if (!(req.method === 'POST' && req.path === '/api/register')) return next();
  const type = (req.headers['content-type'] || '').split(';')[0].trim().toLowerCase();
  if (type !== 'application/json') return json(res, 415, 'UNSUPPORTED_MEDIA_TYPE', 'Content-Type must be application/json.');
  if (Number(req.headers['content-length']) > MAX) {
    res.set('Connection', 'close');
    return json(res, 413, 'PAYLOAD_TOO_LARGE', 'Request body is too large.');
  }
  let size = 0; let done = false; const chunks = [];
  req.on('data', (c) => {
    if (done) return;
    size += c.length;
    if (size > MAX) { done = true; req.pause(); res.set('Connection', 'close'); return json(res, 413, 'PAYLOAD_TOO_LARGE', 'Request body is too large.'); }
    chunks.push(c);
  });
  req.on('error', () => { done = true; });
  req.on('end', () => {
    if (done) return;
    done = true;
    try { req.body = JSON.parse(Buffer.concat(chunks).toString('utf8')); }
    catch { return json(res, 400, 'INVALID_INPUT', 'Request body must be valid JSON.'); }
    req._body = true;
    next();
  });
};
