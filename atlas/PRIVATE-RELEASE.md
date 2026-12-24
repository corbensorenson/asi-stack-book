# Private release and migration checks

> **Current decision.** [GitHub Pages is the permanent public home](../docs/free-pages-work-order.md). The private reader and its redirect were deleted on 24 December 2026. The records below describe the retired deployment. Do not use them to publish the book.

The source of the book remains in Git. Never upload an operator directory, browser profile, backup, access credential, unreviewed original or search panel to the Site. Use the native owner-private deployment operation on the retained project. Stop if its identity, audience, served manifest or source commit has changed.

## Build a reproducible candidate

Use the successful main artifact, verify its ZIP against the artifact digest and validate the extracted bundle with the expected commit. Review the changes against the edition ledger in `change.json`. Each prior directory below must contain its original verified manifest. Supply a fresh destination and a clean, committed adapter.

```sh
python3 -B atlas/candidate.py build --bundle "$BUNDLE" --history "$V4" --baseline "$V6" \
  --preview "$INTEGRATED" --v9 "$V9" --v11 "$V11" --v13 "$V13" --v15 "$V15" --v17 "$V17" --v19 "$V19" --v21 "$V21" --v23 "$V23" --v25 "$V25" --v27 "$V27" --v29 "$V29" --v31 "$V31" --book "$BOOK" --adapter "$ADAPTER" \
  --pin "$BUNDLE_MANIFEST_SHA256" --out "$READING" --reading
```

Omitting `--reading` preserves the full private research interface. The reading profile offers literal matches across collections, full text within a volume and direct directory matches for agents. Do not present open-ended suggestions, unanswered questions or ambiguous terms as qualified discovery. Retain the [frozen thresholds](tests/SEARCH_PROTOCOL.md) and all unsuccessful trials. The profile changes which features are exposed. It cannot satisfy a discovery requirement. Confirm applicable scope before opening.

Repeat from fresh outputs. Compare descriptor, file hashes, directory, code, frontend and objects. Check that a change to a frontend on the same book revision cannot invalidate existing bookmarks without an explicit verified migration. Restore the private v11, v13, v15, v17, v19, v21, v23, v25, v27, v29 and v31 archives using their separate descriptor digests. Require complete agreement of their citation fields except frontend identity before sharing a passage archive. On the same book the builder compares all v11 passages before allowing the earlier frontend. On a different book it keeps the original records and passages in the historical archive. Repeat mixed-backup tests with the v9, v11, v13, v15, v17, v19, v21, v23, v25, v27, v29 and v31 directories. Each new origin needs a reader-initiated export and verified import. Never transfer browser state implicitly.

## Build without a Pages server

Keep the tested artifact job separate from publication. The [build workflow](../.github/workflows/build-pages-artifact.yml) validates the book and creates the commit-bound bundle. The Site build consumes that bundle and the verified archives without fetching a live Pages URL. The [publication workflow](../.github/workflows/publish.yml) still runs independently. Leave both unchanged during private testing. Before retiring Pages, test that disabling its publisher preserves validation, artifact creation and recovery on the approved branch.

For the Site reader use `agent-index.json` → `delivery`. Check the client digest, then use the selected book root for transport. Retain `book_url` and the original packet URLs as citation identities until the separately reviewed metadata rebuild. Use `delivery_links` to follow them on this copy. The unchanged reader skill and benchmark scripts remain reproducible historical downloads. The Site reader adds local case files verified by the recorded SHA-256. It never requires a bearer token in a command.

## Test without external traffic

Serve only the candidate's site directory on loopback. Set the browser executable and Playwright module path for the test environment. Create a new private evidence directory and keep it outside the web root.

```sh
python3 -B atlas/candidate.py verify "$READING" --digest "$DESCRIPTOR_SHA256"
node atlas/tests/paper_figures.cjs "$BASE" "$EVIDENCE/figures.json"
python3 -ISB atlas/tests/collection.py "$READING/site"
for browser in chromium firefox webkit; do
  node atlas/tests/destinations.cjs "$BASE" "$EVIDENCE" "$browser" || exit 1
done
node atlas/tests/reading_scope.cjs "$BASE" "$READING/site"
node atlas/tests/backup.cjs "$BASE" "$RECOVERY" "$EVIDENCE" "$V9" "$V11" "$V13" "$V15" "$V17" "$V19" "$V21" "$V23" "$V25" "$V27" "$V29" "$V31"
node atlas/tests/edition_switch.cjs "$PREVIOUS" "$READING"
python3 -ISB atlas/tests/course_parity.py "$BUNDLE/site" "$READING/site"
node atlas/tests/reading_keyboard.cjs "$BASE"
for theme in light dark; do
  for width in 390 1440; do
    READING_WIDTH="$width" READING_THEME="$theme" node atlas/tests/inclusive.cjs "$BASE" "$EVIDENCE/$theme-$width.json" || exit 1
    READING_WIDTH="$width" READING_THEME="$theme" node atlas/tests/inclusive.cjs "$BASE" "$EVIDENCE/new-$theme-$width.json" explore/read/ explore/learn/ explore/reference/ explore/systems/ explore/research/ explore/build/ explore/notes/ || exit 1
  done
done
node atlas/tests/reading_stress.cjs "$BASE" "$READING/site" "$EVIDENCE/enlargement.json"
node atlas/tests/evidence.cjs "$READING/site"
python3 -ISB atlas/tests/kit_routes.py "$READING/site"
python3 -ISB atlas/tests/component_notices.py "$READING/site"
python3 -ISB atlas/tests/release_inventory.py "$READING/site" "$RIGHTS_LEDGER" "$EVIDENCE/rights"
node atlas/tests/search_privacy.cjs "$BASE" chromium
node atlas/tests/traffic.mjs "$READING"
node atlas/tests/worker_parity.mjs "$READING" "$EVIDENCE"
python3 -B atlas/tests/cutover.py "$BUNDLE" "$READING" "$EVIDENCE/migration"
node atlas/tests/bridge.cjs "$EVIDENCE/migration/samples" "$READING/site"
```

Use the exact adapter revision in [the release record](STATUS.md) for a rebuild. Later edits to the Python checks can change the generated frontend identity. Run the current verification scripts separately. For the edition switch test, PREVIOUS and READING each contain the relevant objects directory with its edition.json. Use version 25 as PREVIOUS when checking the next candidate. Use the version 23 packs as PREVIOUS when checking version 25. For a historical version 23 replay use version 21. Expect a readable chapter and unavailable citation actions for each mixed case. Recheck a coherent load. The course check compares native equations, guide access, search entries and internal destinations against a validated Pages bundle. The Site adds scrolling spans around native MathML, so run the original Quarto projection checks on Pages.

Supply the reviewed Git path ledger as `RIGHTS_LEDGER`. The exclusions table joins delivery bytes against all three recorded revisions of previously excluded sources. Look for matches in aliases, remapped paths and compressed archives. A hit requires review. Absence of a match says nothing about transformed material. Check the separate delivery, review and privacy records too.

For a retained release, run these offline checks from the repository root. Supply the packed release directory with its original descriptor and rights reports, a fresh output directory outside the web root and the tested Pages ZIP.

```sh
python3 -ISB atlas/tests/distribution_trace.py "$RELEASE" "$OUT/trace"
python3 -ISB atlas/tests/source_access.py "$RELEASE" "$TESTED_ZIP"
```

For the new reading profile also run `python3 -ISB atlas/tests/source_projection.py "$RELEASE"`. Keep the original inventory checksum in source, graph and status records. The reader inventory substitutes site paths or revision-pinned notes only in the URL field. The registry identifies the substitutions and the download checksum. The product receipt describes the delivered tree. Do not substitute either receipt for the canonical input. A change in the source inventory requires renewed review. Preserve older snapshots under their existing audience. A rollback to an unfiltered edition requires continued private access.

Check each registered source against its pinned note. Recheck the original destinations before restoring a restricted or unavailable link in either appendix. Review the raw inventory separately. A citation, an accessible original, permission to comment and permission to redistribute have different meanings. Keep the access review private. The trace matches exact Git bytes and static data URIs. Inspect transformed assets, document internals and indirect dependencies separately.

Check the image names with scripts enabled on the direct paths and disabled on the aliases. Review the image and its surrounding explanation before changing any digest in `paper-figures.json`. Preserve the caption. A description should convey the mechanism or quantitative relationship that a reader would otherwise have to see. Run `inclusive.cjs` with the paper paths after its output filename to supplement the template checks.

Use the project Playwright and axe-core installations for both theme runs. Inspect the uncertain entries manually, including gradients, occluded text and math. Automated scans alone cannot establish conformance.

The keyboard test uses Tab, the chapter skip link and keyboard actions at mobile and desktop widths. It checks focus and escape from the navigation menu and saved passages dialog. The text stress test doubles computed text sizes in Chromium across seven widths. It checks for horizontal page overflow and a contents panel covering the text, with forced colors and reduced motion. It also interrupts a loopback ZIP download and verifies the retry in a separate context. Record real zoom, reading order, assistive technology and physical device findings separately.

The migration test generates a plan and five sample handoffs in an isolated directory. Machine clients need original bytes at their old addresses. A redirect page cannot replace a JSON, script, archive or checksum. Keep the full Pages service operating until the compatibility plan has been approved. Preserve archived dates, original citations and immutable downloads. Rebuild active URLs at their sources, including CLI roots, agent continuations, allowlists, structured metadata, crawler directives, sitemap and feed. Recompute all dependent hashes and recheck links with Pages unavailable. The rehearsal does not enable indexing.

## Rehearse maintenance and the compatibility bridge

Run these tests on disposable, verified inputs. Use the current test scripts, a restored Site directory and the tested Pages bundle. The retained release directory needs the descriptor, candidate, packed objects, staged Worker and original migration/bridge.csv. Supply an empty output directory outside either document root. Run the unit suite in the foreground so the interruption test can receive SIGINT.

~~~sh
TRAINING_SITE="$BUNDLE/site" INFERENCE_SITE="$BUNDLE/site" python3 -B -m unittest discover -s tests -p 'test_*.py' -v
python3 -ISB atlas/tests/origin_inventory.py "$READING/site" "$RELEASE" "$OUT/origins.csv"
python3 -ISB atlas/tests/origin_rehearsal.py "$RELEASE" "$OUT/fields.csv"
python3 -ISB atlas/tests/bridge_inventory.py "$BUNDLE" "$READING/site" "$RELEASE" "$OUT/moves.json"
node atlas/tests/bridge_all.cjs "$OUT/moves.json"
node atlas/tests/worker_recovery.cjs "$RELEASE"
python3 -B atlas/tests/maintenance_replay.py "$BUNDLE/site" "$READING/site" "$RELEASE"
~~~

The first origin check models crawler access on a reserved placeholder. The second needs the owner-only host and account receipts in the retained release directory. It checks the confirmed hostname in memory, resolves links in current JSON fields and embedded citation text, and records which generators to inspect. It tests the private Worker headers and a simulated indexing flag against the original private bytes. The separate page check models crawler directives and canonical destinations. Neither check creates a public build. Rebuild current packets and client defaults at their sources before promotion. Keep original citations, archived packages and signed release records intact.

The browser test intercepts both origins and sends a synthetic query with repeated keys. A preserved anchor can still point to a changed meaning. Keep the separate comparisons of folded chapters, quickstart lines and Unit 19. The Worker test interrupts the largest ZIP from the kits page and verifies a fresh script-free download. It simulates unavailable citation data and clipboard denial.

For a reading edition, serve the verified restore at a loopback URL ending in a slash. Use a fresh output directory per engine and the rejected import fixture from the release. The checks use isolated browser contexts. Repeat with Chromium, Firefox and WebKit.

~~~sh
for engine in chromium firefox webkit; do
  mkdir "$OUT/$engine"
  cp "$RELEASE/bounded.json" "$OUT/$engine/"
  node atlas/tests/use.cjs "$LOOPBACK" "$OUT/$engine" "$engine" reading
  node atlas/tests/paper_figures.cjs "$LOOPBACK" "$OUT/$engine/figures.json" "$engine"
done
~~~

For corrections, the evidence reviewer checks the original event, scope and disposition against the registry. For model updates, the model reviewer checks the date, exact upstream revision, configuration and layer counts. Make the change once in the reviewed Git inputs. Regenerate Pages, the reader, the CLI records and the Site from those inputs. Compare the affected claims and profile calculations across outputs. The replay changes two synthetic inputs after source verification to exercise propagation and reversal. Never introduce those markers or invented dates into a real release.

The release operator owns broken links and the switch. Preserve the last sound version, classify the impacted destinations, compare manifest and response digests and suppress the affected action if the release cannot be established. Roll back the whole version and packs for inconsistent data. Retain the incident, check both browser and agent paths on the recovered version and require review before reapplying. Confirm people for each role and a correction channel before widening access.

## Replay the download collection

Use the reviewed ZIP contents and a verified, restored reading directory on macOS. The runner requires the system-wide Python.org 3.12 interpreter, Node 22 and Z3 4.15.4. Supply a local cache containing the 15 files named by the SyGuS kit’s `inputs.json`. Keep the cache and output CSV outside the web root. The agent example uses the local copy of the book. The test requires no model or account. It does not perform a fresh service or training run.

```sh
/Library/Frameworks/Python.framework/Versions/3.12/bin/python3 -ISB atlas/tests/kit_replays.py "$SITE" "$SYGUS_CACHE" "$OUT/replay.csv"
```

Check for the completion message before accepting a report. An interrupted run can leave partial rows. The runner denies networking, checks isolation, validates every listed checksum, compiles scripts, extracts archives in temporary directories and runs selected commands from reviewed kits. Eleven outputs must match saved files byte for byte. Interpret the remaining commands by their individual assertions and scope. Read new code before updating the catalogue pin.

## Private deployment and recovery

1. Verify the native version and permissions and read back the current release, book, agent index and a current file. Retain both matching native versions and all storage packs. Stop on any mismatch.
2. Prepare only the enumerated object digests behind owner access. Keep serving the predecessor until every digest has been read back. Switch to the read-only Worker with an empty preparation map. Recheck denied calls and malformed requests.
3. Treat a version switch as transitional until two successive sets of page, notebook, script, index, metadata and raw file probes agree. Reject a mixed response even when it returns 200. Preserve failures. Test a stale browser tab, saved work, a new session and a deliberately obsolete revision. Never save over existing notes as a recovery strategy.
4. Use the actual connected app for all seven calls. Protected MCP can return 401 to the browser service credential. Verify explicit refusals through authenticated app calls. Check original bytes separately when the host inserts browser markup.
5. Rehearse reverting to the prior version with its object set and returning to the candidate. Confirm the same storage, saved note and chapter identity. Review live samples with `python3 -B atlas/tests/launch_gate.py "$EVIDENCE"` for the retained version 11, 13, 15, 17, 19, 21, 23, 25 and 27 receipts. This is an offline consistency check. Keep operator records private.

### Version 29 recovery boundary

Keep the [recorded identities](STATUS.md) and both sets of objects. Versions 24, 26 and 28 only prepared objects. Use version 27 as the tested private fallback for 29. Version 25 is the tested private fallback for 27. Version 23 serves the older inventory with personal sharing links. Verify owner-only access before any rollback to 23 and keep it restricted throughout. Require a cleared fallback before opening. The version 27 build pins version 25. Version 29 pins version 27 and includes it in the bookmark rehearsal. Pin version 29 before building the next edition.

After the initial switch and again after recovery, require two distinct successful surveys of the full route plan (251 destinations for version 31, including both routes to each illustrated paper and the source PDF, plus the book stylesheet). Check both the direct path and its `latest/` alias for each of these files.

- `products/evidence-registry/artifacts/sources/source_inventory.json`
- `products/evidence-registry/manifest.json`
- `products/projection-install-manifest.json`

Compare response bytes against the intended edition directory. The inventory SHA-256 for versions 25 and 27 is `e6432f54592822a851135576cd80f1da8ee5581e3480d266d03303c440e760b3`. Version 29 uses `5051fc4508e96a7778b5c682da3c705e00854bf5bd115cdfa0324177fda6cbc4` for the reader inventory. Version 31 uses `d58a54e51d6cea510a48a0eb2eeeee4a9bf42b88c7549681b1c42c81d4469d5f`. Check the seven connected tools against this release after each switch. Agent calls can still reach a previous revision after HTTP checks succeed. If any path returns a different body, an older release or a conflict on the original HTML request, keep access restricted and restart the consecutive checks. Do not rely on a fixed delay or a successful home page.

## Decisions before opening

- **Distribution.** Retain all authorized original work. Track third-party permissions, scope, copies, notices, quotes and attribution by digest and source, including archive members. Resolve mixed material before widening access. A source link or a historical tag cannot grant permission for changed bytes.
- **Accessibility.** Review contrast and diagrams, physical phones, zoom, keyboard-only operation and two real assistive technology pairings. Exercise finding evidence, saving and restoring, download interruption and reporting a correction.
- **Operations.** Require zero additional spending. Verify the account allowance, other Sites' consumption, storage, overage protection and provider retention. [OpenAI's published estimates](https://learn.chatgpt.com/docs/sites/usage-and-cost) are planning inputs. Do not authorize a paid upgrade. When a hard limit cannot be assured, hold public access. Name the incident and correction owners. Use aggregate counts only. Never retain raw queries, full URLs, identities, credentials, notes or exports in application telemetry.
- **Approval.** Keep the private audience until approved. After opening verify anonymous browsing on a clean network, account-only actions, callbacks, external app access, downloads, errors, bookmarks and costs. Promote canonical signals only after a separate approval. Preserve GitHub Pages through an agreed overlap, then require a separate disposition and acceptance of any lost links. Keep repository history and recovery artifacts. Record checks at launch, 24 hours, seven days and the end of the overlap. These are post-launch observations.

## Reading without external services

Keep GitHub Pages up until a separate decision. Instructions here apply only to the Site build and the offline reader. The bookmark tool at `/explore/move/` resolves old addresses from a verified local index. Test the full path, query, duplicate parameters and fragment. Browser exports produce a separate folder of book links. Preserve old citations and any unmatched links. A third party holding an old address must still update it if the original host stops serving requests.

The reader exposes external addresses for copying, with network loads confined to the current origin. Canonical metadata, original packets and third-party references retain provenance. Platform sign-in and infrastructure are operated by the provider. Separately executing an original downloaded program is outside the browser policy. Use the portable reader with a local root for offline case verification.

The change ledger accepts a descendant of the reviewed input only when the entire Git tree outside `atlas/` agrees. The bundle still has to pass the exact revision and digest checks.

~~~sh
python3 -ISB atlas/tests/island.py "$READING"
node atlas/tests/island.cjs "$READING"
python3 -ISB atlas/local_reader.py --pack "$RELEASE" "$DESCRIPTOR_SHA256" "$OUT/ASI-Stack.zip"
~~~

Keep this archive private. Extract it into a new folder and run `python3 -ISB read.py --check` inside `ASI-Stack` before running `python3 -ISB read.py`. The standard-library server binds only to 127.0.0.1. Preserve the same port to reuse browser storage. No provider, account, database, remote endpoint or package installation is required to read the local copy.

## Zero additional hosting spend

**Public release remains on hold.** A browser cache or an application-side request counter cannot enforce billing. Requests arrive at the provider before the application can reject them. Storage may count even while a Site is private. Treat a missing provider-enforced zero-overage cutoff as a blocking condition. Do not enable top-ups, a paid domain, automation or additional storage services.

The [provider's published rates](https://learn.chatgpt.com/docs/sites/usage-and-cost) were checked on 23 December 2026. The advertised free period ends 31 January 2027. The preparation code refuses native staging from 30 January UTC pending a fresh review. This stop applies to local release operations only. It cannot turn off a running Site or change billing. Before the waiver expires, verify the account-wide limit and all retained storage. If no hard stop exists, keep the offline copy and obtain an explicit owner decision to end hosted service and storage before charges could accrue. Removing access alone does not establish zero usage.

Use `python3 -ISB atlas/hosting.py --requests 100000 "$RELEASE/objects"` with all retained object directories to estimate usage. The calculation counts unique verified blocks. It has no access to the actual bill, deleted versions, residual storage or other Sites. A low estimate never authorizes opening.
