'use strict';
// Fictional sample data only. No real people, no real e-mail domains (example.edu is reserved).

function sampleEvents() {
  return [
    {
      id: 'EV-01',
      title: 'Intro to Git Workshop',
      capacity: 3,
      status: 'open',
      registrations: [{ id: 'EV-01-001', name: 'Aigerim Nurlan', email: 'aigerim@example.edu' }],
    },
    {
      id: 'EV-02',
      title: 'Campus Hackathon Briefing',
      capacity: 2,
      status: 'open',
      registrations: [
        { id: 'EV-02-001', name: 'Daniyar Serik', email: 'daniyar@example.edu' },
        { id: 'EV-02-002', name: 'Madina Abay', email: 'madina@example.edu' },
      ],
    },
    {
      id: 'EV-03',
      title: 'Robotics Club Demo',
      capacity: 10,
      status: 'closed',
      registrations: [],
    },
  ];
}

// In-memory store. State is reset on every server start (documented limitation).
function createStore(events = sampleEvents()) {
  const byId = new Map(events.map((e) => [e.id, e]));
  return {
    getEvent: (id) => byId.get(id),
    listEvents: () => [...byId.values()],
  };
}

module.exports = { sampleEvents, createStore };
