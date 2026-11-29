#!/bin/sh
cd "$(dirname "$0")/.."
node tests/shared-suite.mjs code v2 > evidence/shared_code_v2.txt 2>&1
node tests/shared-suite.mjs lowcode v2 > evidence/shared_lowcode_v2.txt 2>&1
