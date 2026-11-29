'use strict';
// Layer 2: core business logic. Rule order: exists -> open -> duplicate -> capacity.
// The function is synchronous, so check-and-write cannot interleave with another request.

const result = (status, ok, code, message, extra = {}) => ({ status, body: { ok, code, message, ...extra } });

function seatsLeft(event) {
  return event.capacity - event.registrations.length;
}

function register(store, input) {
  const event = store.getEvent(input.eventId);
  if (!event) {
    return result(404, false, 'EVENT_NOT_FOUND', `Event ${input.eventId} does not exist.`);
  }
  if (event.status !== 'open') {
    return result(409, false, 'EVENT_CLOSED', 'Registration for this event is closed.');
  }
  if (event.registrations.some((r) => r.email === input.email)) {
    return result(409, false, 'ALREADY_REGISTERED', 'This e-mail is already registered for this event.', {
      seatsLeft: seatsLeft(event),
    });
  }
  if (seatsLeft(event) <= 0) {
    return result(409, false, 'EVENT_FULL', 'Sorry, this event is full.', { seatsLeft: 0 });
  }

  const registrationId = `${event.id}-${String(event.registrations.length + 1).padStart(3, '0')}`;
  event.registrations.push({ id: registrationId, name: input.name, email: input.email });
  return result(201, true, 'REGISTERED', `Registered for ${event.title}.`, {
    registrationId,
    seatsLeft: seatsLeft(event),
  });
}

// Public view: never exposes registrant names or e-mails.
function publicEvents(store) {
  return store.listEvents().map((e) => ({
    id: e.id,
    title: e.title,
    capacity: e.capacity,
    status: e.status,
    seatsLeft: seatsLeft(e),
  }));
}

module.exports = { register, publicEvents, seatsLeft };
