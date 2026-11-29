// Node-RED settings for Assignment #06 (low-code implementation)
module.exports = {
  uiPort: process.env.PORT || 1880,
  uiHost: "127.0.0.1",
  flowFile: "flows.json",
  flowFilePretty: true,
  credentialSecret: false,
  httpNodeRoot: "/",
  functionGlobalContext: {},
  logging: { console: { level: "info", metrics: false, audit: false } },
  editorTheme: { projects: { enabled: false }, tours: false },
  telemetry: { enabled: false }
};
