#!/usr/bin/env bash
set -euo pipefail
out=$1
port=${ATLAS_PORT:-49331}
base=http://127.0.0.1:$port/
python -m http.server "$port" --bind 127.0.0.1 --directory "$out/site" >"$out/server.log" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
curl -fsS --retry 5 --retry-connrefused "$base" -o /dev/null
kill -0 "$pid"
node atlas/tests/journey.cjs "$base" "$out/captures" "$out/site"
python -ISB "$out/site/architecture/compare.py" google/gemma-3-12b-pt google/gemma-4-12B-it --tokens 8192 --retention bounded --save "$out/captures/bounded.json" >/dev/null
node atlas/tests/reader.cjs "$base" "$out/captures" "$out/site"
node atlas/tests/routes.cjs "$base" "$out/site"
node atlas/tests/collections.cjs "$base" "$out/site"
