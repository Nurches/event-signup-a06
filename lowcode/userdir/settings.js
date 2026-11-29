// Node-RED settings for Assignment #06 (low-code implementation) — hardened version
const httpGuard = require('./http-guard');
const adminHash = process.env.NR_ADMIN_HASH; // bcrypt hash supplied at run time, never committed
module.exports = {
  uiPort: process.env.PORT || 1880,
  uiHost: "127.0.0.1",                 // not reachable from other machines
  flowFile: "flows.json",
  flowFilePretty: true,
  credentialSecret: false,             // the flow stores no credentials
  httpNodeRoot: "/",
  httpNodeMiddleware: httpGuard,
  // LC-4: editor/admin API was open without login. Now: login required, or editor disabled when no hash is given.
  httpAdminRoot: adminHash ? "/" : false,
  adminAuth: adminHash ? { type: "credentials", users: [{ username: "admin", password: adminHash, permissions: "*" }] } : undefined,
  functionGlobalContext: {},
  logging: { console: { level: "info", metrics: false, audit: false } },
  editorTheme: { projects: { enabled: false }, tours: false },
  telemetry: { enabled: false }
};
