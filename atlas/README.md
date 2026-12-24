# The ASI Stack · GitHub Pages reader

The [public book](https://corbensorenson.github.io/asi-stack-book/) includes this reader. Start with the [publication work order](../docs/free-pages-work-order.md) and [tested build](../.github/workflows/build-pages-artifact.yml). The Pages build calls `public_pages.py` through `scripts/build_tested_site_bundle.py --with-reader`. It uses the current Quarto output, static assets and local tools.

The private preview and redirect were retired on 24 December 2026. Their former deployment scripts are kept for historical experiments. The reader still understands earlier bookmarks and exported notes. Its publishing workflow needs no private host, credentials for that host or running service.

## Historical record

The [earlier release status](STATUS.md) and the following instructions describe the retired preview. Its manual verification workflow was removed.

The book repository remains the editorial source. See [the local Shaw revision](REVISION.md) for the current candidate and its verification procedure. The instructions below describe historical v4. The owner-only Site uses the verified production book from Actions run 50792995182 at `9dc787ac7689b98563782e649a5ab4a42f7c58e8`. The official index lives at the root and the new interface and its distinct index live under `/explore/`. See [progress](PROGRESS.md) and [launch decisions](LAUNCH.md). No deployment is performed by the verification workflow.

## Restore the working build

Run from the repository root. The compressed working build requires Python 3.12, about 600 MB of disposable space, and no server credentials. Choose a new output directory. The simple file server does not emulate the Sites gateway, worker, production headers or authenticated MCP.

```sh
D="$PWD/build/asi-migration"
A="$PWD/build/asi-site-parity-v1"
T="$(mktemp -d)"
python3 -B atlas/unpack.py "$D/release" "$T/site"
python3 -m http.server 49330 --bind 127.0.0.1 --directory "$T/site"
```

Open http://127.0.0.1:49330/explore/ or http://127.0.0.1:49330/. Stop the local server with Ctrl+C. Keep the two compressed object sets and the reviewed ZIP. Remove disposable expansions when finished.

## Rebuild from the promoted input

The tested environment was macOS with Python 3.12.5 and Node 22.15.0. Use a disposable virtual environment for the publication dependencies. The private handoff includes the original ZIP. If the Actions artifact remains available, an authenticated read-only alternative is `gh api repos/corbensorenson/asi-stack-book/actions/artifacts/17435467647/zip > "$T/book.zip"`. Verify the pinned ZIP digest before extraction. Supply that file in place of ci.zip. The script checks the exact Actions artifact, official manifest, revision and output digest before checking all Worker paths. It does not require a local Quarto re-render.

```sh
D="$PWD/build/asi-migration"
A="$PWD/build/asi-site-parity-v1"
T="$(mktemp -d)"
python3 -m venv "$T/env"
. "$T/env/bin/activate"
python -m pip install -r ci/publication_requirements.txt
bash atlas/rebuild.sh "$D/ci.zip" "$T/run" "$A"
S="$T/run/site"
npm ci --prefix ci/browser
export NODE_PATH="$PWD/ci/browser/node_modules"
export PLAYWRIGHT_BROWSERS_PATH="$T/browsers"
ci/browser/node_modules/.bin/playwright install chromium firefox webkit
bash atlas/browser.sh "$T/run"
node scripts/validate_live_human_view_browser.js --strict --all-chapters --all-viewports --site "$S" --report "$T/browser.json"
R="$PWD" P="$PWD/build/p01-p10" T="$S" python -ISB "$A/accept-order.py"
node tests/check_architecture.cjs "$S"
node tests/check_notice_budget.cjs "$S/appendices/research-experiment-templates.html"
python -ISB tests/test_intelligence_development_discovery.py "$S"
```

The optional third rebuild argument runs the original audit reconciliation. Keep the audit directory private. Rebuild uses Git archive of `28532e8348bbb309853c899b10ed53e7096025a9` because the historical frontend fingerprint includes the Python adapter files. The Worker wrapper and tests were finalized afterwards. The separately reproduced Worker SHA-256 is `541a3a6ac7fe78f8e4a3e2102df1ed9dc9ad3a6d596c83d9c2484edf81eecae1`. A new edition must update the approved source, aliases, frozen routes where needed, new adapter commit, checksums and release receipts together. Do not discard a mismatch to promote a new build. CI runs manually on a full checkout. Time-limited Actions artifacts can expire. The deployment step is separate and restricted.

## Exercise a rebuilt tree

In the same shell after the build, use loopback with a free port. The independent source check in negative.py needs HTTPS access to a pinned GitHub file. Use the OS CA store if the Python installation lacks a working bundle. Browser harnesses block the old Pages origin on designated journeys.

```sh
python -m http.server 49331 --bind 127.0.0.1 --directory "$S" >"$T/http.log" 2>&1 &
pid=$!
url=http://127.0.0.1:49331/
curl -fsS --retry 5 --retry-connrefused "$url" -o /dev/null
for engine in firefox webkit; do
  ENGINE="$engine" node atlas/tests/journey.cjs "$url" "$T/run/captures" "$S"
done
node atlas/tests/load.cjs "$url"
node atlas/tests/bench.cjs "$url" "$S" "$T/bench.json"
SSL_CERT_FILE=/etc/ssl/cert.pem python -B atlas/tests/negative.py "$S" "$url" "$T/run/objects"
python -ISB "$S/architecture/compare.py" --verify "$D/captures/hosted-export.json"
kill "$pid"
mkdir "$T/bridge"
cp "$A/bridge.py" "$A/questions.psv" "$T/bridge/"
B="$PWD/build/next17/site"
(cd "$T/bridge" && B="$B" T="$S" C="$S/explore" SSL_CERT_FILE=/etc/ssl/cert.pem python -B bridge.py)
python -B "$D/checks/bridge-final/offline.py" "$S"
```

The bridge needs the preserved earlier tree and the focused book tests use the existing P01–P10 work area. Run the repository validation registry, Python and Lean checks separately in clean book worktrees with the book's development dependencies. The small publication environment alone does not contain them.

## Private host

Use only an authorized private Sites service credential via a hidden prompt. No secrets belong in a build or a command line. The readback checks an invalid write against the disabled staging path. Never stage through a live public version.

```sh
python -B atlas/host_check.py "$D/release" "$T/readback.json" --full
```

The browser relay consumes an authorized token via standard input, keeps it on the designated origin, and fulfils requests with the remote bytes. It cannot certify a real interactive login. The private MCP path separately needs a connected user. The ordinary reader, Python, HTTP and file routes have no plugin dependency. See the [owner decisions](LAUNCH.md) before changing anything hosted.
