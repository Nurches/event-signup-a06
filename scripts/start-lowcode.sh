#!/bin/sh
cd "$(dirname "$0")/../lowcode/userdir" && exec /home/claude/nodered/node_modules/.bin/node-red -u . -s settings.js
