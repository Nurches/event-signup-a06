'use strict';
// Layer 1: input validation. Pure functions, no state, no I/O.

const NAME_RE = /^\p{L}[\p{L}\p{M} '.-]*$/u; // letters first, then letters, spaces, apostrophe, dot, hyphen
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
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
