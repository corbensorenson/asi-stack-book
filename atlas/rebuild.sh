#!/usr/bin/env bash
# Run from the repository root. Never contacts Sites or modifies existing builds.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
zip=$1
out=$2
book=9dc787ac7689b98563782e649a5ab4a42f7c58e8
adapter=28532e8348bbb309853c899b10ed53e7096025a9
zipsha=dfb4cc7a7dfa7701f6ac2bd194a77699e0c39419d5d247888c0f22980858cc80
release=e407d5036ded4f5d34236ef275ec284046a6dcb76ca6c0a379f2a014a9ecd099
printf '%s  %s\n' "$zipsha" "$zip" | shasum -a 256 -c -
mkdir "$out"
out=$(cd "$out" && pwd -P)
mkdir -p "$out/adapter" "$out/stage/.openai" "$out/captures"
printf '{}\n' > "$out/stage/.openai/hosting.json"
python -m zipfile -e "$zip" "$out/input"
python scripts/validate_tested_site_bundle.py --bundle "$out/input" --expected-commit "$book"
git archive "$adapter" atlas assets/architecture/explorer.js | tar -xf - -C "$out/adapter"
python "$out/adapter/atlas/assemble.py" "$out/input" "$out/site"
printf '%s  %s\n' "$release" "$out/site/explore/manifest.json" | shasum -a 256 -c -
if [[ -n "${3:-}" ]]; then
    python atlas/check.py "$out/site" "$out/input/site" "$3" "$out/audit"
fi
python atlas/tests/preflight.py "$out/site"
# The current Worker and its checks evolve independently of this immutable v4 contract.
mkdir "$out/serving"
git archive 7d5de135b atlas | tar -xf - -C "$out/serving"
python "$out/serving/atlas/edge.py" "$out/objects" "$out/stage" --assemble "$out/site"
node "$out/serving/atlas/tests/worker.mjs" "$out/stage/dist/server/index.js" "$out/objects"
