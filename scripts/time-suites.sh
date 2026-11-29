#!/bin/sh
cd "$(dirname "$0")/.."
s=$(date +%s.%N); node tests/shared-suite.mjs code v2 > /dev/null 2>&1; e=$(date +%s.%N); echo "code suite: $(echo "$e - $s" | bc) s"
s=$(date +%s.%N); node tests/shared-suite.mjs lowcode v2 > /dev/null 2>&1; e=$(date +%s.%N); echo "lowcode suite: $(echo "$e - $s" | bc) s"
s=$(date +%s.%N); (cd code-based && npm test > /dev/null 2>&1); e=$(date +%s.%N); echo "code unit+http tests: $(echo "$e - $s" | bc) s"
