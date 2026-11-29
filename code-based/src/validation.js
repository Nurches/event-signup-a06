'use strict';
// Layer 1: input validation. Pure functions, no state, no I/O.

// Letters = Latin (incl. accented) + Cyrillic (incl. Kazakh). Same class as the low-code flow (JSONata has no \p{L}).
// Fix R4: × (U+00D7), ÷ (U+00F7) and Cyrillic signs/combining marks U+0482-U+0489 are excluded.
const LETTER = 'A-Za-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u024F\u0400-\u0481\u048A-\u04FF';
// Starts with a letter; may end only with a letter or a dot (e.g. "Jr.").
const NAME_RE = new RegExp(`^[${LETTER}](?:[${LETTER} '.-]*[${LETTER}.])?$`);
// Fix R5: domain = labels of letters/digits/hyphens separated by single dots.
const EMAIL_RE = /^[^\s@]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$/;
const EVENT_ID_RE = /^EV-\d{2}$/;

const fail = (code, message) => ({ ok: false, code, message });

function validateRegistration(raw) {
  if (raw === null || typeof raw !== 'object' || Array.isArray(raw)) {
    return fail('INVALID_INPUT', 'Request must be a JSON object with eventId, name and email.');
  }
  const { eventId, name, email } = raw;
  if (typeof eventId !== 'string' || typeof name !== 'string' || typeof email !== 'string') {
    return fail('INVALID_INPUT', 'Fields eventId, name and email are required and must be text.');
  }

  const cleanEventId = eventId.trim().toUpperCase();
  const cleanName = name.trim().replace(/\s+/g, ' ');
  const cleanEmail = email.trim().toLowerCase();

  if (!EVENT_ID_RE.test(cleanEventId)) {
    return fail('INVALID_INPUT', 'Event ID must look like EV-01.');
  }
  if (cleanName.length < 2 || cleanName.length > 50 || !NAME_RE.test(cleanName)) {
    return fail('INVALID_NAME', 'Name must be 2-50 characters and contain only letters, spaces, hyphens, apostrophes or dots.');
  }
  if (cleanEmail.length > 100 || !EMAIL_RE.test(cleanEmail)) {
    return fail('INVALID_EMAIL', 'Please enter a valid e-mail address, for example name@example.edu.');
  }
  return { ok: true, value: { eventId: cleanEventId, name: cleanName, email: cleanEmail } };
}

module.exports = { validateRegistration };
